# Page: Vela Overview

# Vela Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- LICENSE
- README.md
- src/App.tsx

</details>



Vela is a production-grade, AI-powered IDE specifically engineered for long-form novel writing and creative fiction. Built on **Electron**, **React**, and **TypeScript**, it bridges the gap between traditional text editors and advanced AI workflows by integrating local **RAG (Retrieval-Augmented Generation)**, structured worldbuilding management, and automated writing pipelines.

Vela follows a "Bring Your Own Key" (BYOK) philosophy, ensuring user privacy by running all database operations locally and communicating directly with LLM providers from the user's machine.

## Architecture Pillars

The system is divided into two primary processes: the **Main Process** (Node.js/Electron) handling infrastructure and the **Renderer Process** (React) handling the user interface and state management.

### System Logic Flow
The following diagram illustrates how natural language intent flows through the system's code entities to produce writing output.

**Intent to Content Pipeline**
```mermaid
graph TD
    User["User Input (UI)"] -- "agent-store.ts" --> Agent["AgentEngine (agent-engine.ts)"]
    Agent -- "tool-registry.ts" --> Tools["Tools (e.g. write-file, start-workflow)"]
    Tools -- "ipc-client.ts" --> IPC["IPC Channel (ipc-channels.ts)"]
    IPC -- "ProjectController" --> FS["File System / SQLite (database.ts)"]
    Tools -- "workflow-store.ts" --> Workflow["WorkflowExecutor (workflow-engine.ts)"]
    Workflow -- "prompt-builder.ts" --> LLM["LLMFactory (llm-factory.ts)"]
    LLM -- "OpenAIProvider / GeminiProvider" --> API["External LLM API"]
```
Sources: [src/App.tsx:63-77](), [README.md:183-193]()

### Data and State Mapping
This diagram maps the high-level concepts to the specific code entities responsible for managing them.

**Entity Mapping Diagram**
```mermaid
graph LR
    subgraph "Renderer Space (React/Zustand)"
        UI["EditorArea.tsx"] --- ES["editor-store.ts"]
        AI["AIPanel.tsx"] --- AS["agent-store.ts"]
        Config["SettingsModal.tsx"] --- LS["llm-store.ts"]
    end

    subgraph "Main Space (Node.js/SQLite)"
        ES -. "IPC: fs:read-file" .-> Repo["ProjectRepository"]
        AS -. "IPC: kb:search" .-> RAG["KnowledgeBase (knowledge-base.ts)"]
        LS -. "IPC: config:get" .-> DB[("SQLite (database.ts)")]
    end

    subgraph "Persistence"
        Repo --- DB
        RAG --- LanceDB[("LanceDB (vector-store.ts)")]
    end
```
Sources: [src/App.tsx:32-49](), [README.md:54-88]()

## Key Subsystems

| Subsystem | Responsibility | Key Code Entities |
|:---|:---|:---|
| **AI Workflows** | Orchestrates multi-step writing tasks (Outline -> Draft -> Review). | `WorkflowExecutor`, `StepExecutor` |
| **Agent Engine** | A ReAct-based loop for tool-use and conversational assistance. | `AgentEngine`, `tool-registry.ts` |
| **RAG System** | Local vector search for worldbuilding and character consistency. | `VectorStore`, `EmbeddingService` |
| **IPC Bridge** | Type-safe communication between Main and Renderer processes. | `ipc-channels.ts`, `velaAPI` |
| **Storage** | Relational data management for projects and LLM logs. | `better-sqlite3`, `Repository` pattern |

## Navigation

Vela's documentation is organized into specialized pages covering every layer of the stack:

### 1. Setup & UI
*   **[Getting Started & Project Setup](#1.1)**: Instructions for the `pnpm` workspace, environment variables, and the `electron-vite` development server.
*   **[Application Layout & UI Shell](#1.2)**: Details on the `react-resizable-panels` implementation, the `layout-store.ts`, and the IDE-style four-pane interface.

### 2. Backend Infrastructure
*   **IPC Architecture & Controllers**: The typed contract for cross-process communication.
*   **Database Layer (SQLite + Repositories)**: Schema definitions for `project_core`, `blueprints`, and `llm_calls`.
*   **LLM Provider System**: The `ILLMProvider` interface and factory for OpenAI, Gemini, and local Ollama models.
*   **Knowledge Base & RAG Pipeline**: Local vector storage using LanceDB and hybrid search (BM25 + Vector).
*   **MCP Integration**: How Vela connects to the Model Context Protocol to extend AI capabilities.

### 3. Frontend Architecture
*   **Zustand State Management**: Deep dives into `project-store.ts`, `editor-store.ts`, and the AI-specific stores.
*   **AI Writing Workflows**: The logic behind the automated writing pipeline and the `ReAct` agent loop.
*   **Editor Components**: Implementation of the `CodeMirror` editor, diff viewers, and relationship graphs.

### 4. Tooling
*   **Build Pipeline & Packaging**: Configuration for `electron-builder` and cross-platform distribution.
*   **Design System**: The CSS variable-based theming engine and Storybook component library.

Sources: [README.md:107-124](), [src/App.tsx:110-176]()

---

# Page: Getting Started & Project Setup

# Getting Started & Project Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .npmrc
- electron-builder.json5
- index.html
- package.json
- pnpm-lock.yaml
- pnpm-workspace.yaml

</details>



This page provides the technical requirements and procedures for setting up the Vela development environment. Vela is an AI-powered IDE built on Electron, React, and TypeScript, requiring specific configurations for native dependencies like SQLite and LanceDB.

## Environment Prerequisites

Vela utilizes `pnpm` for package management and workspace orchestration. The project relies on several native C++ modules that must be compiled for the target Electron version.

### 1. Package Manager Configuration
The project uses a `.npmrc` file to ensure consistent dependency resolution and to speed up downloads via mirrors. Key configurations include:
*   **Registry**: Points to `https://registry.npmmirror.com` for faster access in specific regions [`.npmrc`:1-1]().
*   **Hoisting**: `shamefully-hoist=true` is enabled to ensure that nested dependencies are accessible to the build tools, which is often required by Electron-related packages [`.npmrc`:8-8]().
*   **Peer Dependencies**: `strict-peer-dependencies=false` is set to manage version conflicts in the React 19 ecosystem [`.npmrc`:10-10]().

### 2. Workspace Settings
The `pnpm-workspace.yaml` explicitly allows build scripts for critical native and infrastructure packages:
*   `better-sqlite3`: The local database engine.
*   `electron`: The application shell.
*   `esbuild`: The fast bundler used by Vite.

Sources: [`.npmrc`:1-11](), [`pnpm-workspace.yaml`:1-5]()

---

## Installation and Initialization

To set up the project locally, follow these steps:

1.  **Clone the repository** and navigate to the root directory.
2.  **Install dependencies**:
    ```bash
    pnpm install
    ```
    During installation, `pnpm` will trigger the build scripts for native modules as defined in `package.json` under the `pnpm.onlyBuiltDependencies` section [`package.json`:90-96]().
3.  **Rebuild Native Modules**:
    If you switch Node.js versions or encounter "Node Table" mismatch errors with SQLite, run:
    ```bash
    pnpm rebuild
    ```
    This executes `electron-rebuild -f -w better-sqlite3` to ensure the binary is compatible with the Electron headers [`package.json`:12-12]().

### Data Flow: Dependency Management
The following diagram illustrates how the build system handles different types of dependencies.

**Vela Dependency Lifecycle**
```mermaid
graph TD
    subgraph "Registry Space"
        NPM["npmmirror.com"]
        GH["GitHub Releases"]
    end

    subgraph "Local Setup"
        PNPM["pnpm install"]
        REBUILD["pnpm rebuild"]
    end

    subgraph "Artifacts"
        JS["JS/TS Modules"]
        Native["Native Binaries (better-sqlite3)"]
        Electron["Electron Binary"]
    end

    NPM --> PNPM
    GH -- "Automatic Download" --> Electron
    PNPM --> JS
    PNPM --> Native
    REBUILD -- "electron-rebuild" --> Native
```
Sources: [`.npmrc`:1-11](), [`package.json`:12-12](), [`package.json`:90-102]()

---

## Development Server

Vela uses `vite` combined with `vite-plugin-electron` to manage the dual-process architecture (Main and Renderer).

### Running the App
Execute the following command to start the development environment:
```bash
pnpm dev
```
This triggers the `vite` command [`package.json`:10-10](), which performs the following:
1.  **Main Process**: Compiles TypeScript files in `src/main` (and shared) into `dist-electron/main.js` [`package.json`:8-8]().
2.  **Renderer Process**: Starts a Vite dev server for the React frontend.
3.  **HMR**: Enables Hot Module Replacement for the UI.

### Initial Loader Logic
When the application starts, the `index.html` executes a blocking script to prevent "theme flashing." It reads the `vela-theme` from `localStorage` and injects the corresponding CSS class into `document.documentElement` before the React tree mounts [`index.html`:10-33]().

Sources: [`package.json`:8-10](), [`index.html`:10-33](), [`index.html`:121-128]()

---

## Build & Distribution

Vela uses `electron-builder` for packaging. The configuration is defined in `electron-builder.json5`.

### Build Pipeline
The production build is a three-stage process:
1.  **Type Checking**: `tsc` ensures code integrity.
2.  **Bundling**: `vite build` bundles the renderer and main process.
3.  **Packaging**: `electron-builder` creates the platform-specific installer.

Command: `pnpm build` [`package.json`:11-11]()

### Native Module Handling (ASAR)
Because native modules like `better-sqlite3` and `@lancedb/lancedb` cannot be executed from within a compressed ASAR archive, they are explicitly unpacked in the configuration:
*   `asarUnpack`: Includes `better-sqlite3`, `apache-arrow`, and platform-specific `lancedb` binaries [`electron-builder.json5`:6-12]().

### Distribution Targets
| Platform | Target Format | Artifact Name Pattern |
| :--- | :--- | :--- |
| **macOS** | DMG [`electron-builder.json5`:24-24]() | `Vela-Mac-${version}-Installer.dmg` |
| **Windows** | NSIS (Installer) & Portable [`electron-builder.json5`:29-38]() | `Vela-${version}-setup.exe` / `Vela-${version}-portable.exe` |
| **Linux** | AppImage [`electron-builder.json5`:51-51]() | `Vela-Linux-${version}.AppImage` |

Sources: [`electron-builder.json5`:1-55](), [`package.json`:11-11]()

---

## UI Development with Storybook

Vela includes a Storybook setup for isolated component development and testing.

*   **Start Storybook**: `pnpm storybook` (runs on port 6006) [`package.json`:15-15]().
*   **Build Documentation**: `pnpm build-storybook` [`package.json`:16-16]().

The Storybook environment is configured with addons for accessibility (`a11y`), Vitest integration, and Chromatic [`package.json`:55-61]().

---

## Technical Architecture Mapping

The following diagram bridges the high-level setup concepts to specific configuration entities within the codebase.

**Setup & Configuration Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        DEP["Dependency Management"]
        PROC["Process Entry"]
        PACK["Packaging Config"]
        THEME["Theme Initialization"]
    end

    subgraph "Code Entity Space"
        NPMRC[".npmrc"]
        WSPACE["pnpm-workspace.yaml"]
        PKG["package.json"]
        BUILD_JSON["electron-builder.json5"]
        INDEX_HTML["index.html"]
    end

    DEP --> NPMRC
    DEP --> WSPACE
    PROC --> PKG
    PACK --> BUILD_JSON
    THEME --> INDEX_HTML

    style NPMRC stroke-dasharray: 5 5
    style WSPACE stroke-dasharray: 5 5
```

**Key Code Entities:**
*   **`package.json`**: Defines the main entry point at `dist-electron/main.js` [`package.json`:8-8]() and build scripts.
*   **`electron-builder.json5`**: Configures the `appId` as `com.vela.ide` and manages `asarUnpack` for native modules [`electron-builder.json5`:4-12]().
*   **`index.html`**: Contains the `vela-initial-loader` and the `bgMap` for theme synchronization [`index.html`:12-121]().

Sources: [`package.json`:8-17](), [`electron-builder.json5`:1-15](), [`index.html`:1-132]()

---

# Page: Application Layout & UI Shell

# Application Layout & UI Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/App.tsx
- src/components/ErrorBoundary.tsx
- src/components/layout/ActivityBar.tsx

</details>



The Vela interface is designed as a professional writing IDE, utilizing a multi-pane layout that maximizes screen real estate for creative workflows. The shell is built using `react-resizable-panels` to provide a flexible, user-adjustable environment where sidebars, editors, and AI assistance panels can be toggled and resized according to the author's needs.

## Layout Overview

The application follows a four-pane IDE structure wrapped in a global shell containing a `TitleBar`, `StatusBar`, and dual `ActivityBars`. The core layout is managed in `src/App.tsx` [src/App.tsx:109-176]().

### UI Shell Components

| Component | Role | File |
| :--- | :--- | :--- |
| **TitleBar** | Window controls, project name display, and zoom management. | [src/components/layout/TitleBar.tsx:1-10]() |
| **StatusBar** | Displays word counts, LLM status, and project metadata. | [src/components/layout/StatusBar.tsx:1-10]() |
| **LeftToolWindowBar** | Primary navigation (Activity Bar) for Sidebar views. | [src/components/layout/LeftToolWindowBar.tsx:1-10]() |
| **RightToolWindowBar** | Toggles for AI Panel and AI Output views. | [src/components/layout/RightToolWindowBar.tsx:1-10]() |
| **ActivityBar** | Internal logic for project management and view switching. | [src/components/layout/ActivityBar.tsx:28-91]() |

### The Four-Pane System

The central area is divided into two primary axes:
1.  **Vertical Split**: Separates the "Top Area" (Sidebar/Editor/AI) from the "Bottom Panel" [src/App.tsx:128-172]().
2.  **Horizontal Split**: Sub-divides the "Top Area" into the Sidebar, EditorArea, and AIPanel [src/App.tsx:132-164]().

### UI Component Association

The following diagram maps the high-level UI regions to their corresponding React components and state controllers.

**Layout Architecture & Entity Mapping**
```mermaid
graph TD
    subgraph "Shell"
        TB["TitleBar"]
        SB["StatusBar"]
        LW["LeftToolWindowBar"]
        RW["RightToolWindowBar"]
    end

    subgraph "Main Workspace (PanelGroup)"
        SIDE["Sidebar"]
        EDIT["EditorArea"]
        AI["AIPanel / AIOutputPanel"]
        BTM["BottomPanel"]
    end

    App["App.tsx"] --> TB
    App --> SB
    App --> LW
    App --> RW
    App --> SIDE
    App --> EDIT
    App --> AI
    App --> BTM

    LS["layout-store.ts"] -- "sidebarOpen" --> SIDE
    LS -- "aiPanelOpen" --> AI
    LS -- "bottomPanelOpen" --> BTM
    
    PS["project-store.ts"] -- "currentProject" --> TB
    PS -- "currentProject" --> SIDE
```
Sources: [src/App.tsx:109-176](), [src/stores/layout-store.ts:1-20](), [src/components/layout/ActivityBar.tsx:28-36]()

## Resizable Panel System

Vela uses `react-resizable-panels` to implement its layout [src/App.tsx:2-2](). This allows users to drag separators to adjust the width of the sidebar or the height of the bottom panel.

### Panel Configuration
The layout is nested to allow independent resizing of horizontal and vertical sections:
- **Vertical Group**: The outer group contains the `top` panel and the `bottom` panel [src/App.tsx:128-172]().
- **Horizontal Group**: Nested inside the `top` panel, containing the `sidebar`, `editor`, and `ai-panel` [src/App.tsx:132-164]().

### Visibility Logic
Panel visibility is conditionally rendered based on state from the `layout-store`. When a panel is hidden, the associated `PanelResizeHandle` is also removed to maintain a clean UI [src/App.tsx:135-144]().

| Panel ID | Default Size | Min Size | Visibility Trigger |
| :--- | :--- | :--- | :--- |
| `top` | 75% | 30% | Always Visible |
| `sidebar` | 20% | 10% | `sidebarOpen` |
| `editor` | 60% | 10% | Always Visible |
| `ai-panel`| 20% | 10% | `aiPanelOpen` |
| `bottom` | 25% | 8% | Managed in `BottomPanel` |

Sources: [src/App.tsx:128-172](), [src/stores/layout-store.ts:1-20]()

## Layout State Management

The `layout-store` (Zustand) acts as the central brain for the UI shell, controlling which panels are active and which views are rendered within those panels.

### Key Functions & Data Flow
- **Sidebar Navigation**: The `ActivityBar` calls `setSidebarView` to switch between 'project', 'knowledge', 'characters', or 'home' [src/components/layout/ActivityBar.tsx:41-43]().
- **Panel Toggling**: Functions like `toggleSidebar` and `toggleAIPanel` update boolean flags that `App.tsx` subscribes to [src/App.tsx:34-36]().
- **Right Panel Switching**: The `rightView` state determines whether the AI Panel shows the `AIPanel` (Agent chat) or the `AIOutputPanel` (Workflow results) [src/App.tsx:159-159]().

**Panel Control Flow**
```mermaid
sequenceDiagram
    participant User
    participant AB["ActivityBar"]
    participant LS["layout-store.ts"]
    participant App["App.tsx"]
    participant SIDE["Sidebar"]

    User->>AB: Click "Knowledge" Icon
    AB->>LS: setSidebarView('knowledge')
    Note over LS: If sidebar was closed,<br/>set sidebarOpen = true
    LS-->>App: State Update (sidebarView, sidebarOpen)
    App->>SIDE: Re-render with KnowledgeView
```
Sources: [src/components/layout/ActivityBar.tsx:28-43](), [src/App.tsx:135-144](), [src/stores/layout-store.ts:1-20]()

## UI Shell Components

### ActivityBar & Project Management
The `ActivityBar` (rendered via `LeftToolWindowBar`) serves as the primary navigation hub. It includes:
- **Home Button**: Access to the project management popover [src/components/layout/ActivityBar.tsx:107-127]().
- **View Switchers**: Icons for Project Structure, Knowledge Base, and Characters [src/components/layout/ActivityBar.tsx:22-26]().
- **Project Popover**: A context menu (triggered by right-click or clicking Home) for creating, opening, or closing projects [src/components/layout/ActivityBar.tsx:130-220]().

### Error Handling
Each major layout section is wrapped in an `ErrorBoundary` [src/components/ErrorBoundary.tsx:16-32](). This ensures that a crash in the Editor or Sidebar does not take down the entire application shell, allowing the user to attempt a recovery or save other work [src/App.tsx:138-140]().

### Global Shortcuts
The UI shell listens for global keyboard events to trigger layout changes or project actions:
- `Cmd/Ctrl + N`: Open New Project dialog [src/App.tsx:94-96]().
- `Cmd/Ctrl + O`: Invoke system folder picker via IPC `dialog:select-folder` [src/App.tsx:97-103]().

Sources: [src/App.tsx:90-107](), [src/components/layout/ActivityBar.tsx:103-220](), [src/components/ErrorBoundary.tsx:15-32]()

---

# Page: Electron Main Process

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

# Page: IPC Architecture & Controllers

# IPC Architecture & Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- electron/controllers/config-controller.ts
- electron/controllers/db-controller.ts
- electron/controllers/fs-controller.ts
- electron/controllers/import-controller.ts
- electron/controllers/kb-controller.ts
- electron/controllers/llm-controller.ts
- electron/controllers/project-controller.ts
- electron/ipc-handlers.ts
- electron/preload.ts

</details>



Vela utilizes a structured Inter-Process Communication (IPC) architecture to facilitate communication between the Electron Main process and the React-based Renderer process. This system is built on a typed contract, a secure preload bridge, and a modular controller pattern that segregates logic into domain-specific handlers.

## Architecture Overview

The IPC system follows a "Controller-Repository" pattern in the Main process, mirroring a backend API structure. The Renderer process interacts with these controllers via a unified `velaAPI` exposed through the Electron `contextBridge`.

### Data Flow Diagram
The following diagram illustrates how a request from the UI (Renderer) travels through the secure bridge to a specific Controller in the Main process.

**IPC Communication Flow**
```mermaid
sequenceDiagram
    participant R as Renderer (React)
    participant P as Preload (velaAPI)
    participant M as Main (IPC Handlers)
    participant C as Controller (e.g., FSController)
    participant S as Service/Disk (SQLite/File System)

    R->>P: velaAPI.invoke("fs:read-file", path)
    P->>M: ipcRenderer.invoke("fs:read-file", path)
    M->>C: registerFSController Handler
    C->>S: fsPromises.readFile(path)
    S-->>C: file content
    C-->>M: { success: true, content }
    M-->>P: response
    P-->>R: Promise<{ success: true, content }>
```
Sources: [electron/preload.ts:8-50](), [electron/ipc-handlers.ts:15-29](), [electron/controllers/fs-controller.ts:39-48]()

## Preload Bridge & Security

Vela enforces a secure boundary by not exposing `ipcRenderer` directly to the window. Instead, `electron/preload.ts` defines a `velaAPI` object using `contextBridge.exposeInMainWorld`.

| Method | Type | Description |
| :--- | :--- | :--- |
| `invoke` | Request/Response | Calls a main process handler and returns a Promise. Used for DB queries, file reads, etc. |
| `on` | Event Listener | Subscribes to main process events (e.g., LLM stream chunks). Returns a cleanup function. |
| `once` | One-time Listener | Subscribes to an event and automatically removes the listener after the first trigger. |
| `send` | Fire-and-forget | Sends a message to the main process without expecting a return value. |

Sources: [electron/preload.ts:8-36]()

## Controller Modules

The main process logic is partitioned into specialized controllers registered during application startup in `electron/ipc-handlers.ts`.

### Config Controller
Manages global application settings (e.g., UI theme, proxy settings) stored in `~/.vela/config.json`.
*   **Key Channels:** `config:get`, `config:set`, `config:get-vela-home`.
*   **Logic:** Uses `readJsonFile` and `writeJsonFile` utilities to persist state.

Sources: [electron/controllers/config-controller.ts:5-27]()

### Project Controller
Handles the lifecycle of Vela projects, including creation, initialization of the internal `.vela` directory, and database bootstrapping.
*   **Key Functions:**
    *   `project:create`: Generates a `UUID`, creates directories, and initializes the SQLite database [electron/controllers/project-controller.ts:31-83]().
    *   `project:open`: Loads existing project metadata and populates the `ProjectData` structure [electron/controllers/project-controller.ts:86-137]().
*   **Recent Projects:** Maintains a history of the last 20 projects in `recent-projects.json` [electron/controllers/project-controller.ts:21-27]().

Sources: [electron/controllers/project-controller.ts:29-179]()

### File System (FS) Controller
Provides safe, asynchronous file operations with an integrated mutex mechanism to prevent race conditions during concurrent writes.
*   **Implementation Detail:** Uses `withFileMutex` to queue operations by absolute path [electron/controllers/fs-controller.ts:11-35]().
*   **Safety:** Implements a "write-to-temp-then-rename" strategy in `fs:write-file` to prevent 0KB file corruption [electron/controllers/fs-controller.ts:51-64]().

Sources: [electron/controllers/fs-controller.ts:37-111]()

### Database Controller
The largest controller, acting as the IPC gateway to the SQLite persistence layer. It maps IPC calls directly to Repository methods.
*   **Key Entities:** `project_core`, `blueprints`, `characters`, `drafts`, `revisions`.
*   **Pattern:** Each handler typically follows the `try-catch` pattern, returning a `{ success: boolean, error?: string }` object to the renderer.

Sources: [electron/controllers/db-controller.ts:17-202]()

### LLM Controller
Orchestrates interactions with AI providers (OpenAI, Gemini) and manages streaming responses.
*   **Streaming:** Uses `AbortController` and `activeStreams` Map to allow the renderer to cancel ongoing requests via `llm:cancel` [electron/controllers/llm-controller.ts:6-92]().
*   **Event Emission:** Streams chunks back to the renderer using `win.webContents.send('llm:stream-chunk', ...)` [electron/controllers/llm-controller.ts:78-87]().

Sources: [electron/controllers/llm-controller.ts:41-183]()

### Knowledge Base (KB) Controller
Interfaces with the RAG (Retrieval-Augmented Generation) pipeline, handling document imports and vector searches.
*   **Hybrid Search:** Supports both vector-based `searchKnowledge` and Full-Text Search (FTS) via `searchKnowledgeFTS` depending on whether an embedding model is configured [electron/controllers/kb-controller.ts:58-79]().

Sources: [electron/controllers/kb-controller.ts:32-131]()

### Import Controller
Specialized logic for importing existing novels. It includes a sophisticated "Chapter Splitting" engine.
*   **Regex Engine:** Uses `CHAPTER_PATTERNS` to identify chapter headings in Chinese, English, and Markdown [electron/controllers/import-controller.ts:18-27]().
*   **Auto-Numbering:** Implements `chineseNumToArabic` to normalize chapter indices for the database [electron/controllers/import-controller.ts:30-57]().

Sources: [electron/controllers/import-controller.ts:160-244]()

## System Entity Mapping

The following diagram bridges the gap between the high-level system concepts and the specific code entities that implement them.

**Code Entity Mapping**
```mermaid
graph TD
    subgraph "Renderer Space"
        UI["React Components"]
        API["velaAPI (Preload)"]
    end

    subgraph "Main Process Controllers"
        PC["ProjectController"]
        DC["DatabaseController"]
        LC["LLMController"]
        FC["FSController"]
    end

    subgraph "Data & Logic Layer"
        PCR["ProjectCoreRepository"]
        DB["SQLite (database.ts)"]
        LLMF["LLMFactory"]
        FM["fileMutexMap"]
    end

    UI -- "invoke" --> API
    API -- "project:open" --> PC
    API -- "db:draft-create" --> DC
    API -- "llm:generate-stream" --> LC
    API -- "fs:write-file" --> FC

    PC --> PCR
    DC --> DB
    LC --> LLMF
    FC --> FM
```
Sources: [electron/ipc-handlers.ts:20-26](), [electron/controllers/project-controller.ts:9-133](), [electron/controllers/db-controller.ts:1-21](), [electron/controllers/llm-controller.ts:4-90](), [electron/controllers/fs-controller.ts:7-64]()

---

# Page: Database Layer (SQLite + Repositories)

# Database Layer (SQLite + Repositories)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- electron/database.ts
- electron/repositories/blueprint-repository.ts
- electron/repositories/character-repository.ts
- electron/repositories/content-repository.ts
- electron/repositories/draft-repository.ts
- electron/repositories/llm-repository.ts
- electron/repositories/post-process-repository.ts
- electron/repositories/project-core-repository.ts
- electron/repositories/review-repository.ts
- electron/repositories/revision-repository.ts
- electron/repositories/summary-repository.ts

</details>



The database layer in Vela provides a structured, persistent storage system for novel projects. It utilizes **SQLite** (via `better-sqlite3`) to manage project metadata, character cards, chapter blueprints, and manuscript versions. The architecture separates raw data storage from business logic through a **Repository Pattern**, ensuring that the Electron main process interacts with data via typed, high-level interfaces.

## 1. Database Lifecycle & Connection

The database lifecycle is tied to the project lifecycle. Each Vela project contains its own SQLite database file located at `.vela/vela.db` within the project directory [electron/database.ts:21-21]().

### Connection Management
The `initProjectDatabase` function is responsible for establishing the connection, enabling performance optimizations like **Write-Ahead Logging (WAL)**, and ensuring foreign key constraints are enforced [electron/database.ts:18-31]().

| Function | Role |
| :--- | :--- |
| `initProjectDatabase(path)` | Opens connection, creates `.vela` folder, and initializes tables [electron/database.ts:18-31](). |
| `closeProjectDatabase()` | Safely closes the `better-sqlite3` instance [electron/database.ts:34-39](). |
| `getProjectDb()` | Provides the current `BetterSqlite3.Database` instance to repositories [electron/database.ts:42-44](). |

**Sources:** [electron/database.ts:1-45]()

## 2. Schema Architecture

The database consists of 11 tables categorized into core configuration, manuscript management, and system telemetry.

### Data Entity Relationship
The following diagram illustrates the relationship between code entities and the SQLite schema.

**Title: Code-to-Schema Entity Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space (Repositories)"
        BC["BlueprintRepository"]
        DR["DraftRepository"]
        CR["CharacterRepository"]
        PR["ProjectCoreRepository"]
        CTR["ContentRepository"]
    end

    subgraph "SQLite Schema Space (Tables)"
        T_BC["blueprints"]
        T_DR["drafts"]
        T_CR["characters"]
        T_PR["project_core"]
        T_CTR["contents"]
        T_REV["revisions"]
        T_LLM["llm_calls"]
    end

    BC -->|manages| T_BC
    DR -->|manages| T_DR
    CR -->|manages| T_CR
    PR -->|manages| T_PR
    CTR -->|manages| T_CTR
    T_DR -->|FK: content_id| T_CTR
    T_REV -->|FK: base_draft_id| T_DR
```
**Sources:** [electron/database.ts:47-165](), [electron/repositories/draft-repository.ts:1-6]()

### Core Tables Summary
| Table | Description | Key Columns |
| :--- | :--- | :--- |
| `project_core` | Project "Ledger" containing genre, worldbuilding, and premise. | `id='main'`, `genre`, `synopsis`, `worldbuilding` |
| `blueprints` | Metadata for chapters (outlines, key events, characters). | `chapter_number` (PK), `title`, `key_events` |
| `characters` | Character cards with "flattened" dynamic states. | `name` (PK), `role`, `cs_location`, `cs_power_level` |
| `contents` | **Unified Content Pool**. Stores all long-form text. | `id` (PK), `body` |
| `drafts` | Manuscript versions. References `contents`. | `id`, `chapter_number`, `content_id` (FK), `status` |
| `revisions` | Branching edits derived from drafts. | `id`, `base_draft_id` (FK), `content_id` (FK) |
| `llm_calls` | Telemetry for AI usage and token tracking. | `model_id`, `prompt_tokens`, `duration_ms` |

**Sources:** [electron/database.ts:47-165]()

## 3. Repository Implementation Details

Repositories provide a typed abstraction over `db.prepare().run()` and `db.prepare().get()` calls.

### 3.1. Content-Centric Storage (The Content Pool)
Vela uses a "normalized" approach for long text. Tables like `drafts`, `revisions`, and `reviews` do not store text directly; they store a `content_id` that points to the `contents` table [electron/repositories/content-repository.ts:1-6]().

**Title: Manuscript Data Flow**
```mermaid
sequenceDiagram
    participant R as "DraftRepository"
    participant C as "ContentRepository"
    participant DB as "sqlite_contents"

    R->>C: create(body_text)
    C->>DB: INSERT INTO contents (body)
    DB-->>C: lastInsertRowid (content_id)
    C-->>R: content_id
    R->>DB: INSERT INTO drafts (..., content_id)
```
**Sources:** [electron/repositories/draft-repository.ts:48-75](), [electron/repositories/content-repository.ts:9-20]()

### 3.2. Project Core Repository
Manages the `project_core` table, which is a singleton (always `id = 'main'`). It handles the transition from database "snake_case" to frontend "camelCase" via `rowToData` [electron/repositories/project-core-repository.ts:5-55]().

*   **Key Function:** `update(data: Partial<ProjectCoreData>)` dynamically builds the SQL `SET` clause based on provided fields to avoid overwriting the entire row [electron/repositories/project-core-repository.ts:102-146]().

### 3.3. Character Repository
The character card system flattens the `currentState` object into columns prefixed with `cs_` (e.g., `cs_location`, `cs_mental_state`) [electron/repositories/character-repository.ts:1-5](). This allows for efficient querying and sorting by role (Protagonist -> Supporting -> Antagonist) using SQL `CASE` statements [electron/repositories/character-repository.ts:71-85]().

### 3.4. Post-Process & Telemetry
*   **PostProcessRepository:** Tracks "Runs" (UUID-based) and "Steps". It includes logic to refresh the `all_critical_passed` status whenever a step is marked as successful [electron/repositories/post-process-repository.ts:118-163]().
*   **LLMHistoryRepository:** Logs every AI interaction. It provides `getStats()` to calculate total token usage and success rates across the project [electron/repositories/llm-repository.ts:3-49]().

## 4. Transaction Management
Repositories utilize `db.transaction()` for operations requiring atomicity, specifically when inserting into the content pool and a metadata table simultaneously.

*   **Draft Creation:** `DraftRepository.create` wraps `ContentRepository.create` and the `drafts` insert in a single transaction [electron/repositories/draft-repository.ts:59-74]().
*   **Batch Upserts:** `BlueprintRepository.upsertMany` and `CharacterRepository.saveAll` use transactions to ensure bulk imports are atomic [electron/repositories/blueprint-repository.ts:128-138](), [electron/repositories/character-repository.ts:171-181]().

**Sources:** [electron/repositories/draft-repository.ts:59-74](), [electron/repositories/blueprint-repository.ts:128-138](), [electron/repositories/character-repository.ts:171-181]()

---

# Page: LLM Provider System

# LLM Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- electron/llm/gemini-provider.ts
- electron/llm/llm-factory.ts
- electron/llm/openai-provider.ts
- electron/llm/provider.interface.ts
- electron/utils/config-utils.ts

</details>



The LLM Provider System is a core backend service within Vela's Electron main process that abstracts various Large Language Model (LLM) APIs behind a unified interface. It manages model profiles, handles request formatting for different protocols (OpenAI and Gemini), and manages real-time streaming of model responses to the renderer process via IPC.

## Architecture Overview

The system follows a factory pattern to decouple the application logic from specific API implementations. The `LLMFactory` selects the appropriate provider based on the `protocol` defined in a `ModelProfile`.

### Provider Class Hierarchy

The `ILLMProvider` interface [electron/llm/provider.interface.ts:24-38]() defines the contract for all implementations.

| Entity | Role |
| :--- | :--- |
| `LLMFactory` | Static utility to instantiate providers based on model configuration. |
| `ILLMProvider` | Interface defining `generate` and `generateStream` methods. |
| `OpenAIProvider` | Implementation for OpenAI-compatible APIs (including DeepSeek, Local LLMs). |
| `GeminiProvider` | Implementation for Google's Gemini API. |

### Data Flow: Renderer to Provider

The following diagram illustrates how a request from the UI (Natural Language Space) translates into code execution and API calls (Code Entity Space).

**Model Request Flow**
```mermaid
graph TD
    subgraph "Renderer Process"
        A["llm-store.ts"] -- "velaAPI.llm.generateStream" --> B["ipc-client.ts"]
    end

    subgraph "Main Process"
        B -- "llm:generate-stream" --> C["LLMController"]
        C -- "LLMFactory.getProvider(profile)" --> D["LLMFactory"]
        D -- "new OpenAIProvider()" --> E["OpenAIProvider"]
        D -- "new GeminiProvider()" --> F["GeminiProvider"]
        
        E -- "fetch(v1/chat/completions)" --> G["External API"]
        F -- "fetch(v1beta/models/...)" --> G
    end

    subgraph "IPC Streaming"
        G -- "SSE Chunks" --> E
        E -- "llm:stream-chunk" --> A
    end
```
Sources: [electron/llm/llm-factory.ts:6-13](), [electron/llm/openai-provider.ts:15-178](), [electron/llm/gemini-provider.ts:21-153]()

## LLM Providers

### OpenAIProvider
The `OpenAIProvider` [electron/llm/openai-provider.ts:4]() handles standard Chat Completion payloads. It includes specialized logic for:
*   **Base URL Construction**: Automatically appends `/v1/chat/completions` if only the base path is provided [electron/llm/openai-provider.ts:5-13]().
*   **Thinking Mode**: Specifically supports DeepSeek-style reasoning by injecting `thinking: { type: 'enabled' }` into the request body [electron/llm/openai-provider.ts:26-28]().
*   **Reasoning Content Extraction**: During streaming, it parses `reasoning_content` and wraps it in `<think>` tags before emitting chunks to the UI [electron/llm/openai-provider.ts:134-140]().

### GeminiProvider
The `GeminiProvider` [electron/llm/gemini-provider.ts:4]() implements the Google Generative AI protocol.
*   **Message Mapping**: Converts standard `role: assistant/user` messages into Gemini's `role: model/user` format and extracts the `system` role into `systemInstruction` [electron/llm/gemini-provider.ts:5-20]().
*   **Streaming Protocol**: Uses the `?alt=sse` query parameter to consume the Gemini stream [electron/llm/gemini-provider.ts:70]().

Sources: [electron/llm/openai-provider.ts:4-178](), [electron/llm/gemini-provider.ts:4-154]()

## Streaming and IPC Events

Streaming is handled asynchronously. When a stream is initiated, the provider communicates back to the renderer using specific IPC events.

| Event Channel | Description | Payload |
| :--- | :--- | :--- |
| `llm:stream-chunk` | Emitted when a new token/text chunk is received. | `string` (the chunk) |
| `llm:stream-done` | Emitted when the stream completes successfully. | `fullText: string`, `usage: TokenUsage` |
| `llm:stream-error` | Emitted if the API call fails or the stream is interrupted. | `string` (error message) |

### Stream Handling Logic
The providers use the `LLMStreamOptions` [electron/llm/provider.interface.ts:10-15]() to pass callbacks (`onChunk`, `onDone`, `onError`). These callbacks are typically mapped to `webContents.send()` calls in the controller layer to bridge to the renderer.

**Code Entity Relationship: Streaming**
```mermaid
classDiagram
    class ILLMProvider {
        <<interface>>
        +generate(model, messages, opts)
        +generateStream(model, messages, opts)
    }
    class OpenAIProvider {
        +buildUrl(baseUrl)
        +generateStream()
    }
    class GeminiProvider {
        -toGeminiContents(messages)
        +generateStream()
    }
    class LLMStreamOptions {
        +AbortSignal signal
        +Function onChunk
        +Function onDone
        +Function onError
    }

    ILLMProvider <|.. OpenAIProvider
    ILLMProvider <|.. GeminiProvider
    ILLMProvider ..> LLMStreamOptions : uses
```
Sources: [electron/llm/provider.interface.ts:10-38](), [electron/llm/openai-provider.ts:68-177](), [electron/llm/gemini-provider.ts:67-153]()

## Configuration and Persistence

Vela stores global configuration and model profiles in the user's home directory.

### Global Config (`~/.vela/`)
The `config-utils.ts` module manages the lifecycle of the configuration directory [electron/utils/config-utils.ts:6-19]().

*   **`~/.vela/config.json`**: Stores `GlobalConfig` including theme, font settings, and proxy configuration [electron/utils/config-utils.ts:37, 41-53]().
*   **`~/.vela/models.json`**: Stores an array of `ModelProfile` objects, which include `apiKey`, `baseUrl`, `modelName`, and `protocol` [electron/utils/config-utils.ts:38]().
*   **`~/.vela/prompts/`**: Directory for custom prompt templates [electron/utils/config-utils.ts:11]().

### Model Profiles
A `ModelProfile` (defined in `src/shared/ipc-channels.ts`) contains the necessary metadata for the `LLMFactory` to route requests:
1.  `protocol`: Either `'openai'` or `'gemini'`.
2.  `baseUrl`: The API endpoint.
3.  `apiKey`: The authentication token.
4.  `maxTokens` / `temperature`: Default generation parameters for that specific model.

Sources: [electron/utils/config-utils.ts:6-53](), [electron/llm/llm-factory.ts:7-12]()

---

# Page: Knowledge Base & RAG Pipeline

# Knowledge Base & RAG Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- electron/controllers/kb-controller.ts
- electron/embedding.ts
- electron/knowledge-base.ts
- electron/vector-store.ts

</details>



The Knowledge Base (KB) system in Vela provides a local Retrieval-Augmented Generation (RAG) pipeline. It allows users to import reference materials (research notes, world-building documents, or existing novels) and enables the AI Agent to retrieve relevant context during the writing process [electron/knowledge-base.ts:1-10](). The system supports both semantic vector search and BM25 Full-Text Search (FTS) using a local embedded database [electron/vector-store.ts:4-9]().

## System Architecture

The pipeline is structured into three layers:
1.  **Orchestration Layer (`knowledge-base.ts`)**: Manages the high-level logic for document ingestion, folder scanning, and multi-modal retrieval [electron/knowledge-base.ts:4-16]().
2.  **Service Layer (`embedding.ts`)**: Handles text preprocessing (chunking) and communication with remote Embedding APIs (OpenAI or Gemini) [electron/embedding.ts:4-9]().
3.  **Storage Layer (`vector-store.ts`)**: Wraps **LanceDB** to provide persistent storage for text chunks, metadata, and high-dimensional vectors [electron/vector-store.ts:4-10]().

### Data Flow: Document Ingestion

The following diagram illustrates the flow from a raw file on disk to a searchable record in LanceDB.

**Document Ingestion Pipeline**
```mermaid
graph TD
    subgraph "Renderer Process"
        UI["KnowledgePanel UI"] -- "kb:import-document" --> IPC["IPC Main"]
    end

    subgraph "Main Process: Orchestration"
        KB["knowledge-base.ts"] -- "1. Read File" --> FS["node:fs"]
        KB -- "2. Chunk" --> EB["embedding.ts: chunkText"]
        KB -- "3. Vectorize (Optional)" --> EB2["embedding.ts: generateEmbeddings"]
    end

    subgraph "External APIs"
        EB2 -- "HTTPS" --> OpenAI["OpenAI /embeddings"]
        EB2 -- "HTTPS" --> Gemini["Gemini :batchEmbedContents"]
    end

    subgraph "Storage: LanceDB"
        KB -- "4. Store" --> VS["vector-store.ts: addChunks"]
        VS -- "Insert" --> T1["'chunks' Table"]
        VS -- "Insert" --> T2["'documents' Table"]
        VS -- "Index" --> FTS["BM25 FTS Index"]
    end

    IPC --> KB
```
Sources: [electron/controllers/kb-controller.ts:33-40](), [electron/knowledge-base.ts:49-98](), [electron/embedding.ts:111-162](), [electron/vector-store.ts:98-218]()

## Text Chunking & Embedding

### Chunking Logic
To ensure context fits within LLM window limits and maintains semantic coherence, the `chunkText` function implements a paragraph-aware splitting strategy:
*   **Paragraph Splitting**: It first splits text by double newlines `\n\s*\n` [electron/embedding.ts:117-117]().
*   **Sentence Refinement**: If a paragraph exceeds `maxChars` (default 500), it splits by punctuation (`。！？.!?`) [electron/embedding.ts:124-130]().
*   **Overlap**: A sliding window of `overlap` (default 50 chars) is maintained between chunks to preserve context at boundaries [electron/embedding.ts:136-151]().

### Embedding Providers
Vela supports two embedding protocols via the `generateEmbeddings` interface [electron/embedding.ts:85-89]():
*   **OpenAI**: Uses `text-embedding-3-small` (default) via the `/embeddings` endpoint [electron/embedding.ts:14-45]().
*   **Gemini**: Uses `text-embedding-004` via the `:batchEmbedContents` endpoint, supporting batches up to 100 [electron/embedding.ts:48-82]().

Sources: [electron/embedding.ts:85-162]()

## Vector Storage (LanceDB)

Vela uses **LanceDB**, an embedded vector database that stores data in the Apache Arrow format. The storage is located within the project directory at `{projectPath}/.vela/lancedb/` [electron/vector-store.ts:9-10]().

### Schema Definition
The system maintains two primary tables:
1.  **`chunks`**: Stores the actual text segments and their vectors.
2.  **`documents`**: Stores file-level metadata for management.

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `Utf8` | Unique UUID for the chunk [electron/vector-store.ts:114-114](). |
| `docId` | `Utf8` | Reference to the parent document [electron/vector-store.ts:115-115](). |
| `text` | `Utf8` | The raw text content [electron/vector-store.ts:117-117](). |
| `vector` | `FixedSizeList<F32>` | 2048-dimension vector (optional) [electron/vector-store.ts:133-134](). |
| `chapterNumber`| `Int32` | Optional metadata for scoped retrieval [electron/vector-store.ts:139-139](). |

Sources: [electron/vector-store.ts:112-146]()

## Retrieval Strategy

The `searchKnowledge` function provides a hybrid retrieval mechanism [electron/knowledge-base.ts:109-133]().

### Hybrid Search Logic
1.  **Vector Search**: If an embedding model is configured, the query is vectorized and a nearest-neighbor search is performed [electron/knowledge-base.ts:120-130]().
2.  **FTS Search**: A BM25 Full-Text Search is executed against the `text` column [electron/knowledge-base.ts:132-132]().
3.  **Scoped Search**: Users can limit search to specific chapters (e.g., "Search background info for chapters 5-10") using the `chapterScope` parameter, which translates to a SQL-like `WHERE` clause in LanceDB [electron/knowledge-base.ts:115-132]().

**Retrieval Data Flow**
```mermaid
sequenceDiagram
    participant Agent as Agent / UI
    participant KB as knowledge-base.ts
    participant EB as embedding.ts
    participant LDB as vector-store.ts (LanceDB)

    Agent->>KB: searchKnowledge(query, scope)
    alt Has API Key
        KB->>EB: generateEmbeddings(query)
        EB-->>KB: queryVector
        KB->>LDB: storeSearchWithScope(queryVector, queryText)
    else FTS Only
        KB->>LDB: storeSearchWithScope(undefined, queryText)
    end
    LDB->>LDB: Apply Scope Filter (chapterNumber)
    LDB-->>KB: TopK Results (Text + Score)
    KB-->>Agent: SearchResult[]
```
Sources: [electron/knowledge-base.ts:109-133](), [electron/controllers/kb-controller.ts:58-79]()

## Maintenance & Backfill

Since embedding APIs cost tokens, Vela allows "FTS-only" imports when no API key is present. To upgrade these documents later, the system provides a **Backfill** mechanism.

*   **`getVectorlessCount`**: Scans the `chunks` table for records where the `vector` column is null [electron/controllers/kb-controller.ts:99-103]().
*   **`backfillVectors`**: 
    1.  Fetches all chunks without vectors [electron/knowledge-base.ts:257-259]().
    2.  Batches them for remote embedding calls [electron/knowledge-base.ts:264-272]().
    3.  Updates the LanceDB records with the new vectors using `update` operations [electron/vector-store.ts:360-375]().

Sources: [electron/knowledge-base.ts:251-285](), [electron/vector-store.ts:348-378]()

---

# Page: MCP (Model Context Protocol) Integration

# MCP (Model Context Protocol) Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- electron/mcp/mcp-ipc-bridge.ts
- electron/mcp/mcp-manager.ts

</details>



The MCP subsystem in Vela allows the IDE to connect to external Model Context Protocol servers, enabling the AI to interact with third-party tools and resources. This implementation is designed to be compatible with the **Claude Desktop configuration format**, allowing users to leverage existing MCP ecosystems (e.g., Google Search, Brave Search, local filesystem tools) within the Vela writing environment.

## Subsystem Architecture

The MCP integration spans the Electron main process (for lifecycle and process management) and the React renderer process (for UI and tool invocation).

### Core Components

| Component | Location | Responsibility |
| :--- | :--- | :--- |
| `MCPManagerImpl` | `electron/mcp/mcp-manager.ts` | Manages child processes (stdio), JSON-RPC communication, and server state. |
| `registerMCPHandlers` | `electron/mcp/mcp-ipc-bridge.ts` | Exposes MCP management functions to the renderer via Electron IPC. |
| `useMCPStore` | `src/store/mcp-store.ts` | Frontend state management for active servers, available tools, and connection statuses. |

### Data Flow: Tool Invocation

The following diagram illustrates how a tool call initiated in the UI travels through the system to an external MCP server.

**MCP Tool Execution Flow**
```mermaid
sequenceDiagram
    participant UI as "Renderer (React UI)"
    participant Store as "mcp-store.ts [useMCPStore]"
    participant Bridge as "mcp-ipc-bridge.ts [registerMCPHandlers]"
    participant Mgr as "mcp-manager.ts [MCPManagerImpl]"
    participant Srv as "External MCP Server (stdio)"

    UI->>Store: callTool(serverId, toolName, args)
    Store->>Bridge: IPC: mcp:call-tool
    Bridge->>Mgr: mcpManager.callTool(...)
    Mgr->>Mgr: Generate JSON-RPC request (id: N)
    Mgr->>Srv: Write to stdin: {"jsonrpc":"2.0","id":N,"method":"tools/call",...}
    Srv-->>Mgr: Read from stdout: {"jsonrpc":"2.0","id":N,"result":{...}}
    Mgr->>Bridge: Return result
    Bridge->>Store: IPC Response
    Store-->>UI: Update State / Return Result
```
**Sources:** [electron/mcp/mcp-manager.ts:66-70](), [electron/mcp/mcp-ipc-bridge.ts:66-69](), [src/store/mcp-store.ts:133-140]()

---

## Main Process: Connection Management

The `MCPManagerImpl` class is the central authority for managing MCP server lifecycles. It currently supports the `stdio` transport protocol by spawning servers as child processes.

### Key Functions
- **`loadConfig(configPath)`**: Reads a JSON file (defaulting to `~/.vela/mcp_config.json`) and parses server definitions [electron/mcp/mcp-manager.ts:119-144]().
- **`connect(config)`**: Initializes a connection. If the transport is `stdio`, it triggers `connectStdio` [electron/mcp/mcp-manager.ts:149-194]().
- **`connectStdio(runtime)`**: Uses `child_process.spawn` to start the server and pipes `stdin`/`stdout` for JSON-RPC communication [electron/mcp/mcp-manager.ts:197-233]().
- **`initializeSession(runtime)`**: Performs the standard MCP handshake (`initialize` method) to negotiate capabilities [electron/mcp/mcp-manager.ts:285-310]().
- **`discoverTools(runtime)`**: Calls `tools/list` on the server to populate the available toolset for the AI [electron/mcp/mcp-manager.ts:313-332]().

### Connection Runtime State
The manager maintains a `Map<string, MCPServerRuntime>` to track the health and buffers of active servers.

**MCP Entity Mapping**
```mermaid
classDiagram
    class MCPServerConfig {
        +string id
        +string name
        +transport "stdio" | "sse"
        +string command
        +string[] args
    }

    class MCPServerRuntime {
        +MCPConnectionStatus status
        +ChildProcess process
        +MCPToolDesc[] tools
        +Map pendingRequests
        +string buffer
    }

    class MCPManagerImpl {
        -Map servers
        +loadConfig()
        +connect()
        +callTool()
    }

    MCPManagerImpl "1" *-- "many" MCPServerRuntime : manages
    MCPServerRuntime "1" o-- "1" MCPServerConfig : configured by
```
**Sources:** [electron/mcp/mcp-manager.ts:21-36](), [electron/mcp/mcp-manager.ts:73-89](), [electron/mcp/mcp-manager.ts:93-94]()

---

## IPC Bridge

The bridge in `mcp-ipc-bridge.ts` acts as the glue between the privileged main process and the renderer. It registers handlers for the following channels:

| IPC Channel | Manager Method | Description |
| :--- | :--- | :--- |
| `mcp:load-config` | `mcpManager.loadConfig` | Loads the server list from disk. |
| `mcp:connect` | `mcpManager.connect` | Starts a specific server process. |
| `mcp:list-tools` | `mcpManager.getAllTools` | Aggregates tools from all connected servers. |
| `mcp:call-tool` | `mcpManager.callTool` | Executes a tool call and returns the JSON result. |

**Sources:** [electron/mcp/mcp-ipc-bridge.ts:15-82]()

---

## Renderer Store: `mcp-store.ts`

The frontend state is managed via Zustand in `useMCPStore`. This store is responsible for:
1.  **Orchestration**: Triggering config loads and connections on application startup.
2.  **State Synchronization**: Keeping the UI updated with server statuses (`connected`, `error`, etc.).
3.  **Tool Availability**: Providing a flattened list of all available MCP tools to the `AgentEngine` for inclusion in LLM prompts.

### Initialization Logic
Upon initialization, the store calls `loadConfigs()`, which invokes the IPC handler to read the local config file [src/store/mcp-store.ts:61-75](). Users can then toggle connections for individual servers, which updates the `servers` map in the store [src/store/mcp-store.ts:77-100]().

**Sources:** [src/store/mcp-store.ts:13-58](), [src/store/mcp-store.ts:117-131]()

---

## Implementation Details

### JSON-RPC Message Handling
Since `stdio` is stream-based, `MCPManagerImpl` implements a message buffer logic. It splits incoming data by newlines (`\n`) and attempts to parse each line as a JSON-RPC object [electron/mcp/mcp-manager.ts:236-252]().

### Request Correlation
To handle asynchronous tool calls, the manager uses a `nextRequestId` counter and a `pendingRequests` Map. When a request is sent, a `Promise` is created and its `resolve`/`reject` functions are stored in the map, keyed by the request ID. When a response arrives with a matching ID, the corresponding promise is settled [electron/mcp/mcp-manager.ts:255-270]().

**Sources:** [electron/mcp/mcp-manager.ts:83-88](), [electron/mcp/mcp-manager.ts:355-384]()

---

# Page: Frontend State Management (Zustand Stores)

# Frontend State Management (Zustand Stores)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/App.tsx

</details>



Vela utilizes **Zustand** as its primary state management library in the renderer process. The architecture follows a layered, multi-store approach where each store is responsible for a specific domain of the IDE (e.g., project lifecycle, LLM interactions, or UI layout). These stores interact with the Electron main process via IPC and communicate with each other through a centralized event bus to maintain decoupling.

### Store Architecture Overview

The stores are initialized during the application bootstrap in `App.tsx` [src/App.tsx:51-65](). This initialization sequence ensures that themes, LLM configurations, and project metadata are loaded before the UI renders.

The following diagram illustrates the relationship between the UI components, the Zustand stores, and the underlying services.

**Store Interaction Map**
```mermaid
graph TD
    subgraph "UI Layer (React)"
        [App.tsx] --> [EditorArea.tsx]
        [App.tsx] --> [Sidebar.tsx]
        [App.tsx] --> [AIPanel.tsx]
    end

    subgraph "State Layer (Zustand Stores)"
        [useLayoutStore]
        [useProjectStore]
        [useEditorStore]
        [useLLMStore]
        [useWorkflowStore]
        [useAgentStore]
    end

    subgraph "Service & IPC Layer"
        [ipc-client.ts]
        [globalEventBus.ts]
        [project-service.ts]
    end

    [App.tsx] -- "selects state" --> [useLayoutStore]
    [App.tsx] -- "calls init" --> [useLLMStore]
    [App.tsx] -- "calls init" --> [useProjectStore]
    
    [useProjectStore] -- "invokes" --> [ipc-client.ts]
    [useWorkflowStore] -- "emits/listens" --> [globalEventBus.ts]
    [project-service.ts] -- "syncs" --> [useProjectStore]

    style [useLayoutStore] stroke-dasharray: 5 5
    style [useProjectStore] stroke-dasharray: 5 5
```
Sources: [src/App.tsx:3-8](), [src/App.tsx:51-65](), [src/shared/event-bus.ts:1-10]()

### Layered Store Categories

The state management is divided into three functional groups, each detailed in its respective child page.

#### 1. Core IDE Infrastructure
This group manages the foundational state required to run the IDE. It handles the filesystem abstraction, the tabbed editor interface, and the visibility of various UI panels.
*   **Project Store**: Manages `openProject`, `createProject`, and the hierarchical file tree.
*   **Editor Store**: Tracks open tabs, `EditorTab` types, and "dirty" (unsaved) states.
*   **Layout Store**: Controls `sidebarOpen`, `aiPanelOpen`, and specific view states like `rightView`.

For details, see **[Project & Editor Stores](#3.1)**.

#### 2. AI & Execution Engines
These stores manage the "intelligence" of Vela. They handle asynchronous communication with LLM providers and track the progress of complex multi-step writing workflows.
*   **LLM Store**: Handles model selection, token usage tracking, and `generateStream` calls.
*   **Workflow Store**: Manages `WorkflowRun` and `WorkflowStep` objects, supporting concurrent execution and step-by-step debugging.
*   **Agent & MCP Stores**: Tracks `AgentConversation` history and manages connections to Model Context Protocol (MCP) servers.

For details, see **[LLM, Workflow & Agent Stores](#3.2)**.

#### 3. Content & Personalization
This group focuses on the creative data and the visual appearance of the application.
*   **Character Store**: Manages character cards and snapshots used for AI context.
*   **Draft Store**: Lists and finalizes novel drafts.
*   **Theme Store**: Injects CSS variables and manages the transition between light, dark, galaxy, and paper themes.

For details, see **[Character, Draft & Theme Stores](#3.3)**.

### Global Coordination
While stores manage local state, the `globalEventBus` [src/shared/event-bus.ts:26-26]() is used to decouple services from the UI. For example, when a workflow completes, the `WorkflowStore` doesn't directly trigger a UI toast; instead, it emits an event that `App.tsx` listens for to display an `actionToast` [src/App.tsx:68-77]().

**Entity Mapping: UI to State**
| UI Component | Primary Store | Key State/Action |
| :--- | :--- | :--- |
| `TitleBar` | `useLayoutStore` | `toggleSidebar` |
| `EditorArea` | `useEditorStore` | `activeTabId`, `closeTab` |
| `AIPanel` | `useAgentStore` | `messages`, `sendMessage` |
| `StatusBar` | `useLLMStore` | `totalTokens`, `selectedModel` |

Sources: [src/App.tsx:33-49](), [src/App.tsx:135-163](), [src/shared/event-bus.ts:1-10]()

---

# Page: Project & Editor Stores

# Project & Editor Stores

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- electron/controllers/project-controller.ts
- src/App.tsx
- src/components/editor/NovelConfigEditor.tsx

</details>



The frontend state management in Vela is built on **Zustand**, providing a reactive and centralized way to manage the project lifecycle, file editing, and UI layout. These stores bridge the gap between the React UI and the Electron IPC layer, ensuring that state transitions (like opening a project or switching tabs) are synchronized across the application.

## 1. Project Store (`project-store.ts`)

The `useProjectStore` is the central authority for the currently active project. It manages the project's metadata, the file tree structure, and the core novel configuration.

### Implementation Details
The store handles the lifecycle of a project from creation to persistence. It interacts directly with the `ProjectController` via IPC to perform disk operations and database updates.

*   **Project Lifecycle**: When `openProject` is called, it invokes `project:open` [src/stores/project-store.ts:83-84](). Upon success, it updates the `currentProject` state and triggers a file tree refresh [src/stores/project-store.ts:91-92]().
*   **File Tree Management**: The `refreshFileTree` function calls `fs:list-files` [src/stores/project-store.ts:145-146]() to build a hierarchical representation of the project directory, which is then used by the Sidebar to render the project structure.
*   **Novel Configuration**: The `novelConfig` object within the project state defines the creative parameters of the book (genre, POV, etc.). Updates are made via `updateNovelConfig` [src/stores/project-store.ts:114-118]() and persisted using `saveProject`, which invokes `project:save` [src/stores/project-store.ts:125-126]().

### Project Data Flow
The following diagram illustrates how a project is initialized and how data flows from the UI through the store to the Electron Main process.

**Diagram: Project Initialization & Persistence Flow**
```mermaid
sequenceDiagram
    participant UI as "NovelConfigEditor.tsx"
    participant Store as "useProjectStore (Zustand)"
    participant IPC as "ipc-client.ts"
    participant Main as "project-controller.ts"
    participant DB as "ProjectCoreRepository"

    UI->>Store: updateNovelConfig({ genre: "Sci-Fi" })
    Store->>Store: Update local state
    UI->>Store: saveProject()
    Store->>IPC: invoke("project:save", id, data)
    IPC->>Main: handle("project:save")
    Main->>DB: update({ genre: "Sci-Fi" })
    DB-->>Main: Success
    Main-->>IPC: { success: true }
    IPC-->>Store: Result
    Store->>UI: Update saving status
```
*Sources: [src/stores/project-store.ts:114-128](), [electron/controllers/project-controller.ts:141-179](), [src/components/editor/NovelConfigEditor.tsx:41-58]()*

## 2. Editor Store (`editor-store.ts`)

The `useEditorStore` manages the "Main Stage" of the IDE. It tracks open tabs, the active file, and whether files have unsaved changes ("dirty" state).

### Tab Management
Vela uses a tabbed interface where each tab represents a specific entity: a prose file, a character card, or a project configuration panel.

*   **EditorTab Types**: Defined as `EditorTab`, containing `id`, `path`, `title`, `type` (e.g., 'prose', 'character', 'config'), and `content` [src/stores/editor-store.ts:15-25]().
*   **Opening Files**: The `openFile` function checks if a tab already exists for the given path. If so, it switches to it; otherwise, it creates a new tab and fetches content via `fs:read-file` [src/stores/editor-store.ts:60-75]().
*   **Dirty Tracking**: The store maintains a `dirtyPaths` Set. When a user edits content, the path is added to this set [src/stores/editor-store.ts:105-108](). The `saveFile` function clears the dirty flag after a successful `fs:write-file` IPC call [src/stores/editor-store.ts:115-125]().

### Editor Entity Mapping
This diagram bridges the visual concept of "Tabs" to the underlying code structures and IPC channels.

**Diagram: Editor Tab & Content Resolution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserClick["User clicks 'Chapter 1.md' in Sidebar"]
        TabUI["Active Tab Header"]
    end

    subgraph "Code Entity Space"
        Store["useEditorStore"]
        TabObject["EditorTab { id, path, type: 'prose' }"]
        IPC_Read["ipc.invoke('fs:read-file')"]
        IPC_Write["ipc.invoke('fs:write-file')"]
    end

    UserClick -->|calls openFile| Store
    Store -->|creates| TabObject
    TabObject -->|triggers| IPC_Read
    TabUI -->|observes activeTabId| Store
    Store -->|on save| IPC_Write
```
*Sources: [src/stores/editor-store.ts:45-80](), [src/stores/editor-store.ts:110-130]()*

## 3. Layout Store (`layout-store.ts`)

The `useLayoutStore` manages the visibility and state of the IDE's panels. It controls the four-pane layout (Sidebar, Editor, AI Panel, Bottom Panel).

### Panel Visibility & State
The store provides boolean flags and setter functions to toggle various UI components:
*   **Sidebar**: `sidebarOpen` [src/stores/layout-store.ts:28]().
*   **AI Panels**: Controls both `aiPanelOpen` and `rightView` (switching between 'agent' and 'ai-output') [src/stores/layout-store.ts:30-31]().
*   **Modals**: Manages visibility for `settingsOpen`, `newProjectOpen`, and `exportOpen` [src/stores/layout-store.ts:33-36]().

### Integration with `App.tsx`
The `App.tsx` component subscribes to these state variables to conditionally render panels within the `react-resizable-panels` layout [src/App.tsx:34-47](). For example, the `aiPanelOpen` flag determines if the right-side `Panel` and `PanelResizeHandle` are injected into the DOM [src/App.tsx:154-163]().

| Feature | State Property | Function |
| :--- | :--- | :--- |
| Sidebar Toggle | `sidebarOpen` | `toggleSidebar()` |
| AI Panel View | `rightView` | `openRightPanel(view)` |
| New Project Modal | `newProjectOpen` | `openNewProject()` |
| Bottom Panel | `bottomPanelOpen` | `toggleBottomPanel()` |

*Sources: [src/stores/layout-store.ts:10-60](), [src/App.tsx:135-163]()*

## Summary of Store Responsibilities

| Store | Primary Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| **Project** | Project Lifecycle & FS Sync | `currentProject`, `openProject()`, `refreshFileTree()` |
| **Editor** | Tab State & Dirty Tracking | `tabs`, `activeTabId`, `openFile()`, `saveFile()` |
| **Layout** | UI Shell & Panel Visibility | `sidebarOpen`, `aiPanelOpen`, `openRightPanel()` |

*Sources: [src/stores/project-store.ts:10-40](), [src/stores/editor-store.ts:10-40](), [src/stores/layout-store.ts:5-25]()*

---

# Page: LLM, Workflow & Agent Stores

# LLM, Workflow & Agent Stores

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- electron/controllers/llm-controller.ts
- electron/llm/llm-factory.ts

</details>



This page details the frontend state management for Vela's AI capabilities, covering model orchestration, multi-step workflow execution, and autonomous agent reasoning. These stores act as the bridge between the React UI and the Electron main process controllers.

## LLM Store (`llm-store.ts`)

The `llm-store.ts` manages the lifecycle of Large Language Model (LLM) interactions, including model configuration, generation requests, and token usage tracking. It communicates with the main process via the `llm` IPC channel.

### Model Configuration & Selection
The store maintains a list of `ModelProfile` objects, which define the protocol (OpenAI or Gemini), API keys, endpoints, and default parameters like temperature and max tokens.

*   **Initialization**: Fetches models and the default model ID from the main process on load.
*   **Provider Routing**: The main process uses `LLMFactory` to instantiate either an `OpenAIProvider` or `GeminiProvider` based on the `ModelProfile.protocol` [electron/llm/llm-factory.ts:6-13]().

### Generation Lifecycle
The store supports both atomic generation and streaming.

| Method | Description | Implementation Detail |
| :--- | :--- | :--- |
| `generate` | Standard request/response for structured data or short completions. | Calls `ipcRenderer.invoke('llm:generate', ...)` [electron/controllers/llm-controller.ts:42-58](). |
| `generateStream` | Real-time streaming for prose or long agent responses. | Uses a `requestId` to map incoming `llm:stream-chunk` events to the correct UI component [electron/controllers/llm-controller.ts:60-90](). |
| `cancel` | Aborts an active stream using an `AbortController`. | Maps `requestId` to a stored `AbortController` in the main process [electron/controllers/llm-controller.ts:92-100](). |

### Token Tracking
The store tracks usage statistics returned by providers in the `onDone` callback [electron/controllers/llm-controller.ts:79-82](). This data includes `promptTokens`, `completionTokens`, and `totalTokens`.

**Sources:** [electron/controllers/llm-controller.ts:1-183](), [electron/llm/llm-factory.ts:1-14]()

---

## Workflow Store (`workflow-store.ts`)

The `workflow-store.ts` manages the execution of complex, multi-step AI writing tasks. It tracks the progress of `WorkflowRun` objects and their constituent `WorkflowStep` entries.

### Concurrency and State
The store is designed to handle multiple concurrent workflow runs (e.g., generating a chapter while simultaneously updating character cards).

*   **WorkflowRun**: Represents a single execution instance of a `WorkflowDefinition`.
*   **WorkflowStep**: Individual units of work within a run (e.g., "Generate Outline", "Expand Prose").
*   **Step-Mode**: A configuration where workflows pause after each step to allow user review or manual intervention before proceeding.

### Data Flow: Workflow Execution
The following diagram illustrates how the `workflow-store.ts` interacts with the execution engine.

**Workflow Execution Sequence**
```mermaid
sequenceDiagram
    participant UI as "WorkflowUI (React)"
    participant WS as "workflow-store.ts"
    participant WE as "WorkflowEngine (Main)"
    participant DB as "SQLite (post_process_runs)"

    UI->>WS: startWorkflow(definitionId, params)
    WS->>WE: invoke("workflow:start", ...)
    WE->>DB: INSERT INTO post_process_runs
    WE-->>WS: emit("workflow:update", runState)
    WS->>WS: updateState(runId, runState)
    WS-->>UI: Re-render Progress Bar
    
    loop Every Step
        WE->>WE: executeStep(stepId)
        WE-->>WS: emit("workflow:step-complete", stepResult)
        WS->>WS: updateStepStatus(stepId, "completed")
    end
```
**Sources:** [electron/controllers/llm-controller.ts:1-5]() (Note: Workflow logic is primarily in main process controllers and the store mirrors this state).

---

## Agent Store (`agent-store.ts`)

The `agent-store.ts` manages the state of the conversational AI Agent. It handles message history, tool initialization, and the ReAct (Reasoning + Acting) loop state.

### Agent Conversation Model
The store maintains a collection of `AgentConversation` objects. Each conversation contains an array of `AgentMessage` objects.
*   **Role Management**: Messages are tagged as `user`, `assistant`, `thought` (for internal reasoning), or `tool` (for tool execution results).
*   **Tool Initialization**: Before invoking the agent, the store ensures the necessary `mcp-store` tools are available and registered.

### The ReAct Loop Invocation
The agent doesn't just generate text; it enters a loop of reasoning and acting. The store tracks the "Busy" state while the agent is iterating through tool calls.

**Agent Reasoning & Tool Execution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Query: 'Update character X'"]
        AgentThought["Assistant Thought: 'I need to use write-file tool'"]
    end

    subgraph "Code Entity Space"
        AgentStore["agent-store.ts"]
        AgentEngine["agent-engine.ts"]
        ToolRegistry["tool-registry.ts"]
        WriteFile["Tool: write-file"]
    end

    UserQuery --> AgentStore
    AgentStore --> AgentEngine
    AgentEngine --> AgentThought
    AgentThought --> ToolRegistry
    ToolRegistry --> WriteFile
    WriteFile --> AgentEngine
    AgentEngine -- "Result" --> AgentStore
```

**Sources:** [electron/controllers/llm-controller.ts:42-60]() (Context: Agent uses the LLM controller for its core reasoning cycles).

---

## MCP Store (`mcp-store.ts`)

The `mcp-store.ts` manages the Model Context Protocol (MCP) integration, allowing the AI to access external tools and resources (like the local filesystem or external APIs).

### Integration with LLM and Agent
The `mcp-store.ts` acts as a registry that the `agent-store.ts` queries to populate the toolset available to the LLM.

1.  **Server Discovery**: Tracks active MCP servers (stdio or SSE).
2.  **Tool Listing**: Aggregates tools provided by all connected MCP servers.
3.  **Tool Call Routing**: When an LLM generates a `tool_call`, the `mcp-store.ts` routes the request through the `mcp-ipc-bridge.ts` to the correct external process.

**Entity Mapping: MCP Integration**
```mermaid
graph LR
    subgraph "Frontend Stores"
        AS["agent-store.ts"]
        MS["mcp-store.ts"]
    end

    subgraph "Electron Main"
        MIB["mcp-ipc-bridge.ts"]
        MM["mcp-manager.ts"]
    end

    subgraph "External"
        MCPServer["External MCP Server (Node/Python)"]
    end

    AS -- "Get Available Tools" --> MS
    MS -- "Invoke Tool" --> MIB
    MIB -- "Request" --> MM
    MM -- "stdio/SSE" --> MCPServer
```

**Sources:** [electron/controllers/llm-controller.ts:1-41]() (Note: LLM controller provides the underlying transport for MCP-related reasoning).

---

# Page: Character, Draft & Theme Stores

# Character, Draft & Theme Stores

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .storybook/preview.ts
- electron/repositories/character-repository.ts
- electron/repositories/draft-repository.ts

</details>



This page documents the state management systems for character entities, manuscript drafts, and the application's visual appearance. These stores manage the lifecycle of creative assets and UI state, leveraging a decoupled event-driven architecture to synchronize between the renderer and the Electron main process.

## 1. Character Store

The `character-store.ts` manages the "Character Cards" (角色卡) within a project. It handles CRUD operations and supports "State Snapshots," which track character attributes (location, power level, etc.) as they evolve through specific chapters.

### Implementation Details
The store interfaces with the `CharacterRepository` in the main process via IPC. A key feature is the "flattened" data structure: while the frontend uses a nested `CharacterData` object, the database schema flattens the `currentState` fields into columns prefixed with `cs_` to avoid large JSON blobs [electron/repositories/character-repository.ts:5-17]().

### Key Functions
- **`upsertCharacter`**: Handles both creation and updates. It triggers a refresh of the local state and persists changes to the SQLite `characters` table [electron/repositories/character-repository.ts:115-168]().
- **`getAll`**: Retrieves characters sorted by narrative importance (Protagonist → Supporting → Antagonist → Minor) [electron/repositories/character-repository.ts:70-88]().
- **`updateState`**: Specifically updates the dynamic attributes of a character, typically called by the AI post-processing pipeline after a chapter is written [electron/repositories/character-repository.ts:192-212]().

### Data Flow: Character CRUD
The following diagram illustrates how character data moves from the UI through the store to the persistent database.

Title: Character Data Persistence Flow
```mermaid
graph TD
    subgraph "Renderer Process"
        UI["CharacterEditor.tsx"] -- "calls" --> CS["character-store.ts"]
        CS -- "velaAPI.db.upsertCharacter" --> IPC["IPC Bridge"]
    end

    subgraph "Main Process"
        IPC -- "invokes" --> CR["CharacterRepository.upsert"]
        CR -- "SQL INSERT/UPDATE" --> DB[("SQLite: characters table")]
    end
    
    DB -.->|"rowToData()"| CR
    CR -.->|"CharacterData"| CS
    CS -.->|"state.characters"| UI
```
Sources: [electron/repositories/character-repository.ts:20-34](), [electron/repositories/character-repository.ts:115-126]()

---

## 2. Draft Store

The `draft-store.ts` manages the manuscript lifecycle. In Vela, a "Draft" is a specific version of a chapter. The system distinguishes between "Draft Metadata" (version, word count, status) and "Draft Content" (the actual text).

### Content Linking
Drafts do not store text directly in the `drafts` table. Instead, they hold a `content_id` that points to the `contents` table [electron/repositories/draft-repository.ts:4-6](). This allows for efficient versioning and reduces data redundancy when generating multiple revisions.

### Key States
- **`listByChapter`**: Fetches all versions for a specific chapter number [electron/repositories/draft-repository.ts:78-87]().
- **`finalized`**: A status indicating the draft is the "Gold Master" for that chapter. The system uses `getMaxFinalizedChapter` to determine the current progress of the novel [electron/repositories/draft-repository.ts:151-160]().
- **`wordCount`**: Tracked per draft to provide progress analytics in the `DraftBoxGroup` UI.

### Logic: Creating a New Version
When a user (or AI) rewrites a chapter, the store calls `DraftRepository.create`, which performs a transaction:
1. Create a new entry in the `contents` table.
2. Create a new entry in the `drafts` table with an incremented `version` number [electron/repositories/draft-repository.ts:48-75]().

Sources: [electron/repositories/draft-repository.ts:11-26](), [electron/repositories/draft-repository.ts:59-72]()

---

## 3. Theme Store

The `theme-store.ts` manages the visual appearance of the IDE. It supports four primary themes: `light`, `galaxy`, `paper`, and `dark`.

### Implementation & CSS Injection
The store maintains a `theme` state. When the theme changes, it injects the corresponding class name into the application's root element. This triggers a cascade of CSS variable updates defined in the design system (`src/tokens/index.ts`).

| Theme Name | Background Color | Use Case |
| :--- | :--- | :--- |
| **Light** | `#F7F9FC` | Default high-contrast environment [.storybook/preview.ts:17]() |
| **Galaxy** | `#0A1628` | Deep blue, low-light writing [.storybook/preview.ts:18]() |
| **Paper** | `#F5F0E8` | Warm tint for long-form reading [.storybook/preview.ts:19]() |
| **Dark** | `#1E1E1E` | Standard dark mode [.storybook/preview.ts:20]() |

### Storybook Integration
The theme system is mirrored in Storybook via `preview.ts`, allowing developers to toggle themes in the toolbar to verify component styles [.storybook/preview.ts:40-52]().

Sources: [.storybook/preview.ts:4-22](), [.storybook/preview.ts:31-38]()

---

## 4. Event Bus & Store Decoupling

Vela uses a shared `event-bus.ts` (often referred to as the `globalEventBus`) to decouple long-running services (like the AI Workflow Engine) from the UI stores.

### Communication Pattern
Instead of a service directly calling `characterStore.refresh()`, it emits an event. The stores subscribe to these events to update their internal state.

Title: Event-Driven State Synchronization
```mermaid
sequenceDiagram
    participant W as WorkflowEngine
    participant EB as EventBus
    participant DS as DraftStore
    participant UI as DraftEditor.tsx

    W->>EB: emit("draft:created", { chapterId: 5 })
    EB->>DS: trigger listener
    DS->>DS: fetch latest metadata via IPC
    DS-->>UI: notify subscribers (Zustand)
    UI->>UI: re-render with new version list
```

### System Entity Mapping
The following table maps the natural language concepts to the specific code entities used in the stores.

| Concept | Code Entity (Main) | Code Entity (Renderer) |
| :--- | :--- | :--- |
| **Character Card** | `CharacterRepository` | `character-store.ts` |
| **Draft Version** | `DraftRepository` | `draft-store.ts` |
| **Visual Style** | N/A (Frontend only) | `theme-store.ts` |
| **Text Content** | `ContentRepository` | `editor-store.ts` |
| **State Snapshot** | `CharacterStateData` | `CharacterData.currentState` |

Sources: [electron/repositories/character-repository.ts:9-17](), [electron/repositories/draft-repository.ts:11-21]()

---

# Page: AI Writing Workflows & Agent System

# AI Writing Workflows & Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



The AI Writing Workflows and Agent System form the core intelligence layer of Vela. Unlike simple chat interfaces, Vela utilizes a structured **Workflow Engine** for long-form content generation and a **ReAct-based Agent** for interactive, tool-augmented tasks. This system bridges the gap between high-level creative intent and low-level file and database operations.

## System Overview

The intelligence system is divided into three major layers:
1.  **Workflow Layer**: Handles deterministic, multi-step writing pipelines (e.g., generating an entire book's architecture or a specific chapter draft).
2.  **Agent Layer**: Provides a conversational interface capable of autonomous reasoning and tool execution (e.g., "Analyze the character arc of John in the last three chapters").
3.  **Prompt & Context Layer**: Manages the complex assembly of project data, editor state, and RAG (Retrieval-Augmented Generation) results into LLM-ready prompts.

### Architecture Bridge: Natural Language to Code Entities

The following diagram illustrates how user intent in the "Natural Language Space" is transformed into "Code Entity Space" operations through the Agent and Workflow systems.

**Diagram: Intent Processing Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Input / Slash Command"]
    end

    subgraph "Orchestration Layer"
        IntentRouter["intent-router.ts"]
        AgentEngine["agent-engine.ts (ReAct Loop)"]
        WorkflowStore["workflow-store.ts"]
    end

    subgraph "Code Entity Space (Execution)"
        ToolRegistry["tool-registry.ts"]
        StepExecutor["StepExecutor (workflow-engine.ts)"]
        
        subgraph "Services & Repos"
            DraftRepo["DraftRepository"]
            KBShrine["KnowledgeBase (RAG)"]
            ProjectRepo["ProjectRepository"]
        end
    end

    UserIntent --> IntentRouter
    IntentRouter -- "Chat/Tool Use" --> AgentEngine
    IntentRouter -- "Run Pipeline" --> WorkflowStore
    
    AgentEngine -- "Call Tool" --> ToolRegistry
    WorkflowStore -- "Execute Step" --> StepExecutor
    
    ToolRegistry --> DraftRepo
    ToolRegistry --> KBShrine
    StepExecutor --> ProjectRepo
    StepExecutor --> DraftRepo
```
**Sources:** [src/renderer/src/services/agent/agent-engine.ts:1-20](), [src/renderer/src/services/workflow/workflow-engine.ts:1-30](), [src/renderer/src/stores/workflow-store.ts:1-50]()

---

## Workflow Engine & Writing Pipeline

The Workflow Engine is responsible for executing "Pipelines"—predefined sequences of AI tasks designed for professional novel production. It uses a `WorkflowDefinition` to describe stages and a `StepExecutor` to handle individual LLM calls or file operations.

Major workflows include:
*   **Architecture Generation**: Creating the "Skeleton" of a novel (Worldview, Plot Summary).
*   **Directory Generation**: Expanding the architecture into a detailed chapter list.
*   **Chapter Creation**: The core drafting pipeline involving `generate-draft`, `refine-draft`, and `review-chapter`.
*   **Post-Processing**: A three-tier pipeline (Rewrite → Refine → Review) to ensure high-quality output.

For details, see [Workflow Engine & Writing Pipeline](#4.1).

**Sources:** [README.md:60-71](), [src/renderer/src/services/workflow/workflow-engine.ts:10-100]()

---

## Agent Engine & Tool System

The Agent System is a conversational interface powered by a **ReAct (Reasoning + Acting)** loop. Instead of just replying with text, the Agent can decide to use tools to interact with the IDE.

Key components:
*   **ReAct Loop**: Implemented in `agent-engine.ts`, it parses `<tool_call>` XML tags from LLM responses and executes the corresponding TypeScript functions.
*   **Tool Registry**: A collection of capabilities exposed to the AI, such as `read-architecture`, `search-knowledge` (RAG), and `write-file`.
*   **Intent Router**: Intercepts user messages to identify slash commands (e.g., `/generate`) or @mentions.

For details, see [Agent Engine & Tool System](#4.2).

**Sources:** [src/renderer/src/services/agent/agent-engine.ts:50-150](), [src/renderer/src/services/agent/tool-registry.ts:1-50]()

---

## Prompt System & Context Builder

High-quality AI writing requires immense context. Vela uses a multi-level context injection strategy to ensure the LLM "understands" the current state of the book.

**Context Levels:**
| Level | Name | Source | Description |
| :--- | :--- | :--- | :--- |
| **L0** | Project Context | `project_core` Table | Global worldview, tone, and core plot. |
| **L1** | Editor Awareness | `editor-store.ts` | The currently open chapter and cursor position. |
| **L2** | Tool-Fetched | `vector-store.ts` | Semantic search results from the RAG knowledge base. |

Vela also uses a custom `vela-protocol.ts` pseudo-URL scheme (e.g., `vela://draft/current`) to reference internal assets within prompts.

For details, see [Prompt System & Context Builder](#4.3).

**Sources:** [src/renderer/src/services/agent/context-builder.ts:1-40](), [src/renderer/src/services/agent/prompt-builder.ts:1-30]()

---

## Data Flow: From Intent to Draft

The following diagram tracks how a "Chapter Draft" is produced through the coordination of these systems.

**Diagram: Chapter Drafting Data Flow**
```mermaid
sequenceDiagram
    participant UI as ChapterCreationDialog
    participant WS as workflow-store.ts
    participant WE as workflow-engine.ts
    participant PB as ChapterPromptBuilder
    participant LLM as LLMProvider (Main Process)
    participant DB as DraftRepository (SQLite)

    UI->>WS: startWorkflow("chapter_creation", params)
    WS->>WE: execute(step: "generate-draft")
    WE->>PB: buildPrompt(chapterId, context)
    PB-->>WE: Full Prompt (L0 + L1 + L2)
    WE->>LLM: llm:generate-stream
    LLM-->>WE: Text Stream
    WE->>DB: saveDraft(content)
    WE->>WS: updateStepStatus("completed")
    WS-->>UI: Workflow Finished
```
**Sources:** [src/renderer/src/services/workflow/workflow-engine.ts:150-250](), [src/renderer/src/stores/workflow-store.ts:80-120](), [src/renderer/src/services/agent/prompt-builder.ts:50-80]()

---

## Child Pages
*   [Workflow Engine & Writing Pipeline](#4.1)
*   [Agent Engine & Tool System](#4.2)
*   [Prompt System & Context Builder](#4.3)

---

# Page: Workflow Engine & Writing Pipeline

# Workflow Engine & Writing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- electron/controllers/project-controller.ts
- electron/repositories/post-process-repository.ts
- electron/repositories/review-repository.ts
- electron/repositories/revision-repository.ts

</details>



The Workflow Engine is the orchestration layer of Vela, responsible for managing multi-step AI operations that transform high-level creative intent into structured novel content. It utilizes a `WorkflowDefinition`/`StepExecutor` pattern to ensure reliability, observability, and state persistence across long-running asynchronous tasks.

## Workflow Engine Architecture

The engine is built on a decoupled architecture where the frontend (Renderer) manages the execution state and UI feedback, while the backend (Main Process) provides the atomic commands and data persistence.

### Core Concepts

*   **WorkflowDefinition**: A blueprint defining the sequence of steps, their labels, and whether they are "critical" (failure stops the pipeline).
*   **StepExecutor**: The logic responsible for executing an individual step, often involving LLM calls or filesystem operations.
*   **WorkflowRun**: A specific instance of a workflow execution, tracked in the `workflow-store.ts`.
*   **GlobalEventBus**: A centralized event system used to notify the UI and other services of workflow progress and completion [src/shared/event-bus.ts:1-15]().

### Workflow Execution Flow

The following diagram illustrates how a workflow request moves from the UI through the engine to the LLM and back.

**Diagram: Workflow Execution Pipeline**
```mermaid
sequenceDiagram
    participant UI as "WorkflowStore (Renderer)"
    participant EB as "GlobalEventBus"
    participant IPC as "IPC Bridge (ipc-client.ts)"
    participant CMD as "Command Layer (Main Process)"
    participant DB as "SQLite (PostProcessRepository)"
    participant LLM as "LLM Provider"

    UI->>EB: "emit('workflow:start', { type, params })"
    UI->>IPC: "invoke('workflow:execute', ...)"
    IPC->>CMD: "Trigger specific command (e.g., generate-draft)"
    
    CMD->>DB: "createRun() - Initialize tracking"
    loop Each Step
        CMD->>LLM: "generateStream() / generate()"
        LLM-->>CMD: "Content Chunk / Response"
        CMD->>DB: "markStepOk() / markStepFailed()"
        CMD-->>UI: "Progress Update (via IPC callback)"
    end
    
    CMD-->>UI: "Final Result"
    UI->>EB: "emit('workflow:complete', { runId })"
```
Sources: [src/shared/event-bus.ts:1-15](), [electron/repositories/post-process-repository.ts:35-69](), [electron/controllers/project-controller.ts:31-83]()

---

## Major Workflow Types

Vela categorizes its writing pipeline into five primary workflow types, each serving a specific stage of the creative process.

### 1. Architecture Generation
Generates the foundational "Blueprints" for the novel, including the core outline, world-building, and protagonist profiles.
*   **Trigger**: `ArchitectureConfirmDialog.tsx`
*   **Persistence**: `ProjectCoreRepository` updates fields like `synopsis`, `worldbuilding`, and `charactersArch` [electron/controllers/project-controller.ts:106-129]().

### 2. Directory (Outline) Workflow
Expands the core architecture into a chapter-by-chapter outline. It calculates pacing and plot points based on the `plotStructure` (e.g., `three_act`, `heros_journey`) [electron/controllers/project-controller.ts:110-117]().

### 3. Chapter Creation
The primary drafting engine. It takes a chapter blueprint and generates a full prose draft.
*   **Logic**: Uses `ChapterPromptBuilder` to inject context from previous chapters and the global architecture.
*   **Persistence**: Saves to the `drafts` table via `DraftRepository`.

### 4. Novel Import
A specialized workflow for migrating existing works into the Vela ecosystem. It handles text splitting and metadata extraction.

### 5. Post-Process (Quality Control)
A multi-step verification pipeline that runs after content generation. It is tracked via the `post_process_runs` and `post_process_steps` tables [electron/repositories/post-process-repository.ts:1-6]().

| Step Attribute | Description |
| :--- | :--- |
| `stepKey` | Unique identifier for the check (e.g., `check-consistency`) |
| `critical` | If `true`, failure marks the entire run as failed [electron/repositories/post-process-repository.ts:147-163]() |
| `attemptCount` | Tracks retries for transient LLM failures [electron/repositories/post-process-repository.ts:118-127]() |

Sources: [electron/repositories/post-process-repository.ts:11-33](), [electron/controllers/project-controller.ts:145-159]()

---

## Commands & Data Flow

The "Commands Layer" consists of IPC handlers that encapsulate the business logic for specific writing tasks. These commands bridge the "Natural Language Space" (LLM prompts) to the "Code Entity Space" (Database records).

**Diagram: Data Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        P["User Prompt"]
        RC["Review Feedback"]
        DR["AI Draft Content"]
    end

    subgraph "Code Entity Space"
        REV["RevisionRepository (revisions table)"]
        RW["ReviewRepository (reviews table)"]
        CNT["ContentRepository (contents table)"]
        PP["PostProcessRepository (post_process_runs)"]
    end

    P -->|refine-draft| REV
    RC -->|review-chapter| RW
    DR -->|finalize-chapter| CNT
    REV -->|status: merged| CNT
    RW -->|trigger_source_id| PP
```
Sources: [electron/repositories/revision-repository.ts:1-6](), [electron/repositories/review-repository.ts:1-5](), [electron/repositories/post-process-repository.ts:1-6]()

### Key Command Implementations

#### `refine-draft`
Creates a new entry in the `revisions` table. Revisions are treated as "exploration branches" with a status of `pending`, `merged`, or `discarded` [electron/repositories/revision-repository.ts:4-6]().
*   **Function**: `RevisionRepository.create()` [electron/repositories/revision-repository.ts:49-82]().
*   **Logic**: Increments `revisionIndex` for the base draft [electron/repositories/revision-repository.ts:128-137]().

#### `review-chapter`
Generates a critique of a draft. The feedback is stored in the `reviews` table and linked to the content via `content_id` [electron/repositories/review-repository.ts:34-53]().
*   **Function**: `ReviewRepository.getNextIndex()` ensures sequential review versions [electron/repositories/review-repository.ts:102-111]().

#### `finalize-chapter`
The terminal step in a drafting workflow. It marks a specific `draft` or `revision` as the "canonical" version for that chapter, often triggering a `post-process` run to ensure the final text meets quality standards [electron/repositories/post-process-repository.ts:179-182]().

Sources: [electron/repositories/revision-repository.ts:11-24](), [electron/repositories/review-repository.ts:10-16](), [electron/repositories/post-process-repository.ts:35-45]()

---

## Event Emission & UI Synchronization

The `globalEventBus` in the renderer process allows disparate UI components to react to workflow state changes without direct coupling.

1.  **Workflow Start**: Emitted by `workflow-store.ts`. The `ActivityBar` or `StatusBar` listens to show loading indicators.
2.  **Step Completion**: The engine emits `workflow:step-success`. The `WorkflowPanel` updates the checkmark icon for that step.
3.  **Critical Failure**: If a step marked `critical: 1` fails, the engine emits `workflow:error`, and the `PostProcessRepository` updates `all_critical_passed` to `0` [electron/repositories/post-process-repository.ts:152-162]().
4.  **Completion**: Emitted when the final step finishes. Triggers a project-wide data refresh (e.g., `project-store.ts` reloads the file tree).

Sources: [src/shared/event-bus.ts:1-15](), [electron/repositories/post-process-repository.ts:118-131]()

---

# Page: Agent Engine & Tool System

# Agent Engine & Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- electron/controllers/kb-controller.ts
- electron/knowledge-base.ts

</details>



The Agent Engine in Vela provides a conversational interface capable of autonomous reasoning and action (ReAct). It bridges natural language user intent with the application's underlying data and services—such as the file system, database, and workflow engine—by leveraging a tool-calling loop.

## 1. The ReAct Loop (agent-engine.ts)

The core of the agent's intelligence resides in the `AgentEngine` class. It implements a ReAct (Reasoning + Acting) loop that allows the LLM to think, select a tool, observe the result, and iterate until the task is complete.

### 1.1. Execution Flow
The loop follows a strict sequence:
1.  **Context Construction**: The engine builds a system prompt including the current project state, available tool definitions, and conversation history.
2.  **LLM Generation**: The model generates a response which may contain a "thought" and a "tool call" wrapped in XML tags.
3.  **XML Parsing**: The engine parses `<tool_code>` or `<tool_call>` blocks to extract the function name and arguments [src/services/agent/agent-engine.ts:245-257]().
4.  **Tool Execution**: The `ToolRegistry` executes the requested function.
5.  **Observation**: The output of the tool is fed back into the LLM as a new message with the role `tool`.

### 1.2. Safety and Constraints
To prevent infinite loops and resource exhaustion, the engine enforces two primary limits:
*   **MAX_TOOL_ROUNDS**: The loop is capped at 10 iterations per user message [src/services/agent/agent-engine.ts:23-23]().
*   **Timeouts**: Tool executions are wrapped in a 30-second timeout [src/services/agent/agent-engine.ts:265-270]().

### 1.3. Engine State Machine
The following diagram illustrates the transition from Natural Language to Code Execution within `agent-engine.ts`.

**Diagram: Agent Reasoning Loop**
```mermaid
graph TD
    User["User Input (AgentMessage)"] --> Router["intent-router.ts (IntentRouter)"]
    Router --> Engine["agent-engine.ts (AgentEngine.run)"]
    
    subgraph "ReAct Loop (Max 10 Rounds)"
        Engine --> LLM["LLM Call (generateStream)"]
        LLM --> Parse["parseToolCalls (XML Parser)"]
        Parse --> Registry["tool-registry.ts (ToolRegistry.call)"]
        Registry --> Exec["Execute Built-in Tool"]
        Exec --> Result["Tool Result (Observation)"]
        Result --> Engine
    end
    
    Engine --> Final["Final Markdown Response"]
```
**Sources:** [src/services/agent/agent-engine.ts:23-23](), [src/services/agent/agent-engine.ts:101-130](), [src/services/agent/intent-router.ts:15-30]()

---

## 2. Tool System Architecture

Vela uses a centralized registry to manage capabilities exposed to the Agent. Tools are defined as TypeScript functions with metadata that describes their purpose and parameters to the LLM.

### 2.1. Tool Registry (tool-registry.ts)
The `ToolRegistry` serves as the dispatcher. It maps string identifiers (e.g., `write-file`) to internal service calls.

| Tool Name | Implementation Source | Description |
| :--- | :--- | :--- |
| `read-architecture` | `tool-registry.ts` | Reads the project's `.vela/architecture.md` file. |
| `read-characters` | `tool-registry.ts` | Fetches character profiles from the SQLite database. |
| `read-drafts` | `tool-registry.ts` | Lists all drafts in the current project. |
| `search-knowledge` | `kb-controller.ts` | Performs RAG (Vector + FTS) search on the knowledge base. |
| `start-workflow` | `workflow-store.ts` | Triggers complex writing pipelines (e.g., chapter generation). |
| `write-file` | `tool-registry.ts` | Writes or updates files within the project directory. |

### 2.2. Skill Registry (skill-registry.ts)
While tools are functional code, **Skills** are higher-level behavioral guidelines. The `SkillRegistry` reads `SKILL.md` files from the project or built-in assets to provide the agent with domain-specific "how-to" knowledge [src/services/agent/skill-registry.ts:10-25]().

**Sources:** [src/services/agent/tool-registry.ts:12-45](), [src/services/agent/skill-registry.ts:5-15](), [electron/controllers/kb-controller.ts:58-67]()

---

## 3. Intent Routing & Contextual Interaction

Before entering the full ReAct loop, the system uses the `IntentRouter` to determine if a specialized handler should take over.

### 3.1. Slash Commands & Mentions
The `IntentRouter` parses the user's input for specific triggers:
*   **Slash Commands**: Commands like `/outline` or `/draft` bypass general reasoning and trigger specific workflows [src/services/agent/intent-router.ts:45-55]().
*   **@Mentions**: Users can mention specific files or characters (e.g., `@Protagonist`). The router resolves these mentions and injects the relevant entity data into the LLM context [src/services/agent/intent-router.ts:60-75]().

### 3.2. Mapping NL to Code Entities
This diagram shows how user mentions and commands are resolved into specific code structures.

**Diagram: Entity Resolution Map**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["'@CharacterName' in Chat"]
        Cmd["'/start-workflow' Command"]
    end

    subgraph "Code Entity Space"
        Input --> Resolver["intent-router.ts (resolveMentions)"]
        Resolver --> DB["CharacterRepository (SQLite)"]
        
        Cmd --> Router["intent-router.ts (handleSlashCommand)"]
        Router --> WF["workflow-store.ts (WorkflowRun)"]
    end

    subgraph "Agent Context"
        DB --> Context["ContextBuilder (L2 Context)"]
        WF --> Context
    end
```
**Sources:** [src/services/agent/intent-router.ts:40-80](), [src/services/agent/context-builder.ts:15-30]()

---

## 4. Knowledge Base Integration

The agent accesses the local RAG (Retrieval-Augmented Generation) system through the `search-knowledge` tool. 

### 4.1. Hybrid Search Implementation
The search process in `knowledge-base.ts` supports two modes:
1.  **FTS (Full Text Search)**: Uses SQLite/BM25 for keyword matching [electron/knowledge-base.ts:109-115]().
2.  **Vector Search**: Uses LanceDB for semantic similarity if an Embedding model is configured [electron/knowledge-base.ts:119-130]().

### 4.2. Tool-Driven Retrieval
When the agent encounters a question it cannot answer from immediate context, it invokes the tool:
1.  **Tool Call**: Agent generates `<tool_code name="search-knowledge">{"query": "..."}</tool_code>`.
2.  **IPC Bridge**: The renderer process calls `kb:search` via the IPC bridge [electron/controllers/kb-controller.ts:58-67]().
3.  **Data Return**: The top-K results are returned as a string and appended to the agent's observation buffer.

**Sources:** [electron/knowledge-base.ts:1-15](), [electron/controllers/kb-controller.ts:58-67](), [electron/vector-store.ts:20-25]()

---

# Page: Prompt System & Context Builder

# Prompt System & Context Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- electron/repositories/project-core-repository.ts
- electron/utils/config-utils.ts

</details>



The Prompt System and Context Builder form the orchestration layer that translates high-level user intents into structured LLM instructions. This system manages the lifecycle of a prompt from template selection to multi-level context injection, ensuring that the AI has access to relevant project data, editor state, and external tool outputs.

## Prompt Template System

Vela utilizes a template-based approach to ensure consistency across different AI workflows. Templates are managed via `BUILTIN_PROMPTS` and can be overridden by user-defined prompts stored in the local filesystem.

### Template Storage and Retrieval
The system prioritizes local overrides to allow users to customize AI behavior without modifying the core codebase.
- **Built-in Prompts**: Defined in `src/shared/prompt-templates.ts`.
- **User Prompts**: Stored in `${os.homedir()}/.vela/prompts/` [[electron/utils/config-utils.ts:6-13]]().
- **Global Config**: Managed through `GLOBAL_CONFIG_PATH` [[electron/utils/config-utils.ts:37-37]]().

### Key Template Types
Templates are categorized by their role in the writing pipeline:
- `architecture_generation`: Used for initial novel planning.
- `chapter_drafting`: Specialized for generating prose based on blueprints.
- `refine_draft`: Focuses on iterative improvements.
- `agent_system`: The base instructions for the ReAct loop.

## Context Builder Architecture

The Context Builder implements a three-level injection strategy to provide the LLM with a comprehensive understanding of the current writing environment.

### Three-Level Context Strategy

| Level | Name | Scope | Implementation |
| :--- | :--- | :--- | :--- |
| **L0** | Project Context | Global novel settings (genre, style, worldbuilding). | Fetched via `ProjectCoreRepository` [[electron/repositories/project-core-repository.ts:77-88]](). |
| **L1** | Editor Awareness | Current active file, selection, and surrounding text. | Captured from `editor-store.ts`. |
| **L2** | Tool-Fetched | Specific data retrieved by tools (e.g., character cards, RAG results). | Orchestrated by `agent-engine.ts`. |

### L0: Project Core Context
The `ProjectCoreRepository` provides the foundational context for every prompt. It retrieves the "Project Core" data from the `project_core` table, which includes critical narrative parameters.

**Project Core Attributes [[electron/repositories/project-core-repository.ts:34-52]]():**
- `genre` / `subGenre`: Defines the tonal boundaries.
- `writingStyle`: Instructs the LLM on prose characteristics.
- `worldbuilding`: Provides the setting context.
- `charactersArch`: High-level character relationships.
- `globalGuidance`: Overarching rules for the AI.

### Context Flow Diagram
This diagram illustrates how `ProjectCoreRepository` interacts with the prompt construction process.

**Context Retrieval Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        PCR["ProjectCoreRepository"]
        DB["SQLite: project_core"]
        PB["BasePromptBuilder"]
        PC["ProjectCoreData"]
    end

    subgraph "Data Flow"
        PCR -- "static get()" --> DB
        DB -- "ProjectCoreRow" --> PCR
        PCR -- "rowToData()" --> PC
        PC -- "inject into" --> PB
    end

    PB -- "Generates" --> FinalPrompt["System Prompt + Context"]
```
Sources: [[electron/repositories/project-core-repository.ts:55-88]]()

## Prompt Builders

Vela uses specialized builder classes to construct prompts for different scenarios. These classes extend `BasePromptBuilder`.

### BasePromptBuilder
The base class responsible for:
1. Fetching the base template.
2. Injecting L0 Project Context.
3. Formatting the `vela-protocol.ts` pseudo-URLs into readable text.

### ChapterPromptBuilder
A specialized builder used during the chapter creation workflow. It specifically handles:
- **Blueprint Injection**: Pulling data from the `blueprints` table.
- **Character State**: Injecting the current status of characters involved in the scene [[electron/repositories/project-core-repository.ts:51-51]]().
- **Continuity Check**: Including summaries of previous chapters.

## Vela Protocol (Pseudo-URL Scheme)

To manage complex context references within prompts and the UI, Vela uses a pseudo-URL scheme defined in `vela-protocol.ts`. This allows the system to reference internal resources consistently.

| Scheme | Target | Description |
| :--- | :--- | :--- |
| `vela://core/` | Project Metadata | References items like `synopsis` or `worldbuilding` [[electron/repositories/project-core-repository.ts:48-50]](). |
| `vela://draft/` | Draft Content | References specific chapter drafts by ID. |
| `vela://revision/` | Revision History | References specific versions of a file for diffing. |
| `vela://character/` | Character Cards | References character profiles and states [[electron/repositories/project-core-repository.ts:51-51]](). |

## Data Persistence & Configuration

The prompt system relies on a standardized directory structure and configuration utility to ensure reliability across sessions.

### Configuration Utilities
The `config-utils.ts` module provides the infrastructure for persisting prompt-related settings.

**Key Functions:**
- `ensureVelaHome()`: Initializes the `.vela` directory, including the `prompts` and `logs` subdirectories [[electron/utils/config-utils.ts:8-19]]().
- `readJsonFile<T>()`: Safely reads configuration files like `models.json` or `config.json` [[electron/utils/config-utils.ts:21-30]]().
- `writeJsonFile()`: Persists updates to the global configuration [[electron/utils/config-utils.ts:32-35]]().

### Configuration Mapping
```mermaid
graph LR
    subgraph "Filesystem (os.homedir)"
        VH[".vela/"]
        VH --> CP["prompts/"]
        VH --> CF["config.json"]
        VH --> MF["models.json"]
    end

    subgraph "Application Logic"
        CU["config-utils.ts"]
        PCR["ProjectCoreRepository"]
    end

    CU -- "reads/writes" --> CF
    CU -- "reads/writes" --> MF
    PCR -- "manages" --> DB["Project SQLite"]
```
Sources: [[electron/utils/config-utils.ts:6-13]](), [[electron/utils/config-utils.ts:37-39]](), [[electron/repositories/project-core-repository.ts:7-7]]()

## Implementation Details: Project Core Update
When the user modifies the project's global guidance or style in the UI, the `ProjectCoreRepository.update()` method is called. It dynamically constructs a SQL update statement to persist only the changed fields, ensuring that the next prompt generation cycle uses the most recent L0 context [[electron/repositories/project-core-repository.ts:102-146]]().

Sources:
- `electron/repositories/project-core-repository.ts`
- `electron/utils/config-utils.ts`

---

# Page: Editor Components & UI

# Editor Components & UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/editor/novel-editor.css
- src/components/editor/three-way-merge.css

</details>



The Editor Components and UI layer provides the primary workspace for novel writing and project management in Vela. Built with React and styled via a custom design token system, this subsystem balances high-performance prose editing with complex IDE-style panels for AI assistance, world-building, and version control.

The UI is structured around a four-pane layout managed by `react-resizable-panels`, ensuring a fluid experience across different screen sizes. The central **Editor Area** acts as a tabbed container for various specialized editors, while the **Sidebar**, **AI Panel**, and **Bottom Panel** provide the necessary context and tools for the writing process.

### UI Architecture Overview

The interface is driven by a combination of global Zustand stores and a CSS-variable-based design system. Layout state (visibility and dimensions) is managed by `layout-store.ts`, while the content of the editor is synchronized through `editor-store.ts`.

```mermaid
graph TD
    subgraph "UI Shell"
        TS["TitleBar"]
        SB["Sidebar"]
        EA["EditorArea"]
        AP["AIPanel"]
        BP["BottomPanel"]
        ST["StatusBar"]
    end

    subgraph "Editor Components"
        CME["CodeMirrorEditor"]
        DE["DraftEditor"]
        CE["CharacterEditor"]
        CCE["ChapterCardEditor"]
        TWM["ThreeWayMerge"]
    end

    subgraph "State Management"
        ES["editor-store.ts"]
        LS["layout-store.ts"]
        TS2["theme-store.ts"]
    end

    EA --> CME
    EA --> DE
    EA --> CE
    EA --> TWM
    
    ES -.->|"Active Tab"| EA
    LS -.->|"Visibility"| SB
    LS -.->|"Visibility"| AP
    TS2 -.->|"CSS Variables"| UI_Shell
```
**Sources:** [src/components/editor/novel-editor.css:1-17](), [src/components/editor/three-way-merge.css:6-12]()

---

### Editor Panels & Specialized Editors
The central workspace is a tab-based system capable of rendering different "Views" based on the file type or task. Unlike traditional text editors, Vela uses specialized components for different aspects of novel construction:
*   **Prose Writing:** Powered by `CodeMirrorEditor` and `DraftEditor` for high-performance text manipulation and word count tracking.
*   **Blueprint Editing:** `ChapterCardEditor` and `WorldBuildingEditor` allow for structured metadata management.
*   **Conflict Resolution:** The `ThreeWayMerge` component uses a CSS Grid-based layout to align original, AI-suggested, and merged content without complex JavaScript scroll synchronization.

For details on tab routing and specific editor implementations, see [Editor Panels & Specialized Editors](#5.1).

**Sources:** [src/components/editor/three-way-merge.css:1-12](), [src/components/editor/novel-editor.css:13-26]()

---

### Sidebar, Panels & Dialogs
The surrounding UI shell provides navigation and utility access. The **Sidebar** manages the project hierarchy, including the manuscript tree and character lists. The **AI Panel** serves as the interface for the Agent system, supporting streaming outputs and tool-calling visualizations.

*   **Sidebar Groups:** Includes `ProjectTree`, `ManuscriptGroup`, and `CharactersView`.
*   **AI & Knowledge:** The `AIPanel` and `KnowledgePanel` provide RAG-powered insights and agentic chat.
*   **Modals:** A comprehensive set of dialogs (e.g., `NewProjectDialog`, `ExportDialog`) handles discrete configuration tasks.

For details on the panel system and modal components, see [Sidebar, Panels & Dialogs](#5.2).

---

### Design System & Theming
Vela utilizes a custom design system defined in `src/tokens/index.ts`. This system abstracts colors, spacing, and typography into tokens that are injected as CSS custom properties. 

| Feature | Description |
| :--- | :--- |
| **Themes** | Supports `light`, `dark`, `galaxy`, and `paper` (sepia) modes. |
| **Tokens** | Centralized definitions for `color`, `height`, `radius`, and `shadow`. |
| **Editor Styles** | Global overrides for ProseMirror and CodeMirror to ensure theme consistency. |

The `theme-store.ts` manages the active theme state, applying the corresponding class to the application root to trigger CSS variable updates.

For details on design tokens and theme implementation, see [Design System & Theming](#5.3).

**Sources:** [src/components/editor/novel-editor.css:29-41](), [src/components/editor/three-way-merge.css:74-80]()

---

### Component Relationship Diagram
This diagram maps the logical UI regions to their primary implementation files and associated stores.

```mermaid
graph LR
    subgraph "Renderer Process"
        direction TB
        MainLayout["MainLayout.tsx"]
        
        subgraph "Panels (layout-store.ts)"
            Sidebar["Sidebar.tsx"]
            EditorArea["EditorArea.tsx"]
            AIPanel["AIPanel.tsx"]
        end
        
        subgraph "Editors (editor-store.ts)"
            DraftEditor["DraftEditor.tsx"]
            TWM["ThreeWayMerge.tsx"]
            CharEditor["CharacterEditor.tsx"]
        end
        
        MainLayout --> Sidebar
        MainLayout --> EditorArea
        MainLayout --> AIPanel
        
        EditorArea --> DraftEditor
        EditorArea --> TWM
        EditorArea --> CharEditor
    end
    
    style MainLayout stroke-dasharray: 5 5
```
**Sources:** [src/components/editor/novel-editor.css:67-94](), [src/components/editor/three-way-merge.css:15-36]()

---

# Page: Editor Panels & Specialized Editors

# Editor Panels & Specialized Editors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/editor/ArchFileViewer.tsx
- src/components/editor/ChapterCardEditor.tsx
- src/components/editor/CharacterEditor.tsx
- src/components/editor/CodeMirrorEditor.tsx
- src/components/editor/DiffViewer.tsx
- src/components/editor/DraftEditor.tsx
- src/components/editor/MonacoDiffViewer.tsx
- src/components/editor/NovelConfigEditor.tsx
- src/components/editor/RelationshipGraph.tsx
- src/components/editor/ReviewReport.tsx
- src/components/editor/ThreeWayMerge.tsx
- src/components/editor/VersionHistory.tsx
- src/components/editor/WorldBuildingEditor.tsx
- src/components/editor/novel-editor.css
- src/components/editor/three-way-merge.css

</details>



Vela features a multi-tab editor system designed for the specific needs of novel writing, architectural planning, and AI-assisted revision. Rather than a generic text editor, Vela provides specialized views that interface directly with the project database and AI workflow engine.

## Editor Area & Tab Routing

The `EditorArea.tsx` (referenced in [src/components/layout/EditorArea.tsx]()) acts as the central hub, routing active tabs to specific component implementations based on the `EditorTab.type` defined in the `editor-store.ts` [src/stores/editor-store.ts:1-20]().

### Data Flow & Tab Synchronization
Tabs in Vela are not just file paths; they represent diverse entities including database records (characters), virtual protocol URIs (`vela://`), and complex diff views.

| Tab Type | Component | Data Source |
| :--- | :--- | :--- |
| `prose` | `DraftEditor` | `vela://draft/` (SQLite `drafts` table) [src/components/editor/DraftEditor.tsx:116-119]() |
| `document` | `ArchFileViewer` | `vela://core/` (SQLite `project_core` table) [src/components/editor/ArchFileViewer.tsx:102-103]() |
| `character` | `CharacterEditor` | `character-store.ts` [src/components/editor/CharacterEditor.tsx:27-32]() |
| `blueprint` | `ChapterCardEditor` | `directory.json` / `blueprints` table [src/components/editor/ChapterCardEditor.tsx:61-66]() |
| `diff` | `MonacoDiffViewer` | Memory-based string comparison [src/components/editor/MonacoDiffViewer.tsx:133-138]() |

**Sources:** [src/stores/editor-store.ts](), [src/components/editor/DraftEditor.tsx]()

## Prose & Draft Management

### CodeMirrorEditor
The foundational writing component is `CodeMirrorEditor`, which uses CodeMirror 6. It is optimized for "prose" and "document" modes, featuring:
- **Writing-specific styles**: Max-width constraints (800px) and custom line heights [src/components/editor/CodeMirrorEditor.tsx:184-187]().
- **Bubble Menu**: A floating AI action bar that appears on text selection, providing "Refine", "Expand", and "Continue" actions [src/components/editor/CodeMirrorEditor.tsx:28-33]().
- **Smart Indentation**: Maps the `Tab` key to insert two `\u2003` (em-space) characters for standard Chinese paragraph indentation [src/components/editor/CodeMirrorEditor.tsx:203-210]().

### DraftEditor
The `DraftEditor` wraps `CodeMirrorEditor` with novel-specific metadata and workflow controls.
- **State Awareness**: Displays draft status (e.g., "Draft", "Refined", "Finalized") using `DRAFT_STATUS_LABEL` [src/components/editor/DraftEditor.tsx:82-84]().
- **Workflow Integration**: Allows launching AI Refinement or Review workflows directly from the editor toolbar [src/components/editor/DraftEditor.tsx:135-174]().
- **Dirty Tracking**: Synchronizes with `editor-store` to show unsaved changes via `markTabSaved` and `updateTabContent` [src/components/editor/DraftEditor.tsx:123-128]().

**Sources:** [src/components/editor/CodeMirrorEditor.tsx](), [src/components/editor/DraftEditor.tsx]()

## Specialized Blueprint Editors

### ChapterCardEditor (Blueprint Editing)
This editor manages the `ChapterBlueprint` objects, which serve as the "instructions" for AI chapter generation.
- **CRUD Operations**: Handles creating, deleting, and reordering chapters [src/components/editor/ChapterCardEditor.tsx:119-152]().
- **Workflow Trigger**: Launches the `directory` workflow to batch-generate blueprints [src/components/editor/ChapterCardEditor.tsx:175-177]().
- **Context Injection**: Uses `useLayoutStore().openChapterCreation` to pass blueprint data into the writing dialog [src/components/editor/ChapterCardEditor.tsx:185-194]().

### ArchFileViewer
Used for editing core story pillars (Premise, Characters, Worldbuilding, Synopsis). It intercepts `vela://core/` protocol writes to update the SQLite `project_core` table instead of the filesystem [src/components/editor/ArchFileViewer.tsx:102-109]().

### CharacterEditor
A specialized form-based editor for the `CharacterCard` type.
- **State Snapshots**: Includes a `currentState` view for tracking character status (location, power level, mental state) across chapters [src/components/editor/CharacterEditor.tsx:132-138]().
- **RelationshipGraph**: Renders a Canvas-based force-directed graph using `RelationshipGraph.tsx` to visualize character links [src/components/editor/CharacterEditor.tsx:71-76]().

**Sources:** [src/components/editor/ChapterCardEditor.tsx](), [src/components/editor/CharacterEditor.tsx](), [src/components/editor/ArchFileViewer.tsx]()

## Versioning & Comparison Tools

### Diff & Merge Logic
Vela provides three levels of text comparison:
1.  **DiffViewer**: A simple side-by-side or inline view for basic text comparison [src/components/editor/DiffViewer.tsx:107-111]().
2.  **MonacoDiffViewer**: A high-fidelity comparison tool using the VS Code Monaco engine, supporting syntax highlighting and scroll synchronization [src/components/editor/MonacoDiffViewer.tsx:133-158]().
3.  **ThreeWayMerge**: A paragraph-level alignment tool. It uses a **Dynamic Programming (DP) algorithm** to align paragraphs based on character overlap similarity, supporting 1:N and N:1 splits/merges [src/components/editor/ThreeWayMerge.tsx:107-187]().

### VersionHistory
This panel allows users to browse the `revisions` table.
- **Reversion**: Calls `revertToVersion` in `version-service.ts` to restore a previous state [src/components/editor/VersionHistory.tsx:90-103]().
- **Comparison**: Triggers a `diff` tab to compare a historical version with the current draft [src/components/editor/VersionHistory.tsx:67-87]().

**Sources:** [src/components/editor/ThreeWayMerge.tsx](), [src/components/editor/VersionHistory.tsx](), [src/components/editor/MonacoDiffViewer.tsx]()

## System Architecture Diagrams

### Editor Data Flow: From Storage to Component
This diagram bridges the "Natural Language Space" (Tabs/Editors) to the "Code Entity Space" (Stores/IPC).

```mermaid
graph TD
    subgraph "Renderer Process"
        EA["EditorArea.tsx"] -- "renders" --> DE["DraftEditor.tsx"]
        EA -- "renders" --> CE["CharacterEditor.tsx"]
        
        DE -- "uses" --> CME["CodeMirrorEditor.tsx"]
        DE -- "reads/writes" --> DS["draft-store.ts"]
        CE -- "reads/writes" --> CS["character-store.ts"]
        
        DS -- "invoke" --> IPC["ipc-client.ts"]
    end

    subgraph "Main Process"
        IPC -- "db:draft-update-content" --> DC["DraftController"]
        DC -- "calls" --> DR["DraftRepository"]
        DR -- "SQL" --> DB[("SQLite: drafts table")]
    end
    
    style DB stroke-width:2px
    style EA stroke-dasharray: 5 5
```
**Sources:** [src/components/editor/DraftEditor.tsx](), [src/stores/draft-store.ts](), [src/services/ipc-client.ts]()

### Revision & Merge Workflow
This diagram illustrates how the specialized merge editors interact with the versioning system.

```mermaid
graph LR
    subgraph "Review & Refine Loop"
        D["Draft v1"] -- "Review Workflow" --> RR["ReviewReport.tsx"]
        RR -- "Generate" --> RV["Revision (修稿)"]
        D -- "Compare" --> TWM["ThreeWayMerge.tsx"]
        RV -- "Compare" --> TWM
        TWM -- "onComplete" --> D2["Draft v2"]
    end

    subgraph "Algorithm"
        TWM -- "calls" --> AP["alignParagraphs()"]
        AP -- "calculates" --> DP["DP Similarity Matrix"]
    end

    D2 -- "persist" --> VH["VersionHistory.tsx"]
    VH -- "fetch" --> VS["version-service.ts"]
```
**Sources:** [src/components/editor/ThreeWayMerge.tsx](), [src/components/editor/ReviewReport.tsx](), [src/services/version-service.ts]()

## Key Functions & Implementation Details

### Paragraph Alignment Algorithm
The `alignParagraphs` function in `ThreeWayMerge.tsx` is critical for handling AI-generated revisions that may split or combine paragraphs.

| Feature | Implementation | File:Line |
| :--- | :--- | :--- |
| **Similarity Metric** | Character frequency overlap (Jaccard-like) | [src/components/editor/ThreeWayMerge.tsx:79-89]() |
| **DP Operations** | MATCH, DELETE, INSERT, SPLIT_1_2, MERGE_2_1 | [src/components/editor/ThreeWayMerge.tsx:94-96]() |
| **Thresholding** | `SIM_THRESH = 0.15`, `GAP = -0.05` | [src/components/editor/ThreeWayMerge.tsx:109]() |

### Review Parsing
`ReviewReport.tsx` handles both modern JSON-structured AI feedback and legacy Markdown reports.
- **JSON Extraction**: Uses regex to find JSON blocks within LLM responses [src/components/editor/ReviewReport.tsx:51-68]().
- **Severity Mapping**: Standardizes AI terms (e.g., "critical", "warn") into `error`, `warning`, or `pass` [src/components/editor/ReviewReport.tsx:43-48]().

**Sources:** [src/components/editor/ThreeWayMerge.tsx](), [src/components/editor/ReviewReport.tsx]()

---

# Page: Sidebar, Panels & Dialogs

# Sidebar, Panels & Dialogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/dialogs/ArchitectureConfirmDialog.tsx
- src/components/dialogs/ChapterCreationDialog.tsx
- src/components/dialogs/DirectoryConfigDialog.tsx
- src/components/dialogs/ExportDialog.tsx
- src/components/dialogs/GenerateConfigDialog.tsx
- src/components/dialogs/ImportNovelDialog.tsx
- src/components/dialogs/NewProjectDialog.tsx
- src/components/layout/ActivityBar.tsx

</details>



This page documents the secondary UI components of the Vela IDE, including the navigation sidebars, the AI-integrated panels, the knowledge management interface, and the modal dialog system. These components facilitate project navigation, AI collaboration, and complex configuration tasks.

## Sidebar System

The Sidebar is a multi-view container managed by the `layout-store.ts`. It supports multiple view modes toggled via the `ActivityBar`.

### ActivityBar & View Switching
The `ActivityBar` serves as the primary navigation switcher. It tracks the `sidebarView` state and provides access to project management functions.

*   **Home View**: Provides a dashboard for project management.
*   **Project View**: Displays the file tree and manuscript structure.
*   **Knowledge View**: Accesses the RAG-powered knowledge base.
*   **Characters View**: Manages character cards and relationship data.

[src/components/layout/ActivityBar.tsx:22-26]()
[src/components/layout/ActivityBar.tsx:105-127]()

### Sidebar Panels
The Sidebar hosts several specialized views:
1.  **ProjectTree**: Visualizes the filesystem hierarchy using the `fileTree` from `project-store.ts`.
2.  **ManuscriptGroup**: Specifically filters and displays `.md` files within the `manuscript/` directory, allowing for chapter-based navigation.
3.  **DraftBoxGroup**: Manages files within the `drafts/` folder, often representing AI-generated content awaiting finalization.
4.  **CharactersView**: A dedicated list for browsing character profiles stored in the database.

**Sidebar Data Flow**
```mermaid
graph TD
    subgraph "ActivityBar [ActivityBar.tsx]"
        A["Home Icon"]
        B["Folder Icon"]
        C["Users Icon"]
    end

    subgraph "Sidebar Container [Sidebar.tsx]"
        D{"sidebarView State"}
        E["HomeSidebarPanel"]
        F["ProjectTree / ManuscriptGroup"]
        G["CharactersView"]
    end

    A -- "setSidebarView('home')" --> D
    B -- "setSidebarView('project')" --> D
    C -- "setSidebarView('characters')" --> D

    D -- "home" --> E
    D -- "project" --> F
    D -- "characters" --> G

    F -- "Subscribes" --> H["projectStore.fileTree"]
    G -- "Subscribes" --> I["characterStore.characters"]
```
Sources: [src/components/layout/ActivityBar.tsx:22-31](), [src/stores/layout-store.ts:1-20]()

---

## AI & Knowledge Panels

Vela features dedicated panels for interacting with LLMs and managing contextual knowledge.

### AI Output Panel
The `AIOutputPanel` (often part of the right-side `AIPanel`) handles the rendering of streaming LLM responses. It is integrated with the `workflow-store.ts` to show progress for complex tasks like chapter generation or architecture expansion.

### Knowledge Panel
The `KnowledgePanel` provides a UI for the RAG (Retrieval-Augmented Generation) system.
*   **Indexing**: Users can drag and drop files to trigger the embedding pipeline.
*   **Search**: Allows manual testing of the hybrid (Vector + BM25) search.
*   **Status**: Displays the current indexing progress of the project's knowledge base.

### Agent Conversation UI
The `AgentConversation` component is a chat-like interface that interacts with the `agent-store.ts`. It supports:
*   **Tool Call Visualization**: Displays when the Agent is using tools (e.g., `read-file`, `search-knowledge`).
*   **Markdown Rendering**: Streams Agent thoughts and responses.
*   **Intent Routing**: Handles slash commands (e.g., `/outline`) and `@mentions`.

Sources: [src/stores/workflow-store.ts:1-50](), [src/stores/agent-store.ts:1-40]()

---

## Modal Dialogs

Dialogs in Vela are used for destructive actions or complex configurations that require a focused modal state. They are built using a `shadcn/ui` style `Dialog` component.

### Project & File Management
| Dialog | Purpose | Key Logic |
| :--- | :--- | :--- |
| `NewProjectDialog` | Creates a new Vela project directory. | Calls `createProject` in `project-store.ts`. [src/components/dialogs/NewProjectDialog.tsx:39-52]() |
| `ImportNovelDialog` | Imports existing `.txt`/`.md` files. | Triggers `import:split-chapters` IPC and starts `ImportWorkflow`. [src/components/dialogs/ImportNovelDialog.tsx:82-110]() |
| `ExportDialog` | Exports the novel in MD or TXT formats. | Calls `export-service.ts`. [src/components/dialogs/ExportDialog.tsx:25-35]() |

### AI Workflow Configuration
These dialogs serve as the "Prompt Engineering" layer where users provide guidance before an AI workflow begins.

*   **GenerateConfigDialog**: Used when a user provides a "brainstorming idea" to generate the initial `NovelConfig` (genres, chapter counts, etc.). [src/components/dialogs/GenerateConfigDialog.tsx:67-116]()
*   **ArchitectureConfirmDialog**: Allows users to select which architectural files (`premise.md`, `characters.md`, etc.) to generate or regenerate. [src/components/dialogs/ArchitectureConfirmDialog.tsx:99-133]()
*   **ChapterCreationDialog**: The most complex dialog, allowing configuration of chapter number, role, key events, and characters before starting the `ChapterCreationWorkflow`. [src/components/dialogs/ChapterCreationDialog.tsx:152-191]()
*   **DirectoryConfigDialog**: Configures the batch generation of chapter blueprints (outlines). [src/components/dialogs/DirectoryConfigDialog.tsx:43-69]()

**Workflow Dialog Interaction**
```mermaid
sequenceDiagram
    participant U as User
    participant D as ChapterCreationDialog
    participant G as WorkflowGuards
    participant W as WorkflowStore
    participant E as WorkflowEngine

    U->>D: Fill Chapter Params
    U->>D: Click "Start"
    D->>G: guardChapterWriting(chapterNumber)
    G-->>D: ok: true
    D->>D: saveParams() to .vela/chapter_creation_log.json
    D->>W: startWorkflow(createChapterWorkflow(params))
    W->>E: Execute Step 1 (Context Build)
    D->>U: Close Dialog
```
Sources: [src/components/dialogs/ChapterCreationDialog.tsx:152-191](), [src/services/workflow-guards.ts:1-20]()

### Implementation Details: Data Persistence in Dialogs
The `ChapterCreationDialog` implements a local persistence mechanism for user inputs to prevent data loss and allow "Chapter N+1" to inherit context from "Chapter N".
*   **Storage**: Data is saved to `${projectPath}/.vela/chapter_creation_log.json`. [src/components/dialogs/ChapterCreationDialog.tsx:28-28]()
*   **Lifecycle**: The `loadLastParams` function is called on `useEffect` when the dialog opens. [src/components/dialogs/ChapterCreationDialog.tsx:66-98]()

Sources: [src/components/dialogs/ChapterCreationDialog.tsx:129-150]()

---

## Bottom Panel & Status

The `BottomPanel` acts as a console and status area.
1.  **Workflow Logs**: Displays real-time logs from the `WorkflowStore`.
2.  **MCP Status**: Shows the connection state of Model Context Protocol servers.
3.  **Token Usage**: Displays session-based token consumption from `llm-store.ts`.

Sources: [src/stores/workflow-store.ts:1-30](), [src/stores/llm-store.ts:1-25]()

---

# Page: Design System & Theming

# Design System & Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .storybook/main.ts
- .storybook/preview.ts
- public/fonts/Inter-VariableFont_opsz,wght.ttf
- public/fonts/LXGWWenKai-Regular.ttf
- public/fonts/NotoSansSC-VariableFont_wght.ttf
- public/fonts/NotoSerifSC-VariableFont_wght.ttf

</details>



Vela utilizes a comprehensive design system built on **Design Tokens**, **CSS Custom Properties**, and a **Zustand-based theme engine**. The system supports four distinct visual modes—Light, Galaxy, Paper, and Dark—ensuring accessibility and comfort for long-form writing across different environments.

## Theme Architecture & Selection

The application's visual state is managed by `theme-store.ts`. This store tracks the current theme and handles the side effect of injecting the corresponding CSS class into the document's root element.

### Supported Themes
Vela defines four primary themes in `theme-store.ts` [src/renderer/src/store/theme-store.ts:3-3]():
*   **Light**: A clean, high-contrast professional interface.
*   **Galaxy**: A deep blue, cosmic-inspired dark mode.
*   **Paper**: A sepia-toned, low-fatigue environment optimized for prose writing.
*   **Dark**: A standard neutral dark mode for low-light environments.

### Theme Switching Mechanism
The `useThemeStore` provides a `setTheme` function that persists the selection to the store and updates the DOM.

```mermaid
graph TD
    subgraph "Theme Store (Zustand)"
        A["setTheme(newTheme)"] --> B["Update State"]
        B --> C["Persist to Store"]
    end

    subgraph "DOM Layer"
        C --> D["Document Root (html/body)"]
        D --> E["Update classList (e.g., class='galaxy')"]
    end

    subgraph "CSS Variable Engine"
        E --> F["src/index.css"]
        F --> G["Apply Theme-Specific Tokens"]
    end
```
**Sources:** [src/renderer/src/store/theme-store.ts:1-25]()

## Design Tokens (`src/tokens/index.ts`)

The design system is formalized in `src/tokens/index.ts`, which acts as the single source of truth for all UI constants. These tokens are exported as TypeScript objects and mapped to CSS variables in `src/index.css`.

### Token Categories
| Category | Description | Key Code Entities |
| :--- | :--- | :--- |
| **Colors** | Semantic color mappings for UI elements. | `colors` |
| **Height** | Standardized heights for TitleBar, StatusBar, etc. | `heights` |
| **Radius** | Border radius constants for buttons and panels. | `radii` |
| **Shadow** | Elevation levels for modals and popovers. | `shadows` |
| **Transition** | Standard timing and easing functions. | `transitions` |
| **Font** | Typography scales and weights. | `fonts` |

**Sources:** [src/renderer/src/tokens/index.ts:1-120]()

## CSS Variable Implementation

The connection between TypeScript tokens and the browser's rendering engine is established in `src/index.css`. This file defines the `:root` variables and theme-specific overrides.

### Global & Variable Mapping
Global variables like heights and font families are defined at the `:root` level, while colors are scoped to theme classes.

```css
/* src/index.css */
:root {
  --titlebar-height: 32px; /* From heights.titleBar */
  --font-inter: "Inter Variable", sans-serif;
}

.light {
  --color-bg: #F7F9FC;
  --color-text: #1A1C1E;
}

.galaxy {
  --color-bg: #0A1628;
  --color-text: #E1E2E5;
}
```

### Typography & Fonts
Vela bundles several high-quality fonts for different writing experiences:
*   **Inter**: Used for the UI shell [public/fonts/Inter-VariableFont_opsz,wght.ttf:1-10]().
*   **LXGW WenKai**: A specialized Chinese font for prose [public/fonts/LXGWWenKai-Regular.ttf:1-10]().
*   **Noto Sans/Serif SC**: Standardized CJK typography [public/fonts/NotoSansSC-VariableFont_wght.ttf:1-10](), [public/fonts/NotoSerifSC-VariableFont_wght.ttf:1-10]().

**Sources:** [src/renderer/src/index.css:1-150](), [src/renderer/src/tokens/index.ts:1-50]()

## Storybook Integration

For component-driven development, Vela uses Storybook. The configuration ensures that components are developed and tested against all four themes in isolation.

### Preview Configuration
The `.storybook/preview.ts` file configures the "Theme" toolbar in the Storybook UI, allowing developers to toggle themes instantly.

*   **Global Types**: Defines the `theme` toolbar item with `light`, `galaxy`, `paper`, and `dark` options [ .storybook/preview.ts:40-52]().
*   **Decorators**: A custom decorator wraps every story in a `div` that applies the selected theme class, ensuring CSS variables are correctly inherited [ .storybook/preview.ts:30-39]().
*   **Backgrounds**: Maps the Storybook canvas background to the actual `color-bg` of the selected theme [ .storybook/preview.ts:14-22]().

### Data Flow in Development
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant SB as Storybook Toolbar
    participant Dec as Theme Decorator
    participant Comp as UI Component

    Dev->>SB: Select "Galaxy" Theme
    SB->>Dec: Update context.globals.theme
    Dec->>Dec: Apply class="galaxy" to wrapper div
    Dec->>Comp: Render Component
    Comp->>Comp: Resolve var(--color-bg) from .galaxy scope
```

**Sources:** [.storybook/preview.ts:1-56](), [.storybook/main.ts:1-17]()

## Implementation Reference Table

| Code Entity | File Path | Role |
| :--- | :--- | :--- |
| `useThemeStore` | `src/renderer/src/store/theme-store.ts` | State management and class injection. |
| `colors`, `fonts` | `src/renderer/src/tokens/index.ts` | Definition of design constants. |
| CSS Variables | `src/renderer/src/index.css` | Mapping tokens to the browser environment. |
| `preview.ts` | `.storybook/preview.ts` | Storybook theme switching logic. |

**Sources:** [src/renderer/src/store/theme-store.ts:1-25](), [src/renderer/src/tokens/index.ts:1-120](), [src/renderer/src/index.css:1-100](), [.storybook/preview.ts:1-56]()

---

# Page: Infrastructure & Tooling

# Infrastructure & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .eslintrc.cjs
- electron-builder.json5
- package.json

</details>



This section provides an overview of the development, build, and quality assurance infrastructure for Vela. The project utilizes a modern web-stack-to-desktop pipeline centered around **Vite**, **Electron**, and **pnpm**, ensuring high performance during development and reliable cross-platform distribution.

### Build Pipeline & Electron Packaging

Vela's build system is orchestrated by `vite` and `electron-vite` plugins to handle the distinct requirements of the Main and Renderer processes. The application is packaged using `electron-builder`, which manages native dependency unpacking for performance-critical modules like SQLite and LanceDB.

*   **Compilation**: The project uses `tsc` for type checking followed by `vite build` for bundling [package.json:11-11]().
*   **Main Process**: Output is directed to `dist-electron/` [package.json:8-8]().
*   **Renderer Process**: Output is directed to `dist/` [electron-builder.json5:18-18]().
*   **Native Modules**: Specific dependencies like `better-sqlite3` and `@lancedb/lancedb` are configured for `asarUnpack` to ensure they function correctly within the Electron environment [electron-builder.json5:6-12]().

For detailed configuration of the build scripts and multi-platform packaging (Windows, macOS, Linux), see **[Build Pipeline & Electron Packaging](#6.1)**.

### Development Workflow & Tooling

The development environment is optimized for rapid iteration using `pnpm` for workspace management and `vite` for Hot Module Replacement (HMR).

| Command | Purpose | File Pointer |
| :--- | :--- | :--- |
| `pnpm dev` | Starts the Vite dev server and launches Electron | [package.json:10-10]() |
| `pnpm rebuild` | Recompiles native `better-sqlite3` for the current platform | [package.json:12-12]() |
| `pnpm preview` | Previews the production build locally | [package.json:14-14]() |

#### Build Artifact Flow
The following diagram illustrates how source code is transformed into a distributable Electron application.

**Diagram: Source to Distribution Pipeline**
```mermaid
graph TD
    subgraph "Source Space"
        SRC["src/"]
        PCK["package.json"]
        EBC["electron-builder.json5"]
    end

    subgraph "Build Space"
        VITE["vite build"]
        TSC["tsc"]
        REBUILD["electron-rebuild"]
    end

    subgraph "Output Space"
        DE["dist-electron/ (Main)"]
        D["dist/ (Renderer)"]
        REL["release/${version}/ (Installer)"]
    end

    SRC --> TSC
    TSC --> VITE
    VITE --> DE
    VITE --> D
    REBUILD -- "better-sqlite3" --> DE
    DE --> EB["electron-builder"]
    D --> EB
    EBC --> EB
    EB --> REL
```
**Sources:** [package.json:9-17](), [electron-builder.json5:14-22]()

---

### Code Quality & Testing

Vela maintains a strict quality gate using ESLint and a comprehensive UI development environment via Storybook. The project integrates TypeScript across the entire stack to ensure type safety between the Main and Renderer processes.

*   **Linting**: The configuration in `.eslintrc.cjs` extends recommended TypeScript and React rules, including specific plugins for `react-hooks` and `storybook` [eslintrc.cjs:4-4]().
*   **Component Documentation**: Storybook is used for isolated component development and visual testing [package.json:15-16]().
*   **Testing Infrastructure**: The setup includes `vitest` for unit testing and Playwright for browser-based integration tests [package.json:71-88]().

#### Code Quality Integration
The diagram below shows how the quality tools interact with the codebase entities.

**Diagram: Quality Assurance Architecture**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Linting Rules"
        "Component Specs"
        "Unit Tests"
    end

    subgraph "Code Entity Space"
        ESL[".eslintrc.cjs"]
        SB["Storybook (.stories.tsx)"]
        VIT["Vitest (vitest.config.ts)"]
    end

    "Linting Rules" -- "Configures" --> ESL
    "Component Specs" -- "Implemented in" --> SB
    "Unit Tests" -- "Executed by" --> VIT

    ESL -- "Validates" --> SRC["src/**/*.ts*"]
    SB -- "Renders" --> COMP["UI Components"]
    VIT -- "Tests" --> UTIL["Shared Utils"]
```
**Sources:** [.eslintrc.cjs:1-14](), [package.json:54-88]()

For details on ESLint rules, Storybook addons (a11y, Vitest, Chromatic), and the test suite structure, see **[Code Quality, Storybook & Testing](#6.2)**.

---
**Sources:**
- [package.json:1-104]()
- [electron-builder.json5:1-55]()
- [.eslintrc.cjs:1-14]()

---

# Page: Build Pipeline & Electron Packaging

# Build Pipeline & Electron Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/icon.icns
- build/icon.ico
- build/icon.png
- electron-builder.json5
- package-lock.json
- package.json

</details>



This section details the build infrastructure of Vela, which leverages a modern toolchain consisting of **Vite**, **electron-vite** (via `vite-plugin-electron`), and **electron-builder**. The pipeline is designed to handle the complexities of a multi-process Electron application, including the compilation of TypeScript, the bundling of React assets, and the packaging of native C++ modules like `better-sqlite3`.

## Build Toolchain Overview

Vela uses a dual-directory output strategy to separate the Main process code from the Renderer process assets. The build is orchestrated by `vite`, which manages the development server and the production bundling of both processes.

### Key Build Directories
*   `dist/`: Contains the bundled frontend assets (HTML, CSS, JS) for the Renderer process. [electron-builder.json5:18-18]()
*   `dist-electron/`: Contains the compiled TypeScript for the Main process and Preload scripts. [package.json:8-8](), [electron-builder.json5:19-19]()
*   `release/`: The final destination for packaged installers and executables. [electron-builder.json5:15-15]()

### Build Process Flow
The following diagram illustrates the transformation from source code to a distributable Electron application.

**Vela Build Pipeline Flow**
```mermaid
graph TD
    subgraph "Source Space"
        SRC_MAIN["src/main/ (TypeScript)"]
        SRC_REND["src/renderer/ (React + TS)"]
        SRC_SHAR["src/shared/ (Types/IPC)"]
    end

    subgraph "Build Engine (Vite)"
        V_MAIN["vite-plugin-electron (Main)"]
        V_REND["@vitejs/plugin-react (Renderer)"]
    end

    subgraph "Output Space"
        DIST_E["dist-electron/main.js"]
        DIST_R["dist/index.html + Assets"]
    end

    subgraph "Packaging (electron-builder)"
        ASAR["ASAR Archive"]
        EXE["Vela.exe / .dmg / .AppImage"]
    end

    SRC_MAIN --> V_MAIN
    SRC_SHAR --> V_MAIN
    SRC_REND --> V_REND
    SRC_SHAR --> V_REND
    
    V_MAIN --> DIST_E
    V_REND --> DIST_R
    
    DIST_E --> ASAR
    DIST_R --> ASAR
    ASAR --> EXE
```
**Sources:** [package.json:8-11](), [electron-builder.json5:17-22]()

---

## Packaging Configuration

Vela uses `electron-builder.json5` to define platform-specific settings, icons, and native module handling. 

### Native Module Handling (ASAR Unpacking)
Because Vela relies on native C++ bindings for its database layer (`better-sqlite3`) and vector store (`lancedb`), these modules cannot be executed directly from within a compressed ASAR archive. The configuration explicitly unpacks these dependencies.

| Dependency | Purpose | Unpack Pattern |
| :--- | :--- | :--- |
| `better-sqlite3` | Local relational storage | `node_modules/better-sqlite3/**/*` |
| `lancedb` | Vector storage for RAG | `node_modules/@lancedb/lancedb-*/**/*` |
| `apache-arrow` | Data format for LanceDB | `node_modules/apache-arrow/**/*` |

**Sources:** [electron-builder.json5:6-12](), [package.json:35-36]()

### Platform Targets
Vela is configured for cross-platform distribution:

*   **Windows**: Produces both an **NSIS installer** and a **portable** executable. It targets the `x64` architecture. [electron-builder.json5:28-39]()
*   **macOS**: Produces a **DMG** installer. [electron-builder.json5:23-27]()
*   **Linux**: Produces an **AppImage**. [electron-builder.json5:50-54]()

### Visual Assets
The build process pulls icons from the `build/` directory for system-level integration.
*   **macOS**: `build/icon.icns` [build/icon.icns:1-1]()
*   **Windows**: `build/icon.ico` [build/icon.ico:1-1]()
*   **General/Linux**: `build/icon.png` [build/icon.png:1-1]()

---

## Execution Scripts

The project lifecycle is managed through `pnpm` scripts defined in `package.json`.

### Development and Build Commands

| Script | Command | Description |
| :--- | :--- | :--- |
| `dev` | `vite` | Starts the Vite development server for the renderer and watches the main process. [package.json:10-10]() |
| `build` | `tsc && vite build && electron-builder` | Type-checks code, bundles assets via Vite, and packages the app via electron-builder. [package.json:11-11]() |
| `rebuild` | `electron-rebuild -f -w better-sqlite3` | Forces a re-compilation of the `better-sqlite3` native module for the current Electron version. [package.json:12-12]() |
| `preview` | `vite preview` | Locally previews the production build of the renderer process. [package.json:14-14]() |

### Dependency Management
The `pnpm` configuration includes specific instructions for `onlyBuiltDependencies` to ensure native modules are correctly handled during the installation phase.

**Code Entity to Build Pipeline Mapping**
```mermaid
graph LR
    subgraph "Code Entities"
        MAIN_ENTRY["main.ts"]
        REBUILD_TOOL["electron-rebuild"]
        SQLITE["better-sqlite3"]
    end

    subgraph "Scripts & Config"
        S_BUILD["npm run build"]
        S_REBUILD["npm run rebuild"]
        EB_CONFIG["electron-builder.json5"]
    end

    MAIN_ENTRY -- "Defined in" --> EB_CONFIG
    SQLITE -- "Target of" --> REBUILD_TOOL
    REBUILD_TOOL -- "Invoked by" --> S_REBUILD
    S_BUILD -- "Triggers" --> EB_CONFIG
```
**Sources:** [package.json:8-12](), [package.json:91-96](), [electron-builder.json5:1-5]()

---

## Summary of Build Output

The following table describes the artifacts produced after running `npm run build`.

| Location | Content | Description |
| :--- | :--- | :--- |
| `dist/` | `index.html`, bundled JS/CSS | The "frontend" of the application. |
| `dist-electron/` | `main.js`, `preload.js` | The entry point and bridge for the Electron environment. |
| `release/{version}/` | `.exe`, `.dmg`, `.AppImage` | The final installers for distribution. |
| `release/{version}/win-unpacked/` | Unpacked binaries | Useful for debugging the packaged state without installing. |

**Sources:** [package.json:8-8](), [electron-builder.json5:14-22]()

---

# Page: Code Quality, Storybook & Testing

# Code Quality, Storybook & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .eslintrc.cjs
- .storybook/main.ts
- .storybook/preview.ts

</details>



This section documents the infrastructure used to ensure code consistency, accessibility, and visual integrity within the Vela project. The system leverages **ESLint** for static analysis, **Storybook** for isolated component development and documentation, and integrated testing tools like **Vitest** and **A11y**.

## Code Quality & Linting

Vela uses a centralized ESLint configuration to enforce coding standards across the TypeScript and React codebase. The configuration is designed to handle the specific needs of an Electron application while ensuring modern React patterns are followed.

### ESLint Configuration (`.eslintrc.cjs`)

The configuration integrates several specialized plugins to maintain high code quality:

*   **TypeScript Support**: Uses `@typescript-eslint/parser` and `@typescript-eslint/recommended` to enforce type safety and catch common TypeScript errors [ .eslintrc.cjs:4-6]().
*   **React Best Practices**: Employs `plugin:react-hooks/recommended` to ensure Hook rules (like dependency arrays) are followed [ .eslintrc.cjs:4-4]().
*   **Fast Refresh**: The `react-refresh/only-export-components` rule is configured to warn when a file exports both components and other entities, which can break React Fast Refresh during development [ .eslintrc.cjs:7-13]().
*   **Storybook Integration**: Includes `plugin:storybook/recommended` to validate story files and best practices [ .eslintrc.cjs:4-4]().

**Entity Association: Linting Infrastructure**

| Entity | Implementation | Role |
| :--- | :--- | :--- |
| **Parser** | `@typescript-eslint/parser` | Interprets TypeScript syntax for the linter [ .eslintrc.cjs:6-6](). |
| **Environment** | `browser`, `es2020` | Defines global variables for the renderer process [ .eslintrc.cjs:3-3](). |
| **Ignored Paths** | `dist`, `build`, `docs`, etc. | Prevents linting of generated artifacts and documentation [ .eslintrc.cjs:5-5](). |

**Sources:** [ .eslintrc.cjs:1-14]()

---

## Storybook Setup

Storybook serves as the primary environment for UI component development and documentation. It allows developers to build and test components in isolation from the Electron main process and complex application state.

### Configuration (`main.ts`)

The Storybook core is powered by the `@storybook/react-vite` framework, ensuring parity with the application's Vite-based build pipeline [ .storybook/main.ts:15-15]().

**Storybook Framework & Addons**

```mermaid
graph TD
    subgraph "Storybook Core"
        Framework["@storybook/react-vite"]
        MainConfig["main.ts"]
    end

    subgraph "Addons"
        Chromatic["@chromatic-com/storybook"]
        Vitest["@storybook/addon-vitest"]
        A11y["@storybook/addon-a11y"]
        Docs["@storybook/addon-docs"]
    end

    MainConfig --> Framework
    MainConfig --> Chromatic
    MainConfig --> Vitest
    MainConfig --> A11y
    MainConfig --> Docs
```

*   **Chromatic**: Used for visual regression testing and cloud-based UI review [ .storybook/main.ts:9-9]().
*   **Vitest**: Integrates unit testing directly into the Storybook interface [ .storybook/main.ts:10-10]().
*   **A11y**: Automatically audits components for Web Content Accessibility Guidelines (WCAG) compliance [ .storybook/main.ts:11-11]().
*   **Docs**: Generates automated documentation and API tables from component props [ .storybook/main.ts:12-12]().

**Sources:** [ .storybook/main.ts:1-17]()

---

## Preview & Theming System

The Storybook preview configuration ensures that components are rendered in an environment that mimics the actual Vela application, particularly regarding the multi-theme system.

### Theme Integration (`preview.ts`)

Vela supports four primary themes: `light`, `galaxy`, `paper`, and `dark` [ .storybook/preview.ts:4-4](). The preview setup synchronizes the Storybook background with the application's CSS theme classes.

**Preview Data Flow**

```mermaid
sequenceDiagram
    participant TB as Toolbar (globalTypes)
    participant ST as Story Decorator
    participant DOM as Preview div (className)
    participant CMP as Component (Story)

    TB->>ST: Set theme (e.g., 'galaxy')
    ST->>DOM: Inject className="galaxy"
    ST->>DOM: Apply background: #0A1628
    DOM->>CMP: Render within theme context
```

*   **Global Types**: Defines a "Theme" selector in the Storybook toolbar, allowing developers to toggle between Vela's visual styles [ .storybook/preview.ts:40-52]().
*   **Decorators**: A global decorator wraps every story in a `div` that applies the selected theme class and basic layout styles (padding, min-height) [ .storybook/preview.ts:30-39]().
*   **CSS Injection**: Imports `../src/index.css` to ensure all design tokens and Tailwind utility classes are available in the preview [ .storybook/preview.ts:2-2]().

### Background Configurations

The `backgrounds` parameter maps each Vela theme to its specific hexadecimal color code to prevent visual jarring when switching themes in the UI:

| Theme Name | Value | Source |
| :--- | :--- | :--- |
| `light` | `#F7F9FC` | [ .storybook/preview.ts:17-17]() |
| `galaxy` | `#0A1628` | [ .storybook/preview.ts:18-18]() |
| `paper` | `#F5F0E8` | [ .storybook/preview.ts:19-19]() |
| `dark` | `#1E1E1E` | [ .storybook/preview.ts:20-20]() |

**Sources:** [ .storybook/preview.ts:1-55]()

---

## Stories Directory Structure

Vela follows a co-location strategy for stories and documentation. Story files are searched for throughout the `src` directory using the following patterns [ .storybook/main.ts:4-7]():

1.  **MDX Documentation**: `src/**/*.mdx` for long-form documentation and design guidelines.
2.  **Component Stories**: `src/**/*.stories.@(js|jsx|mjs|ts|tsx)` for individual component variations.

This structure ensures that UI components are documented immediately adjacent to their implementation, facilitating easier maintenance and discovery.

**Sources:** [ .storybook/main.ts:4-7]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .storybook/preview.ts
- README.md
- electron/database.ts
- electron/embedding.ts
- electron/ipc-handlers.ts
- electron/knowledge-base.ts
- electron/mcp/mcp-manager.ts
- electron/repositories/draft-repository.ts
- electron/repositories/post-process-repository.ts
- electron/utils/config-utils.ts
- electron/vector-store.ts
- src/App.tsx

</details>



This glossary defines the technical terminology, domain-specific concepts, and architectural jargon used within the Vela codebase. It serves as a reference for onboarding engineers to understand the mental models behind the code.

## Core Domain Concepts

### Project Core
The central "ledger" of a novel project. Unlike a simple text file, a Vela project is a structured entity containing the "Architecture Four Pillars" (Premise, Worldbuilding, Characters Arch, Synopsis) and global writing configurations.
*   **Implementation**: Stored in the `project_core` table [electron/database.ts:52-77]().
*   **Key Class**: Managed via `ProjectRepository`.

### Blueprint (章节蓝图)
A structured metadata object for a specific chapter. It acts as the "contract" for the AI during chapter generation, containing the role, purpose, key events, and suspense hooks.
*   **Implementation**: Stored in the `blueprints` table [electron/database.ts:82-95]().
*   **Data Flow**: Workflows read blueprints to construct prompts for the `ChapterPromptBuilder`.

### Post-Process Pipeline (后期管线)
A three-stage automated workflow applied to a generated draft to ensure high-quality output.
1.  **Rewrite**: Structural or stylistic adjustment.
2.  **Refine**: Polishing grammar and fixing typos.
3.  **Review**: AI self-critique from an editor/reader perspective.
*   **Implementation**: Tracked via `PostProcessRepository` [electron/repositories/post-process-repository.ts:35-183]().

### RAG (Retrieval-Augmented Generation)
The system used to prevent "character collapse" or "setting amnesia" by retrieving relevant context from the local knowledge base during AI writing.
*   **Implementation**: Uses `LanceDB` for vector storage [electron/vector-store.ts:9-10]() and `BM25` for full-text search [electron/knowledge-base.ts:8-9]().

---

## Technical Terms & Abbreviations

| Term | Definition | File Reference |
| :--- | :--- | :--- |
| **BYOK** | "Bring Your Own Key" — The philosophy that users provide their own API keys for LLM providers. | [README.md:20-22]() |
| **IPC** | Inter-Process Communication — The bridge between Electron's Main and Renderer processes. | [electron/ipc-handlers.ts:15-29]() |
| **MCP** | Model Context Protocol — An open protocol allowing AI models to interact with external tools/servers. | [electron/mcp/mcp-manager.ts:1-11]() |
| **FTS** | Full-Text Search — Text-based retrieval using SQLite or LanceDB indices. | [electron/knowledge-base.ts:8-9]() |
| **WAL** | Write-Ahead Logging — The SQLite journal mode used for performance and concurrency. | [electron/database.ts:25-25]() |
| **SSE** | Server-Sent Events — A transport method for MCP or LLM streaming. | [electron/mcp/mcp-manager.ts:27-27]() |

---

## Architectural Mapping

### Natural Language to Code Entity Space: Persistence
This diagram maps high-level writing concepts to their specific implementation in the SQLite schema and Repository layer.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["'The Novel Structure'"]
        B["'Chapter Plan'"]
        C["'Character Profile'"]
        D["'Writing Draft'"]
        E["'AI Polish History'"]
    end

    subgraph "Code Entity Space (electron/database.ts)"
        A1["table: project_core"]
        B1["table: blueprints"]
        C1["table: characters"]
        D1["table: drafts"]
        E1["table: post_process_runs"]
    end

    subgraph "Logic Layer (electron/repositories/)"
        A2["ProjectRepository"]
        B2["BlueprintRepository"]
        C2["CharacterRepository"]
        D2["DraftRepository"]
        E2["PostProcessRepository"]
    end

    A --> A1 --> A2
    B --> B1 --> B2
    C --> C1 --> C2
    D --> D1 --> D2
    E --> E1 --> E2
```
**Sources**: [electron/database.ts:47-165](), [electron/repositories/draft-repository.ts:43-213](), [electron/repositories/post-process-repository.ts:35-183]()

### Natural Language to Code Entity Space: AI & RAG
This diagram maps the process of "AI Understanding" to the specific technical modules handling embeddings and vector retrieval.

```mermaid
graph LR
    subgraph "Natural Language Process"
        P1["'Importing Setting Docs'"]
        P2["'Searching for Context'"]
        P3["'Connecting to Claude'"]
    end

    subgraph "Code Entity Space (Main Process)"
        S1["knowledge-base.ts"]
        S2["embedding.ts"]
        S3["vector-store.ts"]
        S4["mcp-manager.ts"]
    end

    subgraph "Functions / Methods"
        F1["importDocument()"]
        F2["generateEmbeddings()"]
        F3["searchWithScope()"]
        F4["connectStdio()"]
    end

    P1 --> S1 --> F1
    F1 --> S2 --> F2
    P2 --> S3 --> F3
    P3 --> S4 --> F4
```
**Sources**: [electron/knowledge-base.ts:49-102](), [electron/embedding.ts:85-106](), [electron/vector-store.ts:71-83](), [electron/mcp/mcp-manager.ts:197-233]()

---

## Implementation Details

### The Content Pool Pattern
Vela uses a "Content Pool" architecture to manage large text blocks efficiently.
*   **Concept**: Instead of storing the full text of a draft inside the `drafts` table, the text is stored in a dedicated `contents` table. The `drafts` and `revisions` tables only store a `content_id`.
*   **Benefit**: This allows multiple versions or revisions to share content or be queried without loading massive text strings into memory during list operations.
*   **Code Reference**: [electron/repositories/draft-repository.ts:1-6](), [electron/database.ts:127-131]()

### Vector Hybrid Search
Vela supports a hybrid retrieval strategy to maximize relevance.
1.  **BM25 (FTS)**: Best for keyword matching (e.g., specific character names like "Kael").
2.  **Vector KNN**: Best for semantic similarity (e.g., "The emotional state of the protagonist").
*   **Implementation**: `searchKnowledge` in `knowledge-base.ts` checks if an API key is available. If yes, it generates a query vector and performs a hybrid search via `vector-store.ts`. If no, it falls back to pure FTS.
*   **Code Reference**: [electron/knowledge-base.ts:109-133](), [electron/vector-store.ts:204-211]()

### Theme Token System
The UI is built on a theme-aware design system using CSS variables and TypeScript tokens.
*   **Themes**: `light`, `galaxy`, `paper`, `dark`.
*   **Implementation**: Storybook previews and the `theme-store.ts` inject these classes into the root `div`.
*   **Code Reference**: [.storybook/preview.ts:4-22](), [src/App.tsx:33-33]()

**Sources**:
- [README.md:185-193]() (Tech Stack Overview)
- [electron/database.ts:1-165]() (Schema definitions)
- [electron/knowledge-base.ts:1-116]() (RAG logic)
- [electron/vector-store.ts:1-106]() (LanceDB operations)
- [electron/repositories/draft-repository.ts:1-213]() (Draft management)
- [electron/repositories/post-process-repository.ts:1-183]() (Pipeline tracking)
- [electron/mcp/mcp-manager.ts:1-233]() (MCP implementation)
- [electron/utils/config-utils.ts:6-53]() (Configuration paths)
- [src/App.tsx:32-176]() (UI Layout)