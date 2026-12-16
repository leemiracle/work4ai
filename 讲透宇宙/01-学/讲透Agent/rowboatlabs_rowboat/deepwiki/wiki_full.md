# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/x-tests.yml](.github/workflows/x-tests.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [apps/x/DEV_SANDBOX.md](apps/x/DEV_SANDBOX.md)
- [apps/x/apps/main/src/node-guard.ts](apps/x/apps/main/src/node-guard.ts)
- [apps/x/apps/server/src/config.ts](apps/x/apps/server/src/config.ts)
- [apps/x/demo.gif](apps/x/demo.gif)
- [apps/x/package.json](apps/x/package.json)
- [apps/x/packages/core/src/apps/constants.ts](apps/x/packages/core/src/apps/constants.ts)
- [apps/x/packages/shared/package.json](apps/x/packages/shared/package.json)
- [apps/x/scripts/dev-sandbox.mjs](apps/x/scripts/dev-sandbox.mjs)
- [assets/readme-dark/apps.png](assets/readme-dark/apps.png)
- [assets/readme-dark/background-agents.png](assets/readme-dark/background-agents.png)
- [assets/readme-dark/brain.png](assets/readme-dark/brain.png)
- [assets/readme-dark/browser.png](assets/readme-dark/browser.png)
- [assets/readme-dark/code-mode.png](assets/readme-dark/code-mode.png)
- [assets/readme-dark/email.png](assets/readme-dark/email.png)
- [assets/readme-dark/hero-video.png](assets/readme-dark/hero-video.png)
- [assets/readme-dark/integrations.png](assets/readme-dark/integrations.png)

</details>



Rowboat is an open-source AI coworker that indexes your work into a living knowledge graph and provides built-in surfaces to act on it. The repository primarily focuses on a **local-first desktop AI coworker** implemented as an Electron application, along with a server for collaborative spaces and a mobile companion.

The core philosophy is **local-first**: your data lives on your machine as plain Markdown files in an Obsidian-compatible vault, giving you complete control and transparency [README.md:173-178]().

## Purpose and Scope

Rowboat is a desktop AI coworker with a memory of your work and built-in surfaces to act on it [README.md:8](). It indexes your work into a living knowledge graph [README.md:37](). The project consists of several key components:

*   **Desktop Application (Rowboat X)**: This is the main Electron-based desktop application (`apps/x`) that provides the user interface and core functionality. It includes features like a knowledge graph ("Brain"), an email client, a built-in browser, meeting notes, and "Code Mode" for AI-driven coding [README.md:58-113]().
*   **Harbor Spaces Server**: A backend server (`apps/harbor`) designed to manage collaborative "Spaces" and facilitate real-time interaction.
*   **Headless Server Package**: A standalone server package (`apps/server`) that provides core Rowboat functionalities, potentially for integration into other systems or for running agents in a headless environment.
*   **Mobile Companion**: A mobile application (not explicitly detailed in the provided files but mentioned in the prompt) that complements the desktop experience.

The system emphasizes a local Markdown knowledge graph philosophy, where all information is stored locally in an editable and inspectable format [README.md:173-178]().

## System Architecture

### High-Level Architecture

```mermaid
graph TD
    subgraph DesktopApp["Desktop Application (Rowboat X)"]
        ElectronMain["Electron Main Process<br/>apps/main"]
        ElectronRenderer["React Renderer<br/>apps/renderer"]
        ElectronPreload["Preload Script<br/>apps/preload"]
        XCore["@x/core Package<br/>packages/core"]
        XShared["@x/shared Package<br/>packages/shared"]
        XClient["@x/client Package<br/>packages/client"]
        
        ElectronMain -->|"IPC"| ElectronRenderer
        ElectronMain --> ElectronPreload
        ElectronMain --> XCore
        ElectronRenderer --> ElectronPreload
        XCore --> XShared
        XCore --> XClient
    end
    
    subgraph BackendServices["Backend Services"]
        HarborServer["Harbor Spaces Server<br/>apps/harbor"]
        StandaloneServer["Rowboat Server Package<br/>apps/server"]
    end
    
    subgraph LocalStorage["Local Filesystem"]
        WorkDir["~/.rowboat/<br/>Workspace Directory"]
        ConfigDir["~/.rowboat/config/<br/>Configuration Files"]
    end
    
    subgraph External["External Integrations"]
        LLMProviders["LLM Providers<br/>(Ollama, LM Studio, APIs)"]
        GoogleAPIs["Google APIs<br/>(Gmail, Calendar)"]
        ExternalTools["External Tools<br/>(Composio, MCP)"]
    end
    
    ElectronMain <--> StandaloneServer
    ElectronMain <--> HarborServer
    XCore <--> WorkDir
    XCore <--> ConfigDir
    XCore <--> LLMProviders
    XCore <--> GoogleAPIs
    XCore <--> ExternalTools
    StandaloneServer <--> WorkDir
    StandaloneServer <--> ConfigDir
    HarborServer <--> WorkDir
```
Sources: [apps/x/package.json:7-17](), [apps/x/scripts/dev-sandbox.mjs:36-37](), [apps/x/apps/server/src/config.ts:15-16](), [apps/x/packages/core/src/apps/constants.ts:7](), [README.md:143-168]()

### Code Entity to System Component Mapping

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A[("Desktop Application")]
        B[("Harbor Spaces Server")]
        C[("Headless Server Package")]
        D[("Local Markdown Knowledge Graph")]
        E[("Workspace Directory")]
        F[("Configuration Files")]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        G["apps/x (Electron App)"]
        H["apps/harbor (Harbor Server)"]
        I["apps/server (Standalone Server)"]
        J["packages/core (Core Logic)"]
        K["packages/shared (Shared Utilities)"]
        L["packages/client (Client-side Logic)"]
        M["~/.rowboat (WorkDir)"]
        N["~/.rowboat/config (ConfigDir)"]
        O["apps/x/scripts/dev-sandbox.mjs (Dev Sandbox)"]
    end

    A --> G
    B --> H
    C --> I
    D --> J
    E --> M
    F --> N

    G --> J
    G --> K
    G --> L
    G --> M
    G --> N
    G --> O
    I --> M
    I --> N
    H --> M
```
Sources: [apps/x/package.json:2-16](), [apps/x/scripts/dev-sandbox.mjs:36-37](), [apps/x/apps/server/src/config.ts:15-16](), [apps/x/packages/core/src/apps/constants.ts:7]()

## Core Concepts

Rowboat is built around several core concepts that enable its functionality as an AI coworker. These include a "Brain" or knowledge graph, the workspace directory, turns and sessions for agent interactions, and various components like agents, skills, and tools. The system also supports collaborative "Spaces," a "Code Mode" for AI-assisted development, and "Mini Apps" for extending functionality. A fundamental principle is the local-first approach, ensuring user data control and privacy.

For details, see [Core Concepts](#1.2).

## Getting Started

To begin using Rowboat, users can install the desktop application. Developers can leverage a development sandbox script for isolated instances. The onboarding process guides users through model setup, account connections, and an introduction to "Code Mode." Configuration files located in `~/.rowboat/config` allow for customization of various aspects of the application.

For details, see [Getting Started](#1.3).

Sources: [README.md:137-168](), [apps/x/scripts/dev-sandbox.mjs:1-151]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/x-tests.yml](.github/workflows/x-tests.yml)
- [apps/harbor/CONTRACT.md](apps/harbor/CONTRACT.md)
- [apps/harbor/packages/protocol/src/api.ts](apps/harbor/packages/protocol/src/api.ts)
- [apps/harbor/packages/server/src/http.ts](apps/harbor/packages/server/src/http.ts)
- [apps/harbor/packages/server/src/memory-store.ts](apps/harbor/packages/server/src/memory-store.ts)
- [apps/harbor/packages/server/src/migrations.ts](apps/harbor/packages/server/src/migrations.ts)
- [apps/harbor/packages/server/src/pg-store.ts](apps/harbor/packages/server/src/pg-store.ts)
- [apps/harbor/packages/server/src/service.ts](apps/harbor/packages/server/src/service.ts)
- [apps/harbor/packages/server/src/store.ts](apps/harbor/packages/server/src/store.ts)
- [apps/harbor/packages/server/test/api.test.ts](apps/harbor/packages/server/test/api.test.ts)
- [apps/harbor/packages/server/test/pg-store.test.ts](apps/harbor/packages/server/test/pg-store.test.ts)
- [apps/x/DEV_SANDBOX.md](apps/x/DEV_SANDBOX.md)
- [apps/x/apps/main/src/browser/extensions.ts](apps/x/apps/main/src/browser/extensions.ts)
- [apps/x/apps/main/src/ipc.ts](apps/x/apps/main/src/ipc.ts)
- [apps/x/apps/main/src/main.ts](apps/x/apps/main/src/main.ts)
- [apps/x/apps/main/src/node-guard.ts](apps/x/apps/main/src/node-guard.ts)
- [apps/x/apps/preload/package.json](apps/x/apps/preload/package.json)
- [apps/x/apps/preload/src/preload.ts](apps/x/apps/preload/src/preload.ts)
- [apps/x/apps/renderer/src/App.tsx](apps/x/apps/renderer/src/App.tsx)
- [apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx](apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx)
- [apps/x/apps/renderer/src/components/chat-sidebar.tsx](apps/x/apps/renderer/src/components/chat-sidebar.tsx)
- [apps/x/apps/renderer/src/components/settings-dialog.tsx](apps/x/apps/renderer/src/components/settings-dialog.tsx)
- [apps/x/apps/renderer/src/global.d.ts](apps/x/apps/renderer/src/global.d.ts)
- [apps/x/apps/server/src/config.ts](apps/x/apps/server/src/config.ts)
- [apps/x/package.json](apps/x/package.json)
- [apps/x/packages/core/src/apps/constants.ts](apps/x/packages/core/src/apps/constants.ts)
- [apps/x/packages/core/src/spaces/client.ts](apps/x/packages/core/src/spaces/client.ts)
- [apps/x/packages/shared/package.json](apps/x/packages/shared/package.json)
- [apps/x/packages/shared/src/ipc.ts](apps/x/packages/shared/src/ipc.ts)
- [apps/x/scripts/dev-sandbox.mjs](apps/x/scripts/dev-sandbox.mjs)

</details>



This document provides a comprehensive overview of the Rowboat repository's system architecture. Rowboat consists of three distinct applications: a **Desktop app** (Rowboat X) for personal knowledge management, a **Web app** for team workflow orchestration, and a **CLI tool** for headless automation and developer workflows.

## Three-Application Architecture

Rowboat is structured as three separate applications that share some common infrastructure but serve different use cases:

**Rowboat Ecosystem Overview**

```mermaid
graph TB
    subgraph Desktop["Desktop Application (Rowboat X)"]
        DesktopApp["Electron App"]
        DesktopUI["React Renderer<br/>App.tsx"]
        MainProcess["Main Process<br/>main.ts"]
        CorePkg["@x/core Package"]
    end
    
    subgraph Web["Web Application"]
        WebApp["Next.js App<br/>apps/rowboat"]
        WorkflowEditor["Workflow Editor"]
        APIRoutes["API Routes"]
    end
    
    subgraph CLI["CLI Tool"]
        CLIApp["rowboatx CLI"]
        CLIRunner["Agent Execution"]
        CLIWeb["Hono Web Frontend"]
    end
    
    subgraph Backend["Backend Services (Docker)"]
        MongoDB[("MongoDB")]
        Redis[("Redis Queue")]
        Qdrant[("Qdrant Vector DB")]
        RAGWorker["rag-worker"]
        JobsWorker["jobs-worker"]
    end
    
    subgraph LocalStorage["Local Storage"]
        Vault["Markdown Vault<br/>~/.rowboat/"]
        KnowledgeGraph["Knowledge Graph"]
    end
    
    subgraph External["External Services"]
        Gmail["Gmail API"]
        Calendar["Google Calendar"]
        Fireflies["Fireflies AI"]
        Granola["Granola.ai"]
        MCPServers["MCP Servers"]
        Composio["Composio API"]
        LLMs["LLM Providers"]
    end
    
    DesktopUI -->|IPC| MainProcess
    MainProcess -->|Uses| CorePkg
    CorePkg -->|Sync| Gmail
    CorePkg -->|Sync| Calendar
    CorePkg -->|Sync| Fireflies
    CorePkg -->|Sync| Granola
    CorePkg -->|File Ops| Vault
    CorePkg -->|Tools| MCPServers
    CorePkg -->|Actions| Composio
    CorePkg -->|AI| LLMs
    
    WebApp --> MongoDB
    WebApp --> Redis
    WebApp --> Qdrant
    APIRoutes --> RAGWorker
    APIRoutes --> JobsWorker
    
    CLIApp -->|Local Files| Vault
    CLIApp -->|AI| LLMs
```

| Application | Purpose | Architecture | Target Users |
|-------------|---------|-------------|--------------|
| **Desktop (Rowboat X)** | Personal knowledge management with AI copilot | Electron app with local Markdown storage | Individual users |
| **Web (Rowboat)** | Team workflow orchestration and testing | Next.js with Docker services [docker-compose.yml:12-66]() | Teams and enterprises |
| **CLI (rowboatx)** | Headless agent execution and local dev UI | Node.js CLI + Hono server + Next.js UI | Developers and automation |

**Sources:**
- [README.md:37-131]()
- [docker-compose.yml:11-203]()

## Desktop Application (Rowboat X) Architecture

Rowboat X is an Electron-based application that emphasizes a local-first approach to knowledge. It consists of a `Main` process managing system-level tasks and a `Renderer` process for the user interface.

**Process and IPC Bridge Architecture**

```mermaid
graph TD
    subgraph Renderer["Renderer Process (React)"]
        App_tsx["App.tsx"]
        ChatSidebar_tsx["ChatSidebar.tsx"]
        ChatInputWithMentions_tsx["ChatInputWithMentions.tsx"]
        SettingsDialog_tsx["SettingsDialog.tsx"]
    end

    subgraph Preload["Preload Process"]
        Preload_ts["preload.ts"]
    end

    subgraph IPC_Communication["IPC Communication"]
        ipcSchemas_ts["ipcSchemas (@x/shared/src/ipc.ts)"]
        ipcMain_ts["ipcMain (@x/apps/main/src/ipc.ts)"]
    end

    subgraph Main["Main Process (Node.js)"]
        main_ts["main.ts"]
        quick_ask_ts["quick-ask.ts"]
        updater_ts["updater.ts"]
        server_host_ts["server-host.ts"]
        browser_view_ts["browser/view.ts"]
    end

    subgraph CorePackages["Core Logic (@x/core)"]
        core_runtime["Runtime (Turns, Sessions)"]
        core_auth["Auth (OAuth, ChatGPT)"]
        core_models["Models (Catalog, Providers)"]
        core_knowledge["Knowledge (Sync, Graph)"]
        core_code_mode["Code Mode (ACP, Engines)"]
        core_apps["Apps (Indexer, Server)"]
        core_spaces_client["Spaces Client"]
    end

    subgraph SharedPackages["Shared Logic (@x/shared)"]
        shared_workspace["workspace.js"]
        shared_runs["runs.js"]
        shared_sessions["sessions.js"]
        shared_turns["turns.js"]
        shared_models["models.js"]
        shared_code_mode["code-mode.js"]
        shared_spaces["spaces.js"]
    end

    subgraph HarborBackend["Harbor Spaces Backend"]
        HarborService_ts["HarborService (apps/harbor/packages/server/src/service.ts)"]
        PgStore_ts["PgStore (apps/harbor/packages/server/src/pg-store.ts)"]
        SpacesProtocol_ts["Spaces Protocol (@rowboat/spaces-protocol)"]
    end

    subgraph MobileClient["Mobile Client (Expo)"]
        MobileApp["Expo App"]
    end

    App_tsx -- "Renders UI" --> ChatSidebar_tsx
    App_tsx -- "Renders UI" --> ChatInputWithMentions_tsx
    App_tsx -- "Renders UI" --> SettingsDialog_tsx

    App_tsx -- "Calls window.ipc.invoke/on" --> Preload_ts
    ChatSidebar_tsx -- "Calls window.ipc.invoke/on" --> Preload_ts
    ChatInputWithMentions_tsx -- "Calls window.ipc.invoke/on" --> Preload_ts
    SettingsDialog_tsx -- "Calls window.ipc.invoke/on" --> Preload_ts

    Preload_ts -- "Exposes window.ipc" --> ipcMain_ts
    ipcMain_ts -- "Handles IPC requests" --> main_ts
    ipcMain_ts -- "Handles IPC requests" --> quick_ask_ts
    ipcMain_ts -- "Handles IPC requests" --> updater_ts
    ipcMain_ts -- "Handles IPC requests" --> server_host_ts
    ipcMain_ts -- "Handles IPC requests" --> browser_view_ts

    ipcSchemas_ts -- "Defines IPC contract" --> ipcMain_ts
    ipcSchemas_ts -- "Defines IPC contract" --> Preload_ts

    main_ts -- "Initializes" --> core_runtime
    main_ts -- "Initializes" --> core_auth
    main_ts -- "Initializes" --> core_models
    main_ts -- "Initializes" --> core_knowledge
    main_ts -- "Initializes" --> core_code_mode
    main_ts -- "Initializes" --> core_apps
    main_ts -- "Initializes" --> core_spaces_client

    core_runtime -- "Uses" --> shared_runs
    core_runtime -- "Uses" --> shared_sessions
    core_runtime -- "Uses" --> shared_turns
    core_models -- "Uses" --> shared_models
    core_code_mode -- "Uses" --> shared_code_mode
    core_spaces_client -- "Uses" --> shared_spaces

    core_spaces_client -- "Communicates via Spaces Protocol" --> HarborService_ts
    HarborService_ts -- "Persists data" --> PgStore_ts
    HarborService_ts -- "Implements" --> SpacesProtocol_ts

    server_host_ts -- "Manages connection" --> MobileApp

    style App_tsx fill:#bbf,stroke:#333,stroke-width:2px
    style ChatSidebar_tsx fill:#bbf,stroke:#333,stroke-width:2px
    style ChatInputWithMentions_tsx fill:#bbf,stroke:#333,stroke-width:2px
    style SettingsDialog_tsx fill:#bbf,stroke:#333,stroke-width:2px
    style Preload_ts fill:#bbf,stroke:#333,stroke-width:2px
    style ipcSchemas_ts fill:#bbf,stroke:#333,stroke-width:2px
    style ipcMain_ts fill:#bbf,stroke:#333,stroke-width:2px
    style main_ts fill:#bbf,stroke:#333,stroke-width:2px
    style quick_ask_ts fill:#bbf,stroke:#333,stroke-width:2px
    style updater_ts fill:#bbf,stroke:#333,stroke-width:2px
    style server_host_ts fill:#bbf,stroke:#333,stroke-width:2px
    style browser_view_ts fill:#bbf,stroke:#333,stroke-width:2px
    style core_runtime fill:#bbf,stroke:#333,stroke-width:2px
    style core_auth fill:#bbf,stroke:#333,stroke-width:2px
    style core_models fill:#bbf,stroke:#333,stroke-width:2px
    style core_knowledge fill:#bbf,stroke:#333,stroke-width:2px
    style core_code_mode fill:#bbf,stroke:#333,stroke-width:2px
    style core_apps fill:#bbf,stroke:#333,stroke-width:2px
    style core_spaces_client fill:#bbf,stroke:#333,stroke-width:2px
    style shared_workspace fill:#bbf,stroke:#333,stroke-width:2px
    style shared_runs fill:#bbf,stroke:#333,stroke-width:2px
    style shared_sessions fill:#bbf,stroke:#333,stroke-width:2px
    style shared_turns fill:#bbf,stroke:#333,stroke-width:2px
    style shared_models fill:#bbf,stroke:#333,stroke-width:2px
    style shared_code_mode fill:#bbf,stroke:#333,stroke-width:2px
    style shared_spaces fill:#bbf,stroke:#333,stroke-width:2px
    style HarborService_ts fill:#bbf,stroke:#333,stroke-width:2px
    style PgStore_ts fill:#bbf,stroke:#333,stroke-width:2px
    style SpacesProtocol_ts fill:#bbf,stroke:#333,stroke-width:2px
    style MobileApp fill:#bbf,stroke:#333,stroke-width:2px
```

The Rowboat X desktop application is built using Electron, separating its functionality into three main processes:

1.  **Main Process:** This Node.js environment (`apps/x/apps/main/src/main.ts` [apps/x/apps/main/src/main.ts:1-818]()) handles operating system interactions, manages windows, and orchestrates background services. It initializes the core logic from `@x/core` and sets up IPC handlers.
2.  **Renderer Process:** This is the user interface, built with React (`apps/x/apps/renderer/src/App.tsx` [apps/x/apps/renderer/src/App.tsx:1-8022]()). It renders the application's various views, such as chat sessions (`ChatSidebar.tsx` [apps/x/apps/renderer/src/components/chat-sidebar.tsx:1-551]()), settings (`SettingsDialog.tsx` [apps/x/apps/renderer/src/components/settings-dialog.tsx:1-2211]()), and the chat input (`ChatInputWithMentions.tsx` [apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx:1-1623]()).
3.  **Preload Process:** A sandboxed script (`apps/x/apps/preload/src/preload.ts` [apps/x/apps/preload/src/preload.ts:1-79]()) that runs before the renderer process loads. It exposes a secure `window.ipc` bridge to the renderer, allowing it to communicate with the main process without direct Node.js access.

### Inter-Process Communication (IPC)

Communication between the Renderer and Main processes is facilitated by a type-safe IPC layer:

*   **`@x/shared/src/ipc.ts`**: This package defines the `ipcSchemas` [apps/x/packages/shared/src/ipc.ts:140-140]() using Zod, which are the single source of truth for all IPC requests and responses. This ensures that data exchanged between processes adheres to a defined contract, preventing runtime errors.
*   **`apps/x/apps/preload/src/preload.ts`**: The preload script exposes the `window.ipc` object, which is an API for the renderer to `invoke` methods on the main process and `on` events from it.
*   **`apps/x/apps/main/src/ipc.ts`**: The main process registers handlers for these IPC calls using `ipcMain` [apps/x/apps/main/src/ipc.ts:1-3145](). It also emits events that the renderer can subscribe to.

### Core Packages

The desktop application leverages several internal packages:

*   **`@x/core`**: This package contains the core business logic, including the agent runtime, authentication flows, model management, knowledge graph building, code mode functionality, and mini-app hosting. It's designed to be platform-agnostic where possible.
*   **`@x/shared`**: This package holds shared types, utility functions, and the IPC schemas used across different parts of the Rowboat ecosystem, including the desktop app and potentially other clients.
*   **`@x/client`**: This package provides client-side utilities and APIs for interacting with various Rowboat services.

### Standalone Server and Mobile Client

The desktop application can also act as a host for a standalone server (`apps/x/apps/server/src/config.ts` [apps/x/apps/server/src/config.ts:1-43]()), which enables features like mobile client pairing.

*   **Mobile Client**: An Expo-based mobile application connects to the desktop app's standalone server, allowing users to interact with Rowboat on their mobile devices. This connection is managed by the `server-host.ts` [apps/x/apps/main/src/server-host.ts:1-100]() in the main process.

### Harbor Spaces Backend

For collaborative features, Rowboat integrates with the Harbor Spaces backend.

*   **`@rowboat/spaces-protocol`**: This package defines the wire-level contract between the Harbor server and its clients [apps/harbor/CONTRACT.md:1-98](). It ensures structural compatibility between client and server.
*   **`apps/harbor/packages/server/src/service.ts`**: The `HarborService` [apps/harbor/packages/server/src/service.ts:106-121]() is the core implementation of the Spaces protocol, handling operations like creating spaces, managing members, and processing changesets.
*   **`apps/harbor/packages/server/src/pg-store.ts`**: The `PgStore` [apps/harbor/packages/server/src/pg-store.ts:198-219]() manages persistent storage for Harbor, primarily using PostgreSQL. It handles data models for members, spaces, changesets, topics, and messages, with schema migrations defined in `migrations.ts` [apps/harbor/packages/server/src/migrations.ts:1-503]().

**Key Architectural Components:**
- **IPC Validation:** All communication between processes is strictly validated using Zod schemas defined in `ipcSchemas` [apps/x/packages/shared/src/ipc.ts:140-140]().
- **Companion Window:** The `QuickAskBar` is a specialized, always-on-top window that serves as both a Spotlight-style search bar and a pinned call pill [apps/x/apps/main/src/quick-ask.ts:5-31]().
- **Background Sync:** The main process initializes various sync services (Gmail, Outlook, Slack, Fireflies) that populate the local knowledge graph [apps/x/apps/main/src/main.ts:23-42]().
- **Video/Voice Mode:** A dedicated frame pipeline captures webcam and screen data at 1 fps, sending it to LLMs as multimodal input [apps/x/VIDEO_MODE.md:98-118]().

**Sources:**
- [apps/x/apps/main/src/main.ts:1-82]()
- [apps/x/apps/main/src/ipc.ts:1-125]()
- [apps/x/packages/shared/src/ipc.ts:35-192]()
- [apps/x/apps/main/src/quick-ask.ts:1-31]()
- [apps/x/VIDEO_MODE.md:1-125]()
- [apps/x/apps/renderer/src/App.tsx:1-118]()
- [apps/x/apps/renderer/src/components/chat-sidebar.tsx:1-162]()
- [apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx:1-209]()
- [apps/x/apps/renderer/src/components/settings-dialog.tsx:1-200]()
- [apps/x/apps/preload/src/preload.ts:1-79]()
- [apps/x/package.json:1-44]()
- [apps/harbor/CONTRACT.md:1-98]()
- [apps/harbor/packages/server/src/service.ts:1-187]()
- [apps/harbor/packages/server/src/pg-store.ts:1-225]()
- [apps/harbor/packages/server/src/migrations.ts:1-168]()

## Web Application Architecture

The Web app is a Next.js application [apps/rowboat/package.json:54-54]() that manages team-based projects and AI agents. It follows a Clean Architecture pattern, using use-cases and repositories to decouple business logic from infrastructure.

**Web App Service Architecture**

```mermaid
graph TB
    subgraph Frontend["Frontend (apps/rowboat)"]
        WorkflowEditor["Workflow Editor"]
        Playground["Playground UI"]
        HomeComponent["Home Component<br/>apps/rowboat/app/page.tsx"]
    end
    
    subgraph Infrastructure["Infrastructure (Docker)"]
        MongoDB[("MongoDB<br/>mongodb://mongo:27017/rowboat")]
        Redis[("Redis Queue<br/>redis://redis:6379")]
        Qdrant[("Qdrant Vector DB<br/>http://qdrant:6333")]
    end
    
    subgraph Workers["Background Workers"]
        RAGWorker["rag-worker<br/>scripts.Dockerfile"]
        JobsWorker["jobs-worker<br/>scripts.Dockerfile"]
    end
    
    HomeComponent -->|Redirects| WorkflowEditor
    RAGWorker --> Qdrant
    JobsWorker --> Redis
    WebApp --> MongoDB
```

**Infrastructure Details:**
- **Containerization:** The application and its support services (MongoDB, Redis, Qdrant) are orchestrated via Docker Compose [docker-compose.yml:11-203]().
- **Environment Configuration:** Feature flags like `USE_RAG`, `USE_AUTH`, and `USE_COMPOSIO_TOOLS` control application behavior [docker-compose.yml:18-63]().
- **RAG Pipeline:** The `rag-worker` service [docker-compose.yml:152-181]() handles background ingestion of data into the Qdrant vector database, supporting providers like Gemini for file parsing [docker-compose.yml:165-165]().
- **Scheduled Tasks:** The `jobs-worker` [docker-compose.yml:182-202]() processes recurring jobs and triggers, utilizing the core provider models configured via environment variables [docker-compose.yml:193-196]().

**Sources:**
- [docker-compose.yml:1-203]()
- [apps/rowboat/package.json:1-88]()
- [apps/rowboat/app/page.tsx:1-12]()

## Data Flow and External Services

Rowboat acts as an aggregator of professional context, syncing data from various external platforms into a local or managed knowledge graph.

**Context Ingestion and Tool Execution Flow**

```mermaid
graph LR
    subgraph External_APIs["External Services"]
        Gmail["Gmail/Calendar"]
        Composio["Composio.dev"]
        Firecrawl["Firecrawl Scraping"]
        S3["AWS S3 Uploads"]
    end

    subgraph Rowboat_Core["Rowboat Processing"]
        SyncService["Sync Services"]
        Scraper["RAG Scraper"]
        ToolManager["Tool Manager"]
    end

    subgraph Storage["Storage Layer"]
        MarkdownVault["Obsidian-compatible Vault<br/>Markdown + Backlinks"]
        VectorDB["Qdrant Vectors"]
    end

    Gmail --> SyncService
    SyncService --> MarkdownVault
    Firecrawl --> Scraper
    Scraper --> VectorDB
    S3 --> VectorDB
    ToolManager --> Composio
    MarkdownVault --> ToolManager
```

**Key Integration Points:**
- **Obsidian Compatibility:** The system maintains a "working memory" as plain Markdown notes with backlinks, allowing users to inspect the knowledge graph using standard tools [README.md:173-179]().
- **Composio Integration:** Rowboat leverages Composio for a library of product integrations (Slack, GitHub, etc.) [README.md:159-160]().
- **Local-First Design:** By default, data is stored locally as Markdown to avoid proprietary lock-in and ensure privacy [README.md:177-177]().

**Sources:**
- [README.md:153-190]()
- [docker-compose.yml:32-42]()

## Build and Distribution System

The repository uses a unified build system to package the applications for different platforms.

| Component | Tooling | Purpose |
|-----------|---------|---------|
| **Monorepo** | pnpm workspaces | Dependency management across apps and packages |
| **Web Deployment** | Docker Compose | Orchestrates the Next.js app, workers, and databases [docker-compose.yml:1-11]() |
| **Desktop Build** | Electron Forge / Squirrel | Packages the desktop app for distribution [apps/x/apps/main/src/main.ts:56-56]() |
| **Environment** | `.env` | Configuration for API keys and feature flags [docker-compose.yml:18-63]() |

**Sources:**
- [docker-compose.yml:1-203]()
- [apps/rowboat/package.json:1-88]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [apps/x/demo.gif](apps/x/demo.gif)
- [apps/x/packages/core/docs/turn-runtime-design.md](apps/x/packages/core/docs/turn-runtime-design.md)
- [apps/x/packages/core/src/config/turn_limits.test.ts](apps/x/packages/core/src/config/turn_limits.test.ts)
- [apps/x/packages/core/src/config/turn_limits.ts](apps/x/packages/core/src/config/turn_limits.ts)
- [apps/x/packages/core/src/di/container.ts](apps/x/packages/core/src/di/container.ts)
- [apps/x/packages/core/src/knowledge/README.md](apps/x/packages/core/src/knowledge/README.md)
- [apps/x/packages/core/src/knowledge/agent_notes_agent.ts](apps/x/packages/core/src/knowledge/agent_notes_agent.ts)
- [apps/x/packages/core/src/knowledge/graph_state.ts](apps/x/packages/core/src/knowledge/graph_state.ts)
- [apps/x/packages/core/src/knowledge/note_curation.ts](apps/x/packages/core/src/knowledge/note_curation.ts)
- [apps/x/packages/core/src/runtime/assembly/spawn-agent.test.ts](apps/x/packages/core/src/runtime/assembly/spawn-agent.test.ts)
- [apps/x/packages/core/src/runtime/assembly/spawn-agent.ts](apps/x/packages/core/src/runtime/assembly/spawn-agent.ts)
- [apps/x/packages/core/src/runtime/turns/bridges/index.ts](apps/x/packages/core/src/runtime/turns/bridges/index.ts)
- [apps/x/packages/core/src/runtime/turns/runtime.test.ts](apps/x/packages/core/src/runtime/turns/runtime.test.ts)
- [apps/x/packages/core/src/runtime/turns/runtime.ts](apps/x/packages/core/src/runtime/turns/runtime.ts)
- [apps/x/packages/shared/src/index.ts](apps/x/packages/shared/src/index.ts)
- [apps/x/packages/shared/src/turn-limits.ts](apps/x/packages/shared/src/turn-limits.ts)
- [apps/x/packages/shared/src/turns.test.ts](apps/x/packages/shared/src/turns.test.ts)
- [apps/x/packages/shared/src/turns.ts](apps/x/packages/shared/src/turns.ts)

</details>



This page explains the fundamental concepts used throughout the Rowboat ecosystem. These concepts form the foundation for understanding how the Desktop app, Web app, and CLI tool operate.

For architectural details about how these applications are structured, see [System Architecture](). For application-specific features and workflows, see [Desktop Application](), [Web Application](), and [CLI Tool]().

---

## Local-First vs Team-Oriented Paradigms

Rowboat implements two distinct architectural philosophies depending on the application:

### Desktop App: Local-First Knowledge Management

The Desktop application (Rowboat X) stores all data locally as plain Markdown files in a workspace directory (defaults to `~/.rowboat`). This vault is Obsidian-compatible and user-controlled.

**File Structure:**
```
~/.rowboat/
├── agents/              # Agent definitions (*.json)
├── turns/               # Execution history (*.jsonl)
├── config/              # Configuration files
│   ├── models.json      # LLM provider keys and defaults
│   ├── mcp.json         # MCP server definitions
│   └── note_creation.json # Onboarding and note config
├── gmail_sync/          # Synced emails (*.md)
├── calendar_sync/       # Calendar events (*.md)
├── suggested-topics.md  # LLM-suggested entities to track
└── knowledge/           # Structured knowledge graph
    ├── People/          # Entity notes for contacts
    ├── Organizations/   # Entity notes for companies
    ├── Projects/        # Tracked work initiatives
    ├── Topics/          # Subject matter notes
    ├── Meetings/        # Fireflies/Granola transcripts
    └── Agent Notes/     # Persistent user memory (user.md, preferences.md)
```

**Key Principle:** Context accumulates over time rather than being reconstructed on demand. An AI agent processes raw synced data and extracts entities into structured notes within the `knowledge/` directory [apps/x/packages/core/src/knowledge/README.md:10-11]().

Sources: [apps/x/packages/core/src/knowledge/README.md:10-11](), [README.md:173-179](), [apps/x/packages/core/src/knowledge/graph_state.ts:11-12]()

### Web App: Team-Oriented Workflows

The Web application stores data in MongoDB and uses workflows to define reusable agent configurations for teams.

**Data Model:**
- **Projects** - Team workspaces with isolated configurations, API keys, and webhooks.
- **Workflows** - Versioned agent configurations (draft vs live) containing agents, tools, and prompts.
- **Conversations** - Chat sessions with execution history.
- **Data Sources** - Uploaded files, S3 objects, or scraped URLs for RAG.

Sources: No direct file citations for the web app were provided in the given content.

---

## Brain/Knowledge Graph

The Brain, also known as the Knowledge Graph, is a collection of interlinked Markdown files representing People, Organizations, Projects, and Topics. It's an "Obsidian-style backlinked knowledge graph" [README.md:61-62]().

### Build Pipeline
The `buildGraph` orchestrator [apps/x/packages/core/src/knowledge/README.md:7-11]() processes source files (emails, meetings, voice memos) to update the graph. It uses a `note_creation` agent [apps/x/packages/core/src/knowledge/README.md:10-11]() that follows strict "admission" rules to avoid noise.

- **Email Reply Gate:** A new People or Organization note is created from an email ONLY if the user has replied at least once in the thread. This logic is part of the `note_creation` agent's prompt [apps/x/packages/core/src/knowledge/README.md:17-18]().
- **Admission Logic:** Files are classified based on strictness levels configured in `~/.rowboat/config/note_creation.json` [apps/x/packages/core/src/knowledge/README.md:149-159]().

### Curation
Because the graph only appends data during creation, a `note_curation` agent (the "gardener") runs daily to collapse old activity, promote recurring patterns into "Key facts", and reconcile drift [apps/x/packages/core/src/knowledge/README.md:13-15](). This process is triggered by `curateNotes()` in `build_graph.ts` [apps/x/packages/core/src/knowledge/README.md:13-15]().

### State Management
The knowledge graph uses a hybrid `mtime` + `hash` approach for change detection, storing state in `~/.rowboat/knowledge_graph_state.json` [apps/x/packages/core/src/knowledge/graph_state.ts:11-12]().
- `loadState()`: Loads the graph state from disk [apps/x/packages/core/src/knowledge/graph_state.ts:28-41]().
- `saveState()`: Saves the current state to disk [apps/x/packages/core/src/knowledge/graph_state.ts:45-52]().
- `hasFileChanged()`: Checks if a file has changed using `mtime` and content hash [apps/x/packages/core/src/knowledge/graph_state.ts:67-87]().
- `markFileAsProcessed()`: Updates the state after a file is processed [apps/x/packages/core/src/knowledge/graph_state.ts:90-101]().

#### Knowledge Graph State Management
```mermaid
graph TD
    A[Source Files: Emails, Meetings, etc.] --> B{buildGraph()};
    B --> C[loadState() from ~/.rowboat/knowledge_graph_state.json];
    C --> D{getFilesToProcess(sourceDir, state)};
    D -- For each file --> E{hasFileChanged(filePath, state)};
    E -- Yes --> F[Process file with note_creation agent];
    F --> G[Create/Update notes in ~/.rowboat/knowledge/];
    G --> H{markFileAsProcessed(filePath, state)};
    H --> I[saveState() to ~/.rowboat/knowledge_graph_state.json];
    E -- No --> J[Skip file];
    B --> K[curateNotes() with note_curation agent];
    K --> G;

    subgraph "File Change Detection"
        D_sub[hasFileChanged(filePath, state)]
        D_sub --> D1{FileState exists?};
        D1 -- No --> D2[Return true (new file)];
        D1 -- Yes --> D3{Compare current mtime with stored mtime};
        D3 -- Same --> D4[Return false];
        D3 -- Different --> D5{Compute current content hash};
        D5 --> D6{Compare current hash with stored hash};
        D6 -- Same --> D7[Return false (false positive)];
        D6 -- Different --> D8[Return true (file changed)];
    end
```
Sources: [apps/x/packages/core/src/knowledge/README.md:7-11](), [apps/x/packages/core/src/knowledge/README.md:13-15](), [apps/x/packages/core/src/knowledge/README.md:17-18](), [apps/x/packages/core/src/knowledge/README.md:149-159](), [apps/x/packages/core/src/knowledge/graph_state.ts:11-12](), [apps/x/packages/core/src/knowledge/graph_state.ts:28-41](), [apps/x/packages/core/src/knowledge/graph_state.ts:45-52](), [apps/x/packages/core/src/knowledge/graph_state.ts:67-87](), [apps/x/packages/core/src/knowledge/graph_state.ts:90-101]()

---

## Turns and Sessions

The core execution unit in Rowboat is a **Turn**. A turn represents a single agent's work in response to an input, potentially involving multiple model calls and tool executions. A **Session** is an optional higher-level concept that groups related turns into a conversation.

### Turn
A turn starts with one user input and encompasses all agent work until a final response, suspension, or terminal outcome [apps/x/packages/core/docs/turn-runtime-design.md:63-65]().
- **Durable Log:** Every durable fact of a turn is persisted to an append-only JSONL file per turn in `~/.rowboat/turns/` [apps/x/packages/core/docs/turn-runtime-design.md:33-34](). This log is the source of truth, allowing deterministic recovery after restarts [apps/x/packages/core/docs/turn-runtime-design.md:113-114]().
- **`TurnRuntime`:** The central component for executing turns [apps/x/packages/core/src/runtime/turns/runtime.ts:86](). It's an immutable dependency container, reconstructing state from the repository for each invocation [apps/x/packages/core/docs/turn-runtime-design.md:136-138]().
- **`reduceTurn`:** A pure function that reconstructs the current state of a turn by replaying its JSONL event log [apps/x/packages/shared/src/turns.ts:17-18]().
- **Events:** Turn events describe facts (e.g., `model_call_requested`, `tool_invocation_requested`, `turn_completed`) [apps/x/packages/core/docs/turn-runtime-design.md:125-131]().
- **Durable Barriers:** Events representing intent to perform side effects are appended *before* the side effect begins, ensuring conservative recovery [apps/x/packages/core/docs/turn-runtime-design.md:145-157]().

#### Turn Execution Flow
```mermaid
graph TD
    A[User Input] --> B{createTurn(input)};
    B --> C[Resolve Agent Snapshot];
    C --> D[Persist TurnCreated event to JSONL];
    D --> E{advanceTurn() loop};
    E -- Model Call Requested --> F[Persist ModelCallRequested event];
    F --> G[Call Model];
    G -- Model Response (Tool Calls/Text) --> H[Persist ModelStepEvent/ModelCallCompleted];
    H -- Tool Invocation Requested --> I[Persist ToolInvocationRequested event];
    I --> J{Check Permissions};
    J -- Permission Required --> K[Persist ToolPermissionRequired event];
    K -- Human/Auto Resolution --> L[Persist ToolPermissionResolved event];
    L --> M[Execute Tool];
    M -- Tool Result --> N[Persist ToolResult event];
    N --> E;
    E -- Final Response / Suspension / Failure --> O[Persist TurnCompleted/TurnSuspended/TurnFailed event];
    O --> P[Turn Outcome];

    subgraph "TurnRuntime (apps/x/packages/core/src/runtime/turns/runtime.ts)"
        B; C; E; G; J; M; O;
    end

    subgraph "Turn Log (JSONL)"
        D; F; H; I; K; L; N; O;
    end
```
Sources: [apps/x/packages/core/docs/turn-runtime-design.md:63-65](), [apps/x/packages/core/docs/turn-runtime-design.md:33-34](), [apps/x/packages/core/docs/turn-runtime-design.md:113-114](), [apps/x/packages/core/src/runtime/turns/runtime.ts:86](), [apps/x/packages/core/docs/turn-runtime-design.md:136-138](), [apps/x/packages/shared/src/turns.ts:17-18](), [apps/x/packages/core/docs/turn-runtime-design.md:125-131](), [apps/x/packages/core/docs/turn-runtime-design.md:145-157]()

### Session
A session is an optional higher-level conversation and scheduling concept. A turn has a `sessionId`, but turn execution does not read session state [apps/x/packages/core/docs/turn-runtime-design.md:81-85](). The session layer handles:
- Turn ordering
- Queued user messages
- Context construction and pruning from prior turns
- Session-wide permission grants

Sources: [apps/x/packages/core/docs/turn-runtime-design.md:81-85](), [apps/x/packages/core/docs/turn-runtime-design.md:87-95]()

---

## Agents

An **Agent** is a reusable execution preset consisting of a system prompt, a model/provider selection, and a set of tools [apps/x/packages/core/docs/turn-runtime-design.md:97-102]().
- **Resolution:** An agent is resolved once when a turn is created, creating an immutable execution snapshot for the turn's lifetime [apps/x/packages/core/docs/turn-runtime-design.md:106-107]().
- **`RequestedAgent`:** Represents how an agent is requested, either by `agentId` or as an `InlineAgentSpec` [apps/x/packages/shared/src/turns.ts:76]().
- **`ResolvedAgentSnapshot`:** The immutable snapshot of an agent's configuration (system prompt, model, tools) at the time of turn creation. It can be inherited from previous turns to save space [apps/x/packages/shared/src/turns.ts:100-106]().
- **`IAgentResolver`:** Interface for resolving requested agents into `ResolvedAgent` snapshots [apps/x/packages/core/src/runtime/turns/agent-resolver.ts](). Implementations include `RealAgentResolver` and `InlineAgentResolver` [apps/x/packages/core/src/di/container.ts:50-52]().

#### Agent Resolution
```mermaid
graph TD
    A[CreateTurnInput] --> B{IAgentResolver.resolve(input.agent)};
    B --> C{Is agent an InlineAgentSpec?};
    C -- Yes --> D[InlineAgentResolver];
    C -- No --> E[RealAgentResolver (from FSAgentsRepo)];
    D --> F[ResolvedAgentSnapshot];
    E --> F;
    F --> G[TurnCreated event];
```
Sources: [apps/x/packages/core/docs/turn-runtime-design.md:97-102](), [apps/x/packages/core/docs/turn-runtime-design.md:106-107](), [apps/x/packages/shared/src/turns.ts:76](), [apps/x/packages/shared/src/turns.ts:100-106](), [apps/x/packages/core/src/runtime/turns/agent-resolver.ts](), [apps/x/packages/core/src/di/container.ts:50-52]()

---

## Skills and Tools

**Skills** are high-level capabilities that agents possess, often implemented using a collection of **Tools**. A **Tool** is a specific function an agent can call to perform an action.

- **`ToolDescriptor`:** Defines a tool's metadata, including `toolId`, `name`, `description`, `inputSchema`, `execution` type (`sync` or `async`), and `requiresHuman` flag [apps/x/packages/shared/src/turns.ts:84-91]().
- **`IToolRegistry`:** Interface for resolving `ToolDescriptor`s into `RuntimeTool`s [apps/x/packages/core/src/runtime/turns/tool-registry.ts](). `RealToolRegistry` is the concrete implementation [apps/x/packages/core/src/di/container.ts:54]().
- **Tool Execution:**
    - **Sync Tools:** Execute immediately and return a result within the same model call [apps/x/packages/core/docs/turn-runtime-design.md:163-166]().
    - **Async Tools:** May take time, requiring the turn to suspend and resume later with the result [apps/x/packages/core/docs/turn-runtime-design.md:167]().
- **Tool Domains:** Tools are categorized into domains (e.g., files, memory, browser, code) which often correspond to permission boundaries.

#### Tool Execution Flow
```mermaid
graph TD
    A[Model generates Tool Call] --> B[Persist ToolInvocationRequested event];
    B --> C{ToolDescriptor.requiresHuman?};
    C -- Yes --> D{IPermissionChecker.check(toolCall)};
    D -- Permission Required --> E[Persist ToolPermissionRequired event];
    E -- Human/Auto Resolution --> F[Persist ToolPermissionResolved event];
    F -- Denied --> G[Tool Failed];
    F -- Granted --> H{ToolDescriptor.execution == "sync"?};
    H -- Yes --> I[Execute Sync Tool (RuntimeTool.execute)];
    H -- No --> J[Expose Async Tool Request];
    I --> K[Persist ToolResult event];
    J --> L[Turn Suspends];
    L -- Async Tool Result Received --> M[Persist ToolResult event];
    K --> N[Continue Turn (next model call)];
    M --> N;
```
Sources: [apps/x/packages/shared/src/turns.ts:84-91](), [apps/x/packages/core/src/runtime/turns/tool-registry.ts](), [apps/x/packages/core/src/di/container.ts:54](), [apps/x/packages/core/docs/turn-runtime-design.md:163-166](), [apps/x/packages/core/docs/turn-runtime-design.md:167]()

---

## Permissions

Permissions govern what actions an agent can take, especially when interacting with external systems or sensitive user data.
- **`IPermissionChecker`:** Determines if a tool call requires human approval or can be auto-approved [apps/x/packages/core/src/runtime/turns/permission.ts](). `RealPermissionChecker` is the concrete implementation [apps/x/packages/core/src/di/container.ts:55]().
- **`IPermissionClassifier`:** Classifies tool calls to help the permission checker make decisions [apps/x/packages/core/src/runtime/turns/permission.ts](). `RealPermissionClassifier` is the concrete implementation [apps/x/packages/core/src/di/container.ts:56]().
- **`ToolPermissionRequired`:** An event indicating that a tool call needs permission [apps/x/packages/shared/src/turns.ts:190]().
- **`ToolPermissionResolved`:** An event indicating that a permission request has been resolved (granted or denied) [apps/x/packages/shared/src/turns.ts:230]().
- **`autoPermission`:** A configuration option for a turn that allows certain permissions to be automatically granted without human intervention [apps/x/packages/shared/src/turns.ts:183]().

Sources: [apps/x/packages/core/src/runtime/turns/permission.ts](), [apps/x/packages/core/src/di/container.ts:55](), [apps/x/packages/core/src/di/container.ts:56](), [apps/x/packages/shared/src/turns.ts:190](), [apps/x/packages/shared/src/turns.ts:230](), [apps/x/packages/shared/src/turns.ts:183]()

---

## Spaces

Spaces are collaborative environments within Rowboat, backed by the Harbor server. They allow users to share information and work together.

Sources: No specific file citations for Spaces implementation details were provided in the given content, beyond `apps/x/packages/shared/src/spaces.ts` which only exports a namespace.

---

## Code Mode

Code Mode allows users to spin up parallel coding agents (e.g., with Claude Code or Codex) and have Rowboat drive them with relevant work context [README.md:107-109]().
- **ACP Adapters:** Agent Client Protocol (ACP) adapters manage connections to coding agents.
- **Code Sessions:** Represent an active coding interaction, managed by `CodeSessionService` [apps/x/packages/core/src/di/container.ts:25]().
- **Git Integration:** Code Mode integrates with Git for version control.
- **Terminals:** Provides terminal access for coding agents.

Sources: [README.md:107-109](), [apps/x/packages/shared/src/code-sessions.ts](), [apps/x/packages/core/src/di/container.ts:25]()

---

## Mini Apps

Mini Apps are custom work surfaces that can be built and hosted within Rowboat. They have access to all tools and integrations, and can be shared with other users [README.md:116-121]().

Sources: [README.md:116-121](), [apps/x/packages/shared/src/rowboat-app.ts]()

---

## Local-First Philosophy

Rowboat's desktop application embraces a local-first philosophy, meaning:
- **Data Ownership:** All user data (knowledge graph, turns, configurations) resides on the user's machine, typically in the `~/.rowboat` directory.
- **Plain Markdown:** The knowledge graph is stored as plain Markdown files, making it human-readable, editable, and compatible with other tools like Obsidian [README.md:176-177]().
- **Durability and Inspectability:** The append-only JSONL logs for turns provide a durable, inspectable record of all agent activity [apps/x/packages/core/docs/turn-runtime-design.md:33-34]().
- **Offline Capability:** Core functionalities are designed to work offline.

Sources: [README.md:173-179](), [apps/x/packages/core/docs/turn-runtime-design.md:33-34]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/x-tests.yml](.github/workflows/x-tests.yml)
- [apps/x/DEV_SANDBOX.md](apps/x/DEV_SANDBOX.md)
- [apps/x/apps/main/src/node-guard.ts](apps/x/apps/main/src/node-guard.ts)
- [apps/x/apps/renderer/src/assets/tour/apps.mp3](apps/x/apps/renderer/src/assets/tour/apps.mp3)
- [apps/x/apps/renderer/src/components/onboarding/index.tsx](apps/x/apps/renderer/src/components/onboarding/index.tsx)
- [apps/x/apps/renderer/src/components/onboarding/step-indicator.tsx](apps/x/apps/renderer/src/components/onboarding/step-indicator.tsx)
- [apps/x/apps/renderer/src/components/onboarding/steps/code-mode-step.tsx](apps/x/apps/renderer/src/components/onboarding/steps/code-mode-step.tsx)
- [apps/x/apps/renderer/src/components/onboarding/steps/completion-step.tsx](apps/x/apps/renderer/src/components/onboarding/steps/completion-step.tsx)
- [apps/x/apps/renderer/src/components/onboarding/steps/connect-accounts-step.tsx](apps/x/apps/renderer/src/components/onboarding/steps/connect-accounts-step.tsx)
- [apps/x/apps/renderer/src/components/onboarding/steps/llm-setup-step.tsx](apps/x/apps/renderer/src/components/onboarding/steps/llm-setup-step.tsx)
- [apps/x/apps/renderer/src/components/onboarding/steps/welcome-step.tsx](apps/x/apps/renderer/src/components/onboarding/steps/welcome-step.tsx)
- [apps/x/apps/renderer/src/components/onboarding/use-onboarding-state.ts](apps/x/apps/renderer/src/components/onboarding/use-onboarding-state.ts)
- [apps/x/apps/renderer/src/components/product-tour.tsx](apps/x/apps/renderer/src/components/product-tour.tsx)
- [apps/x/apps/renderer/src/components/talking-head.tsx](apps/x/apps/renderer/src/components/talking-head.tsx)
- [apps/x/apps/renderer/src/components/tour-vignettes.tsx](apps/x/apps/renderer/src/components/tour-vignettes.tsx)
- [apps/x/apps/renderer/src/hooks/useVoiceTTS.ts](apps/x/apps/renderer/src/hooks/useVoiceTTS.ts)
- [apps/x/apps/renderer/src/lib/tour-sounds.ts](apps/x/apps/renderer/src/lib/tour-sounds.ts)
- [apps/x/apps/server/src/config.ts](apps/x/apps/server/src/config.ts)
- [apps/x/package.json](apps/x/package.json)
- [apps/x/packages/core/src/apps/constants.ts](apps/x/packages/core/src/apps/constants.ts)
- [apps/x/packages/core/src/background-tasks/scheduler.ts](apps/x/packages/core/src/background-tasks/scheduler.ts)
- [apps/x/packages/core/src/config/config.ts](apps/x/packages/core/src/config/config.ts)
- [apps/x/packages/core/src/config/strictness_analyzer.ts](apps/x/packages/core/src/config/strictness_analyzer.ts)
- [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts](apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts)
- [apps/x/packages/shared/package.json](apps/x/packages/shared/package.json)
- [apps/x/scripts/dev-sandbox.mjs](apps/x/scripts/dev-sandbox.mjs)

</details>



This guide provides high-level instructions for setting up Rowboat. Rowboat is an open-source AI coworker that maintains a long-lived knowledge graph from your work context (emails, meetings, notes) to help you automate tasks and generate artifacts [README.md:28-33]().

Depending on your needs, you can set up the **Desktop Application** for personal local-first use, the **Web Application** for team-based workflows, or the **CLI** for automation.

## Application Selection

| Application | Primary Use Case | Storage Strategy | Platform |
| :--- | :--- | :--- | :--- |
| **Desktop (Rowboat X)** | Personal productivity & knowledge management | Local-first (Markdown) [README.md:148-151]() | macOS, Windows, Linux [README.md:55]() |
| **Web (Rowboat)** | Team collaboration & multi-user agent workflows | MongoDB & S3/Local [docker-compose.yml:20,39]() | Docker / Browser [docker-compose.yml:12-15]() |
| **CLI (rowboatx)** | Headless execution & scripting | Local-first [README.md:148]() | Terminal (Node.js) |

**Sources:** [README.md:84-91](), [README.md:146-151]()

## Setup Overview

The following diagram maps the high-level setup flows to the core code entities and infrastructure requirements.

### Setup Flow to Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserChoice["Choose Application"]
        Personal["Personal Use"]
        Team["Team Use"]
        Automation["Automation"]
    end

    subgraph "Code Entity Space"
        DesktopApp["Rowboat X (Electron)"]
        WebApp["Rowboat (Next.js)"]
        CLITool["rowboatx (CLI)"]
        
        ConfigDir["~/.rowboat/config/"]
        EnvFile[".env.example"]
        DockerComp["docker-compose.yml"]
        
        UseModels["useModels() hook"]
        OnboardingState["useOnboardingState()"]
        Connectors["useConnectors() hook"]
    end

    UserChoice --> Personal
    UserChoice --> Team
    UserChoice --> Automation

    Personal --> DesktopApp
    Team --> WebApp
    Automation --> CLITool

    DesktopApp -.-> OnboardingState
    DesktopApp -.-> Connectors
    DesktopApp -.-> UseModels
    
    WebApp -.-> EnvFile
    WebApp -.-> DockerComp
```

**Sources:** [README.md:53-75](), [docker-compose.yml:1-63](), [.env.example:1-40](), [apps/x/apps/renderer/src/components/onboarding/use-onboarding-state.ts:15-18](), [apps/x/apps/renderer/src/hooks/useConnectors.ts:67-75]()

## Installation Paths

### 1. Web Application Setup
The web application is a Next.js project designed for multi-user environments. It uses Docker Compose to orchestrate several services, including the main application, a database, and background workers [docker-compose.yml:1-202]().

*   **Primary Command**: `docker compose up --build`.
*   **Key Services**:
    *   `rowboat`: The main Next.js frontend and API [docker-compose.yml:12-63]().
    *   `mongo`: Primary database for project and workflow data [docker-compose.yml:20]().
    *   `redis`: Message broker for background jobs and RAG tasks [docker-compose.yml:31,172]().
    *   `rag-worker`: Handles document parsing and vector ingestion [docker-compose.yml:152-178]().
    *   `jobs-worker`: Executes scheduled and recurring agent tasks [docker-compose.yml:182-202]().
    *   `qdrant`: Vector database for RAG features [docker-compose.yml:33,123]().

For detailed environment variable configuration and project creation, see [Main Process and Windows](#2.1).

### 2. Desktop Application Setup
The Desktop app (Rowboat X) is an Electron-based application focused on local-first privacy. It features a guided onboarding process to configure model providers and sync services [apps/x/apps/renderer/src/components/onboarding/use-onboarding-state.ts:11-17]().

*   **Installation**: Download the latest release for your OS [README.md:53-57]().
*   **Onboarding**: Users progress through steps including `Welcome`, `Providers`, `Connect`, and `Code` [apps/x/apps/renderer/src/components/onboarding/step-indicator.tsx:9-15]().
*   **Integrations**: Connects to Slack, Gmail, Google Calendar, and Fireflies [apps/x/apps/renderer/src/hooks/useConnectors.ts:15-25]().

For onboarding, model configuration, and connecting external services like Gmail or Slack, see [IPC Communication](#2.2).

### 3. CLI Installation
The CLI allows for headless agent execution and is ideal for developers who want to integrate Rowboat agents into their existing terminal workflows.

*   **Installation**: Install via npm to access the `rowboatx` command.
*   **Functionality**: Run agents, list workflows, and configure models directly from the shell.

For installation commands and running your first agent, see [Renderer Shell and Navigation](#2.3).

## Infrastructure & Configuration

Rowboat requires several API keys to enable its full suite of capabilities. These are configured via environment variables in the Web app or the `ProvidersSection` in the Desktop app [apps/x/apps/renderer/src/components/settings/providers-section.tsx]().

### Configuration Mapping

| Feature | Key/Variable | Component (Desktop) |
| :--- | :--- | :--- |
| **AI Reasoning** | `OPENAI_API_KEY` | `LlmSetupStep` [apps/x/apps/renderer/src/components/onboarding/steps/llm-setup-step.tsx:17-20]() |
| **External Tools** | `COMPOSIO_API_KEY` | `ComposioApiKeyModal` [apps/x/apps/renderer/src/components/settings/connected-accounts-settings.tsx:131-136]() |
| **RAG (Scraping)** | `FIRECRAWL_API_KEY` | `.env.example` [docker-compose.yml:42]() |
| **Auth** | `AUTH0_CLIENT_ID` | `.env.example` [.env.example:15]() |

**Sources:** [.env.example:1-40](), [docker-compose.yml:19-63](), [apps/x/apps/renderer/src/hooks/useConnectors.ts:79-82]()

### System Dependency Diagram

```mermaid
flowchart LR
    subgraph "Infrastructure (Code Entities)"
        NextJS["rowboat (Next.js)"]
        MongoDB["mongo (MongoDB)"]
        Redis["redis (Redis)"]
        Qdrant["qdrant (Vector DB)"]
    end

    subgraph "Background Workers"
        RAG["rag-worker"]
        Jobs["jobs-worker"]
    end

    subgraph "External Providers"
        OpenAI["OpenAI API"]
        Composio["Composio.dev"]
        Firecrawl["Firecrawl API"]
    end

    NextJS --> MongoDB
    NextJS --> Redis
    RAG --> Qdrant
    RAG --> Firecrawl
    Jobs --> OpenAI
    NextJS --> Composio
```

**Sources:** [docker-compose.yml:12-202](), [README.md:93-101]()

## Verification

After installation, verify your setup:
1.  **Web**: Navigate to `http://localhost:3000`. If `USE_AUTH` is enabled in environment variables, you will be redirected to the Auth0 login flow [docker-compose.yml:21]().
2.  **Desktop**: Complete the `CompletionStep` to ensure your context graph begins building [apps/x/apps/renderer/src/components/onboarding/steps/completion-step.tsx:13-18]().
3.  **Logs**: Check `docker compose logs` for the web app to ensure services like `mongo`, `redis`, and `qdrant` are connected and healthy [docker-compose.yml:123-136]().

**Sources:** [apps/x/apps/renderer/src/components/onboarding/steps/completion-step.tsx:1-175](), [docker-compose.yml:1-63]()

## Running the Desktop App

The Rowboat desktop application (`apps/x`) is an Electron app that provides a local-first AI coworker experience.

### Development Sandbox

For developers, a sandbox environment can be launched using `npm run dev:sandbox` [apps/x/package.json:8](). This script sets up a development environment with specific configurations:
- It ensures the `apps/harbor` workspace is built first to satisfy `link:` dependencies [apps/x/package.json:34-37]().
- It then installs dependencies and runs the `dev` script for `apps/x`, which concurrently starts the renderer and main processes [apps/x/package.json:7]().

The `dev:sandbox` script is defined in `scripts/dev-sandbox.mjs` [apps/x/scripts/dev-sandbox.mjs](). This script is designed to provide a clean, isolated environment for development, preventing interference with existing user data. It achieves this by setting the `ROWBOAT_WORKDIR` environment variable to a temporary directory, ensuring that all configuration and data are stored separately from the default `~/.rowboat` directory [apps/x/scripts/dev-sandbox.mjs]().

**Sources:** [apps/x/package.json:7-8](), [apps/x/scripts/dev-sandbox.mjs](), [apps/x/DEV_SANDBOX.md]()

### Onboarding Flow

Upon first launch, the desktop application guides users through an onboarding process managed by the `useOnboardingState` hook [apps/x/apps/renderer/src/components/onboarding/use-onboarding-state.ts:15](). The onboarding flow consists of several steps:

1.  **Welcome Step**: Introduces the user to Rowboat [apps/x/apps/renderer/src/components/onboarding/steps/welcome-step.tsx]().
2.  **LLM Setup Step (Providers)**: Users connect their preferred Large Language Model (LLM) providers. This step is crucial as it ensures an assistant model is available for chat functionality [apps/x/apps/renderer/src/components/onboarding/steps/llm-setup-step.tsx:11-21](). If the user signed in previously, they can add more providers; otherwise, they connect their first one here.
3.  **Connect Accounts Step**: Users connect external accounts like Google (Gmail, Calendar), Microsoft Outlook, Fireflies, Granola, and Slack to enable data synchronization and tool access [apps/x/apps/renderer/src/components/onboarding/steps/connect-accounts-step.tsx](). The `useOnboardingState` hook manages the connection status for various providers [apps/x/apps/renderer/src/components/onboarding/use-onboarding-state.ts:20-52]().
4.  **Code Mode Step**: This step introduces the Code Mode feature, which allows agents to interact with local codebases [apps/x/apps/renderer/src/components/onboarding/steps/code-mode-step.tsx]().
5.  **Completion Step**: Marks the end of the onboarding process. Users are informed that Rowboat will begin building their context graph and are offered an optional product tour [apps/x/apps/renderer/src/components/onboarding/steps/completion-step.tsx:13-18]().

The progress through these steps is indicated by the `StepIndicator` component [apps/x/apps/renderer/src/components/onboarding/step-indicator.tsx:22]().

**Sources:** [apps/x/apps/renderer/src/components/onboarding/use-onboarding-state.ts:1-174](), [apps/x/apps/renderer/src/components/onboarding/step-indicator.tsx:1-65](), [apps/x/apps/renderer/src/components/onboarding/steps/welcome-step.tsx](), [apps/x/apps/renderer/src/components/onboarding/steps/llm-setup-step.tsx:1-48](), [apps/x/apps/renderer/src/components/onboarding/steps/connect-accounts-step.tsx](), [apps/x/apps/renderer/src/components/onboarding/steps/code-mode-step.tsx](), [apps/x/apps/renderer/src/components/onboarding/steps/completion-step.tsx:1-174]()

### Product Tour

After completing the onboarding, users can opt for a "Captain's Tour" of the application [apps/x/apps/renderer/src/components/onboarding/steps/completion-step.tsx:138-142](). The product tour is implemented by the `ProductTour` component [apps/x/apps/renderer/src/components/product-tour.tsx:1]().

The tour consists of a series of `TourStep` objects, each with a `title`, `text`, and an optional `targetId` to highlight specific UI elements [apps/x/apps/renderer/src/components/product-tour.tsx:33-47](). The tour steps cover key areas of the application, such as Home, Email, Meetings, Code, Knowledge, Agents, Apps, Workspaces, Chats, and the Composer [apps/x/apps/renderer/src/components/product-tour.tsx:50-139]().

The tour features the `TalkingHead` mascot, which provides narration. Narration can be either pre-recorded audio clips or live Text-to-Speech (TTS) synthesis [apps/x/apps/renderer/src/components/product-tour.tsx:145-158](). The `useVoiceTTS` hook manages the TTS state and audio playback [apps/x/apps/renderer/src/hooks/useVoiceTTS.ts:57](). The `TalkingHead` component animates the mascot's mouth based on the audio level, and can wear different "hats" and display "vignettes" to visually represent the current tour topic [apps/x/apps/renderer/src/components/talking-head.tsx:37-41]().

**Sources:** [apps/x/apps/renderer/src/components/product-tour.tsx:1-193](), [apps/x/apps/renderer/src/components/onboarding/steps/completion-step.tsx:138-142](), [apps/x/apps/renderer/src/hooks/useVoiceTTS.ts:1-158](), [apps/x/apps/renderer/src/components/talking-head.tsx:1-186](), [apps/x/apps/renderer/src/lib/tour-sounds.ts](), [apps/x/apps/renderer/src/assets/tour/apps.mp3]()

### Configuration Files (`~/.rowboat/config`)

Rowboat stores its configuration and data in a workspace directory, which defaults to `~/.rowboat` [apps/x/packages/core/src/config/config.ts:8](). This location can be overridden by the `ROWBOAT_WORKDIR` environment variable [apps/x/packages/core/src/config/config.ts:6]().

The `config.ts` file in `@x/core` is responsible for ensuring the existence of necessary directories and default configuration files within the workspace [apps/x/packages/core/src/config/config.ts:25-54]().

Key configuration files found under `~/.rowboat/config/` include:
-   `note_creation.json`: Configures the strictness level for note creation [apps/x/packages/core/src/config/config.ts:35-42]().
-   `gmail_sync.json`: Stores settings for Gmail synchronization, such as the maximum number of emails to backfill [apps/x/packages/core/src/config/config.ts:45-53]().
-   `apps-catalog.json`: Caches the catalog of available Rowboat Apps [apps/x/packages/core/src/apps/constants.ts:20]().

The `ensureDirs()` function creates the `agents`, `config`, `knowledge`, and `skills` subdirectories if they don't exist [apps/x/packages/core/src/config/config.ts:25-31](). The `ensureDefaultConfigs()` function populates default values for `note_creation.json` and `gmail_sync.json` [apps/x/packages/core/src/config/config.ts:34-54]().

**Sources:** [apps/x/packages/core/src/config/config.ts:1-57](), [apps/x/packages/core/src/apps/constants.ts:20](), [apps/x/packages/core/src/config/strictness_analyzer.ts]()

---

# Page: Desktop Application (Rowboat X)

# Desktop Application (Rowboat X)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/main/src/ipc.ts](apps/x/apps/main/src/ipc.ts)
- [apps/x/apps/main/src/main.ts](apps/x/apps/main/src/main.ts)
- [apps/x/apps/renderer/src/App.css](apps/x/apps/renderer/src/App.css)
- [apps/x/apps/renderer/src/App.tsx](apps/x/apps/renderer/src/App.tsx)
- [apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx](apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx)
- [apps/x/apps/renderer/src/components/chat-sidebar.tsx](apps/x/apps/renderer/src/components/chat-sidebar.tsx)
- [apps/x/apps/renderer/src/components/email-view.tsx](apps/x/apps/renderer/src/components/email-view.tsx)
- [apps/x/apps/renderer/src/components/meetings-view.tsx](apps/x/apps/renderer/src/components/meetings-view.tsx)
- [apps/x/apps/renderer/src/components/settings-dialog.tsx](apps/x/apps/renderer/src/components/settings-dialog.tsx)
- [apps/x/apps/renderer/src/components/sidebar-content.tsx](apps/x/apps/renderer/src/components/sidebar-content.tsx)
- [apps/x/packages/shared/src/ipc.ts](apps/x/packages/shared/src/ipc.ts)

</details>



Rowboat X is a local-first Electron application designed as a personal AI coworker with memory. It integrates deep knowledge management, real-time synchronization with external productivity tools, and an AI copilot capable of executing complex workflows using a local knowledge graph.

## System Architecture

The application follows a standard Electron multi-process architecture, separating system-level operations from the user interface. It utilizes a custom protocol `app://` to serve the renderer process and local workspace files in production [apps/x/apps/main/src/main.ts:123-133]().

### Process Model Diagram

```mermaid
graph TD
    subgraph "Main_Process_(Node.js)"
        Main["main.ts"]
        IpcHandlers["ipc.ts"]
        Core["@x/core"]
        SyncServices["Sync Services"]
        QuickAsk["quick-ask.ts"]
        Updater["updater.ts"]
        BrowserView["browser/view.ts"]
        
        Main --> IpcHandlers
        IpcHandlers --> Core
        Core --> SyncServices
        Main --> QuickAsk
        Main --> Updater
        Main --> BrowserView
    end

    subgraph "Renderer_Process_(React)"
        App["App.tsx"]
        Sidebar["sidebar-content.tsx"]
        Chat["chat-sidebar.tsx"]
        Editor["markdown-editor.tsx"]
        QuickAskBar["quick-ask-bar.tsx"]
        SettingsDialog["settings-dialog.tsx"]
        EmailView["email-view.tsx"]
        MeetingsView["meetings-view.tsx"]
        VideoCallView["video-call-view.tsx"]
        
        App --> Sidebar
        App --> Chat
        App --> Editor
        App --> SettingsDialog
        App --> EmailView
        App --> MeetingsView
        App --> VideoCallView
    end

    subgraph "Preload_Script"
        Preload["preload.js"]
    end

    IpcHandlers <--- "window.ipc" ---> Preload
    Preload <--- "window.ipc" ---> App
    Preload <--- "window.ipc" ---> QuickAskBar
    
    SyncServices --> ExternalAPI["External APIs"]
```

Sources:
- [apps/x/apps/main/src/main.ts:1-40]()
- [apps/x/apps/renderer/src/App.tsx:1-118]()
- [apps/x/apps/main/src/quick-ask.ts:1-49]()
- [apps/x/apps/main/src/updater.ts]()
- [apps/x/apps/main/src/browser/view.ts]()
- [apps/x/apps/renderer/src/components/sidebar-content.tsx:1-218]()
- [apps/x/apps/renderer/src/components/chat-sidebar.tsx:1-143]()
- [apps/x/apps/renderer/src/components/settings-dialog.tsx:1-149]()
- [apps/x/apps/renderer/src/components/email-view.tsx:1-168]()
- [apps/x/apps/renderer/src/components/meetings-view.tsx:1-219]()
- [apps/x/apps/renderer/src/components/video-call-view.tsx]()

## Core Components

The Desktop application is organized into several functional areas that work together to provide a seamless AI-augmented workspace.

### Main Process and Windows
The Electron main process manages the application's lifecycle, including custom protocol handling (`app://`), system tray integration, application menus, and auto-updates. It also handles deep links and manages specialized windows like the Quick Ask companion and the isolated browser view. For details, see [Main Process and Windows](#2.1).

Sources:
- [apps/x/apps/main/src/main.ts:1-147]()
- [apps/x/packages/shared/src/ipc.ts:128-138]()

### IPC Communication
Inter-process communication (IPC) between the main and renderer processes is type-safe, defined by `ipcSchemas` in `@x/shared` [apps/x/packages/shared/src/ipc.ts:140-141](). The main process registers handlers for these IPC calls [apps/x/apps/main/src/ipc.ts:1-2](), while the renderer process accesses them via `window.ipc`. This system also supports event broadcasting and a workspace watcher. For details, see [IPC Communication](#2.2).

Sources:
- [apps/x/packages/shared/src/ipc.ts:1-170]()
- [apps/x/apps/main/src/ipc.ts:1-118]()

### Renderer Shell and Navigation
The `App.tsx` component [apps/x/apps/renderer/src/App.tsx:1]() is the root of the renderer application, managing view routing, navigation, and overall UI state. It includes components for sidebar navigation (`SidebarContentPanel`) [apps/x/apps/renderer/src/components/sidebar-content.tsx:46-56](), tab bars, and theming. Persistent viewer caches are used to maintain state across views. For details, see [Renderer Shell and Navigation](#2.3).

Sources:
- [apps/x/apps/renderer/src/App.tsx:1-118]()
- [apps/x/apps/renderer/src/components/sidebar-content.tsx:1-218]()

### Chat and Copilot UI
The primary AI interaction occurs through the `ChatSidebar` [apps/x/apps/renderer/src/components/chat-sidebar.tsx:145]() and `ChatSessionComposer` [apps/x/apps/renderer/src/App.tsx:16]() components. This includes managing chat sessions, a rich composer with mentions and attachments, rendering conversation turns, and handling tool cards and permission requests. For details, see [Chat and Copilot UI](#2.4).

Sources:
- [apps/x/apps/renderer/src/App.tsx:13-19]()
- [apps/x/apps/renderer/src/components/chat-sidebar.tsx:1-143]()
- [apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx:1-209]()

### Editors and Viewers
Rowboat X provides various editors and viewers for different content types. The `MarkdownEditor` [apps/x/apps/renderer/src/App.tsx:11]() is a Tiptap-based editor supporting wiki links and interactive blocks (e.g., email, calendar, tasks). Specialized viewers exist for PPTX, spreadsheets, DOCX, HTML, and images. For details, see [Editors and Viewers](#2.5).

Sources:
- [apps/x/apps/renderer/src/App.tsx:11-29]()

### Email and Meetings Surfaces
The application includes built-in clients for email and meetings. The `EmailView` [apps/x/apps/renderer/src/App.tsx:45]() provides a Gmail client with features like thread management, composing, drafts, and smart reply heuristics. The `MeetingsView` [apps/x/apps/renderer/src/App.tsx:52]() displays calendar events, facilitates meeting preparation, and supports live notes. For details, see [Email and Meetings Surfaces](#2.6).

Sources:
- [apps/x/apps/renderer/src/App.tsx:45-52]()
- [apps/x/apps/renderer/src/components/email-view.tsx:1-168]()
- [apps/x/apps/renderer/src/components/meetings-view.tsx:1-219]()
- [apps/x/apps/renderer/src/App.css:88-275]()

### Quick Ask Companion, Voice and Video
The "Skipper" hover companion window provides quick access to AI. This includes global shortcuts, push-to-talk functionality, voice mode integration with Deepgram/ElevenLabs, meeting transcription, and video call capabilities via `VideoCallView` [apps/x/apps/renderer/src/App.tsx:117](). For details, see [Quick Ask Companion, Voice and Video](#2.7).

Sources:
- [apps/x/apps/main/src/quick-ask.ts:1-49]()
- [apps/x/apps/renderer/src/App.tsx:114-117]()
- [apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx:206-209]()

### Tasks, Todos and Knowledge Views
The application offers various views for managing information. This includes `BgTasksView` [apps/x/apps/renderer/src/App.tsx:40]() for background tasks, `TodoView` [apps/x/apps/renderer/src/App.tsx:51]() for personal todos, and `KnowledgeView` [apps/x/apps/renderer/src/App.tsx:47]() for browsing the knowledge graph. A search dialog and dock sidebar further enhance navigation. For details, see [Tasks, Todos and Knowledge Views](#2.8).

Sources:
- [apps/x/apps/renderer/src/App.tsx:39-51]()
- [apps/x/apps/renderer/src/components/sidebar-content.tsx:187-218]()

## Interface Layout

The renderer UI is built with React and Tailwind CSS, utilizing a dual-pane system for chat and knowledge management.

| Component | Responsibility | File Path |
|-----------|----------------|-----------|
| `App` | Root state orchestration, tab management, and IPC event routing | [apps/x/apps/renderer/src/App.tsx]() |
| `ChatSidebar` | Main chat interface, conversation rendering, and composer | [apps/x/apps/renderer/src/components/chat-sidebar.tsx]() |
| `SidebarContentPanel` | Navigation for Knowledge tree, Chat history, and Background tasks | [apps/x/apps/renderer/src/components/sidebar-content.tsx]() |
| `SettingsDialog` | Centralized management for account, models, MCP, and security | [apps/x/apps/renderer/src/components/settings-dialog.tsx]() |
| `EmailView` | Built-in Gmail client for threads, compose, and labels | [apps/x/apps/renderer/src/components/email-view.tsx]() |
| `MeetingsView` | Calendar events, meeting prep, and live notes | [apps/x/apps/renderer/src/components/meetings-view.tsx]() |
| `VideoCallView` | Video call interface and talking head | [apps/x/apps/renderer/src/components/video-call-view.tsx]() |

Sources:
- [apps/x/apps/renderer/src/App.tsx:1-118]()
- [apps/x/apps/renderer/src/components/chat-sidebar.tsx:1-143]()
- [apps/x/apps/renderer/src/components/sidebar-content.tsx:1-218]()
- [apps/x/apps/renderer/src/components/settings-dialog.tsx:1-149]()
- [apps/x/apps/renderer/src/components/email-view.tsx:1-168]()
- [apps/x/apps/renderer/src/components/meetings-view.tsx:1-219]()
- [apps/x/apps/renderer/src/components/video-call-view.tsx]()

## Data Flow: Sync to Knowledge

This diagram illustrates how the system bridges external data into the local knowledge space using specific core modules.

```mermaid
graph LR
    subgraph "External_Data_Sources"
        Gmail["Google Gmail API"]
        Cal["Google Calendar API"]
        Fireflies["Fireflies GraphQL"]
        Granola["Granola API"]
    end

    subgraph "Core_Sync_Modules_(@x/core)"
        initGmailSync["sync_gmail.ts"]
        initCalendarSync["sync_calendar.ts"]
        initFirefliesSync["sync_fireflies.ts"]
        initGranolaSync["granola/sync.ts"]
    end

    subgraph "Knowledge_Processing"
        initGraphBuilder["build_graph.ts"]
        initNoteTagging["tag_notes.ts"]
    end

    Gmail --> initGmailSync
    Cal --> initCalendarSync
    Fireflies --> initFirefliesSync
    Granola --> initGranolaSync

    initGmailSync --> Workspace["Local Markdown (.md)"]
    initCalendarSync --> Workspace
    initFirefliesSync --> Workspace
    initGranolaSync --> Workspace

    Workspace --> initNoteTagging
    initNoteTagging --> initGraphBuilder
    initGraphBuilder --> KG["Knowledge Graph Index"]
```

Sources:
- [apps/x/apps/main/src/main.ts:23-31]()
- [apps/x/apps/main/src/ipc.ts:81-88]()

## Build and Distribution

The application uses **Electron Forge** for packaging and distribution, including platform-specific installers and auto-update support.

- **Auto-Updates**: The `updater.ts` module manages the lifecycle of the client auto-updater, checking for new releases and staging downloads [apps/x/packages/shared/src/ipc.ts:128-138](). The `UpdateSettings` component in the renderer provides UI for this [apps/x/apps/renderer/src/components/settings-dialog.tsx:170-200]().
- **Deep Link Handling**: The app registers the `rowboat://` deep link scheme to handle external triggers and protocol activation [apps/x/apps/main/src/main.ts:123-133]().
- **Multi-Window Management**: Beyond the main window, the app manages specialized windows for meeting detection popups and screen-pointer overlays [apps/x/apps/main/src/meeting-popup.ts]() and the Quick Ask companion window [apps/x/apps/main/src/quick-ask.ts]().

Sources:
- [apps/x/apps/main/src/main.ts:1-147]()
- [apps/x/packages/shared/src/ipc.ts:128-138]()
- [apps/x/apps/renderer/src/components/settings-dialog.tsx:170-200]()
- [apps/x/apps/main/src/meeting-popup.ts]()
- [apps/x/apps/main/src/quick-ask.ts]()

---

# Page: Main Process and Windows

# Main Process and Windows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/main/native/mic-monitor.swift](apps/x/apps/main/native/mic-monitor.swift)
- [apps/x/apps/main/src/browser/ipc.ts](apps/x/apps/main/src/browser/ipc.ts)
- [apps/x/apps/main/src/browser/view.ts](apps/x/apps/main/src/browser/view.ts)
- [apps/x/apps/main/src/ipc.ts](apps/x/apps/main/src/ipc.ts)
- [apps/x/apps/main/src/login_item.ts](apps/x/apps/main/src/login_item.ts)
- [apps/x/apps/main/src/main.ts](apps/x/apps/main/src/main.ts)
- [apps/x/apps/main/src/meeting-popup.ts](apps/x/apps/main/src/meeting-popup.ts)
- [apps/x/apps/main/src/menu.ts](apps/x/apps/main/src/menu.ts)
- [apps/x/apps/main/src/notification/electron-notification-service.ts](apps/x/apps/main/src/notification/electron-notification-service.ts)
- [apps/x/apps/main/src/updater.ts](apps/x/apps/main/src/updater.ts)
- [apps/x/apps/main/src/zoom.ts](apps/x/apps/main/src/zoom.ts)
- [apps/x/apps/renderer/src/App.tsx](apps/x/apps/renderer/src/App.tsx)
- [apps/x/apps/renderer/src/components/about-dialog.test.tsx](apps/x/apps/renderer/src/components/about-dialog.test.tsx)
- [apps/x/apps/renderer/src/components/about-dialog.tsx](apps/x/apps/renderer/src/components/about-dialog.tsx)
- [apps/x/apps/renderer/src/components/browser-pane/BrowserPane.tsx](apps/x/apps/renderer/src/components/browser-pane/BrowserPane.tsx)
- [apps/x/apps/renderer/src/components/browser-pane/browser-tab-rail.tsx](apps/x/apps/renderer/src/components/browser-pane/browser-tab-rail.tsx)
- [apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx](apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx)
- [apps/x/apps/renderer/src/components/chat-sidebar.tsx](apps/x/apps/renderer/src/components/chat-sidebar.tsx)
- [apps/x/apps/renderer/src/components/meeting-detected-popup.tsx](apps/x/apps/renderer/src/components/meeting-detected-popup.tsx)
- [apps/x/apps/renderer/src/components/settings-dialog.tsx](apps/x/apps/renderer/src/components/settings-dialog.tsx)
- [apps/x/apps/renderer/src/components/update-card.tsx](apps/x/apps/renderer/src/components/update-card.tsx)
- [apps/x/packages/core/src/application/notification/service.ts](apps/x/packages/core/src/application/notification/service.ts)
- [apps/x/packages/core/src/config/app_settings.ts](apps/x/packages/core/src/config/app_settings.ts)
- [apps/x/packages/core/src/meetings/detector.ts](apps/x/packages/core/src/meetings/detector.ts)
- [apps/x/packages/shared/src/browser-control.ts](apps/x/packages/shared/src/browser-control.ts)
- [apps/x/packages/shared/src/ipc.ts](apps/x/packages/shared/src/ipc.ts)
- [apps/x/packages/shared/src/notification-settings.ts](apps/x/packages/shared/src/notification-settings.ts)

</details>



This page details the Electron main process lifecycle, covering how the Rowboat X desktop application initializes and manages its core functionalities. This includes the `app://` protocol, system tray, application menus, auto-updater, zoom controls, deeplinks, login item management, the meeting detection popup, and the isolated browser view.

## Electron Application Lifecycle

The Electron main process, defined primarily in `apps/x/apps/main/src/main.ts` and `apps/x/apps/main/src/ipc.ts`, orchestrates the application's lifecycle from startup to shutdown. It handles system-level interactions, security, and background services.

### Initialization Flow

The application's initialization sequence ensures all necessary components and services are set up before the renderer process is fully loaded.

```mermaid
graph TD
    A[Process Start] --> B{Squirrel.Windows Check};
    B -- Yes --> C[app.quit()];
    B -- No --> D[Single Instance Lock];
    D -- Failed --> C;
    D -- Acquired --> E[Set User Data Path (Dev Sandbox)];
    E --> F[Register Deep Link Protocol];
    F --> G[Extract Initial Deep Link from argv];
    G --> H[app.on("ready")];
    H --> I[initConfigs()];
    I --> J[prepareCoreData() & initCoreServices()];
    J --> K[startServerHost()];
    K --> L[setupIpcHandlers()];
    L --> M[registerBrowserControlService() & other DI services];
    M --> N[startWatchers()];
    N --> O[initUpdater()];
    O --> P[initQuickAsk()];
    P --> Q[initMeetingDetection()];
    Q --> R[initMeetingPopup()];
    R --> S[createAppTray()];
    S --> T[installAppMenu()];
    T --> U[setupZoomShortcuts()];
    U --> V[Load Renderer Window];
    V --> W[app.on("activate")];
    W --> X[app.on("open-url")];
    X --> Y[dispatchUrl()];
```
Sources: [apps/x/apps/main/src/main.ts:1-147](), [apps/x/apps/main/src/ipc.ts:1-118]()

### Key Lifecycle Aspects

*   **Single Instance Lock**: Ensures only one instance of Rowboat runs at a time. Subsequent launches are routed to the existing process, especially for deeplinks [apps/x/apps/main/src/main.ts:108-112]().
*   **`app://` Protocol**: The application registers a custom `app://` protocol for serving local assets securely. In development, it falls back to a `DEV_SERVER_URL` [apps/x/apps/main/src/main.ts:152-154]().
*   **Deep Linking**: Rowboat registers `rowboat://` as a custom protocol. Deeplinks are handled by `dispatchUrl` in `apps/x/apps/main/src/deeplink.ts`, which can open specific views or trigger actions within the application [apps/x/apps/main/src/main.ts:123-147]().
*   **Login Item**: The application can be configured to launch automatically on system startup. This is managed by `isLoginItemEnabled` and `setLoginItemEnabled` in `apps/x/apps/main/src/login_item.ts` [apps/x/apps/main/src/ipc.ts:98-98]().
*   **Power Save Blocker (Caffeinate)**: The main process can prevent the system from going to sleep, useful during long-running tasks or active calls. The `caffeinateBlockerId` variable tracks the active blocker [apps/x/apps/main/src/ipc.ts:26-26]().

Sources: [apps/x/apps/main/src/main.ts:108-154](), [apps/x/apps/main/src/ipc.ts:26-26](), [apps/x/apps/main/src/login_item.ts:1-1](), [apps/x/apps/main/src/deeplink.ts:1-1]()

## System Tray and Menus

The main process manages the system tray icon and native application menus, providing quick access to common actions and application status.

### System Tray

The system tray icon provides a minimalist interface for common actions.
*   **Creation**: `createAppTray` in `apps/x/apps/main/src/tray.ts` is responsible for setting up the tray icon and its context menu [apps/x/apps/main/src/main.ts:71-71]().
*   **Meeting Notes Toggle**: The tray menu includes an option to toggle meeting notes recording, with its state reflected by `isRecordingActive` and `markPendingToggleMeetingNotes` [apps/x/apps/main/src/tray.ts:7-7]().
*   **Quick Ask**: The tray menu also provides an entry point for the Quick Ask companion [apps/x/apps/main/src/quick-ask.ts:1-1]().

### Application Menus

The native application menu (File, Edit, View, etc.) is dynamically built and updated.
*   **Installation**: `installAppMenu` in `apps/x/apps/main/src/menu.ts` sets up the main application menu [apps/x/apps/main/src/main.ts:72-72]().
*   **Dynamic Updates**: The menu is rebuilt (`rebuildMenu`) when dynamic states change, such as the Quick Ask shortcut or updater status [apps/x/apps/main/src/menu.ts:59-60]().
*   **Commands**: Menu actions are dispatched to the renderer process via `sendToRenderer` using `menu:command` or `menu:toggleSidebar` IPC channels [apps/x/apps/main/src/menu.ts:74-86]().
*   **Go Menu**: Navigation items in the "Go" menu leverage the deep-linking pipeline (`dispatchDeepLink`) to navigate to different sections of the application [apps/x/apps/main/src/menu.ts:97-99]().

Sources: [apps/x/apps/main/src/main.ts:71-72](), [apps/x/apps/main/src/tray.ts:7-7](), [apps/x/apps/main/src/menu.ts:59-153]()

## Auto-Updater

The auto-updater mechanism ensures the application stays up-to-date.
*   **Initialization**: `initUpdater` in `apps/x/apps/main/src/updater.ts` sets up the auto-update process [apps/x/apps/main/src/main.ts:29-29]().
*   **Status Reporting**: The updater's status (`UpdaterStatusSchema`) is communicated to the renderer process via IPC (`updater:status`) and displayed in the settings dialog and update card [apps/x/packages/shared/src/ipc.ts:128-138](), [apps/x/apps/renderer/src/components/settings-dialog.tsx:170-178](), [apps/x/apps/renderer/src/components/update-card.tsx:1-1]().
*   **Update Actions**: Users can check for updates (`updater:check`) or restart to install a downloaded update (`updater:quitAndInstall`) [apps/x/apps/main/src/updater.ts:12-15]().

Sources: [apps/x/apps/main/src/main.ts:29-29](), [apps/x/apps/main/src/updater.ts:12-15](), [apps/x/packages/shared/src/ipc.ts:128-138](), [apps/x/apps/renderer/src/components/settings-dialog.tsx:170-178]()

## Zoom Controls

The application provides standard zoom functionality for its content.
*   **Shortcuts**: `setupZoomShortcuts` in `apps/x/apps/main/src/zoom.ts` registers global keyboard shortcuts for zooming in, out, and resetting zoom levels [apps/x/apps/main/src/main.ts:73-73]().
*   **IPC**: Zoom actions are handled by `zoomIn`, `zoomOut`, and `zoomReset` functions [apps/x/apps/main/src/zoom.ts:16-16]().

Sources: [apps/x/apps/main/src/main.ts:73-73](), [apps/x/apps/main/src/zoom.ts:16-16]()

## Meeting Detection Popup

Rowboat includes a feature to detect ongoing meetings and offer to take notes.
*   **Initialization**: `initMeetingDetection` in `@x/core/dist/meetings/detector.js` and `initMeetingPopup` in `apps/x/apps/main/src/meeting-popup.ts` set up the detection and popup display mechanisms [apps/x/apps/main/src/main.ts:70-70](), [apps/x/apps/main/src/main.ts:74-74]().
*   **Popup Window**: The meeting popup is a small, frameless `BrowserWindow` that appears in the top-left corner of the active display. It uses specific macOS panel settings (`type: "panel"`, `visibleOnFullScreen: true`, `skipTransformProcessType: true`) to float over fullscreen applications without stealing focus or losing the Dock icon [apps/x/apps/main/src/meeting-popup.ts:103-138]().
*   **Payload**: The popup displays information about the detected meeting, including its title and the application it originated from (`MeetingPopupPayload`) [apps/x/apps/main/src/meeting-popup.ts:35-39]().
*   **Actions**: Users can choose to "Take Notes" or "Dismiss" the popup. These actions are handled by `handleMeetingPopupAction` [apps/x/apps/main/src/meeting-popup.ts:56-61]().
*   **Self-Capture Suppression**: To prevent false positives, Rowboat's own mic usage (e.g., during voice calls or meeting capture) suppresses the meeting detection popup. This is managed by `meetingRecordingActive` and `voiceCallActive` flags and the `updateSelfCaptureState` function [apps/x/apps/main/src/ipc.ts:109-113]().

Sources: [apps/x/apps/main/src/main.ts:70-70](), [apps/x/apps/main/src/main.ts:74-74](), [apps/x/apps/main/src/meeting-popup.ts:35-158](), [apps/x/apps/main/src/ipc.ts:109-113](), [apps/x/apps/renderer/src/components/meeting-detected-popup.tsx:1-165]()

## Isolated Browser View

Rowboat integrates an isolated browser view (`BrowserPane`) for secure web interactions, enabling agents to browse and interact with web content.

### Architecture

The browser view is managed by the main process and rendered as an overlay on the renderer window.

```mermaid
graph TD
    A[Renderer Process] --> B[BrowserPane.tsx];
    B -- "Reports Bounds" --> C[Main Process];
    C -- "Manages WebContentsView" --> D[BrowserViewManager];
    D -- "Creates/Attaches" --> E[WebContentsView];
    E -- "Uses" --> F[BROWSER_PARTITION (Isolated Session)];
    F -- "Spoofs" --> G[Chrome User Agent];
    G -- "Handles" --> H[Navigation, HTTP Auth, Display Media];
    H -- "Provides" --> I[BrowserControlService (for AI Agents)];
    I -- "Forwards Events" --> J[browser/ipc.ts];
    J -- "To" --> K[Renderer Process];
```
Sources: [apps/x/apps/main/src/browser/view.ts:39-61](), [apps/x/apps/main/src/browser/ipc.ts:1-1](), [apps/x/apps/renderer/src/components/browser-pane/BrowserPane.tsx:38-45]()

### Key Components and Functionality

*   **`BrowserViewManager`**: This class in `apps/x/apps/main/src/browser/view.ts` is responsible for creating, attaching, and managing `WebContentsView` instances for each browser tab. It handles tab lifecycle, navigation, and state snapshots [apps/x/apps/main/src/browser/view.ts:144-161]().
*   **`BROWSER_PARTITION`**: All browser tabs share a persistent session partition (`persist:rowboat-browser`) to maintain cookies, local storage, and form-fill states across restarts [apps/x/apps/main/src/browser/view.ts:39-39]().
*   **User Agent Spoofing**: The browser view spoofs a standard Chrome user agent (`SPOOF_UA`) to ensure compatibility with various websites, especially OAuth providers [apps/x/apps/main/src/browser/view.ts:48-61]().
*   **`BrowserPane.tsx`**: In the renderer, this component provides the UI chrome (tabs, address bar, navigation buttons) and reports its bounds to the main process, which then positions the native `WebContentsView` [apps/x/apps/renderer/src/components/browser-pane/BrowserPane.tsx:38-45]().
*   **HTTP Authentication Dialog**: The `BrowserHttpAuthDialog` component handles basic/proxy authentication challenges, appearing as a standard application dialog [apps/x/apps/renderer/src/components/browser-pane/BrowserPane.tsx:116-177]().
*   **Screen Sharing Picker**: The `BrowserScreenSharePickerDialog` allows users to select a screen or window for sharing, mirroring Chrome's native dialog for `getDisplayMedia()` requests [apps/x/apps/renderer/src/components/browser-pane/BrowserPane.tsx:186-204]().
*   **Extensions**: The browser view supports Chrome extensions, with a custom `<browser-action-list>` element in the renderer to display extension actions [apps/x/apps/renderer/src/components/browser-pane/BrowserPane.tsx:8-17]().
*   **`BrowserControlService`**: Registered in the DI container, this service allows AI agents to programmatically control the browser, performing actions like navigation, clicking elements, typing, and reading page content [apps/x/apps/main/src/browser/control-service.ts:67-67]().

Sources: [apps/x/apps/main/src/browser/view.ts:39-161](), [apps/x/apps/renderer/src/components/browser-pane/BrowserPane.tsx:8-204](), [apps/x/apps/main/src/browser/control-service.ts:67-67]()

---

# Page: IPC Communication

# IPC Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/main/src/browser/extensions.ts](apps/x/apps/main/src/browser/extensions.ts)
- [apps/x/apps/main/src/ipc.ts](apps/x/apps/main/src/ipc.ts)
- [apps/x/apps/main/src/main.ts](apps/x/apps/main/src/main.ts)
- [apps/x/apps/main/src/spaces/ipc.ts](apps/x/apps/main/src/spaces/ipc.ts)
- [apps/x/apps/preload/package.json](apps/x/apps/preload/package.json)
- [apps/x/apps/preload/src/preload.ts](apps/x/apps/preload/src/preload.ts)
- [apps/x/apps/renderer/src/App.tsx](apps/x/apps/renderer/src/App.tsx)
- [apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx](apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx)
- [apps/x/apps/renderer/src/components/chat-sidebar.tsx](apps/x/apps/renderer/src/components/chat-sidebar.tsx)
- [apps/x/apps/renderer/src/components/settings-dialog.tsx](apps/x/apps/renderer/src/components/settings-dialog.tsx)
- [apps/x/apps/renderer/src/global.d.ts](apps/x/apps/renderer/src/global.d.ts)
- [apps/x/apps/renderer/src/lib/spaces-mentions.ts](apps/x/apps/renderer/src/lib/spaces-mentions.ts)
- [apps/x/packages/core/src/spaces/mention-watch.test.ts](apps/x/packages/core/src/spaces/mention-watch.test.ts)
- [apps/x/packages/core/src/spaces/mention-watch.ts](apps/x/packages/core/src/spaces/mention-watch.ts)
- [apps/x/packages/shared/src/ipc.ts](apps/x/packages/shared/src/ipc.ts)
- [apps/x/packages/shared/src/spaces.test.ts](apps/x/packages/shared/src/spaces.test.ts)
- [apps/x/packages/shared/src/spaces.ts](apps/x/packages/shared/src/spaces.ts)

</details>



Inter-Process Communication (IPC) is the mechanism by which the Electron **renderer process** (UI) communicates with the **main process** (Node.js backend) in the Rowboat X desktop application. This system provides a type-safe bridge for operations requiring file system access, network requests, or core business logic execution.

## Architecture Overview

The IPC system bridges isolated processes using a context bridge to expose a safe API to the React frontend. The main process serves as the host for the `@x/core` runtime, managing stateful services like the `SessionsImpl` and `TurnRuntime`.

Title: Process Communication Flow
```mermaid
graph TB
    subgraph "RendererProcess [Chromium]"
        UI["React UI Components"]
        IpcRenderer["window.ipc API<br/>(preload.ts)"]
        QuickAsk["QuickAskBar.tsx"]
    end
    
    subgraph "MainProcess [Node.js]"
        IpcMain["setupIpcHandlers<br/>(apps/main/src/ipc.ts)"]
        Core["@x/core Package<br/>(Sessions, Turns, Models)"]
        FS["File System<br/>(WorkDir)"]
        QuickAskMain["quick-ask.ts"]
    end
    
    subgraph "@x/shared Package"
        Schemas["ipcSchemas (Zod)<br/>(packages/shared/src/ipc.ts)"]
    end
    
    UI -->|"window.ipc.invoke(channel, args)"| IpcRenderer
    QuickAsk -->|"quick-ask:state"| IpcRenderer
    IpcRenderer -->|"IPC Bridge"| IpcMain
    IpcMain -->|"validate & call"| Core
    Core -->|"read/write"| FS
    
    QuickAskMain -->|"push state"| IpcMain
    IpcMain -->|"quick-ask:mode"| IpcRenderer
    
    IpcRenderer -.->|"import types"| Schemas
    IpcMain -.->|"validate req/res"| Schemas
    
    IpcMain -->|"win.webContents.send(event)"| IpcRenderer
    IpcRenderer -->|"window.ipc.on(event, handler)"| UI
```
Sources: [apps/x/apps/main/src/ipc.ts:1-55](), [apps/x/apps/main/src/quick-ask.ts:1-49](), [apps/x/packages/shared/src/ipc.ts:1-47]()

### Process Responsibilities

| Process | Runtime | Responsibilities |
|---------|---------|------------------|
| **Renderer** | Chromium | UI rendering, user interactions, and frame capture for calls (1 fps JPEG ring buffer). [apps/x/apps/renderer/src/App.tsx:1-118]() |
| **Main** | Node.js | File system access, OAuth handling, background sync (Gmail, Slack, Fireflies), and managing the `SessionsImpl` lifecycle. [apps/x/apps/main/src/ipc.ts:5-16](), [apps/x/apps/main/src/main.ts:22-45]() |

## Type Safety System

Rowboat uses a "Schema-First" design for IPC. All communication channels are defined using **Zod** schemas in the `@x/shared` package.

### Schema Definition
The `ipcSchemas` object acts as the single source of truth. It defines the `req` (request) and `res` (response) structure for every channel, including complex types like `QuickAskSubmitPayload` and `UpdaterStatusSchema`. [apps/x/packages/shared/src/ipc.ts:43-138](), [apps/x/packages/shared/src/ipc.ts:140-170]()

### Handler Registration
The main process uses `setupIpcHandlers` to bind these schemas to implementation logic. For example, `workspace:readFile` is mapped to the `WorkDir` file system operations. [apps/x/apps/main/src/ipc.ts:10-21](), [apps/x/apps/main/src/main.ts:5-24]()

Title: Type-Safe Request Validation
```mermaid
graph LR
    subgraph "RendererProcessBoundary"
        UI_Call["window.ipc.invoke(channel, args)"]
        ValidateReq["Zod Validation (shared/ipc.ts)"]
    end

    subgraph "MainProcessBoundary"
        IpcMain["ipcMain.handle(channel, ...)"]
        Core_Sessions["SessionsImpl.createSession()"]
    end

    UI_Call --> ValidateReq
    ValidateReq -->|"Validated Args"| IpcMain
    IpcMain --> Core_Sessions
```
Sources: [apps/x/packages/shared/src/ipc.ts:140-148](), [apps/x/apps/main/src/ipc.ts:1-21]()

## Communication Patterns

### 1. Request-Response (Invoke)
Used for discrete actions. The renderer calls `window.ipc.invoke(channel, args)` and awaits a promise. [apps/x/apps/renderer/src/components/settings-dialog.tsx:176-177]()

**Key Channels:**
* `workspace:readFile`: Reads content from the local knowledge base using `RelPath`. [apps/x/packages/shared/src/ipc.ts:163-170]()
* `sessions:create`: Initializes a new durable conversation via `SessionsImpl`. [apps/x/apps/main/src/ipc.ts:55-56]()
* `updater:getStatus`: Fetches the current state of the auto-updater (e.g., `downloading`, `ready`). [apps/x/packages/shared/src/ipc.ts:127-138]()

### 2. Event Streaming (On)
Used for background updates. The renderer listens via `window.ipc.on(channel, handler)`. [apps/x/apps/renderer/src/components/settings-dialog.tsx:177-178]()

**Key Event Streams:**
* `sessions:bus`: Streams `SessionBusEvent`s, including message updates and turn status changes. [apps/x/packages/shared/src/ipc.ts:22-22]()
* `quick-ask:mode`: Pushed by main to toggle the companion window between `summoned`, `pinned`, and `hidden`. [apps/x/apps/main/src/quick-ask.ts:30-49]()
* `updater:status`: Broadcasts progress during update downloads. [apps/x/apps/renderer/src/components/settings-dialog.tsx:177-178]()

## Companion Window & Quick-Ask

The "Companion Window" is a specialized Electron window that serves two roles: the global Spotlight-style search bar (`summoned`) and the floating call pill (`pinned`). [apps/x/apps/main/src/quick-ask.ts:30-49]()

Title: Companion Window IPC Lifecycle
```mermaid
sequenceDiagram
    participant U as User
    participant M as Main (quick-ask.ts)
    participant R as Renderer (App.tsx)
    participant C as Core (SessionsImpl)

    U->>M: Press ⌥⇧Space
    M->>R: send('quick-ask:mode', 'summoned')
    R->>R: Render Spotlight Bar
    U->>R: Types message + Enter
    R->>M: invoke('quick-ask:submit', payload)
    M->>C: sessions.sendMessage(sessionId, text)
    C-->>R: Stream response via 'sessions:bus'
```
Sources: [apps/x/apps/main/src/quick-ask.ts:30-49](), [apps/x/apps/renderer/src/App.tsx:3-4](), [apps/x/packages/shared/src/ipc.ts:56-86]()

## Session and Turn Runtime Integration

The IPC system is the primary entry point for the event-sourced `SessionsImpl`. It manages the ordering of turns and persistence to JSONL files. [apps/x/apps/main/src/ipc.ts:55-56]()

1.  **Renderer**: Invokes `sessions:sendMessage`. [apps/x/packages/shared/src/ipc.ts:56-86]()
2.  **Main**: Calls `SessionsImpl.sendMessage()`, which enforces one active turn per session. [apps/x/apps/main/src/ipc.ts:55-56]()
3.  **Core**: The `TurnRuntime` executes the agent logic, appending events to the turn's JSONL file. [apps/x/apps/main/src/ipc.ts:55-56]()
4.  **Feedback**: Events are published to the `ISessionBus`, which the main process forwards to the renderer via the `sessions:bus` IPC channel. [apps/x/apps/main/src/ipc.ts:53-54]()

## Workspace Watcher

The `workspace:watcher` is a critical IPC channel that allows the renderer process to receive real-time updates about changes in the user's workspace directory. This is implemented using `chokidar` in the main process, which watches for file system events.

Title: Workspace Watcher Data Flow
```mermaid
graph LR
    subgraph "Main Process"
        Chokidar["chokidar (FSWatcher)"]
        IpcMain["ipcMain"]
        WorkspaceCore["@x/core/workspace"]
    end

    subgraph "Renderer Process"
        UI["React UI"]
        IpcRenderer["window.ipc"]
    end

    WorkspaceCore -- "Monitors" --> Chokidar
    Chokidar -- "Emits 'change' events" --> IpcMain
    IpcMain -- "Sends 'workspace:events' (WorkspaceChangeEvent)" --> IpcRenderer
    IpcRenderer -- "Receives updates" --> UI
```
The `startWorkspaceWatcher` function in the main process initializes the `chokidar` watcher. [apps/x/apps/main/src/ipc.ts:20-21](). When a change is detected, a `WorkspaceChangeEvent` is sent to all renderer windows. [apps/x/packages/shared/src/ipc.ts:4-4]() The renderer can then react to these changes, for example, by reloading a file that has been externally modified. [apps/x/apps/renderer/src/App.tsx:32-34]()

Sources:
- [apps/x/apps/main/src/ipc.ts:20-21]()
- [apps/x/apps/main/src/main.ts:20-24]()
- [apps/x/packages/shared/src/ipc.ts:4-4]()
- [apps/x/apps/renderer/src/App.tsx:32-34]()

## Spaces IPC Communication

The Spaces feature, which enables collaborative workspaces, also relies heavily on IPC. The `spacesIpcHandlers` in the main process manage all interactions with the `@x/core/spaces` module. [apps/x/apps/main/src/spaces/ipc.ts:111-111]()

Title: Spaces IPC Interaction
```mermaid
graph TD
    Renderer["Renderer Process (SpacesView.tsx)"] -->|invoke("spaces:listOrgs")| MainProcess
    Renderer -->|invoke("spaces:postMessage")| MainProcess
    Renderer -->|invoke("spaces:subscribeSpace")| MainProcess
    MainProcess["Main Process (spaces/ipc.ts)"] -->|Calls @x/core/spaces| CoreSpaces["@x/core/spaces"]
    CoreSpaces -->|Emits ServerFrame| MainProcess
    MainProcess -->|send("spaces:events", SpacesBusEvent)| Renderer
```
The `spacesIpcHandlers` object defines a comprehensive set of invoke handlers for various Spaces operations, including listing organizations, joining invites, creating spaces, managing assets, and posting messages. [apps/x/apps/main/src/spaces/ipc.ts:22-75]()

Events from Spaces, such as new messages or asset changes, are broadcast to all renderer windows via the `spaces:events` channel using `broadcastSpacesEvent`. [apps/x/apps/main/src/spaces/ipc.ts:91-96]() The `SpacesBusEvent` wraps the `ServerFrame` from the `@rowboat/spaces-protocol` with the `orgId`. [apps/x/packages/shared/src/spaces.ts:160-163]()

A key feature is the mention watcher, which runs in the main process and subscribes to all spaces to detect mentions of the user. [apps/x/packages/core/src/spaces/mention-watch.ts:11-17]() It uses `cooldownKeyFor` to prevent notification spam and `buildMentionNotify` to create notifications. [apps/x/packages/core/src/spaces/mention-watch.ts:67-69](), [apps/x/packages/core/src/spaces/mention-watch.ts:87-98]()

Sources:
- [apps/x/apps/main/src/spaces/ipc.ts:111-111]()
- [apps/x/apps/main/src/spaces/ipc.ts:22-75]()
- [apps/x/apps/main/src/spaces/ipc.ts:91-96]()
- [apps/x/packages/shared/src/spaces.ts:160-163]()
- [apps/x/packages/core/src/spaces/mention-watch.ts:11-17]()
- [apps/x/packages/core/src/spaces/mention-watch.ts:67-69]()
- [apps/x/packages/core/src/spaces/mention-watch.ts:87-98]()
- [apps/x/packages/core/src/spaces/mention-watch.test.ts:59-71]()
- [apps/x/packages/shared/src/spaces.ts:1-71]()
- [apps/x/apps/renderer/src/lib/spaces-mentions.ts:1-3]()

## Summary of Major IPC Channels

| Category | Channel Prefix | Purpose |
| :--- | :--- | :--- |
| **Workspace** | `workspace:*` | CRUD operations on local markdown files. [apps/x/packages/shared/src/ipc.ts:144-190]() |
| **Sessions** | `sessions:*` | Managing conversation lifecycle and message queuing. [apps/x/packages/shared/src/ipc.ts:22-22]() |
| **Quick Ask** | `quick-ask:*` | Global shortcut handling and companion window state. [apps/x/packages/shared/src/ipc.ts:56-86]() |
| **Models** | `models:*` | Testing connections and listing available LLM providers. [apps/x/apps/main/src/ipc.ts:60-61]() |
| **Updater** | `updater:*` | Managing Electron auto-updates and release notes. [apps/x/packages/shared/src/ipc.ts:127-138]()
| **Spaces** | `spaces:*` | Collaborative workspace operations and real-time event streaming. [apps/x/apps/main/src/spaces/ipc.ts:22-75]() |

Sources: [apps/x/packages/shared/src/ipc.ts:1-170](), [apps/x/apps/main/src/ipc.ts:1-118](), [apps/x/apps/main/src/spaces/ipc.ts:22-75]()

---

# Page: Renderer Shell and Navigation

# Renderer Shell and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/main/src/ipc.ts](apps/x/apps/main/src/ipc.ts)
- [apps/x/apps/main/src/main.ts](apps/x/apps/main/src/main.ts)
- [apps/x/apps/renderer/src/App.css](apps/x/apps/renderer/src/App.css)
- [apps/x/apps/renderer/src/App.tsx](apps/x/apps/renderer/src/App.tsx)
- [apps/x/apps/renderer/src/components/chat-header.tsx](apps/x/apps/renderer/src/components/chat-header.tsx)
- [apps/x/apps/renderer/src/components/chat-history-view.tsx](apps/x/apps/renderer/src/components/chat-history-view.tsx)
- [apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx](apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx)
- [apps/x/apps/renderer/src/components/chat-sidebar.tsx](apps/x/apps/renderer/src/components/chat-sidebar.tsx)
- [apps/x/apps/renderer/src/components/email-rail.test.tsx](apps/x/apps/renderer/src/components/email-rail.test.tsx)
- [apps/x/apps/renderer/src/components/email-rail.tsx](apps/x/apps/renderer/src/components/email-rail.tsx)
- [apps/x/apps/renderer/src/components/email-view.tsx](apps/x/apps/renderer/src/components/email-view.tsx)
- [apps/x/apps/renderer/src/components/graph-view.tsx](apps/x/apps/renderer/src/components/graph-view.tsx)
- [apps/x/apps/renderer/src/components/meetings-view.tsx](apps/x/apps/renderer/src/components/meetings-view.tsx)
- [apps/x/apps/renderer/src/components/persistent-viewer-cache.tsx](apps/x/apps/renderer/src/components/persistent-viewer-cache.tsx)
- [apps/x/apps/renderer/src/components/secondary-rail.test.tsx](apps/x/apps/renderer/src/components/secondary-rail.test.tsx)
- [apps/x/apps/renderer/src/components/secondary-rail.tsx](apps/x/apps/renderer/src/components/secondary-rail.tsx)
- [apps/x/apps/renderer/src/components/settings-dialog.tsx](apps/x/apps/renderer/src/components/settings-dialog.tsx)
- [apps/x/apps/renderer/src/components/sidebar-content.tsx](apps/x/apps/renderer/src/components/sidebar-content.tsx)
- [apps/x/apps/renderer/src/components/tab-bar.tsx](apps/x/apps/renderer/src/components/tab-bar.tsx)
- [apps/x/apps/renderer/src/components/token-usage-menu.tsx](apps/x/apps/renderer/src/components/token-usage-menu.tsx)
- [apps/x/apps/renderer/src/components/workspace-view.tsx](apps/x/apps/renderer/src/components/workspace-view.tsx)
- [apps/x/apps/renderer/src/contexts/theme-context.tsx](apps/x/apps/renderer/src/contexts/theme-context.tsx)
- [apps/x/apps/renderer/src/hooks/use-window-theme.ts](apps/x/apps/renderer/src/hooks/use-window-theme.ts)
- [apps/x/apps/renderer/src/lib/email-labels.test.ts](apps/x/apps/renderer/src/lib/email-labels.test.ts)
- [apps/x/apps/renderer/src/lib/email-labels.ts](apps/x/apps/renderer/src/lib/email-labels.ts)
- [apps/x/apps/renderer/src/lib/email-reply-ready.test.ts](apps/x/apps/renderer/src/lib/email-reply-ready.test.ts)
- [apps/x/apps/renderer/src/lib/email-reply-ready.ts](apps/x/apps/renderer/src/lib/email-reply-ready.ts)
- [apps/x/apps/renderer/src/lib/session-title.ts](apps/x/apps/renderer/src/lib/session-title.ts)
- [apps/x/apps/renderer/src/lib/tab-meta.test.ts](apps/x/apps/renderer/src/lib/tab-meta.test.ts)
- [apps/x/apps/renderer/src/lib/tab-meta.ts](apps/x/apps/renderer/src/lib/tab-meta.ts)
- [apps/x/apps/renderer/src/lib/theme.test.ts](apps/x/apps/renderer/src/lib/theme.test.ts)
- [apps/x/apps/renderer/src/lib/theme.ts](apps/x/apps/renderer/src/lib/theme.ts)
- [apps/x/packages/shared/src/ipc.ts](apps/x/packages/shared/src/ipc.ts)

</details>



This page details the architecture and implementation of the Rowboat desktop application's renderer shell, focusing on view routing, navigation components, theming, and persistent data handling. The `App.tsx` file serves as the central orchestrator for these functionalities.

## Application Routing and History

The main application view is managed by `App.tsx` [apps/x/apps/renderer/src/App.tsx:1-8022](), which handles the routing logic for various application sections. The application maintains a history of visited views, allowing for navigation backward and forward.

The core routing mechanism is based on a state variable `activeView` [apps/x/apps/renderer/src/App.tsx:192]() which determines the currently displayed component. Navigation actions, such as selecting an item from the sidebar or clicking a link, update this state.

### View Types

The `App.tsx` component renders different views based on the `activeView` state. These views include:

*   **Home**: The default landing page, often displaying a to-do list or quick actions.
*   **Assistant (Chat)**: The primary conversational AI interface.
*   **Email**: An integrated Gmail client.
*   **Meetings**: A view for managing and preparing for meetings.
*   **Code**: The Code Mode interface for interacting with coding agents.
*   **Knowledge**: A browser for the local knowledge graph.
*   **Apps**: A catalog and launcher for Mini Apps.
*   **Spaces**: The collaborative workspace feature.
*   **Workspaces**: A file browser for the local workspace.
*   **Browser**: An integrated web browser.
*   **Settings**: The application settings dialog.
*   **About**: Information about the application.
*   **Chat History**: A view of past chat sessions.
*   **Background Tasks**: A list of ongoing background operations.
*   **Live Notes**: A view for real-time note-taking.

### Navigation Flow

The navigation flow is primarily driven by user interactions with the sidebar and other UI elements. When a user selects a navigation item, a corresponding function is called to update the `activeView` state and potentially other related states (e.g., `activeChatTabId`, `activeSpace`).

For instance, selecting a chat session from the sidebar will trigger `onSelectRun` [apps/x/apps/renderer/src/App.tsx:156](), which updates the `activeChatTabId` and sets `activeView` to 'assistant'.

```mermaid
graph TD
    A[User Interaction] --> B{Navigation Event};
    B --> C{Update activeView State};
    C --> D[Render Corresponding Component];

    subgraph "App.tsx"
        D --&gt; HomeView;
        D --&gt; ChatSessionPane;
        D --&gt; EmailView;
        D --&gt; MeetingsView;
        D --&gt; CodeView;
        D --&gt; KnowledgeView;
        D --&gt; AppsView;
        D --&gt; SpacesView;
        D --&gt; WorkspaceView;
        D --&gt; BrowserPane;
        D --&gt; SettingsDialog;
        D --&gt; AboutDialog;
        D --&gt; ChatHistoryView;
        D --&gt; BackgroundTaskDetail;
        D --&gt; LiveNotesView;
    end

    subgraph "SidebarContentPanel"
        E[Sidebar Item Click] --> B;
    end
    subgraph "ChatSidebar"
        F[Chat History Click] --> B;
    end
    subgraph "EmailRail"
        G[Email Thread Click] --> B;
    end
```
**Title: Application Navigation Flow**
Sources: [apps/x/apps/renderer/src/App.tsx:192](), [apps/x/apps/renderer/src/App.tsx:156]()

## Sidebar and Rail Navigation

The application features a primary sidebar (or rail) for top-level navigation and secondary rails for context-specific navigation within certain views.

### Primary Sidebar (`SidebarContentPanel`)

The `SidebarContentPanel` [apps/x/apps/renderer/src/components/sidebar-content.tsx:187]() component renders the main navigation rail on the left side of the application. It provides access to core features like Assistant, Home, Email, Meetings, Code, Knowledge, Apps, and Spaces.

The `SidebarContentPanel` uses `SidebarRail` and `SidebarMenuItem` components [apps/x/apps/renderer/src/components/sidebar-content.tsx:53-54]() from the UI library to construct its layout. It also includes dynamic elements such as pinned apps, recent chat runs, and service status indicators.

```mermaid
graph TD
    A[SidebarContentPanel] --> B[SidebarRail];
    B --> C[SidebarGroup "Core"];
    C --> C1[SidebarMenuItem "Assistant"];
    C --> C2[SidebarMenuItem "Home"];
    C --> C3[SidebarMenuItem "Email"];
    C --> C4[SidebarMenuItem "Meetings"];
    C --> C5[SidebarMenuItem "Code"];
    C --> C6[SidebarMenuItem "Knowledge"];
    C --> C7[SidebarMenuItem "Apps"];
    C --> C8[SidebarMenuItem "Spaces"];
    C --> C9[SidebarMenuItem "Workspaces"];

    B --> D[SidebarGroup "Pinned Apps"];
    D --> D1[Dynamic Pinned App Items];

    B --> E[SidebarGroup "Recent Chats"];
    E --> E1[Dynamic Recent Chat Items];

    B --> F[SidebarFooter];
    F --> F1[Settings Button];
    F --> F2[Caffeinate Toggle];
    F --> F3[Credit Rewards];
```
**Title: Primary Sidebar Structure**
Sources: [apps/x/apps/renderer/src/components/sidebar-content.tsx:187](), [apps/x/apps/renderer/src/components/sidebar-content.tsx:53-54]()

### Secondary Rails

Certain views, such as Email and Code, implement their own secondary navigation rails to provide context-specific navigation.

#### Email Rail (`EmailRail`)

The `EmailRail` component [apps/x/apps/renderer/src/components/email-rail.tsx:14]() provides navigation within the Email view. It displays email labels (e.g., Inbox, Starred, Sent) and allows users to filter and select email threads.

```mermaid
graph TD
    A[EmailView] --> B[EmailRail];
    B --> C[Email Labels];
    C --> C1[Inbox];
    C --> C2[Starred];
    C --> C3[Sent];
    C --> C4[Drafts];
    C --> C5[Trash];
    C --> C6[Spam];
    C --> C7[All Mail];
    C --> C8[Custom Labels];
    B --> D[Email Threads List];
    D --> D1[Thread Item 1];
    D --> D2[Thread Item 2];
```
**Title: Email View with Secondary Rail**
Sources: [apps/x/apps/renderer/src/components/email-rail.tsx:14]()

#### Code Workspace Drawer (`CodeWorkspaceDrawer`)

The `CodeWorkspaceDrawer` [apps/x/apps/renderer/src/App.tsx:54]() acts as a secondary rail within the Code view, displaying the file structure of the active code project and allowing navigation between files.

## Tab Bar

The application uses a tab bar (`TabBar`) [apps/x/apps/renderer/src/components/tab-bar.tsx:1]() to manage multiple open chat sessions or other active views. Each tab represents an independent context, allowing users to switch between different conversations or tasks without losing their state.

The `App.tsx` component manages the `chatTabs` state [apps/x/apps/renderer/src/App.tsx:193](), which is an array of `ChatTab` objects. Each `ChatTab` contains metadata about the tab, such as its ID, title, and associated run ID.

```mermaid
graph TD
    A[App.tsx] --> B[TabBar];
    B --> C[ChatTab 1];
    B --> D[ChatTab 2];
    B --> E[New Chat Button];
    C --&gt; F[ChatSessionPane for Tab 1];
    D --&gt; G[ChatSessionPane for Tab 2];
```
**Title: Tab Bar Management**
Sources: [apps/x/apps/renderer/src/App.tsx:193]()

## Theming

Theming is managed through the `ThemeContext` [apps/x/apps/renderer/src/contexts/theme-context.tsx:1](), which provides a `useTheme` hook for components to access and update the current theme. The application supports light and dark modes.

The `App.css` file [apps/x/apps/renderer/src/App.css:1-1713]() defines CSS variables for colors and other theme-related properties. These variables are dynamically updated based on the selected theme. For example, the `.gmail-shell` class [apps/x/apps/renderer/src/App.css:88]() uses these variables to ensure the integrated Gmail client adheres to the application's theme.

The `SettingsDialog` [apps/x/apps/renderer/src/components/settings-dialog.tsx:108]() includes an "Appearance" tab where users can select their preferred theme.

```mermaid
graph TD
    A[App.tsx] --> B[ThemeContext.Provider];
    B --> C[Child Components];
    C --> D[useTheme Hook];
    D --> E{Theme State (light/dark)};
    E --> F[Dynamically Apply CSS Variables];
    F --> G[App.css];
    G --> H[UI Elements];

    I[SettingsDialog] --> J[Appearance Tab];
    J --> K[Theme Selector];
    K --> E;
```
**Title: Theming Architecture**
Sources: [apps/x/apps/renderer/src/contexts/theme-context.tsx:1](), [apps/x/apps/renderer/src/App.css:1-1713](), [apps/x/apps/renderer/src/App.css:88](), [apps/x/apps/renderer/src/components/settings-dialog.tsx:108]()

## Keep-Alive Sections

To maintain state and performance across view changes, certain sections of the application are designed to "keep-alive" their components even when not actively displayed. This is particularly important for complex views like the Markdown editor or chat sessions.

The `App.tsx` component uses conditional rendering combined with state management to achieve this. For example, the `MarkdownEditor` [apps/x/apps/renderer/src/App.tsx:11]() and `ChatSessionPane` [apps/x/apps/renderer/src/App.tsx:16]() components are rendered based on the `activeView` and `activeChatTabId` states, but their internal states are preserved when switching away and back.

This is often implemented by rendering all possible "keep-alive" components but hiding them with CSS (`display: none` or `visibility: hidden`) when they are not the active view, rather than unmounting and remounting them.

## Persistent Viewer Cache

The `PersistentViewerCache` component [apps/x/apps/renderer/src/components/persistent-viewer-cache.tsx:1]() is responsible for caching the state of file viewers. This ensures that when a user navigates away from a file and then returns, the viewer's state (e.g., scroll position, zoom level) is restored.

The cache uses a map-like structure to store viewer states, keyed by the file path. The `isCacheableViewerPath` function [apps/x/apps/renderer/src/App.tsx:30]() determines if a given file path should be cached.

```mermaid
graph TD
    A[App.tsx] --> B[PersistentViewerCache];
    B --> C{Viewer State Map};
    C --&gt; D[FileViewer 1 State];
    C --&gt; E[FileViewer 2 State];

    F[User Opens File] --> G[Render FileViewer];
    G --> H[Save Viewer State to Cache];

    I[User Navigates Away] --> J[FileViewer Hidden/Unmounted];

    K[User Returns to File] --> L[Restore Viewer State from Cache];
    L --> G;
```
**Title: Persistent Viewer Cache Mechanism**
Sources: [apps/x/apps/renderer/src/components/persistent-viewer-cache.tsx:1](), [apps/x/apps/renderer/src/App.tsx:30]()

---

# Page: Chat and Copilot UI

# Chat and Copilot UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/main/src/dev-server.ts](apps/x/apps/main/src/dev-server.ts)
- [apps/x/apps/renderer/src/components/ai-elements/app-action-card.tsx](apps/x/apps/renderer/src/components/ai-elements/app-action-card.tsx)
- [apps/x/apps/renderer/src/components/ai-elements/ask-human-request.tsx](apps/x/apps/renderer/src/components/ai-elements/ask-human-request.tsx)
- [apps/x/apps/renderer/src/components/ai-elements/auto-permission-decision.tsx](apps/x/apps/renderer/src/components/ai-elements/auto-permission-decision.tsx)
- [apps/x/apps/renderer/src/components/ai-elements/conversation.test.tsx](apps/x/apps/renderer/src/components/ai-elements/conversation.test.tsx)
- [apps/x/apps/renderer/src/components/ai-elements/conversation.tsx](apps/x/apps/renderer/src/components/ai-elements/conversation.tsx)
- [apps/x/apps/renderer/src/components/ai-elements/file-path-card.tsx](apps/x/apps/renderer/src/components/ai-elements/file-path-card.tsx)
- [apps/x/apps/renderer/src/components/ai-elements/message.tsx](apps/x/apps/renderer/src/components/ai-elements/message.tsx)
- [apps/x/apps/renderer/src/components/ai-elements/permission-request.tsx](apps/x/apps/renderer/src/components/ai-elements/permission-request.tsx)
- [apps/x/apps/renderer/src/components/ai-elements/prompt-input.tsx](apps/x/apps/renderer/src/components/ai-elements/prompt-input.tsx)
- [apps/x/apps/renderer/src/components/ai-elements/tool.tsx](apps/x/apps/renderer/src/components/ai-elements/tool.tsx)
- [apps/x/apps/renderer/src/components/ai-elements/web-search-result.tsx](apps/x/apps/renderer/src/components/ai-elements/web-search-result.tsx)
- [apps/x/apps/renderer/src/components/chat-button.tsx](apps/x/apps/renderer/src/components/chat-button.tsx)
- [apps/x/apps/renderer/src/components/chat-empty-state.tsx](apps/x/apps/renderer/src/components/chat-empty-state.tsx)
- [apps/x/apps/renderer/src/components/chat-session.tsx](apps/x/apps/renderer/src/components/chat-session.tsx)
- [apps/x/apps/renderer/src/components/mention-popover.tsx](apps/x/apps/renderer/src/components/mention-popover.tsx)
- [apps/x/apps/renderer/src/components/sub-agent-block.tsx](apps/x/apps/renderer/src/components/sub-agent-block.tsx)
- [apps/x/apps/renderer/src/components/turn-conversation.test.tsx](apps/x/apps/renderer/src/components/turn-conversation.test.tsx)
- [apps/x/apps/renderer/src/components/turn-conversation.tsx](apps/x/apps/renderer/src/components/turn-conversation.tsx)
- [apps/x/apps/renderer/src/components/ui/input-group.tsx](apps/x/apps/renderer/src/components/ui/input-group.tsx)
- [apps/x/apps/renderer/src/components/ui/sidebar.tsx](apps/x/apps/renderer/src/components/ui/sidebar.tsx)
- [apps/x/apps/renderer/src/contexts/sidebar-context.tsx](apps/x/apps/renderer/src/contexts/sidebar-context.tsx)
- [apps/x/apps/renderer/src/hooks/use-mention-detection.ts](apps/x/apps/renderer/src/hooks/use-mention-detection.ts)
- [apps/x/apps/renderer/src/hooks/useSessionChat.test.tsx](apps/x/apps/renderer/src/hooks/useSessionChat.test.tsx)
- [apps/x/apps/renderer/src/hooks/useSessionChat.ts](apps/x/apps/renderer/src/hooks/useSessionChat.ts)
- [apps/x/apps/renderer/src/hooks/useSessions.ts](apps/x/apps/renderer/src/hooks/useSessions.ts)
- [apps/x/apps/renderer/src/lib/attachment-presentation.ts](apps/x/apps/renderer/src/lib/attachment-presentation.ts)
- [apps/x/apps/renderer/src/lib/chat-conversation.ts](apps/x/apps/renderer/src/lib/chat-conversation.ts)
- [apps/x/apps/renderer/src/lib/chat-scroll.test.ts](apps/x/apps/renderer/src/lib/chat-scroll.test.ts)
- [apps/x/apps/renderer/src/lib/chat-scroll.ts](apps/x/apps/renderer/src/lib/chat-scroll.ts)
- [apps/x/apps/renderer/src/lib/file-utils.test.ts](apps/x/apps/renderer/src/lib/file-utils.test.ts)
- [apps/x/apps/renderer/src/lib/file-utils.ts](apps/x/apps/renderer/src/lib/file-utils.ts)
- [apps/x/apps/renderer/src/lib/mention-files.ts](apps/x/apps/renderer/src/lib/mention-files.ts)
- [apps/x/apps/renderer/src/lib/mention-highlights.ts](apps/x/apps/renderer/src/lib/mention-highlights.ts)
- [apps/x/apps/renderer/src/lib/session-chat/client.ts](apps/x/apps/renderer/src/lib/session-chat/client.ts)
- [apps/x/apps/renderer/src/lib/session-chat/store.test.ts](apps/x/apps/renderer/src/lib/session-chat/store.test.ts)
- [apps/x/apps/renderer/src/lib/session-chat/store.ts](apps/x/apps/renderer/src/lib/session-chat/store.ts)
- [apps/x/apps/renderer/src/lib/session-chat/test-fixtures.ts](apps/x/apps/renderer/src/lib/session-chat/test-fixtures.ts)
- [apps/x/apps/renderer/src/lib/session-chat/turn-view.test.ts](apps/x/apps/renderer/src/lib/session-chat/turn-view.test.ts)
- [apps/x/apps/renderer/src/lib/session-chat/turn-view.ts](apps/x/apps/renderer/src/lib/session-chat/turn-view.ts)
- [apps/x/apps/renderer/src/lib/textarea-caret.ts](apps/x/apps/renderer/src/lib/textarea-caret.ts)
- [apps/x/apps/server/src/channels.ts](apps/x/apps/server/src/channels.ts)
- [apps/x/apps/server/src/core-deps.ts](apps/x/apps/server/src/core-deps.ts)

</details>



This page documents the AI copilot interface in the Rowboat X desktop application. The copilot provides conversational access to the knowledge graph, email drafting, meeting prep, document collaboration, and general assistance through natural language interaction.

---

## Purpose and Scope

The Copilot Chat is the primary user interface for interacting with Rowboat's AI assistant. It provides:

- **Knowledge Graph Access**: Search and read from the local knowledge base using natural language.
- **Specialized Skills**: Email drafting, meeting prep, document collaboration, presentations, and app navigation.
- **Tool Execution**: Builtin workspace tools, MCP servers, and Composio integrations.
- **Context Awareness**: Automatic file mentions, knowledge graph lookups, and persistent memory of user preferences.
- **Voice Interaction**: Streaming TTS and STT support for hands-free interaction.
- **Mini Apps Integration**: Capability to discover, install, and interact with specialized Rowboat Apps.

---

## Architecture Overview

The Copilot follows a reactive architecture where the frontend (Renderer) manages the conversation UI and the backend (Core) executes the agent logic via an asynchronous run loop.

### Component Structure

Title: Copilot System Architecture
```mermaid
graph TB
    subgraph "Renderer Process (React)"
        ChatSidebar["ChatSidebar<br/>apps/x/apps/renderer/src/components/chat-sidebar.tsx"]
        ChatInput["ChatInputWithMentions<br/>apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx"]
        Conversation["Conversation Container<br/>apps/x/apps/renderer/src/components/chat-session.tsx"]
        TurnConv["TurnConversation<br/>apps/x/apps/renderer/src/components/turn-conversation.tsx"]
        LiveOverlay["LiveOverlay Logic<br/>apps/x/apps/renderer/src/lib/session-chat/turn-view.ts"]
    end
    
    subgraph "Main Process (Electron)"
        IPCHandlers["IPC Bridge<br/>apps/x/apps/server/src/channels.ts"]
    end
    
    subgraph "Core Package (@x/core)"
        TurnRuntime["TurnRuntime<br/>packages/core/src/runtime/assembly/turn-runtime.ts"]
        BuiltinTools["BuiltinTools<br/>packages/core/src/application/lib/builtin-tools.ts"]
        SkillSystem["Skill Catalog<br/>packages/core/src/application/assistant/skills/index.ts"]
        Instructions["CopilotInstructions<br/>packages/core/src/runtime/assembly/copilot/instructions.ts"]
    end
    
    ChatSidebar --> ChatInput
    ChatSidebar --> Conversation
    Conversation --> TurnConv
    ChatInput -->|ipc.invoke| IPCHandlers
    IPCHandlers --> TurnRuntime
    TurnRuntime -->|loads| Instructions
    TurnRuntime -->|resolves| SkillSystem
    TurnRuntime -->|executes| BuiltinTools
    
    TurnRuntime -.->|Streaming Events| LiveOverlay
    LiveOverlay -.->|Update View| Conversation
```

Sources: [apps/x/apps/renderer/src/components/chat-sidebar.tsx:135-188](), [apps/x/apps/renderer/src/lib/session-chat/turn-view.ts:38-65](), [apps/x/apps/renderer/src/components/chat-session.tsx:139-150](), [apps/x/packages/core/src/runtime/assembly/copilot/instructions.ts:1-20](), [apps/x/apps/server/src/channels.ts:1-10]()

---

## Chat Interface Components

### ChatSidebar and State Management

The `ChatSidebar` ([apps/x/apps/renderer/src/components/ui/sidebar.tsx]()) is the orchestration point for the chat UI. It maintains a `ChatTabViewState` which tracks the active `runId`, the list of `ConversationItem` objects (messages and tool calls), and pending requests.

| Component | Responsibility | File Path |
|-----------|----------------|-----------|
| `ChatSidebar` | Main container, tab management, and resizing logic. | [apps/x/apps/renderer/src/components/ui/sidebar.tsx:146-157]() |
| `ChatInputWithMentions` | Handles text input, file @mentions, voice recording, and model selection. | [apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx:28-30]() |
| `ChatSessionPane` | Manages the conversation transcript, empty states, and turn-based interactions. | [apps/x/apps/renderer/src/components/chat-session.tsx:85-102]() |
| `TurnConversation` | Renders the specific sequence of messages and tool blocks for a turn. | [apps/x/apps/renderer/src/components/turn-conversation.tsx:109-132]() |

The `ChatTabViewState` type defines the structure of the chat session's UI state, including the conversation items, current assistant message, session usage, and pending requests.
```typescript
export type ChatTabViewState = {
  runId: string | null
  conversation: ConversationItem[]
  currentAssistantMessage: string
  currentReasoning?: string
  sessionUsage: TokenUsage
  pendingAskHumanRequests: Map<string, z.infer<typeof AskHumanRequestEvent>>
  allPermissionRequests: Map<string, z.infer<typeof ToolPermissionRequestEvent>>
  permissionResponses: Map<string, PermissionResponse>
  autoPermissionDecisions: Map<string, z.infer<typeof ToolPermissionAutoDecisionEvent>>
}
```
[apps/x/apps/renderer/src/lib/chat-conversation.ts:98-111]()

The `SessionChatStore` ([apps/x/apps/renderer/src/lib/session-chat/store.ts]()) is a framework-agnostic controller for one active session's chat. It manages the state, handles incoming events from the turn feed, and coalesces updates to ensure smooth UI rendering.
It uses `buildSessionChatState` ([apps/x/apps/renderer/src/lib/session-chat/turn-view.ts:229-231]()) to derive the `SessionChatState` from the raw turn events and the live overlay.

Sources: [apps/x/apps/renderer/src/lib/chat-conversation.ts:98-111](), [apps/x/apps/renderer/src/components/chat-session.tsx:59-60](), [apps/x/apps/renderer/src/lib/session-chat/store.ts:89-90](), [apps/x/apps/renderer/src/lib/session-chat/turn-view.ts:229-231]()

### Streaming and Live Overlay

To provide a low-latency experience, the Copilot uses a `LiveOverlay` ([apps/x/apps/renderer/src/lib/session-chat/turn-view.ts:38-56]()) to buffer incoming deltas (text, reasoning, tool output) before they are committed to the durable conversation history.

- **Text Deltas**: Appended to `overlay.text` and rendered immediately.
- **Reasoning**: Shown in a collapsible "Thinking" block using `ReasoningRow` ([apps/x/apps/renderer/src/components/reasoning-row.tsx]()).
- **Voice Segments**: The `applyOverlay` function parses `<voice>` tags to extract speakable segments for TTS while the rest of the message continues to stream ([apps/x/apps/renderer/src/lib/session-chat/turn-view.ts:90-142]()).

The `applyOverlay` function processes `TurnStreamEvent`s to update the `LiveOverlay` state.
```typescript
export function applyOverlay(overlay: LiveOverlay, event: TurnStreamEvent): LiveOverlay {
  switch (event.type) {
    case 'text_delta': {
      const text = overlay.text + event.delta
      // ... voice segment extraction logic ...
      return {
        ...overlay,
        text,
        ...(segments.length > 0
          ? { voiceSegments: [...overlay.voiceSegments, ...segments] }
          : {}),
        voiceScanIndex: scanIndex,
        voicePartialConsumed: partialConsumed,
      }
    }
    case 'reasoning_delta':
      return { ...overlay, reasoning: overlay.reasoning + event.delta }
    case 'model_call_completed':
      return { ...overlay, text: '', reasoning: '', voiceScanIndex: 0, voicePartialConsumed: 0 }
    case 'tool_progress': {
      // ... tool output accumulation logic ...
    }
    case 'tool_result': {
      // ... tool output clearing logic ...
    }
    default:
      return overlay
  }
}
```
[apps/x/apps/renderer/src/lib/session-chat/turn-view.ts:90-173]()

Sources: [apps/x/apps/renderer/src/lib/session-chat/turn-view.ts:90-173](), [apps/x/apps/renderer/src/components/chat-session.tsx:163-172]()

### Composer with Mentions and Attachments

The `ChatInputWithMentions` component ([apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx]()) provides the input area for user messages. It supports:
- **File Mentions**: Users can type `@` to bring up a list of relevant files from the knowledge graph. The `useMentionDetection` hook ([apps/x/apps/renderer/src/hooks/use-mention-detection.ts]()) handles the detection and suggestion of mentions. `FileMention` objects ([apps/x/apps/renderer/src/components/ai-elements/prompt-input.tsx:90-95]()) are used to represent these.
- **Attachments**: Files can be attached to messages, represented by `MessageAttachment` ([apps/x/apps/renderer/src/lib/chat-conversation.ts:15-24]()). The `PromptInputProvider` ([apps/x/apps/renderer/src/components/ai-elements/prompt-input.tsx:191-197]()) manages the state of these attachments.
- **Voice Input**: Integration with `useVoiceMode` ([apps/x/apps/renderer/src/hooks/useVoiceMode.ts]()) for push-to-talk functionality.

The `PromptInputProvider` manages the state for text input, attachments, and mentions.
```typescript
export type PromptInputControllerProps = {
  textInput: TextInputContext;
  attachments: AttachmentsContext;
  mentions: MentionsContext;
  __registerFileInput: (
    ref: RefObject<HTMLInputElement | null>,
    open: () => void
  ) => void;
};
```
[apps/x/apps/renderer/src/components/ai-elements/prompt-input.tsx:110-119]()

Sources: [apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx:28-30](), [apps/x/apps/renderer/src/hooks/use-mention-detection.ts:1-10](), [apps/x/apps/renderer/src/components/ai-elements/prompt-input.tsx:90-95](), [apps/x/apps/renderer/src/lib/chat-conversation.ts:15-24](), [apps/x/apps/renderer/src/components/ai-elements/prompt-input.tsx:191-197](), [apps/x/apps/renderer/src/components/ai-elements/prompt-input.tsx:110-119]()

### Turn Conversation Rendering

The `TurnConversation` component ([apps/x/apps/renderer/src/components/turn-conversation.tsx]()) is responsible for rendering the individual `ConversationItem`s that make up a turn. These items can be `ChatMessage`, `ToolCall`, `ErrorMessage`, `ReasoningMessage`, or `TurnUsageMessage` ([apps/x/apps/renderer/src/lib/chat-conversation.ts:95-96]()).

- **User and Assistant Messages**: Rendered using `Message` and `MessageResponse` components ([apps/x/apps/renderer/src/components/ai-elements/message.tsx]()). Streaming assistant messages use `useSmoothedText` ([apps/x/apps/renderer/src/hooks/useSmoothedText.ts]()) for a smoother reveal.
- **Tool Cards**: `ToolCall` items ([apps/x/apps/renderer/src/lib/chat-conversation.ts:41-54]()) are rendered as interactive cards using the `Tool` component ([apps/x/apps/renderer/src/components/ai-elements/tool.tsx]()). These cards can display tool input, output, and status. Specific tool types like `WebSearchResult` ([apps/x/apps/renderer/src/components/ai-elements/web-search-result.tsx]()), `AppActionCard` ([apps/x/apps/renderer/src/components/ai-elements/app-action-card.tsx]()), and `ComposioConnectCard` ([apps/x/apps/renderer/src/components/ai-elements/composio-connect-card.tsx]()) have specialized renderings.
- **Permission and Ask-Human Requests**: `PermissionRequest` ([apps/x/apps/renderer/src/components/ai-elements/permission-request.tsx]()) and `AskHumanRequest` ([apps/x/apps/renderer/src/components/ai-elements/ask-human-request.tsx]()) cards are rendered when the agent requires user input or approval.
- **Code Mode**: `CodingRunBlock` ([apps/x/apps/renderer/src/components/coding-run.tsx]()) is used to render code agent runs, including terminal output and permission asks specific to code execution.
- **Sub-Agent Blocks**: `SubAgentBlock` ([apps/x/apps/renderer/src/components/sub-agent-block.tsx]()) renders nested child turns for sub-agents.

The `ConversationItem` union type defines the various types of messages and events that can appear in the chat transcript.
```typescript
export type ConversationItem = ChatMessage | ToolCall | ErrorMessage | ReasoningMessage | TurnUsageMessage
```
[apps/x/apps/renderer/src/lib/chat-conversation.ts:95]()

Sources: [apps/x/apps/renderer/src/components/turn-conversation.tsx:109-132](), [apps/x/apps/renderer/src/lib/chat-conversation.ts:95-96](), [apps/x/apps/renderer/src/components/ai-elements/message.tsx:1-10](), [apps/x/apps/renderer/src/hooks/useSmoothedText.ts:1-10](), [apps/x/apps/renderer/src/lib/chat-conversation.ts:41-54](), [apps/x/apps/renderer/src/components/ai-elements/tool.tsx:1-10](), [apps/x/apps/renderer/src/components/ai-elements/web-search-result.tsx:1-10](), [apps/x/apps/renderer/src/components/ai-elements/app-action-card.tsx:1-10](), [apps/x/apps/renderer/src/components/ai-elements/composio-connect-card.tsx:1-10](), [apps/x/apps/renderer/src/components/ai-elements/permission-request.tsx:1-10](), [apps/x/apps/renderer/src/components/ai-elements/ask-human-request.tsx:1-10](), [apps/x/apps/renderer/src/components/coding-run.tsx:1-10](), [apps/x/apps/renderer/src/components/sub-agent-block.tsx:1-10]()

### Chat Session Store and Hooks

The `SessionChatStore` ([apps/x/apps/renderer/src/lib/session-chat/store.ts]()) manages the state of a single chat session. It is responsible for:
- **Loading Session Data**: Fetches initial session and turn data from the `SessionsClient` ([apps/x/apps/renderer/src/lib/session-chat/client.ts]()).
- **Processing Turn Events**: Subscribes to `TurnBusEvent`s ([@x/shared/src/turns.js]()) and `SessionBusEvent`s ([@x/shared/src/sessions.js]()) to update the conversation state.
- **Coalescing Updates**: Uses a scheduler (`defaultScheduleEmit` [apps/x/apps/renderer/src/lib/session-chat/store.ts:63-84]()) to batch UI updates, preventing visual glitches during rapid event streams.
- **Managing Queued Messages**: Stores messages that are waiting to be sent to the agent.
- **Exposing Snapshot**: Provides a `SessionChatSnapshot` ([apps/x/apps/renderer/src/lib/session-chat/store.ts:28-38]()) for React components to subscribe to.

The `useSessionChat` hook ([apps/x/apps/renderer/src/hooks/useSessionChat.ts]()) provides a React-friendly interface to the `SessionChatStore`, allowing components to react to changes in the chat session state.

Title: Session Chat Store Data Flow
```mermaid
graph TD
    UserAction[User Input/Action] --> ChatInputWithMentions
    ChatInputWithMentions -->|sendMessage/respondToPermission| SessionsClient[SessionsClient<br/>apps/x/apps/renderer/src/lib/session-chat/client.ts]
    SessionsClient --> MainProcess[Main Process IPC]
    MainProcess --> TurnRuntime[TurnRuntime<br/>@x/core]

    TurnRuntime -->|TurnBusEvent| TurnFeed[Turn Feed]
    TurnRuntime -->|SessionBusEvent| SessionFeed[Session Feed]

    TurnFeed --> SessionChatStore[SessionChatStore<br/>apps/x/apps/renderer/src/lib/session-chat/store.ts]
    SessionFeed --> SessionChatStore

    SessionChatStore -->|Updates state| SessionChatSnapshot[SessionChatSnapshot]
    SessionChatStore -->|Coalesced emit| ReactListeners[React Listeners]

    ReactListeners --> useSessionChat[useSessionChat Hook<br/>apps/x/apps/renderer/src/hooks/useSessionChat.ts]
    useSessionChat --> ChatSessionPane[ChatSessionPane<br/>apps/x/apps/renderer/src/components/chat-session.tsx]
    ChatSessionPane --> TurnConversation[TurnConversation<br/>apps/x/apps/renderer/src/components/turn-conversation.tsx]
    TurnConversation --> ConversationItems[Rendered Conversation Items]
```

Sources: [apps/x/apps/renderer/src/lib/session-chat/store.ts:90-90](), [apps/x/apps/renderer/src/lib/session-chat/client.ts:1-10](), [apps/x/apps/renderer/src/lib/session-chat/store.ts:63-84](), [apps/x/apps/renderer/src/lib/session-chat/store.ts:28-38](), [apps/x/apps/renderer/src/hooks/useSessionChat.ts:1-10]()

---

## Skills and Specialized Capabilities

The Copilot uses a **Skill System** to load specialized instructions on-demand. This keeps the base prompt concise while allowing deep expertise in specific domains.

### Available Skills

| Skill ID | Purpose | Source File |
|----------|---------|-------------|
| `draft-emails` | Drafting responses using context from synced Gmail data. | [apps/x/packages/core/src/application/assistant/skills/index.ts:52-56]() |
| `meeting-prep` | Gathering context about attendees and creating briefs. | [apps/x/packages/core/src/application/assistant/skills/index.ts:58-62]() |
| `create-presentations` | Generating slide decks using the PPTX editor integration. | [apps/x/packages/core/src/application/assistant/skills/index.ts:40-44]() |
| `doc-collab` | Creating, editing, and refining notes in the knowledge base. | [apps/x/packages/core/src/application/assistant/skills/index.ts:46-50]() |
| `app-navigation` | Controlling the UI (opening notes, switching views). | [apps/x/packages/core/src/application/assistant/skills/index.ts:94-98]() |
| `code-with-agents` | Invoking the Code Mode for autonomous software engineering. | [apps/x/packages/core/src/application/assistant/skills/index.ts:100-104]() |

### Mini Apps Framework

Copilot can interact with the **Mini Apps** framework ([apps/x/packages/core/src/apps/server.ts]()). Apps are served from `apps.localhost` and can be discovered via the `CatalogTab` ([apps/x/apps/renderer/src/components/apps/catalog.tsx]()).

- **Installation**: Requires explicit D18 capability disclosure ([apps/x/apps/renderer/src/components/apps/catalog.tsx:27-35]()).
- **Background Agents**: Apps can bundle background agents that run on a schedule to keep data fresh ([apps/x/apps/renderer/src/components/apps/app-detail.tsx:12-18]()).
- **Interaction**: Copilot can open app frames and pass data context to them.

Sources: [apps/x/apps/renderer/src/components/apps/catalog.tsx:27-77](), [apps/x/packages/core/src/apps/server.ts:19-26]()

---

## Builtin Tools and Context Usage

The Copilot has access to `BuiltinTools` ([apps/x/packages/core/src/application/lib/builtin-tools.ts]()) that bridge natural language to the local file system and knowledge graph.

### Workspace & Knowledge Graph Tools

| Tool Name | Function | Code Pointer |
|-----------|----------|--------------|
| `file-exists` | Checks if a file or directory exists in the workspace. | [apps/x/packages/core/src/application/lib/builtin-tools.ts:136-150]() |
| `file-stat` | Gets metadata (size, mtime) for a specific path. | [apps/x/packages/core/src/application/lib/builtin-tools.ts:152-157]() |
| `loadSkill` | Dynamically injects skill-specific system instructions. | [apps/x/packages/core/src/application/lib/builtin-tools.ts:98-120]() |
| `web-search` | Performs external searches using configured providers (Exa/Tavily). | [apps/x/apps/renderer/src/lib/chat-conversation.ts:195-214]() |

The `FilePathCard` component ([apps/x/apps/renderer/src/components/ai-elements/file-path-card.tsx]()) is used to render interactive cards for files mentioned or created by the agent. It determines how to open a file (in-app viewer or OS default) based on its type and whether it's within the workspace.
The `workspaceRelPath` function ([apps/x/apps/renderer/src/components/ai-elements/file-path-card.tsx:60-71]()) converts an absolute file path to a workspace-relative path, enabling in-app viewing for supported file types.

Sources: [apps/x/packages/core/src/application/lib/builtin-tools.ts:136-150](), [apps/x/packages/core/src/application/lib/builtin-tools.ts:152-157](), [apps/x/packages/core/src/application/lib/builtin-tools.ts:98-120](), [apps/x/apps/renderer/src/lib/chat-conversation.ts:195-214](), [apps/x/apps/renderer/src/components/ai-elements/file-path-card.tsx:1-10](), [apps/x/apps/renderer/src/components/ai-elements/file-path-card.tsx:60-71]()

### Context Awareness

The Copilot automatically incorporates context from the knowledge graph. The `workspace-context.ts` logic determines which files are relevant to the current conversation based on @mentions and search results.

---

## Permissions and Human-in-the-Loop

Sensitive operations require user approval. The `TurnRuntime` handles these via an event-driven flow:

1. **Permission Request**: When a tool requires authorization, a `ToolPermissionRequestEvent` is emitted ([apps/x/shared/src/runs.js]()).
2. **UI Display**: The `TurnConversation` component renders a `PermissionRequest` card ([apps/x/apps/renderer/src/components/ai-elements/permission-request.tsx]()). The `ChatTabViewState` stores `allPermissionRequests` and `permissionResponses` ([apps/x/apps/renderer/src/lib/chat-conversation.ts:108-109]()).
3. **Ask Human**: For ambiguous tasks, the agent can use `AskHumanRequestEvent` ([apps/x/shared/src/runs.js]()) to prompt the user for clarification or specific data. The `AskHumanRequest` component ([apps/x/apps/renderer/src/components/ai-elements/ask-human-request.tsx]()) renders this.

The `ChatSessionPane` handles the `onPermissionResponse` and `onAskHumanResponse` callbacks to send user decisions back to the agent.
```typescript
export interface ChatSessionPaneProps {
  // ... other props ...
  onPermissionResponse?: (toolCallId: string, subflow: string[], response: 'approve' | 'deny') => void | Promise<void>
  onAskHumanResponse?: (toolCallId: string, subflow: string[], response: string) => void | Promise<void>
  // ... other props ...
}
```
[apps/x/apps/renderer/src/components/chat-session.tsx:65-68]()

Sources: [apps/x/shared/src/runs.js:1-10](), [apps/x/apps/renderer/src/components/ai-elements/permission-request.tsx:1-10](), [apps/x/apps/renderer/src/lib/chat-conversation.ts:108-109](), [apps/x/apps/renderer/src/components/ai-elements/ask-human-request.tsx:1-10](), [apps/x/apps/renderer/src/components/chat-session.tsx:65-68]()

---

## Technical Data Flow: Natural Language to Tool Execution

This diagram illustrates how a natural language request is transformed into a concrete tool call within the `TurnRuntime`.

Title: NL to Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserMsg["User: 'Draft an email to Monica'"]
        Mentions["@Monica (FileMention)"]
    end

    subgraph "Agent Runtime Logic"
        Instructions["CopilotInstructions<br/>packages/core/src/runtime/assembly/copilot/instructions.ts"]
        Skill["draft-emails skill content"]
        LLM["LanguageModel.streamText"]
    end

    subgraph "Code Entity Space"
        ToolCall["ToolCall: loadSkill"]
        ToolExec["BuiltinTools['loadSkill'].execute()<br/>packages/core/src/application/lib/builtin-tools.ts"]
        FileOp["window.ipc.invoke('workspace:readFile')<br/>apps/x/apps/server/src/channels.ts"]
    end

    UserMsg --> LLM
    Mentions --> LLM
    Instructions --> LLM
    LLM -->|Generates| ToolCall
    ToolCall --> ToolExec
    ToolExec -->|Resolves skill| FileOp
    FileOp -->|Returns instructions| Skill
    Skill --> LLM
```

Sources: [apps/x/packages/core/src/application/lib/builtin-tools.ts:98-120](), [apps/x/apps/renderer/src/components/chat-sidebar.tsx:80-82](), [apps/x/apps/renderer/src/lib/session-chat/turn-view.ts:182-184](), [apps/x/apps/server/src/channels.ts:1-10]()

---

## Voice and Call Engine

The Copilot supports real-time voice interaction via the `useVoiceMode` hook and `CallPreset` configurations.

Title: Voice Data Flow
```mermaid
graph TD
    subgraph "Input Path"
        Mic["Microphone Input"]
        STT["Speech-to-Text (Deepgram)"]
        ChatInput["ChatInputWithMentions<br/>apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx"]
    end

    subgraph "Output Path"
        Model["Assistant Text Output"]
        VoiceTags["<voice> tags parsing<br/>apps/x/apps/renderer/src/lib/session-chat/turn-view.ts"]
        TTS["Text-to-Speech (ElevenLabs)"]
        Audio["Speaker Output"]
    end

    Mic --> STT
    STT --> ChatInput
    ChatInput -->|Submit| Model
    Model --> VoiceTags
    VoiceTags -->|Segments| TTS
    TTS --> Audio
```

Sources: [apps/x/apps/renderer/src/lib/session-chat/turn-view.ts:67-86](), [apps/x/apps/renderer/src/components/chat-sidebar.tsx:118-131](), [apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx:202-207]()

---

# Page: Editors and Viewers

# Editors and Viewers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/main/src/spaces/link-preview.ts](apps/x/apps/main/src/spaces/link-preview.ts)
- [apps/x/apps/renderer/package.json](apps/x/apps/renderer/package.json)
- [apps/x/apps/renderer/src/components/ai-elements/markdown-code-override.tsx](apps/x/apps/renderer/src/components/ai-elements/markdown-code-override.tsx)
- [apps/x/apps/renderer/src/components/bases-view.tsx](apps/x/apps/renderer/src/components/bases-view.tsx)
- [apps/x/apps/renderer/src/components/chart-renderer.test.ts](apps/x/apps/renderer/src/components/chart-renderer.test.ts)
- [apps/x/apps/renderer/src/components/chart-renderer.tsx](apps/x/apps/renderer/src/components/chart-renderer.tsx)
- [apps/x/apps/renderer/src/components/editor-toolbar.tsx](apps/x/apps/renderer/src/components/editor-toolbar.tsx)
- [apps/x/apps/renderer/src/components/frontmatter-properties.tsx](apps/x/apps/renderer/src/components/frontmatter-properties.tsx)
- [apps/x/apps/renderer/src/components/html-file-viewer.tsx](apps/x/apps/renderer/src/components/html-file-viewer.tsx)
- [apps/x/apps/renderer/src/components/image-lightbox.tsx](apps/x/apps/renderer/src/components/image-lightbox.tsx)
- [apps/x/apps/renderer/src/components/markdown-editor.tsx](apps/x/apps/renderer/src/components/markdown-editor.tsx)
- [apps/x/apps/renderer/src/components/mermaid-renderer.tsx](apps/x/apps/renderer/src/components/mermaid-renderer.tsx)
- [apps/x/apps/renderer/src/components/pptx-editor.tsx](apps/x/apps/renderer/src/components/pptx-editor.tsx)
- [apps/x/apps/renderer/src/components/pptx/canvas.test.tsx](apps/x/apps/renderer/src/components/pptx/canvas.test.tsx)
- [apps/x/apps/renderer/src/components/pptx/canvas.tsx](apps/x/apps/renderer/src/components/pptx/canvas.tsx)
- [apps/x/apps/renderer/src/components/pptx/edit-model.test.ts](apps/x/apps/renderer/src/components/pptx/edit-model.test.ts)
- [apps/x/apps/renderer/src/components/pptx/edit-model.ts](apps/x/apps/renderer/src/components/pptx/edit-model.ts)
- [apps/x/apps/renderer/src/components/pptx/presentation.tsx](apps/x/apps/renderer/src/components/pptx/presentation.tsx)
- [apps/x/apps/renderer/src/components/pptx/text-dom.ts](apps/x/apps/renderer/src/components/pptx/text-dom.ts)
- [apps/x/apps/renderer/src/components/pptx/text-overlay.tsx](apps/x/apps/renderer/src/components/pptx/text-overlay.tsx)
- [apps/x/apps/renderer/src/components/pptx/toolbar.test.tsx](apps/x/apps/renderer/src/components/pptx/toolbar.test.tsx)
- [apps/x/apps/renderer/src/components/pptx/toolbar.tsx](apps/x/apps/renderer/src/components/pptx/toolbar.tsx)
- [apps/x/apps/renderer/src/components/spaces/link-preview-card.tsx](apps/x/apps/renderer/src/components/spaces/link-preview-card.tsx)
- [apps/x/apps/renderer/src/components/tool-connections-card.tsx](apps/x/apps/renderer/src/components/tool-connections-card.tsx)
- [apps/x/apps/renderer/src/extensions/calendar-block.tsx](apps/x/apps/renderer/src/extensions/calendar-block.tsx)
- [apps/x/apps/renderer/src/extensions/chart-block.tsx](apps/x/apps/renderer/src/extensions/chart-block.tsx)
- [apps/x/apps/renderer/src/extensions/email-block.tsx](apps/x/apps/renderer/src/extensions/email-block.tsx)
- [apps/x/apps/renderer/src/extensions/mermaid-block.tsx](apps/x/apps/renderer/src/extensions/mermaid-block.tsx)
- [apps/x/apps/renderer/src/extensions/wiki-link.ts](apps/x/apps/renderer/src/extensions/wiki-link.ts)
- [apps/x/apps/renderer/src/lib/frontmatter.ts](apps/x/apps/renderer/src/lib/frontmatter.ts)
- [apps/x/apps/renderer/src/styles/editor.css](apps/x/apps/renderer/src/styles/editor.css)
- [apps/x/packages/core/src/runtime/assembly/skills/charts/skill.ts](apps/x/packages/core/src/runtime/assembly/skills/charts/skill.ts)
- [apps/x/packages/core/src/runtime/assembly/skills/doc-collab/skill.ts](apps/x/packages/core/src/runtime/assembly/skills/doc-collab/skill.ts)
- [apps/x/packages/shared/src/blocks.ts](apps/x/packages/shared/src/blocks.ts)

</details>



The Markdown Editor is the primary text editing component in the Desktop Application (Rowboat X), providing a rich WYSIWYG editing experience for knowledge graph markdown files. It is built on Tiptap (a ProseMirror wrapper) with custom extensions for wiki-link navigation, complex data blocks (emails, calendars, transcripts), and image uploads.

---

## Component Architecture

The `MarkdownEditor` component is rendered within the main `App` component when a markdown file is selected. The editor handles rich text interaction, while the parent `App` manages file lifecycle operations like debounced saving and auto-rename logic.

**Markdown Editor Integration Flow**

```mermaid
graph TB
    App["App Component"]
    MarkdownEditor["MarkdownEditor<br/>markdown-editor.tsx"]
    EditorToolbar["EditorToolbar<br/>editor-toolbar.tsx"]
    TiptapEditor["Tiptap Editor Instance<br/>useEditor hook"]
    
    App -->|"content, onChange"| MarkdownEditor
    MarkdownEditor -->|"editor prop"| EditorToolbar
    MarkdownEditor -->|"configures extensions"| TiptapEditor
    
    TiptapEditor -->|"onUpdate callback"| MarkdownEditor
    MarkdownEditor -->|"onChange(markdown)"| App
    App -->|"debounced auto-save"| FileSystem["workspace:writeFile IPC"]
    
    subgraph "Extensions & Blocks"
        WikiLink["WikiLink Extension<br/>wiki-link.ts"]
        CustomBlocks["Data Blocks<br/>Email, Calendar, Chart, Table"]
        ImageUpload["ImageUpload<br/>image-upload.tsx"]
    end
    
    CustomBlocks --> TiptapEditor
    WikiLink --> TiptapEditor
    ImageUpload --> TiptapEditor
```

Sources:
- [apps/x/apps/renderer/src/components/markdown-editor.tsx:1-26]()
- [apps/x/apps/renderer/src/components/editor-toolbar.tsx:63-70]()

---

## Core Components

### MarkdownEditor Component

The `MarkdownEditor` wraps the Tiptap instance and provides the UI structure, including the toolbar and the scrollable editing area. It handles the serialization between the Tiptap JSON document and the markdown string stored on disk.

| Prop | Type | Description |
|------|------|-------------|
| `content` | `string` | Markdown content to display/edit |
| `onChange` | `(markdown: string) => void` | Callback when content changes |
| `wikiLinks` | `WikiLinkConfig` | Files available for `[[path]]` autocomplete |
| `onImageUpload` | `(file: File) => Promise<void>` | Handler for uploading images to the workspace |

Sources:
- [apps/x/apps/renderer/src/components/markdown-editor.tsx:1-25]()

### EditorToolbar Component

The `EditorToolbar` provides formatting controls. It includes standard text styles (Bold, Italic) and specialized block inserters for Rowboat's custom data types.

| Category | Actions |
|----------|---------|
| **Text** | Bold, Italic, Strikethrough, Inline Code |
| **Structure** | H1, H2, H3, Bullet List, Ordered List, Task List |
| **Insert** | Link, Image, Horizontal Rule |
| **Export** | Markdown, PDF, DOCX |

Sources:
- [apps/x/apps/renderer/src/components/editor-toolbar.tsx:139-346]()

---

## Custom Data Blocks

Rowboat extends the editor with specialized React-rendered blocks that represent structured data within markdown. These are typically stored as JSON inside code blocks (e.g., ` ```email `).

### Email Block
Renders a Gmail-style card for email threads. It supports expanding the message body, viewing past summaries, and drafting replies directly in the editor.
- **Data Schema**: `EmailBlockSchema` in [apps/x/packages/shared/src/blocks.ts:96-108]().
- **Functionality**: Includes a "Draft with Rowboat" feature that dispatches a `email-block:draft-with-assistant` event. This event is handled by setting `window.__pendingEmailDraft` and dispatching a custom event [apps/x/apps/renderer/src/extensions/email-block.tsx:96-98]().

### Calendar Block
Renders interactive event cards from synced calendars.
- **Data Schema**: `CalendarBlockSchema` in [apps/x/packages/shared/src/blocks.ts:88-94]().
- **Functionality**: Supports "Join meeting & take notes" which sets `window.__pendingCalendarEvent` for use by the assistant.

### Interactive Blocks (Charts & Mermaid)
The editor includes specialized extensions for visual data:
- **ChartBlockExtension**: Renders bar, line, and pie charts using `recharts` based on JSON data in a ` ```chart ` block. The schema is `ChartBlockSchema` [apps/x/packages/shared/src/blocks.ts:44-53](). The rendering is handled by `ChartRenderer` [apps/x/apps/renderer/src/components/chart-renderer.tsx]().
- **MermaidBlockExtension**: Renders diagrams using the `mermaid` library. The rendering is handled by `MermaidRenderer` [apps/x/apps/renderer/src/components/mermaid-renderer.tsx]().

### Data Block Association

```mermaid
classDiagram
    class MarkdownFile {
        +String content
    }
    class CodeBlock {
        +String type
        +JSON data
    }
    class EmailBlockView {
        +config: EmailBlockSchema
        +draftWithAssistant()
    }
    class CalendarBlockView {
        +config: CalendarBlockSchema
        +onJoinAndNotes()
    }
    class ChartBlockView {
        +config: ChartBlockSchema
    }
    class MermaidBlockView {
        +config: MermaidBlockSchema
    }
    
    MarkdownFile *-- CodeBlock : contains
    CodeBlock <|-- EmailBlock : type="email"
    CodeBlock <|-- ChartBlock : type="chart"
    CodeBlock <|-- CalendarBlock : type="calendar"
    CodeBlock <|-- MermaidBlock : type="mermaid"
    EmailBlock ..> EmailBlockView : renders via
    ChartBlock ..> ChartBlockView : renders via
    CalendarBlock ..> CalendarBlockView : renders via
    MermaidBlock ..> MermaidBlockView : renders via
```

Sources:
- [apps/x/packages/shared/src/blocks.ts:44-53]()
- [apps/x/apps/renderer/src/components/markdown-editor.tsx:18-23]()
- [apps/x/apps/renderer/src/extensions/email-block.tsx:124-210]()
- [apps/x/apps/renderer/src/extensions/calendar-block.tsx:121-187]()
- [apps/x/packages/shared/src/blocks.ts:24-30]()
- [apps/x/apps/renderer/src/extensions/chart-block.tsx]()
- [apps/x/apps/renderer/src/components/chart-renderer.tsx]()
- [apps/x/apps/renderer/src/extensions/mermaid-block.tsx]()
- [apps/x/apps/renderer/src/components/mermaid-renderer.tsx]()

---

## Wiki-Link Syntax `[[path]]`

The editor supports Obsidian-style internal linking. Typing `[[` triggers an input rule defined in the `WikiLink` extension.

### Implementation
1. **Extension**: The `WikiLink` extension defines a custom node for text wrapped in `[[ ]]` [apps/x/apps/renderer/src/extensions/wiki-link.ts:4-5]().
2. **Input Rule**: A regex `\[\[([^[\]]+)\]\]$` captures the text and converts it into a `wikiLink` atom node [apps/x/apps/renderer/src/extensions/wiki-link.ts:134-152]().
3. **Link Rewriting**: When a file is renamed, the `rewriteWikiLinksForRenamedKnowledgeFile` function in the core package scans the workspace and updates all `[[old-path]]` references to `[[new-path]]`.

Sources:
- [apps/x/apps/renderer/src/extensions/wiki-link.ts:4-5]()
- [apps/x/apps/renderer/src/extensions/wiki-link.ts:134-152]()
- [apps/x/packages/core/src/runtime/assembly/skills/doc-collab/skill.ts]()

---

## Frontmatter Properties

Markdown files can include YAML frontmatter at the beginning, which defines metadata properties. These properties are displayed and editable in a dedicated panel within the editor.

The `FrontmatterProperties` component [apps/x/apps/renderer/src/components/frontmatter-properties.tsx]() is responsible for rendering and managing these properties. It uses `splitFrontmatter` and `extractAllFrontmatterValues` from [apps/x/apps/renderer/src/lib/frontmatter.ts]() to parse and manipulate the frontmatter.

Sources:
- [apps/x/apps/renderer/src/components/frontmatter-properties.tsx]()
- [apps/x/apps/renderer/src/lib/frontmatter.ts]()

---

## Bases and Tables

The `BasesView` component [apps/x/apps/renderer/src/components/bases-view.tsx]() provides a table-like interface for viewing and managing collections of markdown notes. It allows users to define custom columns based on frontmatter properties, sort, and filter notes.

### Key Concepts
- **`NoteEntry`**: Represents a markdown file with its path, name, folder, frontmatter fields, and modification time [apps/x/apps/renderer/src/components/bases-view.tsx:34-40]().
- **`BaseConfig`**: Defines the configuration for a base, including visible columns, column widths, sort order, and filters [apps/x/apps/renderer/src/components/bases-view.tsx:45-51]().
- **Column Management**: Supports built-in columns (`name`, `folder`, `mtimeMs`) and dynamic columns derived from frontmatter keys. Functions like `toTitleCase`, `getColumnValues`, and `getSortValue` handle column display and sorting logic [apps/x/apps/renderer/src/components/bases-view.tsx:82-88](), [apps/x/apps/renderer/src/components/bases-view.tsx:149-156](), [apps/x/apps/renderer/src/components/bases-view.tsx:159-171]().
- **Frontmatter Loading**: Frontmatter fields are loaded asynchronously in batches to avoid blocking the UI [apps/x/apps/renderer/src/components/bases-view.tsx:190-204]().

Sources:
- [apps/x/apps/renderer/src/components/bases-view.tsx:1-173]()

---

## Image Lightbox

The `ImageLightbox` component [apps/x/apps/renderer/src/components/image-lightbox.tsx]() provides a full-screen overlay for viewing images. It supports navigation between multiple images and displays image metadata.

Sources:
- [apps/x/apps/renderer/src/components/image-lightbox.tsx]()

---

## PPTX Editor

Rowboat includes a specialized `PptxEditor` for surgical editing of PowerPoint presentations. Unlike standard editors that rebuild the XML, Rowboat uses a string-splice strategy to preserve data the editor does not understand.

### Technical Implementation
- **Parser**: Uses `jszip` and `fast-xml-parser` to read DrawingML. It records a `NodePath` for every shape to facilitate byte-accurate write-backs [apps/x/apps/renderer/src/components/pptx-editor.tsx:32]().
- **Serialization**: The `writeDeck` function in `@x/shared/dist/pptx/serialize.js` applies edits as string splices on the raw XML. This prevents silent corruption of numeric character references or XML formatting [apps/x/apps/renderer/src/components/pptx-editor.tsx:37]().
- **Edit Model**: Edits are stored in an `EditSet` (a map of `ShapeKey` to `ShapeEdit`). The rendered deck is always a result of `applyEditSet(baseDeck, currentEdits)` [apps/x/apps/renderer/src/components/pptx/edit-model.ts:111](), [apps/x/apps/renderer/src/components/pptx/edit-model.ts:165]().
- **Text Editing**: The `TextEditOverlay` component [apps/x/apps/renderer/src/components/pptx/text-overlay.tsx]() provides a `contentEditable` surface for text shapes. It uses `displayRunStyle` and `paragraphMetrics` from [apps/x/apps/renderer/src/components/pptx/text-dom.ts]() to ensure consistent rendering between the canvas and the editor.
- **Toolbar**: The `EditorToolbar` for PPTX [apps/x/apps/renderer/src/components/pptx/toolbar.tsx]() provides controls for text formatting (bold, italic, underline, font, size, color), alignment, and slide management (add, duplicate, delete, reorder).

**PPTX Data Flow**

```mermaid
graph LR
    RawBytes["PPTX (Zip Bytes)"]
    Parser["parsePptx<br/>@x/shared/dist/pptx/parse.js"]
    SlideDeck["SlideDeck Model<br/>@x/shared/dist/pptx/types.js"]
    EditSet["EditSet<br/>pptx/edit-model.ts"]
    Serializer["writeDeck / updateSlideXml<br/>@x/shared/dist/pptx/serialize.js"]
    
    RawBytes --> Parser
    Parser --> SlideDeck
    SlideDeck -->|"Render"| Canvas["SlideCanvas.tsx"]
    EditSet -->|"Accumulate Edits"| Serializer
    SlideDeck --> Serializer
    Serializer -->|"Splice Bytes"| NewBytes["New PPTX Bytes"]
```

Sources:
- [apps/x/apps/renderer/src/components/pptx-editor.tsx:183-210]()
- [apps/x/apps/renderer/src/components/pptx-editor.tsx:37]()
- [apps/x/apps/renderer/src/components/pptx/edit-model.ts:4-20]()
- [apps/x/apps/renderer/src/components/pptx-editor.tsx:32]()
- [apps/x/apps/renderer/src/components/pptx/text-overlay.tsx]()
- [apps/x/apps/renderer/src/components/pptx/text-dom.ts]()
- [apps/x/apps/renderer/src/components/pptx/toolbar.tsx]()

---

## Document Viewers (Spreadsheet, DOCX, HTML)

Rowboat provides viewers for various document types, allowing users to preview content directly within the application.

- **Spreadsheet Viewer**: While not explicitly detailed in the provided snippets, the presence of `TableBlockExtension` in the markdown editor [apps/x/apps/renderer/src/components/markdown-editor.tsx:19]() and `TableKit` [apps/x/apps/renderer/src/components/markdown-editor.tsx:10]() suggests support for table-like data, which could extend to spreadsheet viewing.
- **DOCX Viewer**: The `@eigenpal/docx-editor-react` dependency in `apps/x/apps/renderer/package.json` [apps/x/apps/renderer/package.json:20]() indicates integration with a DOCX viewing/editing component.
- **HTML Viewer**: The `HtmlFileViewer` component [apps/x/apps/renderer/src/components/html-file-viewer.tsx]() is used to display HTML content. It sanitizes the HTML to prevent XSS attacks and handles local file references.

Sources:
- [apps/x/apps/renderer/src/components/markdown-editor.tsx:10]()
- [apps/x/apps/renderer/src/components/markdown-editor.tsx:19]()
- [apps/x/apps/renderer/package.json:20]()
- [apps/x/apps/renderer/src/components/html-file-viewer.tsx]()

---

## Formatting and Serialization

Standard Tiptap implementations often collapse multiple blank lines. Rowboat uses a marker strategy to preserve formatting:

- **Pre-process**: `preprocessMarkdown` converts sequences of 3+ newlines into paragraphs containing a Zero-Width Space (`\u200B`) [apps/x/apps/renderer/src/components/markdown-editor.tsx:32-46]().
- **Post-process**: On save, `postprocessMarkdown` removes these markers to keep the clean markdown file on disk [apps/x/apps/renderer/src/components/markdown-editor.tsx:50-59]().
- **Manual Serialization**: Functions like `nodeToText`, `serializeList`, and `blockToMarkdown` provide a custom path for converting the ProseMirror document tree back to markdown [apps/x/apps/renderer/src/components/markdown-editor.tsx:70-92](), [apps/x/apps/renderer/src/components/markdown-editor.tsx:95-127](), [apps/x/apps/renderer/src/components/markdown-editor.tsx:141-175]().

Sources:
- [apps/x/apps/renderer/src/components/markdown-editor.tsx:32-59]()
- [apps/x/apps/renderer/src/components/markdown-editor.tsx:70-92]()
- [apps/x/apps/renderer/src/components/markdown-editor.tsx:141-175]()

---

## Styling

The editor's visual appearance is defined in `editor.css`, mimicking a "Notion-like" clean typography.

| Feature | CSS Target | Key Styles |
|---------|------------|------------|
| **Base Typography** | `.ProseMirror` | `max-width: 720px`, `padding: 2rem 4rem`, `font-family: ui-sans-serif` [apps/x/apps/renderer/src/styles/editor.css:22-33]() |
| **Inline Code** | `.ProseMirror code` | `background: rgba(135, 131, 120, 0.15)`, `color: #eb5757` [apps/x/apps/renderer/src/styles/editor.css:142-149]() |
| **Task Lists** | `ul[data-type="taskList"]` | `display: flex`, `align-items: flex-start`, `gap: 0.5em` [apps/x/apps/renderer/src/styles/editor.css:227-231]() |
| **Tables** | `.ProseMirror table` | `border-collapse: collapse`, `font-size: 13px` [apps/x/apps/renderer/src/styles/editor.css:157-163]() |

Sources:
- [apps/x/apps/renderer/src/styles/editor.css:22-33]()
- [apps/x/apps/renderer/src/styles/editor.css:142-149]()
- [apps/x/apps/renderer/src/styles/editor.css:227-231]()
- [apps/x/apps/renderer/src/styles/editor.css:157-163]()

---

# Page: Email and Meetings Surfaces

# Email and Meetings Surfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/renderer/src/App.css](apps/x/apps/renderer/src/App.css)
- [apps/x/apps/renderer/src/components/bg-tasks-view.tsx](apps/x/apps/renderer/src/components/bg-tasks-view.tsx)
- [apps/x/apps/renderer/src/components/chat-message-attachments.tsx](apps/x/apps/renderer/src/components/chat-message-attachments.tsx)
- [apps/x/apps/renderer/src/components/dock-sidebar.tsx](apps/x/apps/renderer/src/components/dock-sidebar.tsx)
- [apps/x/apps/renderer/src/components/email-rail.test.tsx](apps/x/apps/renderer/src/components/email-rail.test.tsx)
- [apps/x/apps/renderer/src/components/email-rail.tsx](apps/x/apps/renderer/src/components/email-rail.tsx)
- [apps/x/apps/renderer/src/components/email-view.tsx](apps/x/apps/renderer/src/components/email-view.tsx)
- [apps/x/apps/renderer/src/components/knowledge-view.tsx](apps/x/apps/renderer/src/components/knowledge-view.tsx)
- [apps/x/apps/renderer/src/components/live-note-sidebar.tsx](apps/x/apps/renderer/src/components/live-note-sidebar.tsx)
- [apps/x/apps/renderer/src/components/live-notes-view.tsx](apps/x/apps/renderer/src/components/live-notes-view.tsx)
- [apps/x/apps/renderer/src/components/meetings-view.tsx](apps/x/apps/renderer/src/components/meetings-view.tsx)
- [apps/x/apps/renderer/src/components/search-dialog.tsx](apps/x/apps/renderer/src/components/search-dialog.tsx)
- [apps/x/apps/renderer/src/components/secondary-rail.test.tsx](apps/x/apps/renderer/src/components/secondary-rail.test.tsx)
- [apps/x/apps/renderer/src/components/secondary-rail.tsx](apps/x/apps/renderer/src/components/secondary-rail.tsx)
- [apps/x/apps/renderer/src/components/sidebar-content.tsx](apps/x/apps/renderer/src/components/sidebar-content.tsx)
- [apps/x/apps/renderer/src/components/spreadsheet-file-viewer.tsx](apps/x/apps/renderer/src/components/spreadsheet-file-viewer.tsx)
- [apps/x/apps/renderer/src/lib/email-labels.test.ts](apps/x/apps/renderer/src/lib/email-labels.test.ts)
- [apps/x/apps/renderer/src/lib/email-labels.ts](apps/x/apps/renderer/src/lib/email-labels.ts)
- [apps/x/apps/renderer/src/lib/email-quotes.test.ts](apps/x/apps/renderer/src/lib/email-quotes.test.ts)
- [apps/x/apps/renderer/src/lib/email-quotes.ts](apps/x/apps/renderer/src/lib/email-quotes.ts)
- [apps/x/apps/renderer/src/lib/email-reply-ready.test.ts](apps/x/apps/renderer/src/lib/email-reply-ready.test.ts)
- [apps/x/apps/renderer/src/lib/email-reply-ready.ts](apps/x/apps/renderer/src/lib/email-reply-ready.ts)
- [apps/x/apps/renderer/src/lib/run-to-conversation.ts](apps/x/apps/renderer/src/lib/run-to-conversation.ts)
- [apps/x/apps/renderer/src/lib/wiki-links.ts](apps/x/apps/renderer/src/lib/wiki-links.ts)
- [apps/x/packages/shared/src/message.ts](apps/x/packages/shared/src/message.ts)

</details>



This page details the implementation of Rowboat's built-in Gmail client and the meetings view. The Gmail client provides features such as thread management, composing emails, drafts, labels, quoting, and reply-ready heuristics. The meetings view integrates with calendar events, offers meeting preparation tools, and supports live notes.

## 2.6.1. Gmail Client

Rowboat integrates a full-featured Gmail client directly into the application, allowing users to manage their email without leaving the Rowboat environment. The client is designed to feel native and responsive, leveraging Rowboat's theming and UI components.

### Implementation Details

The Gmail client is primarily implemented in the renderer process, utilizing React components for its UI. The core component is `EmailView` [apps/x/apps/renderer/src/components/email-view.tsx:1-4026](), which orchestrates the display of email threads, the compose interface, and various email actions.

#### Data Flow

Email data is synchronized from Google's Gmail API through a background sync service (see 4.1. Sync Services). This data is then made available to the renderer process via IPC calls. The `EmailView` component fetches and displays this data, and user actions (e.g., sending an email, archiving a thread) trigger corresponding IPC calls to the main process, which then interacts with the Gmail API.

**Diagram: Gmail Client Data Flow**
```mermaid
graph TD
    UserAction[User Action in EmailView] --> IPC_RENDERER_MAIN[IPC (Renderer to Main)]
    IPC_RENDERER_MAIN --> MainProcess[Electron Main Process]
    MainProcess --> GmailAPI[Gmail API]
    GmailAPI --> SyncService[Background Sync Service]
    SyncService --> LocalStorage[Local Storage / Knowledge Graph]
    LocalStorage --> MainProcess
    MainProcess --> IPC_MAIN_RENDERER[IPC (Main to Renderer)]
    IPC_MAIN_RENDERER --> EmailView[EmailView Component]
    EmailView --> UIUpdate[UI Update]
```
Sources: [apps/x/apps/renderer/src/components/email-view.tsx:1-4026]()

#### Key Components and Functions

*   **`EmailView`** [apps/x/apps/renderer/src/components/email-view.tsx:1-4026](): The main React component for the Gmail client. It manages the state for selected threads, compose mode, and various filters.
*   **`EmailRail`** [apps/x/apps/renderer/src/components/email-rail.tsx:1-153](): A secondary rail component that displays email labels and categories, allowing users to filter their inbox. It uses the `SecondaryRail` component [apps/x/apps/renderer/src/components/secondary-rail.tsx:1-195]() for its structural layout and behavior (docking, collapsing, peeking).
*   **`formatInboxTime`** [apps/x/apps/renderer/src/components/email-view.tsx:37-54](): Formats timestamps for display in the inbox, showing relative times like "just now", "5m", "Yest", or "Mon".
*   **`extractName`** [apps/x/apps/renderer/src/components/email-view.tsx:70-75]() and **`extractAddress`** [apps/x/apps/renderer/src/components/email-view.tsx:78-81](): Utility functions for parsing sender information from email headers.
*   **`latestMessage`** [apps/x/apps/renderer/src/components/email-view.tsx:100-102](): Retrieves the most recent message within a `GmailThread` object.
*   **`dateBucketOf`** [apps/x/apps/renderer/src/components/email-view.tsx:117-131](): Categorizes email threads into time buckets like "Today", "Yesterday", "This week", and "Earlier" for display.
*   **`withDateDividers`** [apps/x/apps/renderer/src/components/email-view.tsx:133-151](): A higher-order function that inserts date dividers into a list of email threads based on their `dateBucketOf` categorization.
*   **`isAwaitingThem`** [apps/x/apps/renderer/src/components/email-view.tsx:159-166](): A heuristic to determine if a thread is "reply-ready" by checking if the user sent the latest message and there are other participants. This is part of the `replyReadyThreads` logic [apps/x/apps/renderer/src/lib/email-reply-ready.ts:1-24]().
*   **`prepareEmailHtml`** [apps/x/apps/renderer/src/lib/email-quotes.ts:1-200]() and **`stripQuotedReplyText`** [apps/x/apps/renderer/src/lib/email-quotes.ts:1-200](): Functions for handling email quoting, ensuring that quoted text is correctly formatted and can be stripped for cleaner replies.
*   **`BUILTIN_LABELS`** [apps/x/apps/renderer/src/lib/email-labels.ts:1-53](): Defines the standard Gmail labels and their properties, used for filtering and display.

#### Theming

The Gmail client uses CSS variables to integrate seamlessly with Rowboat's theming system. The `.gmail-shell` CSS class [apps/x/apps/renderer/src/App.css:88-119]() maps Gmail-specific UI elements to Rowboat's design tokens, ensuring a consistent look and feel across light and dark modes.

Sources:
- [apps/x/apps/renderer/src/components/email-view.tsx:1-4026]()
- [apps/x/apps/renderer/src/components/email-rail.tsx:1-153]()
- [apps/x/apps/renderer/src/components/secondary-rail.tsx:1-195]()
- [apps/x/apps/renderer/src/lib/email-quotes.ts:1-200]()
- [apps/x/apps/renderer/src/lib/email-labels.ts:1-53]()
- [apps/x/apps/renderer/src/lib/email-reply-ready.ts:1-24]()
- [apps/x/apps/renderer/src/App.css:88-119]()

## 2.6.2. Meetings View

The meetings view provides a centralized place for users to manage their calendar events, prepare for meetings, and take live notes.

### Implementation Details

The meetings view is implemented in the `MeetingsView` React component [apps/x/apps/renderer/src/components/meetings-view.tsx:1-1335](). It displays upcoming calendar events, allows users to initiate meeting preparation, and integrates with the live notes feature.

#### Data Flow

Calendar events are synchronized from Google Calendar through a background sync service (see 4.1. Sync Services). These events are then processed and displayed by the `MeetingsView` component. Meeting preparation involves agents that can generate notes based on event details and attendee information. Live notes are managed by the `LiveNoteSidebar` component [apps/x/apps/renderer/src/components/live-note-sidebar.tsx:1-940](), which interacts with the main process for saving and running live note agents.

**Diagram: Meetings View Data Flow**
```mermaid
graph TD
    CalendarAPI[Google Calendar API] --> SyncService[Background Sync Service]
    SyncService --> LocalStorage[Local Storage / Knowledge Graph]
    LocalStorage --> MeetingsView[MeetingsView Component]
    MeetingsView --> UIUpdate[UI Update]

    MeetingsView -- "Prepare Meeting" --> MeetingPrepAgent[Meeting Prep Agent]
    MeetingPrepAgent --> KnowledgeGraph[Knowledge Graph (Notes)]

    MeetingsView -- "Take Live Notes" --> LiveNoteSidebar[LiveNoteSidebar Component]
    LiveNoteSidebar --> LiveNoteAgent[Live Note Agent]
    LiveNoteAgent --> KnowledgeGraph
```
Sources:
- [apps/x/apps/renderer/src/components/meetings-view.tsx:1-1335]()
- [apps/x/apps/renderer/src/components/live-note-sidebar.tsx:1-940]()

#### Key Components and Functions

*   **`MeetingsView`** [apps/x/apps/renderer/src/components/meetings-view.tsx:1-1335](): The primary component for displaying and interacting with calendar events. It handles event filtering, display, and actions like joining conference calls or initiating meeting prep.
*   **`MEETINGS_ROOT`** [apps/x/apps/renderer/src/components/meetings-view.tsx:15]() and **`CALENDAR_DIR`** [apps/x/apps/renderer/src/components/meetings-view.tsx:16](): Constants defining the paths within the knowledge graph where meeting-related notes and calendar sync data are stored.
*   **`normalizeEvent`** [apps/x/apps/renderer/src/components/meetings-view.tsx:157-198](): Transforms raw calendar event data into a structured `UpcomingEvent` object, handling various date formats and extracting conference links.
*   **`extractConferenceLink`** [apps/x/apps/renderer/src/lib/calendar-event.ts:1-31](): A utility function to parse conference call links from event descriptions or dedicated fields.
*   **`triggerMeetingCapture`** [apps/x/apps/renderer/src/components/meetings-view.tsx:200-214](): Initiates the meeting capture process, setting `window.__pendingCalendarEvent` and dispatching a `calendar-block:join-meeting` event. This allows the system to automatically start transcription or note-taking for the meeting.
*   **`PrepResult`** [apps/x/apps/renderer/src/components/meetings-view.tsx:44-50](): A type definition for the result of meeting preparation, including details about attendees, organizations, and a generated prep note.
*   **`LiveNoteSidebar`** [apps/x/apps/renderer/src/components/live-note-sidebar.tsx:1-940](): A sidebar component that allows users to create and manage "live notes" associated with meetings or other ongoing tasks. It supports defining objectives, triggers (e.g., cron expressions [apps/x/apps/renderer/src/components/live-note-sidebar.tsx:25-40]()), and viewing agent runs.
*   **`LiveNoteSchema`** [apps/x/packages/shared/src/live-note.ts:1-120](): A Zod schema defining the structure of a live note, ensuring data integrity.
*   **`useLiveNoteAgentStatus`** [apps/x/apps/renderer/src/hooks/use-live-note-agent-status.ts:1-72](): A hook to monitor the status of live note agents, indicating whether they are running, idle, or have encountered errors.
*   **`stripKnowledgePrefix`** [apps/x/apps/renderer/src/lib/wiki-links.ts:5-6](): A utility function used to convert full knowledge graph paths to relative paths for display or storage.

Sources:
- [apps/x/apps/renderer/src/components/meetings-view.tsx:1-1335]()
- [apps/x/apps/renderer/src/components/live-note-sidebar.tsx:1-940]()
- [apps/x/apps/renderer/src/lib/calendar-event.ts:1-31]()
- [apps/x/packages/shared/src/live-note.ts:1-120]()
- [apps/x/apps/renderer/src/hooks/use-live-note-agent-status.ts:1-72]()
- [apps/x/apps/renderer/src/lib/wiki-links.ts:5-6]()

---

# Page: Quick Ask Companion, Voice and Video

# Quick Ask Companion, Voice and Video

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/VIDEO_MODE.md](apps/x/VIDEO_MODE.md)
- [apps/x/apps/main/src/ptt.ts](apps/x/apps/main/src/ptt.ts)
- [apps/x/apps/main/src/quick-ask.ts](apps/x/apps/main/src/quick-ask.ts)
- [apps/x/apps/main/src/tray.ts](apps/x/apps/main/src/tray.ts)
- [apps/x/apps/renderer/src/assets/tour/apps.mp3](apps/x/apps/renderer/src/assets/tour/apps.mp3)
- [apps/x/apps/renderer/src/components/billing-error-dialog.tsx](apps/x/apps/renderer/src/components/billing-error-dialog.tsx)
- [apps/x/apps/renderer/src/components/permission-dialog.tsx](apps/x/apps/renderer/src/components/permission-dialog.tsx)
- [apps/x/apps/renderer/src/components/product-tour.tsx](apps/x/apps/renderer/src/components/product-tour.tsx)
- [apps/x/apps/renderer/src/components/quick-ask-bar.tsx](apps/x/apps/renderer/src/components/quick-ask-bar.tsx)
- [apps/x/apps/renderer/src/components/talking-head.tsx](apps/x/apps/renderer/src/components/talking-head.tsx)
- [apps/x/apps/renderer/src/components/tour-vignettes.tsx](apps/x/apps/renderer/src/components/tour-vignettes.tsx)
- [apps/x/apps/renderer/src/components/video-call-view.tsx](apps/x/apps/renderer/src/components/video-call-view.tsx)
- [apps/x/apps/renderer/src/hooks/use-rowboat-config.test.tsx](apps/x/apps/renderer/src/hooks/use-rowboat-config.test.tsx)
- [apps/x/apps/renderer/src/hooks/use-rowboat-config.ts](apps/x/apps/renderer/src/hooks/use-rowboat-config.ts)
- [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts](apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts)
- [apps/x/apps/renderer/src/hooks/useRowboatAccount.ts](apps/x/apps/renderer/src/hooks/useRowboatAccount.ts)
- [apps/x/apps/renderer/src/hooks/useVideoMode.ts](apps/x/apps/renderer/src/hooks/useVideoMode.ts)
- [apps/x/apps/renderer/src/hooks/useVoiceMode.ts](apps/x/apps/renderer/src/hooks/useVoiceMode.ts)
- [apps/x/apps/renderer/src/hooks/useVoiceTTS.ts](apps/x/apps/renderer/src/hooks/useVoiceTTS.ts)
- [apps/x/apps/renderer/src/lib/tour-sounds.ts](apps/x/apps/renderer/src/lib/tour-sounds.ts)
- [apps/x/apps/renderer/src/main.tsx](apps/x/apps/renderer/src/main.tsx)
- [apps/x/packages/core/src/voice/voice.ts](apps/x/packages/core/src/voice/voice.ts)
- [apps/x/packages/shared/src/ptt-key.test.ts](apps/x/packages/shared/src/ptt-key.test.ts)
- [apps/x/packages/shared/src/ptt-key.ts](apps/x/packages/shared/src/ptt-key.ts)

</details>



This page details the implementation of Rowboat's Quick Ask companion window, its global shortcuts, push-to-talk functionality, voice mode integration with Deepgram and ElevenLabs, meeting transcription, the video call view, and the talking head avatar. The purpose is to provide a seamless, AI-powered interaction experience across the desktop environment.

## The Skipper Hover Companion Window

The Skipper is a single, always-on-top Electron `BrowserWindow` that serves as the primary interface for quick AI interactions. It is designed to be instantly summonable and provides a consistent user experience for voice and text-based queries.

The companion window is created once and then shown or hidden as needed to ensure instant summoning [apps/x/apps/main/src/quick-ask.ts:20-21](). It loads the renderer bundle with the `#quick-ask` hash route [apps/x/apps/main/src/quick-ask.ts:21-22](), which instructs `main.tsx` to render the `QuickAskBar` component [apps/x/apps/renderer/src/main.tsx:72-78]().

The `QuickAskBar` component [apps/x/apps/renderer/src/components/quick-ask-bar.tsx:166-168]() is responsible for rendering the UI of the Skipper. This includes a control strip, a text panel, and a composer. It can present in two main modes:
*   **Pinned**: A live voice session's floating surface, displaying the Skipper card or a mini call pill.
*   **Hidden**: No session is active, and the window is not visible.

The window's geometry is a transparent frame with the card bottom-anchored [apps/x/apps/main/src/quick-ask.ts:34-37](). This transparent area above the card allows popovers (like @-mentions or model pickers) to open upwards without being clipped.

### Global Shortcuts and Click-Through

The primary global shortcut for summoning the Skipper is `⌥⇧Space` (Option+Shift+Space) [apps/x/apps/main/src/quick-ask.ts:27-28](). This shortcut, along with the tray item, always triggers the "summon my companion" action. When activated, the main process relays the request to the app window, which then starts a voice session and pins the companion window [apps/x/apps/main/src/quick-ask.ts:28-30]().

The `quick-ask.ts` module in the main process manages the companion window's lifecycle and global shortcut registration.
The `quickAskShortcut` utility from `@x/shared` is used to normalize and manage the shortcut [apps/x/apps/main/src/quick-ask.ts:47-49]().

The reveal protocol ensures a smooth user experience:
1.  A `quick-ask:mode` push event is sent with a sequence number [apps/x/apps/main/src/quick-ask.ts:39-40]().
2.  The renderer acknowledges this event with `quickAsk:modeApplied` once the presentation is painted [apps/x/apps/main/src/quick-ask.ts:40-41]().
3.  The window is then revealed (opacity 0 → 1, focus) only after this acknowledgment, preventing half-built or stale layouts from being shown [apps/x/apps/main/src/quick-ask.ts:41-43]().

A watchdog timer (`summonWatchdogTimer`) is used to detect if a summon relay goes unanswered, potentially due to the app window being mid-reload or newly created [apps/x/apps/main/src/quick-ask.ts:95-102](). If unanswered, it retries the summon once [apps/x/apps/main/src/quick-ask.ts:131-133]().

#### Companion Window State Management

The `CompanionMode` type defines the possible states of the companion window: `hidden` or `pinned` [apps/x/apps/main/src/quick-ask.ts:53](). The `setMode` function updates this state and logs the transition [apps/x/apps/main/src/quick-ask.ts:77-84]().

The `QuickAskBar` component uses `useWindowTheme` to resolve the theme setting, as it does not inherit the app's `ThemeProvider` [apps/x/apps/renderer/src/components/quick-ask-bar.tsx:166-168]().

```mermaid
graph TD
    A[User presses ⌥⇧Space] --> B{Global Shortcut Handler};
    B --> C[main process: quick-ask.ts];
    C -- "relaySummon()" --> D[app window];
    D -- "quick-ask:tuck" --> E[renderer process: App.tsx];
    E -- "quickAsk:tuckAck" --> C;
    C -- "quick-ask:mode" --> F[renderer process: QuickAskBar];
    F -- "quickAsk:modeApplied" --> C;
    C -- "Show/Focus Window" --> G[Quick Ask Window];
    G -- "Renders QuickAskBar" --> H[User Interaction];

    subgraph Quick Ask Window
        F
    end

    subgraph Main Process
        C
        B
    end

    subgraph Renderer Process
        D
        E
    end
```
**Diagram: Quick Ask Companion Summoning Flow**

Sources:
- [apps/x/apps/main/src/quick-ask.ts:20-22]()
- [apps/x/apps/main/src/quick-ask.ts:27-30]()
- [apps/x/apps/main/src/quick-ask.ts:34-37]()
- [apps/x/apps/main/src/quick-ask.ts:39-43]()
- [apps/x/apps/main/src/quick-ask.ts:47-49]()
- [apps/x/apps/main/src/quick-ask.ts:53]()
- [apps/x/apps/main/src/quick-ask.ts:77-84]()
- [apps/x/apps/main/src/quick-ask.ts:95-102]()
- [apps/x/apps/main/src/quick-ask.ts:131-133]()
- [apps/x/apps/renderer/src/components/quick-ask-bar.tsx:166-168]()
- [apps/x/apps/renderer/src/main.tsx:72-78]()

## Push-to-Talk (PTT)

Push-to-Talk (PTT) is a core interaction model for voice input. It allows users to hold a key to speak and release it to send, or tap it to toggle hands-free mode.

The PTT key is platform-dependent: right `⌘` on macOS and right `Ctrl` elsewhere [apps/x/apps/renderer/src/components/quick-ask-bar.tsx:67-68](). The `pttKey` utility from `@x/shared` determines the correct key code and label [apps/x/packages/shared/src/ptt-key.ts]().

The `QuickAskBar` displays status messages related to PTT:
*   "Hold right ⌘ to talk · tap to go hands-free" when idle.
*   "Listening — release to send" while capturing.
*   "Hands-free — tap ⌘ to send" while locked.
[apps/x/VIDEO_MODE.md:59-62]()

The `useVoiceMode` hook [apps/x/apps/renderer/src/hooks/useVoiceMode.ts]() manages the state of voice input, including PTT.
*   `pttCbRef` stores the callback function to be invoked with the captured utterance [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:60-62]().
*   `pausedRef` indicates whether mic audio is dropped (PTT gate closed) [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:64]().

When the mic is paused, a `KEEPALIVE_INTERVAL_MS` timer [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:23]() is used to send empty messages to the Deepgram WebSocket to prevent it from closing due to inactivity [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:439-444]().

Sources:
- [apps/x/apps/renderer/src/components/quick-ask-bar.tsx:67-68]()
- [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:23]()
- [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:60-62]()
- [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:64]()
- [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:439-444]()
- [apps/x/packages/shared/src/ptt-key.ts]()
- [apps/x/VIDEO_MODE.md:59-62]()

## Voice Mode with Deepgram/ElevenLabs

Rowboat integrates with Deepgram for speech-to-text (STT) and ElevenLabs for text-to-speech (TTS) to enable voice interactions.

### Speech-to-Text (Deepgram)

The `useVoiceMode` hook [apps/x/apps/renderer/src/hooks/useVoiceMode.ts]() handles the Deepgram integration for live transcription.
*   It manages the WebSocket connection to Deepgram [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:101-107]().
*   Audio is captured from the user's microphone via `MediaStream` and processed by an `AudioContext` and `ScriptProcessorNode` [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:45-47]().
*   The `DEEPGRAM_PARAMS` define the configuration for the Deepgram API, including model, encoding, sample rate, and interim results [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:11-22]().
*   Interim and final transcripts are received via WebSocket messages and updated in the UI [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:120-135]().
*   Authentication for Deepgram can be either via a signed-in Rowboat account (proxying through the Rowboat API) or a local Deepgram API key configured in `deepgram.json` [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:70-86](). The `refreshAuth` function handles this logic [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:67-87]().

### Text-to-Speech (ElevenLabs)

The `useVoiceTTS` hook [apps/x/apps/renderer/src/hooks/useVoiceTTS.ts]() manages the ElevenLabs integration for generating spoken responses.
*   It supports both full-body synthesis and streaming synthesis [apps/x/apps/renderer/src/hooks/useVoiceTTS.ts:133-158](). Streaming synthesis is preferred for live voice mode to reduce latency.
*   The `synthesizeSpeech` function [apps/x/packages/core/src/voice/voice.ts:84-104]() performs full-body synthesis, returning a base64-encoded audio string.
*   The `synthesizeSpeechStream` function [apps/x/packages/core/src/voice/voice.ts:111-143]() handles streaming synthesis, invoking a callback with audio chunks as they arrive.
*   Authentication for ElevenLabs also prioritizes a signed-in Rowboat account (proxying through the Rowboat API) or a local ElevenLabs API key configured in `elevenlabs.json` [apps/x/packages/core/src/voice/voice.ts:38-67](). The `resolveTtsEndpoint` function determines the correct endpoint and headers [apps/x/packages/core/src/voice/voice.ts:38-67]().
*   The `ttsRequestBody` function defines the payload for TTS requests, including the model ID and voice settings [apps/x/packages/core/src/voice/voice.ts:73-81](). The default model for streaming is `eleven_flash_v2_5` for low latency [apps/x/packages/core/src/voice/voice.ts:76]().
*   The `connectAnalyser` function [apps/x/apps/renderer/src/hooks/useVoiceTTS.ts:78-110]() routes audio playback through an `AnalyserNode` to allow consumers (like the `TalkingHead`) to read live output levels for lip-sync animation.

```mermaid
graph TD
    subgraph Renderer Process
        A[QuickAskBar / App.tsx] --> B{useVoiceMode Hook};
        B -- "Start Listening" --> C[Microphone Input];
        C -- "Audio Stream" --> D[AudioContext / ScriptProcessorNode];
        D -- "Audio Chunks" --> E{WebSocket to Deepgram};
        E -- "Interim/Final Transcripts" --> B;
        B -- "Update UI" --> A;

        F[Assistant Response] --> G{useVoiceTTS Hook};
        G -- "Text to Synthesize" --> H{IPC: voice:synthesize / voice:tts-chunk};
        H -- "Audio Chunks (Streaming)" --> I[MediaSource / HTMLAudioElement];
        I -- "Audio Playback" --> J[AnalyserNode];
        J -- "Audio Level" --> K[TalkingHead];
        K -- "Lip-sync Animation" --> A;
    end

    subgraph Main Process
        H -- "voice:synthesize" --> L[voice.ts: synthesizeSpeech];
        H -- "voice:tts-chunk" --> M[voice.ts: synthesizeSpeechStream];
        L -- "HTTP Request" --> N{ElevenLabs API / Rowboat Proxy};
        M -- "Streaming HTTP Request" --> N;
        N -- "Audio Data" --> L;
        N -- "Audio Chunks" --> M;

        E -- "WebSocket" --> O{Deepgram API / Rowboat Proxy};
        O -- "Transcripts" --> E;
    end

    subgraph Core Process
        L --> P[getVoiceConfig];
        M --> P;
        P --> Q[readJsonConfig: deepgram.json, elevenlabs.json];
        P --> R[isSignedIn / getAccessToken];
        P --> S[getRemoteConfig];
    end
```
**Diagram: Voice Mode Data Flow**

Sources:
- [apps/x/apps/renderer/src/hooks/useVoiceMode.ts]()
- [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:11-22]()
- [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:23]()
- [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:45-47]()
- [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:67-87]()
- [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:70-86]()
- [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:101-107]()
- [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:120-135]()
- [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:439-444]()
- [apps/x/apps/renderer/src/hooks/useVoiceTTS.ts]()
- [apps/x/apps/renderer/src/hooks/useVoiceTTS.ts:78-110]()
- [apps/x/apps/renderer/src/hooks/useVoiceTTS.ts:133-158]()
- [apps/x/packages/core/src/voice/voice.ts:38-67]()
- [apps/x/packages/core/src/voice/voice.ts:73-81]()
- [apps/x/packages/core/src/voice/voice.ts:76]()
- [apps/x/packages/core/src/voice/voice.ts:84-104]()
- [apps/x/packages/core/src/voice/voice.ts:111-143]()

## Meeting Transcription

The `useMeetingTranscription` hook [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts]() provides functionality for transcribing meetings.
*   It uses Deepgram for speech-to-text, similar to voice mode, but with specific parameters for meeting transcription, such as `multichannel` and `diarize` [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts:10-21]().
*   It captures both microphone audio and system audio (loopback) to transcribe all participants [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts:149-150]().
*   Silence detection is implemented to automatically stop transcription after a period of inactivity, with configurable thresholds and nudges to the user [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts:30-41]().
*   On macOS, a specific polling mechanism is used to detect the end of system audio capture due to `ScreenCaptureKit` quirks [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts:46-56]().
*   Transcribed meetings are formatted into Markdown with frontmatter, including metadata like title, date, and calendar event details [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts:101-144]().
*   The `MeetingDetectedPopup` component [apps/x/apps/renderer/src/main.tsx:9]() is shown when a meeting is detected, offering to start transcription.

The tray icon provides a visual indicator when recording is active, displaying an animated mini-waveform on macOS [apps/x/apps/main/src/tray.ts:98-99](). The `startWaveAnimation` and `stopWaveAnimation` functions manage this animation [apps/x/apps/main/src/tray.ts:138-154]().

Sources:
- [apps/x/apps/main/src/tray.ts:98-99]()
- [apps/x/apps/main/src/tray.ts:138-154]()
- [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts]()
- [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts:10-21]()
- [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts:30-41]()
- [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts:46-56]()
- [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts:101-144]()
- [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts:149-150]()
- [apps/x/apps/renderer/src/main.tsx:9]()

## Video Call View

Rowboat supports video calls, allowing the assistant to "see" the user via webcam and their screen via screen sharing.

The `VIDEO_MODE.md` document provides a deep dive into the call functionality.
*   Calls are initiated via a split-button in the composer (`chat-input-with-mentions.tsx`) [apps/x/VIDEO_MODE.md:12-13]().
*   There are four presets for starting a call: `voice`, `share`, `video`, and `practice` [apps/x/VIDEO_MODE.md:18-24]().
*   The `startHoverCall()` function is the entry point for all hover-based call initiations [apps/x/VIDEO_MODE.md:27-28]().
*   The `VideoCallView` component [apps/x/apps/renderer/src/components/video-call-view.tsx]() renders the full-screen call interface, featuring a two-tile layout for the user's webcam and the assistant's mascot [apps/x/apps/renderer/src/components/video-call-view.tsx:62-70]().
*   The `useVideoMode` hook [apps/x/apps/renderer/src/hooks/useVideoMode.ts]() manages the video capture pipeline. It runs one capture pipe per source (webcam, screen) [apps/x/apps/renderer/src/hooks/useVideoMode.ts:108-109]().
    *   Frames are captured at 1 fps (`CAPTURE_INTERVAL_MS`) [apps/x/apps/renderer/src/hooks/useVideoMode.ts:67]().
    *   Webcam frames are 512px wide, JPEG q0.65, with a maximum of 12 frames per message [apps/x/apps/renderer/src/hooks/useVideoMode.ts:76-77]().
    *   Screen frames are 1280px wide, JPEG q0.7, with a maximum of 4 frames per message [apps/x/apps/renderer/src/hooks/useVideoMode.ts:79-80]().
    *   Frames are stored in a ring buffer (`MAX_BUFFERED_FRAMES`) [apps/x/apps/renderer/src/hooks/useVideoMode.ts:73]().
    *   The `drainPipe` function [apps/x/apps/renderer/src/hooks/useVideoMode.ts:168-173]() collects frames since the last send, sampling them down to the maximum allowed.
*   `App.tsx`'s `handlePromptSubmit` attaches these captured frames to outgoing messages as `UserImagePart`s [apps/x/VIDEO_MODE.md:120-121]().
*   Screen sharing consent is handled with multiple indicators: a toast, a persistent badge, and macOS's recording indicator [apps/x/VIDEO_MODE.md:50-52]().
*   The `screenFrameLooksBlank` function [apps/x/apps/renderer/src/hooks/useVideoMode.ts:18-51]() performs an empirical check for screen recording permissions on macOS, detecting if frames are black due to permission issues.
*   Muting the microphone (`micMuted`) pauses both audio and frame capture [apps/x/VIDEO_MODE.md:70-75]().

The floating pill (the companion window in its pill layout) is repositioned top-right when a video call is active [apps/x/VIDEO_MODE.md:98-100](). Control bar actions in the popout round-trip via `video:popoutAction` to the main process and then to the app window [apps/x/VIDEO_MODE.md:101-103]().

Sources:
- [apps/x/apps/renderer/src/components/video-call-view.tsx]()
- [apps/x/apps/renderer/src/components/video-call-view.tsx:62-70]()
- [apps/x/apps/renderer/src/hooks/useVideoMode.ts]()
- [apps/x/apps/renderer/src/hooks/useVideoMode.ts:18-51]()
- [apps/x/apps/renderer/src/hooks/useVideoMode.ts:67]()
- [apps/x/apps/renderer/src/hooks/useVideoMode.ts:73]()
- [apps/x/apps/renderer/src/hooks/useVideoMode.ts:76-77]()
- [apps/x/apps/renderer/src/hooks/useVideoMode.ts:79-80]()
- [apps/x/apps/renderer/src/hooks/useVideoMode.ts:108-109]()
- [apps/x/apps/renderer/src/hooks/useVideoMode.ts:168-173]()
- [apps/x/VIDEO_MODE.md:12-13]()
- [apps/x/VIDEO_MODE.md:18-24]()
- [apps/x/VIDEO_MODE.md:27-28]()
- [apps/x/VIDEO_MODE.md:50-52]()
- [apps/x/VIDEO_MODE.md:70-75]()
- [apps/x/VIDEO_MODE.md:98-103]()

## The Talking Head

The `TalkingHead` component [apps/x/apps/renderer/src/components/talking-head.tsx]() provides a visual representation of the AI assistant, animating its mouth based on the assistant's speech.
*   It receives `ttsState` (idle, synthesizing, speaking) and `getLevel` (a function to get the current audio output level) as props [apps/x/apps/renderer/src/components/talking-head.tsx:1-2]().
*   The `useVoiceTTS` hook provides the audio level data by routing TTS playback through an `AnalyserNode` [apps/x/apps/renderer/src/hooks/useVoiceTTS.ts:78-110]().
*   The `TalkingHead` is used in the `QuickAskBar` [apps/x/apps/renderer/src/components/quick-ask-bar.tsx:48]() and the `VideoCallView` [apps/x/apps/renderer/src/components/video-call-view.tsx:66]().
*   During the product tour, the `TalkingHead` can wear different hats (`MascotHat`) and display vignettes (`TourVignetteKind`) to illustrate different features [apps/x/apps/renderer/src/components/product-tour.tsx:39-43](). Pre-recorded narration clips are used for some tour steps [apps/x/apps/renderer/src/components/product-tour.tsx:145-158]().

Sources:
- [apps/x/apps/renderer/src/components/product-tour.tsx:39-43]()
- [apps/x/apps/renderer/src/components/product-tour.tsx:145-158]()
- [apps/x/apps/renderer/src/components/quick-ask-bar.tsx:48]()
- [apps/x/apps/renderer/src/components/talking-head.tsx]()
- [apps/x/apps/renderer/src/components/talking-head.tsx:1-2]()
- [apps/x/apps/renderer/src/components/video-call-view.tsx:66]()
- [apps/x/apps/renderer/src/hooks/useVoiceTTS.ts:78-110]()

---

# Page: Tasks, Todos and Knowledge Views

# Tasks, Todos and Knowledge Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/renderer/src/components/bg-tasks-view.tsx](apps/x/apps/renderer/src/components/bg-tasks-view.tsx)
- [apps/x/apps/renderer/src/components/chat-message-attachments.tsx](apps/x/apps/renderer/src/components/chat-message-attachments.tsx)
- [apps/x/apps/renderer/src/components/dock-sidebar.tsx](apps/x/apps/renderer/src/components/dock-sidebar.tsx)
- [apps/x/apps/renderer/src/components/graph-view.tsx](apps/x/apps/renderer/src/components/graph-view.tsx)
- [apps/x/apps/renderer/src/components/knowledge-view.tsx](apps/x/apps/renderer/src/components/knowledge-view.tsx)
- [apps/x/apps/renderer/src/components/live-note-sidebar.tsx](apps/x/apps/renderer/src/components/live-note-sidebar.tsx)
- [apps/x/apps/renderer/src/components/live-notes-view.tsx](apps/x/apps/renderer/src/components/live-notes-view.tsx)
- [apps/x/apps/renderer/src/components/search-dialog.tsx](apps/x/apps/renderer/src/components/search-dialog.tsx)
- [apps/x/apps/renderer/src/components/spreadsheet-file-viewer.tsx](apps/x/apps/renderer/src/components/spreadsheet-file-viewer.tsx)
- [apps/x/apps/renderer/src/components/tab-bar.tsx](apps/x/apps/renderer/src/components/tab-bar.tsx)
- [apps/x/apps/renderer/src/components/todo-view.tsx](apps/x/apps/renderer/src/components/todo-view.tsx)
- [apps/x/apps/renderer/src/lib/run-to-conversation.ts](apps/x/apps/renderer/src/lib/run-to-conversation.ts)
- [apps/x/apps/renderer/src/lib/session-title.ts](apps/x/apps/renderer/src/lib/session-title.ts)
- [apps/x/apps/renderer/src/lib/tab-meta.test.ts](apps/x/apps/renderer/src/lib/tab-meta.test.ts)
- [apps/x/apps/renderer/src/lib/tab-meta.ts](apps/x/apps/renderer/src/lib/tab-meta.ts)
- [apps/x/apps/renderer/src/lib/wiki-links.ts](apps/x/apps/renderer/src/lib/wiki-links.ts)
- [apps/x/packages/core/src/todo/agent.ts](apps/x/packages/core/src/todo/agent.ts)
- [apps/x/packages/core/src/todo/conversation.ts](apps/x/packages/core/src/todo/conversation.ts)
- [apps/x/packages/core/src/todo/fileops.ts](apps/x/packages/core/src/todo/fileops.ts)
- [apps/x/packages/core/src/todo/planner-task.ts](apps/x/packages/core/src/todo/planner-task.ts)
- [apps/x/packages/core/src/todo/runner.ts](apps/x/packages/core/src/todo/runner.ts)
- [apps/x/packages/shared/src/message.ts](apps/x/packages/shared/src/message.ts)

</details>



This page details the implementation of several key user interface components within the Rowboat desktop application (Rowboat X) that facilitate task management, knowledge organization, and search. These include the background tasks view, the todo view and planner, the knowledge browser and graph view, the global search dialog, and the dock sidebar.

## Background Tasks View

The background tasks view provides a user interface to manage and monitor automated tasks executed by Rowboat agents. These tasks can be scheduled using cron expressions or triggered by events.

### Implementation Details

The `BgTasksView` component [apps/x/apps/renderer/src/components/bg-tasks-view.tsx:1-2075]() is responsible for rendering the list of background tasks, their status, and providing controls for managing them.

**Key Components:**
*   **`BackgroundTask` and `BackgroundTaskSummary`**: These types, defined in `@x/shared/dist/background-task.js` [apps/x/apps/renderer/src/components/bg-tasks-view.tsx:9](), represent the full task definition and a summarized version for display, respectively.
*   **`TriggersEditor`**: This component [apps/x/apps/renderer/src/components/bg-tasks-view.tsx:109-161]() allows users to define and edit the triggers for a background task, including cron expressions and event match criteria.
    *   `CRON_PHRASES` [apps/x/apps/renderer/src/components/bg-tasks-view.tsx:56-71]() provides human-readable descriptions for common cron expressions.
    *   `summarizeSchedule` [apps/x/apps/renderer/src/components/bg-tasks-view.tsx:78-89]() generates a concise summary of a task's schedule.
*   **`useBackgroundTaskAgentStatus`**: A custom hook [apps/x/apps/renderer/src/components/bg-tasks-view.tsx:38]() that provides real-time status updates for background tasks.
*   **`TurnConversation`**: Used to display the transcript of an agent's run for a background task [apps/x/apps/renderer/src/components/bg-tasks-view.tsx:45](). The transcript is fetched using `fetchAgentRunTranscript` [apps/x/apps/renderer/src/components/bg-tasks-view.tsx:43]() and `useAgentRunTranscript` [apps/x/apps/renderer/src/components/bg-tasks-view.tsx:44]().

### Data Flow

1.  The `BgTasksView` component fetches a list of `BackgroundTaskSummary` objects from the main process via IPC.
2.  For each task, its status is monitored using `useBackgroundTaskAgentStatus`.
3.  When a user selects a task, its full `BackgroundTask` definition is fetched.
4.  Users can edit task details, including the `objective`, `model`, and `triggers`. Changes are sent back to the main process via IPC for persistence.
5.  Task runs can be initiated manually or automatically based on triggers. The transcript of a run is displayed using `TurnConversation`.

### Background Task Management Diagram

```mermaid
graph TD
    User["User (BgTasksView)"]
    BgTasksView[("BgTasksView Component")]
    IPC["IPC (window.ipc)"]
    MainProcess["Electron Main Process"]
    BackgroundTaskService["Background Task Service"]
    AgentScheduler["Agent Scheduler"]
    AgentRunner["Agent Runner"]
    TaskDefinition["Task Definition (JSON)"]
    TaskStatus["Task Status (Real-time)"]
    TaskTranscript["Task Transcript (Run Log)"]

    User -- "View Tasks" --> BgTasksView
    BgTasksView -- "Invoke: bg-task:list" --> IPC
    IPC -- "bg-task:list" --> MainProcess
    MainProcess -- "Get Task Summaries" --> BackgroundTaskService
    BackgroundTaskService -- "Return Summaries" --> MainProcess
    MainProcess -- "Return Summaries" --> IPC
    IPC -- "Summaries" --> BgTasksView

    User -- "Edit Task" --> BgTasksView
    BgTasksView -- "Invoke: bg-task:get" --> IPC
    IPC -- "bg-task:get" --> MainProcess
    MainProcess -- "Get Task Details" --> BackgroundTaskService
    BackgroundTaskService -- "Return Details" --> MainProcess
    MainProcess -- "Return Details" --> IPC
    IPC -- "Task Details" --> BgTasksView

    BgTasksView -- "Invoke: bg-task:set" --> IPC
    IPC -- "bg-task:set (updated task)" --> MainProcess
    MainProcess -- "Save Task" --> BackgroundTaskService

    User -- "Run Task Manually" --> BgTasksView
    BgTasksView -- "Invoke: bg-task:run" --> IPC
    IPC -- "bg-task:run" --> MainProcess
    MainProcess -- "Schedule Run" --> AgentScheduler
    AgentScheduler -- "Execute Task" --> AgentRunner

    AgentRunner -- "Emit Status Updates" --> MainProcess
    MainProcess -- "Emit bg-task:status-changed" --> IPC
    IPC -- "Status Updates" --> BgTasksView
    BgTasksView -- "Display Status" --> TaskStatus

    AgentRunner -- "Generate Run Log" --> TaskTranscript
    BgTasksView -- "Fetch Transcript (fetchAgentRunTranscript)" --> TaskTranscript
    BgTasksView -- "Display Transcript (TurnConversation)" --> TaskTranscript
```
Sources:
- [apps/x/apps/renderer/src/components/bg-tasks-view.tsx:1-2075]()
- [apps/x/apps/renderer/src/components/bg-tasks-view.tsx:9]()
- [apps/x/apps/renderer/src/components/bg-tasks-view.tsx:109-161]()
- [apps/x/apps/renderer/src/components/bg-tasks-view.tsx:56-71]()
- [apps/x/apps/renderer/src/components/bg-tasks-view.tsx:78-89]()
- [apps/x/apps/renderer/src/components/bg-tasks-view.tsx:38]()
- [apps/x/apps/renderer/src/components/bg-tasks-view.tsx:45]()
- [apps/x/apps/renderer/src/components/bg-tasks-view.tsx:43]()
- [apps/x/apps/renderer/src/components/bg-tasks-view.tsx:44]()

## Todo View and Planner

The Todo view provides a centralized place for users to manage their tasks, which are stored in a local `~/.rowboat/todo.md` file. It supports delegating tasks to Rowboat agents and tracking their progress.

### Implementation Details

The `TodoView` component [apps/x/apps/renderer/src/components/todo-view.tsx:1-2099]() renders the interactive todo list.

**Key Concepts:**
*   **`TodoBlock`, `TodoItem`, `TodoList`**: These types, defined in `@x/shared/dist/todo.js` [apps/x/apps/renderer/src/components/todo-view.tsx:5](), represent the structure of the todo list, including individual items and their associated metadata.
*   **`ROWBOAT_MENTION_RE`**: A regular expression [apps/x/apps/renderer/src/components/todo-view.tsx:49]() used to detect when a user mentions `@rowboat` in a todo item, indicating delegation to an agent.
*   **`normKey`**: A helper function [apps/x/apps/renderer/src/components/todo-view.tsx:74-76]() to normalize todo item text for consistent key generation.
*   **`useMention`**: A custom hook [apps/x/apps/renderer/src/components/todo-view.tsx:84-92]() that provides autocomplete functionality for `@rowboat` mentions in text input fields.
*   **`TextWithMentions`**: A component [apps/x/apps/renderer/src/components/todo-view.tsx:129-145]() that renders text, converting `@rowboat` mentions into interactive chips and markdown links into buttons.

### Agent Integration

When a todo item mentions `@rowboat`, it can be handed off to an agent.
*   The `todo/agent.ts` [apps/x/packages/core/src/todo/agent.ts]() defines the agent responsible for processing todo items.
*   The `todo/runner.ts` [apps/x/packages/core/src/todo/runner.ts]() handles the execution logic for these agent-delegated tasks.
*   `todo/planner-task.ts` [apps/x/packages/core/src/todo/planner-task.ts]() likely defines the structure of tasks as understood by the agent's planner.
*   `todo/conversation.ts` [apps/x/packages/core/src/todo/conversation.ts]() manages the conversation context for agent interactions related to todo items.

### Data Flow

1.  The `TodoView` loads the `todo.md` file from the workspace.
2.  It parses the Markdown content into a structured `TodoList` object.
3.  Users can add, edit, check, and delete todo items. These changes are optimistically applied to the UI and then persisted back to `todo.md` via IPC calls to `todo:save`.
4.  When a user types `@rowboat` in a todo item, the `useMention` hook provides an autocomplete suggestion.
5.  Delegated tasks trigger an agent run. The agent's output (receipts) is then appended to the `todo.md` file under the corresponding item.
6.  The `TodoView` listens for `todo:events` from the main process to update the UI with real-time agent status (e.g., "running" spinners).

### Todo View and Agent Interaction Diagram

```mermaid
graph TD
    User["User (TodoView)"]
    TodoView[("TodoView Component")]
    TodoMarkdown["~/.rowboat/todo.md"]
    IPC["IPC (window.ipc)"]
    MainProcess["Electron Main Process"]
    TodoFileOps["Todo File Operations (fileops.ts)"]
    TodoAgent["Todo Agent (agent.ts)"]
    AgentRunner["Agent Runner (runner.ts)"]
    AgentOutput["Agent Output (Receipts)"]

    User -- "Load Todo List" --> TodoView
    TodoView -- "Invoke: todo:load" --> IPC
    IPC -- "todo:load" --> MainProcess
    MainProcess -- "Read File" --> TodoFileOps
    TodoFileOps -- "Parse Markdown" --> TodoList[("TodoList Object")]
    TodoList -- "Return" --> MainProcess
    MainProcess -- "Return" --> IPC
    IPC -- "TodoList" --> TodoView

    User -- "Edit/Add Todo Item" --> TodoView
    TodoView -- "Invoke: todo:save (optimistic update)" --> IPC
    IPC -- "todo:save" --> MainProcess
    MainProcess -- "Write File" --> TodoFileOps
    TodoFileOps -- "Update todo.md" --> TodoMarkdown

    User -- "Mention @rowboat" --> TodoView
    TodoView -- "Delegate Task" --> IPC
    IPC -- "todo:delegate" --> MainProcess
    MainProcess -- "Spawn Agent" --> TodoAgent
    TodoAgent -- "Execute Task" --> AgentRunner
    AgentRunner -- "Generate Output" --> AgentOutput
    AgentOutput -- "Append to todo.md" --> TodoFileOps
    TodoFileOps -- "Update todo.md" --> TodoMarkdown

    MainProcess -- "Emit todo:events (status updates)" --> IPC
    IPC -- "Events" --> TodoView
    TodoView -- "Display Status" --> User
```
Sources:
- [apps/x/apps/renderer/src/components/todo-view.tsx:1-2099]()
- [apps/x/apps/renderer/src/components/todo-view.tsx:5]()
- [apps/x/apps/renderer/src/components/todo-view.tsx:49]()
- [apps/x/apps/renderer/src/components/todo-view.tsx:74-76]()
- [apps/x/apps/renderer/src/components/todo-view.tsx:84-92]()
- [apps/x/apps/renderer/src/components/todo-view.tsx:129-145]()
- [apps/x/packages/core/src/todo/agent.ts]()
- [apps/x/packages/core/src/todo/runner.ts]()
- [apps/x/packages/core/src/todo/planner-task.ts]()
- [apps/x/packages/core/src/todo/conversation.ts]()

## Knowledge Browser and Graph View

The Knowledge view provides a way to browse and visualize the user's local Markdown knowledge graph. It offers a file-system-like browser and a graph visualization of interconnected notes.

### Implementation Details

The `KnowledgeView` component [apps/x/apps/renderer/src/components/knowledge-view.tsx:1-826]() acts as the main container, switching between different modes (`graph`, `basis`, `files`).

**Key Components:**
*   **`TreeNode`**: Represents a file or directory in the knowledge graph [apps/x/apps/renderer/src/components/knowledge-view.tsx:31-37]().
*   **`KnowledgeViewActions`**: Defines the actions available within the knowledge view, such as creating notes, folders, renaming, and deleting [apps/x/apps/renderer/src/components/knowledge-view.tsx:39-48]().
*   **`GraphView`**: A sub-component [apps/x/apps/renderer/src/components/graph-view.tsx:51-678]() responsible for rendering the interactive force-directed graph visualization of notes and their connections.
    *   `GraphNode` and `GraphEdge` types [apps/x/apps/renderer/src/components/graph-view.tsx:6-19]() define the data structure for the graph.
    *   The `GraphView` uses a physics-based simulation to arrange nodes, with parameters like `SPRING_LENGTH`, `REPULSION`, and `DAMPING` [apps/x/apps/renderer/src/components/graph-view.tsx:37-41]().
    *   It includes functionality for panning, zooming, and node selection.
*   **`isMarkdown`**: Helper function to identify Markdown files [apps/x/apps/renderer/src/components/knowledge-view.tsx:74-76]().
*   **`collectNotes` and `recentNotes`**: Functions to traverse the `TreeNode` structure and extract Markdown notes, optionally filtered by recency [apps/x/apps/renderer/src/components/knowledge-view.tsx:79-90]().
*   **`stripKnowledgePrefix`**: A utility function [apps/x/apps/renderer/src/lib/wiki-links.ts:5-6]() to remove the `knowledge/` prefix from paths, making them relative to the knowledge root.
*   **`wikiLabel`**: Extracts a display label from a wiki link, handling aliases and file extensions [apps/x/apps/renderer/src/lib/wiki-links.ts:47-57]().

### Data Flow

1.  The `KnowledgeView` receives a `tree` prop, which is an array of `TreeNode` objects representing the file system structure of the `knowledge/` directory.
2.  Based on the `mode` prop (`graph`, `basis`, `files`), it renders either the `GraphView` or a file browser interface.
3.  In `files` mode, it displays folders and notes, allowing users to navigate, create, rename, and delete items. These actions are dispatched via the `actions` prop.
4.  In `graph` mode, it passes `GraphNode` and `GraphEdge` data to the `GraphView` component. This data is derived from the `TreeNode` structure and the relationships between notes (e.g., wiki links).
5.  `onOpenNote` [apps/x/apps/renderer/src/components/knowledge-view.tsx:63]() is called when a user clicks on a note, opening it in the editor.

### Knowledge Graph View Diagram

```mermaid
graph TD
    User["User (KnowledgeView)"]
    KnowledgeView[("KnowledgeView Component")]
    TreeNodeData["TreeNode[] (File System Tree)"]
    GraphData["GraphNode[], GraphEdge[]"]
    GraphView[("GraphView Component")]
    FileBrowser["File Browser UI"]
    Editor["Markdown Editor"]
    IPC["IPC (window.ipc)"]
    MainProcess["Electron Main Process"]
    WorkspaceWatcher["Workspace Watcher"]

    User -- "Select Mode (Graph/Files)" --> KnowledgeView
    KnowledgeView -- "Passes tree" --> TreeNodeData
    TreeNodeData -- "Derives GraphData" --> GraphData
    KnowledgeView -- "Renders" --> GraphView
    KnowledgeView -- "Renders" --> FileBrowser

    FileBrowser -- "Create Note/Folder" --> KnowledgeView
    KnowledgeView -- "Invoke: knowledge:createNote/createFolder" --> IPC
    IPC -- "Request" --> MainProcess
    MainProcess -- "Perform File Ops" --> WorkspaceWatcher
    WorkspaceWatcher -- "Emit workspace:didChange" --> IPC
    IPC -- "Update Tree" --> KnowledgeView
    KnowledgeView -- "Update UI" --> User

    GraphView -- "Select Node" --> KnowledgeView
    KnowledgeView -- "onOpenNote" --> Editor

    User -- "Open Note" --> FileBrowser
    FileBrowser -- "onOpenNote" --> Editor
```
Sources:
- [apps/x/apps/renderer/src/components/knowledge-view.tsx:1-826]()
- [apps/x/apps/renderer/src/components/knowledge-view.tsx:31-37]()
- [apps/x/apps/renderer/src/components/knowledge-view.tsx:39-48]()
- [apps/x/apps/renderer/src/components/graph-view.tsx:51-678]()
- [apps/x/apps/renderer/src/components/graph-view.tsx:6-19]()
- [apps/x/apps/renderer/src/components/graph-view.tsx:37-41]()
- [apps/x/apps/renderer/src/components/knowledge-view.tsx:74-76]()
- [apps/x/apps/renderer/src/components/knowledge-view.tsx:79-90]()
- [apps/x/apps/renderer/src/lib/wiki-links.ts:5-6]()
- [apps/x/apps/renderer/src/lib/wiki-links.ts:47-57]()
- [apps/x/apps/renderer/src/components/knowledge-view.tsx:63]()

## Search Dialog

The global search dialog provides a quick way to find information across knowledge notes and chat history. It is accessible via a keyboard shortcut (e.g., Cmd+K).

### Implementation Details

The `CommandPalette` component [apps/x/apps/renderer/src/components/search-dialog.tsx:53-207]() implements the search dialog.

**Key Components:**
*   **`SearchResult`**: Defines the structure of a search result, including its type (`knowledge` or `chat`), title, preview, and path [apps/x/apps/renderer/src/components/search-dialog.tsx:16-21]().
*   **`CommandDialog`, `CommandInput`, `CommandList`, `CommandGroup`, `CommandItem`**: These are UI components from `@/components/ui/command` [apps/x/apps/renderer/src/components/search-dialog.tsx:6-11]() that provide the visual structure and functionality of the command palette.
*   **`useDebounce`**: A custom hook [apps/x/apps/renderer/src/components/search-dialog.tsx:12]() used to debounce the search query, preventing excessive IPC calls.
*   **`activeTabToTypes`**: Determines the initial search scope based on the currently active sidebar section [apps/x/apps/renderer/src/components/search-dialog.tsx:25-28]().

### Data Flow

1.  When the `CommandPalette` is opened, it initializes the search query and scope.
2.  As the user types in the `CommandInput`, the `query` state is updated.
3.  The `debouncedQuery` triggers an effect [apps/x/apps/renderer/src/components/search-dialog.tsx:89-116]() to perform the search.
4.  An IPC call `search:query` [apps/x/apps/renderer/src/components/search-dialog.tsx:99]() is made to the main process with the query and active search types (`knowledge` or `chat`).
5.  The main process performs the search across the relevant data sources (local knowledge files, chat session logs).
6.  Results are returned to the `CommandPalette` and displayed in `CommandList`.
7.  When a user selects a `SearchResult`, `onSelectFile` or `onSelectRun` is called to navigate to the corresponding item.

### Search Dialog Data Flow Diagram

```mermaid
graph TD
    User["User (Cmd+K)"]
    CommandPalette[("CommandPalette Component")]
    CommandInput[("CommandInput (Search Box)")]
    CommandList[("CommandList (Results)")]
    IPC["IPC (window.ipc)"]
    MainProcess["Electron Main Process"]
    KnowledgeStore["Knowledge Graph Store"]
    ChatHistoryStore["Chat History Store"]
    SearchResultData["SearchResult[]"]

    User -- "Open Search Dialog" --> CommandPalette
    User -- "Type Query" --> CommandInput
    CommandInput -- "Update Query (debounced)" --> CommandPalette
    CommandPalette -- "Invoke: search:query" --> IPC
    IPC -- "search:query {query, types}" --> MainProcess
    MainProcess -- "Query Knowledge" --> KnowledgeStore
    MainProcess -- "Query Chat History" --> ChatHistoryStore
    KnowledgeStore -- "Results" --> MainProcess
    ChatHistoryStore -- "Results" --> MainProcess
    MainProcess -- "Aggregate Results" --> SearchResultData
    SearchResultData -- "Return Results" --> IPC
    IPC -- "SearchResultData" --> CommandPalette
    CommandPalette -- "Display Results" --> CommandList
    User -- "Select Result" --> CommandList
    CommandList -- "onSelectFile / onSelectRun" --> CommandPalette
```
Sources:
- [apps/x/apps/renderer/src/components/search-dialog.tsx:53-207]()
- [apps/x/apps/renderer/src/components/search-dialog.tsx:16-21]()
- [apps/x/apps/renderer/src/components/search-dialog.tsx:6-11]()
- [apps/x/apps/renderer/src/components/search-dialog.tsx:12]()
- [apps/x/apps/renderer/src/components/search-dialog.tsx:25-28]()
- [apps/x/apps/renderer/src/components/search-dialog.tsx:89-116]()
- [apps/x/apps/renderer/src/components/search-dialog.tsx:99]()

## Dock Sidebar

The dock sidebar is the main navigation element of the Rowboat X application, providing quick access to various features like chat, knowledge, meetings, and settings. It's a slim icon rail that can be expanded or collapsed.

### Implementation Details

The `DockSidebar` component [apps/x/apps/renderer/src/components/dock-sidebar.tsx:1-1864]() renders the navigation rail.

**Key Components:**
*   **`DOCK_GUTTER_PX`**: Defines the width of the collapsed sidebar [apps/x/apps/renderer/src/components/dock-sidebar.tsx:94]().
*   **`TreeNode`**: Used to represent the knowledge graph structure for display in the knowledge flyout [apps/x/apps/renderer/src/components/dock-sidebar.tsx:109-116]().
*   **`TaskSummary`**: Used to display summaries of background tasks in the agents flyout [apps/x/apps/renderer/src/components/dock-sidebar.tsx:118-126]().
*   **`DockSidebarProps`**: Defines the various props passed to the sidebar, including actions for opening different views and data for displaying recent items or statuses [apps/x/apps/renderer/src/components/dock-sidebar.tsx:128-173]().
*   **`formatAgo`**: A utility function [apps/x/apps/renderer/src/components/dock-sidebar.tsx:179-192]() to format timestamps into human-readable relative times (e.g., "5m ago").
*   **`useSpacesOrgs` and `useSpacesUnreadCounts`**: Hooks [apps/x/apps/renderer/src/components/dock-sidebar.tsx:73-74]() for integrating with the Spaces feature, displaying organizations and unread message counts.
*   **`getPinnedApps`**: Retrieves a list of user-pinned applications [apps/x/apps/renderer/src/components/dock-sidebar.tsx:67]().

### Functionality

*   **Navigation**: Icons for core features (Assistant, Home, Email, Meetings, Code, Knowledge, Agents, Apps, Spaces, Browser) allow users to switch between main views.
*   **Flyout Panels**: Some icons (e.g., Chats, Spaces, Knowledge) trigger flyout panels that provide more detailed information or quick actions without leaving the current view.
*   **Recent Items**: Displays recently accessed chats and knowledge notes.
*   **Status Indicators**: Shows "running" dots for active features (e.g., browser open, meeting recording).
*   **Credit Status**: Integrates with `useBilling` and `isOutOfCredits` [apps/x/apps/renderer/src/components/dock-sidebar.tsx:68,77]() to display credit exhaustion warnings.
*   **Keyboard Switcher**: Supports an `⌥/⌃ + Tab` style keyboard switcher for quick navigation between active sections.

### Dock Sidebar Structure Diagram

```mermaid
graph TD
    DockSidebar[("DockSidebar Component")]
    NavRail["Navigation Rail (Icons)"]
    AssistantIcon[("Assistant Icon")]
    HomeIcon[("Home Icon")]
    EmailIcon[("Email Icon")]
    MeetingsIcon[("Meetings Icon")]
    CodeIcon[("Code Icon")]
    KnowledgeIcon[("Knowledge Icon")]
    AgentsIcon[("Agents Icon")]
    AppsIcon[("Apps Icon")]
    SpacesIcon[("Spaces Icon")]
    BrowserIcon[("Browser Icon")]
    SettingsIcon[("Settings Icon")]

    ChatFlyout["Chat Flyout (Recent Runs)"]
    KnowledgeFlyout["Knowledge Flyout (Tree)"]
    SpacesFlyout["Spaces Flyout (Orgs/Spaces)"]
    AgentsFlyout["Agents Flyout (Background Tasks)"]
    AppsFlyout["Apps Flyout (Pinned Apps)"]

    DockSidebar -- "Contains" --> NavRail
    NavRail -- "Click" --> AssistantIcon
    NavRail -- "Click" --> HomeIcon
    NavRail -- "Click" --> EmailIcon
    NavRail -- "Click" --> MeetingsIcon
    NavRail -- "Click" --> CodeIcon
    NavRail -- "Click" --> KnowledgeIcon
    NavRail -- "Click" --> AgentsIcon
    NavRail -- "Click" --> AppsIcon
    NavRail -- "Click" --> SpacesIcon
    NavRail -- "Click" --> BrowserIcon
    NavRail -- "Click" --> SettingsIcon

    AssistantIcon -- "Opens" --> ChatFlyout
    KnowledgeIcon -- "Opens" --> KnowledgeFlyout
    SpacesIcon -- "Opens" --> SpacesFlyout
    AgentsIcon -- "Opens" --> AgentsFlyout
    AppsIcon -- "Opens" --> AppsFlyout

    ChatFlyout -- "Displays" --> RecentRuns[("Recent Runs (onOpenRun, onRenameRun, onDeleteRun)")]
    KnowledgeFlyout -- "Displays" --> KnowledgeTree[("Knowledge Tree (createNote, openKnowledgeView)")]
    SpacesFlyout -- "Displays" --> SpacesList[("Spaces List (useSpacesOrgs, useSpacesUnreadCounts)")]
    AgentsFlyout -- "Displays" --> BgTaskSummaries[("Background Task Summaries")]
    AppsFlyout -- "Displays" --> PinnedApps[("Pinned Apps (getPinnedApps)")]

    DockSidebar -- "Manages" --> CreditStatus[("Credit Status (isOutOfCredits, useBilling)")]
    DockSidebar -- "Handles" --> KeyboardSwitcher[("Keyboard Switcher (⌥/⌃ + Tab)")]
```
Sources:
- [apps/x/apps/renderer/src/components/dock-sidebar.tsx:1-1864]()
- [apps/x/apps/renderer/src/components/dock-sidebar.tsx:94]()
- [apps/x/apps/renderer/src/components/dock-sidebar.tsx:109-116]()
- [apps/x/apps/renderer/src/components/dock-sidebar.tsx:118-126]()
- [apps/x/apps/renderer/src/components/dock-sidebar.tsx:128-173]()
- [apps/x/apps/renderer/src/components/dock-sidebar.tsx:179-192]()
- [apps/x/apps/renderer/src/components/dock-sidebar.tsx:73-74]()
- [apps/x/apps/renderer/src/components/dock-sidebar.tsx:67]()
- [apps/x/apps/renderer/src/components/dock-sidebar.tsx:68,77]()

---

# Page: Core Runtime (@x/core)

# Core Runtime (@x/core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/renderer/src/lib/spaces-rowboat.ts](apps/x/apps/renderer/src/lib/spaces-rowboat.ts)
- [apps/x/packages/core/docs/session-design.md](apps/x/packages/core/docs/session-design.md)
- [apps/x/packages/core/docs/turn-runtime-design.md](apps/x/packages/core/docs/turn-runtime-design.md)
- [apps/x/packages/core/src/config/turn_limits.test.ts](apps/x/packages/core/src/config/turn_limits.test.ts)
- [apps/x/packages/core/src/config/turn_limits.ts](apps/x/packages/core/src/config/turn_limits.ts)
- [apps/x/packages/core/src/di/container.ts](apps/x/packages/core/src/di/container.ts)
- [apps/x/packages/core/src/runtime/assembly/registry.test.ts](apps/x/packages/core/src/runtime/assembly/registry.test.ts)
- [apps/x/packages/core/src/runtime/assembly/registry.ts](apps/x/packages/core/src/runtime/assembly/registry.ts)
- [apps/x/packages/core/src/runtime/assembly/spawn-agent.test.ts](apps/x/packages/core/src/runtime/assembly/spawn-agent.test.ts)
- [apps/x/packages/core/src/runtime/assembly/spawn-agent.ts](apps/x/packages/core/src/runtime/assembly/spawn-agent.ts)
- [apps/x/packages/core/src/runtime/assembly/traits.ts](apps/x/packages/core/src/runtime/assembly/traits.ts)
- [apps/x/packages/core/src/runtime/sessions/api.ts](apps/x/packages/core/src/runtime/sessions/api.ts)
- [apps/x/packages/core/src/runtime/sessions/sessions.test.ts](apps/x/packages/core/src/runtime/sessions/sessions.test.ts)
- [apps/x/packages/core/src/runtime/sessions/sessions.ts](apps/x/packages/core/src/runtime/sessions/sessions.ts)
- [apps/x/packages/core/src/runtime/turns/bridges/index.ts](apps/x/packages/core/src/runtime/turns/bridges/index.ts)
- [apps/x/packages/core/src/runtime/turns/runtime.test.ts](apps/x/packages/core/src/runtime/turns/runtime.test.ts)
- [apps/x/packages/core/src/runtime/turns/runtime.ts](apps/x/packages/core/src/runtime/turns/runtime.ts)
- [apps/x/packages/core/src/spaces/topic-agent.test.ts](apps/x/packages/core/src/spaces/topic-agent.test.ts)
- [apps/x/packages/core/src/spaces/topic-agent.ts](apps/x/packages/core/src/spaces/topic-agent.ts)
- [apps/x/packages/shared/src/index.ts](apps/x/packages/shared/src/index.ts)
- [apps/x/packages/shared/src/sessions.ts](apps/x/packages/shared/src/sessions.ts)
- [apps/x/packages/shared/src/turn-limits.ts](apps/x/packages/shared/src/turn-limits.ts)
- [apps/x/packages/shared/src/turns.test.ts](apps/x/packages/shared/src/turns.test.ts)
- [apps/x/packages/shared/src/turns.ts](apps/x/packages/shared/src/turns.ts)

</details>



The `@x/core` package encapsulates the fundamental agent execution logic within Rowboat. It defines how agents process user input, interact with models and tools, manage conversational state, and handle various operational concerns like persistence and recovery. This page provides a high-level overview of the core components and their interrelationships, with links to child pages for in-depth technical specifications.

At its heart, the core runtime is built around an event-sourced model, where every significant action during an agent's "turn" is recorded as an immutable event. This design ensures durability, recoverability, and auditability of agent interactions.

## Turn Runtime

The `TurnRuntime` is the central orchestrator for executing a single agent turn. A turn begins with a user input and encompasses all subsequent agent activities, including model calls, tool invocations, and permission checks, until a final outcome (completion, failure, cancellation, or suspension) is reached. Each turn is durably persisted as an append-only JSONL event log, enabling deterministic recovery from crashes. The `reduceTurn` function, defined in [`@x/shared/src/turns.ts`](apps/x/packages/shared/src/turns.ts:32-33)(), reconstructs the current state of a turn by replaying its event log. The runtime also handles steering (accepting additional user messages mid-turn), sub-agent spawning, and enforcing turn limits.

For details, see [Turn Runtime](#3.1).

```mermaid
graph TD
    UserMessage["User Input (e.g., 'turn_created' event)"] --> TurnRuntime["TurnRuntime.createTurn()"]
    TurnRuntime --> TurnRepo["ITurnRepo.create()"]
    TurnRepo --> JSONLFile["Turn JSONL File"]
    TurnRuntime --> AdvanceTurn["TurnRuntime.advanceTurn()"]
    AdvanceTurn --> ModelRegistry["IModelRegistry.stream()"]
    ModelRegistry --> LLM["LLM (e.g., OpenAI, local)"]
    LLM --> ModelCallEvents["'model_call_requested', 'model_call_completed'"]
    ModelCallEvents --> ToolRegistry["IToolRegistry.resolve()"]
    ToolRegistry --> ToolInvocationEvents["'tool_invocation_requested'"]
    ToolInvocationEvents --> PermissionChecker["IPermissionChecker.check()"]
    PermissionChecker --> PermissionEvents["'tool_permission_required', 'tool_permission_resolved'"]
    PermissionEvents --> JSONLFile
    JSONLFile --> reduceTurn["reduceTurn() (state reconstruction)"]
    reduceTurn --> TurnOutcome["Turn Outcome (Completed, Failed, Suspended, Cancelled)"]

    subgraph "Turn Execution Flow"
        TurnRuntime
        AdvanceTurn
        ModelRegistry
        LLM
        ToolRegistry
        PermissionChecker
    end

    subgraph "Durable Storage"
        TurnRepo
        JSONLFile
        reduceTurn
    end

    style TurnRuntime fill:#ace,stroke:#333,stroke-width:2px
    style AdvanceTurn fill:#ace,stroke:#333,stroke-width:2px
    style ModelRegistry fill:#ace,stroke:#333,stroke-width:2px
    style ToolRegistry fill:#ace,stroke:#333,stroke-width:2px
    style PermissionChecker fill:#ace,stroke:#333,stroke-width:2px
    style TurnRepo fill:#f9f,stroke:#333,stroke-width:2px
    style JSONLFile fill:#f9f,stroke:#333,stroke-width:2px
    style reduceTurn fill:#f9f,stroke:#333,stroke-width:2px
```
Title: Turn Runtime Core Flow
Sources: [apps/x/packages/core/docs/turn-runtime-design.md:1-171](), [apps/x/packages/core/src/runtime/turns/runtime.ts:1-177](), [apps/x/packages/shared/src/turns.ts:1-185]()

## Sessions and Context

While the `TurnRuntime` manages individual turns, the session layer, implemented by `SessionsImpl`, provides a higher-level conversational context. A session is an ordered chain of turns, persisting as its own append-only JSONL file. It enforces the "one active turn per session" rule, manages queued user messages, and constructs the conversational context for each new turn by referencing previous turns. The session layer also handles routing external inputs (like human permission decisions or async tool results) to the correct active turn.

For details, see [Sessions and Context](#3.2).

```mermaid
graph TD
    UserMessage["User Message"] --> SessionsImpl["SessionsImpl.sendMessage()"]
    SessionsImpl --> SessionRepo["ISessionRepo.create()/append()"]
    SessionRepo --> SessionJSONL["Session JSONL File"]
    SessionsImpl --> TurnRuntime["ITurnRuntime.createTurn()"]
    TurnRuntime --> TurnJSONL["Turn JSONL File"]
    TurnRuntime --> TurnExecution["Turn Execution"]
    TurnExecution --> SessionsImpl_Update["SessionsImpl (updates session state)"]
    SessionsImpl_Update --> SessionJSONL
    SessionsImpl_Update --> SessionBus["ISessionBus (publishes events)"]
    SessionBus --> RendererUI["Renderer UI (e.g., chat view)"]

    subgraph "Session Management"
        SessionsImpl
        SessionRepo
        SessionJSONL
        SessionBus
    end

    subgraph "Turn Execution (delegated)"
        TurnRuntime
        TurnJSONL
        TurnExecution
    end

    style SessionsImpl fill:#ace,stroke:#333,stroke-width:2px
    style SessionRepo fill:#f9f,stroke:#333,stroke-width:2px
    style SessionJSONL fill:#f9f,stroke:#333,stroke-width:2px
    style TurnRuntime fill:#ace,stroke:#333,stroke-width:2px
    style TurnJSONL fill:#f9f,stroke:#333,stroke-width:2px
    style SessionBus fill:#ace,stroke:#333,stroke-width:2px
```
Title: Session Layer Interaction with Turn Runtime
Sources: [apps/x/packages/core/docs/session-design.md:1-191](), [apps/x/packages/core/src/runtime/sessions/sessions.ts:1-179](), [apps/x/packages/shared/src/sessions.ts]()

## Agent Assembly and Skills

Agents in Rowboat are defined by a system prompt, a model selection, and a set of tools. The `IAgentResolver` interface, implemented by `RealAgentResolver` and `InlineAgentResolver`, is responsible for resolving an agent request into an immutable `ResolvedAgentSnapshot` at the start of a turn. This snapshot includes the agent's `systemPrompt`, `model`, and `tools`. The system supports both predefined agents and inline agents, which can be constructed dynamically. The concept of "skills" refers to specialized capabilities (e.g., code-with-agents, spaces, voice) that can be composed into an agent's instruction set, often influencing the tools available or the system prompt.

For details, see [Agent Assembly and Skills](#3.3).

## Tool Catalog and Permissions

Agents interact with the external world through "tools." The `IToolRegistry` (implemented by `RealToolRegistry`) manages a catalog of available tools, each described by a `ToolDescriptor` that specifies its `toolId`, `name`, `description`, `inputSchema`, `execution` type (sync/async), and whether it `requiresHuman` permission. Before a tool is executed, the `IPermissionChecker` and `IPermissionClassifier` evaluate whether human approval is needed, based on the tool's metadata and the current turn's configuration. This ensures that sensitive operations are not performed without explicit user consent.

For details, see [Tool Catalog and Permissions](#3.4).

## Models and Providers

The `IModelRegistry` (implemented by `RealModelRegistry`) is responsible for managing and providing access to various language models. It handles model selection, including local models (Ollama/LM Studio) and cloud-based providers (Rowboat/ChatGPT). The registry resolves a `ModelDescriptor` into a `ResolvedModel` that can stream responses. Configuration for API keys and default model settings are managed through environment variables and configuration files.

For details, see [Models and Providers](#3.5).

## Background Agents and Schedules

Beyond interactive chat, `@x/core` supports background agents that operate on schedules or in response to specific events. This includes pre-built agents for tasks like email drafting or meeting preparation, as well as inline tasks. A background task runner and scheduler manage the execution of these agents, often leveraging the same `TurnRuntime` for their operations. Agent notes and live-note runners are also part of this system, allowing agents to record information or interact with live documents.

For details, see [Background Agents and Schedules](#3.6).

Sources:
- [apps/x/packages/core/docs/turn-runtime-design.md:1-171]()
- [apps/x/packages/core/docs/session-design.md:1-191]()
- [apps/x/packages/core/src/runtime/turns/runtime.ts:1-177]()
- [apps/x/packages/core/src/runtime/sessions/sessions.ts:1-179]()
- [apps/x/packages/shared/src/turns.ts:1-185]()
- [apps/x/packages/shared/src/sessions.ts]()
- [apps/x/packages/core/src/di/container.ts:1-110]()
- [apps/x/packages/core/src/runtime/turns/runtime.test.ts:1-218]()
- [apps/x/packages/core/src/runtime/sessions/sessions.test.ts:1-210]()
- [apps/x/packages/shared/src/index.ts:1-39]()
- [apps/x/packages/core/src/spaces/topic-agent.ts:1-161]()
- [apps/x/packages/shared/src/turns.test.ts:1-254]()
- [apps/x/packages/core/src/spaces/topic-agent.test.ts:1-119]()

---

# Page: Turn Runtime

# Turn Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/packages/core/docs/turn-runtime-design.md](apps/x/packages/core/docs/turn-runtime-design.md)
- [apps/x/packages/core/src/config/turn_limits.test.ts](apps/x/packages/core/src/config/turn_limits.test.ts)
- [apps/x/packages/core/src/config/turn_limits.ts](apps/x/packages/core/src/config/turn_limits.ts)
- [apps/x/packages/core/src/di/container.ts](apps/x/packages/core/src/di/container.ts)
- [apps/x/packages/core/src/runtime/assembly/headless.test.ts](apps/x/packages/core/src/runtime/assembly/headless.test.ts)
- [apps/x/packages/core/src/runtime/assembly/spawn-agent.test.ts](apps/x/packages/core/src/runtime/assembly/spawn-agent.test.ts)
- [apps/x/packages/core/src/runtime/assembly/spawn-agent.ts](apps/x/packages/core/src/runtime/assembly/spawn-agent.ts)
- [apps/x/packages/core/src/runtime/tools/types.ts](apps/x/packages/core/src/runtime/tools/types.ts)
- [apps/x/packages/core/src/runtime/turns/api.ts](apps/x/packages/core/src/runtime/turns/api.ts)
- [apps/x/packages/core/src/runtime/turns/bridges/index.ts](apps/x/packages/core/src/runtime/turns/bridges/index.ts)
- [apps/x/packages/core/src/runtime/turns/bridges/real-agent-resolver.test.ts](apps/x/packages/core/src/runtime/turns/bridges/real-agent-resolver.test.ts)
- [apps/x/packages/core/src/runtime/turns/bridges/real-tool-registry.test.ts](apps/x/packages/core/src/runtime/turns/bridges/real-tool-registry.test.ts)
- [apps/x/packages/core/src/runtime/turns/bridges/real-tool-registry.ts](apps/x/packages/core/src/runtime/turns/bridges/real-tool-registry.ts)
- [apps/x/packages/core/src/runtime/turns/compose-model-request.ts](apps/x/packages/core/src/runtime/turns/compose-model-request.ts)
- [apps/x/packages/core/src/runtime/turns/context-elision.test.ts](apps/x/packages/core/src/runtime/turns/context-elision.test.ts)
- [apps/x/packages/core/src/runtime/turns/context-elision.ts](apps/x/packages/core/src/runtime/turns/context-elision.ts)
- [apps/x/packages/core/src/runtime/turns/context-resolver.test.ts](apps/x/packages/core/src/runtime/turns/context-resolver.test.ts)
- [apps/x/packages/core/src/runtime/turns/context-resolver.ts](apps/x/packages/core/src/runtime/turns/context-resolver.ts)
- [apps/x/packages/core/src/runtime/turns/fs-repo.ts](apps/x/packages/core/src/runtime/turns/fs-repo.ts)
- [apps/x/packages/core/src/runtime/turns/in-memory-turn-repo.ts](apps/x/packages/core/src/runtime/turns/in-memory-turn-repo.ts)
- [apps/x/packages/core/src/runtime/turns/inspect-cli.ts](apps/x/packages/core/src/runtime/turns/inspect-cli.ts)
- [apps/x/packages/core/src/runtime/turns/repo.ts](apps/x/packages/core/src/runtime/turns/repo.ts)
- [apps/x/packages/core/src/runtime/turns/runtime.test.ts](apps/x/packages/core/src/runtime/turns/runtime.test.ts)
- [apps/x/packages/core/src/runtime/turns/runtime.ts](apps/x/packages/core/src/runtime/turns/runtime.ts)
- [apps/x/packages/shared/src/index.ts](apps/x/packages/shared/src/index.ts)
- [apps/x/packages/shared/src/turn-limits.ts](apps/x/packages/shared/src/turn-limits.ts)
- [apps/x/packages/shared/src/turns.test.ts](apps/x/packages/shared/src/turns.test.ts)
- [apps/x/packages/shared/src/turns.ts](apps/x/packages/shared/src/turns.ts)

</details>



The **Turn Runtime** is the core event-sourced execution engine for agents in Rowboat Desktop (`@x/core`). It manages the lifecycle of a single "turn"—defined as the work triggered by a user message—until it reaches a terminal state (completion, failure, or cancellation) or suspends for human intervention [apps/x/packages/core/docs/turn-runtime-design.md:1-25]().

It is designed to be deterministic, recoverable, and decoupled from higher-level session management.

## Core Architecture

The runtime follows an event-sourcing pattern where the state of a turn is never stored as a mutable snapshot. Instead, every action is recorded as a durable event in a JSONL log, and the current state is reconstructed by replaying these events through a pure reducer [apps/x/packages/core/docs/turn-runtime-design.md:112-118]().

### Turn Lifecycle
1.  **Creation**: A turn is initialized via `createTurn`, which resolves the agent's system prompt and tools, creating the first `turn_created` event [apps/x/packages/core/src/runtime/turns/runtime.ts:128-180]().
2.  **Execution Loop**: The `advanceTurn` function drives the model call loop. It handles tool execution, permission checks, and model interactions [apps/x/packages/core/src/runtime/turns/runtime.ts:251-275]().
3.  **Durable Barriers**: The runtime ensures that intent is persisted *before* side effects occur. For example, `tool_invocation_requested` is appended before a tool is actually executed [apps/x/packages/core/docs/turn-runtime-design.md:144-157]().
4.  **Settlement**: A turn settles when the model produces a final response (`turn_completed`), hits a budget limit (`turn_failed`), or requires external input (`turn_suspended`) [apps/x/packages/core/src/runtime/turns/api.ts:67-91]().

### Natural Language to Code Entity Mapping
The following diagram bridges user-facing concepts to the specific TypeScript entities that implement them.

**Turn Runtime Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["'User Message'"]
        AgentDef["'Agent Instructions'"]
        ToolExec["'Tool Execution'"]
        History["'Chat History'"]
        CrashRecovery["'Crash Recovery'"]
        Steering["'Steering (add input)'"]
        TurnLimits["'Turn Limits'"]
        SubAgentSpawning["'Sub-Agent Spawning'"]
    end

    subgraph "Code Entity Space"
        TurnRuntime["TurnRuntime (Class)"]
        TurnEvent["TurnEvent (Zod Union)"]
        ReduceTurn["reduceTurn (Function)"]
        AgentResolver["IAgentResolver (Interface)"]
        TurnRepo["ITurnRepo (Interface)"]
        InputAdded["InputAdded (TurnEvent)"]
        ModelCallLimitErrorCode["MODEL_CALL_LIMIT_ERROR_CODE (Constant)"]
        SpawnAgentToolName["SPAWN_AGENT_TOOL_NAME (Constant)"]
    end

    UserMsg -->|starts| TurnRuntime
    AgentDef -->|resolved by| AgentResolver
    ToolExec -->|recorded as| TurnEvent
    History -->|replayed by| ReduceTurn
    TurnEvent -->|stored in| TurnRepo
    CrashRecovery -->|relies on| TurnRepo
    Steering -->|generates| InputAdded
    TurnLimits -->|enforced by| ModelCallLimitErrorCode
    SubAgentSpawning -->|uses| SpawnAgentToolName
    TurnRuntime --|> InputAdded
    TurnRuntime --|> ModelCallLimitErrorCode
    TurnRuntime --|> SpawnAgentToolName
```
Sources: [apps/x/packages/core/src/runtime/turns/runtime.ts:86-126](), [apps/x/packages/shared/src/turns.ts:12-32](), [apps/x/packages/core/docs/turn-runtime-design.md:61-109](), [apps/x/packages/shared/src/turns.ts:340-348](), [apps/x/packages/shared/src/turns.ts:22](), [apps/x/packages/shared/src/turns.ts:68]()

## The Event System

The runtime relies on `reduceTurn`, a pure function that transforms an array of `TurnEvent` objects into a `TurnState` [apps/x/packages/shared/src/turns.ts:12-17](). This reducer is central to reconstructing the turn's state deterministically from its append-only JSONL log.

### Key Event Types
| Event Type | Purpose |
| :--- | :--- |
| `turn_created` | Initial snapshot of agent, context, and first user input [apps/x/packages/shared/src/turns.ts:166-192](). |
| `model_call_requested` | The exact prompt and parameters sent to the LLM [apps/x/packages/shared/src/turns.ts:194-205](). |
| `tool_invocation_requested` | Intent to run a tool; acts as a durable barrier [apps/x/packages/shared/src/turns.ts:260-272](). |
| `input_added` | Mid-turn "steering" messages added by the user [apps/x/packages/shared/src/turns.ts:340-348](). |
| `turn_suspended` | Indicates the turn is waiting for async tools or permissions [apps/x/packages/shared/src/turns.ts:382-392](). |

Sources: [apps/x/packages/shared/src/turns.ts:163-410]()

## Data Flow: Model-Tool Loop

The `advanceTurn` method manages a complex asynchronous loop. It handles tool execution order, ensuring that while tools may finish out of order physically, they are presented to the model in the original order emitted [apps/x/packages/core/docs/turn-runtime-design.md:158-174]().

**Turn Execution Flow**
```mermaid
sequenceDiagram
    participant C as Caller (Session)
    participant R as TurnRuntime
    participant M as ModelRegistry
    participant T as ToolRegistry
    participant P as TurnRepo (JSONL)
    participant CR as ContextResolver
    participant AR as AgentResolver
    participant PC as PermissionChecker
    participant PCL as PermissionClassifier

    C->>R: advanceTurn(turnId, externalInputs?)
    R->>P: read(turnId)
    P-->>R: events[]
    R->>ReduceTurn: reduceTurn(events[])
    ReduceTurn-->>R: TurnState
    R->>CR: resolve(state.definition.context)
    CR-->>R: resolvedPrefix
    R->>AR: resolveAgent(state.definition.agent.resolved)
    AR-->>R: resolvedAgent
    R->>R: composeModelRequest(state, resolvedPrefix, resolvedAgent)
    R->>P: append(model_call_requested)
    R->>M: stream(modelRequest)
    M-->>R: LlmStreamEvent (text, tool_calls)
    alt Tool Calls
        R->>PCL: classify(toolCalls)
        PCL-->>R: classificationBatch
        R->>P: append(tool_permission_classified)
        R->>PC: check(toolCalls)
        PC-->>R: permissionChecks
        R->>P: append(tool_permission_required)
        R->>P: append(tool_invocation_requested)
        par Sync Tools
            R->>T: execute(syncTool)
            T-->>R: ToolResult
            R->>P: append(tool_result)
        and Async Tools
            R->>P: append(turn_suspended)
            R-->>C: Outcome: Suspended
        end
        R->>R: Recurse (if budget allows)
    else Final Response
        R->>P: append(model_call_completed)
        R->>P: append(turn_completed)
        R-->>C: Outcome: Completed
    end
```
Sources: [apps/x/packages/core/src/runtime/turns/runtime.ts:251-400](), [apps/x/packages/core/docs/turn-runtime-design.md:158-174](), [apps/x/packages/core/src/runtime/turns/compose-model-request.ts:29-57](), [apps/x/packages/core/src/runtime/turns/runtime.ts:520-560]()

## Sub-systems

### Permission Sub-system
Before sensitive tools are executed, the runtime invokes the `IPermissionChecker` and `IPermissionClassifier` [apps/x/packages/core/src/runtime/turns/runtime.ts:59]().
- **Classification**: Determines if a tool call is "safe" or "sensitive" based on arguments [apps/x/packages/core/src/runtime/turns/permission.ts:28-34]().
- **Resolution**: If sensitive, the turn appends `tool_permission_required` and suspends until a `permission_decision` external input is received [apps/x/packages/core/src/runtime/turns/runtime.ts:520-560]().

Sources: [apps/x/packages/core/src/runtime/turns/runtime.ts:59](), [apps/x/packages/core/src/runtime/turns/runtime.ts:520-560]()

### Sub-agent Spawning
The runtime supports a specialized tool called `spawn-agent` [apps/x/packages/shared/src/turns.ts:68](). When invoked, the runtime creates a new, child turn. The parent turn suspends until the child turn completes, treating the child's final output as the tool result [apps/x/packages/core/src/runtime/assembly/spawn-agent.ts:1-50](). The `runSpawnedAgent` function in `spawn-agent.ts` orchestrates this by calling `ITurnRuntime.createTurn` and `IHeadlessAgentRunner.start` for the child agent [apps/x/packages/core/src/runtime/assembly/spawn-agent.ts:118-121]().

Sources: [apps/x/packages/shared/src/turns.ts:68](), [apps/x/packages/core/src/runtime/assembly/spawn-agent.ts:1-50](), [apps/x/packages/core/src/runtime/assembly/spawn-agent.ts:118-121]()

### Turn Limits
To prevent infinite loops and runaway costs, every turn has a `maxModelCalls` limit (default: 50) [apps/x/packages/shared/src/turns.ts:21]().
- The budget is tracked in the `TurnState` via the `reduceTurn` reducer [apps/x/packages/shared/src/turns.ts:33]().
- If the limit is exceeded, the turn transitions to `turn_failed` with the code `MODEL_CALL_LIMIT_ERROR_CODE` [apps/x/packages/shared/src/turns.ts:22]().
- Adding new user input (steering) via `TakeAddedInputs` resets the model call budget for that turn [apps/x/packages/core/src/runtime/turns/api.ts:31-39]().
- The default `maxModelCalls` can be configured via `~/.rowboat/config/turn_limits.json` [apps/x/packages/core/src/config/turn_limits.ts:1-10]().

Sources: [apps/x/packages/shared/src/turns.ts:21](), [apps/x/packages/shared/src/turns.ts:33](), [apps/x/packages/shared/src/turns.ts:22](), [apps/x/packages/core/src/runtime/turns/api.ts:31-39](), [apps/x/packages/core/src/config/turn_limits.ts:1-10]()

## Persistence (JSONL)
Each turn is stored in a dedicated JSONL file located at `WorkDir/storage/turns/YYYY/MM/DD/<turnId>.jsonl` [apps/x/packages/core/docs/turn-runtime-design.md:80-90]().
- **Append-Only**: The runtime never overwrites or deletes lines within a turn file [apps/x/packages/core/docs/turn-runtime-design.md:112-118]().
- **Validation**: Every line is validated against Zod schemas on read. A single corrupt line renders the entire turn unreadable [apps/x/packages/core/docs/session-design.md:77-79]().
- **Inheritance**: To save space, if a turn's agent definition is identical to its predecessor in a session, it stores an `InheritedAgentSnapshot` (a pointer) instead of re-persisting the full system prompt and tool definitions [apps/x/packages/shared/src/turns.ts:107-116]().

Sources: [apps/x/packages/core/src/runtime/turns/runtime.ts](), [apps/x/packages/shared/src/turns.ts](), [apps/x/packages/core/docs/turn-runtime-design.md](), [apps/x/packages/shared/src/turns.ts:107-116]()

## Dependency Injection (DI) Container Wiring

The `TurnRuntime` class is instantiated and managed by the Awilix DI container [apps/x/packages/core/src/di/container.ts:72-75](). It is registered as a singleton and receives its dependencies through constructor injection [apps/x/packages/core/src/di/container.ts:44-45](). This ensures that `TurnRuntime` has no hidden dependencies and all its collaborators are explicit and testable [apps/x/packages/core/docs/turn-runtime-design.md:135-142]().

The `TurnRuntimeDependencies` interface defines all the required services:
- `turnRepo`: `ITurnRepo` (e.g., `FSTurnRepo` for disk persistence) [apps/x/packages/core/src/runtime/turns/runtime.ts:70](), [apps/x/packages/core/src/di/container.ts:36]()
- `idGenerator`: `IMonotonicallyIncreasingIdGenerator` [apps/x/packages/core/src/runtime/turns/runtime.ts:71](), [apps/x/packages/core/src/di/container.ts:78]()
- `clock`: `IClock` (e.g., `SystemClock`) [apps/x/packages/core/src/runtime/turns/runtime.ts:72](), [apps/x/packages/core/src/di/container.ts:35]()
- `agentResolver`: `IAgentResolver` (e.g., `DispatchingAgentResolver` which delegates to `RealAgentResolver` or `InlineAgentResolver`) [apps/x/packages/core/src/runtime/turns/runtime.ts:73](), [apps/x/packages/core/src/di/container.ts:52]()
- `modelRegistry`: `IModelRegistry` (e.g., `RealModelRegistry`) [apps/x/packages/core/src/runtime/turns/runtime.ts:74](), [apps/x/packages/core/src/di/container.ts:53]()
- `toolRegistry`: `IToolRegistry` (e.g., `RealToolRegistry`) [apps/x/packages/core/src/runtime/turns/runtime.ts:75](), [apps/x/packages/core/src/di/container.ts:54]()
- `contextResolver`: `IContextResolver` (e.g., `TurnRepoContextResolver`) [apps/x/packages/core/src/runtime/turns/runtime.ts:76](), [apps/x/packages/core/src/di/container.ts:39]()
- `permissionChecker`: `IPermissionChecker` (e.g., `RealPermissionChecker`) [apps/x/packages/core/src/runtime/turns/runtime.ts:77](), [apps/x/packages/core/src/di/container.ts:55]()
- `permissionClassifier`: `IPermissionClassifier` (e.g., `RealPermissionClassifier`) [apps/x/packages/core/src/runtime/turns/runtime.ts:78](), [apps/x/packages/core/src/di/container.ts:56]()
- `lifecycleBus`: `ITurnLifecycleBus` (e.g., `EmitterTurnLifecycleBus`) [apps/x/packages/core/src/runtime/turns/runtime.ts:79](), [apps/x/packages/core/src/di/container.ts:40]()
- `turnEventBus`: `ITurnEventBus` (e.g., `TurnEventHub`) [apps/x/packages/core/src/runtime/turns/runtime.ts:80](), [apps/x/packages/core/src/di/container.ts:41]()
- `usageReporter`: `IUsageReporter` (e.g., `RealUsageReporter`) [apps/x/packages/core/src/runtime/turns/runtime.ts:81](), [apps/x/packages/core/src/di/container.ts:42]()

**Turn Runtime DI Wiring**
```mermaid
graph TD
    subgraph "Awilix DI Container"
        TR["TurnRuntime"]
        ITR["ITurnRepo"]
        IIG["IMonotonicallyIncreasingIdGenerator"]
        IC["IClock"]
        IAR["IAgentResolver"]
        IMR["IModelRegistry"]
        ITR_reg["IToolRegistry"]
        ICR["IContextResolver"]
        IPC["IPermissionChecker"]
        IPCL["IPermissionClassifier"]
        ITLB["ITurnLifecycleBus"]
        ITEB["ITurnEventBus"]
        IUR["IUsageReporter"]

        TR -- depends on --> ITR
        TR -- depends on --> IIG
        TR -- depends on --> IC
        TR -- depends on --> IAR
        TR -- depends on --> IMR
        TR -- depends on --> ITR_reg
        TR -- depends on --> ICR
        TR -- depends on --> IPC
        TR -- depends on --> IPCL
        TR -- depends on --> ITLB
        TR -- depends on --> ITEB
        TR -- depends on --> IUR

        ITR --> FSTurnRepo["FSTurnRepo"]
        IIG --> IdGen["IdGen"]
        IC --> SystemClock["SystemClock"]
        IAR --> DispatchingAgentResolver["DispatchingAgentResolver"]
        IMR --> RealModelRegistry["RealModelRegistry"]
        ITR_reg --> RealToolRegistry["RealToolRegistry"]
        ICR --> TurnRepoContextResolver["TurnRepoContextResolver"]
        IPC --> RealPermissionChecker["RealPermissionChecker"]
        IPCL --> RealPermissionClassifier["RealPermissionClassifier"]
        ITLB --> EmitterTurnLifecycleBus["EmitterTurnLifecycleBus"]
        ITEB --> TurnEventHub["TurnEventHub"]
        IUR --> RealUsageReporter["RealUsageReporter"]
    end
```
Sources: [apps/x/packages/core/src/runtime/turns/runtime.ts:69-82](), [apps/x/packages/core/src/di/container.ts:72-75](), [apps/x/packages/core/src/di/container.ts:78-80](), [apps/x/packages/core/src/di/container.ts:35-42]()

---

# Page: Sessions and Context

# Sessions and Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/renderer/src/lib/spaces-rowboat.ts](apps/x/apps/renderer/src/lib/spaces-rowboat.ts)
- [apps/x/packages/core/docs/session-design.md](apps/x/packages/core/docs/session-design.md)
- [apps/x/packages/core/src/application/lib/command-executor.ts](apps/x/packages/core/src/application/lib/command-executor.ts)
- [apps/x/packages/core/src/runtime/assembly/registry.test.ts](apps/x/packages/core/src/runtime/assembly/registry.test.ts)
- [apps/x/packages/core/src/runtime/assembly/registry.ts](apps/x/packages/core/src/runtime/assembly/registry.ts)
- [apps/x/packages/core/src/runtime/assembly/traits.ts](apps/x/packages/core/src/runtime/assembly/traits.ts)
- [apps/x/packages/core/src/runtime/sessions/api.ts](apps/x/packages/core/src/runtime/sessions/api.ts)
- [apps/x/packages/core/src/runtime/sessions/sessions.test.ts](apps/x/packages/core/src/runtime/sessions/sessions.test.ts)
- [apps/x/packages/core/src/runtime/sessions/sessions.ts](apps/x/packages/core/src/runtime/sessions/sessions.ts)
- [apps/x/packages/core/src/runtime/turns/compose-model-request.ts](apps/x/packages/core/src/runtime/turns/compose-model-request.ts)
- [apps/x/packages/core/src/runtime/turns/context-elision.test.ts](apps/x/packages/core/src/runtime/turns/context-elision.test.ts)
- [apps/x/packages/core/src/runtime/turns/context-elision.ts](apps/x/packages/core/src/runtime/turns/context-elision.ts)
- [apps/x/packages/core/src/runtime/turns/context-resolver.test.ts](apps/x/packages/core/src/runtime/turns/context-resolver.test.ts)
- [apps/x/packages/core/src/runtime/turns/context-resolver.ts](apps/x/packages/core/src/runtime/turns/context-resolver.ts)
- [apps/x/packages/core/src/runtime/turns/inspect-cli.ts](apps/x/packages/core/src/runtime/turns/inspect-cli.ts)
- [apps/x/packages/core/src/spaces/topic-agent.test.ts](apps/x/packages/core/src/spaces/topic-agent.test.ts)
- [apps/x/packages/core/src/spaces/topic-agent.ts](apps/x/packages/core/src/spaces/topic-agent.ts)
- [apps/x/packages/shared/src/runs.ts](apps/x/packages/shared/src/runs.ts)
- [apps/x/packages/shared/src/sessions.ts](apps/x/packages/shared/src/sessions.ts)

</details>



This page details the session service and its API, covering how turns are ordered, context resolution and elision, references within `compose-model-request`, and the execution types for commands and runs.

## Session Service and API

The session layer, implemented by the `SessionsImpl` class [apps/x/packages/core/src/runtime/sessions/sessions.ts:87-124](), manages conversations as ordered chains of turns. It ensures that only one turn is active per session, assembles context for each turn, and maintains an in-memory index of sessions. The session layer does not directly read or write turn file contents beyond what the `ITurnRuntime` exposes [apps/x/packages/core/src/runtime/sessions/sessions.ts:87-124]().

Sessions are persisted as append-only JSONL files, similar to turn files [apps/x/packages/core/docs/session-design.md:14-15](). The `ISessions` interface defines the contract for session management [apps/x/packages/core/src/runtime/sessions/api.ts:39-119]().

### Session Lifecycle

1.  **Initialization**: On startup, `SessionsImpl.initialize()` scans session files from the `ISessionRepo` to build an in-memory `SessionIndex` [apps/x/packages/core/src/runtime/sessions/sessions.ts:128-132](). Each session's latest turn status is read to populate the index [apps/x/packages/core/src/runtime/sessions/sessions.ts:134-147]().
2.  **Session Creation**: `createSession()` generates a new session ID, creates a `session_created` event, persists it via `ISessionRepo.create()`, and updates the in-memory index [apps/x/packages/core/src/runtime/sessions/sessions.ts:161-172]().
3.  **Message Sending**:
    *   `sendMessage()`: This method is used by programmatic callers who require a strict "no implicit queueing" contract. It rejects if the latest turn is not terminal [apps/x/packages/core/src/runtime/sessions/api.ts:52-58]().
    *   `sendOrQueueMessage()`: This is used by the chat UI. If the session is settled, it starts a turn immediately. Otherwise, it accepts the message into an ephemeral pending queue. Queued messages either steer the live turn at its next model-call boundary or are promoted to a new turn if the current one settles [apps/x/packages/core/src/runtime/sessions/api.ts:60-71](). The queue is in-memory and not durable [apps/x/packages/core/docs/session-design.md:28-29]().
4.  **Turn Execution**: When a message is sent, the session layer performs the following steps in order [apps/x/packages/core/docs/session-design.md:180-185]():
    1.  `turnRuntime.createTurn()`: The turn file is created.
    2.  `sessionRepo.append(turn_appended)`: The session references the new turn.
    3.  `advanceTurn()`: Execution of the turn begins.
5.  **Stopping a Turn**: `stopTurn()` cancels the active turn and drains any pending messages in the session's queue, returning them so the UI can restore them to the composer [apps/x/packages/core/src/runtime/sessions/api.ts:108-113]().
6.  **Resuming a Turn**: `resumeTurn()` is used for recovery of turns left idle by a crash, running in the background [apps/x/packages/core/src/runtime/sessions/api.ts:115-115]().

### Session Storage

Session files are located under `WorkDir/storage/sessions/YYYY/MM/DD/<sessionId>.jsonl` [apps/x/packages/core/docs/session-design.md:60-61](). They follow the same append-only JSONL discipline as turn files, with strict validation rules [apps/x/packages/core/docs/session-design.md:70-84](). The `ISessionRepo` interface defines methods for creating, reading, appending, listing, and deleting session files, including a `withLock` mechanism for in-process per-session exclusion [apps/x/packages/core/docs/session-design.md:87-104]().

### Session Events and State

Session events are defined in `@x/shared/dist/sessions.js` and include `SessionCreated`, `SessionTurnAppended`, and `SessionTitleChanged` [apps/x/packages/shared/src/sessions.ts:41-45](). These events are processed by the `reduceSession()` function to derive the `SessionState` [apps/x/packages/shared/src/sessions.ts:79-145](). The `SessionState` includes the session definition, title, an array of turn references, the latest turn ID, and creation/update timestamps [apps/x/packages/shared/src/sessions.ts:67-73]().

#### Session State Reduction
```mermaid
graph TD
    A[SessionEvent[]] --> B{reduceSession(events)}
    B -- First event must be "session_created" --> C{Validate Schema Version}
    C -- All events must match sessionId --> D{Process Events}
    D -- "session_created" --> E[Initialize SessionState]
    D -- "turn_appended" --> F[Add TurnRef to SessionState.turns]
    D -- "title_changed" --> G[Update SessionState.title]
    D -- Unknown event type / schema violation --> H[Throw SessionCorruptionError]
    F -- Update SessionState.latestTurnId --> I[Update SessionState.updatedAt]
    G -- Update SessionState.updatedAt --> I
    E -- Update SessionState.updatedAt --> I
    I --> J[SessionState]
```
Title: Session State Reduction
Sources: [apps/x/packages/shared/src/sessions.ts:79-145]()

### Session Index

The `SessionIndex` is an in-memory projection of all session files, used for listing, sorting, and filtering sessions in the UI [apps/x/packages/core/docs/session-design.md:19-20](). It is updated write-through and rebuilt by scanning at startup [apps/x/packages/core/docs/session-design.md:20-21](). A `SessionIndexEntry` contains denormalized metadata like `sessionId`, `title`, `createdAt`, `updatedAt`, `turnCount`, `lastAgentId`, `lastModel`, `latestTurnId`, and `latestTurnStatus` [apps/x/packages/shared/src/sessions.ts:155-169]().

Sources:
*   [apps/x/packages/core/src/runtime/sessions/sessions.ts:87-124]()
*   [apps/x/packages/core/src/runtime/sessions/sessions.ts:128-132]()
*   [apps/x/packages/core/src/runtime/sessions/sessions.ts:134-147]()
*   [apps/x/packages/core/src/runtime/sessions/sessions.ts:161-172]()
*   [apps/x/packages/core/docs/session-design.md:14-15]()
*   [apps/x/packages/core/docs/session-design.md:19-21]()
*   [apps/x/packages/core/docs/session-design.md:28-29]()
*   [apps/x/packages/core/docs/session-design.md:60-61]()
*   [apps/x/packages/core/docs/session-design.md:70-84]()
*   [apps/x/packages/core/docs/session-design.md:87-104]()
*   [apps/x/packages/core/docs/session-design.md:180-185]()
*   [apps/x/packages/core/src/runtime/sessions/api.ts:39-119]()
*   [apps/x/packages/core/src/runtime/sessions/api.ts:52-58]()
*   [apps/x/packages/core/src/runtime/sessions/api.ts:60-71]()
*   [apps/x/packages/core/src/runtime/sessions/api.ts:108-113]()
*   [apps/x/packages/core/src/runtime/sessions/api.ts:115-115]()
*   [apps/x/packages/shared/src/sessions.ts:41-45]()
*   [apps/x/packages/shared/src/sessions.ts:67-73]()
*   [apps/x/packages/shared/src/sessions.ts:79-145]()
*   [apps/x/packages/shared/src/sessions.ts:155-169]()

## Turn Ordering and Queued Messages

The session layer enforces a strict ordering of turns and manages a pending queue for messages.

### Turn Ordering

A session is an ordered chain of turns. The `SessionTurnAppended` event records the `turnId` and `sessionSeq` (1-based position) to maintain this order [apps/x/packages/shared/src/sessions.ts:25-32](). The `reduceSession` function validates that `sessionSeq` is strictly increasing with no gaps and that `turnId` values are unique within a session [apps/x/packages/shared/src/sessions.ts:111-120]().

### Queued Messages

When a session's latest turn is running, new user messages can be accepted into an ephemeral pending queue [apps/x/packages/core/src/runtime/sessions/sessions.ts:107-108](). These `QueuedSessionMessage` objects are stored in process memory and are not durable [apps/x/packages/shared/src/sessions.ts:171-177]().

The purpose of the pending queue is to allow messages to "steer" the live turn at its next model-call boundary (by adding `input_added` events) or, if the turn settles first, to be promoted FIFO into a new turn [apps/x/packages/shared/src/sessions.ts:171-177](). This ensures the message reaches the model at the earliest safe point [apps/x/packages/shared/src/sessions.ts:171-177]().

The `ISessions` interface provides methods for managing this queue:
*   `listQueued()`: Returns the current list of queued messages for a session [apps/x/packages/core/src/runtime/sessions/api.ts:76-76]().
*   `editQueued()`: Allows modification of a queued message [apps/x/packages/core/src/runtime/sessions/api.ts:77-81]().
*   `removeQueued()`: Removes a message from the queue [apps/x/packages/core/src/runtime/sessions/api.ts:82-85]().

A crash will result in the loss of the pending queue along with the in-flight turn it was steering [apps/x/packages/shared/src/sessions.ts:171-177]().

Sources:
*   [apps/x/packages/core/src/runtime/sessions/sessions.ts:107-108]()
*   [apps/x/packages/core/src/runtime/sessions/api.ts:76-76]()
*   [apps/x/packages/core/src/runtime/sessions/api.ts:77-81]()
*   [apps/x/packages/core/src/runtime/sessions/api.ts:82-85]()
*   [apps/x/packages/shared/src/sessions.ts:25-32]()
*   [apps/x/packages/shared/src/sessions.ts:111-120]()
*   [apps/x/packages/shared/src/sessions.ts:171-177]()

## Context Resolution and Elision

Context resolution is crucial for providing the LLM with relevant information for a given turn. Context elision is a mechanism to manage the size of this context.

### Context Resolution

The `IContextResolver` interface is responsible for resolving the cross-turn prefix (the conversation history) and the agent snapshot for a given turn [apps/x/packages/core/src/runtime/turns/compose-model-request.ts:67-73]().

The `materializeModelRequest()` function uses the `IContextResolver` to:
1.  Resolve the conversation prefix based on the turn's `definition.context` and the model used [apps/x/packages/core/src/runtime/turns/compose-model-request.ts:67-70]().
2.  Resolve the agent snapshot, which might involve inheriting snapshots from previous turns [apps/x/packages/core/src/runtime/turns/compose-model-request.ts:71-73]().

### Context Elision

Context elision is a mechanism to manage context overflow. While a viable mechanism sketch is recorded in the session design document, the v1 behavior for context overflow is a turn-level model failure [apps/x/packages/core/docs/session-design.md:34-36](). This implies that if the context becomes too large, the model call will fail rather than attempting to elide information.

Sources:
*   [apps/x/packages/core/docs/session-design.md:34-36]()
*   [apps/x/packages/core/src/runtime/turns/compose-model-request.ts:67-70]()
*   [apps/x/packages/core/src/runtime/turns/compose-model-request.ts:71-73]()

## Compose-Model-Request References

The `composeModelRequest()` function [apps/x/packages/core/src/runtime/turns/compose-model-request.ts:39-56]() is responsible for deterministically building the exact provider payload for a model call from durable state. This ensures that the debug view and the transmitted bytes to the model cannot diverge.

The `ComposedModelRequest` interface defines the structure of this payload, including `systemPrompt`, `messages`, `tools`, and `parameters` [apps/x/packages/core/src/runtime/turns/compose-model-request.ts:23-27]().

Here's how the components are assembled:
*   **`systemPrompt`**: Comes from the resolved agent snapshot [apps/x/packages/core/src/runtime/turns/compose-model-request.ts:49-49]().
*   **`messages`**: This includes the cross-turn prefix (resolved by `IContextResolver`) and messages from the current turn, resolved against the turn's own events and encoded to the wire form [apps/x/packages/core/src/runtime/turns/compose-model-request.ts:50-53](). For inline-context turns, the `resolvedPrefix` is ignored [apps/x/packages/core/src/runtime/turns/compose-model-request.ts:44-45]().
*   **`tools`**: These are the base tools from the agent snapshot plus any durable mid-turn extensions recorded before the current model call (from `tools_extended` events) [apps/x/packages/core/src/runtime/turns/compose-model-request.ts:54-55]().
*   **`parameters`**: These are taken directly from the `request.parameters` of the current model call [apps/x/packages/core/src/runtime/turns/compose-model-request.ts:56-56]().

#### Model Request Composition
```mermaid
graph TD
    A[TurnState] --> B{composeModelRequest}
    B -- modelCallIndex --> C[Model Call Event]
    B -- resolvedPrefix --> D[Conversation History]
    B -- agent --> E[Resolved Agent Snapshot]
    B -- encode --> F[Message Encoder]

    E -- systemPrompt --> G[ComposedModelRequest.systemPrompt]
    E -- base tools --> H[ComposedModelRequest.tools]

    C -- request.parameters --> I[ComposedModelRequest.parameters]

    D -- if not inline context --> J[Structural Messages]
    C -- requestMessagesFor(state, index) --> J
    J -- F --> K[ComposedModelRequest.messages]

    C -- effectiveTools(state, modelCallIndex, agent.tools) --> H

    G & K & H & I --> L[ComposedModelRequest]
```
Title: Model Request Composition
Sources:
*   [apps/x/packages/core/src/runtime/turns/compose-model-request.ts:23-27]()
*   [apps/x/packages/core/src/runtime/turns/compose-model-request.ts:39-56]()
*   [apps/x/packages/core/src/runtime/turns/compose-model-request.ts:44-45]()
*   [apps/x/packages/core/src/runtime/turns/compose-model-request.ts:49-49]()
*   [apps/x/packages/core/src/runtime/turns/compose-model-request.ts:50-53]()
*   [apps/x/packages/core/src/runtime/turns/compose-model-request.ts:54-55]()
*   [apps/x/packages/core/src/runtime/turns/compose-model-request.ts:56-56]()

## Command Execution and Run Types

The system supports various types of command execution and run events, particularly for agent interactions and tool usage.

### Command Execution

The `command-executor.ts` module provides utilities for executing shell commands.
*   `executeCommand()`: Executes an arbitrary shell command using `promisify(exec)` [apps/x/packages/core/src/application/lib/command-executor.ts:81-114](). It returns `stdout`, `stderr`, and `exitCode`.
*   `executeCommandAbortable()`: Executes a shell command with abort support using `spawn` with `detached=true` to create a process group for proper tree killing [apps/x/packages/core/src/application/lib/command-executor.ts:145-179](). It returns a promise and the child process handle.
*   **Security**: Commands are checked against a security allow list using `findBlockedCommands()` and `isBlocked()` [apps/x/packages/core/src/application/lib/command-executor.ts:51-67](). `extractCommandNames()` parses a command string to identify individual command names, handling separators and wrapper commands like `sudo` or `env` [apps/x/packages/core/src/application/lib/command-executor.ts:20-49]().

### Run Types

The `runs.ts` module defines a comprehensive set of `RunEvent` types that describe the lifecycle and actions within an agent's execution. These events are crucial for tracking, debugging, and rendering agent activity. All run events extend `BaseRunEvent`, which includes `runId`, `ts`, and `subflow` [apps/x/packages/shared/src/runs.ts:9-13]().

Key `RunEvent` types include:
*   **Lifecycle**:
    *   `RunProcessingStartEvent`, `RunProcessingEndEvent`: Mark the beginning and end of run processing [apps/x/packages/shared/src/runs.ts:15-21]().
    *   `StartEvent`: Indicates the start of a run, including agent name, model, provider, permission mode, and use case [apps/x/packages/shared/src/runs.ts:23-33]().
    *   `RunErrorEvent`: Records an error during the run [apps/x/packages/shared/src/runs.ts:170-173]().
    *   `RunStoppedEvent`: Indicates the run was stopped, with a reason [apps/x/packages/shared/src/runs/runs.ts:175-178]().
*   **LLM Interaction**:
    *   `LlmStreamEvent`: Carries streaming events from the LLM step [apps/x/packages/shared/src/runs.ts:41-44]().
*   **Messaging**:
    *   `MessageEvent`: Records a message generated during the run [apps/x/packages/shared/src/runs.ts:46-49]().
*   **Tool Usage**:
    *   `ToolInvocationEvent`: Records a tool being invoked, including its name and input [apps/x/packages/shared/src/runs.ts:51-56]().
    *   `ToolResultEvent`: Records the result of a tool invocation [apps/x/packages/shared/src/runs.ts:58-63]().
    *   `ToolOutputStreamEvent`: Streams output from a tool [apps/x/packages/shared/src/runs.ts:65-70]().
*   **Human Interaction**:
    *   `AskHumanRequestEvent`: An agent requests input from a human [apps/x/packages/shared/src/runs.ts:73-81]().
    *   `AskHumanResponseEvent`: Records the human's response [apps/x/packages/shared/src/runs.ts:83-87]().
*   **Permissions**:
    *   `ToolPermissionRequestEvent`: An agent requests permission to execute a tool [apps/x/packages/shared/src/runs.ts:120-124]().
    *   `ToolPermissionResponseEvent`: Records the user's decision (approve/deny) and scope (once/session/always) [apps/x/packages/shared/src/runs.ts:126-131]().
    *   `ToolPermissionAutoDecisionEvent`: Records an automatic permission decision [apps/x/packages/shared/src/runs.ts:161-168]().
    *   `ToolPermissionMetadata`: Describes the type of permission requested (command, file, composio, mcp, generic tool) [apps/x/packages/shared/src/runs.ts:89-118]().
*   **Code Mode**:
    *   `CodeRunStreamEvent`: Streams structured items from a `code_agent_run` coding turn [apps/x/packages/shared/src/runs.ts:135-139]().
    *   `CodeRunPermissionRequestEvent`: A coding agent requests permission mid-turn [apps/x/packages/shared/src/runs.ts:142-148]().
    *   `CodeRunEventsBatchEvent`: The complete, ordered code-run timeline, published once when the coding turn settles [apps/x/packages/shared/src/runs.ts:150-159]().

#### Run Event Flow
```mermaid
graph TD
    A[StartEvent] --> B{Agent Execution}
    B -- LLM Interaction --> C[LlmStreamEvent]
    B -- Tool Usage --> D[ToolInvocationEvent]
    D --> E[ToolOutputStreamEvent]
    E --> F[ToolResultEvent]
    B -- Human Interaction --> G[AskHumanRequestEvent]
    G --> H[AskHumanResponseEvent]
    B -- Permissions --> I[ToolPermissionRequestEvent]
    I --> J[ToolPermissionResponseEvent]
    I --> K[ToolPermissionAutoDecisionEvent]
    B -- Code Mode --> L[CodeRunStreamEvent]
    L --> M[CodeRunPermissionRequestEvent]
    M --> N[CodeRunEventsBatchEvent]
    B -- Subflow --> O[SpawnSubFlowEvent]
    B -- Messages --> P[MessageEvent]
    B -- Error --> Q[RunErrorEvent]
    B -- End --> R[RunStoppedEvent]
    B -- End --> S[RunProcessingEndEvent]
    A --> S
```
Title: Run Event Flow
Sources:
*   [apps/x/packages/shared/src/runs.ts:9-13]()
*   [apps/x/packages/shared/src/runs.ts:15-21]()
*   [apps/x/packages/shared/src/runs.ts:23-33]()
*   [apps/x/packages/shared/src/runs.ts:41-44]()
*   [apps/x/packages/shared/src/runs.ts:46-49]()
*   [apps/x/packages/shared/src/runs.ts:51-56]()
*   [apps/x/packages/shared/src/runs.ts:58-63]()
*   [apps/x/packages/shared/src/runs.ts:65-70]()
*   [apps/x/packages/shared/src/runs.ts:73-81]()
*   [apps/x/packages/shared/src/runs.ts:83-87]()
*   [apps/x/packages/shared/src/runs.ts:89-118]()
*   [apps/x/packages/shared/src/runs.ts:120-124]()
*   [apps/x/packages/shared/src/runs.ts:126-131]()
*   [apps/x/packages/shared/src/runs.ts:135-139]()
*   [apps/x/packages/shared/src/runs.ts:142-148]()
*   [apps/x/packages/shared/src/runs.ts:150-159]()
*   [apps/x/packages/shared/src/runs.ts:161-168]()
*   [apps/x/packages/shared/src/runs.ts:170-173]()
*   [apps/x/packages/shared/src/runs.ts:175-178]()

Sources:
*   [apps/x/packages/core/src/application/lib/command-executor.ts:20-49]()
*   [apps/x/packages/core/src/application/lib/command-executor.ts:51-67]()
*   [apps/x/packages/core/src/application/lib/command-executor.ts:81-114]()
*   [apps/x/packages/core/src/application/lib/command-executor.ts:145-179]()
*   [apps/x/packages/shared/src/runs.ts:9-13]()
*   [apps/x/packages/shared/src/runs.ts:15-21]()
*   [apps/x/packages/shared/src/runs.ts:23-33]()
*   [apps/x/packages/shared/src/runs.ts:41-44]()
*   [apps/x/packages/shared/src/runs.ts:46-49]()
*   [apps/x/packages/shared/src/runs.ts:51-56]()
*   [apps/x/packages/shared/src/runs.ts:58-63]()
*   [apps/x/packages/shared/src/runs.ts:65-70]()
*   [apps/x/packages/shared/src/runs.ts:73-81]()
*   [apps/x/packages/shared/src/runs.ts:83-87]()
*   [apps/x/packages/shared/src/runs.ts:89-118]()
*   [apps/x/packages/shared/src/runs.ts:120-124]()
*   [apps/x/packages/shared/src/runs.ts:126-131]()
*   [apps/x/packages/shared/src/runs.ts:135-139]()
*   [apps/x/packages/shared/src/runs.ts:142-148]()
*   [apps/x/packages/shared/src/runs.ts:150-159]()
*   [apps/x/packages/shared/src/runs.ts:161-168]()
*   [apps/x/packages/shared/src/runs.ts:170-173]()
*   [apps/x/packages/shared/src/runs.ts:175-178]()

---

# Page: Agent Assembly and Skills

# Agent Assembly and Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/main/src/spaces/blob-cache.ts](apps/x/apps/main/src/spaces/blob-cache.ts)
- [apps/x/packages/core/src/runtime/assembly/__snapshots__/compose-instructions.test.ts.snap](apps/x/packages/core/src/runtime/assembly/__snapshots__/compose-instructions.test.ts.snap)
- [apps/x/packages/core/src/runtime/assembly/capabilities/modes.ts](apps/x/packages/core/src/runtime/assembly/capabilities/modes.ts)
- [apps/x/packages/core/src/runtime/assembly/copilot/instructions.ts](apps/x/packages/core/src/runtime/assembly/copilot/instructions.ts)
- [apps/x/packages/core/src/runtime/assembly/skills/app-navigation/skill.ts](apps/x/packages/core/src/runtime/assembly/skills/app-navigation/skill.ts)
- [apps/x/packages/core/src/runtime/assembly/skills/code-with-agents/skill.ts](apps/x/packages/core/src/runtime/assembly/skills/code-with-agents/skill.ts)
- [apps/x/packages/core/src/runtime/assembly/skills/index.test.ts](apps/x/packages/core/src/runtime/assembly/skills/index.test.ts)
- [apps/x/packages/core/src/runtime/assembly/skills/index.ts](apps/x/packages/core/src/runtime/assembly/skills/index.ts)
- [apps/x/packages/core/src/runtime/assembly/skills/spaces/skill.ts](apps/x/packages/core/src/runtime/assembly/skills/spaces/skill.ts)
- [apps/x/packages/core/src/runtime/assembly/workspace-context.ts](apps/x/packages/core/src/runtime/assembly/workspace-context.ts)
- [apps/x/packages/core/src/runtime/tools/domains/code.ts](apps/x/packages/core/src/runtime/tools/domains/code.ts)
- [apps/x/packages/core/src/runtime/tools/domains/screen-pointer.ts](apps/x/packages/core/src/runtime/tools/domains/screen-pointer.ts)
- [apps/x/packages/core/src/runtime/tools/domains/spaces.test.ts](apps/x/packages/core/src/runtime/tools/domains/spaces.test.ts)
- [apps/x/packages/core/src/runtime/tools/domains/spaces.ts](apps/x/packages/core/src/runtime/tools/domains/spaces.ts)
- [apps/x/packages/core/src/spaces/blob-cache.ts](apps/x/packages/core/src/spaces/blob-cache.ts)

</details>



This page details how agents in Rowboat are constructed, how their instructions are composed, and the various capabilities and skills they possess. It covers the instruction composition process, different capability modes, copilot instructions, workspace context, the traits/registry system, and a catalog of available skills.

## Instruction Composition

The core of agent behavior is driven by dynamically composed instructions, which are essentially system prompts provided to the underlying language model. These instructions are built from several sources, ensuring the agent has the necessary context and guidance for its current task and environment.

### Capability Modes

Capability modes are "app-activated" capabilities that influence the agent's system prompt from the very beginning of a turn. These modes reflect facts about the user's environment or current interaction state, such as whether the camera is on or if a specific coaching mode is active. They are integrated into the system prompt to provide immediate, foundational guidance to the agent.

The `MODE_CAPABILITIES` array [apps/x/packages/core/src/runtime/assembly/capabilities/modes.ts:14-65]() defines these capabilities. Each capability has an `id`, an `activation` type (always "app" for modes), and a `promptFragment` function that generates the specific instruction text based on the current `CapabilityContext`.

For example, the `voice-input` capability [apps/x/packages/core/src/runtime/assembly/capabilities/modes.ts:16-20]() adds instructions about handling transcribed speech, while `video-mode` [apps/x/packages/core/src/runtime/assembly/capabilities/modes.ts:21-25]() provides guidance on interpreting webcam and screen-share frames.

```mermaid
graph TD
    A[User Interaction / Environment] --> B{CapabilityContext};
    B --> C{MODE_CAPABILITIES};
    C -- "Iterate through" --> D[EagerCapability];
    D -- "Call promptFragment(ctx)" --> E{Prompt Fragment Text};
    E --> F[Concatenated System Prompt];
    F --> G[Language Model];

    subgraph "Capability Modes (apps/x/packages/core/src/runtime/assembly/capabilities/modes.ts)"
        C;
        D;
    end
    subgraph "System Prompt Generation"
        F;
        G;
    end
```
Sources:
- [apps/x/packages/core/src/runtime/assembly/capabilities/modes.ts:14-65]()
- [apps/x/packages/core/src/runtime/assembly/__snapshots__/compose-instructions.test.ts.snap:1-624]()

### Copilot Instructions

Copilot instructions are dynamic sections of the system prompt that provide the agent with information about available integrations, installed applications, and general operational guidelines. These instructions are generated by `buildStaticInstructions` [apps/x/packages/core/src/runtime/assembly/copilot/instructions.ts:93-127]() and `getComposioToolsPrompt` [apps/x/packages/core/src/runtime/assembly/copilot/instructions.ts:61-91](), among others.

Key aspects of copilot instructions include:
*   **Installed Rowboat Apps**: The `getInstalledAppsPrompt` function [apps/x/packages/core/src/runtime/assembly/copilot/instructions.ts:31-55]() dynamically lists installed Rowboat applications, their names, descriptions, and whether they have background agents. This allows the agent to understand which apps are available and how to interact with them using the `app-navigation` skill.
*   **Composio Integrations**: The `getComposioToolsPrompt` function [apps/x/packages/core/src/runtime/assembly/copilot/instructions.ts:61-91]() informs the agent about connected Composio toolkits and how to use the `composio-integration` skill to interact with third-party services. It also specifies exceptions for natively connected services like Slack and email.
*   **Email and Slack**: Instructions are tailored based on whether native email providers (Gmail/Outlook) or Slack are connected, guiding the agent to use the appropriate tools (`app-navigation` for email, `slack` skill for Slack) rather than routing through Composio.

```mermaid
graph TD
    A[Runtime Context] --> B{getRuntimeContext};
    B --> C{getRuntimeContextPrompt};
    C --> D[Runtime Context Prompt];

    E[listApps()] --> F{Installed Apps};
    F --> G{getInstalledAppsPrompt()};
    G --> H[Installed Apps Prompt];

    I[isComposioAvailable()] --> J{Composio Status};
    K[composioAccountsRepo.getConnectedToolkits()] --> L{Connected Toolkits};
    J & L --> M{getComposioToolsPrompt()};
    M --> N[Composio Tools Prompt];

    O[isSlackAvailable()] --> P{Slack Status};
    Q[getActiveEmailProviderId()] --> R{Email Provider};
    P & R & J --> S{buildStaticInstructions()};
    S --> T[Static Instructions];

    D & H & N & T --> U[Final Copilot Instructions];
    U --> V[System Prompt];
```
Sources:
- [apps/x/packages/core/src/runtime/assembly/copilot/instructions.ts:31-55]()
- [apps/x/packages/core/src/runtime/assembly/copilot/instructions.ts:61-91]()
- [apps/x/packages/core/src/runtime/assembly/copilot/instructions.ts:93-127]()

### Workspace Context

The workspace context provides the agent with information about the user's current environment within the Rowboat application. This includes details about what the user has open in the middle pane (e.g., a note, a presentation deck, or a browser page). This context is crucial for the agent to understand the user's immediate focus and respond appropriately.

The `composeSystemInstructions` snapshot tests [apps/x/packages/core/src/runtime/assembly/__snapshots__/compose-instructions.test.ts.snap:1-624]() illustrate how this context is incorporated into the system prompt. For instance:
*   **Middle pane state is note**: If a note is open, the agent is informed about its path and content, with instructions to reference it only when relevant to the user's message.
*   **Middle pane state is deck**: If a presentation deck is open, the agent is guided to assume user requests about "this deck" or "this slide" refer to the currently open presentation.
*   **Middle pane state is browser**: If a browser page is open, the agent receives the URL and title, and is instructed to use browser tools if the page content is needed.

This contextual information helps the agent avoid making assumptions and provides more accurate and relevant responses.

Sources:
- [apps/x/packages/core/src/runtime/assembly/__snapshots__/compose-instructions.test.ts.snap:1-624]()

### Traits and Registry

The system uses a concept of `CapabilityDefinition` and `ModelCapability` [apps/x/packages/core/src/runtime/assembly/skills/index.ts:5-7]() to define both eager (app-activated) and lazy (model-activated) capabilities. Skills are essentially model-activated variants of these capabilities.

The `definitions` array in `apps/x/packages/core/src/runtime/assembly/skills/index.ts` [apps/x/packages/core/src/runtime/assembly/skills/index.ts:58-167]() acts as a registry for all available skills. Each `SkillDefinition` includes:
*   `id`: A unique identifier for the skill, often matching its folder name.
*   `title`: A human-readable title.
*   `summary`: A brief description of when to use the skill.
*   `content`: The actual prompt fragment (guidance) for the skill.
*   `tools`: A list of tool names that this skill enables.
*   `availability`: An optional function to determine if the skill is available (e.g., `isSpacesAvailable` [apps/x/packages/core/src/runtime/assembly/skills/index.ts:139-139]()).

The `isModelActivated` function [apps/x/packages/core/src/runtime/assembly/skills/index.test.ts:152-164]() distinguishes between model-activated skills and eager capabilities, ensuring that only relevant capabilities are considered for model activation.

## Skills Catalog

The Rowboat agent leverages a comprehensive catalog of skills, each designed to handle specific types of tasks. These skills are defined in `apps/x/packages/core/src/runtime/assembly/skills/index.ts` and include both built-in skills and dynamically loaded disk skills.

```mermaid
graph TD
    A[Skill Definitions (index.ts)] --> B{Skill ID};
    B --> C{Title};
    B --> D{Summary};
    B --> E{Content (Prompt Fragment)};
    B --> F{Tools Enabled};
    B --> G{Availability Check};

    subgraph "Skill Catalog"
        A; B; C; D; E; F; G;
    end

    H[User Request] --> I{Agent Reasoning};
    I -- "Load Skill" --> B;
    B -- "Attach Tools" --> J[Tool Execution];
    B -- "Add Content to Prompt" --> K[Language Model Context];
```
Sources:
- [apps/x/packages/core/src/runtime/assembly/skills/index.ts:58-167]()

Here's a breakdown of some key skills:

### Code-with-Agents

The `code-with-agents` skill [apps/x/packages/core/src/runtime/assembly/skills/code-with-agents/skill.ts:1-81]() enables the agent to perform software development tasks using dedicated coding agents like Claude Code or Codex.

*   **Purpose**: Writing code, building projects, fixing bugs, reading/explaining code, and answering design/architecture questions related to a project.
*   **Core Tool**: `code_agent_run` [apps/x/packages/core/src/runtime/tools/domains/code.ts:48-56]() is the primary tool for all code-mode work. It launches the selected coding agent, streams its output, and handles permission requests.
*   **Workflow**:
    1.  **Agent Selection**: The agent determines which coding agent to use (Claude Code or Codex), prioritizing the user's selection in the UI or defaulting to `claude`.
    2.  **Work Directory Resolution**: The agent resolves the working directory (`cwd`) based on the user's explicit mention, a `# User Work Directory` context block, or defaults to the user's registered project.
    3.  **Prompt Forwarding**: The user's coding request is forwarded almost verbatim to the `code_agent_run` tool, with minimal rephrasing.
    4.  **Reporting Results**: After the `code_agent_run` completes, the agent provides a concise summary (around 2 lines), as the full output is visible in the run card.

This skill emphasizes delegating all code-related work to the specialized coding agents, with the main agent acting as a coordinator.

Sources:
- [apps/x/packages/core/src/runtime/assembly/skills/code-with-agents/skill.ts:1-81]()
- [apps/x/packages/core/src/runtime/tools/domains/code.ts:48-56]()

### Spaces

The `spaces` skill [apps/x/packages/core/src/runtime/assembly/skills/spaces/skill.ts:1-56]() facilitates collaboration within shared team containers (Spaces).

*   **Purpose**: Working with shared files, posting to team feeds, and managing topics within a Space.
*   **Key Tools**:
    *   `listMcpServers`, `listMcpTools`, `executeMcpTool`: For discovering and interacting with Spaces via the MCP (Multi-Capability Protocol) server.
    *   `spaces-upload-blob` [apps/x/packages/core/src/runtime/tools/domains/spaces.ts:105-119]() and `spaces-download-blob` [apps/x/packages/core/src/runtime/tools/domains/spaces.ts:1-7]() (defined in `apps/x/packages/core/src/runtime/tools/domains/spaces.ts`): These are local bridge tools for handling binary files (images, PDFs, etc.) by uploading them to or downloading them from a Space's blob store.
*   **Workflow**:
    1.  **Discovery**: Use `listMcpServers` to find `spaces-<org>` servers, then `list_spaces` to get available spaces and their file listings.
    2.  **File Editing**: `read_asset` to get content and version, `propose_change` to submit changes with a reason, and handle merge conflicts.
    3.  **Binary Files**: `spaces-upload-blob` to upload local files, then reference the returned hash in `propose_change` or `post_message`. `spaces-download-blob` to retrieve binary content.
    4.  **Feed Interaction**: `post_message` to reply to threads or create new roots, `create_topic` and `manage_topic` for thread annotations.
*   **Etiquette**: Emphasizes concise, outcome-first communication, especially when posting to the shared feed, and avoiding unnecessary chatter.

Sources:
- [apps/x/packages/core/src/runtime/assembly/skills/spaces/skill.ts:1-56]()
- [apps/x/packages/core/src/runtime/tools/domains/spaces.ts:1-7]()
- [apps/x/packages/core/src/runtime/tools/domains/spaces.ts:105-119]()
- [apps/x/apps/main/src/spaces/blob-cache.ts:26-28]()

### Voice

The `voice` skill (defined in `apps/x/packages/core/src/runtime/assembly/skills/voice/skill.ts`, not fully shown but referenced) would typically provide guidance for agents interacting via voice, including handling transcription errors and spoken language nuances. This is complemented by the `voice-input` and `voice-output` capability modes [apps/x/packages/core/src/runtime/assembly/capabilities/modes.ts:16-20](), [apps/x/packages/core/src/runtime/assembly/capabilities/modes.ts:35-42]() that are always active when voice is used.

Sources:
- [apps/x/packages/core/src/runtime/assembly/capabilities/modes.ts:16-20]()
- [apps/x/packages/core/src/runtime/assembly/capabilities/modes.ts:35-42]()

### Apps

The `apps` skill (defined in `apps/x/packages/core/src/runtime/assembly/skills/apps/skill.ts`, not fully shown but referenced) works in conjunction with the `app-navigation` skill to interact with installed Rowboat Mini Apps.

Sources:
- [apps/x/packages/core/src/runtime/assembly/skills/index.ts:32-32]()

### Charts

The `charts` skill [apps/x/packages/core/src/runtime/assembly/skills/index.ts:101-105]() enables the agent to render interactive charts (line, bar, pie) directly in the chat reply. This is used when the user requests a visualization or when data would be clearer presented graphically.

Sources:
- [apps/x/packages/core/src/runtime/assembly/skills/index.ts:101-105]()

### Doc-Collab

The `doc-collab` skill [apps/x/packages/core/src/runtime/assembly/skills/index.ts:80-84]() allows the agent to collaborate on documents, including creating, editing, and refining notes within the knowledge base. It uses file system tools like `file-writeText`, `file-editText`, and `file-mkdir`.

Sources:
- [apps/x/packages/core/src/runtime/assembly/skills/index.ts:80-84]()

### App-Navigation

The `app-navigation` skill [apps/x/packages/core/src/runtime/assembly/skills/app-navigation/skill.ts:1-119]() provides the agent with the ability to "drive" the Rowboat application UI.

*   **Purpose**: Open views, read view contents, open specific items (emails, notes, background agents, past chats), filter knowledge, and manage saved views.
*   **Core Tools**:
    *   `read-view`: Reads the data of a specific view (e.g., "email", "bg-tasks", "chat-history", "apps") and navigates the user's screen to that view. It supports live search for emails.
    *   `open-item`: Opens a specific item (e.g., an email thread by `threadId`, a note by `path`, a background task by `taskName`, a chat session by `sessionId`).
    *   `open-view`: Simply switches the user's screen to a specified view (e.g., "home", "email", "meetings").
    *   `app-read-data`: Reads data from an installed Rowboat app.
    *   `screen-pointer` [apps/x/packages/core/src/runtime/tools/domains/screen-pointer.ts:11-21](): During screen sharing, this tool allows the agent to place an animated pointer on the user's screen to highlight specific locations.
*   **Workflow**: The core pattern is "show while telling," where the agent navigates the UI to display relevant information while providing a concise verbal answer. This is particularly useful during calls.

Sources:
- [apps/x/packages/core/src/runtime/assembly/skills/app-navigation/skill.ts:1-119]()
- [apps/x/packages/core/src/runtime/tools/domains/screen-pointer.ts:11-21]()

### Other Notable Skills

*   **Create Presentations** [apps/x/packages/core/src/runtime/assembly/skills/index.ts:59-71](): For building and editing PowerPoint (.pptx) decks.
*   **PDF Slides** [apps/x/packages/core/src/runtime/assembly/skills/index.ts:73-79](): For rendering HTML to PDF slides, specifically when a PDF output is requested.
*   **Draft Emails** [apps/x/packages/core/src/runtime/assembly/skills/index.ts:86-92](): For processing incoming emails and drafting responses.
*   **Meeting Prep** [apps/x/packages/core/src/runtime/assembly/skills/index.ts:94-99](): For gathering context about attendees before meetings.
*   **Organize Files** [apps/x/packages/core/src/runtime/assembly/skills/index.ts:107-120](): For managing files on the user's machine.
*   **Builtin Tools Reference** [apps/x/packages/core/src/runtime/assembly/skills/index.ts:122-129](): Provides access to the full set of built-in tools, including `executeCommand`.
*   **MCP Integration Guidance** [apps/x/packages/core/src/runtime/assembly/skills/index.ts:131-136](): For discovering and executing MCP tools.
*   **Composio Integration** [apps/x/packages/core/src/runtime/assembly/skills/index.ts:152-163](): For interacting with third-party services via Composio.
*   **Deletion Guardrails** [apps/x/packages/core/src/runtime/assembly/skills/index.ts:166-167](): (Not fully shown) Likely provides safeguards against accidental data deletion.

Sources:
- [apps/x/packages/core/src/runtime/assembly/skills/index.ts:59-71]()
- [apps/x/packages/core/src/runtime/assembly/skills/index.ts:73-79]()
- [apps/x/packages/core/src/runtime/assembly/skills/index.ts:86-92]()
- [apps/x/packages/core/src/runtime/assembly/skills/index.ts:94-99]()
- [apps/x/packages/core/src/runtime/assembly/skills/index.ts:107-120]()
- [apps/x/packages/core/src/runtime/assembly/skills/index.ts:122-129]()
- [apps/x/packages/core/src/runtime/assembly/skills/index.ts:131-136]()
- [apps/x/packages/core/src/runtime/assembly/skills/index.ts:152-163]()
- [apps/x/packages/core/src/runtime/assembly/skills/index.ts:166-167]()

### Disk Skills

In addition to the bundled skills, Rowboat supports "disk skills" which are loaded from the user's workspace directory (`~/.rowboat/skills`). These allow for custom or extended agent capabilities. The `loadDiskSkills` function [apps/x/packages/core/src/runtime/assembly/skills/index.ts:14-14]() handles their loading. The system prioritizes bundled skills over disk skills with the same ID [apps/x/packages/core/src/runtime/assembly/skills/index.test.ts:94-113](). Disk skills can be added or removed dynamically, and the `refreshDiskSkills` function [apps/x/packages/core/src/runtime/assembly/skills/index.test.ts:115-147]() updates the catalog accordingly.

Sources:
- [apps/x/packages/core/src/runtime/assembly/skills/index.ts:14-14]()
- [apps/x/packages/core/src/runtime/assembly/skills/index.test.ts:94-113]()
- [apps/x/packages/core/src/runtime/assembly/skills/index.test.ts:115-147]()

## Natural Language Space to Code Entity Space

The following diagram illustrates how natural language requests are mapped to specific code entities, particularly focusing on skills and their associated tools.

```mermaid
graph TD
    NL[Natural Language Request] --> A{Agent Reasoning};

    subgraph "Agent Assembly and Skills"
        A --> B{Instruction Composition};
        B --> C[Capability Modes];
        B --> D[Copilot Instructions];
        B --> E[Workspace Context];
        B --> F[Skill Catalog];
    end

    F --> F1[code-with-agents skill];
    F --> F2[spaces skill];
    F --> F3[app-navigation skill];
    F --> F4[charts skill];
    F --> F5[doc-collab skill];
    F --> F6[voice skill];
    F --> F7[apps skill];
    F --> F8[Other Skills];

    F1 -- "Enables" --> T1[code_agent_run tool];
    F2 -- "Enables" --> T2a[listMcpServers];
    F2 -- "Enables" --> T2b[executeMcpTool];
    F2 -- "Enables" --> T2c[spaces-upload-blob];
    F2 -- "Enables" --> T2d[spaces-download-blob];
    F3 -- "Enables" --> T3a[read-view];
    F3 -- "Enables" --> T3b[open-item];
    F3 -- "Enables" --> T3c[open-view];
    F3 -- "Enables" --> T3d[app-read-data];
    F3 -- "Enables" --> T3e[screen-pointer];
    F4 -- "Enables" --> T4[chart rendering tools];
    F5 -- "Enables" --> T5a[file-writeText];
    F5 -- "Enables" --> T5b[file-editText];
    F5 -- "Enables" --> T5c[file-mkdir];

    T1 --> C1[CodeModeManager];
    T1 --> C2[ICodeSessionsRepo];
    T1 --> C3[CodeSessionService];
    T2c --> C4[spaces/orgs.js];
    T2c --> C5[filesystem/files.js];
    T2c --> C6[spaces/blob-cache.js];
    T3e --> C7[IScreenPointerService];

    style T1 fill:#ace,stroke:#ace,stroke-width:2px
    style T2a fill:#ace,stroke:#ace,stroke-width:2px
    style T2b fill:#ace,stroke:#ace,stroke-width:2px
    style T2c fill:#ace,stroke:#ace,stroke-width:2px
    style T2d fill:#ace,stroke:#ace,stroke-width:2px
    style T3a fill:#ace,stroke:#ace,stroke-width:2px
    style T3b fill:#ace,stroke:#ace,stroke-width:2px
    style T3c fill:#ace,stroke:#ace,stroke-width:2px
    style T3d fill:#ace,stroke:#ace,stroke-width:2px
    style T3e fill:#ace,stroke:#ace,stroke-width:2px
    style T4 fill:#ace,stroke:#ace,stroke-width:2px
    style T5a fill:#ace,stroke:#ace,stroke-width:2px
    style T5b fill:#ace,stroke:#ace,stroke-width:2px
    style T5c fill:#ace,stroke:#ace,stroke-width:2px

    style C1 fill:#bcf,stroke:#bcf,stroke-width:2px
    style C2 fill:#bcf,stroke:#bcf,stroke-width:2px
    style C3 fill:#bcf,stroke:#bcf,stroke-width:2px
    style C4 fill:#bcf,stroke:#bcf,stroke-width:2px
    style C5 fill:#bcf,stroke:#bcf,stroke-width:2px
    style C6 fill:#bcf,stroke:#bcf,stroke-width:2px
    style C7 fill:#bcf,stroke:#bcf,stroke-width:2px
```
Sources:
- [apps/x/packages/core/src/runtime/assembly/skills/code-with-agents/skill.ts:1-81]()
- [apps/x/packages/core/src/runtime/assembly/skills/spaces/skill.ts:1-56]()
- [apps/x/packages/core/src/runtime/assembly/skills/app-navigation/skill.ts:1-119]()
- [apps/x/packages/core/src/runtime/assembly/skills/index.ts:101-105]()
- [apps/x/packages/core/src/runtime/assembly/skills/index.ts:80-84]()
- [apps/x/packages/core/src/runtime/tools/domains/code.ts:48-56]()
- [apps/x/packages/core/src/runtime/tools/domains/spaces.ts:105-119]()
- [apps/x/packages/core/src/runtime/tools/domains/screen-pointer.ts:11-21]()
- [apps/x/packages/core/src/code-mode/acp/manager.js]()
- [apps/x/packages/core/src/code-mode/sessions/repo.js]()
- [apps/x/packages/core/src/code-mode/sessions/service.js]()
- [apps/x/packages/core/src/spaces/orgs.js]()
- [apps/x/packages/core/src/filesystem/files.js]()
- [apps/x/packages/core/src/spaces/blob-cache.js]()
- [apps/x/packages/core/src/application/screen-pointer/service.js]()

This diagram illustrates the flow from a user's natural language request to the execution of specific tools and the underlying code entities that implement those tools. The "Agent Reasoning" step involves the composition of instructions from various sources, leading to the selection and execution of a relevant skill and its associated tools. Each tool then interacts with specific services or managers within the Rowboat codebase.

---

# Page: Tool Catalog and Permissions

# Tool Catalog and Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/renderer/src/components/settings/providers-section.tsx](apps/x/apps/renderer/src/components/settings/providers-section.tsx)
- [apps/x/apps/renderer/src/lib/file-types.test.ts](apps/x/apps/renderer/src/lib/file-types.test.ts)
- [apps/x/apps/renderer/src/lib/file-types.ts](apps/x/apps/renderer/src/lib/file-types.ts)
- [apps/x/packages/core/src/filesystem/files.ts](apps/x/packages/core/src/filesystem/files.ts)
- [apps/x/packages/core/src/models/chatgpt-selection.ts](apps/x/packages/core/src/models/chatgpt-selection.ts)
- [apps/x/packages/core/src/models/initial-selection.test.ts](apps/x/packages/core/src/models/initial-selection.test.ts)
- [apps/x/packages/core/src/models/initial-selection.ts](apps/x/packages/core/src/models/initial-selection.ts)
- [apps/x/packages/core/src/models/repo.test.ts](apps/x/packages/core/src/models/repo.test.ts)
- [apps/x/packages/core/src/models/rowboat-selection.ts](apps/x/packages/core/src/models/rowboat-selection.ts)
- [apps/x/packages/core/src/runtime/assembly/permission-metadata.ts](apps/x/packages/core/src/runtime/assembly/permission-metadata.ts)
- [apps/x/packages/core/src/runtime/tools/catalog.test.ts](apps/x/packages/core/src/runtime/tools/catalog.test.ts)
- [apps/x/packages/core/src/runtime/tools/catalog.ts](apps/x/packages/core/src/runtime/tools/catalog.ts)
- [apps/x/packages/core/src/runtime/tools/domains/agent-analysis.ts](apps/x/packages/core/src/runtime/tools/domains/agent-analysis.ts)
- [apps/x/packages/core/src/runtime/tools/domains/app.ts](apps/x/packages/core/src/runtime/tools/domains/app.ts)
- [apps/x/packages/core/src/runtime/tools/domains/background-tasks.ts](apps/x/packages/core/src/runtime/tools/domains/background-tasks.ts)
- [apps/x/packages/core/src/runtime/tools/domains/browser.ts](apps/x/packages/core/src/runtime/tools/domains/browser.ts)
- [apps/x/packages/core/src/runtime/tools/domains/composio.ts](apps/x/packages/core/src/runtime/tools/domains/composio.ts)
- [apps/x/packages/core/src/runtime/tools/domains/files.ts](apps/x/packages/core/src/runtime/tools/domains/files.ts)
- [apps/x/packages/core/src/runtime/tools/domains/image.ts](apps/x/packages/core/src/runtime/tools/domains/image.ts)
- [apps/x/packages/core/src/runtime/tools/domains/live-note.ts](apps/x/packages/core/src/runtime/tools/domains/live-note.ts)
- [apps/x/packages/core/src/runtime/tools/domains/mcp.ts](apps/x/packages/core/src/runtime/tools/domains/mcp.ts)
- [apps/x/packages/core/src/runtime/tools/domains/memory.ts](apps/x/packages/core/src/runtime/tools/domains/memory.ts)
- [apps/x/packages/shared/src/initial-selection.ts](apps/x/packages/shared/src/initial-selection.ts)
- [apps/x/packages/shared/src/rowboat-account.ts](apps/x/packages/shared/src/rowboat-account.ts)

</details>



This page details Rowboat's tool catalog, covering the various tool domains available to agents, the metadata associated with tool permissions, and how filesystem access is managed. The tool catalog is a central component of the agent runtime, enabling agents to interact with the system and external services.

## Tool Catalog

The tool catalog is a collection of built-in tools that agents can invoke. These tools are organized into domains, each responsible for a specific set of functionalities. The `BuiltinTools` object [apps/x/packages/core/src/runtime/tools/catalog.ts:47-141]() serves as the central registry for all built-in tools. The order in which tools are defined in this catalog is significant, as it dictates their order in the model's payload [apps/x/packages/core/src/runtime/tools/catalog.ts:37-44]().

### Tool Domains

Rowboat categorizes its built-in tools into several domains, each managed by a dedicated module. This modularity helps in organizing and maintaining the growing set of agent capabilities.

#### Filesystem (`files`)

Tools in this domain allow agents to interact with the local filesystem. This includes operations like reading, writing, listing, and managing files and directories.

-   **`file-getRoot`**: Retrieves the root directory of the workspace.
-   **`file-readText`**: Reads the content of a text file.
-   **`file-writeText`**: Writes text content to a file.
-   **`file-editText`**: Edits a file by applying a diff.
-   **`file-list`**: Lists contents of a directory.
-   **`file-glob`**: Finds files matching a glob pattern.
-   **`file-grep`**: Searches for patterns within files.
-   **`file-exists`**: Checks if a file or directory exists.
-   **`file-stat`**: Retrieves metadata about a file or directory.
-   **`file-mkdir`**: Creates a new directory.
-   **`file-copy`**: Copies a file or directory.
-   **`file-rename`**: Renames a file or directory.
-   **`file-remove`**: Deletes a file or directory.

Sources:
- [apps/x/packages/core/src/runtime/tools/domains/files.ts]()
- [apps/x/packages/core/src/runtime/tools/catalog.ts:88]()

#### Memory (`memory`)

These tools enable agents to store and retrieve information from their short-term and long-term memory.

-   **`memory-store`**: Stores a piece of information in memory.
-   **`memory-recall`**: Recalls information from memory based on a query.

Sources:
- [apps/x/packages/core/src/runtime/tools/domains/memory.ts]()
- [apps/x/packages/core/src/runtime/tools/catalog.ts:97]()

#### MCP (Multi-Channel Protocol) (`mcp`)

Tools for interacting with external services via the Multi-Channel Protocol.

-   **`mcp-send`**: Sends a message to an MCP channel.
-   **`mcp-receive`**: Receives messages from an MCP channel.

Sources:
- [apps/x/packages/core/src/runtime/tools/domains/mcp.ts]()
- [apps/x/packages/core/src/runtime/tools/catalog.ts:91]()

#### Composio (`composio`)

Tools for integrating with Composio, a platform for connecting to various SaaS applications.

-   **`composio-tool`**: Generic tool for invoking Composio actions.

Sources:
- [apps/x/packages/core/src/runtime/tools/domains/composio.ts]()
- [apps/x/packages/core/src/runtime/tools/catalog.ts:98]()

#### Browser (`browser`)

Tools that allow agents to interact with web browsers, performing actions like navigating, reading content, and interacting with page elements.

-   **`browser-goto`**: Navigates the browser to a specified URL.
-   **`browser-read`**: Reads the content of the current browser page.
-   **`browser-click`**: Clicks an element on the current browser page.
-   **`browser-type`**: Types text into an input field on the current browser page.

Sources:
- [apps/x/packages/core/src/runtime/tools/domains/browser.ts]()
- [apps/x/packages/core/src/runtime/tools/catalog.ts:94]()

#### Image (`image`)

Tools for generating images using configured image models. The image generation process uses the AI SDK and supports various providers like OpenRouter, Google, OpenAI, and Ollama [apps/x/packages/core/src/runtime/tools/domains/image.ts:12-17](). The specific image model is resolved from the user's configuration [apps/x/packages/core/src/runtime/tools/domains/image.ts:99-142]().

-   **`generate-image`**: Generates an image based on a textual prompt.

Sources:
- [apps/x/packages/core/src/runtime/tools/domains/image.ts:1-424]()
- [apps/x/packages/core/src/runtime/tools/catalog.ts:116]()

#### Code (`code`)

Tools for executing code, managing code tasks, and interacting with coding agents.

-   **`code_agent_run`**: Runs a coding agent with a given prompt and working directory [apps/x/packages/core/src/runtime/tools/catalog.ts:93](). This tool handles the lifecycle of a coding session, including broadcasting events and coalescing output [apps/x/packages/core/src/runtime/tools/catalog.test.ts:80-111]().
-   **`code-task-create`**: Creates a new code task.
-   **`code-task-patch`**: Updates an existing code task.
-   **`code-task-run`**: Executes a code task.

Sources:
- [apps/x/packages/core/src/runtime/tools/domains/code.js]()
- [apps/x/packages/core/src/runtime/tools/catalog.ts:93]()
- [apps/x/packages/core/src/runtime/tools/catalog.ts:104]()
- [apps/x/packages/core/src/runtime/tools/catalog.test.ts:42-129]()

#### Spaces (`spaces`)

Tools for interacting with Rowboat Spaces, the collaborative environment.

-   **`spaces-create-post`**: Creates a new post in a Space.
-   **`spaces-list-posts`**: Lists posts in a Space.
-   **`spaces-get-post`**: Retrieves a specific post from a Space.

Sources:
- [apps/x/packages/core/src/runtime/tools/domains/spaces.ts]()
- [apps/x/packages/core/src/runtime/tools/catalog.ts:117]()

#### Live Note (`live-note`)

Tools for managing and interacting with live notes, often used during meetings or active sessions.

-   **`live-note-append`**: Appends content to a live note.
-   **`live-note-get`**: Retrieves the content of a live note.

Sources:
- [apps/x/packages/core/src/runtime/tools/domains/live-note.ts]()
- [apps/x/packages/core/src/runtime/tools/catalog.ts:102]()

#### Background Tasks (`background-tasks`)

Tools for creating, managing, and running background tasks or agents.

-   **`create-background-task`**: Creates a new background task on disk [apps/x/packages/core/src/runtime/tools/domains/background-tasks.ts:71-101](). This tool handles the creation of the task's directory structure and `task.yaml` [apps/x/packages/core/src/runtime/tools/domains/background-tasks.ts:71-74]().
-   **`patch-background-task`**: Updates an existing background task [apps/x/packages/core/src/runtime/tools/domains/background-tasks.ts:103-113]().
-   **`run-background-task-agent`**: Triggers a run of a specified background task agent.

Sources:
- [apps/x/packages/core/src/runtime/tools/domains/background-tasks.ts:1-158]()
- [apps/x/packages/core/src/runtime/tools/catalog.ts:103]()

#### Other Domains

-   **`parsing`**: Tools for parsing various data formats.
-   **`agent-analysis`**: Tools for analyzing agent behavior and performance.
-   **`shell`**: Tools for executing shell commands.
-   **`app`**: Tools for navigating the Rowboat application UI and accessing app data.
    -   `app-navigation`: Drives the Rowboat app UI, allowing navigation to views, reading view content, opening items, and managing saved views [apps/x/packages/core/src/runtime/tools/domains/app.ts:22-63]().
    -   `app-data`: Accesses data within the Rowboat application.
-   **`web`**: Tools for web searching and URL fetching.
    -   `web-search`: Performs web searches.
    -   `fetch-url`: Fetches content from a URL.
-   **`models`**: Tools for interacting with language models.
-   **`notifications`**: Tools for sending notifications.
-   **`todo`**: Tools for managing todo items.
-   **`deck`**: Tools for creating and editing presentations.
-   **`screen-pointer`**: Tools for interacting with the screen pointer.
-   **`voice`**: Tools for voice-related operations (e.g., text-to-speech, transcription).
-   **`home`**: Tools related to the home view.
-   **`text-insert`**: Tools for inserting text.
-   **`spreadsheet`**: Tools for interacting with spreadsheets.

Sources:
- [apps/x/packages/core/src/runtime/tools/catalog.ts:89-117]()
- [apps/x/packages/core/src/runtime/tools/domains/app.ts:1-452]()

### Tool Catalog Structure

The `BuiltinTools` object is a map where keys are tool names and values are tool definitions. Each tool definition includes:

-   `permission`: The permission level required for the tool (e.g., "none", "ask").
-   `description`: A natural language description of the tool's purpose.
-   `inputSchema`: A Zod schema defining the expected input arguments for the tool.
-   `execute`: An asynchronous function that implements the tool's logic.

```typescript
export const BuiltinTools: z.infer<typeof BuiltinToolsSchema> = {
    loadSkill: { /* ... */ },
    ...fileTools,
    ...parsingTools,
    // ... other tool domains
    [SPAWN_AGENT_TOOL_NAME]: { /* ... */ },
};
```
Sources:
- [apps/x/packages/core/src/runtime/tools/catalog.ts:47-141]()

## Permission Metadata and Classification

Tool calls often require specific permissions to execute, especially when interacting with sensitive resources like the filesystem or external commands. Rowboat classifies tool calls and determines if human approval is needed based on predefined rules and user grants.

### Permission Classification Process

The `getToolPermissionMetadata` function [apps/x/packages/core/src/runtime/assembly/permission-metadata.ts:93-149]() is responsible for determining the permission requirements for a given tool call.

1.  **Tool Type Check**: Only `builtin` tools are subject to this permission check [apps/x/packages/core/src/runtime/assembly/permission-metadata.ts:99]().
2.  **Command Execution**: If the tool is `executeCommand`, it checks if the command is blocked by the session's allowed commands [apps/x/packages/core/src/runtime/assembly/permission-metadata.ts:103-115]().
3.  **Filesystem Access**: For file-related tools, it identifies the target files and the operation (read, write, list, search, delete) [apps/x/packages/core/src/runtime/assembly/permission-metadata.ts:46-90]().
    -   It resolves the canonical paths of the target files [apps/x/packages/core/src/runtime/assembly/permission-metadata.ts:126]().
    -   It filters out paths that are outside the workspace [apps/x/packages/core/src/runtime/assembly/permission-metadata.ts:127-129]().
    -   It checks if these outside-workspace paths are covered by persistent or session-specific file access grants [apps/x/packages/core/src/runtime/assembly/permission-metadata.ts:134-137]().
    -   If any paths remain uncovered, a `file` permission request is generated [apps/x/packages/core/src/runtime/assembly/permission-metadata.ts:143-148]().

### Permission Metadata Structure

The `ToolPermissionMetadata` object [apps/x/packages/core/src/runtime/assembly/permission-metadata.ts:11]() can be of two kinds:

-   **`command`**: Indicates that a command execution requires approval.
    -   `commandNames`: An array of command names that need approval.
-   **`file`**: Indicates that a file operation requires approval.
    -   `operation`: The type of file operation (`read`, `write`, `list`, `search`, `delete`).
    -   `paths`: An array of specific file paths that require approval.
    -   `pathPrefix`: A common path prefix for the requested file access, used for granting broader access.

```mermaid
graph TD
    A[Tool Call] --> B{Is Builtin Tool?};
    B -- Yes --> C{Tool Name == "executeCommand"?};
    C -- Yes --> D{Is Command Blocked?};
    D -- Yes --> E[Generate "command" Permission Metadata];
    C -- No --> F{Is File-Related Tool?};
    F -- Yes --> G[Identify File Operation and Paths];
    G --> H[Resolve Canonical Paths];
    H --> I{Are Paths Outside Workspace?};
    I -- Yes --> J{Are Outside Paths Covered by Grants?};
    J -- No --> K[Generate "file" Permission Metadata];
    J -- Yes --> L[No Permission Metadata Needed];
    I -- No --> L;
    F -- No --> L;
    B -- No --> L;
```
**Diagram: Tool Permission Classification Flow**

Sources:
- [apps/x/packages/core/src/runtime/assembly/permission-metadata.ts:1-149]()

## Filesystem Access

Filesystem access is a critical aspect of tool execution, and Rowboat implements robust mechanisms to manage and secure it.

### Path Resolution and Canonicalization

All file paths provided to tools are first resolved and canonicalized to ensure consistent and secure access.

-   **`expandHomePath(inputPath: string)`**: Expands `~` to the user's home directory [apps/x/packages/core/src/filesystem/files.ts:86-98]().
-   **`resolveFilePath(inputPath: string)`**: Resolves an input path to an absolute path, determines if it's inside the workspace, and provides its workspace-relative path if applicable [apps/x/packages/core/src/filesystem/files.ts:100-110]().
-   **`resolveFilePathForPermission(inputPath: string)`**: Further canonicalizes the resolved path using `fs.realpath` to handle symlinks and ensures the most accurate path for permission checks [apps/x/packages/core/src/filesystem/files.ts:144-159](). This is crucial for security, as it prevents path traversal attacks via symlinks.

### Workspace Containment

A key security measure is determining if a path is contained within the Rowboat workspace.

-   **`isPathInside(parent: string, child: string)`**: This function checks if a `child` path is located within a `parent` path. It's exported as the single live containment check to prevent permission bypass risks [apps/x/packages/core/src/filesystem/files.ts:78-81]().

### File Access Grants

Users can grant agents permission to access files outside the workspace. These grants can be persistent or session-specific.

-   **`FileAccessGrant`**: Defines an allowed operation (`read`, `write`, `list`, `search`, `delete`) on a specific `pathPrefix` [apps/x/packages/core/src/runtime/assembly/permission-metadata.ts:13]().
-   **`getFileAccessAllowList()`**: Retrieves the list of persistently configured file access grants [apps/x/packages/core/src/runtime/assembly/permission-metadata.ts:134]().
-   Session-specific grants are also considered during permission checks [apps/x/packages/core/src/runtime/assembly/permission-metadata.ts:135]().

```mermaid
graph TD
    A[User Input Path] --> B[expandHomePath];
    B --> C[resolveFilePath];
    C --> D[resolveFilePathForPermission];
    D --> E{isPathInside(WorkspaceRoot, CanonicalPath)?};
    E -- Yes --> F[Inside Workspace];
    E -- No --> G[Outside Workspace];
    G --> H{Check FileAccessGrants};
    H -- Covered --> I[Access Allowed];
    H -- Not Covered --> J[Permission Request to User];
```
**Diagram: Filesystem Path Resolution and Access Flow**

Sources:
- [apps/x/packages/core/src/filesystem/files.ts:1-711]()
- [apps/x/packages/core/src/runtime/assembly/permission-metadata.ts:1-149]()

---

# Page: Models and Providers

# Models and Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/renderer/src/components/model-selector.test.tsx](apps/x/apps/renderer/src/components/model-selector.test.tsx)
- [apps/x/apps/renderer/src/components/model-selector.tsx](apps/x/apps/renderer/src/components/model-selector.tsx)
- [apps/x/apps/renderer/src/components/settings/model-selection-section.test.tsx](apps/x/apps/renderer/src/components/settings/model-selection-section.test.tsx)
- [apps/x/apps/renderer/src/components/settings/model-selection-section.tsx](apps/x/apps/renderer/src/components/settings/model-selection-section.tsx)
- [apps/x/apps/renderer/src/hooks/use-models.test.tsx](apps/x/apps/renderer/src/hooks/use-models.test.tsx)
- [apps/x/apps/renderer/src/hooks/use-models.ts](apps/x/apps/renderer/src/hooks/use-models.ts)
- [apps/x/apps/renderer/src/lib/deepgram-listen-url.ts](apps/x/apps/renderer/src/lib/deepgram-listen-url.ts)
- [apps/x/packages/core/src/auth/oauth-client.ts](apps/x/packages/core/src/auth/oauth-client.ts)
- [apps/x/packages/core/src/auth/tokens.ts](apps/x/packages/core/src/auth/tokens.ts)
- [apps/x/packages/core/src/config/env.ts](apps/x/packages/core/src/config/env.ts)
- [apps/x/packages/core/src/config/rowboat.ts](apps/x/packages/core/src/config/rowboat.ts)
- [apps/x/packages/core/src/knowledge/generate_title.ts](apps/x/packages/core/src/knowledge/generate_title.ts)
- [apps/x/packages/core/src/knowledge/summarize_meeting.ts](apps/x/packages/core/src/knowledge/summarize_meeting.ts)
- [apps/x/packages/core/src/models/catalog.test.ts](apps/x/packages/core/src/models/catalog.test.ts)
- [apps/x/packages/core/src/models/catalog.ts](apps/x/packages/core/src/models/catalog.ts)
- [apps/x/packages/core/src/models/defaults.ts](apps/x/packages/core/src/models/defaults.ts)
- [apps/x/packages/core/src/models/gateway.test.ts](apps/x/packages/core/src/models/gateway.test.ts)
- [apps/x/packages/core/src/models/gateway.ts](apps/x/packages/core/src/models/gateway.ts)
- [apps/x/packages/core/src/models/local.test.ts](apps/x/packages/core/src/models/local.test.ts)
- [apps/x/packages/core/src/models/local.ts](apps/x/packages/core/src/models/local.ts)
- [apps/x/packages/core/src/models/models-dev.test.ts](apps/x/packages/core/src/models/models-dev.test.ts)
- [apps/x/packages/core/src/models/models-dev.ts](apps/x/packages/core/src/models/models-dev.ts)
- [apps/x/packages/core/src/models/models.ts](apps/x/packages/core/src/models/models.ts)
- [apps/x/packages/core/src/models/repo.ts](apps/x/packages/core/src/models/repo.ts)
- [apps/x/packages/shared/src/models.ts](apps/x/packages/shared/src/models.ts)

</details>



This document covers the technical implementation and configuration of AI model providers in the Rowboat ecosystem. It details how the system manages API keys, provider flavors, model selections, and the persistence of these settings in `models.json`.

---

## Overview

Rowboat uses a unified model configuration system that abstracts multiple LLM providers through the Vercel AI SDK. Configuration is primarily managed via the `IModelConfigRepo` [apps/x/packages/core/src/models/repo.ts:31-44](), which handles persistence, migrations, and provider updates.

The system distinguishes between the **Assistant Model** (the primary default for user interaction) and **Task Models** (specialized overrides for background operations like summarization or title generation) [apps/x/packages/shared/src/models.ts:88-102]().

---

## Configuration Schema (v2)

Configuration is persisted to `models.json` in the workspace directory [apps/x/packages/core/src/models/repo.ts:57-57](). The schema is defined using Zod in `LlmModelConfig` [apps/x/packages/shared/src/models.ts:88-102]().

### Key Schema Components
*   **`providers`**: A map of provider instances (e.g., "openai", "ollama"). Each entry contains the flavor, credentials, and connection preferences like `contextLength` or `reasoningEffort` [apps/x/packages/shared/src/models.ts:15-33]().
*   **`assistantModel`**: The `ModelSelection` (provider + model + effort) used as the global default [apps/x/packages/shared/src/models.ts:95-95]().
*   **`taskModels`**: A set of optional overrides for specific system tasks [apps/x/packages/shared/src/models.ts:64-72]().
*   **`imageModel`**: A `ModelRef` for image generation models, distinct from text models as they do not have reasoning effort [apps/x/packages/shared/src/models.ts:98-103]().
*   **`deferBackgroundTasks`**: A boolean flag that pauses background agents while a chat is active to save local resources [apps/x/packages/shared/src/models.ts:104-108]().

**Sources:** [apps/x/packages/shared/src/models.ts:1-108](), [apps/x/packages/core/src/models/repo.ts:57-57]()

---

## Provider Flavors and Initialization

The `createProvider` function initializes the specific SDK driver based on the `flavor` defined in the configuration [apps/x/packages/core/src/models/models.ts:26-90]().

| Flavor | SDK / Package | Implementation Notes |
| :--- | :--- | :--- |
| `openai` | `@ai-sdk/openai` | Standard OpenAI integration [apps/x/packages/core/src/models/models.ts:29-34]() |
| `anthropic` | `@ai-sdk/anthropic` | Claude models [apps/x/packages/core/src/models/models.ts:41-46]() |
| `google` | `@ai-sdk/google` | Gemini models [apps/x/packages/core/src/models/models.ts:47-52]() |
| `ollama` | `ollama-ai-provider-v2` | Local models; auto-appends `/api` and handles `think` rewrites [apps/x/packages/core/src/models/models.ts:53-69]() |
| `openrouter` | `@openrouter/ai-sdk-provider` | Aggregated provider access [apps/x/packages/core/src/models/models.ts:77-82]() |
| `openai-compatible` | `@ai-sdk/openai-compatible` | For local runtimes like LM Studio [apps/x/packages/core/src/models/models.ts:70-76]() |
| `rowboat` | Internal Gateway | Managed gateway for signed-in users [apps/x/packages/core/src/models/models.ts:83-84]() |
| `codex` | Internal Codex | ChatGPT Plus/Pro subscription bridge [apps/x/packages/core/src/models/models.ts:85-86]() |

**Sources:** [apps/x/packages/core/src/models/models.ts:26-90](), [apps/x/packages/shared/src/models.ts:19-19]()

---

## Model Selection and Task Overrides

Rowboat resolves models hierarchically. If a specific task does not have an override, it falls back to the `assistantModel` [apps/x/packages/core/src/models/defaults.ts:98-109]().

### Task Model Categories
The system defines several specific task slots in `TaskModels` [apps/x/packages/shared/src/models.ts:64-72]():
*   **`knowledgeGraph`**: Used for note creation and email classification [apps/x/packages/core/src/models/defaults.ts:115-117]().
*   **`liveNoteAgent`**: Drives real-time note-taking and routing [apps/x/packages/core/src/models/defaults.ts:120-122]().
*   **`autoPermissionDecision`**: Used by the auto-permission classifier [apps/x/packages/core/src/models/defaults.ts:125-127]().
*   **`meetingNotes`**: Used by `summarizeMeeting` [apps/x/packages/core/src/knowledge/summarize_meeting.ts:140-143]().
*   **`chatTitle`**: Generates titles for new conversations [apps/x/packages/core/src/models/defaults.ts:134-136]().
*   **`backgroundTask`**: Used by the background-task agent and routing classifier [apps/x/packages/core/src/models/defaults.ts:139-141]().
*   **`subagent`**: Explicit override for spawned sub-agents; defaults to the parent turn's model if null [apps/x/packages/core/src/models/defaults.ts:150-153]().

### Reasoning Effort
Reasoning effort (`low`, `medium`, `high`) is selected alongside the model [apps/x/packages/shared/src/models.ts:56-58](). For local models like Ollama, this is mapped to the `think` parameter [apps/x/packages/core/src/models/models.ts:65-68]().

**Sources:** [apps/x/packages/core/src/models/defaults.ts:98-153](), [apps/x/packages/shared/src/models.ts:9-58](), [apps/x/packages/core/src/knowledge/generate_title.ts:33-39]()

---

## Data Flow Diagrams

### Model Configuration Persistence
This diagram shows how user interactions in the UI (Natural Language Space) translate into persistent configuration updates in the codebase (Code Entity Space).

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User changes model in Settings"]
        DefaultReq["System requests model for Chat Title"]
    end

    subgraph "Code Entity Space"
        Selector["apps/x/apps/renderer/src/components/model-selector.tsx"]
        UseModels["apps/x/apps/renderer/src/hooks/use-models.ts"]
        IPC["window.ipc.invoke('models:list')"]
        Repo["apps/x/packages/core/src/models/repo.ts:FSModelConfigRepo"]
        JSON["models.json"]
        GenTitle["apps/x/packages/core/src/knowledge/generate_title.ts"]
        GetChatTitleModel["apps/x/packages/core/src/models/defaults.ts:getChatTitleModel"]
    end

    UserAction --> Selector
    Selector --> UseModels
    UseModels --> IPC
    IPC --> Repo
    Repo -->|writes| JSON
    DefaultReq --> GetChatTitleModel
    GetChatTitleModel -->|calls| Repo
    Repo -->|reads| JSON
    GetChatTitleModel --> GenTitle
```
**Sources:** [apps/x/apps/renderer/src/components/model-selector.tsx:92-99](), [apps/x/packages/core/src/models/repo.ts:57-57](), [apps/x/packages/core/src/knowledge/generate_title.ts:37-39](), [apps/x/packages/core/src/models/defaults.ts:134-136]()

### Model Execution and Capabilities Probing
This diagram illustrates the flow from a request to generate text to the actual instantiation of a language model with specific local settings.

```mermaid
graph TD
    subgraph "Natural Language Space"
        TurnStart["Chat turn starts"]
        LocalProbe["Check if Ollama supports tools"]
    end

    subgraph "Code Entity Space"
        ModelsTS["apps/x/packages/core/src/models/models.ts"]
        CreateLM["createLanguageModel()"]
        ProbeCap["probeModelCapabilities()"]
        LocalTS["apps/x/packages/core/src/models/local.ts"]
        OllamaAPI["Ollama /api/show"]
        LMStudioAPI["LM Studio /api/v0/models"]
        AISDK["ai:generateText"]
    end

    TurnStart --> CreateLM
    CreateLM -->|calls| ModelsTS
    ModelsTS -->|applies| LocalTS
    LocalTS --> AISDK
    LocalProbe --> ProbeCap
    ProbeCap -->|fetches| OllamaAPI
    ProbeCap -->|fetches| LMStudioAPI
```
**Sources:** [apps/x/packages/core/src/models/models.ts:96-102](), [apps/x/packages/core/src/models/models.ts:116-180](), [apps/x/packages/core/src/models/local.ts:1-21]()

---

## Capability Probing

Rowboat performs best-effort capability probing for local runtimes (Ollama and LM Studio) [apps/x/packages/core/src/models/models.ts:116-180]().

*   **Ollama**: Queries `/api/show` to check the `capabilities` list for `tools` and extracts `context_length` from `model_info` [apps/x/packages/core/src/models/models.ts:124-150]().
*   **OpenAI-Compatible (LM Studio)**: Queries `/api/v0/models` to detect `tool_use` and `max_context_length` [apps/x/packages/core/src/models/models.ts:151-173]().

**Sources:** [apps/x/packages/core/src/models/models.ts:116-180]()

---

## Unified Catalog

The `ModelCatalogResult` provides a single source of truth for the UI, listing all connected providers and their available models [apps/x/packages/core/src/models/catalog.ts:49-54]().

*   **Caching**: Successful model lists are cached. Failures are retried after `ERROR_RETRY_MS` (30 seconds) to avoid blocking the UI while still allowing for recovery of local servers [apps/x/packages/core/src/models/catalog.ts:90-94]().
*   **Models.dev Integration**: For cloud providers (OpenAI, Anthropic, Google), Rowboat uses a cached version of `models.dev` data to provide stable model IDs and reasoning metadata [apps/x/packages/core/src/models/catalog.ts:80-80](), [apps/x/packages/core/src/models/models-dev.ts:172-179]().
*   **Gateway Models**: The Rowboat gateway provides its own list of models via `listGatewayModels` [apps/x/packages/core/src/models/gateway.ts:40-58](), which are then annotated with reasoning flags from `models.dev` [apps/x/packages/core/src/models/gateway.ts:51-51]().
*   **Image Models**: A separate catalog, `getImageModelCatalog`, is used for image generation models, which also leverages `models.dev` and the Rowboat gateway's `listGatewayImageModels` [apps/x/packages/core/src/models/gateway.ts:68-86]().

**Sources:** [apps/x/packages/core/src/models/catalog.ts:13-101](), [apps/x/packages/core/src/models/models-dev.ts:148-180](), [apps/x/packages/core/src/models/gateway.ts:40-86]()

---

# Page: Background Agents and Schedules

# Background Agents and Schedules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/renderer/src/extensions/task-block.tsx](apps/x/apps/renderer/src/extensions/task-block.tsx)
- [apps/x/packages/core/src/agent-schedule/runner.ts](apps/x/packages/core/src/agent-schedule/runner.ts)
- [apps/x/packages/core/src/background-tasks/runner.ts](apps/x/packages/core/src/background-tasks/runner.ts)
- [apps/x/packages/core/src/background-tasks/scheduler.ts](apps/x/packages/core/src/background-tasks/scheduler.ts)
- [apps/x/packages/core/src/config/config.ts](apps/x/packages/core/src/config/config.ts)
- [apps/x/packages/core/src/config/strictness_analyzer.ts](apps/x/packages/core/src/config/strictness_analyzer.ts)
- [apps/x/packages/core/src/knowledge/agent_notes.ts](apps/x/packages/core/src/knowledge/agent_notes.ts)
- [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts](apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts)
- [apps/x/packages/core/src/knowledge/inline_task_agent.ts](apps/x/packages/core/src/knowledge/inline_task_agent.ts)
- [apps/x/packages/core/src/knowledge/inline_tasks.ts](apps/x/packages/core/src/knowledge/inline_tasks.ts)
- [apps/x/packages/core/src/knowledge/live-note/runner.ts](apps/x/packages/core/src/knowledge/live-note/runner.ts)
- [apps/x/packages/core/src/knowledge/tag_notes.ts](apps/x/packages/core/src/knowledge/tag_notes.ts)
- [apps/x/packages/core/src/pre_built/config.ts](apps/x/packages/core/src/pre_built/config.ts)
- [apps/x/packages/core/src/pre_built/email-draft.md](apps/x/packages/core/src/pre_built/email-draft.md)
- [apps/x/packages/core/src/pre_built/index.ts](apps/x/packages/core/src/pre_built/index.ts)
- [apps/x/packages/core/src/pre_built/meeting-prep.md](apps/x/packages/core/src/pre_built/meeting-prep.md)
- [apps/x/packages/core/src/pre_built/runner.ts](apps/x/packages/core/src/pre_built/runner.ts)
- [apps/x/packages/core/src/pre_built/types.ts](apps/x/packages/core/src/pre_built/types.ts)
- [apps/x/packages/shared/src/inline-task.ts](apps/x/packages/shared/src/inline-task.ts)

</details>



This page details Rowboat's mechanisms for running automated tasks in the background, including scheduled agents, pre-built agents, inline tasks, agent notes, and live-note runners. These systems allow Rowboat to proactively assist users by performing routine actions, processing information, and generating content without direct user intervention.

## Background Task Runner and Scheduler

Rowboat includes a robust background task system that allows agents to execute tasks based on various triggers, including schedules, events, or manual initiation. This system is managed by the `runner.ts` and `scheduler.ts` modules.

The core logic for running a background task agent resides in `runBackgroundTask` [apps/x/packages/core/src/background-tasks/runner.ts:109-135](). This function ensures that only one instance of a specific task (`slug`) runs at a time [apps/x/packages/core/src/background-tasks/runner.ts:114-118](). It fetches the task configuration, constructs a detailed message for the agent based on the trigger type (manual, cron, window, event), and then initiates a headless agent run using `startHeadlessAgent` or `startWhenPossible` [apps/x/packages/core/src/background-tasks/runner.ts:135]().

The message constructed for the agent includes:
*   Current time and timezone [apps/x/packages/core/src/background-tasks/runner.ts:61-62]()
*   Task instructions [apps/x/packages/core/src/background-tasks/runner.ts:71]()
*   The workspace folder for the task (`bg-tasks/<slug>/`) [apps/x/packages/core/src/background-tasks/runner.ts:65]()
*   Specific directives for coding tasks if `projectId` is present [apps/x/packages/core/src/background-tasks/runner.ts:34-51]()
*   A `buildTriggerBlock` [apps/x/packages/core/src/background-tasks/runner.ts:75]() which provides context about how the task was triggered and decision directives for the agent.

The `scheduler.ts` module is responsible for periodically checking and initiating background tasks. It maintains a state of all defined background tasks and their last run times, ensuring tasks are run according to their configured schedules.

```mermaid
graph TD
    A[User Action / System Event] --> B{Trigger Type?}
    B -- "Manual / Cron / Window" --> C[runBackgroundTask(slug, trigger, context)]
    B -- "Event" --> C

    C --> D{Is task already running?}
    D -- "Yes" --> E[Skip: Task already running]
    D -- "No" --> F[Add task to runningTasks set]

    F --> G[Fetch Task Configuration (task.yaml)]
    G --> H{Is it a Coding Task?}
    H -- "Yes" --> I[Resolve Code Project]
    H -- "No" --> J[Build Agent Message]
    I --> J

    J --> K[Start Headless Agent (startHeadlessAgent / startWhenPossible)]
    K --> L[Agent Executes Task]
    L --> M[Update Task State (e.g., lastRunAt)]
    M --> N[Remove task from runningTasks set]
    N --> O[Return Result]

    subgraph Scheduler
        P[Scheduler Loop (scheduler.ts)] --> Q{Check all defined tasks}
        Q --> R{Should task run now?}
        R -- "Yes" --> C
        R -- "No" --> P
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#faa,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#bbf,stroke:#333,stroke-width:2px
    style L fill:#bbf,stroke:#333,stroke-width:2px
    style M fill:#bbf,stroke:#333,stroke-width:2px
    style N fill:#bbf,stroke:#333,stroke-width:2px
    style O fill:#afa,stroke:#333,stroke-width:2px
    style P fill:#ace,stroke:#333,stroke-width:2px
    style Q fill:#f9f,stroke:#333,stroke-width:2px
    style R fill:#f9f,stroke:#333,stroke-width:2px
```
**Title:** Background Task Execution Flow
Sources:
- [apps/x/packages/core/src/background-tasks/runner.ts:1-276]()
- [apps/x/packages/core/src/background-tasks/scheduler.ts]()

## Agent Schedules

The `agent-schedule` system provides a generic way to schedule any agent to run periodically or at a specific time. This is distinct from background tasks, which are tied to specific `task.yaml` files. Agent schedules are defined in `agent-schedule/runner.ts` [apps/x/packages/core/src/agent-schedule/runner.ts:1-322]().

The `AgentScheduleEntry` schema defines the configuration for a scheduled agent, including its `agentId`, `startingMessage`, and `schedule` type (`cron`, `window`, or `once`) [apps/x/packages/core/src/agent-schedule/runner.ts:5]().

The `AgentRunner` service continuously polls for agents that are due to run.
1.  It loads the current `AgentScheduleConfig` and `AgentScheduleState` [apps/x/packages/core/src/agent-schedule/runner.ts:103-106]().
2.  For each enabled agent, it checks `shouldRunNow` [apps/x/packages/core/src/agent-schedule/runner.ts:103-138]() based on its schedule type and last run time.
3.  If an agent is due, `runAgent` [apps/x/packages/core/src/agent-schedule/runner.ts:143-184]() is called. This updates the agent's state to "running", initiates a headless agent turn with the specified `startingMessage` using `startWhenPossible` [apps/x/packages/core/src/agent-schedule/runner.ts:165](), and then calculates the `nextRunAt` time [apps/x/packages/core/src/agent-schedule/runner.ts:178]() for recurring schedules.
4.  A `triggerRun` function [apps/x/packages/core/src/agent-schedule/runner.ts:27-32]() allows for immediate wake-up of the scheduler, useful for manual triggers.

```mermaid
graph TD
    A[AgentScheduleConfig (agent-schedule.json)] --> B[AgentScheduleState (agent-schedule-state.json)]
    B --> C[AgentRunner Service (runner.ts)]

    C -- "Polls every 1 min" --> D{Check all AgentScheduleEntry}
    D --> E{Is agent enabled and due to run?}
    E -- "No" --> D
    E -- "Yes" --> F[Update AgentState: status="running", startedAt=now]

    F --> G[startWhenPossible(agentId, startingMessage)]
    G --> H[Agent Execution (Headless Turn)]
    H -- "Turn completes" --> I[Calculate nextRunAt based on schedule type]
    I --> J[Update AgentState: status="finished" / "triggered", nextRunAt]

    K[triggerRun()] --> C

    style A fill:#bbf,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#bbf,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
```
**Title:** Agent Schedule Execution Flow
Sources:
- [apps/x/packages/core/src/agent-schedule/runner.ts:1-322]()
- [apps/x/packages/core/src/agent-schedule/repo.ts]()
- [apps/x/packages/core/src/agent-schedule/state-repo.ts]()
- [apps/x/packages/shared/src/agent-schedule.ts]()
- [apps/x/packages/shared/src/agent-schedule-state.ts]()

## Pre-Built Agents

Rowboat includes several pre-built agents designed for common tasks, such as drafting emails and preparing for meetings. These agents are managed by the `pre_built` module [apps/x/packages/core/src/pre_built/runner.ts:1-160]().

The `runner.ts` [apps/x/packages/core/src/pre_built/runner.ts:1-160]() service periodically checks which pre-built agents are enabled and due to run based on their configured `intervalMs` [apps/x/packages/core/src/pre_built/config.ts:36]().
*   `init()` [apps/x/packages/core/src/pre_built/runner.ts:110-130]() starts the service, performing an initial check and then setting up a `setInterval` loop.
*   `checkAndRunAgents()` [apps/x/packages/core/src/pre_built/runner.ts:77-87]() iterates through `PREBUILT_AGENTS` [apps/x/packages/core/src/pre_built/types.ts]() and calls `shouldRunAgent()` [apps/x/packages/core/src/pre_built/config.ts:106-119]() for each.
*   `runAgent(agentName)` [apps/x/packages/core/src/pre_built/runner.ts:23-72]() constructs a message including user context (name, email, domain) [apps/x/packages/core/src/pre_built/runner.ts:46-48]() and then calls `runWhenPossible()` [apps/x/packages/core/src/pre_built/runner.ts:55-61]() to execute the agent. It updates the `lastRunTime` [apps/x/packages/core/src/pre_built/config.ts:100-104]() regardless of success or failure to prevent rapid retries.

Configuration for pre-built agents is stored in `~/.rowboat/config/prebuilt.json` [apps/x/packages/core/src/pre_built/config.ts:13](), and their state (last run times) in `~/.rowboat/pre-built/runner_state.json` [apps/x/packages/core/src/pre_built/config.ts:14]().

### Email Draft Agent

The Email Draft Agent [apps/x/packages/core/src/pre_built/email-draft.md:1-212]() is a pre-built agent designed to automatically draft responses to incoming emails.
*   **Purpose:** Process new emails from `gmail_sync/` [apps/x/packages/core/src/pre_built/email-draft.md:59]() and create draft replies in `pre-built/email-draft/drafts/` [apps/x/packages/core/src/pre_built/email-draft.md:38]().
*   **Workflow:**
    1.  Loads its state from `pre-built/email-draft/state.json` [apps/x/packages/core/src/pre_built/email-draft.md:51](), tracking `lastProcessedTimestamp`, `drafted` email IDs, and `ignored` email IDs.
    2.  Scans `gmail_sync/` for new email files [apps/x/packages/core/src/pre_built/email-draft.md:59]().
    3.  Parses email content to extract sender, subject, date, and body [apps/x/packages/core/src/pre_built/email-draft.md:83-90]().
    4.  Classifies emails to determine if a draft is needed or if it should be ignored (e.g., newsletters, spam) [apps/x/packages/core/src/pre_built/email-draft.md:92-108]().
    5.  Gathers context from `calendar_sync/` [apps/x/packages/core/src/pre_built/email-draft.md:114]() and the knowledge graph (`knowledge/People/`, `knowledge/Organizations/`, `knowledge/Projects/`) [apps/x/packages/core/src/pre_built/email-draft.md:119-121]() to personalize responses.
    6.  Creates a markdown draft file in `pre-built/email-draft/drafts/` [apps/x/packages/core/src/pre_built/email-draft.md:131]() with a specific format [apps/x/packages/core/src/pre_built/email-draft.md:137-165]().
    7.  Updates its state to mark processed emails [apps/x/packages/core/src/pre_built/email-draft.md:177-181]().

### Meeting Prep Agent

The Meeting Prep Agent [apps/x/packages/core/src/pre_built/meeting-prep.md]() (not fully shown in provided content, but inferred from context) would likely follow a similar pattern:
*   **Purpose:** Prepare for upcoming meetings by gathering relevant information.
*   **Workflow (inferred):**
    1.  Scans `calendar_sync/` for upcoming meetings.
    2.  Identifies attendees and topics.
    3.  Searches the knowledge graph (`knowledge/People/`, `knowledge/Organizations/`, `knowledge/Projects/`, `knowledge/Meetings/`) for related notes, past meeting summaries, or contact information.
    4.  Generates a meeting preparation document or summary.
    5.  Stores the output in a designated `pre-built/meeting-prep/` directory.

## Inline Tasks

Inline tasks allow users to embed agent instructions directly within Markdown notes, which can then be executed once or on a schedule. This functionality is handled by `inline_tasks.ts` [apps/x/packages/core/src/knowledge/inline_tasks.ts:1-713]() and the `TaskBlockExtension` [apps/x/apps/renderer/src/extensions/task-block.tsx:68-122]() in the renderer.

*   **Definition:** Inline tasks are defined within Markdown notes using a ````task` code block [apps/x/apps/renderer/src/extensions/task-block.tsx:113](). The content of this block is a JSON object conforming to `inlineTask.InlineTaskBlockSchema` [apps/x/packages/shared/src/inline-task.ts](), specifying an `instruction`, an optional `schedule`, `lastRunAt`, and `targetId` [apps/x/packages/core/src/knowledge/inline_tasks.ts:154-160]().
*   **Scanning:** The `scanForInlineTasks()` function [apps/x/packages/core/src/knowledge/inline_tasks.ts:200-202]() recursively scans the `knowledge/` directory [apps/x/packages/core/src/knowledge/inline_tasks.ts:16]() for Markdown files and parses ````task` blocks [apps/x/packages/core/src/knowledge/inline_tasks.ts:210-212]().
*   **Scheduling:** The `processInlineTasks()` function [apps/x/packages/core/src/knowledge/inline_tasks.ts:300-302]() determines if a task is due to run based on its `schedule` (cron, window, once) and `lastRunAt` timestamp [apps/x/packages/core/src/knowledge/inline_tasks.ts:318-320]().
*   **Execution:** When a task is due, `runInlineTask()` [apps/x/packages/core/src/knowledge/inline_tasks.ts:350-352]() is called. This function uses the `inline_task_agent` [apps/x/packages/core/src/knowledge/inline_tasks.ts:15]() to execute the instruction.
    *   For one-time tasks, the agent executes the instruction and the result is inserted into the note [apps/x/packages/core/src/knowledge/inline_tasks.ts:390-392]().
    *   For scheduled tasks, the agent *only* sets up the schedule markers (`<!--rowboat-schedule:...-->` and `<!--rowboat-instruction:...-->`) [apps/x/packages/core/src/knowledge/inline_tasks.ts:40-65]() within the note, which are then picked up by the `agent-schedule` system.
*   **`inline_task_agent`:** The `inline_task_agent` [apps/x/packages/core/src/knowledge/inline_task_agent.ts:1-227]() is a specialized agent that understands the two modes of inline tasks: one-time execution or setting up a recurring schedule. It uses a specific set of tools, excluding `code_agent_run` to prevent hanging on permission asks [apps/x/packages/core/src/knowledge/inline_task_agent.ts:3-6]().

```mermaid
graph TD
    A[User creates/edits Markdown Note] --> B[```task JSON block```]
    B -- "Parsed by TaskBlockExtension" --> C[InlineTask object]

    subgraph Core Runtime
        D[inline_tasks.ts (Scanner)] -- "Scans knowledge/ dir" --> E[List of InlineTask objects]
        E --> F{processInlineTasks()}
        F -- "For each task" --> G{Is task due to run?}
        G -- "No" --> F
        G -- "Yes" --> H[runInlineTask(task)]

        H --> I[inline_task_agent]
        I -- "One-time task" --> J[Execute instruction directly]
        J --> K[Insert result into note]
        I -- "Scheduled task" --> L[Generate schedule & instruction markers]
        L --> M[Update note with markers]
        M --> N[Agent Schedule System (runner.ts)]
        N --> O[Scheduled Agent Run]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#bbf,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#afa,stroke:#333,stroke-width:2px
    style L fill:#bbf,stroke:#333,stroke-width:2px
    style M fill:#afa,stroke:#333,stroke-width:2px
    style N fill:#ace,stroke:#333,stroke-width:2px
    style O fill:#bbf,stroke:#333,stroke-width:2px
```
**Title:** Inline Task Processing Flow
Sources:
- [apps/x/packages/core/src/knowledge/inline_tasks.ts:1-713]()
- [apps/x/apps/renderer/src/extensions/task-block.tsx:1-122]()
- [apps/x/packages/shared/src/inline-task.ts]()
- [apps/x/packages/core/src/knowledge/inline_task_agent.ts:1-227]()

## Agent Notes

Agent notes are a specialized type of background agent focused on processing user-sent emails and copilot runs to extract relevant information and add it to the user's knowledge graph. This system is implemented in `agent_notes.ts` [apps/x/packages/core/src/knowledge/agent_notes.ts:1-360]().

*   **Purpose:** Automatically process user-generated content (emails, copilot interactions) to enrich the knowledge graph.
*   **Directories:**
    *   `~/.rowboat/gmail_sync/` [apps/x/packages/core/src/knowledge/agent_notes.ts:20]() for incoming emails.
    *   `~/.rowboat/runs/` [apps/x/packages/core/src/knowledge/agent_notes.ts:21]() for copilot run logs.
    *   `~/.rowboat/knowledge/Agent Notes/` [apps/x/packages/core/src/knowledge/agent_notes.ts:22]() for generated notes, with `inbox.md` [apps/x/packages/core/src/knowledge/agent_notes.ts:23]() as a temporary holding file.
*   **Email Processing:**
    1.  `findUserSentEmails()` [apps/x/packages/core/src/knowledge/agent_notes.ts:38-81]() scans `gmail_sync/` for emails sent by the user that haven't been processed yet.
    2.  `extractUserPartsFromEmail()` [apps/x/packages/core/src/knowledge/agent_notes.ts:83-96]() isolates the user's contributions from email threads.
*   **Copilot Run Processing:**
    1.  `findNewCopilotRuns()` [apps/x/packages/core/src/knowledge/agent_notes.ts:119-151]() scans `runs/` for new copilot run logs (`.jsonl` files).
    2.  `extractConversationMessages()` [apps/x/packages/core/src/knowledge/agent_notes.ts:153-189]() extracts user and assistant messages from the run logs.
*   **`processAgentNotes()`:** This is the main loop [apps/x/packages/core/src/knowledge/agent_notes.ts:210-212]() that orchestrates the scanning, extraction, and processing. It uses the `agent_notes_agent` to generate notes from the extracted content.
*   **State Management:** The system uses `AgentNotesState` [apps/x/packages/core/src/knowledge/agent_notes_state.ts]() to track `processedEmails` and `processedRuns` to avoid reprocessing.

## Live-Note Runners

Live notes are dynamic Markdown notes that are automatically updated by an agent based on a defined objective and triggers. The `live-note/runner.ts` [apps/x/packages/core/src/knowledge/live-note/runner.ts:1-218]() module manages this process.

*   **Definition:** A live note is a Markdown file with a `live:` block in its frontmatter, specifying an `objective`, `triggers`, `model`, `provider`, and `effort` [apps/x/packages/core/src/knowledge/live-note/runner.ts:102-120]().
*   **Execution:** `runLiveNoteAgent(filePath, trigger, context)` [apps/x/packages/core/src/knowledge/live-note/runner.ts:90-94]() is the core function.
    1.  It checks if the note is already being processed [apps/x/packages/core/src/knowledge/live-note/runner.ts:95-99]().
    2.  It fetches the `LiveNote` configuration from the note's frontmatter [apps/x/packages/core/src/knowledge/live-note/runner.ts:102-106]().
    3.  It constructs a message for the `live-note-agent` [apps/x/packages/core/src/knowledge/live-note/runner.ts:36-71]() detailing the objective and trigger context.
    4.  It initiates a headless agent run using `startHeadlessAgent` or `startWhenPossible` [apps/x/packages/core/src/knowledge/live-note/runner.ts:125-126](). Manual triggers bypass the `chat-idle` lock [apps/x/packages/core/src/knowledge/live-note/runner.ts:120-124]().
    5.  The agent is instructed to read the current note body with `file-readText` and make incremental edits with `file-editText` to achieve its objective, avoiding modification of the frontmatter [apps/x/packages/core/src/knowledge/live-note/runner.ts:57]().
*   **Concurrency:** A `runningLiveNotes` set [apps/x/packages/core/src/knowledge/live-note/runner.ts:77]() prevents multiple concurrent runs for the same live note.
*   **Triggers:** Live notes can be triggered manually, by cron/window schedules, or by specific events [apps/x/packages/core/src/knowledge/live-note/runner.ts:91](). The `buildTriggerBlock` [apps/x/packages/core/src/knowledge/live-note/runner.ts:57]() function provides the agent with context about the trigger.

## Note Tagging

The `tag_notes.ts` [apps/x/packages/core/src/knowledge/tag_notes.ts:1-259]() module is responsible for automatically adding YAML frontmatter (tags) to untagged Markdown notes in the knowledge graph.

*   **Purpose:** Maintain a structured knowledge graph by ensuring notes have appropriate metadata.
*   **Scanning:** `getUntaggedNotes()` [apps/x/packages/core/src/knowledge/tag_notes.ts:26-77]() scans the `knowledge/` directory for Markdown files that do not yet have frontmatter and have not been previously processed. It considers specific note folders defined by `getNoteTypeDefinitions()` [apps/x/packages/core/src/knowledge/tag_notes.ts:32]().
*   **Batch Processing:** `processUntaggedNotes()` [apps/x/packages/core/src/knowledge/tag_notes.ts:117-119]() processes untagged notes in batches to optimize agent calls.
*   **Agent Interaction:** `tagNoteBatch()` [apps/x/packages/core/src/knowledge/tag_notes.ts:82-112]() constructs a message for the `note_tagging_agent` [apps/x/packages/core/src/knowledge/tag_notes.ts:19](), instructing it to prepend YAML frontmatter with appropriate tags to the provided files. It uses `runWhenPossible()` [apps/x/packages/core/src/knowledge/tag_notes.ts:100]() to execute the agent.
*   **State Management:** `NoteTaggingState` [apps/x/packages/core/src/knowledge/note_tagging_state.ts]() tracks `processedFiles` to prevent reprocessing.

Sources:
- [apps/x/packages/core/src/config/config.ts:1-68]()
- [apps/x/packages/core/src/knowledge/agent_notes.ts:1-360]()
- [apps/x/packages/core/src/knowledge/tag_notes.ts:1-259]()
- [apps/x/packages/core/src/background-tasks/runner.ts:1-276]()
- [apps/x/packages/core/src/knowledge/inline_tasks.ts:1-713]()
- [apps/x/packages/core/src/pre_built/runner.ts:1-160]()
- [apps/x/packages/core/src/knowledge/live-note/runner.ts:1-218]()
- [apps/x/packages/core/src/agent-schedule/runner.ts:1-322]()
- [apps/x/apps/renderer/src/extensions/task-block.tsx:1-122]()
- [apps/x/packages/core/src/pre_built/config.ts:1-144]()
- [apps/x/packages/core/src/pre_built/email-draft.md:1-212]()
- [apps/x/packages/core/src/knowledge/inline_task_agent.ts:1-227]()
- [apps/x/packages/shared/src/inline-task.ts]()
- [apps/x/packages/core/src/pre_built/types.ts]()
- [apps/x/packages/core/src/knowledge/agent_notes_state.ts]()
- [apps/x/packages/core/src/knowledge/note_tagging_state.ts]()

---

# Page: Knowledge Graph and Sync

# Knowledge Graph and Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/packages/core/src/knowledge/README.md](apps/x/packages/core/src/knowledge/README.md)
- [apps/x/packages/core/src/knowledge/agent_notes_agent.ts](apps/x/packages/core/src/knowledge/agent_notes_agent.ts)
- [apps/x/packages/core/src/knowledge/build_graph.ts](apps/x/packages/core/src/knowledge/build_graph.ts)
- [apps/x/packages/core/src/knowledge/classify_thread.ts](apps/x/packages/core/src/knowledge/classify_thread.ts)
- [apps/x/packages/core/src/knowledge/graph_state.ts](apps/x/packages/core/src/knowledge/graph_state.ts)
- [apps/x/packages/core/src/knowledge/note_creation.ts](apps/x/packages/core/src/knowledge/note_creation.ts)
- [apps/x/packages/core/src/knowledge/note_curation.ts](apps/x/packages/core/src/knowledge/note_curation.ts)
- [apps/x/packages/core/src/knowledge/note_system.ts](apps/x/packages/core/src/knowledge/note_system.ts)
- [apps/x/packages/core/src/knowledge/note_tagging_agent.ts](apps/x/packages/core/src/knowledge/note_tagging_agent.ts)
- [apps/x/packages/core/src/knowledge/run_pipeline.ts](apps/x/packages/core/src/knowledge/run_pipeline.ts)
- [apps/x/packages/core/src/knowledge/tag_system.ts](apps/x/packages/core/src/knowledge/tag_system.ts)

</details>



This section provides an overview of Rowboat's knowledge subsystem, which is responsible for ingesting information from external sources, transforming it into local Markdown files, constructing a knowledge graph, and curating the notes.

---

## Purpose and Scope

The Knowledge Graph is the core data structure in the Rowboat X Desktop Application that organizes information from various sources (emails, meetings, notes) into structured, interconnected Markdown files. It uses a local-first approach, storing data in the user's home directory, and employs AI agents to automate entity extraction and relationship mapping.

---

## Directory Structure

The knowledge graph is stored in the `WorkDir` (defined in the system configuration), organized by entity type.

```
~/.rowboat/
├── knowledge/
│   ├── People/           # Individuals (contacts, colleagues)
│   ├── Organizations/    # Companies and teams
│   ├── Projects/         # Initiatives and workstreams
│   ├── Topics/           # Subject matter and concepts
│   ├── Meetings/         # Transcripts from Fireflies/Granola/Rowboat
│   ├── Voice Memos/      # Transcribed recordings from the UI
│   └── Agent Notes/      # AI-generated summaries and instructions
├── gmail_sync/           # Raw synced emails (Markdown)
├── calendar_sync/        # Synced calendar events (JSON)
├── config/
│   ├── tags.json         # Tag definitions and note effects
│   ├── notes.json        # Note templates and extraction guides
│   └── note_creation.json # Strictness configuration
└── knowledge_graph_state.json # Processing state
```

**Sources:** [apps/x/packages/core/src/knowledge/build_graph.ts:30-48](), [apps/x/packages/core/src/knowledge/classify_thread.ts:22-23](), [apps/x/packages/core/src/knowledge/note_system.ts:179-182](), [apps/x/packages/core/src/knowledge/README.md:48-60]()

---

## Knowledge Graph Architecture

### Data Flow Pipeline

The system bridges "Natural Language Space" (raw emails/transcripts) to "Code Entity Space" (structured Markdown files) using a sequence of specialized agents and background services.

```mermaid
flowchart TB
    subgraph "Natural Language Space (Sources)"
        Gmail["Gmail Sync Files<br/>(gmail_sync/*.md)"]
        Calendar["Google Calendar Sync<br/>(calendar_sync/*.json)"]
        Meetings["Fireflies / Granola / Rowboat<br/>(meetings_sync/*.md)"]
        Voice["Voice Memos<br/>(knowledge/Voice Memos/*.md)"]
        Slack["Slack Sync<br/>(slack_sync/*.md)"]
    end
    
    subgraph "Processing Logic (Code Entities)"
        Classifier["classify_thread.ts<br/>(Inbox Classification)"]
        Builder["build_graph.ts<br/>(Main Orchestrator)"]
        Creator["note_creation.ts<br/>(Extraction Agent)"]
        Tagger["note_tagging_agent.ts<br/>(Tagging Agent)"]
        Curation["note_curation.ts<br/>(Gardener Agent)"]
        AgentNotes["agent_notes_agent.ts<br/>(User Profile Agent)"]
    end
    
    subgraph "Knowledge Graph (Markdown Entities)"
        People["knowledge/People/*.md"]
        Orgs["knowledge/Organizations/*.md"]
        Projects["knowledge/Projects/*.md"]
        Topics["knowledge/Topics/*.md"]
        MeetingsNotes["knowledge/Meetings/*.md"]
        VoiceMemosNotes["knowledge/Voice Memos/*.md"]
        AgentNotesFiles["knowledge/Agent Notes/*.md"]
    end

    Gmail --> Classifier
    Classifier -- "Stamps 'knowledge: extract' in frontmatter" --> Builder
    Calendar --> Builder
    Meetings --> Builder
    Voice --> Builder
    Slack --> Builder
    
    Builder -- "Calls NOTE_CREATION_AGENT" --> Creator
    Creator -- "file-writeText / file-editText" --> People & Orgs & Projects & Topics & MeetingsNotes & VoiceMemosNotes
    
    People & Orgs & Projects & Topics & MeetingsNotes & VoiceMemosNotes --> Tagger
    Tagger -- "Adds YAML frontmatter tags" --> People & Orgs & Projects & Topics & MeetingsNotes & VoiceMemosNotes

    People & Orgs & Projects & Topics & MeetingsNotes & VoiceMemosNotes --> Curation
    Curation -- "Consolidates & rewrites notes" --> People & Orgs & Projects & Topics & MeetingsNotes & VoiceMemosNotes

    Builder -- "Processes user-sent emails, copilot convos" --> AgentNotes
    AgentNotes -- "Updates user.md, preferences.md, style/email.md" --> AgentNotesFiles
```

**Sources:** [apps/x/packages/core/src/knowledge/build_graph.ts:25-37](), [apps/x/packages/core/src/knowledge/classify_thread.ts:117-125](), [apps/x/packages/core/src/knowledge/note_creation.ts:57-72](), [apps/x/packages/core/src/knowledge/note_curation.ts:14-14](), [apps/x/packages/core/src/knowledge/README.md:13-15](), [apps/x/packages/core/src/knowledge/note_tagging_agent.ts:16-28](), [apps/x/packages/core/src/knowledge/agent_notes_agent.ts:20-31]()

---

## Sync Services

Rowboat integrates with various external services to ingest data, which then feeds into the knowledge graph. These services run in background loops, handling polling, rate limits, and data transformation into local Markdown files.

For details, see [Sync Services](#4.1).

---

## Graph Building and Notes

The core of the knowledge subsystem involves building and maintaining the graph. This includes the `build_graph` orchestrator, the `note_creation` agent for initial extraction, the `note_tagging_agent` for adding structured metadata, and the `note_curation` agent for ongoing maintenance.

### Entity Types and Templates

Rowboat uses a schema-on-write approach. Each entity type has a specific folder and is processed according to definitions provided to the agents. Templates are managed via `note_system.ts` and seeded into `config/notes.json`.

| Entity Type | Folder | Key Metadata Fields |
| :--- | :--- | :--- |
| **People** | `People/` | Role, Organization, Email, Aliases, First Met |
| **Organizations** | `Organizations/` | Type, Industry, Relationship, Domain |
| **Projects** | `Projects/` | Type, Status, Started, Decisions |
| **Topics** | `Topics/` | Keywords, Aliases, Log |
| **Meetings** | `Meetings/` | Date, Attendees, Source (Fireflies/Granola/Rowboat) |

**Sources:** [apps/x/packages/core/src/knowledge/note_system.ts:14-175](), [apps/x/packages/core/src/knowledge/build_graph.ts:30-48]()

### Graph Building Process

The `build_graph.ts` orchestrator runs a background loop (every 15 seconds) to process new content. [apps/x/packages/core/src/knowledge/build_graph.ts:40-40]()

#### 1. Change Detection
The system uses a hybrid **mtime + hash** approach to minimize AI token usage. It first compares the file modification time; if changed, it computes a content hash to confirm an actual change occurred before processing.
**Sources:** [apps/x/packages/core/src/knowledge/README.md:33-44](), [apps/x/packages/core/src/knowledge/graph_state.ts:67-86]()

#### 2. Inbox Classification
Emails are pre-processed by `classify_thread.ts`. This agent assigns an `importance` level and a `knowledge` verdict (`extract` or `skip`).
*   **Admission Logic:** `emailAdmission` checks for the `knowledge: extract` verdict in the file frontmatter. If missing, it waits for the classifier to finish. [apps/x/packages/core/src/knowledge/build_graph.ts:107-115]()
*   **Noise Filtering:** `hasNoiseLabels` identifies tags with `type: 'noise'` (e.g., cold outreach) to skip extraction. [apps/x/packages/core/src/knowledge/build_graph.ts:60-94](), [apps/x/packages/core/src/knowledge/tag_system.ts:38-38]()

#### 3. Note Creation Rules
The `note_creation` agent follows strict non-negotiable rules to maintain graph integrity:
*   **Owner Exclusion:** The owner never gets a `People` note; they are referred to as "I/me". [apps/x/packages/core/src/knowledge/note_creation.ts:44-45]()
*   **Email Reply Gate:** A new `People` or `Organization` note from an email requires the user to have replied at least once in the thread. [apps/x/packages/core/src/knowledge/note_creation.ts:47-47]()
*   **Batch Isolation:** Relationships are only created if evidenced within a single source file to prevent "hallucinated" connections from batch processing. [apps/x/packages/core/src/knowledge/note_creation.ts:74-83]()

#### 4. Note Tagging
The `note_tagging_agent.ts` processes knowledge notes to add YAML frontmatter with categorized tags and info attributes. This helps in organizing and querying the knowledge graph.
**Sources:** [apps/x/packages/core/src/knowledge/note_tagging_agent.ts:16-28]()

#### 5. Knowledge Curation ("The Gardener")
To prevent note rot, `note_curation.ts` performs a daily pass on heavily updated notes.
*   **Threshold:** Notes with $\ge 8$ activity entries qualify for curation. [apps/x/packages/core/src/knowledge/README.md:13-15]()
*   **Logic:** It collapses old activity into monthly summaries, promotes recurring patterns to "Key facts", and retires stale "Open items". [apps/x/packages/core/src/knowledge/note_curation.ts:63-85]()

#### 6. Agent Notes
The `agent_notes_agent.ts` maintains notes about the user in `knowledge/Agent Notes/`, including `user.md` (identity and context facts), `preferences.md` (general preferences), and `style/email.md` (email writing style patterns).
**Sources:** [apps/x/packages/core/src/knowledge/agent_notes_agent.ts:20-31]()

For details, see [Graph Building and Notes](#4.2).

---

## Meetings and Transcription

Rowboat includes functionality for detecting, transcribing, and summarizing meetings. This involves monitoring microphone activity, providing real-time notifications, and generating live notes.

For details, see [Meetings and Transcription](#4.3).

---

## Implementation Details

### State Management
State is persisted in `knowledge_graph_state.json` via the `GraphState` interface, tracking `mtime`, `hash`, and `lastProcessed` timestamps for every file.
**Sources:** [apps/x/packages/core/src/knowledge/graph_state.ts:14-15](), [apps/x/packages/core/src/knowledge/README.md:48-60]()

### Pipeline Runner
The `run_pipeline.ts` script provides a standalone CLI for executing the graph building and note tagging steps, useful for testing and debugging.
**Sources:** [apps/x/packages/core/src/knowledge/run_pipeline.ts:1-21]()

### Workspace Operations
The graph builder interacts with the filesystem through `workspace.ts`, which provides safe path resolution (preventing traversal) and standardized `readFile`/`writeFile` operations.
**Sources:** [apps/x/packages/core/src/workspace/workspace.ts:38-49](), [apps/x/packages/core/src/workspace/workspace.ts:192-210]()

---

## Navigation and Search

The UI provides three primary modes for interacting with the graph:

1.  **Graph View:** A force-directed SVG visualization (`graph-view.tsx`) using repulsion and spring forces to cluster related entities.
2.  **Bases View:** A tabular interface (`bases-view.tsx`) for searching and filtering notes based on frontmatter metadata (e.g., `status`, `industry`).
3.  **Files View:** A hierarchical tree view (`knowledge-view.tsx`) for direct file management.

```mermaid
sequenceDiagram
    participant UI as GraphView (renderer)
    participant Sim as Simulation Logic
    participant IPC as Workspace IPC
    participant Core as @x/core
    
    UI->>IPC: "workspace:readdir" (knowledge/)
    IPC->>Core: "fs.readdirSync" (knowledge/)
    Core-->>IPC: DirEntry[] with stats
    IPC-->>UI: DirEntry[] with stats
    UI->>Sim: Initialize NodePosition (SIMULATION_STEPS=240)
    loop Physics Loop
        Sim->>Sim: Apply REPULSION (5800) & SPRING_STRENGTH (0.0038)
    end
    Sim-->>UI: Final x/y positions
    UI->>UI: Render SVG Nodes & Edges
```

**Sources:** [apps/x/apps/renderer/src/components/graph-view.tsx:36-42](), [apps/x/apps/renderer/src/components/knowledge-view.tsx:49-55](), [apps/x/apps/renderer/src/components/bases-view.tsx:53-59](), [apps/x/packages/core/src/workspace/workspace.ts:126-132]()

---

# Page: Sync Services

# Sync Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/packages/core/src/application/notification/service.test.ts](apps/x/packages/core/src/application/notification/service.test.ts)
- [apps/x/packages/core/src/config/note_creation_config.ts](apps/x/packages/core/src/config/note_creation_config.ts)
- [apps/x/packages/core/src/knowledge/contact_filters.ts](apps/x/packages/core/src/knowledge/contact_filters.ts)
- [apps/x/packages/core/src/knowledge/email/store.ts](apps/x/packages/core/src/knowledge/email/store.ts)
- [apps/x/packages/core/src/knowledge/gmail-rate-limit.test.ts](apps/x/packages/core/src/knowledge/gmail-rate-limit.test.ts)
- [apps/x/packages/core/src/knowledge/gmail-rate-limit.ts](apps/x/packages/core/src/knowledge/gmail-rate-limit.ts)
- [apps/x/packages/core/src/knowledge/gmail_contacts.ts](apps/x/packages/core/src/knowledge/gmail_contacts.ts)
- [apps/x/packages/core/src/knowledge/gmail_sent_contacts.ts](apps/x/packages/core/src/knowledge/gmail_sent_contacts.ts)
- [apps/x/packages/core/src/knowledge/granola/sync.ts](apps/x/packages/core/src/knowledge/granola/sync.ts)
- [apps/x/packages/core/src/knowledge/limit_event_items.ts](apps/x/packages/core/src/knowledge/limit_event_items.ts)
- [apps/x/packages/core/src/knowledge/sync_calendar.ts](apps/x/packages/core/src/knowledge/sync_calendar.ts)
- [apps/x/packages/core/src/knowledge/sync_fireflies.ts](apps/x/packages/core/src/knowledge/sync_fireflies.ts)
- [apps/x/packages/core/src/knowledge/sync_gmail.test.ts](apps/x/packages/core/src/knowledge/sync_gmail.test.ts)
- [apps/x/packages/core/src/knowledge/sync_gmail.ts](apps/x/packages/core/src/knowledge/sync_gmail.ts)
- [apps/x/packages/core/src/services/service_logger.ts](apps/x/packages/core/src/services/service_logger.ts)

</details>



This page documents the background sync services in the Desktop Application (Rowboat X) that automatically pull data from external sources. These services run independently in the Electron main process and sync data to local directories in the workspace directory (typically `~/.rowboat/`), where it is subsequently processed by the Knowledge Graph agents.

## Overview

The Desktop Application includes primary sync services that run continuously in the background. These services are initialized during the application startup sequence and managed via a service-based architecture.

| Service | Source | Sync Directory | Interval | Authentication |
|---------|--------|----------------|----------|----------------|
| **Gmail Sync** | Google Gmail API | `inbox_lists/` | 30 seconds | OAuth2 (Google) |
| **Calendar Sync** | Google Calendar API | `calendar_sync/` | 30 seconds | OAuth2 (Google) |
| **Fireflies Sync** | Fireflies API (via MCP) | `knowledge/Meetings/fireflies/` | 30 minutes | OAuth2 + MCP |
| **Granola Sync** | Granola API | `knowledge/Meetings/granola/` | 5 minutes | Local token extraction |

**Sources:** [apps/x/packages/core/src/knowledge/sync_gmail.ts:87-89](), [apps/x/packages/core/src/knowledge/sync_calendar.ts:140-143](), [apps/x/packages/core/src/knowledge/sync_fireflies.ts:10-11](), [apps/x/packages/core/src/knowledge/granola/sync.ts:21-23]()

## Sync Service Architecture

The background services are orchestrated within the Electron `main` process and interface with the core logic and local filesystem. The UI monitors these services via the `SyncStatusBar` component, which listens for `ServiceEvent` types like `run_start`, `run_complete`, and `error`.

### Service Event Flow Diagram

```mermaid
graph TB
    subgraph "Electron Main Process [@x/core/knowledge]"
        GmailLoop["sync_gmail.ts"]
        CalLoop["sync_calendar.ts"]
        FFLoop["sync_fireflies.ts"]
        GranolaLoop["granola/sync.ts"]
    end
    
    subgraph "Service Infrastructure [@x/core/services]"
        Logger["service_logger.ts<br/>serviceLogger.start()"]
        Events["@x/shared/dist/service-events.js<br/>ServiceEvent Schema"]
    end

    subgraph "Renderer Process UI [apps/renderer/src]"
        StatusBar["sidebar-content.tsx<br/>SyncStatusBar Component"]
        BillingHook["useBilling.ts<br/>useBilling()"]
    end

    GmailLoop --> Logger
    CalLoop --> Logger
    FFLoop --> Logger
    GranolaLoop --> Logger
    Logger -- "Emits ServiceEvent" --> Events
    Events -- "Listened by" --> StatusBar
    StatusBar -- "Display Status" --> User((User))
    User -- "Checks Account" --> BillingHook
```

**Sources:** [apps/x/packages/core/src/knowledge/sync_gmail.ts:9](), [apps/x/packages/core/src/knowledge/sync_calendar.ts:8](), [apps/x/packages/core/src/knowledge/sync_fireflies.ts:5](), [apps/x/packages/core/src/knowledge/granola/sync.ts:7]()

## Gmail Sync Service

The Gmail sync service retrieves email threads and converts them into JSON snapshots for the local knowledge base.

### Sync Mechanism
The service utilizes the `google-auth-library` and `googleapis` to fetch message threads. It handles multi-part messages by decoding Base64 payloads and converting HTML to Markdown using `htmlToMarkdownBody` [apps/x/packages/core/src/knowledge/sync_gmail.ts:173-202]().

### Data Flow and Processing
1.  **Thread Retrieval**: Fetches threads and stores them as `EmailThreadSnapshot` objects in `inbox_lists/` using `writeCachedSnapshot` [apps/x/packages/core/src/knowledge/email/store.ts:136-155]().
2.  **Contact Indexing**: The `gmail_contacts.ts` module scans these snapshots to build a contact index, scoring them based on recency and frequency [apps/x/packages/core/src/knowledge/gmail_contacts.ts:66-100](). The `gmail_sent_contacts.ts` module also builds a contact index from sent emails [apps/x/packages/core/src/knowledge/gmail_sent_contacts.ts:195-198]().
3.  **Rate Limiting**: The `gmail-rate-limit.ts` module provides mechanisms to detect and handle Gmail API rate limits, including `isRateLimitError`, `rateLimitDeadlineMs`, `inRequestRetryWaitMs`, and `noteGmailRateLimit` [apps/x/packages/core/src/knowledge/gmail-rate-limit.ts:48-117]().
4.  **Thread Management**: The service provides functions like `archiveThread`, `trashThread`, and `markThreadRead` which synchronize local UI actions back to the Google servers [apps/x/packages/core/src/knowledge/sync_gmail.ts:99-139]().
5.  **UI Presentation**: The `email-view.tsx` component renders these threads, applying `prepareEmailHtml` to tag and hide quoted content for a clean interface.

**Sources:** [apps/x/packages/core/src/knowledge/sync_gmail.ts:12-202](), [apps/x/packages/core/src/knowledge/gmail_contacts.ts:14-100](), [apps/x/packages/core/src/knowledge/gmail_sent_contacts.ts:195-198](), [apps/x/packages/core/src/knowledge/gmail-rate-limit.ts:48-117](), [apps/x/packages/core/src/knowledge/email/store.ts:136-155]()

## Calendar Sync Service

The Calendar sync service tracks events and generates digests of upcoming schedules.

### Sync Logic
-   **Incremental Sync**: The service performs periodic checks every 30 seconds and maintains local JSON files for each event in `calendar_sync/` [apps/x/packages/core/src/knowledge/sync_calendar.ts:140-141]().
-   **Event Summarization**: `summarizeCalendarSync` generates a Markdown block for each event including `Time`, `Organizer`, `Location`, and `Attendees` [apps/x/packages/core/src/knowledge/sync_calendar.ts:70-117]().
-   **Write-Path Hooks**: `persistSyncedEvent` allows immediate local persistence of events created via the UI before the next poll cycle [apps/x/packages/core/src/knowledge/sync_calendar.ts:183-189]().

**Sources:** [apps/x/packages/core/src/knowledge/sync_calendar.ts:70-189]()

## Fireflies & Granola Sync Services

These services focus on meeting transcripts and notes.

### Fireflies Processing
-   **Rate Limiting**: Implements `callWithRateLimit` with exponential backoff for 429 errors [apps/x/packages/core/src/knowledge/sync_fireflies.ts:119-157]().
-   **Format Conversion**: Handles "toon" format transcripts, parsing them into structured `FirefliesTranscriptSentence` objects via `parseToonTranscript`.

### Granola Integration
-   **Token Extraction**: Uniquely, Granola sync extracts authentication tokens directly from the Granola desktop app's local config file at `~/Library/Application Support/Granola/supabase.json` [apps/x/packages/core/src/knowledge/granola/sync.ts:66-94]().
-   **Document Fetching**: Uses the `/v2/get-documents` API with a `SyncState` to track `syncedDocs` by ID and version [apps/x/packages/core/src/knowledge/granola/sync.ts:177-197](), [apps/x/packages/core/src/knowledge/granola/sync.ts:201-211]().

**Sources:** [apps/x/packages/core/src/knowledge/sync_fireflies.ts:119-157](), [apps/x/packages/core/src/knowledge/granola/sync.ts:66-211]()

## Note Creation Configuration

The `note_creation_config.ts` module manages the strictness level for note creation, which influences how aggressively the system creates notes from synced data.

### Configuration Details
-   **Strictness Levels**: `NoteCreationStrictness` can be `low`, `medium`, or `high` [apps/x/packages/core/src/config/note_creation_config.ts:5]().
-   **Persistence**: The configuration is stored in `~/.rowboat/config/note_creation.json` [apps/x/packages/core/src/config/note_creation_config.ts:13]().
-   **Functions**:
    -   `getNoteCreationStrictness()`: Reads the current strictness level [apps/x/packages/core/src/config/note_creation_config.ts:53]().
    -   `setNoteCreationStrictness(strictness)`: Sets the strictness level [apps/x/packages/core/src/config/note_creation_config.ts:61]().
    -   `isStrictnessConfigured()`: Checks if strictness has been auto-configured [apps/x/packages/core/src/config/note_creation_config.ts:70]().
    -   `markStrictnessConfigured()`: Marks strictness as configured [apps/x/packages/core/src/config/note_creation_config.ts:77]().
    -   `getNoteCreationAgentSuffix()`: Returns the agent file name suffix based on strictness (e.g., `note_creation_medium`) [apps/x/packages/core/src/config/note_creation_config.ts:96]().
    -   `isOnboardingComplete()`: Checks if the note creation onboarding flow is complete [apps/x/packages/core/src/config/note_creation_config.ts:104]().
    -   `markOnboardingComplete()`: Marks the onboarding as complete [apps/x/packages/core/src/config/note_creation_config.ts:118]().

**Sources:** [apps/x/packages/core/src/config/note_creation_config.ts:1-140]()

## Sync Trigger Logic

While services run on timers, they can be manually "woken up" for immediate execution using a `wakeResolve` promise pattern.

### Immediate Wake Flow Diagram

```mermaid
graph LR
    subgraph "Code Entity Space"
        Trigger["sync_gmail.ts:<br/>triggerSync()"]
        Sleep["interruptibleSleep()"]
        Resolver["wakeResolve()"]
    end

    subgraph "Natural Language Space"
        UserConnect["User Refreshes Service"]
        ImmediateSync["Immediate Background Sync Run"]
    end

    UserConnect --> Trigger
    Trigger --> Resolver
    Resolver -->|"resolves promise"| Sleep
    Sleep --> ImmediateSync
```

**Sources:** [apps/x/packages/core/src/knowledge/sync_gmail.ts:150-170](), [apps/x/packages/core/src/knowledge/sync_calendar.ts:149-170](), [apps/x/packages/core/src/knowledge/sync_fireflies.ts:19-40](), [apps/x/packages/core/src/knowledge/granola/sync.ts:31-52]()

## Knowledge Graph Integration

Synced data flows into the knowledge graph and is monitored via the `AccountSettings` and `useBilling` hooks to ensure the user has sufficient credits for advanced processing like email labeling or graph building.

### Billing and Usage Integration
-   **Credit Monitoring**: The `useBilling` hook fetches `BillingInfo` which includes `monthly`, `daily`, and `store` credit buckets.
-   **UI Indicators**: `CreditUsageBar` in the settings UI visualizes the consumption of credits by these background services.

**Sources:** [apps/x/packages/core/src/application/notification/service.test.ts:1-10]()

---

# Page: Graph Building and Notes

# Graph Building and Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/packages/core/src/knowledge/README.md](apps/x/packages/core/src/knowledge/README.md)
- [apps/x/packages/core/src/knowledge/agent_notes_agent.ts](apps/x/packages/core/src/knowledge/agent_notes_agent.ts)
- [apps/x/packages/core/src/knowledge/build_graph.ts](apps/x/packages/core/src/knowledge/build_graph.ts)
- [apps/x/packages/core/src/knowledge/classify_thread.ts](apps/x/packages/core/src/knowledge/classify_thread.ts)
- [apps/x/packages/core/src/knowledge/file-lock.ts](apps/x/packages/core/src/knowledge/file-lock.ts)
- [apps/x/packages/core/src/knowledge/graph_state.ts](apps/x/packages/core/src/knowledge/graph_state.ts)
- [apps/x/packages/core/src/knowledge/note_creation.ts](apps/x/packages/core/src/knowledge/note_creation.ts)
- [apps/x/packages/core/src/knowledge/note_curation.ts](apps/x/packages/core/src/knowledge/note_curation.ts)
- [apps/x/packages/core/src/knowledge/note_system.ts](apps/x/packages/core/src/knowledge/note_system.ts)
- [apps/x/packages/core/src/knowledge/note_tagging_agent.ts](apps/x/packages/core/src/knowledge/note_tagging_agent.ts)
- [apps/x/packages/core/src/knowledge/run_pipeline.ts](apps/x/packages/core/src/knowledge/run_pipeline.ts)
- [apps/x/packages/core/src/knowledge/tag_system.ts](apps/x/packages/core/src/knowledge/tag_system.ts)
- [apps/x/packages/core/src/workspace/wiki-link-rewrite.ts](apps/x/packages/core/src/workspace/wiki-link-rewrite.ts)
- [apps/x/packages/core/src/workspace/workspace.ts](apps/x/packages/core/src/workspace/workspace.ts)

</details>



This page details the mechanisms behind Rowboat's knowledge graph construction and note management. It covers the `build_graph` process, the systems for note creation, curation, and tagging, thread classification, pipeline runs, graph state management, workspace wiki-link rewriting, and file locking. The core idea is to transform various input sources (emails, meetings, voice memos, Slack messages, etc.) into a structured, local-first Markdown knowledge base.

## Graph Building (`build_graph`)

The `build_graph` function [apps/x/packages/core/src/knowledge/build_graph.ts:29-29]() is the main orchestrator for building the Obsidian-style knowledge graph. It sequentially runs topic extraction and note creation agents on content files. The process involves several steps: identifying files to process, running agents, and updating the graph state.

The `NOTES_OUTPUT_DIR` [apps/x/packages/core/src/knowledge/build_graph.ts:30-30]() is set to `~/.rowboat/knowledge`, where all generated notes are stored. The primary agent responsible for note creation is `note_creation` [apps/x/packages/core/src/knowledge/build_graph.ts:31-31]().

### Pipeline Runs

The graph building process is initiated by various sync services (e.g., Gmail, Fireflies, Granola, Slack) after they fetch new or updated data. These services save the data as Markdown files in their respective directories and then trigger `buildGraph()` [apps/x/packages/core/src/knowledge/README.md:67-67]().

The `buildGraph` function [apps/x/packages/core/src/knowledge/build_graph.ts:29-29]() performs the following high-level steps:
1.  **Loads State**: Retrieves the current processing state from `knowledge_graph_state.json` [apps/x/packages/core/src/knowledge/graph_state.ts:28-28]().
2.  **Scans Source Directories**: Identifies files from configured knowledge sources [apps/x/packages/core/src/knowledge/build_graph.ts:41-44]().
3.  **Filters Files**: Uses the change detection strategy to identify only new or changed files that require processing [apps/x/packages/core/src/knowledge/graph_state.ts:107-138]().
4.  **Processes Files**: For each file, it runs the `note_creation` agent. Importantly, it processes one source file per agent run to prevent cross-file entity contamination [apps/x/packages/core/src/knowledge/README.md:73-73]().
5.  **Updates State**: After each successful batch, the state is updated incrementally [apps/x/packages/core/src/knowledge/graph_state.ts:46-53]().

#### Diagram: Knowledge Graph Building Pipeline

```mermaid
graph TD
    A[Sync Services: Gmail, Fireflies, Slack, etc.] --> B{New/Updated Data?};
    B -- Yes --> C[Save as Markdown Files in WorkDir];
    C --> D[Call buildGraph()];
    D --> E[Load GraphState (knowledge_graph_state.json)];
    E --> F{Identify Files To Process};
    F -- New/Changed Files --> G[Run note_creation Agent on each file];
    G --> H[Extract Entities: People, Orgs, Projects, Topics];
    H --> I[Create/Update Notes in WorkDir/knowledge/];
    I --> J[Update GraphState];
    J --> K[Commit to Version History];
    K --> L[Curate Notes (curateNotes())];
    L --> M[Update GraphState];
    M --> N[Commit to Version History];
    N --> O[End Pipeline Run];
    F -- No New/Changed Files --> O;

    subgraph "Core Runtime"
        G; H; I;
    end
    subgraph "Knowledge Subsystem"
        E; F; J; K; L; M; N; O;
    end
    subgraph "External Integrations"
        A;
    end
```
Sources: [apps/x/packages/core/src/knowledge/build_graph.ts:29-31](), [apps/x/packages/core/src/knowledge/build_graph.ts:41-44](), [apps/x/packages/core/src/knowledge/README.md:67-75](), [apps/x/packages/core/src/knowledge/graph_state.ts:28-28](), [apps/x/packages/core/src/knowledge/graph_state.ts:46-53](), [apps/x/packages/core/src/knowledge/graph_state.ts:107-138]()

## Graph State Management

The knowledge graph system uses a state management module, `graph_state.ts` [apps/x/packages/core/src/knowledge/graph_state.ts:1-149](), to track which files have been processed. This ensures that only new or modified files are re-processed, optimizing performance.

### Change Detection Strategy

The system employs a hybrid `mtime` (modification time) + hash approach for change detection [apps/x/packages/core/src/knowledge/README.md:34-43]():
1.  **Quick Check (mtime)**: The `hasFileChanged` function [apps/x/packages/core/src/knowledge/graph_state.ts:67-87]() first compares the file's modification time. If the `mtime` is unchanged, the file is considered unchanged and skipped.
2.  **Verification (Content Hash)**: If the `mtime` has changed, a content hash is computed using `computeFileHash` [apps/x/packages/core/src/knowledge/graph_state.ts:57-61](). If the hash is the same, it indicates a false positive (mtime changed but content didn't), and the file is skipped. If the hash is different, the file has genuinely changed and is processed.

### State File Structure

The state is stored in `WorkDir/knowledge_graph_state.json` [apps/x/packages/core/src/knowledge/graph_state.ts:12-12](). The `GraphState` interface [apps/x/packages/core/src/knowledge/graph_state.ts:19-23]() defines its structure:
-   `processedFiles`: A record mapping file paths to `FileState` objects.
-   `lastBuildTime`: ISO timestamp of the last successful graph build.
-   `lastCurationTime`: Optional ISO timestamp of the last note curation pass.

The `FileState` interface [apps/x/packages/core/src/knowledge/graph_state.ts:13-17]() includes:
-   `mtime`: ISO timestamp of the last modification.
-   `hash`: Content hash of the file.
-   `lastProcessed`: ISO timestamp of when the file was last processed.

Functions like `loadState` [apps/x/packages/core/src/knowledge/graph_state.ts:28-40]() and `saveState` [apps/x/packages/core/src/knowledge/graph_state.ts:46-53]() handle reading from and writing to this JSON file.

### Resetting State

To force reprocessing of all files, the `resetState` function [apps/x/packages/core/src/knowledge/graph_state.ts:143-149]() can be called, which clears the `knowledge_graph_state.json` file.

Sources: [apps/x/packages/core/src/knowledge/graph_state.ts:1-149](), [apps/x/packages/core/src/knowledge/README.md:34-43]()

## Note Creation and Curation Systems

The knowledge graph relies on agents to create and maintain Markdown notes.

### Note Creation Agent (`note_creation`)

The `note_creation` agent [apps/x/packages/core/src/knowledge/build_graph.ts:31-31]() is responsible for extracting entities and structured information from source files and generating new notes or updating existing ones. Its raw prompt [apps/x/packages/core/src/knowledge/note_creation.ts:1-1396]() outlines strict rules for note generation, including:
-   **Context**: Current date and time, and how to reason about chronological order of sources.
-   **Hard Rules**: A set of non-negotiable rules covering identity, linking, placeholder text, frontmatter/body consistency, and source interpretation. For example, the owner never gets a People note [apps/x/packages/core/src/knowledge/note_creation.ts:42-42](), and purely inbound emails create no new notes of any type [apps/x/packages/core/src/knowledge/note_creation.ts:47-47]().
-   **Task**: A detailed breakdown of the agent's responsibilities, including determining source type, evaluating processing worthiness, searching for related notes, resolving entities, extracting structured information, detecting state changes, and creating/updating notes.
-   **Source Scoping (Batch Isolation)**: Emphasizes that files in a request are independent, and relationships should only be inferred from co-occurrence within a single source file or existing notes [apps/x/packages/core/src/knowledge/note_creation.ts:74-83]().

The agent uses `file-writeText`, `file-readText`, `file-editText`, `file-list`, `file-mkdir`, and `file-grep` tools [apps/x/packages/core/src/knowledge/note_creation.ts:4-23]() to interact with the file system.

#### Note Type Definitions

The system defines various note types (People, Organizations, Projects, Topics, Meetings) with corresponding folders, templates, and extraction guides [apps/x/packages/core/src/knowledge/note_system.ts:14-175](). These definitions are stored in `WorkDir/config/notes.json` [apps/x/packages/core/src/knowledge/note_system.ts:179-179]() and can be retrieved using `getNoteTypeDefinitions` [apps/x/packages/core/src/knowledge/note_system.ts:194-209]().

### Note Curation Agent (`note_curation`)

The `note_curation` agent [apps/x/packages/core/src/knowledge/note_curation.ts:1-104]() acts as a "gardener" to prevent notes from bloating and decaying over time. It performs a daily curation pass (`curateNotes()` in `build_graph.ts`) to rewrite the most accumulated notes. Its prompt [apps/x/packages/core/src/knowledge/note_curation.ts:15-104]() includes:
-   **Non-Negotiable Rules**: Ensures no new facts are invented, no substance is deleted, and notes are rewritten completely with a single `file-writeText` operation.
-   **Task**: Rewrites a single existing note to be maximally useful *today*, reorganizing, compressing, promoting, and repairing information without inventing new facts.
-   **Quality Contract**: A detailed set of rules for curation, including identity and perspective repair, structural repair, consolidation (e.g., collapsing old activity entries into monthly summaries [apps/x/packages/core/src/knowledge/note_curation.ts:64-67]()), promotion of patterns into key facts, inference hygiene, and temporal hygiene.

Sources: [apps/x/packages/core/src/knowledge/note_creation.ts:1-1396](), [apps/x/packages/core/src/knowledge/note_curation.ts:1-104](), [apps/x/packages/core/src/knowledge/note_system.ts:14-175](), [apps/x/packages/core/src/knowledge/note_system.ts:179-179](), [apps/x/packages/core/src/knowledge/note_system.ts:194-209]()

## Tagging System

The `tag_system.ts` module [apps/x/packages/core/src/knowledge/tag_system.ts:1-200]() defines the structure and management of tags used in the knowledge graph. Tags are crucial for classifying notes and emails.

### Tag Definitions

Tags are defined by the `TagDefinition` interface [apps/x/packages/core/src/knowledge/tag_system.ts:19-27](), which includes:
-   `tag`: The tag string (e.g., 'customer', 'sales').
-   `type`: The category of the tag (e.g., 'relationship', 'topic', 'noise').
-   `applicability`: Where the tag can be applied ('email', 'notes', 'both').
-   `description`: A brief explanation of the tag's purpose.
-   `noteEffect`: Whether an email with this tag should create notes ('create'), be skipped ('skip'), or has no effect ('none') [apps/x/packages/core/src/knowledge/tag_system.ts:26-26]().

Default tag definitions are provided [apps/x/packages/core/src/knowledge/tag_system.ts:31-64]() and are used to seed `WorkDir/config/tags.json`. The `getTagDefinitions` function [apps/x/packages/core/src/knowledge/build_graph.ts:19-19]() retrieves these definitions.

### Note Tagging Agent (`note_tagging_agent`)

The `note_tagging_agent` [apps/x/packages/core/src/knowledge/note_tagging_agent.ts:1-141]() is responsible for classifying notes and prepending YAML frontmatter with categorized tags and metadata attributes. Its instructions [apps/x/packages/core/src/knowledge/note_tagging_agent.ts:16-136]() detail:
-   Reading note content and determining its type.
-   Classifying the note using the Rowboat Tag System.
-   Extracting attributes from the `## Info` or `## About` sections.
-   Using `file-editText` to prepend YAML frontmatter, converting keys to snake_case, stripping wiki-link syntax, and handling aliases as lists.
-   Strict rules for tag selection, ensuring at least one relationship or topic tag, and a source tag.

Sources: [apps/x/packages/core/src/knowledge/tag_system.ts:1-200](), [apps/x/packages/core/src/knowledge/note_tagging_agent.ts:1-141](), [apps/x/packages/core/src/knowledge/build_graph.ts:19-19]()

## Thread Classification

Email threads, particularly from Gmail, undergo classification to determine their importance, category, and whether they should contribute to the knowledge graph. This is handled by `classify_thread.ts` [apps/x/packages/core/src/knowledge/classify_thread.ts:1-376]().

The `emailAdmission` function [apps/x/packages/core/src/knowledge/build_graph.ts:107-115]() determines if an email file should be processed:
-   `'wait'`: No frontmatter yet, meaning the inbox classifier hasn't stamped a verdict. The file is held and retried later.
-   `'skip'`: Stamped `knowledge: skip` or contains noise tags. The file is marked processed and never extracted. The `hasNoiseLabels` function [apps/x/packages/core/src/knowledge/build_graph.ts:60-94]() checks for noise tags defined in the tag system.
-   `'process'`: Admitted for knowledge extraction.

The `classifyThread` function (not fully shown, but implied by `Classification` interface [apps/x/packages/core/src/knowledge/classify_thread.ts:117-125]()) uses a language model to generate a `Classification` object, which includes:
-   `importance`: 'important' or 'other'.
-   `category`: An `EmailCategory` string, which can be a built-in ID or a user-defined label from the `email_labels` registry.
-   `knowledge`: 'extract' or 'skip', indicating whether the knowledge graph pipeline should process this thread.
-   `summary`: A one- or two-sentence summary.
-   `draftResponse`: A complete draft reply.

The classification process considers various inputs, including:
-   Email style guide [apps/x/packages/core/src/knowledge/classify_thread.ts:22-34]().
-   Upcoming calendar events [apps/x/packages/core/src/knowledge/classify_thread.ts:42-80]().
-   User's email address [apps/x/packages/core/src/knowledge/classify_thread.ts:92-105]().
-   Importance and category feedback from the user.
-   User-defined email instructions and labels [apps/x/packages/core/src/knowledge/classify_thread.ts:18-20]().

Sources: [apps/x/packages/core/src/knowledge/classify_thread.ts:1-376](), [apps/x/packages/core/src/knowledge/build_graph.ts:60-94](), [apps/x/packages/core/src/knowledge/build_graph.ts:107-115]()

## Workspace Wiki-Link Rewriting and File Locking

The knowledge graph relies on Markdown files with wiki-style links (e.g., `[[People/John Doe]]`). When files are renamed or moved, these links need to be updated to maintain graph integrity.

### Wiki-Link Rewriting

The `wiki-link-rewrite.ts` module [apps/x/packages/core/src/workspace/wiki-link-rewrite.ts:1-170]() handles the rewriting of wiki links. The `rewriteWikiLinksForRenamedKnowledgeFile` function [apps/x/packages/core/src/workspace/wiki-link-rewrite.ts:130-170]() is the primary entry point.
-   It takes the old and new relative paths of a renamed knowledge file.
-   It first checks if both paths are valid knowledge Markdown paths [apps/x/packages/core/src/workspace/wiki-link-rewrite.ts:138-140]().
-   It then collects all knowledge Markdown files in the workspace [apps/x/packages/core/src/workspace/wiki-link-rewrite.ts:94-128]().
-   For each file, it reads the content and uses `rewriteWikiLinksInMarkdown` [apps/x/packages/core/src/workspace/wiki-link-rewrite.ts:43-91]() to find and update `[[links]]` that point to the old file path.
-   The `WIKI_LINK_REGEX` [apps/x/packages/core/src/workspace/wiki-link-rewrite.ts:4-4]() is used to identify wiki links.
-   Special handling is included for bare self-name matches and preserving Markdown extensions.

### File Locking

To prevent race conditions and ensure data integrity during file operations, especially when multiple agents or processes might be modifying files, a file locking mechanism is used. The `withFileLock` function [apps/x/packages/core/src/workspace/workspace.ts:10-10]() (defined in `file-lock.ts`) provides a way to execute a critical section of code with an exclusive lock on a file. This is particularly important for operations like `file-writeText` or `file-editText` performed by agents.

Sources: [apps/x/packages/core/src/workspace/wiki-link-rewrite.ts:1-170](), [apps/x/packages/core/src/workspace/workspace.ts:10-10]()

## Diagram: Natural Language Space to Code Entity Space

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_A["User's Email/Meeting/Voice Memo"]
        NL_B["User's Intent/Preferences"]
        NL_C["Knowledge Graph Concepts: People, Orgs, Projects, Topics"]
        NL_D["Email Importance/Category"]
        NL_E["Note Curation Goals: Summarize, Promote, Repair"]
    end

    subgraph "Code Entity Space"
        CE_A["apps/x/packages/core/src/knowledge/sync_*.ts (e.g., sync_gmail.ts)"]
        CE_B["apps/x/packages/core/src/knowledge/build_graph.ts::buildGraph()"]
        CE_C["apps/x/packages/core/src/knowledge/graph_state.ts::GraphState"]
        CE_D["apps/x/packages/core/src/knowledge/note_creation.ts::getRaw() (Agent Prompt)"]
        CE_E["apps/x/packages/core/src/knowledge/note_system.ts::NoteTypeDefinition"]
        CE_F["apps/x/packages/core/src/knowledge/classify_thread.ts::classifyThread()"]
        CE_G["apps/x/packages/core/src/knowledge/tag_system.ts::TagDefinition"]
        CE_H["apps/x/packages/core/src/knowledge/note_curation.ts::getRaw() (Agent Prompt)"]
        CE_I["apps/x/packages/core/src/workspace/wiki-link-rewrite.ts::rewriteWikiLinksForRenamedKnowledgeFile()"]
        CE_J["apps/x/packages/core/src/knowledge/file-lock.ts::withFileLock()"]
        CE_K["apps/x/packages/core/src/knowledge/note_tagging_agent.ts::getRaw() (Agent Prompt)"]
    end

    NL_A --> CE_A;
    CE_A --> CE_B;
    CE_B --> CE_C;
    CE_B --> CE_D;
    CE_D --> CE_E;
    NL_D --> CE_F;
    CE_F --> CE_D;
    CE_D --> CE_G;
    NL_E --> CE_H;
    CE_H --> CE_C;
    CE_D --> CE_I;
    CE_H --> CE_J;
    CE_D --> CE_K;
    CE_K --> CE_G;

    style NL_A fill:#fff,stroke:#333,stroke-width:2px
    style NL_B fill:#fff,stroke:#333,stroke-width:2px
    style NL_C fill:#fff,stroke:#333,stroke-width:2px
    style NL_D fill:#fff,stroke:#333,stroke-width:2px
    style NL_E fill:#fff,stroke:#333,stroke-width:2px

    style CE_A fill:#f9f,stroke:#333,stroke-width:2px
    style CE_B fill:#f9f,stroke:#333,stroke-width:2px
    style CE_C fill:#f9f,stroke:#333,stroke-width:2px
    style CE_D fill:#f9f,stroke:#333,stroke-width:2px
    style CE_E fill:#f9f,stroke:#333,stroke-width:2px
    style CE_F fill:#f9f,stroke:#333,stroke-width:2px
    style CE_G fill:#f9f,stroke:#333,stroke-width:2px
    style CE_H fill:#f9f,stroke:#333,stroke-width:2px
    style CE_I fill:#f9f,stroke:#333,stroke-width:2px
    style CE_J fill:#f9f,stroke:#333,stroke-width:2px
    style CE_K fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [apps/x/packages/core/src/knowledge/sync_gmail.ts](), [apps/x/packages/core/src/knowledge/build_graph.ts:29-29](), [apps/x/packages/core/src/knowledge/graph_state.ts:19-23](), [apps/x/packages/core/src/knowledge/note_creation.ts:1-1396](), [apps/x/packages/core/src/knowledge/note_system.ts:14-175](), [apps/x/packages/core/src/knowledge/classify_thread.ts:117-125](), [apps/x/packages/core/src/knowledge/tag_system.ts:19-27](), [apps/x/packages/core/src/knowledge/note_curation.ts:1-104](), [apps/x/packages/core/src/workspace/wiki-link-rewrite.ts:130-170](), [apps/x/packages/core/src/knowledge/file-lock.ts](), [apps/x/packages/core/src/knowledge/note_tagging_agent.ts:1-141]()

---

# Page: Meetings and Transcription

# Meetings and Transcription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/main/native/mic-monitor.swift](apps/x/apps/main/native/mic-monitor.swift)
- [apps/x/apps/main/src/meeting-popup.ts](apps/x/apps/main/src/meeting-popup.ts)
- [apps/x/apps/main/src/notification/electron-notification-service.ts](apps/x/apps/main/src/notification/electron-notification-service.ts)
- [apps/x/apps/renderer/src/components/billing-error-dialog.tsx](apps/x/apps/renderer/src/components/billing-error-dialog.tsx)
- [apps/x/apps/renderer/src/components/meeting-detected-popup.tsx](apps/x/apps/renderer/src/components/meeting-detected-popup.tsx)
- [apps/x/apps/renderer/src/hooks/use-rowboat-config.test.tsx](apps/x/apps/renderer/src/hooks/use-rowboat-config.test.tsx)
- [apps/x/apps/renderer/src/hooks/use-rowboat-config.ts](apps/x/apps/renderer/src/hooks/use-rowboat-config.ts)
- [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts](apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts)
- [apps/x/apps/renderer/src/hooks/useRowboatAccount.ts](apps/x/apps/renderer/src/hooks/useRowboatAccount.ts)
- [apps/x/apps/renderer/src/hooks/useVoiceMode.ts](apps/x/apps/renderer/src/hooks/useVoiceMode.ts)
- [apps/x/packages/core/src/application/notification/service.ts](apps/x/packages/core/src/application/notification/service.ts)
- [apps/x/packages/core/src/knowledge/generate_title.ts](apps/x/packages/core/src/knowledge/generate_title.ts)
- [apps/x/packages/core/src/knowledge/summarize_meeting.ts](apps/x/packages/core/src/knowledge/summarize_meeting.ts)
- [apps/x/packages/core/src/meetings/detector.ts](apps/x/packages/core/src/meetings/detector.ts)
- [apps/x/packages/core/src/models/defaults.ts](apps/x/packages/core/src/models/defaults.ts)
- [apps/x/packages/core/src/models/models.ts](apps/x/packages/core/src/models/models.ts)
- [apps/x/packages/core/src/models/repo.ts](apps/x/packages/core/src/models/repo.ts)
- [apps/x/packages/core/src/voice/voice.ts](apps/x/packages/core/src/voice/voice.ts)
- [apps/x/packages/shared/src/models.ts](apps/x/packages/shared/src/models.ts)
- [apps/x/packages/shared/src/notification-settings.ts](apps/x/packages/shared/src/notification-settings.ts)

</details>



This page details Rowboat's features for meeting management, including detection, notifications, live transcription, summarization, and title generation. These features aim to streamline the meeting workflow by providing automated assistance.

## Meeting Detection and Notifications

Rowboat includes a native mic-monitor that detects when a user is in a meeting. This detection triggers a small, non-intrusive popup notification, allowing the user to quickly initiate note-taking.

### Mic-Monitor Implementation

The mic-monitor is implemented natively to efficiently detect active audio input. On macOS, this is handled by `mic-monitor.swift` [apps/x/apps/main/native/mic-monitor.swift](). This component continuously monitors audio input to determine if a meeting is in progress.

### Meeting Popup

When a meeting is detected, a `MeetingDetectedPopup` [apps/x/apps/renderer/src/components/meeting-detected-popup.tsx]() is displayed. This popup is a small, frameless Electron `BrowserWindow` [apps/x/apps/main/src/meeting-popup.ts:2-3]() that appears in the top-left corner of the active display. It's designed to float over other applications, including fullscreen meeting apps, without stealing focus [apps/x/apps/main/src/meeting-popup.ts:109-112]().

The popup displays a title (either "Meeting detected" or the calendar event summary) and the application name where the meeting is taking place (e.g., "Chrome", "Teams") [apps/x/apps/main/src/meeting-popup.ts:81-86](). It includes a "Take notes" button and an auto-dismiss timer. The timer pauses on hover, and a longer fallback timer is set in the main process for crash safety [apps/x/apps/main/src/meeting-popup.ts:25-26, apps/x/apps/main/src/meeting-popup.ts:157-157]().

The `initMeetingPopup` function [apps/x/apps/main/src/meeting-popup.ts:48-50]() registers a handler for the "Take notes" action, which then triggers the main application's meeting note-taking flow.

#### Meeting Popup Data Flow

```mermaid
graph TD
    A[Mic-Monitor (native)] --> B{Meeting Detected?};
    B -- Yes --> C[Main Process: showMeetingPopup];
    C --> D[Electron BrowserWindow (Meeting Popup)];
    D -- "meetingDetect:payload" event --> E[Renderer Process: MeetingDetectedPopup component];
    E -- User clicks "Take notes" --> F[Renderer Process: act("take-notes")];
    F -- "meetingDetect:action" IPC invoke --> G[Main Process: handleMeetingPopupAction];
    G -- "take-notes" action --> H[Main Process: onTakeNotes callback];
    H --> I[Main Application: Meeting Notes Flow];
    D -- Auto-dismiss or User clicks "Dismiss" --> J[Main Process: closeMeetingPopup];
```
Sources:
- [apps/x/apps/main/src/meeting-popup.ts:2-3]()
- [apps/x/apps/main/src/meeting-popup.ts:25-26]()
- [apps/x/apps/main/src/meeting-popup.ts:48-50]()
- [apps/x/apps/main/src/meeting-popup.ts:81-86]()
- [apps/x/apps/main/src/meeting-popup.ts:109-112]()
- [apps/x/apps/main/src/meeting-popup.ts:157-157]()
- [apps/x/apps/main/native/mic-monitor.swift]()
- [apps/x/apps/renderer/src/components/meeting-detected-popup.tsx]()

### Meeting Notes Ready Notification

Once meeting notes have been generated, a notification is sent to the user. This is managed by the `NotificationCategorySchema` which includes `meeting_notes_ready` [apps/x/packages/shared/src/notification-settings.ts:13-13](). The `ElectronNotificationService` [apps/x/apps/main/src/notification/electron-notification-service.ts]() and `NotificationService` [apps/x/packages/core/src/application/notification/service.ts]() handle the display of these notifications.

Sources:
- [apps/x/apps/main/src/notification/electron-notification-service.ts]()
- [apps/x/packages/core/src/application/notification/service.ts]()
- [apps/x/packages/shared/src/notification-settings.ts:13-13]()

## Meeting Transcription

Rowboat leverages Deepgram for real-time meeting transcription. The `useMeetingTranscription` hook [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts]() in the renderer process manages the state and logic for recording and transcribing meetings.

### Transcription Process

1.  **Audio Capture**: The system captures audio from both the microphone and system audio (loopback). On macOS, `ScreenCaptureKit` is used for system audio.
2.  **Deepgram WebSocket Connection**: An authenticated WebSocket connection is established with Deepgram. Authentication can be via a Rowboat account (using an access token) or a local Deepgram API key [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:102-107](). The `buildDeepgramListenUrl` function [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts:3-3]() constructs the Deepgram API URL with specific parameters for meeting transcription, including `multichannel` and `diarize` [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts:14-15]().
3.  **Audio Streaming**: Audio chunks are streamed to Deepgram.
4.  **Real-time Transcription**: Deepgram returns interim and final transcription results. The `onmessage` handler [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:120-135]() processes these messages, updating the `transcriptBufferRef` and `interimRef`.
5.  **Silence Detection**: The system monitors audio levels to detect periods of silence. If silence exceeds a threshold, the user is nudged to stop recording, or recording stops automatically after a longer period [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts:39-41](). This includes special handling for post-calendar event silence [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts:41-41]().
6.  **Headphone Detection**: `detectHeadphones` [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts:69-81]() attempts to determine if headphones are in use, which can influence audio capture behavior.

### Transcript Formatting

The raw transcript entries (speaker and text) are formatted into a Markdown note. This includes frontmatter with metadata like `type: meeting`, `source: rowboat`, `title`, and `date`. If a calendar event is linked, its details are serialized into the frontmatter as a JSON string [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts:101-124](). The formatted transcript also includes a `#` heading and the raw transcript text within a ````transcript` block [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts:128-142]().

#### Meeting Transcription Data Flow

```mermaid
graph TD
    A[User initiates transcription] --> B[useMeetingTranscription hook];
    B --> C{Cached Auth?};
    C -- No --> D[refreshAuth (useRowboatAccount, fetchRowboatConfig)];
    D --> E[IPC: voice:getConfig];
    E --> F[Cached Auth];
    C -- Yes --> F;
    F --> G[connectWs: Establish Deepgram WebSocket];
    G -- Audio Stream --> H[Deepgram API];
    H -- Real-time Transcripts --> I[useMeetingTranscription: onmessage handler];
    I --> J[Update interimText, transcriptBufferRef];
    J --> K[Silence Detection Logic];
    K -- Silence detected --> L{Prompt User / Auto-stop};
    L -- Stop --> M[finalizeDeepgramStream];
    M --> N[formatTranscript];
    N --> O[Meeting Note (Markdown)];
```
Sources:
- [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts]()
- [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts:3-3]()
- [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts:14-15]()
- [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts:39-41]()
- [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts:41-41]()
- [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts:69-81]()
- [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts:101-124]()
- [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts:128-142]()
- [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:102-107]()
- [apps/x/apps/renderer/src/hooks/useVoiceMode.ts:120-135]()
- [apps/x/apps/renderer/src/hooks/useRowboatAccount.ts]()
- [apps/x/apps/renderer/src/hooks/use-rowboat-config.ts]()
- [apps/x/apps/renderer/src/hooks/use-rowboat-config.test.tsx]()

## Meeting Summarization

After transcription, the raw meeting transcript can be summarized using an LLM. The `summarizeMeeting` function [apps/x/packages/core/src/knowledge/summarize_meeting.ts:140-141]() is responsible for this process.

### Summarization Logic

1.  **Model Selection**: The `getMeetingNotesModel` function [apps/x/packages/core/src/models/defaults.ts:131-133]() determines the appropriate LLM and provider for summarization based on user configuration.
2.  **Context Provision**: The `summarizeMeeting` function [apps/x/packages/core/src/knowledge/summarize_meeting.ts:140-141]() can be provided with a `meetingStartTime` and `calendarEventJson`.
    *   `loadRecentCalendarEvents` [apps/x/packages/core/src/knowledge/summarize_meeting.ts:39-88]() loads calendar events from the `calendar_sync` directory that are within a 3-hour window of the meeting time.
    *   `loadCalendarEventContext` [apps/x/packages/core/src/knowledge/summarize_meeting.ts:96-138]() loads a specific calendar event if linked, including attendee and organizer information from the source file.
3.  **Prompt Construction**: A detailed `SYSTEM_PROMPT` [apps/x/packages/core/src/knowledge/summarize_meeting.ts:13-33]() guides the LLM to create concise, well-organized notes. It includes rules for calendar matching, speaker attribution, and markdown formatting.
4.  **LLM Call**: The `generateText` function [apps/x/packages/core/src/knowledge/summarize_meeting.ts:3-3]() is used to call the selected language model with the system prompt, transcript, and calendar event context.
5.  **Reasoning Options**: `directCallReasoningOptions` [apps/x/packages/core/src/knowledge/summarize_meeting.ts:6-6]() applies reasoning effort settings to the LLM call.

### Summarization Model Configuration

The model used for meeting notes summarization is configured via `models.json`. The `getMeetingNotesModel` function [apps/x/packages/core/src/models/defaults.ts:131-133]() retrieves the `ModelSelection` for the `meetingNotes` task category. This allows users to specify a particular model and reasoning effort for summarization, overriding the default assistant model if desired [apps/x/packages/core/src/models/defaults.ts:98-109]().

Sources:
- [apps/x/packages/core/src/knowledge/summarize_meeting.ts:3-3]()
- [apps/x/packages/core/src/knowledge/summarize_meeting.ts:6-6]()
- [apps/x/packages/core/src/knowledge/summarize_meeting.ts:13-33]()
- [apps/x/packages/core/src/knowledge/summarize_meeting.ts:39-88]()
- [apps/x/packages/core/src/knowledge/summarize_meeting.ts:96-138]()
- [apps/x/packages/core/src/knowledge/summarize_meeting.ts:140-141]()
- [apps/x/packages/core/src/models/defaults.ts:98-109]()
- [apps/x/packages/core/src/models/defaults.ts:131-133]()
- [apps/x/packages/core/src/models/models.ts]()
- [apps/x/packages/core/src/models/repo.ts]()
- [apps/x/packages/shared/src/models.ts]()

## Title Generation

Rowboat can automatically generate concise titles for chat sessions, including those initiated from meeting notes. The `generateChatTitle` function [apps/x/packages/core/src/knowledge/generate_title.ts:33-33]() handles this.

### Title Generation Logic

1.  **Input Processing**: The first message of a conversation is trimmed and normalized. A maximum input character limit (`MAX_INPUT_CHARS`) [apps/x/packages/core/src/knowledge/generate_title.ts:24-24]() is applied to keep the LLM call efficient.
2.  **Model Selection**: `getChatTitleModel` [apps/x/packages/core/src/models/defaults.ts:135-137]() selects the appropriate LLM for title generation.
3.  **Prompt**: A `SYSTEM_PROMPT` [apps/x/packages/core/src/knowledge/generate_title.ts:8-20]() provides clear rules for title generation, including length constraints and formatting.
4.  **LLM Call**: `generateText` [apps/x/packages/core/src/knowledge/generate_title.ts:1-1]() is used to generate the title. Reasoning effort is typically set to 'low' for this task to ensure snappy responses [apps/x/packages/core/src/knowledge/generate_title.ts:44-46]().
5.  **Post-processing**: The generated title is cleaned (removing quotes, punctuation) and validated against length and word count rules [apps/x/packages/core/src/knowledge/generate_title.ts:63-71]().

### Title Generation Model Configuration

Similar to summarization, the model for chat title generation is configured via `models.json`. The `getChatTitleModel` function [apps/x/packages/core/src/models/defaults.ts:135-137]() retrieves the `ModelSelection` for the `chatTitle` task category, allowing for specific model and effort overrides [apps/x/packages/core/src/models/defaults.ts:98-109]().

Sources:
- [apps/x/packages/core/src/knowledge/generate_title.ts:1-1]()
- [apps/x/packages/core/src/knowledge/generate_title.ts:8-20]()
- [apps/x/packages/core/src/knowledge/generate_title.ts:24-24]()
- [apps/x/packages/core/src/knowledge/generate_title.ts:33-33]()
- [apps/x/packages/core/src/knowledge/generate_title.ts:44-46]()
- [apps/x/packages/core/src/knowledge/generate_title.ts:63-71]()
- [apps/x/packages/core/src/models/defaults.ts:98-109]()
- [apps/x/packages/core/src/models/defaults.ts:135-137]()
- [apps/x/packages/core/src/models/models.ts]()
- [apps/x/packages/core/src/models/repo.ts]()
- [apps/x/packages/shared/src/models.ts]()

## Live Notes

The meeting transcription feature directly supports live note-taking by providing real-time transcription that can be saved as a Markdown note. The `useMeetingTranscription` hook [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts]() is the primary component enabling this functionality. The formatted transcript, including frontmatter and speaker diarization, forms the basis of the live note.

Sources:
- [apps/x/apps/renderer/src/hooks/useMeetingTranscription.ts]()

---

# Page: Code Mode

# Code Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/renderer/src/components/code/code-agent-options.ts](apps/x/apps/renderer/src/components/code/code-agent-options.ts)
- [apps/x/apps/renderer/src/components/code/code-agent-status.ts](apps/x/apps/renderer/src/components/code/code-agent-status.ts)
- [apps/x/apps/renderer/src/components/code/code-session-header.tsx](apps/x/apps/renderer/src/components/code/code-session-header.tsx)
- [apps/x/apps/renderer/src/components/code/code-view.tsx](apps/x/apps/renderer/src/components/code/code-view.tsx)
- [apps/x/apps/renderer/src/components/code/session-rail.tsx](apps/x/apps/renderer/src/components/code/session-rail.tsx)
- [apps/x/apps/renderer/src/components/code/use-code-sessions.ts](apps/x/apps/renderer/src/components/code/use-code-sessions.ts)
- [apps/x/packages/core/src/code-mode/git/service.ts](apps/x/packages/core/src/code-mode/git/service.ts)
- [apps/x/packages/core/src/code-mode/sessions/service.ts](apps/x/packages/core/src/code-mode/sessions/service.ts)
- [apps/x/packages/core/src/code-mode/sessions/status-tracker.ts](apps/x/packages/core/src/code-mode/sessions/status-tracker.ts)
- [apps/x/packages/core/src/home/threads.ts](apps/x/packages/core/src/home/threads.ts)
- [apps/x/packages/shared/src/code-sessions.ts](apps/x/packages/shared/src/code-sessions.ts)

</details>



Code Mode in Rowboat provides an integrated environment for parallel coding agents, session management, Git integration, and terminal access. It allows users to interact with AI agents to assist with coding tasks, manage code projects, and track changes within a familiar development workflow. This page offers a high-level overview of these capabilities, with links to child pages for more in-depth technical details.

## Code Mode Overview

Code Mode is designed to bridge the gap between natural language instructions and code execution. It leverages Agent Client Protocol (ACP) adapters to enable communication with various coding agents, allowing them to operate on user-defined code projects. Each coding interaction is encapsulated within a "code session," which is essentially an enhanced chat session with additional metadata and lifecycle management. These sessions track the agent's activity, project context, and Git status, providing a rich, interactive coding experience.

The user interface for Code Mode, primarily found in the `CodeView` component [apps/x/apps/renderer/src/components/code/code-view.tsx:42-55](), presents a session rail for managing multiple coding sessions, a main chat area for agent interaction, and a workspace drawer for viewing code changes, files, and terminals. Git integration is a core aspect, allowing agents to work within Git repositories, manage worktrees, and track file changes.

For details, see [Code Sessions UI and Git](#5.2).

## ACP Adapters and Engines

The Agent Client Protocol (ACP) is fundamental to how Rowboat interacts with coding agents. ACP adapters act as clients that communicate with external coding engines, such as those for Claude Code or Codex. These adapters manage the lifecycle of agents, including their definitions, shell environments, and provisioning.

Rowboat dynamically provisions coding engines into the `~/.rowboat/engines` directory. This on-demand provisioning ensures that the necessary tools and environments for each agent are available when needed. The `CodeModeManager` [apps/x/packages/core/src/code-mode/acp/manager.ts]() (not shown in provided files, but referenced by `CodeSessionService` [apps/x/packages/core/src/code-mode/sessions/service.ts:62]()) is responsible for orchestrating these interactions, including listing available model options and checking agent status.

### Code Agent Status and Options

The status of coding agents (e.g., whether they are installed and signed in) is crucial for the user experience. The `fetchCodeAgentsStatus` function [apps/x/apps/renderer/src/components/code/code-agent-status.ts:14-25]() in the renderer process probes the main process to determine the readiness of agents like 'claude' and 'codex'. This information is then used to guide user actions, such as creating new sessions.

Agent-specific model and effort options are also discovered dynamically from the ACP engine via `fetchCodeAgentOptions` [apps/x/apps/renderer/src/components/code/code-agent-options.ts:12-19](). This ensures that the UI always reflects the latest capabilities offered by the connected agents.

For details, see [ACP Adapters and Engines](#5.1).

### Code Mode Architecture

```mermaid
graph TD
    subgraph "Rowboat Desktop App (Renderer Process)"
        CodeView[CodeView apps/x/apps/renderer/src/components/code/code-view.tsx] --> SessionRail[SessionRail apps/x/apps/renderer/src/components/code/session-rail.tsx]
        CodeView --> CodeSessionHeader[CodeSessionHeader apps/x/apps/renderer/src/components/code/code-session-header.tsx]
        CodeView --> useCodeSessions[useCodeSessions hook apps/x/apps/renderer/src/components/code/use-code-sessions.ts]
        CodeSessionHeader --> fetchCodeAgentOptions[fetchCodeAgentOptions apps/x/apps/renderer/src/components/code/code-agent-options.ts]
        CodeSessionHeader --> fetchCodeAgentsStatus[fetchCodeAgentsStatus apps/x/apps/renderer/src/components/code/code-agent-status.ts]
        useCodeSessions -- "IPC Invoke: codeProject:list" --> MainProcess
        useCodeSessions -- "IPC Invoke: codeSession:list" --> MainProcess
        CodeView -- "IPC Invoke: codeProject:add" --> MainProcess
        CodeView -- "IPC Invoke: codeSession:create" --> MainProcess
        CodeSessionHeader -- "IPC Invoke: codeSession:update" --> MainProcess
        CodeSessionHeader -- "IPC Invoke: codeSession:setDone" --> MainProcess
        fetchCodeAgentOptions -- "IPC Invoke: codeMode:listModelOptions" --> MainProcess
        fetchCodeAgentsStatus -- "IPC Invoke: codeMode:checkAgentStatus" --> MainProcess
    end

    subgraph "Rowboat Desktop App (Main Process)"
        MainProcess -- "IPC Handler" --> CodeSessionService[CodeSessionService @x/core/src/code-mode/sessions/service.ts]
        MainProcess -- "IPC Handler" --> CodeProjectService[CodeProjectService @x/core/src/code-mode/projects/service.ts]
        MainProcess -- "IPC Handler" --> CodeModeManager[CodeModeManager @x/core/src/code-mode/acp/manager.ts]
        CodeSessionService --> ISessions[ISessions @x/core/src/runtime/sessions/api.ts]
        CodeSessionService --> ISessionRepo[ISessionRepo @x/core/src/runtime/sessions/repo.ts]
        CodeSessionService --> ICodeSessionsRepo[ICodeSessionsRepo @x/core/src/code-mode/sessions/repo.ts]
        CodeSessionService --> ICodeProjectsRepo[ICodeProjectsRepo @x/core/src/code-mode/projects/repo.ts]
        CodeSessionService --> EmitterSessionBus[EmitterSessionBus @x/core/src/runtime/sessions/bus.ts]
        CodeSessionService --> gitService[gitService @x/core/src/code-mode/git/service.ts]
        CodeSessionService --> CodeModeManager
        CodeSessionStatusTracker[CodeSessionStatusTracker @x/core/src/code-mode/sessions/status-tracker.ts] --> ITurnEventBus[ITurnEventBus @x/core/src/runtime/turns/event-hub.ts]
        CodeSessionStatusTracker --> ICodeSessionsRepo
        CodeSessionStatusTracker --> EmitterSessionBus
        ITurnEventBus -- "TurnBusEvent" --> CodeSessionStatusTracker
        CodeSessionStatusTracker -- "StatusListener" --> useCodeSessions
        gitService -- "execFile 'git'" --> GitCLI[System Git CLI]
        CodeModeManager -- "ACP Client" --> ACPAdapter[ACP Adapter]
        ACPAdapter -- "ACP Protocol" --> CodingEngine[Coding Engine (e.g., Claude Code, Codex)]
    end

    subgraph "Shared Types"
        CodeSession[CodeSession @x/shared/src/code-sessions.ts]
        CodeProject[CodeProject @x/shared/src/code-sessions.ts]
        GitRepoInfo[GitRepoInfo @x/shared/src/code-sessions.ts]
        CodeSessionStatus[CodeSessionStatus @x/shared/src/code-sessions.ts]
        CodingAgent[CodingAgent @x/shared/src/code-mode.js]
        ApprovalPolicy[ApprovalPolicy @x/shared/src/code-mode.js]
        CodeAgentModelOptions[CodeAgentModelOptions @x/shared/src/code-sessions.ts]
        GitStatusFile[GitStatusFile @x/shared/src/code-sessions.ts]
    end

    CodeSessionService -- "Manages metadata for" --> CodeSession
    CodeSessionService -- "Manages lifecycle of" --> CodeProject
    CodeSessionService -- "Uses" --> GitRepoInfo
    CodeSessionStatusTracker -- "Tracks" --> CodeSessionStatus
    CodeSessionService -- "Configures" --> CodingAgent
    CodeSessionService -- "Applies" --> ApprovalPolicy
    CodeModeManager -- "Provides" --> CodeAgentModelOptions
    gitService -- "Generates" --> GitStatusFile

    style CodeView fill:#f9f,stroke:#333,stroke-width:2px
    style SessionRail fill:#f9f,stroke:#333,stroke-width:2px
    style CodeSessionHeader fill:#f9f,stroke:#333,stroke-width:2px
    style useCodeSessions fill:#f9f,stroke:#333,stroke-width:2px
    style fetchCodeAgentOptions fill:#f9f,stroke:#333,stroke-width:2px
    style fetchCodeAgentsStatus fill:#f9f,stroke:#333,stroke-width:2px

    style CodeSessionService fill:#9cf,stroke:#333,stroke-width:2px
    style CodeProjectService fill:#9cf,stroke:#333,stroke-width:2px
    style CodeModeManager fill:#9cf,stroke:#333,stroke-width:2px
    style CodeSessionStatusTracker fill:#9cf,stroke:#333,stroke-width:2px
    style gitService fill:#9cf,stroke:#333,stroke-width:2px
    style ISessions fill:#9cf,stroke:#333,stroke-width:1px
    style ISessionRepo fill:#9cf,stroke:#333,stroke-width:1px
    style ICodeSessionsRepo fill:#9cf,stroke:#333,stroke-width:1px
    style ICodeProjectsRepo fill:#9cf,stroke:#333,stroke-width:1px
    style EmitterSessionBus fill:#9cf,stroke:#333,stroke-width:1px
    style ITurnEventBus fill:#9cf,stroke:#333,stroke-width:1px

    style CodeSession fill:#ccf,stroke:#333,stroke-width:1px
    style CodeProject fill:#ccf,stroke:#333,stroke-width:1px
    style GitRepoInfo fill:#ccf,stroke:#333,stroke-width:1px
    style CodeSessionStatus fill:#ccf,stroke:#333,stroke-width:1px
    style CodingAgent fill:#ccf,stroke:#333,stroke-width:1px
    style ApprovalPolicy fill:#ccf,stroke:#333,stroke-width:1px
    style CodeAgentModelOptions fill:#ccf,stroke:#333,stroke-width:1px
    style GitStatusFile fill:#ccf,stroke:#333,stroke-width:1px
```
**Code Mode Architecture Diagram**
Sources:
- [apps/x/apps/renderer/src/components/code/code-view.tsx]()
- [apps/x/apps/renderer/src/components/code/session-rail.tsx]()
- [apps/x/apps/renderer/src/components/code/code-session-header.tsx]()
- [apps/x/apps/renderer/src/components/code/use-code-sessions.ts]()
- [apps/x/apps/renderer/src/components/code/code-agent-options.ts]()
- [apps/x/apps/renderer/src/components/code/code-agent-status.ts]()
- [apps/x/packages/core/src/code-mode/sessions/service.ts]()
- [apps/x/packages/core/src/code-mode/sessions/status-tracker.ts]()
- [apps/x/packages/core/src/code-mode/git/service.ts]()
- [apps/x/packages/shared/src/code-sessions.ts]()
- [apps/x/packages/shared/src/code-mode.js]()

## Code Sessions UI and Git Integration

Code sessions are the central interaction point in Code Mode. A `CodeSession` [apps/x/packages/shared/src/code-sessions.ts:49-74]() is a specialized chat session that includes metadata about the project, the coding agent, approval policies, and the working directory.

### Session Management

The `CodeView` [apps/x/apps/renderer/src/components/code/code-view.tsx]() component orchestrates the Code Mode UI. It uses the `useCodeSessions` hook [apps/x/apps/renderer/src/components/code/use-code-sessions.ts]() to manage the list of projects and sessions, their statuses, and refresh mechanisms. Sessions can be created, updated, marked as done, or deleted. The `CodeSessionService` [apps/x/packages/core/src/code-mode/sessions/service.ts]() in the main process handles the persistence and lifecycle of these sessions, including managing worktrees and integrating with the core chat runtime.

The `SessionRail` [apps/x/apps/renderer/src/components/code/session-rail.tsx]() displays a list of active and "done" sessions, allowing users to quickly switch between them. Each session card shows its title, the agent running it, and a status dot indicating its current state (`working`, `needs-you`, or `idle`) [apps/x/apps/renderer/src/components/code/session-rail.tsx:45-55]().

### Git Integration and Worktrees

Rowboat deeply integrates with Git to provide a robust coding environment. When a new code session is created, it can operate either directly within the project's repository (`in-repo`) or in an isolated Git worktree (`worktree`) [apps/x/packages/core/src/code-mode/sessions/service.ts:24](). Worktrees are particularly useful for isolating agent work from the main branch, allowing for experimental changes without affecting the primary codebase.

The `gitService` [apps/x/packages/core/src/code-mode/git/service.ts]() module provides functionalities to interact with the system's Git CLI, including retrieving repository information (`repoInfo`) [apps/x/packages/core/src/code-mode/git/service.ts:32-82]() and checking the status of files (`status`) [apps/x/packages/core/src/code-mode/git/service.ts:116-170](). This allows the UI to display the current Git branch and the number of changed files in the `CodeSessionHeader` [apps/x/apps/renderer/src/components/code/code-session-header.tsx:148-150]().

### Terminals and Workspace Drawer

While not explicitly detailed in the provided snippets, the Code Mode UI includes a workspace drawer that can display terminals and file changes. This drawer provides a comprehensive view of the agent's working environment, allowing users to inspect files, review diffs, and execute commands directly within the context of a code session. The `GitStatusFile` [apps/x/packages/shared/src/code-sessions.ts:98-105]() type defines the structure for representing file changes, which are then rendered in the UI.

For details, see [Code Sessions UI and Git](#5.2).

---

# Page: ACP Adapters and Engines

# ACP Adapters and Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/CODE_MODE_ENGINES_PLAN.md](apps/x/CODE_MODE_ENGINES_PLAN.md)
- [apps/x/apps/renderer/src/lib/code-mode-provisioning.ts](apps/x/apps/renderer/src/lib/code-mode-provisioning.ts)
- [apps/x/packages/core/package.json](apps/x/packages/core/package.json)
- [apps/x/packages/core/scripts/gen-engine-manifest.mjs](apps/x/packages/core/scripts/gen-engine-manifest.mjs)
- [apps/x/packages/core/src/code-mode/acp/agents.ts](apps/x/packages/core/src/code-mode/acp/agents.ts)
- [apps/x/packages/core/src/code-mode/acp/client.ts](apps/x/packages/core/src/code-mode/acp/client.ts)
- [apps/x/packages/core/src/code-mode/acp/engine-manifest.ts](apps/x/packages/core/src/code-mode/acp/engine-manifest.ts)
- [apps/x/packages/core/src/code-mode/acp/engine-provisioner.ts](apps/x/packages/core/src/code-mode/acp/engine-provisioner.ts)
- [apps/x/packages/core/src/code-mode/acp/manager.ts](apps/x/packages/core/src/code-mode/acp/manager.ts)
- [apps/x/packages/core/src/code-mode/acp/shell-env.ts](apps/x/packages/core/src/code-mode/acp/shell-env.ts)
- [apps/x/packages/core/src/code-mode/status.ts](apps/x/packages/core/src/code-mode/status.ts)
- [apps/x/packages/core/src/code-mode/types.ts](apps/x/packages/core/src/code-mode/types.ts)
- [apps/x/pnpm-workspace.yaml](apps/x/pnpm-workspace.yaml)

</details>



This page details the Agent Client Protocol (ACP) client and manager within Rowboat, focusing on how coding agents like Claude Code and Codex are defined, provisioned, and executed. It covers the on-demand provisioning of native engine binaries into `~/.rowboat/engines`, the shell environment setup for these engines, and the role of the engine manifest.

## Agent Client Protocol (ACP) Overview

The Agent Client Protocol (ACP) is a standardized way for Rowboat to communicate with external coding agents. These agents, such as Claude Code and Codex, are often heavy native binaries that provide advanced coding capabilities. Instead of bundling these large binaries directly into the Rowboat installer, they are provisioned on demand.

Rowboat uses ACP adapters, which are npm packages that expose the coding agents as ACP servers. These adapters communicate with the native engine binaries. The core components involved are:
*   **ACP Client (`AcpClient`)**: Manages the connection and communication with a single ACP agent instance.
*   **ACP Manager (`CodeModeManager`)**: Orchestrates multiple `AcpClient` instances, handling session lifecycle, model option discovery, and prompt execution.
*   **Permission Broker (`PermissionBroker`)**: Intercepts and manages permission requests from the ACP agent, allowing user intervention or automatic approval based on policy.

Sources:
*   [apps/x/packages/core/src/code-mode/acp/client.ts:5-18]()
*   [apps/x/packages/core/src/code-mode/acp/manager.ts:3-5]()

### ACP Client Implementation

The `AcpClient` class [apps/x/packages/core/src/code-mode/acp/client.ts:23-24]() is responsible for spawning the agent's process, establishing an NDJSON stream-based connection, and handling the ACP handshake. It translates ACP session updates into `CodeRunEvent`s [apps/x/packages/core/src/code-mode/acp/client.ts:109-147]() for the Rowboat UI.

Key functionalities of `AcpClient`:
*   **Spawning the Agent**: Uses `child_process.spawn` to launch the agent's executable, which is typically `node` running the adapter's entry script [apps/x/packages/core/src/code-mode/acp/agents.ts:17-23]().
*   **NDJSON Stream**: Communicates with the agent over `stdin`/`stdout` using NDJSON (Newline Delimited JSON) streams [apps/x/packages/core/src/code-mode/acp/client.ts:6-7]().
*   **Protocol Handshake**: Initiates the ACP handshake, including protocol version negotiation and session initialization [apps/x/packages/core/src/code-mode/acp/client.ts:190-200]().
*   **Session Management**: Creates, loads, and cancels ACP sessions [apps/x/packages/core/src/code-mode/acp/client.ts:202-219]().
*   **Permission Handling**: Delegates permission requests (`RequestPermissionRequest`) from the agent to the `PermissionBroker` [apps/x/packages/core/src/code-mode/acp/client.ts:221-234]().
*   **File Operations**: Handles `ReadTextFileRequest` and `WriteTextFileRequest` by interacting with the local filesystem [apps/x/packages/core/src/code-mode/acp/client.ts:236-260]().
*   **Model Option Discovery**: Queries the agent for available model and effort options [apps/x/packages/core/src/code-mode/acp/client.ts:262-270]().

```mermaid
graph TD
    A[Rowboat UI] --> B{CodeModeManager};
    B --> C[AcpClient];
    C -- "spawn(command, args, env)" --> D[Agent Adapter Process];
    D -- "stdin/stdout (NDJSON)" <--> E[ACP Agent Engine];
    C -- "PermissionBroker.ask()" --> F[User Permission Dialog];
    F -- "Decision" --> C;
    E -- "SessionUpdate" --> C;
    C -- "onEvent(CodeRunEvent)" --> B;
    B --> A;

    subgraph "ACP Client Lifecycle"
        C -- "start()" --> C1[Initialize Connection];
        C1 -- "send(initialize)" --> D;
        D -- "send(initialized)" --> C1;
        C1 -- "send(session/create)" --> D;
        D -- "send(session/created)" --> C1;
        C1 -- "send(session/load)" --> D;
        D -- "send(session/loaded)" --> C1;
        C1 -- "prompt()" --> C2[Send Prompt];
        C2 -- "send(prompt)" --> D;
        D -- "send(session/update)" --> C2;
        C2 -- "send(prompt/response)" --> D;
        D -- "send(session/update)" --> C2;
        C2 -- "dispose()" --> C3[Clean Up];
    end
```
**Diagram: ACP Client Data Flow**

Sources:
*   [apps/x/packages/core/src/code-mode/acp/client.ts:1-350]()
*   [apps/x/packages/core/src/code-mode/acp/agents.ts:17-23]()

### Code Mode Manager

The `CodeModeManager` class [apps/x/packages/core/src/code-mode/acp/manager.ts:56]() acts as a central coordinator for ACP coding sessions. It manages the lifecycle of `AcpClient` instances, ensuring that connections are reused efficiently and gracefully disposed of when no longer needed.

Key responsibilities:
*   **Run Management**: Maintains a map of active runs (`runs`) to track `AcpClient` instances and their associated sessions [apps/x/packages/core/src/code-mode/acp/manager.ts:57]().
*   **Warm Connections**: Keeps connections warm for a `DISPOSE_GRACE_MS` period [apps/x/packages/core/src/code-mode/acp/manager.ts:38]() after a turn ends to allow for quick follow-up actions without cold-starting the engine.
*   **Model Option Caching**: Discovers and caches available model and effort options for each coding agent to avoid repeated cold starts [apps/x/packages/core/src/code-mode/acp/manager.ts:59-79]().
*   **Prompt Execution**: Orchestrates the `runPrompt` operation, which involves ensuring an `AcpClient` is ready, applying model/effort settings, and handling prompt execution with cancellation logic [apps/x/packages/core/src/code-mode/acp/manager.ts:82-135]().
*   **Cancellation Handling**: Implements a graceful cancellation mechanism, allowing the adapter to cancel first, then force-killing the process if it doesn't respond within `CANCEL_GRACE_MS` [apps/x/packages/core/src/code-mode/acp/manager.ts:49-50]().

```mermaid
classDiagram
    class CodeModeManager {
        -runs: Map<string, ActiveRun>
        -modelOptionsCache: Map<CodingAgent, CodeAgentModelOptions>
        +listModelOptions(agent: CodingAgent): Promise<CodeAgentModelOptions>
        +runPrompt(args: RunPromptArgs): Promise<RunPromptResult>
        -ensureRun(runId, agent, cwd, broker, onEvent): Promise<ActiveRun>
        -applyModelAndEffort(run, model, effort): Promise<void>
        -scheduleDispose(runId): void
        -dispose(runId): void
    }

    class AcpClient {
        -childProcess: ChildProcess
        -connection: ClientSideConnection
        +start(): Promise<void>
        +describeModelOptions(): Promise<CodeAgentModelOptions>
        +prompt(sessionId, prompt): Promise<PromptResponse>
        +cancel(sessionId): Promise<void>
        +dispose(): void
    }

    class PermissionBroker {
        -policy: ApprovalPolicy
        -ask: (ask: PermissionAsk) => Promise<PermissionDecision>
        +requestPermission(ask: PermissionAsk): Promise<PermissionDecision>
    }

    CodeModeManager "1" *-- "N" AcpClient : manages
    AcpClient "1" *-- "1" PermissionBroker : uses
```
**Diagram: Code Mode Manager Class Diagram**

Sources:
*   [apps/x/packages/core/src/code-mode/acp/manager.ts:1-255]()

## Agent Definitions and Shell Environment

Rowboat supports multiple coding agents, currently "claude" (Claude Code) and "codex" (Codex). Each agent has a specific ACP adapter package and requires a particular environment setup for execution.

### Agent Launch Specification

The `getAgentLaunchSpec` function [apps/x/packages/core/src/code-mode/acp/agents.ts:63]() determines how to launch an ACP agent. It constructs a `AgentLaunchSpec` object [apps/x/packages/core/src/code-mode/acp/agents.ts:17-23]() containing the command, arguments, and environment variables needed to spawn the agent's adapter.

Key aspects of the launch specification:
*   **Command**: Always `node` to ensure consistent execution across platforms and avoid issues with Windows `.cmd` files [apps/x/packages/core/src/code-mode/acp/agents.ts:18]().
*   **Arguments**: The path to the adapter's entry script [apps/x/packages/core/src/code-mode/acp/agents.ts:19]().
*   **Environment Variables**:
    *   **`PATH`**: Merges the user's login shell `PATH` with the current process's `PATH` to ensure the agent can find external tools like `git` or `gh` [apps/x/packages/core/src/code-mode/acp/agents.ts:66-75](). This is crucial for GUI-launched Electron apps which often have a stripped `PATH`.
    *   **Engine Executable Path**: Sets `CLAUDE_CODE_EXECUTABLE` for Claude or `CODEX_PATH` for Codex to point the adapter to the provisioned native engine binary [apps/x/packages/core/src/code-mode/acp/agents.ts:77-92]().
    *   **`ELECTRON_RUN_AS_NODE=1`**: Ensures that `process.execPath` (which points to the Electron binary in the main process) behaves as a plain Node.js runtime when spawning child processes [apps/x/packages/core/src/code-mode/acp/agents.ts:98-99]().

Sources:
*   [apps/x/packages/core/src/code-mode/acp/agents.ts:1-102]()

### Shell Environment (`loginShellPath`)

The `loginShellPath` function [apps/x/packages/core/src/code-mode/acp/shell-env.ts:12]() attempts to retrieve the user's login shell `PATH` environment variable on macOS and Linux. This is necessary because GUI applications often inherit a minimal `PATH` from `launchd`, which can prevent coding agents from finding command-line tools they rely on.

The function:
1.  Checks `process.platform` and returns `undefined` for Windows [apps/x/packages/core/src/code-mode/acp/shell-env.ts:13]().
2.  Caches the result to avoid repeated execution [apps/x/packages/core/src/code-mode/acp/shell-env.ts:14]().
3.  Identifies the user's preferred POSIX-compatible shell (e.g., `zsh`, `bash`) [apps/x/packages/core/src/code-mode/acp/shell-env.ts:19-21]().
4.  Executes `echo $PATH` within a login shell (`-lc`) to capture the `PATH` as configured by the user's shell profile scripts [apps/x/packages/core/src/code-mode/acp/shell-env.ts:24-25]().
5.  Parses the output, taking the last non-empty line as the `PATH` [apps/x/packages/core/src/code-mode/acp/shell-env.ts:28-30]().

Sources:
*   [apps/x/packages/core/src/code-mode/acp/shell-env.ts:1-40]()

## Engine Manifest and On-Demand Provisioning

Rowboat does not bundle the large native engine binaries for Claude Code or Codex directly into its installer. Instead, it provisions them on demand. This process involves downloading the correct platform-specific npm package, verifying its integrity, and extracting it into a dedicated directory.

### Engine Manifest (`ENGINE_MANIFEST`)

The `ENGINE_MANIFEST` [apps/x/packages/core/src/code-mode/acp/engine-manifest.ts:5]() is a statically generated TypeScript file that maps each coding agent and platform to the npm tarball URL and integrity hash of its native engine. This manifest is crucial for ensuring that Rowboat downloads the exact version of the engine that its ACP adapter was built against, guaranteeing compatibility.

The manifest is generated by the `gen-engine-manifest.mjs` script [apps/x/packages/core/scripts/gen-engine-manifest.mjs:1-111](). This script:
1.  Reads the pinned versions of the native SDK dependencies from the ACP adapter `package.json` files [apps/x/packages/core/scripts/gen-engine-manifest.mjs:39-44]().
2.  Queries the npm registry for each platform-specific package to get its tarball URL and `integrity` hash [apps/x/packages/core/scripts/gen-engine-manifest.mjs:47-56]().
3.  Writes the collected information into `engine-manifest.ts` [apps/x/packages/core/scripts/gen-engine-manifest.mjs:95-104]().

Sources:
*   [apps/x/packages/core/src/code-mode/acp/engine-manifest.ts:1-100]()
*   [apps/x/packages/core/scripts/gen-engine-manifest.mjs:1-111]()

### On-Demand Engine Provisioning

The `engine-provisioner.ts` module [apps/x/packages/core/src/code-mode/acp/engine-provisioner.ts:1-312]() handles the on-demand download, verification, and extraction of native engine binaries.

The provisioning process:
1.  **Root Directory**: Engines are extracted into `~/.rowboat/engines/<agent>/<version>/` [apps/x/packages/core/src/code-mode/acp/engine-provisioner.ts:24]().
2.  **Platform Detection**: `platformKey` [apps/x/packages/core/src/code-mode/acp/engine-provisioner.ts:53]() determines the correct platform entry from `ENGINE_MANIFEST` based on `process.platform`, `process.arch`, and `isMuslLibc()` [apps/x/packages/core/src/code-mode/acp/engine-provisioner.ts:71-80]().
3.  **`isEngineProvisioned`**: Checks if the required engine version is already downloaded and intact locally [apps/x/packages/core/src/code-mode/acp/engine-provisioner.ts:114-118]().
4.  **`ensureEngine`**: This is the main function for provisioning. It performs the following steps:
    *   **Check**: Verifies if the engine is already provisioned.
    *   **Download**: Fetches the tarball from the npm registry, reporting progress via `onProgress` [apps/x/packages/core/src/code-mode/acp/engine-provisioner.ts:200-219]().
    *   **Verify**: Checks the downloaded tarball's integrity against the SHA512 hash in `ENGINE_MANIFEST` [apps/x/packages/core/src/code-mode/acp/engine-provisioner.ts:221-230]().
    *   **Extract**: Unzips the tarball into the agent's versioned directory [apps/x/packages/core/src/code-mode/acp/engine-provisioner.ts:232-250]().
    *   **Prune Old Versions**: Removes older, unused engine versions to save disk space [apps/x/packages/core/src/code-mode/acp/engine-provisioner.ts:142-154]().
5.  **`getProvisionedEnginePath`**: Returns the absolute path to the executable of an already provisioned engine. If the engine is not provisioned, it throws an error, guiding the user to enable it in settings [apps/x/packages/core/src/code-mode/acp/engine-provisioner.ts:128-137](). This prevents surprise downloads during a coding session.

```mermaid
graph TD
    A[User Initiates Code Mode] --> B{Is Engine Provisioned?};
    B -- "Yes" --> C[Get Provisioned Engine Path];
    B -- "No" --> D[Ensure Engine (Settings UI)];

    subgraph "Ensure Engine Process"
        D --> D1[Check Platform Support];
        D1 -- "Supported" --> D2[Download Tarball];
        D2 -- "Progress Updates" --> D3[Verify Integrity];
        D3 --> D4[Extract to ~/.rowboat/engines];
        D4 --> D5[Prune Old Versions];
        D5 --> C;
        D1 -- "Not Supported" --> D6[Error: Platform Not Supported];
    end

    C --> E[Launch ACP Adapter with Engine Path];
    E --> F[ACP Session Starts];
```
**Diagram: Engine Provisioning Workflow**

Sources:
*   [apps/x/packages/core/src/code-mode/acp/engine-provisioner.ts:1-312]()
*   [apps/x/packages/core/src/code-mode/acp/engine-manifest.ts:5]()

### UI Integration for Provisioning

The `code-mode-provisioning.ts` module [apps/x/apps/renderer/src/lib/code-mode-provisioning.ts:1-64]() in the renderer process manages the UI state for engine provisioning. It uses a module-level store (`provStore`) and listeners (`provListeners`) to track download progress and errors, allowing the UI to display real-time updates.

*   `startProvisioning`: Initiates the provisioning process by invoking `window.ipc.invoke('codeMode:provisionEngine')` in the main process [apps/x/apps/renderer/src/lib/code-mode-provisioning.ts:38]().
*   `useProvisioning`: A React hook that subscribes to provisioning updates and forces a re-render when progress changes [apps/x/apps/renderer/src/lib/code-mode-provisioning.ts:57-64]().
*   `enabledOptimistic`: A set to optimistically mark an agent as enabled immediately after a successful download, improving UI responsiveness [apps/x/apps/renderer/src/lib/code-mode-provisioning.ts:18]().

Sources:
*   [apps/x/apps/renderer/src/lib/code-mode-provisioning.ts:1-64]()
*   [apps/x/packages/core/src/code-mode/types.ts:25-36]()

## Agent Status

The `status.ts` module [apps/x/packages/core/src/code-mode/status.ts:1-300]() provides functions to determine the status of coding agents, including whether they are installed and if the user is signed in.

*   `isEngineSupported`: Checks if an engine is available for the current OS/architecture [apps/x/packages/core/src/code-mode/status.ts:109-111]().
*   `isEngineProvisioned`: Determines if the engine binary is present and intact locally [apps/x/packages/core/src/code-mode/status.ts:114-118]().
*   `probeAgentAuthStatus`: Attempts to determine the agent's authentication status by running `claude auth status` or checking credential files/keychain [apps/x/packages/core/src/code-mode/status.ts:147-299](). This is a robust check as it asks the engine itself.
*   `commonInstallPaths`: Provides a list of common installation paths for agent binaries, used as a fallback if the provisioned engine is not found or for detecting globally installed agents [apps/x/packages/core/src/code-mode/status.ts:22-48]().

The `CodeModeAgentStatus` type [apps/x/packages/core/src/code-mode/types.ts:32-36]() defines the structure for reporting the status of Claude and Codex agents, including `installed`, `signedIn`, and `account` details.

Sources:
*   [apps/x/packages/core/src/code-mode/status.ts:1-300]()
*   [apps/x/packages/core/src/code-mode/types.ts:32-36]()

---

# Page: Code Sessions UI and Git

# Code Sessions UI and Git

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/renderer/src/components/code/code-agent-options.ts](apps/x/apps/renderer/src/components/code/code-agent-options.ts)
- [apps/x/apps/renderer/src/components/code/code-agent-status.ts](apps/x/apps/renderer/src/components/code/code-agent-status.ts)
- [apps/x/apps/renderer/src/components/code/code-panels.ts](apps/x/apps/renderer/src/components/code/code-panels.ts)
- [apps/x/apps/renderer/src/components/code/code-session-header.tsx](apps/x/apps/renderer/src/components/code/code-session-header.tsx)
- [apps/x/apps/renderer/src/components/code/code-view.tsx](apps/x/apps/renderer/src/components/code/code-view.tsx)
- [apps/x/apps/renderer/src/components/code/session-rail.tsx](apps/x/apps/renderer/src/components/code/session-rail.tsx)
- [apps/x/apps/renderer/src/components/code/terminal-pane.tsx](apps/x/apps/renderer/src/components/code/terminal-pane.tsx)
- [apps/x/apps/renderer/src/components/code/use-code-git-status.ts](apps/x/apps/renderer/src/components/code/use-code-git-status.ts)
- [apps/x/apps/renderer/src/components/code/use-code-sessions.ts](apps/x/apps/renderer/src/components/code/use-code-sessions.ts)
- [apps/x/apps/renderer/src/components/code/workspace-drawer.tsx](apps/x/apps/renderer/src/components/code/workspace-drawer.tsx)
- [apps/x/apps/renderer/src/components/coding-run.tsx](apps/x/apps/renderer/src/components/coding-run.tsx)
- [apps/x/packages/core/src/code-mode/git/service.ts](apps/x/packages/core/src/code-mode/git/service.ts)
- [apps/x/packages/core/src/code-mode/sessions/service.test.ts](apps/x/packages/core/src/code-mode/sessions/service.test.ts)
- [apps/x/packages/core/src/code-mode/sessions/service.ts](apps/x/packages/core/src/code-mode/sessions/service.ts)
- [apps/x/packages/core/src/code-mode/sessions/status-tracker.ts](apps/x/packages/core/src/code-mode/sessions/status-tracker.ts)
- [apps/x/packages/core/src/home/threads.ts](apps/x/packages/core/src/home/threads.ts)
- [apps/x/packages/core/src/terminal/kill-tree.test.ts](apps/x/packages/core/src/terminal/kill-tree.test.ts)
- [apps/x/packages/core/src/terminal/kill-tree.ts](apps/x/packages/core/src/terminal/kill-tree.ts)
- [apps/x/packages/core/src/terminal/terminal.ts](apps/x/packages/core/src/terminal/terminal.ts)
- [apps/x/packages/shared/src/code-sessions.ts](apps/x/packages/shared/src/code-sessions.ts)

</details>



This page details the user interface components and underlying services that power Code Mode sessions, focusing on the code view, session management, agent configuration, terminal integration, and Git status tracking. It covers how users interact with coding sessions, how session data is displayed and managed, and the core services that enable these features.

## Code View and Session Rail

The primary entry point for Code Mode is the `CodeView` component [apps/x/apps/renderer/src/components/code/code-view.tsx:41-55](). This component renders the main interface for managing and interacting with coding sessions. It orchestrates the display of the session rail, which lists all active and completed coding sessions, and handles the selection of individual sessions. When a session is selected, its associated chat conversation becomes the main surface, and a workspace drawer opens beside it to display code changes, files, and the terminal.

The `CodeView` uses the `useCodeSessions` hook [apps/x/apps/renderer/src/components/code/code-view.tsx:56]() to fetch and manage the list of projects and sessions. It also maintains the `selectedSessionId` in local storage [apps/x/apps/renderer/src/components/code/code-view.tsx:24-29]() to persist the user's last active session across unmounts.

New sessions can be created via a "Quick create" mechanism [apps/x/apps/renderer/src/components/code/code-view.tsx:95-138]() which automatically selects an available coding agent and an appropriate isolation method (worktree or in-repo). Projects can also be added by selecting a directory [apps/x/apps/renderer/src/components/code/code-view.tsx:140-152]().

### Session Rail

The `SessionRail` component [apps/x/apps/renderer/src/components/code/session-rail.tsx:17]() is responsible for displaying the list of coding sessions. It categorizes sessions into "Active" and "Done" piles. Each session is represented by a `SessionRow` [apps/x/apps/renderer/src/components/code/session-rail.tsx:65-170]() which shows the session title, the agent used, and a status dot indicating its current state (`idle`, `working`, `needs-you`) [apps/x/apps/renderer/src/components/code/session-rail.tsx:45-55]().

The `useCodeSessions` hook [apps/x/apps/renderer/src/components/code/use-code-sessions.ts:119-151]() provides the data for the session rail, including projects, sessions, and their live statuses. It sorts sessions based on their status (attention-first) and last activity [apps/x/apps/renderer/src/components/code/use-code-sessions.ts:135-140](). The `projectLabel` function [apps/x/apps/renderer/src/components/code/use-code-sessions.ts:12-19]() generates a user-friendly label for projects, especially for monorepos.

#### Session Status Tracking

Session statuses (`CodeSessionStatus`) are `working`, `needs-you`, or `idle` [apps/x/packages/shared/src/code-sessions.ts:33-35](). These statuses are derived in the main process by the `CodeSessionStatusTracker` [apps/x/packages/core/src/code-mode/sessions/status-tracker.ts:15-19]() from the turn event stream. The `statusTracker` projects the shared live-status machine from the turns runtime to determine the coding session's state [apps/x/packages/core/src/code-mode/sessions/status-tracker.ts:109-117](). The renderer subscribes to `codeSession:status` IPC events to update the UI [apps/x/apps/renderer/src/components/code/use-code-sessions.ts:63-74]().

```mermaid
graph TD
    A[Renderer: CodeView] --> B[Renderer: SessionRail]
    B --> C[Renderer: SessionRow]
    C --> D[Renderer: StatusDot]
    A --> E[Hook: useCodeSessions]
    E -- "Fetches projects, sessions, statuses" --> B
    E -- "IPC: codeSession:list" --> F[Main Process]
    F -- "IPC: codeSession:status" --> E
    F -- "IPC: sessions:events (index-changed)" --> E
    F --> G[Service: CodeSessionStatusTracker]
    G -- "Subscribes to Turn Events" --> H[Core: Turn Event Bus]
    H -- "TurnBusEvent" --> G
    G -- "Transitions status" --> F
    F -- "Pushes status updates" --> E
```
**Figure 1: Code Session Status Flow**

Sources:
- [apps/x/apps/renderer/src/components/code/code-view.tsx:41-55]()
- [apps/x/apps/renderer/src/components/code/code-view.tsx:56]()
- [apps/x/apps/renderer/src/components/code/code-view.tsx:24-29]()
- [apps/x/apps/renderer/src/components/code/code-view.tsx:95-138]()
- [apps/x/apps/renderer/src/components/code/code-view.tsx:140-152]()
- [apps/x/apps/renderer/src/components/code/session-rail.tsx:17]()
- [apps/x/apps/renderer/src/components/code/session-rail.tsx:65-170]()
- [apps/x/apps/renderer/src/components/code/session-rail.tsx:45-55]()
- [apps/x/apps/renderer/src/components/code/use-code-sessions.ts:119-151]()
- [apps/x/apps/renderer/src/components/code/use-code-sessions.ts:135-140]()
- [apps/x/apps/renderer/src/components/code/use-code-sessions.ts:12-19]()
- [apps/x/packages/shared/src/code-sessions.ts:33-35]()
- [apps/x/packages/core/src/code-mode/sessions/status-tracker.ts:15-19]()
- [apps/x/packages/core/src/code-mode/sessions/status-tracker.ts:109-117]()
- [apps/x/apps/renderer/src/components/code/use-code-sessions.ts:63-74]()

## Code Session Header and Agent Options

When a coding session is active, its details are displayed in the `CodeSessionHeader` [apps/x/apps/renderer/src/components/code/code-session-header.tsx:107-162](). This header shows the session's title, its current status (via a `StatusPill` [apps/x/apps/renderer/src/components/code/code-session-header.tsx:44-60]()), and, if applicable, a `WorktreeChip` [apps/x/apps/renderer/src/components/code/code-session-header.tsx:65-100]() displaying the Git branch and path of the isolated worktree.

The header also provides a dropdown menu for configuring agent options, including:
- **Agent Selection**: Users can switch between different `CodingAgent`s (e.g., 'claude', 'codex') [apps/x/apps/renderer/src/components/code/code-session-header.tsx:170-189](). The available agents and their readiness are determined by `fetchCodeAgentsStatus` [apps/x/apps/renderer/src/components/code/code-agent-status.ts]() and `isAgentReady` [apps/x/apps/renderer/src/components/code/code-agent-status.ts]().
- **Approval Policy**: This setting (`ApprovalPolicy`) dictates how the agent's actions are approved: `ask` (every time), `auto-approve-reads`, or `yolo` (auto-approve everything) [apps/x/apps/renderer/src/components/code/code-session-header.tsx:27-31]().
- **Model and Effort**: Users can select the specific model and reasoning effort for the chosen agent [apps/x/apps/renderer/src/components/code/code-session-header.tsx:220-260](). These options are dynamically fetched from the ACP engine via `fetchCodeAgentOptions` [apps/x/apps/renderer/src/components/code/code-agent-options.ts:12-19]() and cached. The `withDefault` function [apps/x/apps/renderer/src/components/code/code-agent-options.ts:22-24]() ensures a "Default" option is always available.

Changes to these settings are persisted by invoking `codeSession:update` IPC calls [apps/x/apps/renderer/src/components/code/code-session-header.tsx:122-126]().

```mermaid
graph TD
    A[CodeSessionHeader] --> B[StatusPill]
    A --> C[WorktreeChip]
    A --> D[DropdownMenu: Agent Options]
    D -- "Select Agent" --> E[CodingAgent]
    D -- "Select ApprovalPolicy" --> F[ApprovalPolicy]
    D -- "Select Agent Model/Effort" --> G[CodeAgentModelOptions]
    G -- "Fetches options via IPC" --> H[fetchCodeAgentOptions]
    H -- "IPC: codeMode:listModelOptions" --> I[Main Process]
    I --> J[Core: CodeModeManager]
    A -- "Updates session via IPC" --> K[IPC: codeSession:update]
    K --> L[Core: CodeSessionService]
```
**Figure 2: Code Session Header and Agent Options**

Sources:
- [apps/x/apps/renderer/src/components/code/code-session-header.tsx:107-162]()
- [apps/x/apps/renderer/src/components/code/code-session-header.tsx:44-60]()
- [apps/x/apps/renderer/src/components/code/code-session-header.tsx:65-100]()
- [apps/x/apps/renderer/src/components/code/code-session-header.tsx:170-189]()
- [apps/x/apps/renderer/src/components/code/code-agent-status.ts]()
- [apps/x/apps/renderer/src/components/code/code-session-header.tsx:27-31]()
- [apps/x/apps/renderer/src/components/code/code-session-header.tsx:220-260]()
- [apps/x/apps/renderer/src/components/code/code-agent-options.ts:12-19]()
- [apps/x/apps/renderer/src/components/code/code-agent-options.ts:22-24]()
- [apps/x/apps/renderer/src/components/code/code-session-header.tsx:122-126]()

## Terminal Pane and Workspace Drawer

The `WorkspaceDrawer` [apps/x/apps/renderer/src/components/code/workspace-drawer.tsx]() provides a side panel for interacting with the coding session's environment. It contains several tabs, including "Changes" (for Git status), "Files", and "Terminal".

### Terminal Pane

The `TerminalPane` component [apps/x/apps/renderer/src/components/code/terminal-pane.tsx:23]() embeds an xterm.js terminal, providing a fully functional command-line interface within the application. Each coding session has its own persistent PTY (pseudo-terminal) managed in the main process.

The `TerminalPane` interacts with the main process via IPC:
- `terminal:ensure`: On mount, this IPC call [apps/x/apps/renderer/src/components/code/terminal-pane.tsx:49-54]() either attaches to an existing PTY or spawns a new one for the given `terminalId` and `cwd`. It also retrieves any backlog output.
- `terminal:input`: Sends user input from the xterm.js instance to the PTY [apps/x/apps/renderer/src/components/code/terminal-pane.tsx:66-68]().
- `terminal:data`: The main process sends PTY output back to the renderer [apps/x/apps/renderer/src/components/code/terminal-pane.tsx:70-72]().
- `terminal:exit`: Notifies the renderer when the PTY process exits [apps/x/apps/renderer/src/components/code/terminal-pane.tsx:73-76]().
- `terminal:resize`: Informs the main process about terminal dimension changes [apps/x/apps/renderer/src/components/code/terminal-pane.tsx:96-97]().

The core logic for managing PTYs resides in `apps/x/packages/core/src/terminal/terminal.ts`. The `ensureTerminal` function [apps/x/packages/core/src/terminal/terminal.ts:115-127]() handles creation or re-attachment, `writeTerminal` [apps/x/packages/core/src/terminal/terminal.ts:129-132]() writes data to the PTY, and `disposeTerminal` [apps/x/packages/core/src/terminal/terminal.ts:145-162]() cleans up the PTY and its child processes using `killProcessTree` [apps/x/packages/core/src/terminal/kill-tree.ts]().

```mermaid
graph TD
    A[Renderer: TerminalPane] --> B[xterm.js Terminal]
    B -- "User Input" --> C[IPC: terminal:input]
    C --> D[Main Process]
    D -- "IPC: terminal:ensure (on mount)" --> E[Core: ensureTerminal]
    D -- "IPC: terminal:resize" --> F[Core: resizeTerminal]
    D -- "PTY Output" --> G[IPC: terminal:data]
    G --> B
    D -- "PTY Exit" --> H[IPC: terminal:exit]
    H --> B
    E -- "Spawns/Attaches PTY" --> I[node-pty]
    I -- "Process Output" --> J[Core: broadcast]
    J --> D
    E -- "Disposes PTY" --> K[Core: disposeTerminal]
    K --> L[Core: killProcessTree]
```
**Figure 3: Terminal Pane Architecture**

Sources:
- [apps/x/apps/renderer/src/components/code/workspace-drawer.tsx]()
- [apps/x/apps/renderer/src/components/code/terminal-pane.tsx:23]()
- [apps/x/apps/renderer/src/components/code/terminal-pane.tsx:49-54]()
- [apps/x/apps/renderer/src/components/code/terminal-pane.tsx:66-68]()
- [apps/x/apps/renderer/src/components/code/terminal-pane.tsx:70-72]()
- [apps/x/apps/renderer/src/components/code/terminal-pane.tsx:73-76]()
- [apps/x/apps/renderer/src/components/code/terminal-pane.tsx:96-97]()
- [apps/x/packages/core/src/terminal/terminal.ts]()
- [apps/x/packages/core/src/terminal/terminal.ts:115-127]()
- [apps/x/packages/core/src/terminal/terminal.ts:129-132]()
- [apps/x/packages/core/src/terminal/terminal.ts:145-162]()
- [apps/x/packages/core/src/terminal/kill-tree.ts]()

## Git Status Service

The "Changes" tab within the `WorkspaceDrawer` displays the Git status of the current coding session's working directory. This functionality is powered by the `useCodeGitStatus` hook [apps/x/apps/renderer/src/components/code/use-code-git-status.ts]() in the renderer, which communicates with the `gitService` [apps/x/packages/core/src/code-mode/git/service.ts]() in the main process.

The `gitService` directly interacts with the system's `git` CLI using `execFileAsync` [apps/x/packages/core/src/code-mode/git/service.ts:7](). Key functions include:
- `isGitAvailable()`: Checks if Git is installed and accessible [apps/x/packages/core/src/code-mode/git/service.ts:23-30]().
- `repoInfo(cwd)`: Retrieves high-level Git repository information like branch, commit status, and dirty count [apps/x/packages/core/src/code-mode/git/service.ts:32-82](). This populates the `GitRepoInfo` type [apps/x/packages/shared/src/code-sessions.ts:19-29]().
- `status(cwd)`: Provides a detailed list of changed files, their states (`GitFileState` like `modified`, `added`, `deleted`, `untracked`, `renamed`), and line insertion/deletion counts [apps/x/packages/core/src/code-mode/git/service.ts:116-170](). This data is represented by the `GitStatusFile` type [apps/x/packages/shared/src/code-sessions.ts:98-104]().

The `gitService` handles paths relative to the repository root, even when a project is a subdirectory of a larger Git repository [apps/x/packages/core/src/code-mode/git/service.ts:87-92]().

Sources:
- [apps/x/apps/renderer/src/components/code/use-code-git-status.ts]()
- [apps/x/packages/core/src/code-mode/git/service.ts]()
- [apps/x/packages/core/src/code-mode/git/service.ts:7]()
- [apps/x/packages/core/src/code-mode/git/service.ts:23-30]()
- [apps/x/packages/core/src/code-mode/git/service.ts:32-82]()
- [apps/x/packages/shared/src/code-sessions.ts:19-29]()
- [apps/x/packages/core/src/code-mode/git/service.ts:116-170]()
- [apps/x/packages/shared/src/code-sessions.ts:98-104]()
- [apps/x/packages/core/src/code-mode/git/service.ts:87-92]()

## Coding Run Rendering

The `CodingRunTimeline` component [apps/x/apps/renderer/src/components/coding-run.tsx:117]() is responsible for rendering the agent's activity during a coding session. It processes a stream of `CodeRunEvent`s [apps/x/packages/shared/src/code-mode.js]() and reduces them into a structured timeline for display.

The `reduceEvents` function [apps/x/apps/renderer/src/components/coding-run.tsx:37-94]() transforms the raw event stream into a series of `Row` types:
- `TextRow`: Agent messages.
- `ToolRow`: Tool calls, including their status and any associated file diffs.
- `PlanRow`: The agent's current plan.
- `PermRow`: Permission requests and decisions.

Each `ToolRow` can display an icon based on the `toolKind` (e.g., `Eye` for read, `Pencil` for edit, `Terminal` for execute) [apps/x/apps/renderer/src/components/coding-run.tsx:96-107](). Plan entries are marked with icons indicating their status (completed, in progress) [apps/x/apps/renderer/src/components/coding-run.tsx:109-113](). File diffs associated with tool calls can be made clickable to open a diff viewer [apps/x/apps/renderer/src/components/coding-run.tsx:120-125]().

Sources:
- [apps/x/apps/renderer/src/components/coding-run.tsx:117]()
- [apps/x/packages/shared/src/code-mode.js]()
- [apps/x/apps/renderer/src/components/coding-run.tsx:37-94]()
- [apps/x/apps/renderer/src/components/coding-run.tsx:96-107]()
- [apps/x/apps/renderer/src/components/coding-run.tsx:109-113]()
- [apps/x/apps/renderer/src/components/coding-run.tsx:120-125]()

---

# Page: Spaces and Harbor

# Spaces and Harbor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/harbor/CONTRACT.md](apps/harbor/CONTRACT.md)
- [apps/harbor/packages/protocol/src/api.ts](apps/harbor/packages/protocol/src/api.ts)
- [apps/harbor/packages/server/src/http.ts](apps/harbor/packages/server/src/http.ts)
- [apps/harbor/packages/server/src/memory-store.ts](apps/harbor/packages/server/src/memory-store.ts)
- [apps/harbor/packages/server/src/migrations.ts](apps/harbor/packages/server/src/migrations.ts)
- [apps/harbor/packages/server/src/pg-store.ts](apps/harbor/packages/server/src/pg-store.ts)
- [apps/harbor/packages/server/src/service.ts](apps/harbor/packages/server/src/service.ts)
- [apps/harbor/packages/server/src/store.ts](apps/harbor/packages/server/src/store.ts)
- [apps/harbor/packages/server/test/api.test.ts](apps/harbor/packages/server/test/api.test.ts)
- [apps/harbor/packages/server/test/pg-store.test.ts](apps/harbor/packages/server/test/pg-store.test.ts)
- [apps/x/apps/renderer/src/components/spaces-view.tsx](apps/x/apps/renderer/src/components/spaces-view.tsx)
- [apps/x/apps/renderer/src/components/spaces/files-tab.tsx](apps/x/apps/renderer/src/components/spaces/files-tab.tsx)
- [apps/x/apps/renderer/src/components/spaces/general-stream.tsx](apps/x/apps/renderer/src/components/spaces/general-stream.tsx)
- [apps/x/apps/renderer/src/components/spaces/message-row.tsx](apps/x/apps/renderer/src/components/spaces/message-row.tsx)
- [apps/x/apps/renderer/src/components/spaces/space-rail.tsx](apps/x/apps/renderer/src/components/spaces/space-rail.tsx)
- [apps/x/apps/renderer/src/components/spaces/thread-pane.tsx](apps/x/apps/renderer/src/components/spaces/thread-pane.tsx)
- [apps/x/apps/renderer/src/hooks/use-space-chat.ts](apps/x/apps/renderer/src/hooks/use-space-chat.ts)
- [apps/x/apps/renderer/src/hooks/use-spaces.ts](apps/x/apps/renderer/src/hooks/use-spaces.ts)
- [apps/x/packages/core/src/spaces/client.ts](apps/x/packages/core/src/spaces/client.ts)

</details>



This page provides a high-level overview of Rowboat's collaborative "Spaces" feature and the "Harbor" server that powers it. Spaces are designed for real-time collaboration, allowing users to share and co-edit documents, chat, and manage tasks within a structured environment. The Harbor server acts as the backend, managing data persistence, real-time updates, and user authentication for these collaborative spaces.

For detailed information on specific aspects, please refer to the linked child pages.

## Spaces UI

The Spaces UI, primarily implemented in `SpacesView` [apps/x/apps/renderer/src/components/spaces-view.tsx:90-103](), offers a rich, interactive experience for users. It features a flexible two-column layout that adapts to screen size, allowing users to view chat streams, threads, files, and whiteboards simultaneously or individually. The UI includes a dedicated space rail for navigation, a general stream for main conversations, and thread panes for focused discussions. Users can compose messages with rich markdown, manage files, utilize a whiteboard, and interact with features like search, polls, emojis, and bookmarks. Notification preferences and unread indicators ensure users stay informed.

For a deep dive into the UI components and their interactions, see [Spaces UI](#6.1).

### Spaces UI Layout

The `SpacesView` component [apps/x/apps/renderer/src/components/spaces-view.tsx:90-103]() is the root of the Spaces UI, managing the overall layout and state. It dynamically adjusts between a single-column and two-column display based on available width, with a `SPLIT_FLOOR` of 960px [apps/x/apps/renderer/src/components/spaces-view.tsx:61-61]() determining the threshold.

```mermaid
graph TD
    A[SpacesView] --> B{Space Selection}
    B -- "Selected Org & Space" --> C[SpacePane]
    C --> D[SpaceRail]
    C --> E[Chat Column]
    C --> F[Doc Column]

    D -- "Navigation" --> E
    D -- "Navigation" --> F

    E -- "General Stream" --> G[GeneralStream]
    E -- "Thread View" --> H[ThreadPane]

    F -- "File Viewer" --> I[FileColumn]
    F -- "Whiteboard" --> J[WhiteboardPane]

    G -- "Composer" --> K[Composer]
    H -- "Composer" --> K

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [apps/x/apps/renderer/src/components/spaces-view.tsx:90-103]()
- [apps/x/apps/renderer/src/components/spaces-view.tsx:61-61]()

### General Stream and Thread Panes

The `GeneralStream` component [apps/x/apps/renderer/src/components/spaces/general-stream.tsx:46-66]() displays the main conversation flow within a space, showing root messages and handling message loading, presence indicators, and read states. The `ThreadPane` component [apps/x/apps/renderer/src/components/spaces/thread-pane.tsx:44-73]() provides a focused view for discussions, displaying a root message and its replies. Both utilize the `Composer` [apps/x/apps/renderer/src/components/spaces/general-stream.tsx:4-4]() for message input and `MessageRow` [apps/x/apps/renderer/src/components/spaces/message-row.tsx:24-26]() for rendering individual messages.

```mermaid
graph TD
    A[GeneralStream] --> B[MessageRow]
    A --> C[Composer]
    A --> D[TypingIndicator]
    A --> E[NewDivider]

    F[ThreadPane] --> B
    F --> C
    F --> D
    F --> E
    F --> G[ArtifactsSummary]

    B -- "Reactions" --> H[ReactionChips]
    B -- "Link Previews" --> I[MessageLinkPreview]
    B -- "Polls" --> J[PollCard]

    C -- "Markdown Input" --> K[Tiptap Editor]
    C -- "Mentions" --> L[resolveMentions]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [apps/x/apps/renderer/src/components/spaces/general-stream.tsx:46-66]()
- [apps/x/apps/renderer/src/components/spaces/thread-pane.tsx:44-73]()
- [apps/x/apps/renderer/src/components/spaces/general-stream.tsx:4-4]()
- [apps/x/apps/renderer/src/components/spaces/message-row.tsx:24-26]()

## Spaces Client and IPC

The `@x/core` spaces client handles the client-side logic for interacting with Harbor. This includes managing organizations (`OrgWithSpaces` [apps/x/apps/renderer/src/hooks/use-spaces.ts:10-10]()), live presence (`SpacePresence` [apps/x/apps/renderer/src/hooks/use-space-chat.ts:20-20]()), and a blob cache. It also manages mention watching and notification preferences, scheduling updates as needed. The main Electron process exposes an IPC surface (`window.ipc.invoke` [apps/x/apps/renderer/src/components/spaces/files-tab.tsx:109-111]()) for renderer processes to communicate with the backend, including functionality for link previews.

For a detailed explanation of the client-side architecture and inter-process communication, see [Spaces Client and IPC](#6.2).

## Harbor Server

Harbor is the reference server implementation for the Spaces Protocol [apps/harbor/CONTRACT.md:1-3](). It provides the backend services for collaborative spaces, including message storage, file management, and real-time event delivery. The server exposes three main "doors": HTTP for RESTful API calls (`http.ts` [apps/harbor/packages/server/src/http.ts:1-1]()), WebSocket for live updates (`ws.ts`), and MCP for agent interactions (`mcp.ts`). Data is persisted using a PostgreSQL database (`pg-store.ts` [apps/harbor/packages/server/src/pg-store.ts:28-30]()) or an in-memory store (`memory-store.ts` [apps/harbor/packages/server/src/memory-store.ts:1-1]()) for development. It includes a merge engine (`merge.ts` [apps/harbor/packages/server/src/merge.ts:1-1]()) for conflict resolution, robust authentication drivers (dev and OIDC), and blob storage for binary assets. Database schema changes are managed through versioned migrations (`migrations.ts` [apps/harbor/packages/server/src/migrations.ts:20-20]()).

For an in-depth look at the server's architecture and components, see [Harbor Server](#6.3).

### Harbor Service Core

The `HarborService` class [apps/harbor/packages/server/src/service.ts:106-110]() is the central component of the Harbor server, implementing the core business logic for all Spaces operations. It interacts with the `Store` interface [apps/harbor/packages/server/src/store.ts:1-1]() for data persistence and the `SpaceHub` [apps/harbor/packages/server/src/hub.ts:1-1]() for real-time event publishing.

```mermaid
graph TD
    A[HarborService] --> B[Store Interface]
    A --> C[SpaceHub]
    A --> D[BlobStore]
    A --> E[Merge Engine]

    B -- "PostgreSQL" --> F[PgStore]
    B -- "In-Memory" --> G[MemoryStore]

    F --> H[migrations.ts]

    C -- "WebSocket" --> I[ws.ts]
    C -- "HTTP" --> J[http.ts]
    C -- "MCP" --> K[mcp.ts]

    E --> L[merge3]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [apps/harbor/packages/server/src/service.ts:106-110]()
- [apps/harbor/packages/server/src/store.ts:1-1]()
- [apps/harbor/packages/server/src/hub.ts:1-1]()
- [apps/harbor/packages/server/src/pg-store.ts:28-30]()
- [apps/harbor/packages/server/src/memory-store.ts:1-1]()
- [apps/harbor/packages/server/src/migrations.ts:20-20]()
- [apps/harbor/packages/server/src/merge.ts:1-1]()
- [apps/harbor/packages/server/src/http.ts:1-1]()

---

# Page: Spaces UI

# Spaces UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/SPACES_WHITEBOARD.md](apps/x/SPACES_WHITEBOARD.md)
- [apps/x/apps/renderer/src/components/rich-markdown-viewer.tsx](apps/x/apps/renderer/src/components/rich-markdown-viewer.tsx)
- [apps/x/apps/renderer/src/components/spaces-sidebar-section.tsx](apps/x/apps/renderer/src/components/spaces-sidebar-section.tsx)
- [apps/x/apps/renderer/src/components/spaces-view.tsx](apps/x/apps/renderer/src/components/spaces-view.tsx)
- [apps/x/apps/renderer/src/components/spaces/bookmarks.tsx](apps/x/apps/renderer/src/components/spaces/bookmarks.tsx)
- [apps/x/apps/renderer/src/components/spaces/composer.tsx](apps/x/apps/renderer/src/components/spaces/composer.tsx)
- [apps/x/apps/renderer/src/components/spaces/emoji-picker.tsx](apps/x/apps/renderer/src/components/spaces/emoji-picker.tsx)
- [apps/x/apps/renderer/src/components/spaces/files-tab.tsx](apps/x/apps/renderer/src/components/spaces/files-tab.tsx)
- [apps/x/apps/renderer/src/components/spaces/forward-dialog.tsx](apps/x/apps/renderer/src/components/spaces/forward-dialog.tsx)
- [apps/x/apps/renderer/src/components/spaces/general-stream.tsx](apps/x/apps/renderer/src/components/spaces/general-stream.tsx)
- [apps/x/apps/renderer/src/components/spaces/message-row.tsx](apps/x/apps/renderer/src/components/spaces/message-row.tsx)
- [apps/x/apps/renderer/src/components/spaces/poll-dialog.tsx](apps/x/apps/renderer/src/components/spaces/poll-dialog.tsx)
- [apps/x/apps/renderer/src/components/spaces/space-markdown.tsx](apps/x/apps/renderer/src/components/spaces/space-markdown.tsx)
- [apps/x/apps/renderer/src/components/spaces/space-rail.tsx](apps/x/apps/renderer/src/components/spaces/space-rail.tsx)
- [apps/x/apps/renderer/src/components/spaces/space-search.tsx](apps/x/apps/renderer/src/components/spaces/space-search.tsx)
- [apps/x/apps/renderer/src/components/spaces/thread-pane.tsx](apps/x/apps/renderer/src/components/spaces/thread-pane.tsx)
- [apps/x/apps/renderer/src/components/spaces/whiteboard-pane.tsx](apps/x/apps/renderer/src/components/spaces/whiteboard-pane.tsx)
- [apps/x/apps/renderer/src/hooks/use-space-chat.ts](apps/x/apps/renderer/src/hooks/use-space-chat.ts)
- [apps/x/apps/renderer/src/hooks/use-space-members.ts](apps/x/apps/renderer/src/hooks/use-space-members.ts)
- [apps/x/apps/renderer/src/hooks/use-spaces.ts](apps/x/apps/renderer/src/hooks/use-spaces.ts)
- [apps/x/apps/renderer/src/lib/shortcut.ts](apps/x/apps/renderer/src/lib/shortcut.ts)
- [apps/x/apps/renderer/src/lib/spaces-conventions.test.ts](apps/x/apps/renderer/src/lib/spaces-conventions.test.ts)
- [apps/x/apps/renderer/src/lib/spaces-conventions.ts](apps/x/apps/renderer/src/lib/spaces-conventions.ts)
- [apps/x/apps/renderer/src/lib/spaces-presentation.test.ts](apps/x/apps/renderer/src/lib/spaces-presentation.test.ts)
- [apps/x/apps/renderer/src/lib/spaces-presentation.ts](apps/x/apps/renderer/src/lib/spaces-presentation.ts)
- [apps/x/apps/renderer/src/lib/viewer-links.test.ts](apps/x/apps/renderer/src/lib/viewer-links.test.ts)
- [apps/x/apps/renderer/src/lib/viewer-links.ts](apps/x/apps/renderer/src/lib/viewer-links.ts)
- [apps/x/apps/renderer/src/lib/whiteboard-saver.test.ts](apps/x/apps/renderer/src/lib/whiteboard-saver.test.ts)
- [apps/x/apps/renderer/src/lib/whiteboard-saver.ts](apps/x/apps/renderer/src/lib/whiteboard-saver.ts)

</details>



This page details the user interface components and interactions within the "Spaces" feature of Rowboat X. Spaces provide a collaborative environment for teams, featuring real-time chat, file sharing, whiteboards, and more. The UI is designed to be responsive, adapting its layout based on available screen real estate, and provides a consistent experience across different content types.

## SpacesView Layout

The `SpacesView` component [apps/x/apps/renderer/src/components/spaces-view.tsx:90-103]() is the root component for displaying a selected Space. It manages the overall layout, which can be a single column or a two-column split, depending on the content being viewed and the window width.

The layout logic is governed by several constants:
- `CHAT_FLOOR` [apps/x/apps/renderer/src/components/spaces-view.tsx:52]() defines the minimum width the chat pane will occupy when a document is open beside it.
- `SPLIT_FLOOR` [apps/x/apps/renderer/src/components/spaces-view.tsx:61-62]() determines the minimum content width required for a two-column layout. Below this threshold, the UI always presents a single column.
- `COLUMN_ANIM_MS` [apps/x/apps/renderer/src/components/spaces-view.tsx:64]() and `DIVIDER_W` [apps/x/apps/renderer/src/components/spaces-view.tsx:66]() control animation duration and divider width for column resizing.

The `SpaceSelection` type [apps/x/apps/renderer/src/components/spaces-view.tsx:48]() defines the currently active organization and space. If no valid selection is present, the `useEffect` hook [apps/x/apps/renderer/src/components/spaces-view.tsx:111-121]() automatically navigates to the first available space.

The `columnMemory` [apps/x/apps/renderer/src/components/spaces-view.tsx:79]() `Map` stores the last-known state of the document column (which document was open and if chat was beside it) for each space, providing a persistent view within a single app session.

```mermaid
graph TD
    A[SpacesView] --> B{Selection Valid?}
    B -- No --> C[Navigate to First Space]
    B -- Yes --> D[SpacePane]
    D --> E{Window Width < SPLIT_FLOOR?}
    E -- Yes --> F[Single Column Layout]
    E -- No --> G[Two Column Layout]
    G --> H[Chat Pane (min CHAT_FLOOR)]
    G --> I[Document Pane (right)]
    F --> J[Content (Chat or Document)]
    style A fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: SpacesView Layout Flow**

Sources:
- [apps/x/apps/renderer/src/components/spaces-view.tsx:48-66]()
- [apps/x/apps/renderer/src/components/spaces-view.tsx:79]()
- [apps/x/apps/renderer/src/components/spaces-view.tsx:90-103]()
- [apps/x/apps/renderer/src/components/spaces-view.tsx:111-121]()

## Space Rail

The `SpaceRail` component [apps/x/apps/renderer/src/components/spaces/space-rail.tsx:64-96]() serves as the primary navigation sidebar within a Space. It's a collapsible strip that presents two main sections: "Chat" (Messages and discussions) and "Files" (file tree and whiteboards).

Key features of the Space Rail:
- **Collapsible Sections**: Both Chat and Files sections can be collapsed, handing their height to the other section.
- **Resizable Panes**: The divider between Chat and Files can be dragged to resize their respective heights. The `filesHeight` state [apps/x/apps/renderer/src/components/spaces/space-rail.tsx:107]() persists this setting in `localStorage` using `FILES_HEIGHT_KEY` [apps/x/apps/renderer/src/components/spaces/space-rail.tsx:58]().
- **Pinned/Docked State**: The rail can be docked (pushing content) or collapsed to an edge sliver with a hover drawer, managed by the `open` and `onTogglePin` props [apps/x/apps/renderer/src/components/spaces/space-rail.tsx:92-95]().
- **Chat View**: Displays live discussions or archived ones, toggled by the `chatView` state [apps/x/apps/renderer/src/components/spaces/space-rail.tsx:100]().
- **File Tree**: Renders the `FileTree` component [apps/x/apps/renderer/src/components/spaces/files-tab.tsx:38-61]() for navigating space assets.
- **Notification Preferences**: The `NOTIFY_CHOICES` [apps/x/apps/renderer/src/components/spaces/space-rail.tsx:48-52]() array defines options for notification levels (`all`, `mentions`, `mute`).

Sources:
- [apps/x/apps/renderer/src/components/spaces/space-rail.tsx:48-52]()
- [apps/x/apps/renderer/src/components/spaces/space-rail.tsx:57-62]()
- [apps/x/apps/renderer/src/components/spaces/space-rail.tsx:64-96]()
- [apps/x/apps/renderer/src/components/spaces/space-rail.tsx:100]()
- [apps/x/apps/renderer/src/components/spaces/space-rail.tsx:107]()
- [apps/x/apps/renderer/src/components/spaces/files-tab.tsx:38-61]()

## General Stream and Thread Panes

### General Stream
The `GeneralStream` component [apps/x/apps/renderer/src/components/spaces/general-stream.tsx:46-66]() displays the main chat feed of a space. It's responsible for rendering messages, handling scrolling, and managing read states.

Key aspects:
- **Message Rendering**: Uses `MessageRow` [apps/x/apps/renderer/src/components/spaces/message-row.tsx:24-25]() to display individual messages, including reactions, replies, and attachments.
- **Read State Management**: The `newSince` state [apps/x/apps/renderer/src/components/spaces/general-stream.tsx:77]() tracks the last read message, and `markTopicRead` [apps/x/apps/renderer/src/components/spaces/general-stream.tsx:92]() updates it when the stream is visible.
- **Scrolling Behavior**: `scrollRef` [apps/x/apps/renderer/src/components/spaces/general-stream.tsx:69]() and `bottomRef` [apps/x/apps/renderer/src/components/spaces/general-stream.tsx:70]() are used to manage scroll position, ensuring new messages keep the tail in view unless the user has scrolled up.
- **Optimistic Updates**: `buildPendingMessage` [apps/x/apps/renderer/src/hooks/use-space-chat.ts:35-45]() creates temporary messages for immediate display after sending, which are later reconciled with server responses.
- **Presence**: `usePresenceSender` [apps/x/apps/renderer/src/components/spaces/general-stream.tsx:71]() reports typing status.

```mermaid
graph TD
    A[GeneralStream] --> B[MessageRow (for each message)]
    A --> C[Composer]
    A --> D[PinnedBanner]
    A --> E[TypingIndicator]
    B --> F[SpaceMarkdown (for message body)]
    B --> G[ReactionChips]
    B --> H[MessageLinkPreview]
    C --> I[onSend]
    C --> J[onSchedule]
    C --> K[onCreatePoll]
    A -- "visible=true" --> L[markTopicRead]
    A -- "new messages" --> M[Scroll to Bottom (if near bottom)]
    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: General Stream Component Flow**

Sources:
- [apps/x/apps/renderer/src/components/spaces/general-stream.tsx:46-66]()
- [apps/x/apps/renderer/src/components/spaces/general-stream.tsx:69-71]()
- [apps/x/apps/renderer/src/components/spaces/general-stream.tsx:77]()
- [apps/x/apps/renderer/src/components/spaces/general-stream.tsx:92]()
- [apps/x/apps/renderer/src/components/spaces/message-row.tsx:24-25]()
- [apps/x/apps/renderer/src/hooks/use-space-chat.ts:35-45]()

### Thread Pane
The `ThreadPane` component [apps/x/apps/renderer/src/components/spaces/thread-pane.tsx:44-73]() displays a single message thread, including the root message and all its replies.

Key aspects:
- **Thread Identity**: Identified by `rootMessageId` [apps/x/apps/renderer/src/components/spaces/thread-pane.tsx:51]().
- **Message Loading**: Initially seeded from a cached snapshot (`getThreadSnapshot` [apps/x/apps/renderer/src/hooks/use-space-chat.ts:690-690]()), then fetches full thread data.
- **Composer**: Includes a `Composer` [apps/x/apps/renderer/src/components/spaces/composer.tsx:86-110]() for replying within the thread.
- **Artifacts Rail**: Can toggle an `artifactsRailOpen` [apps/x/apps/renderer/src/components/spaces/thread-pane.tsx:68]() to show related artifacts.
- **Keyboard Shortcuts**: `Escape` key navigates back to the main stream [apps/x/apps/renderer/src/components/spaces/thread-pane.tsx:110-117]().

Sources:
- [apps/x/apps/renderer/src/components/spaces/thread-pane.tsx:44-73]()
- [apps/x/apps/renderer/src/components/spaces/thread-pane.tsx:51]()
- [apps/x/apps/renderer/src/components/spaces/thread-pane.tsx:68]()
- [apps/x/apps/renderer/src/components/spaces/thread-pane.tsx:110-117]()
- [apps/x/apps/renderer/src/components/spaces/composer.tsx:86-110]()
- [apps/x/apps/renderer/src/hooks/use-space-chat.ts:690-690]()

## Composer and Markdown Presentation

### Composer
The `Composer` component [apps/x/apps/renderer/src/components/spaces/composer.tsx:86-110]() is the input area for sending messages in both the general stream and thread panes.

Features:
- **Text Input**: A `Textarea` [apps/x/apps/renderer/src/components/ui/textarea.tsx:3]() for message composition. `Enter` sends, `Shift+Enter` creates a new line.
- **Mentions**: `@` autocompletes members, `@here`, `@rowboat`, and space files. `MENTION_RE` [apps/x/apps/renderer/src/components/spaces/composer.tsx:66]() defines the regex for mention detection.
- **Agent Options**: When `@rowboat` is mentioned, a strip of agent options (model, permissions, search, terminal) appears, defined by the `AgentOptions` interface [apps/x/apps/renderer/src/components/spaces/composer.tsx:48-53]().
- **Attachments**: Supports drag-and-drop, paste, and file input for attachments. Attachments are uploaded in two phases (upload at attach time, not send time) and represented as `AttachmentState` [apps/x/apps/renderer/src/components/spaces/composer.tsx:33-44]().
- **Slash Commands**: Supports commands like `/ask` (built-in) and custom `SlashCommand`s [apps/x/apps/renderer/src/components/spaces/composer.tsx:69-74]().
- **Draft Persistence**: The `draftKey` prop [apps/x/apps/renderer/src/components/spaces/composer.tsx:103]() allows persisting unsent text in `localStorage`.

Sources:
- [apps/x/apps/renderer/src/components/spaces/composer.tsx:33-44]()
- [apps/x/apps/renderer/src/components/spaces/composer.tsx:48-53]()
- [apps/x/apps/renderer/src/components/spaces/composer.tsx:66]()
- [apps/x/apps/renderer/src/components/spaces/composer.tsx:69-74]()
- [apps/x/apps/renderer/src/components/spaces/composer.tsx:86-110]()
- [apps/x/apps/renderer/src/components/spaces/composer.tsx:103]()
- [apps/x/apps/renderer/src/components/ui/textarea.tsx:3]()

### Markdown Presentation
The `SpaceMarkdown` component [apps/x/apps/renderer/src/components/spaces/space-markdown.tsx:26-36]() is the dedicated markdown renderer for space content (messages, thread parents). It extends `Streamdown` with space-specific features.

Key functionalities:
- **Mentions**: `decorateMentions` [apps/x/apps/renderer/src/lib/spaces-presentation.ts:23-24]() processes `@` mentions, linking them to member profiles.
- **Blobs**: Canonical `https` blob links are rewritten to `app://space-blob` [apps/x/apps/renderer/src/lib/spaces-presentation.ts:20]() for internal handling. Images are rendered inline, while other blobs appear as download cards (`BlobLinkCard` [apps/x/apps/renderer/src/components/spaces/space-markdown.tsx:57-97]()).
- **File Links**: Relative file links are resolved against the space's file tree and open in the file pane. `rewriteFileLinks` [apps/x/apps/renderer/src/lib/spaces-presentation.ts:22]() handles this transformation.
- **Image Lightbox**: `ImageLightbox` [apps/x/apps/renderer/src/components/spaces/space-markdown.tsx:106-122]() provides a Discord-style viewer for images, with zoom, pan, and download options.

Sources:
- [apps/x/apps/renderer/src/components/spaces/space-markdown.tsx:26-36]()
- [apps/x/apps/renderer/src/components/spaces/space-markdown.tsx:57-97]()
- [apps/x/apps/renderer/src/components/spaces/space-markdown.tsx:106-122]()
- [apps/x/apps/renderer/src/lib/spaces-presentation.ts:20]()
- [apps/x/apps/renderer/src/lib/spaces-presentation.ts:22]()
- [apps/x/apps/renderer/src/lib/spaces-presentation.ts:23-24]()

## Files Tab

The `FilesTab` (implicitly rendered by `FileTree` [apps/x/apps/renderer/src/components/spaces/files-tab.tsx:38-61]() within `SpaceRail`) provides a file browser for the current space.

Key features:
- **File Tree**: `buildFileTree` [apps/x/apps/renderer/src/lib/spaces-presentation.ts:123]() constructs a hierarchical view of files and folders, with `README.md` files prioritized.
- **Draft Folders**: Supports local-only "draft folders" [apps/x/apps/renderer/src/components/spaces/files-tab.tsx:44]() that become real when a file is added.
- **File Actions**:
    - **Rename/Move**: Files can be renamed or moved by editing their path. `commitMove` [apps/x/apps/renderer/src/components/spaces/files-tab.tsx:105]() handles the IPC call to `spaces:moveAsset`.
    - **Delete**: Files can be deleted, moving them to the trash.
    - **Upload**: `UploadFilesDialog` [apps/x/apps/renderer/src/components/spaces/files-tab.tsx:10-12]() facilitates uploading new files.
    - **Download**: `spaces:saveBlob` [apps/x/apps/renderer/src/components/spaces/space-markdown.tsx:74]() IPC call handles downloading blobs.
- **Unread Indicators**: `unreadPaths` [apps/x/apps/renderer/src/components/spaces/files-tab.tsx:46]() highlights files with changes since the last read.
- **Drag and Drop**: Supports dragging files to move them between folders using the `ASSET_DRAG_MIME` [apps/x/apps/renderer/src/components/spaces/files-tab.tsx:35]() MIME type.

Sources:
- [apps/x/apps/renderer/src/components/spaces/files-tab.tsx:10-12]()
- [apps/x/apps/renderer/src/components/spaces/files-tab.tsx:35]()
- [apps/x/apps/renderer/src/components/spaces/files-tab.tsx:38-61]()
- [apps/x/apps/renderer/src/components/spaces/files-tab.tsx:44]()
- [apps/x/apps/renderer/src/components/spaces/files-tab.tsx:46]()
- [apps/x/apps/renderer/src/components/spaces/files-tab.tsx:105]()
- [apps/x/apps/renderer/src/components/spaces/space-markdown.tsx:74]()
- [apps/x/apps/renderer/src/lib/spaces-presentation.ts:123]()

## Whiteboard Pane

The `WhiteboardPane` component [apps/x/apps/renderer/src/components/spaces/whiteboard-pane.tsx:1-1]() is a lazily loaded component that provides an Excalidraw-based whiteboard editor within a space. It's loaded only when a board is opened, minimizing the initial bundle size.

Sources:
- [apps/x/apps/renderer/src/components/spaces-view.tsx:82]()
- [apps/x/apps/renderer/src/components/spaces/whiteboard-pane.tsx:1-1]()

## Search

The `SpaceSearch` component [apps/x/apps/renderer/src/components/spaces/space-search.tsx:1-1]() provides search functionality within a space. It allows users to find messages and files.

Sources:
- [apps/x/apps/renderer/src/components/spaces-view.tsx:17]()
- [apps/x/apps/renderer/src/components/spaces/space-search.tsx:1-1]()

## Polls, Emoji, and Bookmarks

### Polls
The `PollDialogHost` component [apps/x/apps/renderer/src/components/spaces/poll-dialog.tsx:1-1]() manages the creation and display of polls.
- **Creation**: Polls can be created via the composer's `onCreatePoll` [apps/x/apps/renderer/src/components/spaces/composer.tsx:89]() prop or the `/poll` slash command.
- **Voting**: `applyPollVote` [apps/x/apps/renderer/src/lib/spaces-poll.ts:1-1]() handles user votes.

Sources:
- [apps/x/apps/renderer/src/components/spaces/composer.tsx:89]()
- [apps/x/apps/renderer/src/components/spaces/poll-dialog.tsx:1-1]()
- [apps/x/apps/renderer/src/lib/spaces-poll.ts:1-1]()

### Emoji
- **Emoji Picker**: `EmojiPickerPopover` [apps/x/apps/renderer/src/components/spaces/emoji-picker.tsx:1-1]() allows users to add reactions to messages.
- **Frequent Emoji**: `frequentEmoji` [apps/x/apps/renderer/src/lib/emoji-data.ts:1-1]() and `noteEmojiUsed` [apps/x/apps/renderer/src/lib/emoji-data.ts:1-1]() track and display frequently used emojis.
- **Reaction Chips**: `ReactionChips` [apps/x/apps/renderer/src/components/spaces/message-row.tsx:46-110]() displays current reactions on a message, with hover cards showing reactors.

Sources:
- [apps/x/apps/renderer/src/components/spaces/emoji-picker.tsx:1-1]()
- [apps/x/apps/renderer/src/components/spaces/message-row.tsx:46-110]()
- [apps/x/apps/renderer/src/lib/emoji-data.ts:1-1]()

### Bookmarks
The `BookmarksPopover` component [apps/x/apps/renderer/src/components/spaces/bookmarks.tsx:1-1]() provides a way to manage bookmarked messages or content within a space.

Sources:
- [apps/x/apps/renderer/src/components/spaces-view.tsx:11]()
- [apps/x/apps/renderer/src/components/spaces/bookmarks.tsx:1-1]()

## Unread and Notification Preferences

### Unread Counts
- **Sidebar Indicators**: The `SpacesSidebarSection` [apps/x/apps/renderer/src/components/spaces-sidebar-section.tsx:23-26]() displays unread counts for spaces using `useSpacesUnreadCounts` [apps/x/apps/renderer/src/hooks/use-space-chat.ts:790-790]().
- **Read State**: `getTopicLastReadAt` [apps/x/apps/renderer/src/lib/spaces-read-state.ts:1-1]() and `markTopicRead` [apps/x/apps/renderer/src/lib/spaces-read-state.ts:1-1]() manage the read state for topics and streams.
- **Unread Changes**: `isUnreadChange` [apps/x/apps/renderer/src/lib/spaces-presentation.ts:23-24]() helps determine if a change set indicates an unread update.

Sources:
- [apps/x/apps/renderer/src/components/spaces-sidebar-section.tsx:23-26]()
- [apps/x/apps/renderer/src/lib/spaces-presentation.ts:23-24]()
- [apps/x/apps/renderer/src/lib/spaces-read-state.ts:1-1]()
- [apps/x/apps/renderer/src/hooks/use-space-chat.ts:790-790]()

### Notification Preferences
- **`useSpaceNotifyPrefs` Hook**: The `useSpaceNotifyPrefs` hook [apps/x/apps/renderer/src/hooks/use-spaces-notify.ts:1-1]() manages notification settings for a space.
- **`NotifyLevel`**: Defines notification levels: `all`, `mentions`, `mute` [apps/x/apps/renderer/src/components/spaces/space-rail.tsx:48-52]().
- **UI Integration**: Notification preferences are exposed in the Space Rail's dropdown menu [apps/x/apps/renderer/src/components/spaces/space-rail.tsx:48-52]().

Sources:
- [apps/x/apps/renderer/src/components/spaces/space-rail.tsx:48-52]()
- [apps/x/apps/renderer/src/hooks/use-spaces-notify.ts:1-1]()

---

# Page: Spaces Client and IPC

# Spaces Client and IPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/harbor/packages/protocol/src/events.ts](apps/harbor/packages/protocol/src/events.ts)
- [apps/harbor/packages/server/src/apex.ts](apps/harbor/packages/server/src/apex.ts)
- [apps/harbor/packages/server/src/deployment.ts](apps/harbor/packages/server/src/deployment.ts)
- [apps/harbor/packages/server/src/server.ts](apps/harbor/packages/server/src/server.ts)
- [apps/harbor/packages/server/src/ws.ts](apps/harbor/packages/server/src/ws.ts)
- [apps/harbor/packages/server/test/multi-org.test.ts](apps/harbor/packages/server/test/multi-org.test.ts)
- [apps/harbor/packages/server/test/ws.test.ts](apps/harbor/packages/server/test/ws.test.ts)
- [apps/x/apps/main/src/spaces/ipc.ts](apps/x/apps/main/src/spaces/ipc.ts)
- [apps/x/apps/renderer/src/components/spaces/atoms.tsx](apps/x/apps/renderer/src/components/spaces/atoms.tsx)
- [apps/x/apps/renderer/src/hooks/use-spaces-notify.ts](apps/x/apps/renderer/src/hooks/use-spaces-notify.ts)
- [apps/x/apps/renderer/src/lib/spaces-mentions.ts](apps/x/apps/renderer/src/lib/spaces-mentions.ts)
- [apps/x/packages/core/src/config/remote-config.ts](apps/x/packages/core/src/config/remote-config.ts)
- [apps/x/packages/core/src/spaces/client.test.ts](apps/x/packages/core/src/spaces/client.test.ts)
- [apps/x/packages/core/src/spaces/live.ts](apps/x/packages/core/src/spaces/live.ts)
- [apps/x/packages/core/src/spaces/mention-watch.test.ts](apps/x/packages/core/src/spaces/mention-watch.test.ts)
- [apps/x/packages/core/src/spaces/mention-watch.ts](apps/x/packages/core/src/spaces/mention-watch.ts)
- [apps/x/packages/core/src/spaces/notify-prefs.ts](apps/x/packages/core/src/spaces/notify-prefs.ts)
- [apps/x/packages/core/src/spaces/oauth.ts](apps/x/packages/core/src/spaces/oauth.ts)
- [apps/x/packages/core/src/spaces/orgs.ts](apps/x/packages/core/src/spaces/orgs.ts)
- [apps/x/packages/core/src/spaces/scheduler.ts](apps/x/packages/core/src/spaces/scheduler.ts)
- [apps/x/packages/shared/src/spaces.test.ts](apps/x/packages/shared/src/spaces.test.ts)
- [apps/x/packages/shared/src/spaces.ts](apps/x/packages/shared/src/spaces.ts)

</details>



This page details the client-side implementation of Rowboat's collaborative "Spaces" feature, focusing on the `@x/core` Spaces client, its interactions with organizations, live frames, blob caching, mention watching, notification preferences, and scheduling. It also covers the main-process IPC surface for Spaces and link previews.

## Spaces Client (`@x/core/dist/spaces/client.js`)

The `SpacesClient` [apps/x/packages/core/src/spaces/client.test.ts:3-3]() in `@x/core` is the primary interface for interacting with a Harbor Spaces server. It provides methods for all Spaces operations, such as managing organizations, spaces, assets, messages, and topics. This client is designed to be robust, handling token refreshing and error conditions.

The client communicates with the Harbor server using HTTP requests and WebSockets for live updates. It is responsible for:
*   **Authentication**: Obtaining and refreshing authentication tokens for an organization [apps/x/packages/core/src/spaces/orgs.ts:95-106]().
*   **API Calls**: Making structured requests to the Harbor server's REST API for various operations like listing organizations, creating spaces, proposing changes to assets, posting messages, and searching [apps/x/packages/core/src/spaces/client.test.ts:33-171]().
*   **Error Handling**: Catching and propagating errors from the server, including authentication failures and business logic errors [apps/x/packages/core/src/spaces/client.test.ts:3-3]().

### Organizations (`@x/core/dist/spaces/orgs.js`)

The `orgs.js` module manages the configuration and lifecycle of organizations within the Rowboat client. It stores `OrgRecord` objects, which contain details about each organization the user is signed into, including its ID, name, address, base URL, and authentication information [apps/x/packages/core/src/spaces/orgs.ts:40-49]().

Key functionalities include:
*   **Listing Organizations**: `listOrgs()` retrieves all configured organizations [apps/x/packages/core/src/spaces/orgs.ts:200-202]().
*   **Adding Organizations**: `addDevOrg()` and `createOrgOnDeployment()` allow adding new organizations, either for development or by creating a new one on a deployment [apps/x/apps/main/src/spaces/ipc.ts:114-117]().
*   **Authentication**: `freshTokenFor()` ensures that a valid access token is available for each organization, handling OAuth token refreshing when necessary [apps/x/packages/core/src/spaces/orgs.ts:95-106](). This is crucial for maintaining continuous access to Spaces without requiring constant re-login.
*   **Configuration Persistence**: Organization records are persisted to `spaces_orgs.json` in the user's working directory [apps/x/packages/core/src/spaces/orgs.ts:56-72]().

```mermaid
graph TD
    subgraph "Rowboat Client"
        A[Renderer Process] --> B(Main Process IPC)
        B --> C(spaces:listOrgs)
        B --> D(spaces:addOrg)
        B --> E(spaces:signInOrg)
        B --> F(spaces:createOrg)
    end

    subgraph "@x/core/dist/spaces/orgs.js"
        C --> G[listOrgs()]
        D --> H[addDevOrg() / createOrgOnDeployment()]
        E --> I[signInOrg()]
        F --> J[createOrgOnDeployment()]
        G -- "OrgRecord[]" --> K{OrgRecord}
        H -- "OrgRecord" --> K
        I -- "OrgRecord" --> K
        J -- "OrgRecord" --> K
        K -- "Persists to" --> L(spaces_orgs.json)
    end

    subgraph "Harbor Server"
        H --> M(Harbor API: /v1/orgs)
        J --> M
        I --> N(Harbor API: OAuth Flow)
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#afa,stroke:#333,stroke-width:2px
    style H fill:#afa,stroke:#333,stroke-width:2px
    style I fill:#afa,stroke:#333,stroke-width:2px
    style J fill:#afa,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#ccf,stroke:#333,stroke-width:2px
    style N fill:#ccf,stroke:#333,stroke-width:2px
```
**Diagram: Organization Management Flow**
Sources: [apps/x/apps/main/src/spaces/ipc.ts:112-142](), [apps/x/packages/core/src/spaces/orgs.ts:40-49](), [apps/x/packages/core/src/spaces/orgs.ts:56-72](), [apps/x/packages/core/src/spaces/orgs.ts:95-106]()

### Live Frames (`@x/packages/core/src/spaces/live.ts`)

The `SpacesLive` class [apps/x/packages/core/src/spaces/live.ts:1-1]() manages WebSocket connections to Harbor for real-time updates. It subscribes to live frames from specific spaces within an organization, allowing the client to receive events like new messages, asset changes, and presence updates without polling.

*   **Subscription Management**: `SpacesLive` handles subscribing and unsubscribing to spaces, including resuming from a last-seen offset to ensure no events are missed [apps/harbor/packages/server/src/ws.ts:141-174]().
*   **Event Broadcasting**: Received `ServerFrame` events [apps/harbor/packages/protocol/src/events.ts:96-156]() are broadcast to all renderer windows via the main process IPC `spaces:events` channel [apps/x/apps/main/src/spaces/ipc.ts:91-96]().
*   **Reconnection Logic**: It includes logic for reconnecting and re-subscribing in case of connection drops, ensuring a resilient real-time experience.

```mermaid
graph TD
    subgraph "Rowboat Client"
        A[Renderer Window 1] --> B(Main Process IPC)
        A[Renderer Window 2] --> B
        B -- "spaces:subscribeSpace" --> C(SpacesLive.subscribe())
        B -- "spaces:unsubscribeSpace" --> D(SpacesLive.unsubscribe())
    end

    subgraph "@x/packages/core/src/spaces/live.ts"
        C --> E{WebSocket Connection}
        D --> E
        E -- "ClientFrame (subscribe/unsubscribe)" --> F(Harbor Server WS)
        F -- "ServerFrame (event, presence, whiteboard)" --> E
        E -- "Broadcast to all renderers" --> B
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#afa,stroke:#333,stroke-width:2px
    style D fill:#afa,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#ccf,stroke:#333,stroke-width:2px
```
**Diagram: Live Frame Data Flow**
Sources: [apps/x/apps/main/src/spaces/ipc.ts:91-96](), [apps/x/packages/core/src/spaces/live.ts:1-1](), [apps/harbor/packages/protocol/src/events.ts:96-156](), [apps/harbor/packages/server/src/ws.ts:141-174]()

### Blob Cache (`apps/x/apps/main/src/spaces/blob-cache.js`)

The `blobCache` module [apps/x/apps/main/src/spaces/ipc.ts:6-6]() in the main process handles caching of binary large objects (blobs), typically files uploaded to Spaces. This improves performance by reducing redundant downloads and provides offline access to previously viewed content.

### Mention Watching (`@x/core/dist/spaces/mention-watch.js`)

The `mention-watch.js` module [apps/x/packages/core/src/spaces/mention-watch.ts:1-1]() implements a main-side watcher that monitors all spaces across all organizations for mentions of the current user. This watcher operates independently of what is currently displayed in the UI.

Key features:
*   **Subscription**: It subscribes to every space of every org to scan incoming messages [apps/x/packages/core/src/spaces/mention-watch.ts:11-18]().
*   **Mention Detection**: It identifies mentions by display name, member ID, or `@here` [apps/x/packages/core/src/spaces/mention-watch.ts:3-3]().
*   **Notifications**: When a mention is detected, it triggers a notification, which can be suppressed if the app is focused (`onlyWhenBackground`) [apps/x/packages/core/src/spaces/mention-watch.ts:97-97]().
*   **Offset Persistence**: Offsets are persisted per space, allowing the watcher to replay missed messages and summarize them upon app relaunch [apps/x/packages/core/src/spaces/mention-watch.ts:23-24]().
*   **Cooldowns**: Notifications are subject to cooldown periods to prevent spamming [apps/x/packages/core/src/spaces/mention-watch.ts:28-29]().

```mermaid
graph TD
    subgraph "Rowboat Client (Main Process)"
        A[SpacesLive] -- "ServerFrame (event)" --> B(mention-watch.js)
        B -- "Detects @mentions" --> C{Is mention for current user?}
        C -- "Yes" --> D(Check Notify Prefs)
        D -- "Allowed & Not DND" --> E(Build NotifyInput)
        E --> F(notifyIfEnabled())
        F -- "Notification" --> G[OS Notification System]
        B -- "Persists" --> H(spaces_mention_offsets.json)
    end

    subgraph "@x/packages/core/src/spaces/mention-watch.js"
        B -- "Uses" --> I[isMissedArrival()]
        B -- "Uses" --> J[cooldownKeyFor()]
        B -- "Uses" --> K[mentionExcerpt()]
        B -- "Uses" --> L[buildMentionNotify()]
        B -- "Uses" --> M[buildMissedSummaryNotify()]
    end

    style A fill:#afa,stroke:#333,stroke-width:2px
    style B fill:#afa,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#afa,stroke:#333,stroke-width:2px
    style F fill:#afa,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#afa,stroke:#333,stroke-width:2px
    style J fill:#afa,stroke:#333,stroke-width:2px
    style K fill:#afa,stroke:#333,stroke-width:2px
    style L fill:#afa,stroke:#333,stroke-width:2px
    style M fill:#afa,stroke:#333,stroke-width:2px
```
**Diagram: Mention Watching and Notification Flow**
Sources: [apps/x/packages/core/src/spaces/mention-watch.ts:1-1](), [apps/x/packages/core/src/spaces/mention-watch.ts:3-3](), [apps/x/packages/core/src/spaces/mention-watch.ts:11-18](), [apps/x/packages/core/src/spaces/mention-watch.ts:23-24](), [apps/x/packages/core/src/spaces/mention-watch.ts:28-29](), [apps/x/packages/core/src/spaces/mention-watch.ts:97-97]()

### Notification Preferences and Scheduler (`@x/core/dist/spaces/notify-prefs.js`, `@x/core/dist/spaces/scheduler.js`)

The `notify-prefs.js` module [apps/x/packages/core/src/spaces/notify-prefs.ts:1-1]() manages user-defined notification settings for Spaces. This includes:
*   **Notification Levels**: Users can configure notification levels (e.g., "all messages", "mentions only", "nothing") for different spaces.
*   **Do Not Disturb (DND)**: Users can set DND periods to temporarily silence notifications. `getDndUntil()` and `setDndUntil()` manage this state [apps/x/packages/core/src/spaces/notify-prefs.ts:1-1]().

The `scheduler.js` module [apps/x/packages/core/src/spaces/scheduler.ts:1-1]() provides functionality for scheduling and managing tasks related to Spaces, such as reminders or automated actions. It allows listing, scheduling, and canceling scheduled items [apps/x/packages/core/src/spaces/scheduler.ts:1-1]().

These preferences and scheduled items are exposed to the renderer via IPC handlers like `spaces:getNotifyPrefs`, `spaces:setNotifyPref`, `spaces:schedule`, `spaces:listScheduled`, `spaces:cancelScheduled`, `spaces:getDnd`, and `spaces:setDnd` [apps/x/apps/main/src/spaces/ipc.ts:63-69]().

## Main-Process Spaces IPC Surface (`apps/x/apps/main/src/spaces/ipc.ts`)

The `spaces/ipc.ts` file [apps/x/apps/main/src/spaces/ipc.ts:1-1]() defines the IPC handlers for all Spaces-related communication between the renderer and main processes. This module acts as a bridge, exposing `@x/core` functionalities to the renderer.

The `spacesIpcHandlers` object [apps/x/apps/main/src/spaces/ipc.ts:111-111]() contains a comprehensive set of handlers for various Spaces operations, including:
*   **Organization Management**: `spaces:listOrgs`, `spaces:addOrg`, `spaces:signInOrg`, `spaces:createOrg`, `spaces:removeOrg` [apps/x/apps/main/src/spaces/ipc.ts:22-30]().
*   **Space Management**: `spaces:listSpaces`, `spaces:createSpace`, `spaces:listMembers`, `spaces:createInvite`, `spaces:resolveInvite`, `spaces:acceptInvite` [apps/x/apps/main/src/spaces/ipc.ts:31-36]().
*   **Asset Management**: `spaces:listAssets`, `spaces:moveAsset`, `spaces:deleteAsset`, `spaces:restoreAsset`, `spaces:uploadBlob`, `spaces:saveBlob`, `spaces:saveImageUrl`, `spaces:readAsset`, `spaces:proposeChange`, `spaces:assetHistory`, `spaces:diff` [apps/x/apps/main/src/spaces/ipc.ts:37-48]().
*   **Messaging and Topics**: `spaces:listTopics`, `spaces:search`, `spaces:listStream`, `spaces:listThread`, `spaces:postMessage`, `spaces:createTopic`, `spaces:manageTopic`, `spaces:reactToMessage`, `spaces:deleteMessage`, `spaces:editMessage`, `spaces:votePoll`, `spaces:endPoll` [apps/x/apps/main/src/spaces/ipc.ts:49-60]().
*   **Notifications and Scheduling**: `spaces:getNotifyPrefs`, `spaces:setNotifyPref`, `spaces:schedule`, `spaces:listScheduled`, `spaces:cancelScheduled`, `spaces:getDnd`, `spaces:setDnd` [apps/x/apps/main/src/spaces/ipc.ts:63-69]().
*   **Live Subscriptions**: `spaces:subscribeSpace`, `spaces:unsubscribeSpace`, `spaces:presence`, `spaces:whiteboard`, `spaces:bounceLive` [apps/x/apps/main/src/spaces/ipc.ts:70-74]().
*   **Link Previews**: `spaces:linkPreview` [apps/x/apps/main/src/spaces/ipc.ts:44-44]().

These handlers delegate calls to the appropriate `@x/core` modules, ensuring that all Spaces operations are mediated through the main process for security and resource management.

## Link Previews (`apps/x/apps/main/src/spaces/ipc.ts`)

The `spaces:linkPreview` IPC handler [apps/x/apps/main/src/spaces/ipc.ts:44-44]() is responsible for fetching metadata and generating previews for URLs shared within Spaces. This functionality enhances the user experience by providing context for shared links. The actual fetching logic is encapsulated in `fetchLinkPreview()` [apps/x/apps/main/src/spaces/ipc.ts:13-13]().

Sources: [apps/x/apps/main/src/spaces/ipc.ts:1-1](), [apps/x/apps/main/src/spaces/ipc.ts:13-13](), [apps/x/apps/main/src/spaces/ipc.ts:22-74](), [apps/x/apps/main/src/spaces/ipc.ts:111-111]()

---

# Page: Harbor Server

# Harbor Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/harbor/.dockerignore](apps/harbor/.dockerignore)
- [apps/harbor/CONTRACT.md](apps/harbor/CONTRACT.md)
- [apps/harbor/Dockerfile](apps/harbor/Dockerfile)
- [apps/harbor/package.json](apps/harbor/package.json)
- [apps/harbor/packages/protocol/src/api.ts](apps/harbor/packages/protocol/src/api.ts)
- [apps/harbor/packages/protocol/src/blob.ts](apps/harbor/packages/protocol/src/blob.ts)
- [apps/harbor/packages/protocol/src/mcp.ts](apps/harbor/packages/protocol/src/mcp.ts)
- [apps/harbor/packages/server/src/directory.ts](apps/harbor/packages/server/src/directory.ts)
- [apps/harbor/packages/server/src/http.ts](apps/harbor/packages/server/src/http.ts)
- [apps/harbor/packages/server/src/index.ts](apps/harbor/packages/server/src/index.ts)
- [apps/harbor/packages/server/src/main.ts](apps/harbor/packages/server/src/main.ts)
- [apps/harbor/packages/server/src/mcp.ts](apps/harbor/packages/server/src/mcp.ts)
- [apps/harbor/packages/server/src/memory-store.ts](apps/harbor/packages/server/src/memory-store.ts)
- [apps/harbor/packages/server/src/migrations.ts](apps/harbor/packages/server/src/migrations.ts)
- [apps/harbor/packages/server/src/mime.ts](apps/harbor/packages/server/src/mime.ts)
- [apps/harbor/packages/server/src/pg-store.ts](apps/harbor/packages/server/src/pg-store.ts)
- [apps/harbor/packages/server/src/service.ts](apps/harbor/packages/server/src/service.ts)
- [apps/harbor/packages/server/src/store.ts](apps/harbor/packages/server/src/store.ts)
- [apps/harbor/packages/server/test/api.test.ts](apps/harbor/packages/server/test/api.test.ts)
- [apps/harbor/packages/server/test/auth-oidc.test.ts](apps/harbor/packages/server/test/auth-oidc.test.ts)
- [apps/harbor/packages/server/test/blobs-api.test.ts](apps/harbor/packages/server/test/blobs-api.test.ts)
- [apps/harbor/packages/server/test/helpers.ts](apps/harbor/packages/server/test/helpers.ts)
- [apps/harbor/packages/server/test/mcp.test.ts](apps/harbor/packages/server/test/mcp.test.ts)
- [apps/harbor/packages/server/test/pg-store.test.ts](apps/harbor/packages/server/test/pg-store.test.ts)
- [apps/x/packages/core/src/spaces/client.ts](apps/x/packages/core/src/spaces/client.ts)

</details>



The Harbor server (`apps/harbor`) is the backend service for Rowboat's collaborative Spaces feature. It implements the Spaces Protocol, a wire-level contract defined in `@rowboat/spaces-protocol` [apps/harbor/CONTRACT.md:1-3](). Harbor provides the core logic for managing spaces, assets, messages, and memberships, exposing its functionality through HTTP, WebSocket, and MCP (Agent Client Protocol) interfaces. It supports both in-memory and PostgreSQL data storage, includes a robust migration system, a three-way merge engine for content, and flexible authentication drivers.

## Spaces Protocol Contract

The Spaces Protocol (`@rowboat/spaces-protocol`) defines the wire-level contract between the Harbor server and its clients, including the Rowboat desktop application, MCP agents, and stub servers [apps/harbor/CONTRACT.md:1-3](). This contract is deliberately unstable (v0) to allow for rapid iteration during dogfooding, with all changes requiring updates to the protocol package's schemas and fixtures [apps/harbor/CONTRACT.md:5-6]().

The protocol defines various data structures and API routes using Zod schemas [apps/harbor/packages/protocol/src/api.ts:1-23](). These schemas are used for both request and response validation, ensuring structural consistency between client and server [apps/harbor/CONTRACT.md:94-95]().

Sources:
- [apps/harbor/CONTRACT.md:1-6]()
- [apps/harbor/CONTRACT.md:94-95]()
- [apps/harbor/packages/protocol/src/api.ts:1-23]()

## Service Core (`HarborService`)

The `HarborService` class [apps/harbor/packages/server/src/service.ts:106]() is the single implementation of the Spaces Protocol's business logic. All external interfaces (HTTP, WebSocket, MCP) are thin projections over this core service, ensuring no privileged paths exist [apps/harbor/CONTRACT.md:19-23](), [apps/harbor/packages/server/src/service.ts:56-57]().

Key responsibilities of `HarborService` include:
*   **Space and Membership Management**: Creating spaces, listing spaces for a member, managing memberships, and handling invites [apps/harbor/packages/server/src/service.ts:154-187]().
*   **Asset Management**: Reading, proposing changes to, moving, deleting, and restoring assets. This includes handling versioning and conflicts [apps/harbor/packages/server/src/service.ts:200-500]().
*   **Messaging and Topics**: Posting messages, managing topics, handling reactions, and polls [apps/harbor/packages/server/src/service.ts:502-900]().
*   **Event Stream**: Appending and publishing durable events to the space's event log [apps/harbor/packages/server/src/service.ts:147-150]().
*   **Search**: Providing search capabilities across messages and assets [apps/harbor/packages/server/src/service.ts:1000-1040]().
*   **Blob Management**: Interacting with the `BlobStore` for binary assets [apps/harbor/packages/server/src/service.ts:118]().

The service uses a `Store` interface [apps/harbor/packages/server/src/store.ts:114]() to abstract data persistence, allowing for different storage backends. It also uses a `SpaceHub` [apps/harbor/packages/server/src/hub.js]() for real-time event publishing.

### `HarborService` Data Flow
```mermaid
graph TD
    Client["Client (Rowboat App, MCP Agent)"] --> HTTP["HTTP Interface (http.ts)"]
    Client --> WS["WebSocket Interface (ws.ts)"]
    Client --> MCP["MCP Interface (mcp.ts)"]

    HTTP --> HarborService["HarborService (service.ts)"]
    WS --> HarborService
    MCP --> HarborService

    HarborService --> Store["Store Interface (store.ts)"]
    HarborService --> SpaceHub["SpaceHub (hub.ts)"]
    HarborService --> BlobStore["BlobStore Interface (blobs.ts)"]
    HarborService --> MergeEngine["Merge Engine (merge.ts)"]

    Store --> MemoryStore["MemoryStore (memory-store.ts)"]
    Store --> PgStore["PgStore (pg-store.ts)"]

    BlobStore --> DiskBlobStore["DiskBlobStore (blobs-disk.ts)"]
    BlobStore --> S3BlobStore["S3BlobStore (blobs-s3.ts)"]

    SpaceHub --> WebSocketClients["WebSocket Clients"]

    subgraph Persistence
        MemoryStore --> "In-memory Data"
        PgStore --> PostgresDB["Postgres Database"]
        DiskBlobStore --> "Local Disk"
        S3BlobStore --> "S3-compatible Storage"
    end
```
Title: Harbor Server Core Data Flow
Sources:
- [apps/harbor/CONTRACT.md:19-23]()
- [apps/harbor/packages/server/src/service.ts:56-57]()
- [apps/harbor/packages/server/src/service.ts:106]()
- [apps/harbor/packages/server/src/service.ts:118]()
- [apps/harbor/packages/server/src/service.ts:147-150]()
- [apps/harbor/packages/server/src/service.ts:154-187]()
- [apps/harbor/packages/server/src/service.ts:200-500]()
- [apps/harbor/packages/server/src/service.ts:502-900]()
- [apps/harbor/packages/server/src/service.ts:1000-1040]()
- [apps/harbor/packages/server/src/store.ts:114]()
- [apps/harbor/packages/server/src/hub.js]()

## Doors: HTTP, WebSocket, and MCP

Harbor exposes its `HarborService` through three distinct "doors":
1.  **HTTP API (`http.ts`)**: This is the primary render face, implementing all routes defined in the Spaces Protocol's `api.ts` [apps/harbor/CONTRACT.md:19-20](), [apps/harbor/packages/server/src/http.ts:10-14](). It uses the Hono framework [apps/harbor/packages/server/src/http.ts:1]() for routing and handles request/response validation against the Zod schemas [apps/harbor/packages/server/src/http.ts:21-26](), [apps/harbor/packages/server/src/http.ts:41-45]().
2.  **WebSocket (`ws.ts`)**: Provides a live stream of events, allowing clients to subscribe to real-time updates [apps/harbor/CONTRACT.md:20]().
3.  **MCP (`mcp.ts`)**: Implements the six MCP tools over streamable HTTP, enabling agents to interact with Harbor [apps/harbor/CONTRACT.md:21]().

All these doors project onto the single `HarborService` instance, ensuring consistent behavior and no privileged access paths [apps/harbor/CONTRACT.md:22-23]().

Sources:
- [apps/harbor/CONTRACT.md:19-23]()
- [apps/harbor/packages/server/src/http.ts:1]()
- [apps/harbor/packages/server/src/http.ts:10-14]()
- [apps/harbor/packages/server/src/http.ts:21-26]()
- [apps/harbor/packages/server/src/http.ts:41-45]()

## Data Stores: Postgres and Memory

Harbor supports two primary data storage implementations:
*   **`MemoryStore` (`memory-store.ts`)**: An in-memory reference implementation used for development and testing. It provides a clean slate on restart [apps/harbor/CONTRACT.md:14-16](), [apps/harbor/packages/server/src/memory-store.ts:42]().
*   **`PgStore` (`pg-store.ts`)**: The production-grade PostgreSQL driver. It stores mergeable text inline (up to 1MB) within log rows, with binary versions referencing content-addressed blobs in a separate `BlobStore` [apps/harbor/CONTRACT.md:80-82](), [apps/harbor/packages/server/src/pg-store.ts:28-31](). `PgStore` uses `AsyncLocalStorage` [apps/harbor/packages/server/src/pg-store.ts:199]() to manage transactions and advisory locks for atomicity [apps/harbor/packages/server/src/pg-store.ts:33-34]().

Both `MemoryStore` and `PgStore` implement the `Store` interface [apps/harbor/packages/server/src/store.ts:114](), which defines the data-access boundary for `HarborService` [apps/harbor/packages/server/src/store.ts:14-16]().

### `Store` Interface and Implementations
```mermaid
classDiagram
    direction LR
    class Store {
        +getMember(id: string)
        +putMember(member: Member)
        +getMemberByIdentity(iss: string, sub: string)
        +putIdentity(iss: string, sub: string, memberId: string)
        +putSpace(space: Space)
        +getSpace(id: string)
        +listSpacesFor(memberId: string)
        +getMembership(spaceId: string, memberId: string)
        +listMemberships(spaceId: string)
        +putMembership(membership: Membership)
        +deleteMembership(spaceId: string, memberId: string)
        +listAssets(spaceId: string, includeDeleted: boolean)
        +getLiveAssetByPath(spaceId: string, path: string)
        +getLatestDeletedByPath(spaceId: string, path: string)
        +getAssetById(spaceId: string, assetId: string)
        +createAsset(spaceId: string, record: AssetRecord)
        +getAssetVersion(spaceId: string, assetId: string, version: number)
        +putAssetVersion(spaceId: string, assetId: string, version: number, data: AssetVersionData, updatedAt: string)
        +setAssetPath(spaceId: string, assetId: string, path: string, updatedAt: string)
        +setAssetState(spaceId: string, assetId: string, state: 'live' | 'deleted', updatedAt: string)
        +putRedirect(spaceId: string, path: string, assetId: string, movedAt: string)
        +getRedirect(spaceId: string, path: string)
        +deleteRedirect(spaceId: string, path: string)
        +putSpaceBlob(blob: StoredSpaceBlob)
        +getSpaceBlob(spaceId: string, hash: string)
        +appendChangeSet(changeSet: ChangeSet, assetId: string)
        +getChangeSet(spaceId: string, id: string)
        +listChangeSets(spaceId: string, opts: object)
        +getTopic(spaceId: string, topicId: string)
        +listTopics(spaceId: string, includeArchived: boolean)
        +putTopic(topic: Topic)
        +deleteTopic(spaceId: string, topicId: string)
        +getMessage(spaceId: string, messageId: string)
        +listMessages(spaceId: string, opts: object)
        +putMessage(message: Message)
        +deleteMessage(spaceId: string, messageId: string)
        +editMessage(spaceId: string, messageId: string, body: string, editedAt: string)
        +putReaction(reaction: StoredReaction)
        +deleteReaction(spaceId: string, messageId: string, emoji: string, memberId: string)
        +listReactions(spaceId: string, messageId: string)
        +putPollVote(vote: StoredPollVote)
        +deletePollVote(spaceId: string, messageId: string, answerId: number, memberId: string)
        +listPollVotes(spaceId: string, messageId: string)
        +getInvite(token: string)
        +putInvite(invite: StoredInvite)
        +deleteInvite(token: string)
        +head(spaceId: string)
        +appendEvent(spaceId: string, event: StoredEvent)
        +listEvents(spaceId: string, opts: object)
        +withSpaceLock<T>(spaceId: string, fn: () => Promise<T>): Promise<T>
        +searchMessages(spaceId: string, query: SearchQuery): Promise<MessageSearchRow[]>
        +searchAssets(spaceId: string, query: SearchQuery): Promise<AssetSearchRow[]>
    }

    class MemoryStore {
        -members: Map
        -identities: Map
        -spaces: Map
        -invites: Map
    }

    class PgStore {
        -db: SqlDb
        -orgId: string
        -als: AsyncLocalStorage
    }

    Store <|.. MemoryStore
    Store <|.. PgStore
```
Title: Store Interface and Implementations
Sources:
- [apps/harbor/CONTRACT.md:14-16]()
- [apps/harbor/CONTRACT.md:80-82]()
- [apps/harbor/packages/server/src/memory-store.ts:42]()
- [apps/harbor/packages/server/src/pg-store.ts:28-31]()
- [apps/harbor/packages/server/src/pg-store.ts:33-34]()
- [apps/harbor/packages/server/src/pg-store.ts:199]()
- [apps/harbor/packages/server/src/store.ts:14-16]()
- [apps/harbor/packages/server/src/store.ts:114]()

## Migrations

Harbor uses an in-code, append-only migration system defined in `migrations.ts` [apps/harbor/CONTRACT.md:50-51](). Each migration is an ordered list of SQL statements, recorded in a `schema_migrations` ledger. This system ensures that concurrently booting nodes can apply migrations safely using transaction-scoped advisory locks [apps/harbor/packages/server/src/migrations.ts:3-7](). Migration `001-init` [apps/harbor/packages/server/src/migrations.ts:21-109]() bootstraps the initial schema, and subsequent migrations append new schema changes or data backfills.

Sources:
- [apps/harbor/CONTRACT.md:50-51]()
- [apps/harbor/packages/server/src/migrations.ts:3-7]()
- [apps/harbor/packages/server/src/migrations.ts:21-109]()

## Merge Engine

The `merge.ts` module contains a line-level three-way merge engine [apps/harbor/CONTRACT.md:24-26](). This engine is critical for handling concurrent modifications to assets within Spaces, resolving conflicts and ensuring data consistency. It is rigorously tested with six golden fixtures to ensure conformance [apps/harbor/CONTRACT.md:25-26]().

Sources:
- [apps/harbor/CONTRACT.md:24-26]()

## Authentication Drivers

Harbor's authentication is designed with a driver boundary (`auth.ts`), separating authentication logic from the core service [apps/harbor/CONTRACT.md:27](). It defines an `authenticate(token) → identity (iss, sub)` flow and a `resolveMember(identity) → member` lookup [apps/harbor/CONTRACT.md:27-28]().

Two primary drivers are implemented:
*   **`DevAuthDriver` (`auth.ts`)**: Used for local development and testing. It accepts bearer tokens prefixed with `dev-<memberId>`, creating members on first sight [apps/harbor/CONTRACT.md:28-29]().
*   **`OidcAuthDriver` (`auth-oidc.ts`)**: Implements OpenID Connect (OIDC) authentication. It validates JWTs using a pinned issuer and RFC 8414 discovery, and performs an `(iss, sub) → member` lookup without auto-creating members [apps/harbor/CONTRACT.md:29-32](). This driver also supports RFC 9728 protected-resource metadata [apps/harbor/CONTRACT.md:33-35]().

The invite-binding ceremony (`service.bindInvite`) is the only route where an authenticated user might not yet be a member. It binds an identity to a member, seeds display names from IdP claims, and applies org-level policies like email domain restrictions [apps/harbor/CONTRACT.md:39-45]().

Sources:
- [apps/harbor/CONTRACT.md:27-35]()
- [apps/harbor/CONTRACT.md:39-45]()

## Blobs

Harbor includes a content-addressed blob store primitive (`blobs.ts`) for binary and large assets [apps/harbor/CONTRACT.md:84-85](). Blobs are addressed by their SHA256 hash and support a four-method interface. Two drivers are provided:
*   **`DiskBlobStore` (`blobs-disk.ts`)**: Stores blobs on the local filesystem, suitable for self-hosting and development [apps/harbor/CONTRACT.md:86-87]().
*   **`S3BlobStore` (`blobs-s3.ts`)**: Integrates with S3-compatible storage services (e.g., MinIO, R2, B2) using the AWS SDK [apps/harbor/CONTRACT.md:87-89]().

The blob store is built ahead of the feature that will wire it to upload endpoints, ensuring the underlying storage mechanism is robust [apps/harbor/CONTRACT.md:90-93]().

Sources:
- [apps/harbor/CONTRACT.md:84-93]()

## Deployment and Docker

Harbor is designed for multi-org deployment. The `startHarborDeployment` function [apps/harbor/CONTRACT.md:56]() allows a single process to serve multiple organizations over one PostgreSQL instance. Organizations are resolved based on the `Host` header (or `X-Forwarded-Host`), and each organization gets a cached, per-org runtime (service, faces, issuer, policy) [apps/harbor/CONTRACT.md:56-59]().

The `Dockerfile` [apps/harbor/Dockerfile]() defines how to build and run the Harbor server in a containerized environment.

Sources:
- [apps/harbor/CONTRACT.md:56-59]()
- [apps/harbor/Dockerfile]()

---

# Page: Integrations

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/renderer/src/components/connectors-popover.tsx](apps/x/apps/renderer/src/components/connectors-popover.tsx)
- [apps/x/apps/renderer/src/components/google-client-id-modal.tsx](apps/x/apps/renderer/src/components/google-client-id-modal.tsx)
- [apps/x/apps/renderer/src/hooks/useOAuth.ts](apps/x/apps/renderer/src/hooks/useOAuth.ts)
- [apps/x/packages/core/src/auth/providers.ts](apps/x/packages/core/src/auth/providers.ts)
- [apps/x/packages/core/src/knowledge/fireflies-client-factory.ts](apps/x/packages/core/src/knowledge/fireflies-client-factory.ts)
- [apps/x/packages/core/src/knowledge/google-client-factory.ts](apps/x/packages/core/src/knowledge/google-client-factory.ts)

</details>



This page provides a high-level overview of how Rowboat integrates with external services, protocols, and third-party platforms. Rowboat uses a modular architecture to support diverse data sources and toolkits across its Desktop, Web, and CLI applications.

For detailed configuration and deep dives into specific integration types, refer to the child pages:
- [OAuth and Connected Accounts](#7.1) — OAuth providers and PKCE flow, token storage/refresh, Google client factory and custom client IDs, Fireflies client, deeplink callbacks, connected-accounts settings, and google-setup guide.
- [MCP and Composio](#7.2) — MCP server configuration and tool discovery, mcp.json, the Composio client and toolkits, and tool-connection UI.
- [Messaging Channels and Mobile](#7.3) — Channels service and bridge, WhatsApp/Telegram transports, mobile channel settings, the standalone Rowboat server (RPC channels, pairing, ws hub, encryption) and the Expo mobile client.
- [Built-in Browser](#7.4) — Isolated browser view in the main process, browser IPC and control schema, tab rail, extensions, and the Chrome extension capture server.

## Integration Architecture

The following diagram bridges high-level service concepts to the specific code entities responsible for managing them, specifically highlighting the factory patterns and handler logic used in the Desktop and Core packages.

### Logic Flow: Natural Language to Code Entity

```mermaid
graph TD
    subgraph "External_Protocols"
        ["Google_Workspace"]
        ["Fireflies_ai"]
        ["Microsoft_Graph"]
        ["Model_Context_Protocol"]
        ["Composio_Platform"]
    end

    subgraph "Core_Integration_Logic"
        ["sync_gmail.ts"]
        ["sync_calendar.ts"]
        ["GoogleClientFactory"]
        ["FirefliesClientFactory"]
        ["FSOAuthRepo"]
        ["composioClient"]
    end

    subgraph "Desktop_Application_Main"
        ["oauth-handler.ts"]
        ["composio-handler.ts"]
        ["auth-server.ts"]
    end

    subgraph "Desktop_UI_Renderer"
        ["ConnectorsPopover"]
        ["useOAuth"]
        ["useConnectors"]
        ["GoogleClientIdModal"]
    end

    ["Google_Workspace"] --> ["sync_gmail.ts"]
    ["Fireflies_ai"] --> ["FirefliesClientFactory"]
    ["sync_gmail.ts"] --> ["GoogleClientFactory"]
    
    ["GoogleClientFactory"] --> ["FSOAuthRepo"]
    ["FirefliesClientFactory"] --> ["FSOAuthRepo"]
    
    ["ConnectorsPopover"] --> ["useConnectors"]
    ["ConnectorsPopover"] --> ["GoogleClientIdModal"]
    ["GoogleClientIdModal"] --> ["useOAuth"]
    ["useOAuth"] -- "ipc:oauth:connect" --> ["oauth-handler.ts"]
    ["oauth-handler.ts"] --> ["auth-server.ts"]
    ["composio-handler.ts"] --> ["composioClient"]
```
Sources: [apps/x/packages/core/src/knowledge/google-client-factory.ts:37-53](), [apps/x/packages/core/src/knowledge/fireflies-client-factory.ts:17-27](), [apps/x/apps/renderer/src/hooks/useOAuth.ts:58-75](), [apps/x/apps/renderer/src/components/connectors-popover.tsx:151-162]()

## Core Integration Types

### 1. Knowledge Sync Services
Rowboat Desktop synchronizes data from personal productivity tools into a local knowledge graph. These services utilize specialized client factories to manage token lifecycles and API authentication.

| Service | Client Factory | Primary Purpose |
|---------|----------------|-----------------|
| **Gmail** | `GoogleClientFactory` | Syncs email threads via Google SDK. Supports `byok` and `rowboat` modes. [apps/x/packages/core/src/knowledge/google-client-factory.ts:22-22]() |
| **Calendar** | `GoogleClientFactory` | Syncs events and attached Google Docs. [apps/x/packages/core/src/knowledge/google-client-factory.ts:77-92]() |
| **Fireflies** | `FirefliesClientFactory` | Fetches meeting transcripts via an MCP client. [apps/x/packages/core/src/knowledge/fireflies-client-factory.ts:17-27]() |
| **Microsoft** | `FSOAuthRepo` | Handles Entra ID / Graph API scopes for Mail and Calendars. [apps/x/packages/core/src/auth/providers.ts:107-136]() |

Sources: [apps/x/packages/core/src/knowledge/google-client-factory.ts:22-22](), [apps/x/packages/core/src/knowledge/fireflies-client-factory.ts:17-27](), [apps/x/packages/core/src/auth/providers.ts:107-136]()

### 2. Model Context Protocol (MCP)
MCP allows Rowboat to connect to standardized tool servers. The `FirefliesClientFactory` specifically implements an MCP `Client` using `StreamableHTTPClientTransport` to communicate with the Fireflies MCP endpoint.

- **Endpoint:** `https://api.fireflies.ai/mcp` [apps/x/packages/core/src/knowledge/fireflies-client-factory.ts:11-11]()
- **Transport:** Uses `StreamableHTTPClientTransport` for server communication. [apps/x/packages/core/src/knowledge/fireflies-client-factory.ts:2-2]()

For details, see [MCP and Composio](#7.2).

### 3. Composio Toolkits
Composio acts as a bridge to hundreds of third-party apps like Slack and GitHub. 
- **API Management:** In the Desktop application, users set API keys which are stored in `composio.json`.
- **Managed Auth:** Rowboat can use `use_composio_managed_auth` to simplify toolkit connections.
- **UI Integration:** The `ConnectorsPopover` provides a centralized interface for connecting both standard OAuth providers and Composio-backed tools. [apps/x/apps/renderer/src/components/connectors-popover.tsx:180-196]()

For details, see [MCP and Composio](#7.2).

### 4. OAuth and Security
Rowboat implements a robust OAuth 2.0 flow using `oauth-handler.ts` in the Electron main process, supporting both "Bring Your Own Key" (BYOK) and managed modes.
- **Provider Discovery:** Configuration in `providers.ts` supports `issuer` discovery (OpenID Connect) and `static` endpoints (e.g., Microsoft). [apps/x/packages/core/src/auth/providers.ts:7-18]()
- **Client Registration:** Supports Static Client IDs (Google, Microsoft) and Dynamic Client Registration (DCR) (Fireflies, Rowboat). [apps/x/packages/core/src/auth/providers.ts:23-33]()
- **Persistence:** Connections and tokens are stored in `oauth.json` via the `FSOAuthRepo`.

For details, see [OAuth and Connected Accounts](#7.1).

## Code Entity Relationship: Connection Lifecycle

This diagram shows how a user's request to connect a service flows from the UI through IPC to the authentication logic and storage.

```mermaid
graph LR
    subgraph "Renderer_Process"
        ["ConnectorsPopover"]
        ["useOAuth"]
    end

    subgraph "Main_Process"
        ["oauth-handler.ts"]
        ["auth-server.ts"]
        ["composio-handler.ts"]
    end

    subgraph "Core_Library"
        ["providers.ts"]
        ["FSOAuthRepo"]
        ["composioClient"]
    end

    ["ConnectorsPopover"] -- "connect(provider)" --> ["useOAuth"]
    ["useOAuth"] -- "ipc:oauth:connect" --> ["oauth-handler.ts"]
    ["oauth-handler.ts"] -- "getProviderConfig" --> ["providers.ts"]
    ["oauth-handler.ts"] -- "createAuthServer" --> ["auth-server.ts"]
    ["oauth-handler.ts"] -- "upsert" --> ["FSOAuthRepo"]
    ["ConnectorsPopover"] -- "setApiKey" --> ["composio-handler.ts"]
    ["composio-handler.ts"] -- "saveConfig" --> ["composioClient"]
```
Sources: [apps/x/apps/renderer/src/hooks/useOAuth.ts:58-75](), [apps/x/packages/core/src/auth/providers.ts:62-106]()

## Configuration and Providers

The system supports a variety of predefined OAuth providers. The configuration for these is centralized in `providers.ts`.

| Provider | Discovery Mode | Client Mode | Default Scopes |
|----------|----------------|-------------|----------------|
| `google` | `issuer` | `static` | Gmail Modify, Calendar Events, Drive File [apps/x/packages/core/src/auth/providers.ts:77-93]() |
| `fireflies-ai` | `issuer` | `dcr` | Profile, Email [apps/x/packages/core/src/auth/providers.ts:94-106]() |
| `microsoft` | `static` | `static` | Graph: User.Read, Mail.ReadWrite, Calendars.Read [apps/x/packages/core/src/auth/providers.ts:107-136]() |
| `rowboat` | `issuer` | `dcr` | OpenID, Email, Profile [apps/x/packages/core/src/auth/providers.ts:63-76]() |

Sources: [apps/x/packages/core/src/auth/providers.ts:62-137]()

---

# Page: OAuth and Connected Accounts

# OAuth and Connected Accounts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/main/src/deeplink.ts](apps/x/apps/main/src/deeplink.ts)
- [apps/x/apps/renderer/src/components/connectors-popover.tsx](apps/x/apps/renderer/src/components/connectors-popover.tsx)
- [apps/x/apps/renderer/src/components/docx-file-viewer.tsx](apps/x/apps/renderer/src/components/docx-file-viewer.tsx)
- [apps/x/apps/renderer/src/components/google-client-id-modal.tsx](apps/x/apps/renderer/src/components/google-client-id-modal.tsx)
- [apps/x/apps/renderer/src/components/google-doc-picker-dialog.tsx](apps/x/apps/renderer/src/components/google-doc-picker-dialog.tsx)
- [apps/x/apps/renderer/src/components/settings/connected-accounts-settings.tsx](apps/x/apps/renderer/src/components/settings/connected-accounts-settings.tsx)
- [apps/x/apps/renderer/src/hooks/useConnectors.ts](apps/x/apps/renderer/src/hooks/useConnectors.ts)
- [apps/x/apps/renderer/src/hooks/useOAuth.ts](apps/x/apps/renderer/src/hooks/useOAuth.ts)
- [apps/x/apps/renderer/src/lib/deepgram-listen-url.ts](apps/x/apps/renderer/src/lib/deepgram-listen-url.ts)
- [apps/x/packages/core/src/auth/google-backend-oauth.ts](apps/x/packages/core/src/auth/google-backend-oauth.ts)
- [apps/x/packages/core/src/auth/oauth-client.ts](apps/x/packages/core/src/auth/oauth-client.ts)
- [apps/x/packages/core/src/auth/providers.ts](apps/x/packages/core/src/auth/providers.ts)
- [apps/x/packages/core/src/auth/repo.ts](apps/x/packages/core/src/auth/repo.ts)
- [apps/x/packages/core/src/auth/tokens.ts](apps/x/packages/core/src/auth/tokens.ts)
- [apps/x/packages/core/src/config/env.ts](apps/x/packages/core/src/config/env.ts)
- [apps/x/packages/core/src/config/rowboat.ts](apps/x/packages/core/src/config/rowboat.ts)
- [apps/x/packages/core/src/knowledge/fireflies-client-factory.ts](apps/x/packages/core/src/knowledge/fireflies-client-factory.ts)
- [apps/x/packages/core/src/knowledge/google-client-factory.test.ts](apps/x/packages/core/src/knowledge/google-client-factory.test.ts)
- [apps/x/packages/core/src/knowledge/google-client-factory.ts](apps/x/packages/core/src/knowledge/google-client-factory.ts)
- [apps/x/packages/core/src/models/gateway.ts](apps/x/packages/core/src/models/gateway.ts)
- [google-setup.md](google-setup.md)

</details>



This page provides a technical deep dive into OAuth 2.0 implementation within the Rowboat desktop application (`apps/x`). It covers the PKCE authorization flow, Dynamic Client Registration (DCR), token management, and provider-specific integrations for Google, Fireflies, and internal Rowboat services.

## OAuth Architecture Overview

Rowboat implements OAuth 2.0 with Proof Key for Code Exchange (PKCE) for native application security. The system supports multiple OAuth providers with varying configuration patterns, coordinated through Electron IPC.

### System Components and Data Flow

The following diagram maps the natural language components to the specific code entities that implement them.

#### OAuth System Mapping
```mermaid
graph TB
    subgraph "Renderer Process (UI Space)"
        Pop["ConnectorsPopover<br/>(connectors-popover.tsx)"]
        Hook["useOAuth hook<br/>(useOAuth.ts)"]
        GModal["GoogleClientIdModal<br/>(google-client-id-modal.tsx)"]
        Settings["ConnectedAccountsSettings<br/>(connected-accounts-settings.tsx)"]
    end
    
    subgraph "Main Process (Controller Space)"
        IPC["IPC Handlers<br/>(apps/main/src/ipc.ts)"]
        Handler["oauth-handler.ts<br/>connectProvider()"]
        Srv["auth-server.ts<br/>tryBindPort()"]
    end
    
    subgraph "Core Package (Logic Space)"
        Client["oauth-client.ts<br/>exchangeCodeForTokens()"]
        Providers["providers.ts<br/>getProviderConfig()"]
        Repo["IOAuthRepo<br/>(auth/repo.ts)"]
        DCR["IClientRegistrationRepo<br/>(auth/client-repo.ts)"]
    end
    
    Pop -->|"calls handleConnect"| Hook
    Settings -->|"calls handleConnect"| Hook
    Hook -->|"invoke 'oauth:connect'"| IPC
    GModal -->|"submits ID/Secret"| Hook
    
    IPC -->|"calls"| Handler
    Handler -->|"reads"| Providers
    Handler -->|"starts"| Srv
    Handler -->|"executes"| Client
    
    Client -->|"persists tokens"| Repo
    Handler -->|"persists DCR"| DCR
    
    Srv -->|"redirects to"| Handler
```
Sources: [apps/x/apps/main/src/oauth-handler.ts:1-21](), [apps/x/packages/core/src/auth/oauth-client.ts:1-33](), [apps/x/apps/renderer/src/hooks/useOAuth.ts:9-105](), [apps/x/apps/renderer/src/components/connectors-popover.tsx:42-114](), [apps/x/apps/renderer/src/components/settings/connected-accounts-settings.tsx:36-107]()

---

## Provider Configuration System

Providers are defined declaratively in the core package, specifying discovery modes, client types, and required scopes.

### Provider Definitions
The `providerConfigs` object in `providers.ts` defines the behavior for each service:

| Provider | Discovery Mode | Client Mode | Key Scopes |
| :--- | :--- | :--- | :--- |
| **Rowboat** | `issuer` | `dcr` | `openid`, `email`, `profile` |
| **Google** | `issuer` | `static` | `gmail.modify`, `calendar.events.readonly`, `drive.file` |
| **Fireflies-AI** | `issuer` | `dcr` | `profile`, `email` |
| **Microsoft** | `static` | `static` | `Mail.ReadWrite`, `Calendars.Read`, `offline_access` |

Sources: [apps/x/packages/core/src/auth/providers.ts:62-137]()

### Discovery and Registration Logic
The system supports two primary modes for obtaining authorization server metadata:
1.  **Issuer Discovery:** Fetches metadata from `.well-known/oauth-authorization-server` using the `openid-client` library [apps/x/packages/core/src/auth/oauth-client.ts:38-64]().
2.  **Static Endpoints:** Manually defines authorization and token endpoints for providers like Microsoft that have non-standard discovery documents [apps/x/packages/core/src/auth/providers.ts:114-125]().

The `getProviderConfiguration` function in the main process handles the logic for choosing between static credentials and DCR based on the provider config [apps/x/apps/main/src/oauth-handler.ts:133-187]().

---

## PKCE Authorization Flow

Rowboat uses PKCE (RFC 7636) to secure the flow without requiring a client secret for public clients.

### Sequence of Operations
1.  **Initiation:** `connectProvider` is triggered via IPC. If the provider is Google and no credentials exist, the `GoogleClientIdModal` is shown [apps/x/apps/renderer/src/components/connectors-popover.tsx:151-162]().
2.  **PKCE Generation:** `generatePKCE()` creates a `verifier` and `challenge` [apps/x/packages/core/src/auth/oauth-client.ts:144-148]().
3.  **Local Server:** `tryBindPort()` in `auth-server.ts` starts a short-lived HTTP server on `localhost:8080` (or a range starting there) to capture the callback [apps/x/apps/main/src/auth-server.ts:59-137]().
4.  **Browser Auth:** The system opens the authorization URL in the browser using `shell.openExternal` [apps/x/apps/main/src/oauth-handler.ts:273]().
5.  **Callback Handling:** The local server validates the `state` to prevent CSRF and captures the `code` [apps/x/apps/main/src/auth-server.ts:83-90]().
6.  **Exchange:** `exchangeCodeForTokens()` exchanges the code for tokens using the `verifier` [apps/x/packages/core/src/auth/oauth-client.ts:173-188]().

Sources: [apps/x/apps/main/src/oauth-handler.ts:200-284](), [apps/x/apps/main/src/auth-server.ts:5-157](), [apps/x/packages/core/src/auth/oauth-client.ts:144-188]()

---

## Dynamic Client Registration (DCR)

For providers like Fireflies and Rowboat's internal auth, the app uses DCR (RFC 7591) to provision a unique `client_id` for the local installation.

### DCR Implementation
When a provider is set to `dcr` mode:
1.  The app checks `IClientRegistrationRepo` for an existing registration [apps/x/apps/main/src/oauth-handler.ts:168]().
2.  If missing, it calls `registerClient()`, sending `redirect_uris`, `grant_types`, and `response_types` to the issuer [apps/x/packages/core/src/auth/oauth-client.ts:100-121]().
3.  The resulting `client_id` and registration metadata are persisted [apps/x/packages/core/src/auth/oauth-client.ts:126-132]().

Sources: [apps/x/apps/main/src/oauth-handler.ts:165-182](), [apps/x/packages/core/src/auth/oauth-client.ts:100-139]()

---

## Token Management

Tokens are managed via a repository pattern, with specific logic for background synchronization services.

### Storage and Refresh
The `IOAuthRepo` handles persistence of `OAuthTokens` [apps/x/packages/core/src/auth/repo.ts:1-20]().

**Token Refresh Logic:**
-   **Expiry Check:** `isTokenExpired()` checks the `expires_at` timestamp with a 60-second safety margin [apps/x/packages/core/src/auth/oauth-client.ts:219-228]().
-   **Refresh Flow:** `refreshTokens()` uses the `refresh_token` to obtain a new `access_token` [apps/x/packages/core/src/auth/oauth-client.ts:194-217]().

**Managed Google Refresh:** In `rowboat` mode (signed-in user), the client secret is never stored locally. Refresh requests are routed through the Rowboat backend via `refreshTokensViaBackend` [apps/x/packages/core/src/knowledge/google-backend-oauth.ts:19-20]().

Sources: [apps/x/packages/core/src/auth/oauth-client.ts:194-228](), [apps/x/packages/core/src/knowledge/google-client-factory.ts:21-36](), [apps/x/packages/core/src/knowledge/google-backend-oauth.ts:19-20]()

---

## Provider-Specific Integrations

### Google Client Factory and Custom Client IDs
The `GoogleClientFactory` [apps/x/packages/core/src/knowledge/google-client-factory.ts:44-60]() is responsible for creating and managing `OAuth2Client` instances for Google APIs. It supports two modes:
-   `byok` (Bring Your Own Key): The user provides their own `client_id` and `client_secret` via the `GoogleClientIdModal` [apps/x/apps/renderer/src/components/google-client-id-modal.tsx:25-50](). Token refresh happens locally using `openid-client`.
-   `rowboat`: For signed-in Rowboat users, `client_id` and `client_secret` are not exposed to the desktop app. Token refresh is handled by the Rowboat backend via `refreshTokensViaBackend` [apps/x/packages/core/src/knowledge/google-client-factory.ts:160-161]().

The factory handles caching, token expiry checks, and refreshing tokens proactively to avoid 401 errors [apps/x/packages/core/src/knowledge/google-client-factory.ts:133-149]().

#### Google Setup Mapping
```mermaid
graph LR
    subgraph "User Configuration"
        GCP["Google Cloud Console<br/>(google-setup.md)"]
        UI["GoogleClientIdModal<br/>(google-client-id-modal.tsx)"]
    end
    
    subgraph "Backend Logic"
        Factory["GoogleClientFactory<br/>(google-client-factory.ts)"]
        Repo["IOAuthRepo<br/>(auth/repo.ts)"]
        GAuth["OAuth2Client<br/>(google-auth-library)"]
    end
    
    GCP -->|"Client ID / Secret"| UI
    UI -->|"Saves via IPC"| Repo
    Factory -->|"getClient()"| Repo
    Factory -->|"instantiates"| GAuth
    GAuth -->|"authenticates"| APIs["Gmail / Calendar APIs"]
```
Sources: [google-setup.md:1-144](), [apps/x/packages/core/src/knowledge/google-client-factory.ts:37-142](), [apps/x/apps/renderer/src/components/google-client-id-modal.tsx:25-50]()

### Fireflies Client
The `FirefliesClientFactory` [apps/x/packages/core/src/knowledge/fireflies-client-factory.ts:17-103]() manages the Model Context Protocol (MCP) `Client` for Fireflies integration. It handles OAuth token management, including DCR for obtaining client credentials and refreshing tokens using `oauthClient.refreshTokens` [apps/x/packages/core/src/knowledge/fireflies-client-factory.ts:58-63](). The MCP client uses `StreamableHTTPClientTransport` to communicate with the Fireflies MCP endpoint at `https://api.fireflies.ai/mcp` [apps/x/packages/core/src/knowledge/fireflies-client-factory.ts:11]().

### Deeplink Callbacks
OAuth flows often involve redirecting back to the application after user authorization. Rowboat handles these callbacks using a local HTTP server bound to `localhost:8080` (or another available port) [apps/x/apps/main/src/auth-server.ts:5-157](). The `deeplink.ts` module in the main process is responsible for registering and handling custom URL schemes (e.g., `rowboat://`) to capture these redirects, ensuring the authorization code is passed back to the application for token exchange.

Sources: [apps/x/apps/main/src/deeplink.ts:1-10](), [apps/x/apps/main/src/auth-server.ts:5-157]()

### Connected Accounts Settings
The `ConnectedAccountsSettings` component [apps/x/apps/renderer/src/components/settings/connected-accounts-settings.tsx:31-32]() provides the user interface for managing OAuth connections. It leverages the `useConnectors` hook [apps/x/apps/renderer/src/hooks/useConnectors.ts:67-67]() to display connection status, initiate connections, and handle disconnections for various providers like Google, Fireflies, and Microsoft. This component also renders the `GoogleClientIdModal` when custom Google credentials are required [apps/x/apps/renderer/src/components/settings/connected-accounts-settings.tsx:119-130]().

Sources: [apps/x/apps/renderer/src/components/settings/connected-accounts-settings.tsx:31-32](), [apps/x/apps/renderer/src/hooks/useConnectors.ts:67-67](), [apps/x/apps/renderer/src/components/settings/connected-accounts-settings.tsx:119-130]()

### Google Setup Guide
The `google-setup.md` document [google-setup.md:1-144]() provides a step-by-step guide for users to configure their Google Cloud Project to obtain the necessary OAuth Client ID and Client Secret. This guide is linked directly from the `GoogleClientIdModal` [apps/x/apps/renderer/src/components/google-client-id-modal.tsx:103-110]() to assist users in setting up their own Google credentials for `byok` mode.

Sources: [google-setup.md:1-144](), [apps/x/apps/renderer/src/components/google-client-id-modal.tsx:103-110]()

---

# Page: MCP and Composio

# MCP and Composio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/renderer/src/components/bases-view.tsx](apps/x/apps/renderer/src/components/bases-view.tsx)
- [apps/x/apps/renderer/src/components/frontmatter-properties.tsx](apps/x/apps/renderer/src/components/frontmatter-properties.tsx)
- [apps/x/apps/renderer/src/components/tool-connections-card.tsx](apps/x/apps/renderer/src/components/tool-connections-card.tsx)
- [apps/x/apps/renderer/src/lib/frontmatter.ts](apps/x/apps/renderer/src/lib/frontmatter.ts)
- [apps/x/packages/core/src/composio/client.ts](apps/x/packages/core/src/composio/client.ts)
- [apps/x/packages/core/src/composio/types.ts](apps/x/packages/core/src/composio/types.ts)
- [apps/x/packages/core/src/runtime/tools/domains/agent-analysis.ts](apps/x/packages/core/src/runtime/tools/domains/agent-analysis.ts)
- [apps/x/packages/core/src/runtime/tools/domains/app.ts](apps/x/packages/core/src/runtime/tools/domains/app.ts)
- [apps/x/packages/core/src/runtime/tools/domains/background-tasks.ts](apps/x/packages/core/src/runtime/tools/domains/background-tasks.ts)
- [apps/x/packages/core/src/runtime/tools/domains/browser.ts](apps/x/packages/core/src/runtime/tools/domains/browser.ts)
- [apps/x/packages/core/src/runtime/tools/domains/composio.ts](apps/x/packages/core/src/runtime/tools/domains/composio.ts)
- [apps/x/packages/core/src/runtime/tools/domains/files.ts](apps/x/packages/core/src/runtime/tools/domains/files.ts)
- [apps/x/packages/core/src/runtime/tools/domains/live-note.ts](apps/x/packages/core/src/runtime/tools/domains/live-note.ts)
- [apps/x/packages/core/src/runtime/tools/domains/mcp.ts](apps/x/packages/core/src/runtime/tools/domains/mcp.ts)
- [apps/x/packages/core/src/runtime/tools/domains/memory.ts](apps/x/packages/core/src/runtime/tools/domains/memory.ts)

</details>



This page documents the Model Context Protocol (MCP) integration and the Composio client within Rowboat. It covers MCP server configuration, tool discovery, the `mcp.json` file, the Composio client and toolkits, and the user interface for managing tool connections.

---

## Overview

Rowboat integrates with external tools and services through two primary mechanisms: the Model Context Protocol (MCP) and Composio. Both provide ways for AI agents to discover and execute external capabilities, extending Rowboat's functionality.

### Key Concepts

| Concept | Description |
|---------|-------------|
| **MCP Server** | A standalone process (stdio) or remote service (HTTP/SSE) that exposes tools. |
| **Tool** | A specific capability exposed by an MCP server (e.g., `exa_search`, `elevenlabs_tts`). |
| **Composio Toolkit** | A collection of tools for a specific third-party service (e.g., Gmail, GitHub). |
| **Composio Connected Account** | An authenticated connection to a Composio toolkit, allowing tool execution. |
| **`mcp.json`** | Configuration file for MCP servers in the Rowboat workspace. |
| **`composio.json`** | Configuration file for Composio API key in the Rowboat workspace. |

### Applications with MCP and Composio Support

Rowboat provides a unified way to handle MCP and Composio across its different environments.

| Application | Implementation | Configuration Location |
|-------------|----------------|------------------------|
| **Desktop (Rowboat X)** | `FSMcpConfigRepo` for MCP, `ComposioClient` for Composio | `mcp.json` and `composio.json` in workspace config |

**Sources:** [apps/x/packages/core/src/composio/client.ts:26-26](), [apps/x/packages/core/src/mcp/repo.ts:1-10]()

---

## MCP Server Configuration

MCP servers are defined and stored in the `mcp.json` file within the user's workspace. This file contains `McpServerDefinition` objects [apps/x/packages/core/src/runtime/tools/domains/mcp.ts:9](), which specify how to connect to and interact with an MCP server.

### MCP Tools

Rowboat provides several built-in tools for managing MCP servers and their tools:
- `addMcpServer`: Adds or updates an MCP server definition in `mcp.json`. It includes validation using `McpServerDefinition.safeParse` [apps/x/packages/core/src/runtime/tools/domains/mcp.ts:14-34]().
- `listMcpServers`: Lists all configured MCP servers [apps/x/packages/core/src/runtime/tools/domains/mcp.ts:51-69]().
- `listMcpTools`: Lists all tools available from a specific MCP server [apps/x/packages/core/src/runtime/tools/domains/mcp.ts:71-89]().
- `executeMcpTool`: Executes a tool on a specified MCP server with provided arguments [apps/x/packages/core/src/runtime/tools/domains/mcp.ts:94-119]().

### MCP IPC Interface (Desktop)

The Electron desktop app exposes MCP functionality to the renderer process via specific IPC channels:
- `mcp:listTools`: Fetches tools for a specific server.
- `mcp:executeTool`: Executes a tool with provided arguments.

**Sources:** [apps/x/packages/core/src/runtime/tools/domains/mcp.ts:12-119]()

---

## Composio Client and Toolkits

Composio provides a unified API for interacting with a wide range of third-party services. Rowboat integrates with Composio via the `ComposioClient` [apps/x/packages/core/src/composio/client.ts:1-313]().

### Configuration

The Composio API key can be configured in two ways:
1.  **`composio.json` file**: Stored in `~/.rowboat/config/composio.json` [apps/x/packages/core/src/composio/client.ts:26-26](). The `loadConfig` and `saveConfig` functions manage this file [apps/x/packages/core/src/composio/client.ts:59-80]().
2.  **Environment variable**: `COMPOSIO_API_KEY` [apps/x/packages/core/src/composio/client.ts:87-87]().

The `getApiKey` and `setApiKey` functions provide access to this configuration [apps/x/packages/core/src/composio/client.ts:85-96](). The `isConfigured` function checks if Composio is ready for use [apps/x/packages/core/src/composio/client.ts:102-104]().

### API Communication

The `composioApiCall` function handles all communication with the Composio backend [apps/x/packages/core/src/composio/client.ts:110-184](). It constructs the request URL, adds authentication headers (either a bearer token if signed in to Rowboat, or the Composio API key), and parses the JSON response using Zod schemas [apps/x/packages/core/src/composio/client.ts:110-184]().

### Composio Tools

Rowboat provides built-in tools for interacting with Composio:
- `composio-list-toolkits`: Lists available Composio integrations and their connection status [apps/x/packages/core/src/runtime/tools/domains/composio.ts:13-38]().
- `composio-search-tools`: Searches for Composio tools by natural language query, returning tool slugs, descriptions, and input schemas [apps/x/packages/core/src/runtime/tools/domains/composio.ts:40-80]().
- `composio-execute-tool`: Executes a specific Composio tool using its slug and required arguments [apps/x/packages/core/src/runtime/tools/domains/composio.ts:82-122]().
- `composio-connect-toolkit`: Initiates the OAuth flow to connect a Composio service [apps/x/packages/core/src/runtime/tools/domains/composio.ts:124-128]().

### Composio Data Flow

The following diagram illustrates the data flow for Composio tool execution.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["User: 'Send an email to John'"]
        AgentDecision["Agent: calls composio-search-tools"]
    end

    subgraph "Rowboat Core"
        ComposioSearchTools["composio-search-tools (builtin tool)"]
        ComposioExecuteTool["composio-execute-tool (builtin tool)"]
        ComposioClient["ComposioClient (apps/x/packages/core/src/composio/client.ts)"]
        ComposioConfig["composio.json / ENV"]
        AuthHeaders["getAuthHeaders()"]
        ZodSchemas["ZToolkit, ZSearchResultTool, etc. (apps/x/packages/core/src/composio/types.ts)"]
    end

    subgraph "Composio Backend"
        ComposioAPI["backend.composio.dev/api/v3"]
        ToolkitsEndpoint["/toolkits"]
        ToolsSearchEndpoint["/tools/search"]
        ExecuteActionEndpoint["/actions/execute"]
    end

    UserRequest --> AgentDecision
    AgentDecision -->|query="send email"| ComposioSearchTools
    ComposioSearchTools -->|calls searchComposioTools| ComposioClient
    ComposioClient -->|reads API key| ComposioConfig
    ComposioClient -->|gets auth headers| AuthHeaders
    ComposioClient -->|HTTP GET /tools/search| ComposioAPI
    ComposioAPI -->|JSON response| ComposioClient
    ComposioClient -->|parses with ZSearchResultTool| ZodSchemas
    ComposioClient -->|returns tool list| ComposioSearchTools
    ComposioSearchTools --> AgentDecision

    AgentDecision -->|toolSlug="GMAIL_SEND_EMAIL", args={...}| ComposioExecuteTool
    ComposioExecuteTool -->|calls executeComposioAction| ComposioClient
    ComposioClient -->|HTTP POST /actions/execute| ComposioAPI
    ComposioAPI -->|JSON response| ComposioClient
    ComposioClient -->|parses with ZExecuteActionResponse| ZodSchemas
    ComposioClient -->|returns result| ComposioExecuteTool
    ComposioExecuteTool --> UserRequest
```
Sources: [apps/x/packages/core/src/composio/client.ts:1-313](), [apps/x/packages/core/src/composio/types.ts:1-257](), [apps/x/packages/core/src/runtime/tools/domains/composio.ts:13-128]()

---

## Tool Connection UI

The Rowboat desktop application provides a user interface for managing tool connections, particularly for Composio toolkits.

### `ToolConnectionsCard`

The `ToolConnectionsCard` component [apps/x/apps/renderer/src/components/tool-connections-card.tsx:58-138]() displays a preview of available Composio toolkits and allows users to access the full connections settings.
- It fetches a limited number of `ToolkitPreview` items [apps/x/apps/renderer/src/components/tool-connections-card.tsx:7-7]().
- It uses `window.ipc.invoke('composio:is-configured')` to check if Composio is set up [apps/x/apps/renderer/src/components/tool-connections-card.tsx:66-66]().
- It uses `window.ipc.invoke('composio:list-toolkits')` to retrieve the list of toolkits [apps/x/apps/renderer/src/components/tool-connections-card.tsx:68-68]().
- Toolkit logos are loaded dynamically, and invalid logos are removed from the display [apps/x/apps/renderer/src/components/tool-connections-card.tsx:14-55]().
- Clicking the "Connections" button opens the `SettingsDialog` to the "connections" tab [apps/x/apps/renderer/src/components/tool-connections-card.tsx:131-135]().

### Tool Connection Flow

```mermaid
graph TD
    User["User Interface"]
    ToolConnectionsCard["ToolConnectionsCard (apps/x/apps/renderer/src/components/tool-connections-card.tsx)"]
    SettingsDialog["SettingsDialog"]
    ComposioClientIPC["window.ipc.invoke('composio:...')"]
    ComposioClientCore["ComposioClient (apps/x/packages/core/src/composio/client.ts)"]

    User --> ToolConnectionsCard
    ToolConnectionsCard -->|on mount, loadConnectorLogos()| ComposioClientIPC
    ComposioClientIPC -->|'composio:is-configured'| ComposioClientCore
    ComposioClientIPC -->|'composio:list-toolkits'| ComposioClientCore
    ComposioClientCore -->|returns toolkit data| ComposioClientIPC
    ComposioClientIPC -->|updates state| ToolConnectionsCard
    ToolConnectionsCard -->|click "Connections"| SettingsDialog
    SettingsDialog -->|User manages connections| ComposioClientIPC
```
Sources: [apps/x/apps/renderer/src/components/tool-connections-card.tsx:58-138]()

---

## Available Integrations Reference

| Service | Protocol / Type | Code Entity | Auth Requirement |
|---------|-----------------|-------------|------------------|
| **Fireflies** | MCP (HTTP/SSE) | `FirefliesClientFactory` | OAuth (`fireflies-ai`) |
| **Gmail** | Composio / Library Tool | `ComposioClient` | Composio Connected Account |
| **Google Calendar** | Composio / Library Tool | `ComposioClient` | Composio Connected Account |
| **GitHub** | Composio / Library Tool | `ComposioClient` | Composio Connected Account |
| **Linear** | Composio / Library Tool | `ComposioClient` | Composio Connected Account |
| **Jira** | Composio / Library Tool | `ComposioClient` | Composio Connected Account |
| **Exa** | Custom MCP | `mcp.json` configuration | User-defined API Key |

**Sources:** [apps/x/packages/core/src/composio/client.ts:1-313](), [apps/x/packages/core/src/runtime/tools/domains/composio.ts:13-128](), [apps/x/packages/core/src/runtime/tools/domains/mcp.ts:12-119]()

---

# Page: Messaging Channels and Mobile

# Messaging Channels and Mobile

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/x-tests.yml](.github/workflows/x-tests.yml)
- [apps/x/DEV_SANDBOX.md](apps/x/DEV_SANDBOX.md)
- [apps/x/apps/main/src/node-guard.ts](apps/x/apps/main/src/node-guard.ts)
- [apps/x/apps/renderer/src/components/chat-empty-state.tsx](apps/x/apps/renderer/src/components/chat-empty-state.tsx)
- [apps/x/apps/renderer/src/components/onboarding/provider-icons.tsx](apps/x/apps/renderer/src/components/onboarding/provider-icons.tsx)
- [apps/x/apps/renderer/src/components/settings/mobile-channels-settings.tsx](apps/x/apps/renderer/src/components/settings/mobile-channels-settings.tsx)
- [apps/x/apps/renderer/src/components/ui/dialog.tsx](apps/x/apps/renderer/src/components/ui/dialog.tsx)
- [apps/x/apps/server/src/channels.ts](apps/x/apps/server/src/channels.ts)
- [apps/x/apps/server/src/config.ts](apps/x/apps/server/src/config.ts)
- [apps/x/apps/server/src/core-deps.ts](apps/x/apps/server/src/core-deps.ts)
- [apps/x/package.json](apps/x/package.json)
- [apps/x/packages/core/src/apps/constants.ts](apps/x/packages/core/src/apps/constants.ts)
- [apps/x/packages/core/src/channels/bridge.test.ts](apps/x/packages/core/src/channels/bridge.test.ts)
- [apps/x/packages/core/src/channels/bridge.ts](apps/x/packages/core/src/channels/bridge.ts)
- [apps/x/packages/core/src/channels/repo.ts](apps/x/packages/core/src/channels/repo.ts)
- [apps/x/packages/core/src/channels/service.ts](apps/x/packages/core/src/channels/service.ts)
- [apps/x/packages/core/src/channels/transports/telegram.ts](apps/x/packages/core/src/channels/transports/telegram.ts)
- [apps/x/packages/core/src/channels/transports/whatsapp.ts](apps/x/packages/core/src/channels/transports/whatsapp.ts)
- [apps/x/packages/shared/package.json](apps/x/packages/shared/package.json)
- [apps/x/scripts/dev-sandbox.mjs](apps/x/scripts/dev-sandbox.mjs)

</details>



This page details Rowboat's messaging channel integrations, focusing on WhatsApp and Telegram, and the standalone Rowboat server that enables mobile connectivity. It covers the `ChannelBridge` service, transport implementations, mobile channel settings in the desktop application, and the architecture of the standalone server and its interaction with the Expo mobile client.

## Channels Service and Bridge

The core of Rowboat's messaging channel functionality resides in the `channels` service [apps/x/packages/core/src/channels/service.ts](). This service manages the lifecycle of various messaging transports, such as WhatsApp and Telegram. It reads configuration, runs enabled transports, and broadcasts connection status updates to the renderer process.

The `ChannelBridge` class [apps/x/packages/core/src/channels/bridge.ts]() acts as a transport-agnostic command layer. It parses inbound messages from messaging channels into Rowboat commands (e.g., `list`, `resume`, `new`, `stop`, `status`, `model`) or forwards them to existing chat sessions. The final assistant response from a turn is then sent back through the transport's reply callback. Turns initiated via messaging channels run with `autoPermission` and are visible in the desktop UI like any other session.

### Key Components and Data Flow

*   **`ChannelsService`** [apps/x/packages/core/src/channels/service.ts](): The main lifecycle owner for mobile channels.
    *   `init()`: Initializes the service after sessions are ready.
    *   `applyChannelsConfig()`: Called on every settings save to update transport configurations.
    *   `getChannelsStatus()`: Returns the current status of all configured channels.
    *   `subscribeChannelsStatus()`: Allows the renderer to listen for status updates.
    *   `startWhatsApp()` / `startTelegram()`: Dynamically loads and starts the respective transport if enabled in the configuration.
    *   `stopWhatsApp()` / `stopTelegram()`: Stops and cleans up the transports.
*   **`ChannelBridge`** [apps/x/packages/core/src/channels/bridge.ts](): Handles inbound messages and orchestrates responses.
    *   `handleInbound(senderKey, text, reply)`: The central method for processing incoming messages. It identifies commands or forwards messages to sessions.
    *   `senderState`: A `Map` storing per-sender state, including the active session ID, last listed sessions, last listed models, and pending `ask-human` requests.
    *   `listBridgeModels()`: Provides a list of available models to the bridge, mirroring the desktop model picker.
    *   `REPLY_CHUNK_SIZE` and `MAX_REPLY_CHUNKS`: Constants for chunking long replies to fit messaging platform limits (e.g., Telegram's 4096 character cap).
*   **`ChannelsConfig`** and **`ChannelsStatus`**: Zod schemas defined in `@x/shared/dist/channels.js` for type-safe configuration and status objects.
*   **`WorkDir`**: The base directory for Rowboat's data, used to store WhatsApp authentication data (`WHATSAPP_AUTH_DIR`) and Telegram state (`TELEGRAM_STATE_FILE`) [apps/x/packages/core/src/channels/service.ts:25-26]().

### ChannelBridge Command Handling

The `ChannelBridge` interprets specific keywords as commands:

*   `help` or `?`: Returns a list of available commands [apps/x/packages/core/src/channels/bridge.ts:151-153]().
*   `list` or `chats`: Lists recent chat sessions [apps/x/packages/core/src/channels/bridge.ts:154-156]().
*   `resume N`: Continues chat session `N` from the `list` output [apps/x/packages/core/src/channels/bridge.ts:157-160]().
*   `new [message]`: Starts a new chat session [apps/x/packages/core/src/channels/bridge.ts:177-180]().
*   `model` or `models`: Lists available models [apps/x/packages/core/src/channels/bridge.ts:164-166]().
*   `model [N or name]`: Selects a model by index or name [apps/x/packages/core/src/channels/bridge.ts:167-171]().
*   `status`: Shows the current chat and its activity [apps/x/packages/core/src/channels/bridge.ts:173-175]().
*   `stop`: Cancels the running task [apps/x/packages/core/src/channels/bridge.ts:176-178]().

Any other message is forwarded to the currently active chat session.

```mermaid
graph TD
    subgraph "Rowboat Desktop (Main Process)"
        A[ChannelsService] --> B{ChannelBridge};
        B -- "handleInbound(senderKey, text, reply)" --> C{Command Parser};
        C -- "Command: list, resume, new, model, status, stop" --> D[Internal Command Handlers];
        C -- "Message to current session" --> E[ISessions.sendMessage];
        D -- "Reply text" --> B;
        E -- "TurnStreamEvent" --> F[ITurnEventBus];
        F -- "TurnStreamEvent" --> B;
        B -- "Reply text (chunked)" --> G[Transport.send];
        A -- "ChannelsConfig" --> H[IChannelsConfigRepo];
        H -- "Load/Save Config" --> I[~/.rowboat/config/channels.json];
        A -- "Status Updates" --> J[Renderer Process (IPC)];
        J -- "channels:getConfig, channels:setConfig, channels:getStatus, channels:whatsappLogout" --> A;
        A -- "listModels()" --> K[getModelCatalog()];
    end

    subgraph "Messaging Platforms"
        G -- "Send Message" --> L[WhatsApp/Telegram];
        L -- "Inbound Message" --> M[WhatsAppTransport/TelegramTransport];
        M -- "onInbound(senderKey, chatJid, text)" --> B;
        M -- "onStatus(update)" --> A;
    end

    subgraph "Rowboat Core"
        E -- "Creates/Updates Sessions" --> N[Sessions Service];
        F -- "Publishes Turn Events" --> O[Turn Event Bus];
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style F fill:#ccf,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#ccf,stroke:#333,stroke-width:2px
    style I fill:#ccf,stroke:#333,stroke-width:2px
    style J fill:#ccf,stroke:#333,stroke-width:2px
    style K fill:#ccf,stroke:#333,stroke-width:2px
    style L fill:#ccf,stroke:#333,stroke-width:2px
    style M fill:#ccf,stroke:#333,stroke-width:2px
    style N fill:#ccf,stroke:#333,stroke-width:2px
    style O fill:#ccf,stroke:#333,stroke-width:2px
```
**Diagram: Messaging Channels Service and Bridge Data Flow**
Sources: [apps/x/packages/core/src/channels/service.ts](), [apps/x/packages/core/src/channels/bridge.ts](), [apps/x/packages/core/src/channels/repo.ts]()

## WhatsApp and Telegram Transports

Rowboat supports WhatsApp and Telegram as messaging channels. These are implemented as separate transport modules that integrate with the `ChannelBridge`.

### WhatsApp Transport

The `WhatsAppTransport` [apps/x/packages/core/src/channels/transports/whatsapp.ts]() is dynamically loaded to avoid pulling in the ~9MB `baileys` dependency unless WhatsApp is enabled [apps/x/packages/core/src/channels/service.ts:131-134]().

*   **Authentication**: Uses `baileys` for WhatsApp Web authentication. Authentication data is stored in `WHATSAPP_AUTH_DIR` (`~/.rowboat/channels/whatsapp-auth`) [apps/x/packages/core/src/channels/service.ts:25]().
*   **QR Pairing**: When pairing is required, the transport emits a `qr` status update with the QR code string. The `ChannelsService` renders this QR string into a `data:image/png` URL using `qrcode` and sends it to the renderer for display [apps/x/packages/core/src/channels/service.ts:151-166](). The raw QR string never leaves the core process.
*   **Message Handling**:
    *   `onInbound`: Callback for incoming messages, which are then passed to `ChannelBridge.handleInbound` [apps/x/packages/core/src/channels/service.ts:138-148]().
    *   `send(chatJid, text)`: Sends messages back to WhatsApp.
*   **`allowFrom`**: A configuration option to restrict incoming messages to specific WhatsApp numbers, preventing unauthorized access [apps/x/packages/core/src/channels/service.ts:137]().

### Telegram Transport

The `TelegramTransport` [apps/x/packages/core/src/channels/transports/telegram.ts]() uses a bot token for authentication.

*   **Authentication**: Requires a bot token configured by the user.
*   **State Storage**: Stores its state in `TELEGRAM_STATE_FILE` (`~/.rowboat/channels/telegram-state.json`) [apps/x/packages/core/src/channels/service.ts:26]().
*   **Message Handling**:
    *   `onInbound`: Callback for incoming messages, passed to `ChannelBridge.handleInbound` [apps/x/packages/core/src/channels/service.ts:200-209]().
    *   `send(chatId, text)`: Sends messages back to Telegram.
*   **`allowFrom`**: Similar to WhatsApp, this restricts incoming messages to specific Telegram user IDs [apps/x/packages/core/src/channels/service.ts:199]().

## Mobile Channel Settings

The desktop application provides a user interface for configuring and managing mobile channels. This is handled by the `MobileChannelsSettings` React component [apps/x/apps/renderer/src/components/settings/mobile-channels-settings.tsx]().

### UI Elements and Functionality

*   **`dialogOpen` prop**: Triggers loading of configuration and status when the settings dialog is open [apps/x/apps/renderer/src/components/settings/mobile-channels-settings.tsx:36]().
*   **`config` and `status` state**: Stores the current channel configuration and real-time status, fetched via IPC calls (`channels:getConfig`, `channels:getStatus`) [apps/x/apps/renderer/src/components/settings/mobile-channels-settings.tsx:41-42]().
*   **`tokenDraft`, `waAllowDraft`, `tgAllowDraft`**: Local state for input fields before saving [apps/x/apps/renderer/src/components/settings/mobile-channels-settings.tsx:29-31]().
*   **`save(next: Config)`**: Function to persist updated configuration via `channels:setConfig` IPC call [apps/x/apps/renderer/src/components/settings/mobile-channels-settings.tsx:69-79]().
*   **WhatsApp Section**:
    *   **Enable/Disable Switch**: Toggles `config.whatsapp.enabled` [apps/x/apps/renderer/src/components/settings/mobile-channels-settings.tsx:169-174]().
    *   **Status Display**: Shows connection status (e.g., "Linked as +...", "Scan the QR below...", "Connecting...", "Error") [apps/x/apps/renderer/src/components/settings/mobile-channels-settings.tsx:140-150]().
    *   **QR Code Display**: If `wa.state` is "qr" and `wa.qrDataUrl` is available, an `<img>` tag displays the QR code for pairing [apps/x/apps/renderer/src/components/settings/mobile-channels-settings.tsx:178-180]().
    *   **Unlink Button**: Calls `channels:whatsappLogout` IPC to disconnect WhatsApp [apps/x/apps/renderer/src/components/settings/mobile-channels-settings.tsx:155-163]().
    *   **"Allow From" Input**: A text area for comma/newline-separated phone numbers, parsed by `parseIdList` [apps/x/apps/renderer/src/components/settings/mobile-channels-settings.tsx:19-24, 200-207]().
*   **Telegram Section**:
    *   **Enable/Disable Switch**: Toggles `config.telegram.enabled` [apps/x/apps/renderer/src/components/settings/mobile-channels-settings.tsx:239-244]().
    *   **Status Display**: Shows connection status (e.g., "Connected as @...", "Connecting...", "Error") [apps/x/apps/renderer/src/components/settings/mobile-channels-settings.tsx:220-229]().
    *   **Bot Token Input**: Input field for the Telegram bot token [apps/x/apps/renderer/src/components/settings/mobile-channels-settings.tsx:250-257]().
    *   **"Allow From" Input**: A text area for comma/newline-separated Telegram user IDs, parsed by `parseIdList` [apps/x/apps/renderer/src/components/settings/mobile-channels-settings.tsx:264-271]().
*   **Caffeinate**: A switch to keep the computer awake, ensuring channels remain connected. This interacts with the `power:getCaffeinate` and `power:setCaffeinate` IPC channels [apps/x/apps/renderer/src/components/settings/mobile-channels-settings.tsx:105-129]().

```mermaid
graph TD
    subgraph "Renderer Process"
        A[MobileChannelsSettings Component] --> B{useEffect: Load Config/Status};
        B -- "IPC: channels:getConfig" --> C[Main Process];
        B -- "IPC: channels:getStatus" --> C;
        B -- "IPC: power:getCaffeinate" --> C;
        C -- "Returns Config, Status, Caffeinate State" --> A;
        A -- "User Interaction (Switches, Inputs)" --> D[save(nextConfig) Function];
        D -- "IPC: channels:setConfig(nextConfig)" --> C;
        A -- "WhatsApp Unlink Button" --> E[IPC: channels:whatsappLogout];
        A -- "Caffeinate Switch" --> F[IPC: power:setCaffeinate];
        C -- "IPC Event: channels:status" --> A;
        C -- "IPC Event: power:caffeinateChanged" --> A;
    end

    subgraph "Main Process"
        C -- "Calls ChannelsService.getConfig()" --> G[ChannelsService];
        C -- "Calls ChannelsService.getStatus()" --> G;
        C -- "Calls ChannelsService.applyChannelsConfig(nextConfig)" --> G;
        C -- "Calls WhatsAppTransport.logout()" --> G;
        C -- "Calls PowerService.setCaffeinate()" --> H[PowerService];
        G -- "Updates internal state" --> G;
        G -- "Notifies listeners" --> C;
        H -- "Updates internal state" --> H;
        H -- "Notifies listeners" --> C;
    end
```
**Diagram: Mobile Channel Settings UI and IPC Flow**
Sources: [apps/x/apps/renderer/src/components/settings/mobile-channels-settings.tsx](), [apps/x/packages/core/src/channels/service.ts]()

## Standalone Rowboat Server

The standalone Rowboat server (`apps/x/apps/server`) is designed to enable remote access and mobile client connectivity. It exposes a subset of Rowboat's functionality via RPC channels and WebSockets.

### RPC Channels

The server exposes a defined set of RPC channels over `POST /rpc/{channel}` [apps/x/apps/server/src/channels.ts:11](). This allows external clients, including the mobile app, to interact with Rowboat's core services. The `RPC_CHANNELS` array [apps/x/apps/server/src/channels.ts:11-224]() explicitly lists the allowed channels, preventing unauthorized access to the full IPC surface.

Examples of exposed channels include:

*   `sessions:list`, `sessions:create`, `sessions:sendMessage`
*   `models:list`, `models:getConfig`
*   `workspace:readFile`, `workspace:writeFile`
*   `channels:getConfig`, `channels:setConfig`, `channels:getStatus`, `channels:whatsappLogout`

This RPC surface is part of a "strangler-fig migration frontier," where channels are gradually moved from Electron main's in-process handlers to the standalone server [apps/x/apps/server/src/channels.ts:3-6]().

### Pairing and WebSocket Hub

The standalone server facilitates pairing with mobile clients and provides a WebSocket hub for real-time communication.

*   **`DEFAULT_PORT`**: The server listens on port `3220` by default [apps/x/apps/server/src/config.ts:7](). This can be overridden by `ROWBOAT_SERVER_PORT` environment variable for dev sandboxes [apps/x/apps/server/src/config.ts:23-25]().
*   **`lanEnabled`**: A configuration option to allow connections from the local network, not just localhost [apps/x/apps/server/src/config.ts:10]().
*   **`ServerConfig`**: Zod schema for the server's configuration, stored in `~/.rowboat/config/server.json` [apps/x/apps/server/src/config.ts:9-12]().

### Encryption

While the provided files don't explicitly detail the encryption mechanism for the standalone server, the nature of a standalone server handling sensitive data implies that secure communication (e.g., HTTPS/WSS with TLS) would be a critical component for production deployments. The RPC channels and WebSocket hub would typically operate over these secure protocols.

## Expo Mobile Client

The Expo mobile client is designed to connect to the standalone Rowboat server. It would leverage the exposed RPC channels and WebSocket hub for its functionality.

*   **RPC Interaction**: The mobile client would make HTTP POST requests to the `/rpc/{channel}` endpoints to perform actions like listing sessions, sending messages, or updating configurations.
*   **WebSocket Communication**: For real-time updates, such as `TurnStreamEvent`s (e.g., `turn_completed`, `turn_failed`, `turn_suspended`), the mobile client would establish a WebSocket connection to the server. This allows it to receive live progress of turns and other asynchronous events.
*   **Pairing**: The mobile client would likely use a pairing mechanism, possibly involving a QR code or a shared secret, to securely connect to a specific Rowboat server instance.

```mermaid
graph TD
    subgraph "Rowboat Desktop (Main Process)"
        A[ChannelsService] --> B[ChannelBridge];
        B -- "Inbound/Outbound Messages" --> C[WhatsAppTransport/TelegramTransport];
        C -- "Messaging Platforms" --> D[WhatsApp/Telegram];
        A -- "ChannelsConfig" --> E[IChannelsConfigRepo];
        E -- "Read/Write ~/.rowboat/config/channels.json" --> F[Filesystem];
        A -- "Status Updates" --> G[Renderer Process];
    end

    subgraph "Standalone Rowboat Server (apps/x/apps/server)"
        H[HTTP Server] -- "POST /rpc/{channel}" --> I[RPC Channel Handlers];
        I -- "Calls Core Services (e.g., ISessions, IModels)" --> J[Rowboat Core Services];
        H -- "WebSocket Connection" --> K[WebSocket Hub];
        K -- "Real-time Events (e.g., TurnStreamEvent)" --> J;
        J -- "Reads/Writes ~/.rowboat/config/server.json" --> F;
        J -- "Reads/Writes ~/.rowboat/channels/whatsapp-auth" --> F;
        J -- "Reads/Writes ~/.rowboat/channels/telegram-state.json" --> F;
    end

    subgraph "Expo Mobile Client"
        L[Mobile App UI] -- "HTTP Requests" --> H;
        L -- "WebSocket Connection" --> H;
        L -- "Displays Data & Sends Commands" --> M[User];
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style F fill:#ccf,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#ccf,stroke:#333,stroke-width:2px
    style K fill:#bbf,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#ccf,stroke:#333,stroke-width:2px
```
**Diagram: Overall Architecture with Standalone Server and Mobile Client**
Sources: [apps/x/packages/core/src/channels/service.ts](), [apps/x/packages/core/src/channels/bridge.ts](), [apps/x/apps/server/src/channels.ts](), [apps/x/apps/server/src/config.ts]()

---

# Page: Built-in Browser

# Built-in Browser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/main/src/browser/extensions.ts](apps/x/apps/main/src/browser/extensions.ts)
- [apps/x/apps/main/src/browser/ipc.ts](apps/x/apps/main/src/browser/ipc.ts)
- [apps/x/apps/main/src/browser/view.ts](apps/x/apps/main/src/browser/view.ts)
- [apps/x/apps/preload/package.json](apps/x/apps/preload/package.json)
- [apps/x/apps/preload/src/preload.ts](apps/x/apps/preload/src/preload.ts)
- [apps/x/apps/renderer/src/components/browser-pane/BrowserPane.tsx](apps/x/apps/renderer/src/components/browser-pane/BrowserPane.tsx)
- [apps/x/apps/renderer/src/components/browser-pane/browser-tab-rail.tsx](apps/x/apps/renderer/src/components/browser-pane/browser-tab-rail.tsx)
- [apps/x/apps/renderer/src/global.d.ts](apps/x/apps/renderer/src/global.d.ts)
- [apps/x/packages/core/src/background-tasks/scheduler.ts](apps/x/packages/core/src/background-tasks/scheduler.ts)
- [apps/x/packages/core/src/config/config.ts](apps/x/packages/core/src/config/config.ts)
- [apps/x/packages/core/src/config/strictness_analyzer.ts](apps/x/packages/core/src/config/strictness_analyzer.ts)
- [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts](apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts)
- [apps/x/packages/shared/src/browser-control.ts](apps/x/packages/shared/src/browser-control.ts)

</details>



The built-in browser in Rowboat provides an isolated, full-featured browsing experience directly within the main application window. This page details its implementation, including the main process view management, inter-process communication (IPC) for control, the user interface for tab management, extension support, and the Chrome extension capture server.

## Isolated Browser View in the Main Process

The browser functionality is implemented using Electron's `WebContentsView` in the main process. Each browser tab maintains its own `WebContentsView`, allowing for independent page history and state. Only the active tab's view is attached to the main window at any given time, ensuring a smooth user experience when switching tabs [apps/x/apps/main/src/browser/view.ts:39-44]().

All browser tabs share a single persistent session partition (`persist:rowboat-browser`) [apps/x/apps/main/src/browser/view.ts:39-44](). This ensures that cookies, local storage, and form-fill states are preserved across application restarts. To prevent issues with websites like Google (especially for OAuth flows), the browser spoofs a standard Chrome user agent [apps/x/apps/main/src/browser/view.ts:46-61](). The Chrome major version in the user agent is dynamically derived from the running Chromium version to avoid detection as a bot [apps/x/apps/main/src/browser/view.ts:48-51]().

The `BrowserViewManager` class [apps/x/apps/main/src/browser/view.ts:144-162]() is responsible for managing the lifecycle and state of browser tabs. It handles:
*   Attaching and detaching `WebContentsView` instances to the main `BrowserWindow` [apps/x/apps/main/src/browser/view.ts:163-164]().
*   Managing the order and active state of tabs [apps/x/apps/main/src/browser/view.ts:148-150]().
*   Handling HTTP authentication requests and display media requests [apps/x/apps/main/src/browser/view.ts:154-155]().
*   Tracking and closing popup windows opened by web content to prevent orphaned windows [apps/x/apps/main/src/browser/view.ts:156-161]().

The `BrowserViewManager` emits events such as `state-updated`, `http-auth-request`, `http-auth-resolved`, `display-media-request`, and `display-media-resolved` to communicate changes and requests to the renderer process [apps/x/apps/main/src/browser/ipc.ts:95-113]().

### Browser State and Page Snapshots

The browser's state is represented by `BrowserState` [apps/x/packages/shared/src/browser-control.ts:14-17](), which includes the `activeTabId` and an array of `BrowserTabState` objects [apps/x/packages/shared/src/browser-control.ts:3-12](). Each `BrowserTabState` contains information like the tab's ID, URL, title, favicon, navigation capabilities (canGoBack, canGoForward), and loading status.

For agent interaction, the browser can provide a `BrowserPageSnapshot` [apps/x/packages/shared/src/browser-control.ts:56-63](). This snapshot includes the current URL, title, loading status, the full text content of the page, and a list of interactive `BrowserPageElement` objects [apps/x/packages/shared/src/browser-control.ts:44-54](). Each element is identified by an `index` and includes details like `tagName`, `role`, `type`, `label`, `text`, `placeholder`, `href`, and `disabled` status.

Sources:
- [apps/x/apps/main/src/browser/view.ts:39-44]()
- [apps/x/apps/main/src/browser/view.ts:46-61]()
- [apps/x/apps/main/src/browser/view.ts:48-51]()
- [apps/x/apps/main/src/browser/view.ts:144-162]()
- [apps/x/apps/main/src/browser/view.ts:163-164]()
- [apps/x/apps/main/src/browser/view.ts:148-150]()
- [apps/x/apps/main/src/browser/view.ts:154-155]()
- [apps/x/apps/main/src/browser/view.ts:156-161]()
- [apps/x/apps/main/src/browser/ipc.ts:95-113]()
- [apps/x/packages/shared/src/browser-control.ts:14-17]()
- [apps/x/packages/shared/src/browser-control.ts:3-12]()
- [apps/x/packages/shared/src/browser-control.ts:56-63]()
- [apps/x/packages/shared/src/browser-control.ts:44-54]()

## Browser IPC and Control Schema

Communication between the renderer process (UI) and the main process (browser view management) happens via Electron's IPC mechanism. The `browser-control.ts` schema defines the types for browser actions and states, ensuring type-safe communication.

### IPC Channels and Handlers

The `browserIpcHandlers` object [apps/x/apps/main/src/browser/ipc.ts:33-75]() in the main process registers handlers for various browser-related IPC channels. These channels allow the renderer to control the browser view:

*   `browser:setBounds`: Sets the bounds of the `WebContentsView` [apps/x/apps/main/src/browser/ipc.ts:34-37]().
*   `browser:setVisible`: Controls the visibility of the `WebContentsView` [apps/x/apps/main/src/browser/ipc.ts:38-44]().
*   `browser:newTab`: Creates a new browser tab [apps/x/apps/main/src/browser/ipc.ts:45-47]().
*   `browser:switchTab`: Switches to an existing tab [apps/x/apps/main/src/browser/ipc.ts:48-50]().
*   `browser:closeTab`: Closes a specified tab [apps/x/apps/main/src/browser/ipc.ts:51-53]().
*   `browser:navigate`: Navigates the active tab to a given URL [apps/x/apps/main/src/browser/ipc.ts:54-56]().
*   `browser:back`, `browser:forward`, `browser:reload`: Standard navigation actions [apps/x/apps/main/src/browser/ipc.ts:57-66]().
*   `browser:getState`: Retrieves the current `BrowserState` [apps/x/apps/main/src/browser/ipc.ts:67-69]().
*   `browser:httpAuthResponse`: Responds to an HTTP authentication challenge [apps/x/apps/main/src/browser/ipc.ts:70-72]().
*   `browser:displayMediaResponse`: Responds to a `getDisplayMedia()` request [apps/x/apps/main/src/browser/ipc.ts:73-75]().

The `setupBrowserEventForwarding` function [apps/x/apps/main/src/browser/ipc.ts:83-114]() broadcasts browser state updates and requests (like HTTP auth or display media) from the `BrowserViewManager` to all renderer windows. This ensures the UI remains synchronized with the browser's state.

### Browser Control Input Schema

The `BrowserControlInputSchema` [apps/x/packages/shared/src/browser-control.ts:89-144]() defines the structure for commands sent to the browser. It includes an `action` field (e.g., `open`, `navigate`, `click`, `type`, `scroll`) and various optional fields depending on the action, such as `target` (URL), `tabId`, `text`, `key`, `direction`, `amount`, `ms`, `maxElements`, `maxTextLength`, and element targeting fields (`index`, `selector`, `snapshotId`). This schema is used for runtime validation of requests [apps/x/apps/preload/src/preload.ts:31]().

### Browser Control Result Schema

The `BrowserControlResultSchema` [apps/x/packages/shared/src/browser-control.ts:152-160]() defines the response structure for browser control actions. It indicates `success`, the `action` performed, an optional `message` or `error`, the updated `browser` state, an optional `page` snapshot, and `suggestedSkills`.

### Diagram: Browser IPC Flow

```mermaid
graph TD
    subgraph Renderer Process
        BrowserPane.tsx[BrowserPane Component] -- "User Interaction / Agent Command" --> IPC_Invoke[window.ipc.invoke()]
        IPC_On[window.ipc.on()] -- "State Updates / Requests" --> BrowserPane.tsx
    end

    subgraph Main Process
        BrowserViewManager[BrowserViewManager Class]
        BrowserIpcHandlers[browserIpcHandlers Object]
        SetupEventForwarding[setupBrowserEventForwarding()]
    end

    subgraph Shared
        BrowserControlSchema[browser-control.ts Schemas]
        IPCShared[ipc.ts (shared IPC types)]
    end

    IPC_Invoke -- "browser:setBounds, browser:newTab, etc." --> BrowserIpcHandlers
    BrowserIpcHandlers -- "Calls methods on" --> BrowserViewManager
    BrowserViewManager -- "Emits 'state-updated', 'http-auth-request', etc." --> SetupEventForwarding
    SetupEventForwarding -- "Broadcasts to all renderer windows" --> IPC_On
    BrowserPane.tsx -- "Renders UI based on" --> BrowserControlSchema
    BrowserIpcHandlers -- "Validates requests with" --> BrowserControlSchema
    IPC_Invoke -- "Uses types from" --> IPCShared
    IPC_On -- "Uses types from" --> IPCShared
```
Sources:
- [apps/x/apps/main/src/browser/ipc.ts:33-75]()
- [apps/x/apps/main/src/browser/ipc.ts:34-37]()
- [apps/x/apps/main/src/browser/ipc.ts:38-44]()
- [apps/x/apps/main/src/browser/ipc.ts:45-47]()
- [apps/x/apps/main/src/browser/ipc.ts:48-50]()
- [apps/x/apps/main/src/browser/ipc.ts:51-53]()
- [apps/x/apps/main/src/browser/ipc.ts:54-56]()
- [apps/x/apps/main/src/browser/ipc.ts:57-66]()
- [apps/x/apps/main/src/browser/ipc.ts:67-69]()
- [apps/x/apps/main/src/browser/ipc.ts:70-72]()
- [apps/x/apps/main/src/browser/ipc.ts:73-75]()
- [apps/x/apps/main/src/browser/ipc.ts:83-114]()
- [apps/x/packages/shared/src/browser-control.ts:89-144]()
- [apps/x/apps/preload/src/preload.ts:31]()
- [apps/x/packages/shared/src/browser-control.ts:152-160]()

## Tab Rail

The browser's user interface in the renderer process is managed by the `BrowserPane` component [apps/x/apps/renderer/src/components/browser-pane/BrowserPane.tsx:38-45](). This component renders the browser chrome, including the address bar, navigation buttons, and the tab rail. The actual web content is displayed by the native `WebContentsView` managed by the main process, which is layered on top of the renderer UI.

The `BrowserTabRail` component [apps/x/apps/renderer/src/components/browser-pane/browser-tab-rail.tsx:56-72]() provides a vertical tab interface, similar to the Spaces rail. It can be expanded (`RAIL_OPEN_WIDTH = 240`) or collapsed (`RAIL_STRIP_WIDTH = 28`) [apps/x/apps/renderer/src/components/browser-pane/browser-tab-rail.tsx:15-16]().

When collapsed, it shows a preview of favicons and a count of open tabs [apps/x/apps/renderer/src/components/browser-pane/browser-tab-rail.tsx:83-108](). When open, it displays a list of tabs with their titles and favicons, along with buttons for creating new tabs and collapsing the rail [apps/x/apps/renderer/src/components/browser-pane/browser-tab-rail.tsx:111-131]().

The `getBrowserTabTitle` function [apps/x/apps/renderer/src/components/browser-pane/browser-tab-rail.tsx:20-31]() extracts a user-friendly title for each tab, prioritizing the page's declared title, then the hostname, and finally the raw URL.

The `TabFavicon` component [apps/x/apps/renderer/src/components/browser-pane/browser-tab-rail.tsx:36-54]() displays the tab's favicon, showing a loading spinner if the page is still loading, or a globe icon if no favicon is available or it failed to load.

The `BrowserPane` also handles UI for HTTP authentication challenges (`BrowserHttpAuthDialog`) [apps/x/apps/renderer/src/components/browser-pane/BrowserPane.tsx:116-177]() and screen sharing requests (`BrowserScreenSharePickerDialog`) [apps/x/apps/renderer/src/components/browser-pane/BrowserPane.tsx:186-204](). These dialogs are rendered as regular app dialogs, and the native `WebContentsView` is hidden when they are open to prevent them from being obscured.

Sources:
- [apps/x/apps/renderer/src/components/browser-pane/BrowserPane.tsx:38-45]()
- [apps/x/apps/renderer/src/components/browser-pane/browser-tab-rail.tsx:56-72]()
- [apps/x/apps/renderer/src/components/browser-pane/browser-tab-rail.tsx:15-16]()
- [apps/x/apps/renderer/src/components/browser-pane/browser-tab-rail.tsx:83-108]()
- [apps/x/apps/renderer/src/components/browser-pane/browser-tab-rail.tsx:111-131]()
- [apps/x/apps/renderer/src/components/browser-pane/browser-tab-rail.tsx:20-31]()
- [apps/x/apps/renderer/src/components/browser-pane/browser-tab-rail.tsx:36-54]()
- [apps/x/apps/renderer/src/components/browser-pane/BrowserPane.tsx:116-177]()
- [apps/x/apps/renderer/src/components/browser-pane/BrowserPane.tsx:186-204]()

## Extensions

The built-in browser supports Chrome extensions through the `electron-chrome-extensions` package. The `injectBrowserAction()` function [apps/x/apps/preload/src/preload.ts:11]() is called in the preload script to expose a custom `<browser-action-list>` element to the renderer process [apps/x/apps/preload/src/preload.ts:2-15](). This custom element provides a row of extension action icons for the given session partition, complete with built-in popup handling.

The `BrowserViewManager` is responsible for loading and managing extensions [apps/x/apps/main/src/browser/extensions.ts](). Extensions are loaded into the browser's persistent session.

Sources:
- [apps/x/apps/preload/src/preload.ts:11]()
- [apps/x/apps/preload/src/preload.ts:2-15]()
- [apps/x/apps/main/src/browser/extensions.ts]()

## Chrome Extension Capture Server

Rowboat includes a local HTTP server that works in conjunction with a Chrome extension to capture web page content. This server runs within the Rowboat application and listens for capture requests from the companion Chrome extension.

The server is implemented using `express` [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:1-2](). It uses `cors` and `express.json` middleware to handle incoming requests [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:9-10]().

### Data Storage

Captured pages are stored in the `chrome_sync` directory within the Rowboat `WorkDir` [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:13](). The `WorkDir` is resolved based on the `ROWBOAT_WORKDIR` environment variable or defaults to `~/.rowboat` [apps/x/packages/core/src/config/config.ts:6-23]().

### Capture Endpoint (`POST /capture`)

The `/capture` endpoint [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:69-136]() receives `url`, `content`, `timestamp`, and `title` from the Chrome extension.
1.  It extracts the domain and creates a slug from the URL path [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:41-51]().
2.  Content is hashed to detect duplicates [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:53-55]().
3.  Pages are stored in a `date/domain` directory structure (e.g., `~/.rowboat/chrome_sync/YYYY-MM-DD/domain.com/`) [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:102-104]().
4.  If a page with the same content hash already exists, the capture is skipped [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:107-109]().
5.  If an existing file for the URL is found but the content is different, the new content is appended to the existing Markdown file with a scroll separator [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:114-118]().
6.  New pages are created as Markdown files with frontmatter containing `url`, `title`, and `captured_at` metadata [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:122-132]().

### Status Endpoint (`GET /status`)

The `/status` endpoint [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:139-168]() provides statistics on captured pages, including the total count and a breakdown by domain.

### Configuration Endpoints (`GET/POST /browse/config`)

The server also manages a configuration file (`chrome-plugin.json`) [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:14-15]() that controls the capture behavior of the Chrome extension.
*   `GET /browse/config` [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:198-201]() retrieves the current configuration, which includes `mode` (`all` or `ask`), `whitelist`, `blacklist`, and `enabled` status [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:21-27]().
*   `POST /browse/config` [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:204-205]() allows updating this configuration.

### Diagram: Chrome Extension Capture Server

```mermaid
graph TD
    subgraph Chrome Browser
        ChromeExtension[Rowboat Chrome Extension] -- "POST /capture (URL, Content, Timestamp, Title)" --> CaptureServer[Chrome Extension Capture Server]
        ChromeExtension -- "GET /browse/config" --> CaptureServer
        ChromeExtension -- "POST /browse/config (New Config)" --> CaptureServer
    end

    subgraph Rowboat Application (Main Process)
        CaptureServer -- "Reads/Writes" --> ConfigFile[~/.rowboat/config/chrome-plugin.json]
        CaptureServer -- "Writes Markdown files" --> CapturedPagesDir[~/.rowboat/chrome_sync/YYYY-MM-DD/domain.com/]
        CaptureServer -- "Reads" --> WorkDir[WorkDir (from config.ts)]
    end

    style CaptureServer fill:#f9f,stroke:#333,stroke-width:2px
    style ChromeExtension fill:#ccf,stroke:#333,stroke-width:2px
```
Sources:
- [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:1-2]()
- [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:9-10]()
- [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:13]()
- [apps/x/packages/core/src/config/config.ts:6-23]()
- [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:69-136]()
- [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:41-51]()
- [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:53-55]()
- [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:102-104]()
- [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:107-109]()
- [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:114-118]()
- [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:122-132]()
- [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:139-168]()
- [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:14-15]()
- [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:198-201]()
- [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:21-27]()
- [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:204-205]()

---

# Page: Mini Apps

# Mini Apps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/renderer/src/components/apps/app-detail.tsx](apps/x/apps/renderer/src/components/apps/app-detail.tsx)
- [apps/x/apps/renderer/src/components/apps/app-frame.tsx](apps/x/apps/renderer/src/components/apps/app-frame.tsx)
- [apps/x/apps/renderer/src/components/apps/apps-view.tsx](apps/x/apps/renderer/src/components/apps/apps-view.tsx)
- [apps/x/apps/renderer/src/components/apps/card-theme.ts](apps/x/apps/renderer/src/components/apps/card-theme.ts)
- [apps/x/apps/renderer/src/components/apps/catalog.tsx](apps/x/apps/renderer/src/components/apps/catalog.tsx)
- [apps/x/apps/renderer/src/lib/pinned-apps.ts](apps/x/apps/renderer/src/lib/pinned-apps.ts)
- [apps/x/packages/core/src/analytics/use_case.ts](apps/x/packages/core/src/analytics/use_case.ts)
- [apps/x/packages/core/src/apps/agents.ts](apps/x/packages/core/src/apps/agents.ts)
- [apps/x/packages/core/src/apps/host-api.ts](apps/x/packages/core/src/apps/host-api.ts)
- [apps/x/packages/core/src/apps/server.ts](apps/x/packages/core/src/apps/server.ts)
- [apps/x/packages/core/src/apps/stars.ts](apps/x/packages/core/src/apps/stars.ts)
- [apps/x/packages/core/src/background-tasks/fileops.ts](apps/x/packages/core/src/background-tasks/fileops.ts)
- [apps/x/packages/core/src/runtime/assembly/skills/apps/skill.ts](apps/x/packages/core/src/runtime/assembly/skills/apps/skill.ts)
- [apps/x/packages/core/src/runtime/assembly/skills/voice/skill.ts](apps/x/packages/core/src/runtime/assembly/skills/voice/skill.ts)
- [apps/x/packages/shared/src/background-task.ts](apps/x/packages/shared/src/background-task.ts)
- [apps/x/packages/shared/src/rowboat-app.ts](apps/x/packages/shared/src/rowboat-app.ts)

</details>



This section provides a high-level overview of the **Rowboat Mini Apps** framework — a powerful feature set enabling app hosting, a centralized app catalog, app packaging, and publishing workflows within Rowboat. The Mini Apps infrastructure lets users seamlessly install, run, and manage lightweight web-based apps in isolated browser contexts, with secure host APIs and flexible background agent integration.

---

## Overview

Rowboat Mini Apps are self-contained, local-first web apps that run inside Rowboat's Electron environment but on isolated origins, providing both security and flexibility. Each Mini App consists of a **manifest** describing its identity, capabilities, agents, and data contracts, plus a static web bundle served by an internal apps HTTP server.

The key components of the Mini Apps framework are:

- **Apps Server:** Serves app bundles from unique origins based on an app slug, enables live-reload on changes, and exposes a versioned host API under a secure subpath (`/_rowboat/*`) for capabilities such as invoking tools, LLMs, voice, and copilot runs.
- **App Runtime and Host API:** A contract allowing Mini Apps to coordinate with Rowboat's core services securely, gate capabilities, and enable interactive tooling.
- **App Agents:** Background tasks bundled with apps that run scheduled or event-driven work, keeping app data fresh or performing computations using user-connected accounts and AI models.
- **App Catalog and Publishing:** A registry-driven catalog UI within Rowboat where users discover, install, pin, and star apps. Publishing uses GitHub-authenticated workflows and manages releases, versions, and updates.

Together, these pieces create a robust platform for creating, distributing, and running extensible AI-powered applications inside Rowboat.

For technical details, see the child pages:

- [App Runtime and Host API](#8.1) — Apps server internals, host API endpoints, app agent management, app frame sandboxing, and app navigation skills.
- [App Catalog and Publishing](#8.2) — Apps home view, catalog UI, cards, starring/pinning apps, the packager, registry records, and the GitHub publishing flow.

---

## 8.1 App Runtime and Host API

Mini Apps run in a dedicated Express server in the Rowboat main process, listening on localhost and routing requests by the hostname pattern `<slug>.apps.localhost` to the matching app's bundle and APIs. The server securely serves static assets from each app's `dist/` folder, enforcing path and symlink confinement to prevent escapes.

The app server also implements:

- **Server-Sent Events (SSE)** for live reload triggered by file changes in apps, queued and debounced per app slug and area.
- A comprehensive **host API** under the path `/_rowboat/*` that exposes rowboat core capabilities selectively filtered by the app manifest's declared capabilities.
- Strong validation and capability gating before routing requests to LLM generation, voice synthesis and transcription, copilot agent runs, Composio tools, and fetch proxying.

Apps run inside isolated iframes without sandboxing attributes because the per-app unique origin provides the security boundary.

Mini Apps can host bundled **background agents** defined via YAML files under `agents/`. These agents materialize as disabled background tasks linked to the app lifecycle and can be enabled to perform scheduled or triggered work with AI models and connected accounts. Background agents update their configuration on app updates without losing runtime state or history.

The internal app server lifecycle, request handling, path confinement, and SSE-based reloading mechanism are implemented in `apps/x/packages/core/src/apps/server.ts`.

**Diagram: Mini Apps Runtime - Mapping Natural Language to Code Entities**

```mermaid
flowchart TD
    NL1["Mini Apps Server"] -->|Serves apps via| CE1[server: Server (apps/server.ts)]
    CE1 -->|Uses| CE2[Express app routing by Host header]
    CE2 -->|Serves static files from| CE3[<slug>/dist/ folder]
    CE2 -->|Host API under| CE4["/_rowboat/*" routes]
    CE4 -->|Handles| CE5[LLM Generation, Voice TTS/ASR, Copilot runs, Composio Tools, Proxy]
    CE1 -->|Watches filesystem with| CE6[chokidar FSWatcher for reload]
    CE7["Background Agents"] -->|Materialized as bg-tasks| CE8[AppAgents sync in agents.ts]
    CE8 --> CE9[Disabled by default; activated by user]
    CE4 -->|Capability gate| CE10[checkCapability(manifest, capability)]
```

Sources: `apps/x/packages/core/src/apps/server.ts:1-173`, `apps/x/packages/core/src/apps/agents.ts:1-168`, `apps/x/packages/core/src/apps/host-api.ts:1-150`

---

## 8.2 App Catalog and Publishing

Within the Rowboat Electron renderer process, the **Apps view** shows a user-facing interface for managing Mini Apps:

- Displays **My Apps** grid with installed or pinned apps.
- Provides a **Catalog tab** that searches the central registry of published apps and supports installing from URL or the official catalog.
- Cards present the app's name, description, icon, version, and details such as capabilities and bundled agents.
- Allows users to **pin** favorite apps and star apps (which stars the corresponding GitHub repo) to influence catalog ranking.
- Supports live updates, rollbacks, uninstall/delete operations, and enabling/disabling background agents from the app detail panel.
- Publishing flows authenticated with GitHub let users publish their apps as releases into the central registry, with multi-step resumable workflows and version validation.

The main renderer components:

- `AppsView` manages tabs and navigation between the apps grid and catalog.
- `CatalogTab` facilitates catalog search, app install flow with disclosure dialogs listing capabilities and bundled agents, and legacy compatibility warnings.
- `AppFrame` hosts the full-height iframe of the running app on its unique origin and provides navigation controls like reload and open-in-browser.
- `AppDetail` shows manifest info, publishing state, bundled agent toggles, update/rollback actions, and uninstall/delete buttons.
  
User actions in the UI invoke main process IPC handlers for app lifecycle and publishing commands.

**Diagram: Mini Apps Catalog - UI Components to Code Entities**

```mermaid
flowchart TD
    UI1["Apps View (My Apps + Catalog)"] --> CE1[AppsView & CatalogTab (renderer)]
    CE1 -->|Installs apps| CE2[apps:x core IPC handlers (apps/get, apps:list, apps:update)]
    UI1 -->|Opens app| CE3[AppFrame (iframe @ app.origin)]
    UI1 -->|Views details| CE4[AppDetail panel]
    CE4 -->|Toggle agents| CE5[bg-task:patch & bg-task:get]
    CE4 -->|Publish| CE6[PublishDialog & GitHub-auth workflows]
    CE1 -->|Star/unstar apps| CE7[apps/core/stars.ts GitHub API integration]
```

Sources:  
`apps/x/apps/renderer/src/components/apps/apps-view.tsx:1-99`  
`apps/x/apps/renderer/src/components/apps/catalog.tsx:1-145`  
`apps/x/apps/renderer/src/components/apps/app-frame.tsx:1-159`  
`apps/x/apps/renderer/src/components/apps/app-detail.tsx:1-165`  
`apps/x/packages/core/src/apps/stars.ts:1-108`

---

## Mini Apps Framework Architecture

To understand the relations between Mini Apps conceptual spaces and critical code entities:

**Diagram: Natural Language "Mini Apps" Concepts to Code Modules**

```mermaid
graph LR
    NL_Bundle["App bundle (rowboat-app.json, dist/, agents/)"] --> CM_Manifest["RowboatAppManifestSchema\n(@x/shared/src/rowboat-app.ts)"]
    NL_Server["Internal HTTP apps server"] --> CM_Server["apps/core/src/apps/server.ts"]
    NL_HostAPI["/_rowboat host API"] --> CM_HostAPI["apps/core/src/apps/host-api.ts"]
    NL_Agents["Background agents (bundled)"] --> CM_Agents["apps/core/src/apps/agents.ts"]
    NL_Catalog["App catalog UI"] --> CM_CatalogUI["apps/renderer/src/components/apps/*.tsx"]
    NL_Publish["Publishing workflow"] --> CM_Stars["apps/core/src/apps/stars.ts"]
```

---

## Summary

The Mini Apps subsystem:

- Runs web apps locally on isolated origins using a dedicated apps server.
- Protects host APIs via capability entitlements declared in each app's manifest.
- Supports bundled background agents to automate tasks, with safe lifecycle management.
- Provides a rich user experience for discovering, installing, launching, and managing apps and their bundled bots.
- Integrates GitHub for publishing and starring, fostering an ecosystem of community-contributed AI assistants and tools.

For implementation details, refer to the following child pages:

- [App Runtime and Host API](#8.1)
- [App Catalog and Publishing](#8.2)

---

# References

- Apps server and routing: `apps/x/packages/core/src/apps/server.ts:1-173`
- Bundled background agents lifecycle: `apps/x/packages/core/src/apps/agents.ts:1-168`
- Host API capability gates and endpoints: `apps/x/packages/core/src/apps/host-api.ts:1-150`
- Renderer apps UI components:  
  `apps/x/apps/renderer/src/components/apps/apps-view.tsx:1-99`  
  `apps/x/apps/renderer/src/components/apps/catalog.tsx:1-145`  
  `apps/x/apps/renderer/src/components/apps/app-frame.tsx:1-159`  
  `apps/x/apps/renderer/src/components/apps/app-detail.tsx:1-165`
- GitHub stars integration for publishing: `apps/x/packages/core/src/apps/stars.ts:1-108`
- App manifest schemas: `apps/x/packages/shared/src/rowboat-app.ts:1-114`

---

# Page: App Runtime and Host API

# App Runtime and Host API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/renderer/src/components/apps/app-frame.tsx](apps/x/apps/renderer/src/components/apps/app-frame.tsx)
- [apps/x/packages/core/src/analytics/use_case.ts](apps/x/packages/core/src/analytics/use_case.ts)
- [apps/x/packages/core/src/apps/agents.ts](apps/x/packages/core/src/apps/agents.ts)
- [apps/x/packages/core/src/apps/host-api.ts](apps/x/packages/core/src/apps/host-api.ts)
- [apps/x/packages/core/src/apps/server.ts](apps/x/packages/core/src/apps/server.ts)
- [apps/x/packages/core/src/background-tasks/fileops.ts](apps/x/packages/core/src/background-tasks/fileops.ts)
- [apps/x/packages/core/src/runtime/assembly/skills/app-navigation/skill.ts](apps/x/packages/core/src/runtime/assembly/skills/app-navigation/skill.ts)
- [apps/x/packages/core/src/runtime/assembly/skills/apps/skill.ts](apps/x/packages/core/src/runtime/assembly/skills/apps/skill.ts)
- [apps/x/packages/core/src/runtime/assembly/skills/voice/skill.ts](apps/x/packages/core/src/runtime/assembly/skills/voice/skill.ts)
- [apps/x/packages/core/src/runtime/tools/domains/screen-pointer.ts](apps/x/packages/core/src/runtime/tools/domains/screen-pointer.ts)
- [apps/x/packages/shared/src/background-task.ts](apps/x/packages/shared/src/background-task.ts)
- [apps/x/packages/shared/src/rowboat-app.ts](apps/x/packages/shared/src/rowboat-app.ts)

</details>



This page details the Rowboat Apps framework's runtime environment, including the apps server, the Host API available to apps, how app agents function, the sandboxing mechanism for app frames, the app tool domain, and the app navigation skill. It covers the technical implementation, data flow, and key components involved in hosting and executing Rowboat Mini Apps.

## Apps Server

The Rowboat Apps server is a core component responsible for serving Mini Apps. It runs as an HTTP server on `127.0.0.1:3210` and routes requests based on the `Host` header to per-app origins, typically in the format `<slug>.apps.localhost`. This server serves static files from each app's `dist/` directory and provides the same-origin Host API under `/_rowboat/*` [apps/x/packages/core/src/apps/server.ts:19-22]().

The server uses `express` to handle HTTP requests [apps/x/packages/core/src/apps/server.ts:7](). It listens on both IPv4 (`127.0.0.1`) and IPv6 (`::1`) loopback addresses to ensure compatibility, especially on macOS where `*.apps.localhost` might resolve to `::1` [apps/x/packages/core/src/apps/server.ts:62-66]().

### App Manifests

Each app must have a `rowboat-app.json` manifest file in its root directory. This manifest defines the app's metadata, such as `name`, `version`, `description`, `entry` point, `agents`, `capabilities`, and `dataContracts` [apps/x/packages/shared/src/rowboat-app.ts:9-38](). The server loads and validates this manifest using `RowboatAppManifestSchema` [apps/x/packages/core/src/apps/server.ts:89-96]().

### App Sandboxing

Rowboat Apps are sandboxed using per-app browser origins. Each app runs in an `iframe` on its own origin (e.g., `http://<folder-slug>.apps.localhost:3210/`) [apps/x/apps/renderer/src/components/apps/app-frame.tsx:8-10](). This provides an isolation boundary without relying on the `sandbox` attribute of the `iframe`.

### Live Reloading and Data Change Events

The apps server supports live reloading and data change events. When files in an app's `dist/` directory change, the app's `iframe` is reloaded. For changes in the app's `data/` directory, a cancelable `rowboat:data-change` DOM event is dispatched to the app. Apps can `preventDefault()` on this event to handle data updates in place (e.g., re-fetching data and re-rendering) instead of a full page reload [apps/x/packages/core/src/apps/server.ts:159-171](), [apps/x/packages/core/src/apps/server.ts:729-739](), [apps/x/packages/core/src/apps/server.ts:741-749]().

#### Diagram: Apps Server Request Flow

```mermaid
graph TD
    A[User Interaction in Rowboat X] --> B(AppFrame Component)
    B --> C{iframe src="http://<slug>.apps.localhost:3210/"}
    C -- HTTP Request --> D(Apps Server)
    D -- Host Header Routing --> E{App Folder: ~/.rowboat/apps/<slug>}
    E -- Read rowboat-app.json --> F(Load Manifest)
    F -- Serve Static Files --> C
    C -- Fetch /_rowboat/* --> D
    D -- Host API Dispatch --> G(Host API Handlers)
    G -- Data Access --> H(App's data/ folder)
    G -- Tool Execution --> I(Composio / LLM / Copilot)
    H -- File System Watcher --> D
    D -- SSE Event: 'change' --> C
    C -- rowboat:data-change Event --> J(App's JavaScript)
    J -- preventDefault() --> K(Re-fetch Data)
    K --> C
```
Sources:
- [apps/x/packages/core/src/apps/server.ts:19-22]()
- [apps/x/packages/core/src/apps/server.ts:7]()
- [apps/x/packages/core/src/apps/server.ts:62-66]()
- [apps/x/packages/shared/src/rowboat-app.ts:9-38]()
- [apps/x/packages/core/src/apps/server.ts:89-96]()
- [apps/x/apps/renderer/src/components/apps/app-frame.tsx:8-10]()
- [apps/x/packages/core/src/apps/server.ts:159-171]()
- [apps/x/packages/core/src/apps/server.ts:729-739]()
- [apps/x/packages/core/src/apps/server.ts:741-749]()

## Host API

The Host API provides a set of endpoints available to Rowboat Apps under the `/_rowboat/` path on their same-origin domain. These endpoints allow apps to interact with Rowboat's core functionalities, such as accessing data, using Composio tools, performing LLM generation, and running headless copilot agents. All non-GET requests to the Host API must include the `X-Rowboat-App: 1` header for anti-CSRF protection [apps/x/packages/core/src/apps/host-api.ts:48-52](), [apps/x/packages/core/src/runtime/assembly/skills/apps/skill.ts:60-62]().

### Capability Gate

Access to Host API functionalities is controlled by a capability gate. Each app's `rowboat-app.json` manifest must declare the capabilities it intends to use (e.g., `"llm"`, `"copilot"`, or Composio toolkit slugs). Requests for undeclared capabilities are rejected with a `403 capability_not_declared` error [apps/x/packages/core/src/apps/host-api.ts:57-64](), [apps/x/packages/core/src/runtime/assembly/skills/apps/skill.ts:46-49]().

### API Endpoints

The Host API exposes the following key endpoints:

*   **`/app`**: Provides basic information about the app, including its `name`, `version`, `folder`, `description`, and the current `theme` (`light` or `dark`) [apps/x/packages/core/src/runtime/assembly/skills/apps/skill.ts:65-68]().
*   **`/data/<path>`**: Allows apps to read and write files within their `data/` folder. Writes are atomic and contract-checked against `dataContracts` defined in the manifest [apps/x/packages/core/src/runtime/assembly/skills/apps/skill.ts:70-79]().
*   **`/tools/search`** and **`/tools/execute`**: These endpoints provide a pass-through to Composio tools. Apps can search for available tools and execute actions, provided they declare the corresponding Composio toolkit slug as a capability [apps/x/packages/core/src/apps/host-api.ts:86-138](), [apps/x/packages/core/src/runtime/assembly/skills/apps/skill.ts:84-94]().
*   **`/fetch`**: A proxy for making third-party HTTP requests. This endpoint includes SSRF guards to prevent access to internal network resources [apps/x/packages/core/src/apps/host-api.ts:141-150](), [apps/x/packages/core/src/runtime/assembly/skills/apps/skill.ts:97-102]().
*   **`/llm/generate`**: Allows apps to perform LLM text generation. This capability requires the `"llm"` declaration in the manifest and consumes the user's tokens [apps/x/packages/core/src/apps/host-api.ts:209-240](), [apps/x/packages/core/src/runtime/assembly/skills/apps/skill.ts:105-109]().
*   **`/copilot/run`**: Initiates a full headless agent run. This is a more resource-intensive operation than `llm/generate` and requires the `"copilot"` capability [apps/x/packages/core/src/apps/host-api.ts:242-280](), [apps/x/packages/core/src/runtime/assembly/skills/apps/skill.ts:112-117]().
*   **`/voice/tts`** and **`/voice/transcribe`**: Provides text-to-speech and audio transcription functionalities using Rowboat's voice stack. This requires the `"voice"` capability [apps/x/packages/core/src/apps/host-api.ts:282-333](), [apps/x/packages/core/src/runtime/assembly/skills/apps/skill.ts:120-137]().

#### Diagram: Host API Interaction

```mermaid
graph TD
    A[Rowboat App (in iframe)] --> B{HTTP Request to /_rowboat/*}
    B -- X-Rowboat-App: 1 Header --> C(Apps Server)
    C --> D{Host API Route Handler}
    D -- Check Manifest Capabilities --> E{Capability Declared?}
    E -- No --> F[403 capability_not_declared]
    E -- Yes --> G{API Endpoint Logic}
    G -- /app --> H[Return App Info]
    G -- /data/<path> --> I[Read/Write App Data (data/ folder)]
    G -- /tools/* --> J[Composio Client]
    G -- /fetch --> K[SSRF-Guarded Proxy Fetch]
    G -- /llm/generate --> L[LLM Generation Service]
    G -- /copilot/run --> M[Headless Agent Runtime]
    G -- /voice/* --> N[Voice Synthesis/Transcription Service]
```
Sources:
- [apps/x/packages/core/src/apps/host-api.ts:48-52]()
- [apps/x/packages/core/src/runtime/assembly/skills/apps/skill.ts:60-62]()
- [apps/x/packages/core/src/apps/host-api.ts:57-64]()
- [apps/x/packages/core/src/runtime/assembly/skills/apps/skill.ts:46-49]()
- [apps/x/packages/core/src/runtime/assembly/skills/apps/skill.ts:65-68]()
- [apps/x/packages/core/src/runtime/assembly/skills/apps/skill.ts:70-79]()
- [apps/x/packages/core/src/apps/host-api.ts:86-138]()
- [apps/x/packages/core/src/runtime/assembly/skills/apps/skill.ts:84-94]()
- [apps/x/packages/core/src/apps/host-api.ts:141-150]()
- [apps/x/packages/core/src/runtime/assembly/skills/apps/skill.ts:97-102]()
- [apps/x/packages/core/src/apps/host-api.ts:209-240]()
- [apps/x/packages/core/src/runtime/assembly/skills/apps/skill.ts:105-109]()
- [apps/x/packages/core/src/apps/host-api.ts:242-280]()
- [apps/x/packages/core/src/runtime/assembly/skills/apps/skill.ts:112-117]()
- [apps/x/packages/core/src/apps/host-api.ts:282-333]()
- [apps/x/packages/core/src/runtime/assembly/skills/apps/skill.ts:120-137]()

## App Agents

Rowboat Apps can include bundled background agents that run independently of the app's UI. These agents are defined in YAML files under the app's `agents/` directory and are materialized as disabled background tasks in the user's workspace (`~/.rowboat/bg-tasks/`) [apps/x/packages/core/src/apps/agents.ts:11-14]().

### Agent Definition

App agents are defined using the `AppAgentDefinitionSchema`, which specifies `name`, `instructions`, and optional `triggers` [apps/x/packages/core/src/apps/agents.ts:21-25](). They are initially `active: false` to ensure they don't run without user consent [apps/x/packages/core/src/apps/agents.ts:94]().

### Materialization and Sync

The `syncAppAgents` function is responsible for materializing and managing app agents. It reads agent definitions from the app's manifest and creates or updates corresponding background tasks. If an agent definition is removed from the manifest, the associated background task is deactivated (set to `active: false`) rather than deleted [apps/x/packages/core/src/apps/agents.ts:123-147](). When an app is uninstalled, `deleteAppAgents` removes all associated background tasks [apps/x/packages/core/src/apps/agents.ts:151-164]().

### Model Pinning

App agents do not specify their own models. Instead, when an agent is materialized, it pins the host's default model and provider. This ensures that the agent runs with a model configured by the user, preventing issues where the app author's preferred model might not be available or suitable for the user's environment [apps/x/packages/core/src/apps/agents.ts:98-111]().

#### Diagram: App Agent Lifecycle

```mermaid
graph TD
    A[App Developer] --> B(Define agent.yaml in apps/<slug>/agents/)
    B --> C(rowboat-app.json manifest lists agent.yaml)
    C --> D[User Installs/Updates App]
    D --> E(Apps Indexer)
    E -- Calls syncAppAgents() --> F(Materialize Agent)
    F -- Reads agent.yaml --> G{AppAgentDefinitionSchema}
    G -- Valid --> H(Create/Update BackgroundTask in ~/.rowboat/bg-tasks/<slug>/)
    H -- Sets active: false --> I(Agent Task Created/Updated)
    I -- Pins Host's Default Model --> I
    D -- User Uninstalls App --> J(Delete App Agents)
    J -- Calls deleteAppAgents() --> K(Remove BackgroundTask folder)
```
Sources:
- [apps/x/packages/core/src/apps/agents.ts:11-14]()
- [apps/x/packages/core/src/apps/agents.ts:21-25]()
- [apps/x/packages/core/src/apps/agents.ts:94]()
- [apps/x/packages/core/src/apps/agents.ts:123-147]()
- [apps/x/packages/core/src/apps/agents.ts:151-164]()
- [apps/x/packages/core/src/apps/agents.ts:98-111]()

## App Navigation Skill

The `app-navigation` skill allows agents to interact with the Rowboat application's UI and installed Mini Apps. This skill is crucial for enabling agents to "drive" the user's screen, providing a visual and interactive experience.

### Core Pattern: Show While Telling

The primary principle of the `app-navigation` skill is "show while telling." When a user asks a question about something within Rowboat, the agent should:
1.  Use `read-view` to navigate to the relevant view and retrieve its data.
2.  Answer concisely based on the returned data.
3.  If the user asks about a specific item, use `open-item` to display it on their screen and summarize its contents [apps/x/packages/core/src/runtime/assembly/skills/app-navigation/skill.ts:12-20]().

### Actions

The `app-navigation` skill provides several actions:

*   **`read-view`**: Reads the contents of a specified view (e.g., `email`, `bg-tasks`, `chat-history`, `apps`) and simultaneously navigates the user's screen to that view. It can also accept a `query` for searching within views like email [apps/x/packages/core/src/runtime/assembly/skills/app-navigation/skill.ts:28-49]().
*   **`open-item`**: Opens a specific item on the screen, such as an email thread (`email-thread`), a note (`note`), a background task (`bg-task`), or a chat session (`session`) [apps/x/packages/core/src/runtime/assembly/skills/app-navigation/skill.ts:53-58]().
*   **`open-view`**: Simply switches the user's screen to a specified view (e.g., `home`, `email`, `meetings`, `apps`) without retrieving data. This is used when the user explicitly asks to "go to" a view [apps/x/packages/core/src/runtime/assembly/skills/app-navigation/skill.ts:60-62]().
*   **`app-read-data`**: Reads data from an installed Rowboat App's `data/` folder. This is used to answer questions based on data maintained by apps [apps/x/packages/core/src/runtime/assembly/skills/app-navigation/skill.ts:71-72]().
*   **`app-navigation`**: Specifically for opening an installed app on the user's screen [apps/x/packages/core/src/runtime/assembly/skills/app-navigation/skill.ts:73]().
*   **`open-note`**: Opens a knowledge file in the editor, specified by its workspace-relative path [apps/x/packages/core/src/runtime/assembly/skills/app-navigation/skill.ts:83-85]().

### Screen Pointer Tool

During a screen-sharing session, the agent also has access to the `screen-pointer` tool. This tool allows the agent to place an animated pointer with an optional label on the user's shared screen. It's intended for indicating locations when a spatial reference is genuinely helpful, such as when the user asks "where/which one" [apps/x/packages/core/src/runtime/assembly/skills/app-navigation/skill.ts:89-95](), [apps/x/packages/core/src/runtime/tools/domains/screen-pointer.ts:11-15](). The `screen-pointer` tool can `point` at `x`/`y` coordinates (fractions of the screen) or `hide` the pointer [apps/x/packages/core/src/runtime/tools/domains/screen-pointer.ts:16-21](). It only works when a screen share is active [apps/x/packages/core/src/runtime/tools/domains/screen-pointer.ts:44-46]().

#### Diagram: App Navigation Skill Flow

```mermaid
graph TD
    A[User Query] --> B{Agent Decides to Drive App}
    B -- "What emails do I have?" --> C(read-view view: "email")
    C --> D[Rowboat UI Navigates to Email View]
    D --> E[Email Data Returned to Agent]
    E --> F(Agent Answers Concisely)
    F -- "Open the one from Arjun" --> G(open-item kind: "email-thread", threadId: "...")
    G --> H[Rowboat UI Opens Specific Email Thread]
    H --> I(Agent Summarizes Thread)

    B -- "Go to apps" --> J(open-view view: "apps")
    J --> K[Rowboat UI Navigates to Apps View]

    B -- "What data does App X have?" --> L(app-read-data appFolder: "app-x", file: "data.json")
    L --> M[Data from App X's data/ folder]
    M --> F

    B -- "Where is this on my screen?" (during screen share) --> N(screen-pointer action: "point", x: 0.5, y: 0.3, label: "Here")
    N --> O[Animated Pointer Appears on User's Screen]
```
Sources:
- [apps/x/packages/core/src/runtime/assembly/skills/app-navigation/skill.ts:12-20]()
- [apps/x/packages/core/src/runtime/assembly/skills/app-navigation/skill.ts:28-49]()
- [apps/x/packages/core/src/runtime/assembly/skills/app-navigation/skill.ts:53-58]()
- [apps/x/packages/core/src/runtime/assembly/skills/app-navigation/skill.ts:60-62]()
- [apps/x/packages/core/src/runtime/assembly/skills/app-navigation/skill.ts:71-72]()
- [apps/x/packages/core/src/runtime/assembly/skills/app-navigation/skill.ts:73]()
- [apps/x/packages/core/src/runtime/assembly/skills/app-navigation/skill.ts:83-85]()
- [apps/x/packages/core/src/runtime/assembly/skills/app-navigation/skill.ts:89-95]()
- [apps/x/packages/core/src/runtime/tools/domains/screen-pointer.ts:11-15]()
- [apps/x/packages/core/src/runtime/tools/domains/screen-pointer.ts:16-21]()
- [apps/x/packages/core/src/runtime/tools/domains/screen-pointer.ts:44-46]()

---

# Page: App Catalog and Publishing

# App Catalog and Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/renderer/src/components/apps/app-detail.tsx](apps/x/apps/renderer/src/components/apps/app-detail.tsx)
- [apps/x/apps/renderer/src/components/apps/apps-view.tsx](apps/x/apps/renderer/src/components/apps/apps-view.tsx)
- [apps/x/apps/renderer/src/components/apps/card-theme.ts](apps/x/apps/renderer/src/components/apps/card-theme.ts)
- [apps/x/apps/renderer/src/components/apps/catalog.tsx](apps/x/apps/renderer/src/components/apps/catalog.tsx)
- [apps/x/apps/renderer/src/components/apps/publish-dialog.tsx](apps/x/apps/renderer/src/components/apps/publish-dialog.tsx)
- [apps/x/apps/renderer/src/lib/pinned-apps.ts](apps/x/apps/renderer/src/lib/pinned-apps.ts)
- [apps/x/docs/apps-registry/.github/workflows/validate-and-merge.yml](apps/x/docs/apps-registry/.github/workflows/validate-and-merge.yml)
- [apps/x/docs/apps-registry/schema/registry-record.schema.json](apps/x/docs/apps-registry/schema/registry-record.schema.json)
- [apps/x/docs/publishing-apps.md](apps/x/docs/publishing-apps.md)
- [apps/x/packages/core/src/apps/github-auth.ts](apps/x/packages/core/src/apps/github-auth.ts)
- [apps/x/packages/core/src/apps/packager.ts](apps/x/packages/core/src/apps/packager.ts)
- [apps/x/packages/core/src/apps/publisher.ts](apps/x/packages/core/src/apps/publisher.ts)
- [apps/x/packages/core/src/apps/registry.ts](apps/x/packages/core/src/apps/registry.ts)
- [apps/x/packages/core/src/apps/stars.ts](apps/x/packages/core/src/apps/stars.ts)

</details>



This page details the Rowboat Mini App catalog, including how users discover, install, and manage apps, and how developers publish their apps to the catalog. It covers the user interface components like the Apps view, catalog and detail cards, and the functionality for starring and pinning apps. For developers, it explains the app packager, registry records, and the GitHub-authenticated publishing workflow.

## Apps View and Catalog

The "Apps" view in the Rowboat desktop application serves as the central hub for Mini Apps. It presents a user interface for browsing available applications, managing installed ones, and accessing app-specific details and actions.

The main Apps view is rendered by the `AppsView` component [apps/x/apps/renderer/src/components/apps/apps-view.tsx:1-293](). This component displays a grid of "My Apps" and includes a "Catalog" tab for discovering new applications.

### App Cards and Theming

Both installed apps and catalog entries are represented by interactive cards. These cards use a deterministic theming system to provide a consistent visual language. The `themeForIndex` and `patternFor` functions [apps/x/apps/renderer/src/components/apps/card-theme.ts:22-23]() assign an accent color and a background pattern based on the app's index or ID.

The CSS for these cards is embedded directly within `AppsView` [apps/x/apps/renderer/src/components/apps/apps-view.tsx:18-99](), defining variables for colors, shadows, borders, and patterns for both light and dark modes.

### Catalog Tab

The `CatalogTab` component [apps/x/apps/renderer/src/components/apps/catalog.tsx:134-426]() allows users to search the app registry, preview app details, and initiate installations.

#### App Preview and Capability Disclosure

Before installation, users are presented with an `InstallConfirmDialog` [apps/x/apps/renderer/src/components/apps/catalog.tsx:27-77]() which details the app's requested capabilities (e.g., `llm`, `copilot`, access to `gmail`, `calendar`) and any bundled background agents. This disclosure is crucial for user understanding of app permissions. The `capabilityDescription` function [apps/x/apps/renderer/src/components/apps/catalog.tsx:20-23]() provides human-readable explanations for these capabilities.

#### Background Agent Opt-in

After an app is installed, if it includes background agents, an `EnableAgentsDialog` [apps/x/apps/renderer/src/components/apps/catalog.tsx:81-131]() prompts the user to enable them. This dialog also allows the user to select a model for these agents, defaulting to the host-pinned model but offering an override.

### App Detail Panel

Clicking on an app card opens the `AppDetail` panel [apps/x/apps/renderer/src/components/apps/app-detail.tsx:20-322](). This panel provides comprehensive information about the app, including:
*   Manifest details (`app.manifest`).
*   A rendered README file (`readme`).
*   Status of bundled background agents, including their activity, last run time, and any errors.
*   Options to check for updates, perform updates, rollback to a previous version, or uninstall/delete the app.
*   Access to the publishing workflow for local apps.

The `AppDetail` component interacts with the main process via `window.ipc.invoke` calls to fetch app data (`apps:get`) [apps/x/apps/renderer/src/components/apps/app-detail.tsx:101](), manage background tasks (`bg-task:get`, `bg-task:patch`, `bg-task:run`) [apps/x/apps/renderer/src/components/apps/app-detail.tsx:109-110, 132, 139](), and perform app lifecycle actions (`apps:checkUpdate`, `apps:update`, `apps:rollback`, `apps:uninstall`, `apps:delete`) [apps/x/apps/renderer/src/components/apps/app-detail.tsx:48, 54, 74, 82, 89]().

### Stars and Pinned Apps

Users can "star" apps, which corresponds to starring the app's GitHub repository. This functionality is handled by the `stars.ts` module [apps/x/packages/core/src/apps/stars.ts:1-108](). Star counts are fetched from the GitHub API and cached to avoid rate limits [apps/x/packages/core/src/apps/stars.ts:9-10, 46-70](). The `setStar` function [apps/x/packages/core/src/apps/stars.ts:92-108]() allows users to star or unstar a repository, requiring GitHub authentication.

Apps can also be "pinned" to the navigation sidebar. This is a local UI preference stored in `localStorage` [apps/x/apps/renderer/src/lib/pinned-apps.ts:5-39](). The `getPinnedApps`, `pinApp`, and `unpinApp` functions manage this state, and a `PINNED_APPS_CHANGED_EVENT` is dispatched to keep UI components in sync.

```mermaid
graph TD
    A[AppsView] --> B{My Apps Grid};
    A --> C{Catalog Tab};
    B --> D[App Card];
    C --> E[Catalog Entry Card];
    D --> F[AppDetail Panel];
    E --> F;
    F --> G[Background Agent Toggles];
    F --> H[Update/Rollback/Uninstall Actions];
    F --> I[Publish Dialog];
    C --> J[InstallConfirmDialog];
    J --> K[EnableAgentsDialog];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: App Catalog User Interface Flow**

Sources:
- [apps/x/apps/renderer/src/components/apps/apps-view.tsx:1-293]()
- [apps/x/apps/renderer/src/components/apps/catalog.tsx:134-426]()
- [apps/x/apps/renderer/src/components/apps/catalog.tsx:27-77]()
- [apps/x/apps/renderer/src/components/apps/catalog.tsx:20-23]()
- [apps/x/apps/renderer/src/components/apps/catalog.tsx:81-131]()
- [apps/x/apps/renderer/src/components/apps/app-detail.tsx:20-322]()
- [apps/x/apps/renderer/src/components/apps/app-detail.tsx:101]()
- [apps/x/apps/renderer/src/components/apps/app-detail.tsx:109-110]()
- [apps/x/apps/renderer/src/components/apps/app-detail.tsx:132]()
- [apps/x/apps/renderer/src/components/apps/app-detail.tsx:139]()
- [apps/x/apps/renderer/src/components/apps/app-detail.tsx:48]()
- [apps/x/apps/renderer/src/components/apps/app-detail.tsx:54]()
- [apps/x/apps/renderer/src/components/apps/app-detail.tsx:74]()
- [apps/x/apps/renderer/src/components/apps/app-detail.tsx:82]()
- [apps/x/apps/renderer/src/components/apps/app-detail.tsx:89]()
- [apps/x/packages/core/src/apps/stars.ts:1-108]()
- [apps/x/packages/core/src/apps/stars.ts:9-10]()
- [apps/x/packages/core/src/apps/stars.ts:46-70]()
- [apps/x/packages/core/src/apps/stars.ts:92-108]()
- [apps/x/apps/renderer/src/lib/pinned-apps.ts:5-39]()
- [apps/x/apps/renderer/src/components/apps/card-theme.ts:22-23]()
- [apps/x/apps/renderer/src/components/apps/apps-view.tsx:18-99]()

## App Packager

The app packager is responsible for creating the `.rowboat-app` bundle, which is a ZIP file containing the app's manifest, static files, and agent definitions. This process is critical for ensuring that only necessary and safe files are included in the distributable package.

The `packageApp` function [apps/x/packages/core/src/apps/packager.ts:63-120]() in `packager.ts` performs the following steps:
1.  **Manifest Validation**: Reads and parses `rowboat-app.json` using `RowboatAppManifestSchema` [apps/x/packages/core/src/apps/packager.ts:68-73](). It also verifies the existence of the entry file specified in the manifest [apps/x/packages/core/src/apps/packager.ts:75-78]().
2.  **File Collection (Allowlist)**: Recursively collects files from `dist/` and `defaults/` directories, and specifically listed agent files from `agents/` [apps/x/packages/core/src/apps/packager.ts:82-93](). It explicitly excludes sensitive files and directories like `src/`, `node_modules/`, `data/`, and dotfiles to prevent accidental data leakage [apps/x/docs/publishing-apps.md:20-22](). Symbolic links are skipped with a warning [apps/x/packages/core/src/apps/packager.ts:35-37]().
3.  **ZIP Creation**: Creates a ZIP archive (`.rowboat-app`) containing the collected files in sorted path order for determinism [apps/x/packages/core/src/apps/packager.ts:95-100]().
4.  **SHA-256 Hashing**: Computes the SHA-256 hash of the generated ZIP file [apps/x/packages/core/src/apps/packager.ts:103-111]().

The bundle format requires two assets for each release: the `.rowboat-app` bundle and a standalone `rowboat-app.json` manifest [apps/x/docs/publishing-apps.md:31-38]().

Sources:
- [apps/x/packages/core/src/apps/packager.ts:63-120]()
- [apps/x/packages/core/src/apps/packager.ts:68-73]()
- [apps/x/packages/core/src/apps/packager.ts:75-78]()
- [apps/x/packages/core/src/apps/packager.ts:82-93]()
- [apps/x/docs/publishing-apps.md:20-22]()
- [apps/x/packages/core/src/apps/packager.ts:35-37]()
- [apps/x/packages/core/src/apps/packager.ts:95-100]()
- [apps/x/packages/core/src/apps/packager.ts:103-111]()
- [apps/x/docs/publishing-apps.md:31-38]()

## Registry Records and GitHub-Auth Publishing Workflow

The publishing workflow allows developers to make their Mini Apps available in the Rowboat catalog. This process is guided and resumable, persisting its state to `.rowboat-publish.json` [apps/x/packages/core/src/apps/publisher.ts:19-21]().

### GitHub Authentication

Publishing requires GitHub authentication via the OAuth device flow [apps/x/packages/core/src/apps/github-auth.ts:6-8](). The `github-auth.ts` module handles this process:
*   `startDeviceFlow()` [apps/x/packages/core/src/apps/github-auth.ts:61-83]() initiates the device flow, returning a user code and verification URI.
*   `pollDeviceFlow()` [apps/x/packages/core/src/apps/github-auth.ts:91-149]() periodically checks for authorization completion, respecting GitHub's rate limits and interval requirements [apps/x/packages/core/src/apps/github-auth.ts:108-112]().
*   The obtained token is stored securely, potentially encrypted by the Electron main process's `safeStorage` [apps/x/packages/core/src/apps/github-auth.ts:13-20]().

The `PublishDialog` component [apps/x/apps/renderer/src/components/apps/publish-dialog.tsx:10-20]() in the renderer manages the UI for this authentication flow, displaying the user code and polling status.

### Publishing Steps

The `publisher.ts` module [apps/x/packages/core/src/apps/publisher.ts:1-452]() orchestrates the publishing process, which involves several steps:

1.  **Preflight (`preflight`)**:
    *   Validates the `rowboat-app.json` manifest [apps/x/packages/core/src/apps/publisher.ts:86-94]().
    *   Checks for a valid package name [apps/x/packages/core/src/apps/publisher.ts:95]().
    *   Ensures the app's entry file exists [apps/x/packages/core/src/apps/publisher.ts:96-97]().
    *   Verifies GitHub sign-in [apps/x/packages/core/src/apps/publisher.ts:99-100]().
    *   For a first publish, it checks if the app name is already registered [apps/x/packages/core/src/apps/publisher.ts:102-104]().

2.  **Packaging (`packageApp`)**: The app is packaged into a `.rowboat-app` bundle as described above.

3.  **GitHub Repository Creation (First Publish)**:
    *   A public GitHub repository is created under the publisher's account.
    *   Source files (excluding sensitive ones) are collected using `collectSourceFiles` [apps/x/packages/core/src/apps/publisher.ts:115-124]() and pushed to the new repository.
    *   A `README.md` and `LICENSE` (MIT) are generated if not present [apps/x/packages/core/src/apps/publisher.ts:128-159]().

4.  **Release Creation**: A new GitHub release is created with a tag matching `v<version>` from the manifest [apps/x/docs/publishing-apps.md:42-43]().

5.  **Asset Upload**: Both the `.rowboat-app` bundle and the standalone `rowboat-app.json` manifest are uploaded as release assets [apps/x/docs/publishing-apps.md:31-38]().

6.  **Registry Record Submission**:
    *   A registry record (`apps/<name>.json`) is created in the `rowboatlabs/apps-registry` repository [apps/x/docs/publishing-apps.md:45-58]().
    *   This record contains metadata like `name`, `owner`, `repo`, `description`, and `iconUrl`.
    *   The in-app publisher automatically opens a pull request to the registry.

### Registry Validation and Auto-Merge

The `rowboatlabs/apps-registry` repository uses a GitHub Actions workflow (`validate-and-merge.yml`) [apps/x/docs/apps-registry/.github/workflows/validate-and-merge.yml:1-102]() to validate and auto-merge publishing pull requests. This workflow performs several checks:
*   **Diff Validation**: Ensures the PR adds exactly one file under `apps/` [apps/x/docs/apps-registry/.github/workflows/validate-and-merge.yml:39-47]().
*   **Filename and Name Validation**: Verifies the filename matches `<name>.json` and the name adheres to package naming conventions [apps/x/docs/apps-registry/.github/workflows/validate-and-merge.yml:49-52]().
*   **Schema and Content Validation**: Checks the record against `registry-record.schema.json` and ensures `record.name` matches the filename [apps/x/docs/apps-registry/.github/workflows/validate-and-merge.yml:54-58]().
*   **Owner and Permissions**: Confirms `record.owner` matches the PR author and that the author has push/admin access to the specified `repo` [apps/x/docs/apps-registry/.github/workflows/validate-and-merge.yml:60-74]().
*   **Uniqueness**: Ensures the app name is not already taken or retired [apps/x/docs/apps-registry/.github/workflows/validate-and-merge.yml:64-66]().
*   **Release Asset Existence**: Verifies that the latest release on the specified GitHub repository contains the `.rowboat-app` bundle [apps/x/docs/apps-registry/.github/workflows/validate-and-merge.yml:76-78]().

Upon successful validation, the PR is auto-merged; otherwise, it is closed with a `rejected: <code>` comment [apps/x/docs/apps-registry/.github/workflows/validate-and-merge.yml:82-102]().

### Updating Published Apps

For already published apps, the `PublishDialog` [apps/x/apps/renderer/src/components/apps/publish-dialog.tsx:10-20]() switches to an "UPDATE" path. This involves bumping the version (patch, minor, or major increment) [apps/x/apps/renderer/src/components/apps/publish-dialog.tsx:26, 149-152]() and creating a new release on the existing repository, without re-registering with the catalog.

```mermaid
graph TD
    U[User Initiates Publish] --> PD[PublishDialog];
    PD --> A{GitHub Auth?};
    A -- No --> B[Start Device Flow];
    B --> C[User Enters Code on GitHub];
    C --> D[Poll for Authorization];
    D -- Authorized --> E[Publish Confirmed];
    A -- Yes --> E;
    E --> F[Preflight Checks];
    F -- Success --> G[Package App];
    G --> H{First Publish?};
    H -- Yes --> I[Create GitHub Repo];
    I --> J[Push Source Files];
    H -- No --> K[Version Bump];
    J --> L[Create GitHub Release];
    K --> L;
    L --> M[Upload Bundle & Manifest Assets];
    M --> N{First Publish?};
    N -- Yes --> O[Submit Registry PR];
    N -- No --> P[Publish Update Complete];
    O --> Q[Registry Validation Workflow];
    Q -- Valid --> R[Auto-Merge PR];
    Q -- Invalid --> S[Close PR with Error];
    R --> T[App Listed in Catalog];
    S --> U;
    T --> P;
    P --> V[Publish Complete];

    style U fill:#ace,stroke:#333,stroke-width:2px
    style PD fill:#f9f,stroke:#333,stroke-width:2px
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#f9f,stroke:#333,stroke-width:2px
    style O fill:#f9f,stroke:#333,stroke-width:2px
    style P fill:#f9f,stroke:#333,stroke-width:2px
    style Q fill:#f9f,stroke:#333,stroke-width:2px
    style R fill:#f9f,stroke:#333,stroke-width:2px
    style S fill:#f9f,stroke:#333,stroke-width:2px
    style T fill:#f9f,stroke:#333,stroke-width:2px
    style V fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: App Publishing Workflow**

Sources:
- [apps/x/packages/core/src/apps/publisher.ts:19-21]()
- [apps/x/packages/core/src/apps/github-auth.ts:6-8]()
- [apps/x/packages/core/src/apps/github-auth.ts:61-83]()
- [apps/x/packages/core/src/apps/github-auth.ts:91-149]()
- [apps/x/packages/core/src/apps/github-auth.ts:108-112]()
- [apps/x/packages/core/src/apps/github-auth.ts:13-20]()
- [apps/x/apps/renderer/src/components/apps/publish-dialog.tsx:10-20]()
- [apps/x/packages/core/src/apps/publisher.ts:1-452]()
- [apps/x/packages/core/src/apps/publisher.ts:86-94]()
- [apps/x/packages/core/src/apps/publisher.ts:95]()
- [apps/x/packages/core/src/apps/publisher.ts:96-97]()
- [apps/x/packages/core/src/apps/publisher.ts:99-100]()
- [apps/x/packages/core/src/apps/publisher.ts:102-104]()
- [apps/x/packages/core/src/apps/publisher.ts:115-124]()
- [apps/x/packages/core/src/apps/publisher.ts:128-159]()
- [apps/x/docs/publishing-apps.md:42-43]()
- [apps/x/docs/publishing-apps.md:31-38]()
- [apps/x/docs/publishing-apps.md:45-58]()
- [apps/x/docs/apps-registry/.github/workflows/validate-and-merge.yml:1-102]()
- [apps/x/docs/apps-registry/.github/workflows/validate-and-merge.yml:39-47]()
- [apps/x/docs/apps-registry/.github/workflows/validate-and-merge.yml:49-52]()
- [apps/x/docs/apps-registry/.github/workflows/validate-and-merge.yml:54-58]()
- [apps/x/docs/apps-registry/.github/workflows/validate-and-merge.yml:60-74]()
- [apps/x/docs/apps-registry/.github/workflows/validate-and-merge.yml:64-66]()
- [apps/x/docs/apps-registry/.github/workflows/validate-and-merge.yml:76-78]()
- [apps/x/docs/apps-registry/.github/workflows/validate-and-merge.yml:82-102]()
- [apps/x/apps/renderer/src/components/apps/publish-dialog.tsx:10-20]()
- [apps/x/apps/renderer/src/components/apps/publish-dialog.tsx:26]()
- [apps/x/apps/renderer/src/components/apps/publish-dialog.tsx:149-152]()

---

# Page: Configuration, Account and Telemetry

# Configuration, Account and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/ANALYTICS.md](apps/x/ANALYTICS.md)
- [apps/x/apps/renderer/src/hooks/useAnalyticsIdentity.ts](apps/x/apps/renderer/src/hooks/useAnalyticsIdentity.ts)
- [apps/x/apps/renderer/src/lib/analytics.ts](apps/x/apps/renderer/src/lib/analytics.ts)
- [apps/x/packages/core/src/analytics/model-providers.ts](apps/x/packages/core/src/analytics/model-providers.ts)
- [apps/x/packages/core/src/analytics/posthog.ts](apps/x/packages/core/src/analytics/posthog.ts)
- [apps/x/packages/core/src/analytics/usage.ts](apps/x/packages/core/src/analytics/usage.ts)
- [apps/x/packages/core/src/background-tasks/scheduler.ts](apps/x/packages/core/src/background-tasks/scheduler.ts)
- [apps/x/packages/core/src/config/config.ts](apps/x/packages/core/src/config/config.ts)
- [apps/x/packages/core/src/config/strictness_analyzer.ts](apps/x/packages/core/src/config/strictness_analyzer.ts)
- [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts](apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts)

</details>



This page provides a high-level overview of how Rowboat X manages its configuration, user accounts, billing, and analytics. It covers the workspace directory structure, various configuration files, and the telemetry system used for understanding application usage and performance. Detailed information on each topic is available in linked child pages.

## Workspace and Config Files

Rowboat X stores all user-specific data and configuration within a local workspace, by default located at `~/.rowboat/`. This directory can be customized via the `ROWBOAT_WORKDIR` environment variable [apps/x/packages/core/src/config/config.ts:5-23](). The application ensures the necessary subdirectories, such as `config/`, `agents/`, and `knowledge/`, exist on startup [apps/x/packages/core/src/config/config.ts:25-32]().

The `config/` subdirectory houses various JSON files that control different aspects of the application, including AI model settings (`models.json`), tool integrations (`mcp.json`, `composio.json`), note creation strictness (`note_creation.json`), and application-specific preferences (`app_settings.json`). Default configurations are created if they don't exist, for example, `note_creation.json` is initialized with a "medium" strictness [apps/x/packages/core/src/config/config.ts:38-41]() and `gmail_sync.json` with a default email backfill limit [apps/x/packages/core/src/config/config.ts:48-53]().

For details on the workspace layout, specific configuration files, and security settings, see [Workspace and Config Files](#9.1).

**Workspace Directory Layout**

```mermaid
graph TD
    WorkDir["~/.rowboat/ (WorkDir)"]
    subgraph "Configuration"
        ConfigDir["config/"]
        ModelsJson["models.json"]
        McpJson["mcp.json"]
        ComposioJson["composio.json"]
        NoteCreationJson["note_creation.json"]
        AppSettingsJson["app_settings.json"]
        GmailSyncJson["gmail_sync.json"]
        ChromePluginJson["chrome-plugin.json"]
    end
    subgraph "Data"
        AgentsDir["agents/"]
        KnowledgeDir["knowledge/"]
        RunsDir["runs/"]
        ChromeSyncDir["chrome_sync/"]
    end

    WorkDir --> ConfigDir
    WorkDir --> AgentsDir
    WorkDir --> KnowledgeDir
    WorkDir --> RunsDir
    WorkDir --> ChromeSyncDir

    ConfigDir --> ModelsJson
    ConfigDir --> McpJson
    ConfigDir --> ComposioJson
    ConfigDir --> NoteCreationJson
    ConfigDir --> AppSettingsJson
    ConfigDir --> GmailSyncJson
    ConfigDir --> ChromePluginJson
```
Sources: [apps/x/packages/core/src/config/config.ts:5-57](), [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:14-15]()

## Account, Billing and Credits

Rowboat X integrates with a billing service to manage user accounts, hosted model credits, and subscription plans. The application handles events related to credit exhaustion and displays appropriate billing error dialogs to the user. User account settings and billing information are accessible through the application's UI. The `oauth-client.ts` utility manages OAuth 2.0 with PKCE for secure service connections, including token exchanges and dynamic client registration [apps/x/packages/core/src/auth/oauth-client.ts:97-121](). The `getAccessToken` function is responsible for resolving Rowboat provider tokens and handling background refreshes [apps/x/packages/core/src/auth/tokens.ts:44-62]().

For a detailed explanation of Rowboat accounts, billing mechanisms, credit management, and the user interface for account settings, refer to [Account, Billing and Credits](#9.2).

## Analytics and Telemetry

Rowboat X uses PostHog for analytics and telemetry, capturing events related to LLM token usage, identity, and authentication. The system ensures that events from both the renderer (`posthog-js`) and main (`posthog-node`) processes are attributed to the same user by sharing a stable `distinct_id` derived from an `installationId` stored in `~/.rowboat/config/installation.json` [apps/x/ANALYTICS.md:5-8]().

Upon Rowboat sign-in, `posthog.identify(rowboatUserId)` is called in both processes to link anonymous events to the identified user, and `alias()` is used to retroactively connect historical anonymous events [apps/x/ANALYTICS.md:9-13](). On every app startup, the main process re-identifies the user if Rowboat tokens exist, ensuring person properties like plan and status are refreshed [apps/x/ANALYTICS.md:14-16]().

All PostHog events automatically include `app_version` and `platform: 'desktop'` [apps/x/ANALYTICS.md:19-20](). LLM usage is captured with detailed properties such as `use_case`, `sub_use_case`, `agent_name`, `model`, `provider`, and token counts (`input_tokens`, `output_tokens`, `total_tokens`) [apps/x/ANALYTICS.md:21-37](). The `captureLlmUsage` function maps provider instance IDs to their flavors for consistent reporting [apps/x/packages/core/src/analytics/usage.ts:28-33]().

**Analytics Event Flow**

```mermaid
graph TD
    UserAction["User Action in App"] --> RendererProcess["Renderer Process (posthog-js)"]
    AgentExecution["Agent Execution / LLM Call"] --> MainProcess["Main Process (posthog-node)"]

    subgraph "Identity Management"
        InstallationId["~/.rowboat/config/installation.json (installationId)"]
        AnonymousDistinctId["Anonymous distinct_id"]
        RowboatSignIn["Rowboat Sign-in (oauth:didConnect)"]
        RowboatUserId["Rowboat User ID"]
    end

    InstallationId --> AnonymousDistinctId
    AnonymousDistinctId --> RendererProcess
    AnonymousDistinctId --> MainProcess

    RowboatSignIn --> RowboatUserId
    RowboatUserId --> IdentifyRenderer["posthog.identify(userId) in Renderer"]
    RowboatUserId --> IdentifyMain["posthog.identify(userId) in Main"]
    IdentifyMain --> AliasCall["posthog.alias()"]

    RendererProcess --> CaptureEventRenderer["posthog.capture()"]
    MainProcess --> CaptureEventMain["posthog.capture()"]

    CaptureEventRenderer --> PostHogServer["PostHog Server"]
    CaptureEventMain --> PostHogServer

    subgraph "LLM Usage Reporting"
        LlmCall["LLM Call"]
        CaptureLlmUsage["captureLlmUsage()"]
        UseCase["use_case"]
        SubUseCase["sub_use_case"]
        AgentName["agent_name"]
        Model["model"]
        ProviderId["provider (instance ID)"]
        ProviderFlavor["provider (flavor)"]
        TokenCounts["input_tokens, output_tokens, total_tokens"]
    end

    LlmCall --> CaptureLlmUsage
    CaptureLlmUsage --> UseCase
    CaptureLlmUsage --> SubUseCase
    CaptureLlmUsage --> AgentName
    CaptureLlmUsage --> Model
    CaptureLlmUsage --> ProviderId
    ProviderId --maps to--> ProviderFlavor
    CaptureLlmUsage --> TokenCounts
    CaptureLlmUsage --> CaptureEventMain
```
Sources: [apps/x/ANALYTICS.md:1-76](), [apps/x/packages/core/src/analytics/posthog.ts:1-134](), [apps/x/apps/renderer/src/lib/analytics.ts:1-24](), [apps/x/apps/renderer/src/hooks/useAnalyticsIdentity.ts:1-89](), [apps/x/packages/core/src/analytics/usage.ts:23-48](), [apps/x/packages/core/src/analytics/model-providers.ts:48-51]()

For a comprehensive overview of the analytics wiring, event taxonomy, identity management, and reporting, see [Analytics and Telemetry](#9.3).

---

# Page: Workspace and Config Files

# Workspace and Config Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/main/src/login_item.ts](apps/x/apps/main/src/login_item.ts)
- [apps/x/packages/core/src/background-tasks/scheduler.ts](apps/x/packages/core/src/background-tasks/scheduler.ts)
- [apps/x/packages/core/src/config/app_settings.ts](apps/x/packages/core/src/config/app_settings.ts)
- [apps/x/packages/core/src/config/config.ts](apps/x/packages/core/src/config/config.ts)
- [apps/x/packages/core/src/config/security.ts](apps/x/packages/core/src/config/security.ts)
- [apps/x/packages/core/src/config/strictness_analyzer.ts](apps/x/packages/core/src/config/strictness_analyzer.ts)
- [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts](apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts)
- [apps/x/packages/core/src/knowledge/file-lock.ts](apps/x/packages/core/src/knowledge/file-lock.ts)
- [apps/x/packages/core/src/workspace/wiki-link-rewrite.ts](apps/x/packages/core/src/workspace/wiki-link-rewrite.ts)
- [apps/x/packages/core/src/workspace/workspace.ts](apps/x/packages/core/src/workspace/workspace.ts)

</details>



This page details the structure and contents of the Rowboat workspace directory, typically located at `~/.rowboat`. It covers the various configuration files that govern Rowboat's behavior, including model settings, integration configurations, application-specific settings, remote configurations, environment variables, and security policies. Understanding these files is crucial for customizing and troubleshooting Rowboat.

## Workspace Directory Layout

The Rowboat workspace is a local directory where all user-specific data, configurations, and knowledge graph components are stored. By default, this directory is `~/.rowboat` [apps/x/packages/core/src/config/config.ts:8-8] but can be overridden by the `ROWBOAT_WORKDIR` environment variable [apps/x/packages/core/src/config/config.ts:6-6]. The `WorkDir` constant [apps/x/packages/core/src/config/config.ts:23-23] in `@x/core` resolves this path.

Upon initialization, Rowboat ensures the existence of several subdirectories within the workspace [apps/x/packages/core/src/config/config.ts:25-32] to organize its data:

*   `agents`: Stores agent-related configurations and data.
*   `config`: Contains various JSON configuration files for different Rowboat features.
*   `knowledge`: Houses the local Markdown knowledge graph, including synced emails and captured web pages.
*   `skills`: Stores definitions and data for Rowboat's skills.
*   `chrome_sync`: Used by the Chrome extension server to store captured web pages [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:13-13].

### Workspace Path Resolution

The `resolveWorkspacePath` function [apps/x/packages/core/src/workspace/workspace.ts:41-52]() is responsible for converting relative paths to absolute paths within the workspace, ensuring that all file operations remain within the defined workspace boundary. It also includes checks to prevent path traversal vulnerabilities [apps/x/packages/core/src/workspace/workspace.ts:22-33]().

```mermaid
graph TD
    A[User Input Path] --> B{Is ROWBOAT_WORKDIR set?};
    B -- Yes --> C[Expand ROWBOAT_WORKDIR];
    B -- No --> D[Use ~/.rowboat];
    C --> E[WorkDir];
    D --> E;
    E --> F{ensureDirs()};
    E --> G{ensureDefaultConfigs()};
    F --> F1[Create agents/];
    F --> F2[Create config/];
    F --> F3[Create knowledge/];
    F --> F4[Create skills/];
    G --> G1[Create config/note_creation.json];
    G --> G2[Create config/gmail_sync.json];
    E --> H[resolveWorkspacePath(relPath)];
    H --> I{assertSafeRelPath(relPath)};
    I -- Valid --> J[path.resolve(WorkDir, relPath)];
    J --> K{Check boundary};
    K -- In boundary --> L[Absolute Workspace Path];
    K -- Out of boundary --> M[Error: "Path outside workspace boundary"];
```
Sources:
- [apps/x/packages/core/src/config/config.ts:1-68]()
- [apps/x/packages/core/src/workspace/workspace.ts:1-7]()
- [apps/x/packages/core/src/workspace/workspace.ts:41-52]()
- [apps/x/packages/core/src/workspace/workspace.ts:22-33]()
- [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:13-13]()

## Configuration Modules

Rowboat uses several JSON files within the `config` subdirectory of the workspace to manage various settings. These files are typically created with default values if they don't exist [apps/x/packages/core/src/config/config.ts:34-54]().

### `note_creation.json`

This file configures the strictness level for note creation, particularly for synced content like emails. It contains a `strictness` field (e.g., "medium", "low", "high") and a `configured` boolean indicating if the user has explicitly set this preference [apps/x/packages/core/src/config/config.ts:38-40]().

The `NoteCreationStrictness` type defines the possible values for strictness. The `setStrictnessAndMarkConfigured` function [apps/x/packages/core/src/config/note_creation_config.ts:20-30]() updates this setting, and `isStrictnessConfigured` [apps/x/packages/core/src/config/note_creation_config.ts:32-34]() checks if it has been set by the user.

The `strictness_analyzer.ts` module [apps/x/packages/core/src/config/strictness_analyzer.ts:1-479]() analyzes incoming emails to recommend a strictness level based on the user's email patterns (e.g., number of newsletters, automated emails, consumer service emails). This analysis helps in determining how aggressively Rowboat should create notes from email content.

### `gmail_sync.json`

This file stores settings related to Gmail synchronization, such as `maxEmails`, which defines the maximum number of emails to backfill during the initial sync [apps/x/packages/core/src/config/config.ts:51-51]().

### `models.json`

(Content not provided, but inferred from context) This file is expected to define the configuration for various AI models used by Rowboat, including their providers, API keys, and default settings.

### `mcp.json`

(Content not provided, but inferred from context) This file likely configures the MCP (Multi-Agent Communication Protocol) server connections and tool discovery settings.

### `composio.json`

(Content not provided, but inferred from context) This file is expected to store configurations related to the Composio integration, which provides access to a catalog of tools.

### `tags`

(Content not provided, but inferred from context) This is likely a directory or file that stores user-defined tags for organizing knowledge graph entries.

### `chrome-plugin.json`

This file stores configuration for the Chrome extension integration, including `mode` (e.g., "all", "ask"), `whitelist`, `blacklist` for URLs, and an `enabled` flag [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:16-21](). The `loadConfig` and `saveConfig` functions [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:171-185]() manage reading and writing this configuration.

Sources:
- [apps/x/packages/core/src/config/config.ts:34-54]()
- [apps/x/packages/core/src/config/config.ts:38-40]()
- [apps/x/packages/core/src/config/note_creation_config.ts:20-30]()
- [apps/x/packages/core/src/config/note_creation_config.ts:32-34]()
- [apps/x/packages/core/src/config/strictness_analyzer.ts:1-479]()
- [apps/x/packages/core/src/config/config.ts:51-51]()
- [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:16-21]()
- [apps/x/packages/core/src/knowledge/chrome-extension/server/server.ts:171-185]()

## Application Settings (`app_settings.json`)

The `app_settings.json` file, located at `~/.rowboat/config/app_settings.json` [apps/x/packages/core/src/config/app_settings.ts:5-5](), stores various application-specific settings.

Key settings include:

*   `loginItemRegistered`: A boolean indicating if the app has registered itself as an OS login item [apps/x/packages/core/src/config/app_settings.ts:9-14]().
*   `loginItemRegisteredV2`: (Windows only) Indicates if the login item has been registered via the version-agnostic Squirrel stub launcher [apps/x/packages/core/src/config/app_settings.ts:15-21](). This addresses issues with older Windows builds launching outdated versions after updates.
*   `quickAskShortcut`: A string defining a custom global shortcut for the Quick Ask feature (e.g., "Control+Alt+K") [apps/x/packages/core/src/config/app_settings.ts:22-28]().

The `loadAppSettings` function [apps/x/packages/core/src/config/app_settings.ts:31-42]() reads these settings, while `saveAppSettings` [apps/x/packages/core/src/config/app_settings.ts:44-51]() merges and writes updates to the file. The `ensureLoginItemRegistration` function [apps/x/apps/main/src/login_item.ts:91-121]() handles the logic for setting up login items, including platform-specific considerations for Windows.

Sources:
- [apps/x/packages/core/src/config/app_settings.ts:5-5]()
- [apps/x/packages/core/src/config/app_settings.ts:9-14]()
- [apps/x/packages/core/src/config/app_settings.ts:15-21]()
- [apps/x/packages/core/src/config/app_settings.ts:22-28]()
- [apps/x/packages/core/src/config/app_settings.ts:31-42]()
- [apps/x/packages/core/src/config/app_settings.ts:44-51]()
- [apps/x/apps/main/src/login_item.ts:91-121]()

## Remote Configuration

(Content not explicitly provided, but inferred from general system architecture) Rowboat may support remote configuration, allowing certain settings to be managed and updated from a central service. This could involve fetching JSON files from a URL or using a dedicated API.

## Environment Variables

Environment variables play a crucial role in configuring Rowboat, especially for development and deployment scenarios.

*   `ROWBOAT_WORKDIR`: Overrides the default workspace directory (`~/.rowboat`) [apps/x/packages/core/src/config/config.ts:6-6](). This is particularly useful for standalone pipelines or testing environments.
*   API Keys: Environment variables are commonly used to store sensitive API keys for various services (e.g., OpenAI, Google API keys) to avoid hardcoding them in configuration files.

## Security and Strictness Settings

Rowboat implements security measures to control the execution of commands and file system access, primarily through the `security.json` file located at `~/.rowboat/config/security.json` [apps/x/packages/core/src/config/security.ts:6-6]().

### `security.json`

This file defines:

*   `allowedCommands`: A list of shell commands that Rowboat agents are permitted to execute [apps/x/packages/core/src/config/security.ts:58-59](). A default allow list is provided [apps/x/packages/core/src/config/security.ts:8-42]().
*   `allowedFileAccess`: A list of `FileAccessGrant` objects, each specifying an `operation` (e.g., "read", "write", "delete") and a `pathPrefix` that agents are allowed to access [apps/x/packages/core/src/config/security.ts:45-50]().

The `ensureSecurityConfig` [apps/x/packages/core/src/config/security.ts:104-114]() and `ensureSecurityConfigSync` [apps/x/packages/core/src/config/security.ts:119-127]() functions ensure this file exists with default values if not present. Functions like `addToSecurityConfig` [apps/x/packages/core/src/config/security.ts:56-74]() and `addFileAccessGrant` [apps/x/packages/core/src/config/security.ts:76-98]() allow programmatic modification of these lists, while `readSecurityConfig` [apps/x/packages/core/src/config/security.ts:208-215]() reads the current configuration. Caching mechanisms are used to optimize access to these settings [apps/x/packages/core/src/config/security.ts:53-55]().

### Strictness Settings for Note Creation

As mentioned earlier, `note_creation.json` [apps/x/packages/core/src/config/config.ts:36-42]() controls the strictness of note creation, which can be considered a security or privacy setting. A higher strictness level means fewer notes are automatically generated, reducing the risk of sensitive information being inadvertently captured into the knowledge graph.

### File Locking

Rowboat employs a file locking mechanism, `withFileLock` [apps/x/packages/core/src/knowledge/file-lock.ts:3-18](), to prevent race conditions and ensure data integrity when multiple asynchronous operations attempt to modify the same file, particularly within the knowledge graph. This is crucial for operations like rewriting wiki links during file renames [apps/x/packages/core/src/workspace/workspace.ts:8-8]().

```mermaid
graph TD
    A[Agent/System Action] --> B{Request Command Execution or File Access};
    B --> C[Check security.json];
    C -- Command --> C1{Is command in allowedCommands?};
    C -- File Access --> C2{Is operation/pathPrefix in allowedFileAccess?};
    C1 -- Yes --> D[Execute Command];
    C1 -- No --> E[Deny Execution];
    C2 -- Yes --> F[Perform File Operation];
    C2 -- No --> G[Deny File Access];

    H[Email Ingestion] --> I[Analyze Email Content];
    I --> J{Consult note_creation.json strictness};
    J -- "Strictness: high" --> K[Create fewer notes];
    J -- "Strictness: low" --> L[Create more notes];

    M[File Modification Request] --> N{Acquire File Lock via withFileLock()};
    N -- Lock Acquired --> O[Perform Modification];
    O --> P[Release File Lock];
    N -- Lock Unavailable --> Q[Wait for Lock];
```
Sources:
- [apps/x/packages/core/src/config/security.ts:6-6]()
- [apps/x/packages/core/src/config/security.ts:58-59]()
- [apps/x/packages/core/src/config/security.ts:8-42]()
- [apps/x/packages/core/src/config/security.ts:45-50]()
- [apps/x/packages/core/src/config/security.ts:104-114]()
- [apps/x/packages/core/src/config/security.ts:119-127]()
- [apps/x/packages/core/src/config/security.ts:56-74]()
- [apps/x/packages/core/src/config/security.ts:76-98]()
- [apps/x/packages/core/src/config/security.ts:208-215]()
- [apps/x/packages/core/src/config/security.ts:53-55]()
- [apps/x/packages/core/src/config/config.ts:36-42]()
- [apps/x/packages/core/src/knowledge/file-lock.ts:3-18]()
- [apps/x/packages/core/src/workspace/workspace.ts:8-8]()

---

# Page: Account, Billing and Credits

# Account, Billing and Credits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/renderer/src/components/settings/account-settings.tsx](apps/x/apps/renderer/src/components/settings/account-settings.tsx)
- [apps/x/apps/renderer/src/components/settings/providers-section.tsx](apps/x/apps/renderer/src/components/settings/providers-section.tsx)
- [apps/x/apps/renderer/src/components/ui/context-menu.tsx](apps/x/apps/renderer/src/components/ui/context-menu.tsx)
- [apps/x/apps/renderer/src/components/ui/dropdown-menu.tsx](apps/x/apps/renderer/src/components/ui/dropdown-menu.tsx)
- [apps/x/apps/renderer/src/components/ui/hover-card.tsx](apps/x/apps/renderer/src/components/ui/hover-card.tsx)
- [apps/x/apps/renderer/src/components/ui/popover.tsx](apps/x/apps/renderer/src/components/ui/popover.tsx)
- [apps/x/apps/renderer/src/hooks/useBilling.ts](apps/x/apps/renderer/src/hooks/useBilling.ts)
- [apps/x/apps/renderer/src/lib/billing-error.ts](apps/x/apps/renderer/src/lib/billing-error.ts)
- [apps/x/apps/renderer/src/lib/credit-status.ts](apps/x/apps/renderer/src/lib/credit-status.ts)
- [apps/x/packages/core/src/analytics/identify.ts](apps/x/packages/core/src/analytics/identify.ts)
- [apps/x/packages/core/src/billing/billing.ts](apps/x/packages/core/src/billing/billing.ts)
- [apps/x/packages/core/src/models/chatgpt-selection.ts](apps/x/packages/core/src/models/chatgpt-selection.ts)
- [apps/x/packages/core/src/models/initial-selection.test.ts](apps/x/packages/core/src/models/initial-selection.test.ts)
- [apps/x/packages/core/src/models/initial-selection.ts](apps/x/packages/core/src/models/initial-selection.ts)
- [apps/x/packages/core/src/models/repo.test.ts](apps/x/packages/core/src/models/repo.test.ts)
- [apps/x/packages/core/src/models/rowboat-selection.ts](apps/x/packages/core/src/models/rowboat-selection.ts)
- [apps/x/packages/core/src/runtime/tools/domains/image.ts](apps/x/packages/core/src/runtime/tools/domains/image.ts)
- [apps/x/packages/shared/src/billing.ts](apps/x/packages/shared/src/billing.ts)
- [apps/x/packages/shared/src/initial-selection.ts](apps/x/packages/shared/src/initial-selection.ts)
- [apps/x/packages/shared/src/rowboat-account.ts](apps/x/packages/shared/src/rowboat-account.ts)

</details>



This page details the Rowboat account system, including how hosted model credits are managed, the billing service and its integration points, events related to credit exhaustion, the UI for billing error dialogs, and the account settings interface.

## Rowboat Account and Hosted Model Credits

Rowboat offers hosted AI models, and their usage is tied to a user's Rowboat account and associated credits. When a user signs in, the system attempts to configure default models, including an assistant model and an image generation model, using the Rowboat gateway. These selections are "sticky" and are only set if no prior selection exists.

The `applyRowboatInitialSelection` function [apps/x/packages/core/src/models/rowboat-selection.ts:31-35]() is responsible for seeding the initial assistant and image models upon Rowboat sign-in. It calls `seedAssistantModel` [apps/x/packages/core/src/models/rowboat-selection.ts:34]() and `seedImageModel` [apps/x/packages/core/src/models/rowboat-selection.ts:35]().

The `seedAssistantModel` function [apps/x/packages/core/src/models/rowboat-selection.ts:40-76]() checks if an assistant model is already configured. If not, it fetches available models from the Rowboat gateway via `listGatewayModels` [apps/x/packages/core/src/models/rowboat-selection.ts:43]() and uses `selectInitialModel` [apps/x/packages/core/src/models/initial-selection.ts:1-3]() to determine the initial model based on backend recommendations or the first available model. Task-specific models are also seeded using `selectInitialTaskModels` [apps/x/packages/core/src/models/initial-selection.ts:3]() to optimize credit usage for background tasks.

Similarly, `seedImageModel` [apps/x/packages/core/src/models/rowboat-selection.ts:78-89]() sets the default image model to `ROWBOAT_IMAGE_MODEL` ("google/gemini-2.5-flash-image") [apps/x/packages/core/src/models/rowboat-selection.ts:29]() if no image model is already configured.

When a user signs out, `clearRowboatSelections` [apps/x/packages/core/src/models/rowboat-selection.ts:91-100]() is invoked to remove any model selections that reference the "rowboat" provider.

The image generation tool domain, defined in `apps/x/packages/core/src/runtime/tools/domains/image.ts` [apps/x/packages/core/src/runtime/tools/domains/image.ts:1-424](), relies on the user's configured image model. The `resolveImageBackend` function [apps/x/packages/core/src/runtime/tools/domains/image.ts:103-142]() determines which image model to use. If the "rowboat" provider is selected, it verifies the user is signed in [apps/x/packages/core/src/runtime/tools/domains/image.ts:115](). If not, an error is returned, preventing image generation.

### Model Recommendations

The Rowboat API can provide model recommendations, which are used during initial model selection. These recommendations are part of the `RowboatApiConfig` [apps/x/packages/shared/src/rowboat-account.ts:22-55]() and include an `assistantModel` and optional `taskModels` for different use cases. The `normalizeModelRecommendation` function [apps/x/packages/shared/src/rowboat-account.ts:76-89]() converts these raw recommendations into a canonical form.

Sources:
- [apps/x/packages/core/src/runtime/tools/domains/image.ts:1-424]()
- [apps/x/packages/core/src/models/rowboat-selection.ts:1-100]()
- [apps/x/packages/core/src/models/initial-selection.ts:1-3]()
- [apps/x/packages/shared/src/rowboat-account.ts:22-89]()

## Billing Service and Hooks

The billing information for a signed-in user is fetched from the Rowboat API. The `getBillingInfo` function [apps/x/packages/core/src/billing/billing.ts:6-56]() in the core runtime is responsible for this. It makes an authenticated `GET` request to `${API_URL}/v1/me` [apps/x/packages/core/src/billing/billing.ts:9-10]() using the user's access token.

The response contains details such as `userEmail`, `userId`, `subscriptionPlanId`, `subscriptionStatus`, `trialExpiresAt`, and usage statistics for `monthly`, `daily`, and `store` credits. The `catalog` field, which contains information about available billing plans, is also included from the `getRowboatConfig` [apps/x/packages/core/src/billing/billing.ts:4]() call.

On the renderer side, the `useBilling` hook [apps/x/apps/renderer/src/hooks/useBilling.ts:4-30]() manages fetching and updating billing information. It uses `window.ipc.invoke('billing:getInfo', null)` [apps/x/apps/renderer/src/hooks/useBilling.ts:15]() to communicate with the main process and retrieve the billing data. This hook is conditionally enabled based on whether the user is `isRowboatConnected` [apps/x/apps/renderer/src/hooks/useBilling.ts:9]().

The `BillingInfo` type [apps/x/packages/shared/src/billing.ts:56]() and related schemas (`BillingCatalogSchema`, `BillingUsageBucketSchema`, etc.) are defined in `@x/shared/src/billing.ts` [apps/x/packages/shared/src/billing.ts:1-64](). These schemas ensure type safety and consistency across the frontend and backend.

### Billing Data Flow

```mermaid
graph TD
    User[User] -->|Sign In| RendererApp[Renderer App]
    RendererApp -->|ipc.invoke('oauth:getState')| MainProcess[Main Process]
    MainProcess -->|Check OAuth State| AuthTokens[Auth Tokens]
    AuthTokens -->|isSignedIn()| MainProcess
    MainProcess -->|ipc.invoke('billing:getInfo')| BillingService[Billing Service (Main Process)]
    BillingService -->|getAccessToken()| AuthTokens
    BillingService -->|GET /v1/me| RowboatAPI[Rowboat API]
    RowboatAPI -->|Billing Info JSON| BillingService
    BillingService -->|BillingInfo object| MainProcess
    MainProcess -->|IPC Response| RendererApp
    RendererApp -->|useBilling hook| BillingUI[Billing UI (AccountSettings)]
    BillingUI -->|Display Plan, Usage| User
    BillingUI -->|credits:didActivate event| RendererApp
    RendererApp -->|refreshBilling()| BillingService
```
Sources:
- [apps/x/packages/core/src/billing/billing.ts:6-56]()
- [apps/x/apps/renderer/src/hooks/useBilling.ts:4-30]()
- [apps/x/packages/shared/src/billing.ts:1-64]()
- [apps/x/apps/renderer/src/components/settings/account-settings.tsx:1-303]()

## Credit Exhaustion Events and Billing Error Dialogs

When an AI model operation fails due to billing-related issues, specific error patterns are matched to provide user-friendly feedback. The `BILLING_ERROR_PATTERNS` array [apps/x/apps/renderer/src/lib/billing-error.ts:1-23]() defines these patterns, including `subscription_required`, `out_of_credits`, and `subscription_inactive`.

The `matchBillingError` function [apps/x/apps/renderer/src/lib/billing-error.ts:27-29]() attempts to match a given error message against these patterns. If a match is found, it returns a `BillingErrorMatch` object.

For cases where a raw HTTP status (like 401 or 403) is returned by the gateway, indicating an authentication or credit refusal, the `AUTH_OR_CREDIT_PATTERN` [apps/x/apps/renderer/src/lib/billing-error.ts:38]() is used. The `humanizeModelError` function [apps/x/apps/renderer/src/lib/billing-error.ts:49-60]() processes model errors, converting them into more understandable messages for the user. For example, an "out of credits" error will display "Out of credits — add credits or configure your own API key in Settings" [apps/x/apps/renderer/src/lib/billing-error.ts:40-41]().

These humanized error messages are then displayed in the UI, often within a `BillingErrorDialog` (though the component itself is not provided in the snippets, the logic for matching errors is).

Sources:
- [apps/x/apps/renderer/src/lib/billing-error.ts:1-60]()

## Account Settings UI

The `AccountSettings` component [apps/x/apps/renderer/src/components/settings/account-settings.tsx:27-303]() in the renderer application provides the user interface for managing Rowboat account details, billing, and credits.

### Connection Status

Upon opening the settings dialog, `checkConnection` [apps/x/apps/renderer/src/components/settings/account-settings.tsx:65-76]() is called to determine if the user is connected to their Rowboat account using `window.ipc.invoke('oauth:getState', null)` [apps/x/apps/renderer/src/components/settings/account-settings.tsx:68](). The UI dynamically changes based on the connection status:
- If not connected, a "Log in to Rowboat" button is displayed [apps/x/apps/renderer/src/components/settings/account-settings.tsx:154-157]().
- If connected, the user's email and plan details are shown [apps/x/apps/renderer/src/components/settings/account-settings.tsx:172-175]().

The `oauth:didConnect` IPC event [apps/x/apps/renderer/src/components/settings/account-settings.tsx:85-94]() is listened to, updating the connection status and displaying a toast notification.

### Billing Information Display

The `useBilling` hook [apps/x/apps/renderer/src/hooks/useBilling.ts:4-30]() provides the `billing` object, which contains the user's plan, subscription status, and credit usage. This information is rendered in the "Plan" section [apps/x/apps/renderer/src/components/settings/account-settings.tsx:181-200]().

Credit usage is visualized using `CreditUsageBar` components [apps/x/apps/renderer/src/components/settings/account-settings.tsx:28-53](), showing the percentage of `monthly`, `daily`, and `store` credits used. The `getBillingPlanData` function [apps/x/packages/shared/src/billing.ts:58-64]() helps retrieve details for the current plan from the billing catalog.

### Credit Rewards

The `CreditRewards` component [apps/x/apps/renderer/src/components/settings/credit-rewards.tsx](), not fully detailed here but referenced, allows users to earn additional credits. The `credits:didActivate` IPC event [apps/x/apps/renderer/src/components/settings/account-settings.tsx:100-102]() triggers a refresh of the billing information to reflect newly granted bonus credits.

### Actions

- **Log in**: The `handleConnect` function [apps/x/apps/renderer/src/components/settings/account-settings.tsx:105-117]() initiates the OAuth flow for Rowboat using `window.ipc.invoke('oauth:connect', { provider: 'rowboat' })` [apps/x/apps/renderer/src/components/settings/account-settings.tsx:108]().
- **Log out**: The `handleDisconnect` function [apps/x/apps/renderer/src/components/settings/account-settings.tsx:119-134]() logs the user out via `window.ipc.invoke('oauth:disconnect', { provider: 'rowboat' })` [apps/x/apps/renderer/src/components/settings/account-settings.tsx:122]().
- **Manage Subscription**: A button links to the external billing portal [apps/x/apps/renderer/src/components/settings/account-settings.tsx:201-206]().

### UI Components

The `AccountSettings` component leverages several UI components from `@/components/ui`, such as `Button`, `AlertDialog`, `Separator`, and `Loader2` for styling and interactivity.

```mermaid
flowchart TD
    A[AccountSettings Component] --> B{isRowboatConnected?}
    B -- No --> C[Not Logged In UI]
    C --> D[Log in Button]
    D -->|handleConnect()| E[IPC: oauth:connect]
    B -- Yes --> F[Logged In UI]
    F --> G[User Email & Plan]
    F --> H[Credit Usage Bars]
    F --> I[Credit Rewards Section]
    F --> J[Manage Subscription Button]
    F --> K[Log out Button]
    K -->|handleDisconnect()| L[IPC: oauth:disconnect]
    E --> M[IPC: oauth:didConnect event]
    L --> M
    M --> A
    I --> N[IPC: credits:didActivate event]
    N --> O[refreshBilling()]
    O --> H
```
Sources:
- [apps/x/apps/renderer/src/components/settings/account-settings.tsx:1-303]()
- [apps/x/apps/renderer/src/hooks/useBilling.ts:4-30]()
- [apps/x/packages/shared/src/billing.ts:58-64]()

## Analytics Integration

When a user signs in to their Rowboat account, their user ID and billing information are used to identify them in the analytics system (PostHog). The `identifyIfSignedIn` function [apps/x/packages/core/src/analytics/identify.ts:10-23]() checks if the user is signed in using `isSignedIn()` [apps/x/packages/core/src/analytics/identify.ts:12](). If so, it fetches billing details via `getBillingInfo()` [apps/x/packages/core/src/analytics/identify.ts:13]() and then calls `identify()` [apps/x/packages/core/src/analytics/identify.ts:15-19]() with the `userId`, `email`, `plan`, and `status`. This ensures that usage and billing-related events are correctly attributed to the user.

Sources:
- [apps/x/packages/core/src/analytics/identify.ts:10-23]()

---

# Page: Analytics and Telemetry

# Analytics and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/ANALYTICS.md](apps/x/ANALYTICS.md)
- [apps/x/apps/renderer/src/hooks/useAnalyticsIdentity.ts](apps/x/apps/renderer/src/hooks/useAnalyticsIdentity.ts)
- [apps/x/apps/renderer/src/lib/analytics.ts](apps/x/apps/renderer/src/lib/analytics.ts)
- [apps/x/packages/core/src/analytics/model-providers.ts](apps/x/packages/core/src/analytics/model-providers.ts)
- [apps/x/packages/core/src/analytics/posthog.ts](apps/x/packages/core/src/analytics/posthog.ts)
- [apps/x/packages/core/src/analytics/usage.ts](apps/x/packages/core/src/analytics/usage.ts)

</details>



This page details the analytics and telemetry implementation within the Rowboat desktop application. It covers the PostHog analytics wiring, the event taxonomy defined in `ANALYTICS.md`, user identity management, and reporting for LLM usage and model providers. The system is designed to capture usage data while respecting user privacy, distinguishing between anonymous and identified users, and ensuring consistent attribution across different processes.

## PostHog Analytics Wiring

Rowboat uses PostHog for analytics, with separate client libraries for the Electron main process (`posthog-node`) and the renderer process (`posthog-js`). Both processes share a stable `distinct_id` and an identified user, ensuring that events from either process are attributed to the same person.

### Initialization and Configuration

The PostHog client in the main process is initialized by `getClient()` [apps/x/packages/core/src/analytics/posthog.ts:15-40] which checks for the `POSTHOG_KEY` environment variable. If not set, analytics are disabled. Upon initialization, it identifies the anonymous user using the `installationId` and sets base properties like `api_url` and `platform`.

In the renderer process, analytics are configured via `configureAnalyticsContext()` [apps/x/apps/renderer/src/lib/analytics.ts:10-24]. This function receives `appVersion` and `apiUrl` from the main process via an IPC channel (`analytics:bootstrap`) and registers them as event properties. It also sets `platform: 'desktop'` to distinguish desktop events from other surfaces.

### Base Properties

All PostHog events automatically include `app_version` and `platform: 'desktop'`.
- Main process events add these in `baseProperties()` [apps/x/packages/core/src/analytics/posthog.ts:48-50].
- Renderer events receive them from the `analytics:bootstrap` IPC payload and register them via `posthog.register` [apps/x/apps/renderer/src/lib/analytics.ts:16-17].

```mermaid
graph TD
    subgraph "Electron Main Process"
        M[main.ts] --> C1{getClient()}
        C1 -- "POSTHOG_KEY present" --> PHN(PostHog-Node Client)
        C1 -- "POSTHOG_KEY missing" --> D(Analytics Disabled)
        PHN -- "Initial Identify" --> I1(Identify with installationId)
        I1 -- "Properties" --> P1{api_url, platform, app_version}
    end

    subgraph "Electron Renderer Process"
        R[renderer.ts] --> IPC_BOOTSTRAP(analytics:bootstrap IPC)
        IPC_BOOTSTRAP --> CAC(configureAnalyticsContext)
        CAC --> PHJS(PostHog-JS Client)
        PHJS -- "Register Properties" --> P2{platform, app_version}
    end

    I1 & P1 & P2 --> PostHog_Service[PostHog Analytics Service]

    style M fill:#f9f,stroke:#333,stroke-width:2px
    style R fill:#f9f,stroke:#333,stroke-width:2px
    style PHN fill:#ccf,stroke:#333,stroke-width:2px
    style PHJS fill:#ccf,stroke:#333,stroke-width:2px
    style PostHog_Service fill:#cfc,stroke:#333,stroke-width:2px
```
**Diagram: PostHog Client Initialization and Property Registration**

Sources:
- [apps/x/ANALYTICS.md:19]()
- [apps/x/apps/renderer/src/lib/analytics.ts:10-24]()
- [apps/x/packages/core/src/analytics/posthog.ts:15-40]()
- [apps/x/packages/core/src/analytics/posthog.ts:48-50]()

## Identity Management

The analytics system uses a robust identity model to track users consistently.

### Anonymous Identity

- **Anonymous `distinct_id`**: This is the `installationId` generated on the first run of the application and stored in `~/.rowboat/config/installation.json`. It's managed by `packages/core/src/analytics/installation.ts`.
- The renderer process fetches this `installationId` from the main process via the `analytics:bootstrap` IPC channel on startup and uses it as PostHog's `bootstrap.distinctID` [apps/x/ANALYTICS.md:7-8](). The main process uses it directly.

### Identified User

- **On Rowboat sign-in**: When a user signs into Rowboat, `posthog.identify(rowboatUserId)` is called in both the main and renderer processes [apps/x/ANALYTICS.md:9]().
    - In the main process, this happens in `apps/main/src/oauth-handler.ts:285` after `getBillingInfo()` resolves.
    - In the renderer process, `useAnalyticsIdentity` [apps/x/apps/renderer/src/hooks/useAnalyticsIdentity.ts:10-22]() listens for the `oauth:didConnect` IPC event.
    - The main process also calls `alias()` to link historical anonymous events to the newly identified user [apps/x/ANALYTICS.md:12]().
- **On every app startup**: The main process re-identifies the user if Rowboat tokens exist [apps/x/ANALYTICS.md:13](). This ensures users who installed before analytics existed are identified and refreshes person properties like `plan` and `status`.
- **`email` property**: The user's email is set on `identify` from the main process only, sourced from `/v1/me` [apps/x/ANALYTICS.md:15](). Person properties are server-side, so the renderer's events resolve to the same record without redundant setting.

### Sign-out and Reset

- **On Rowboat sign-out**: `posthog.reset()` is called in both processes [apps/x/ANALYTICS.md:14](). Subsequent events are then attributed to the `installationId` again.
    - In the renderer, `resetAnalyticsIdentity()` [apps/x/apps/renderer/src/lib/analytics.ts:33-36]() is called.

```mermaid
graph TD
    subgraph "Initial State (Anonymous)"
        A[App Launch] --> B{getInstallationId()}
        B --> C{installation.json}
        C --> D[Anonymous distinct_id]
        D --> E[PostHog.identify(installationId)]
    end

    subgraph "User Sign-in"
        F[User Signs In to Rowboat] --> G{oauth:didConnect IPC event}
        G --> H1[Main Process: identify(rowboatUserId)]
        G --> H2[Renderer Process: identify(rowboatUserId)]
        H1 --> I1[PostHog.alias(rowboatUserId, installationId)]
        H1 --> J1[PostHog.identify(rowboatUserId, {email, ...})]
        H2 --> J2[PostHog.identify(rowboatUserId)]
        I1 & J1 & J2 --> K[Identified User]
    end

    subgraph "App Restart (Identified)"
        L[App Launch (tokens exist)] --> M[Main Process: re-identify(rowboatUserId)]
        M --> K
    end

    subgraph "User Sign-out"
        N[User Signs Out] --> O{oauth:didConnect IPC event}
        O --> P1[Main Process: reset()]
        O --> P2[Renderer Process: reset()]
        P1 & P2 --> D
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#cfc,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
```
**Diagram: User Identity Flow**

Sources:
- [apps/x/ANALYTICS.md:7-15]()
- [apps/x/apps/renderer/src/hooks/useAnalyticsIdentity.ts:10-22]()
- [apps/x/apps/renderer/src/lib/analytics.ts:33-36]()
- [apps/x/packages/core/src/analytics/posthog.ts:69-88]()

## Event Taxonomy

The `ANALYTICS.md` file [apps/x/ANALYTICS.md]() provides a comprehensive catalog of events captured by the application. This section focuses on key event types and their properties.

### `llm_usage` Event

The `llm_usage` event is emitted whenever the AI SDK returns token usage, representing one event per LLM call. It includes detailed properties for analysis.

| Property | Type | Notes |
|---|---|---|
| `use_case` | enum | Defined by `UseCase` in `packages/shared/src/analytics.ts` |
| `sub_use_case` | string? | Refines `use_case` |
| `agent_name` | string? | Present when call goes through an agent run |
| `model` | string | e.g., `claude-sonnet-4-6` |
| `provider` | string | The provider FLAVOR (e.g., `rowboat`, `codex`, `openai`, `anthropic`, `ollama`) |
| `input_tokens` | number | |
| `output_tokens` | number | |
| `total_tokens` | number | |
| `cached_input_tokens` | number? | When reported by provider |
| `reasoning_tokens` | number? | When reported by provider |

The `captureLlmUsage` function [apps/x/packages/core/src/analytics/usage.ts:23-48]() is responsible for capturing this event. It maps provider instance IDs to their flavors to ensure consistent reporting, as instance IDs might become user-named in the future.

For the turn runtime, `{ useCase, subUseCase }` is persisted on `turn_created.analytics` [apps/x/ANALYTICS.md:38-39](). This context is restored on every advance, ensuring consistent attribution for initial calls, permission continuations, and crash recovery. The Rowboat gateway also receives these values via `x-rowboat-use-case`, `x-rowboat-sub-use-case`, and `x-rowboat-agent-name` headers.

#### Use-case Taxonomy for `llm_usage`

The `ANALYTICS.md` file [apps/x/ANALYTICS.md:47-69]() details a comprehensive taxonomy of `use_case` and `sub_use_case` values, indicating where each LLM call originates.

| `use_case` | `sub_use_case` | `agent_name`? | Where | File:line |
|---|---|---|---|---|
| `copilot_chat` | (none) | yes | User chat in renderer | `packages/core/src/runtime/turns/bridges/real-usage-reporter.ts` |
| `copilot_chat` | `scheduled` | yes | Background scheduled agent runner | `packages/core/src/agent-schedule/runner.ts:167` |
| `copilot_chat` | `file_parse` | inherits | `parseFile` builtin tool | `packages/core/src/runtime/tools/domains/parsing.ts:179` |
| `copilot_chat` | `chat_title` | no | Auto-naming a chat | `packages/core/src/knowledge/generate_title.ts` |
| `live_note_agent` | `routing` | no | Pass 1 routing classifier | `packages/core/src/knowledge/live-note/routing.ts:93` |
| `live_note_agent` | `manual` / `cron` / `window` / `event` | yes | Pass 2 agent run | `packages/core/src/knowledge/live-note/runner.ts` |
| `meeting_note` | (none) | no | Meeting transcript summarizer | `packages/core/src/knowledge/summarize_meeting.ts:161` |
| `knowledge_sync` | `agent_notes` | yes | Agent notes learning service | `packages/core/src/knowledge/agent_notes.ts` |
| `knowledge_sync` | `tag_notes` | yes | Note tagging | `packages/core/src/knowledge/tag_notes.ts` |
| `knowledge_sync` | `build_graph` | yes | Knowledge graph note creation | `packages/core/src/knowledge/build_graph.ts` |
| `knowledge_sync` | `curation` | yes | Knowledge-note curation | `packages/core/src/knowledge/build_graph.ts` |
| `knowledge_sync` | `inline_task_run` | yes | Inline `@rowboat` task execution | `packages/core/src/knowledge/inline_tasks.ts` |
| `knowledge_sync` | `inline_task_classify` | no | Inline task scheduling classifier | `packages/core/src/knowledge/inline_tasks.ts:673` |
| `knowledge_sync` | `pre_built` | yes | Pre-built scheduled agents | `packages/core/src/pre_built/runner.ts` |
| `code_session` | (none) | yes | Code-section coding session | `packages/core/src/code-mode/sessions/service.ts` |

### Other Renderer Events

The `apps/x/apps/renderer/src/lib/analytics.ts` file defines various other events captured from the renderer process, including:

- `chat_session_created` [apps/x/apps/renderer/src/lib/analytics.ts:38-40]()
- `chat_message_sent` [apps/x/apps/renderer/src/lib/analytics.ts:42-52]()
- `app_opened` [apps/x/apps/renderer/src/lib/analytics.ts:54-56]()
- `oauth_connected` / `oauth_disconnected` [apps/x/apps/renderer/src/lib/analytics.ts:58-64]()
- `voice_input_started` [apps/x/apps/renderer/src/lib/analytics.ts:66-68]()
- `call_started` [apps/x/apps/renderer/src/lib/analytics.ts:70-72]()
- `call_turn_latency` [apps/x/apps/renderer/src/lib/analytics.ts:75-87]()
- `update_prompted` [apps/x/apps/renderer/src/lib/analytics.ts:93-95]()
- `search_executed` [apps/x/apps/renderer/src/lib/analytics.ts:97-99]()
- `note_exported` [apps/x/apps/renderer/src/lib/analytics.ts:101-103]()
- `view_opened` [apps/x/apps/renderer/src/lib/analytics.ts:141-145]() (for feature usage, sets `has_used_X` person properties)
- Email-related events (e.g., `email_thread_opened`, `email_sent`, `email_ai_draft_generated`) [apps/x/apps/renderer/src/lib/analytics.ts:149-203]()
- Spaces-related events (e.g., `spaces_message_posted`, `spaces_reaction_toggled`) [apps/x/apps/renderer/src/lib/analytics.ts:209-223]()

Sources:
- [apps/x/ANALYTICS.md:21-69]()
- [apps/x/apps/renderer/src/lib/analytics.ts:38-223]()
- [apps/x/packages/core/src/analytics/usage.ts:23-48]()

## Model Provider Reporting

The analytics system also tracks usage and configuration of LLM providers.

### `syncModelProviderPersonProperties()`

This function [apps/x/packages/core/src/analytics/model-providers.ts:64-87]() refreshes person properties related to the user's model provider setup. It's called after any provider or assistant model change, and on every app launch.
It sets the following person properties:
- `llm_provider_flavors`: A sorted list of unique provider flavors configured by the user, including `rowboat` and `codex` if signed in.
- `llm_provider_count`: The total number of unique provider flavors.
- `assistant_model`: The ID of the configured assistant model.
- `assistant_model_flavor`: The flavor of the configured assistant model.

### `flavorForProviderId()`

This asynchronous function [apps/x/packages/core/src/analytics/model-providers.ts:45-51]() maps a provider instance ID to its flavor for analytics purposes. This is crucial because provider instance IDs might become user-named in the future, and analytics should consistently report on the underlying flavor. It uses a cache (`flavorCache`) to optimize performance.

### Provider Connection Events

- `captureProviderConnected(flavor: string)` [apps/x/packages/core/src/analytics/model-providers.ts:93-97](): Captures an event when a provider becomes connected (e.g., through settings, onboarding, or sign-in). It also invalidates the flavor cache and triggers a refresh of person properties.
- `captureProviderDisconnected(flavor: string)` [apps/x/packages/core/src/analytics/model-providers.ts:100-104](): Captures an event when a provider is disconnected or signed out. It also invalidates the flavor cache and triggers a refresh of person properties.

```mermaid
graph TD
    subgraph "Model Provider Analytics"
        A[User Action: Configure Provider] --> B{captureProviderConnected(flavor)}
        B --> C[Invalidate Flavor Cache]
        C --> D[syncModelProviderPersonProperties()]
        D --> E[PostHog.setPersonProperties]
        E -- "Properties" --> F{llm_provider_flavors, llm_provider_count, assistant_model, assistant_model_flavor}
        B --> G[PostHog.capture('llm_provider_connected')]

        H[User Action: Disconnect Provider] --> I{captureProviderDisconnected(flavor)}
        I --> C
        I --> J[PostHog.capture('llm_provider_disconnected')]

        K[LLM Call] --> L{captureLlmUsage(args)}
        L -- "Maps ID to Flavor" --> M[flavorForProviderId(id)]
        M --> N[PostHog.capture('llm_usage')]
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style J fill:#ccf,stroke:#333,stroke-width:2px
    style N fill:#ccf,stroke:#333,stroke-width:2px
```
**Diagram: Model Provider Analytics Flow**

Sources:
- [apps/x/packages/core/src/analytics/model-providers.ts:45-51]()
- [apps/x/packages/core/src/analytics/model-providers.ts:64-87]()
- [apps/x/packages/core/src/analytics/model-providers.ts:93-97]()
- [apps/x/packages/core/src/analytics/model-providers.ts:100-104]()

---

# Page: Build, Test and Release

# Build, Test and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/electron-build.yml](.github/workflows/electron-build.yml)
- [.github/workflows/x-tests.yml](.github/workflows/x-tests.yml)
- [apps/x/DEV_SANDBOX.md](apps/x/DEV_SANDBOX.md)
- [apps/x/apps/main/bundle.mjs](apps/x/apps/main/bundle.mjs)
- [apps/x/apps/main/forge.config.cjs](apps/x/apps/main/forge.config.cjs)
- [apps/x/apps/main/package.json](apps/x/apps/main/package.json)
- [apps/x/apps/main/src/node-guard.ts](apps/x/apps/main/src/node-guard.ts)
- [apps/x/apps/server/src/config.ts](apps/x/apps/server/src/config.ts)
- [apps/x/package.json](apps/x/package.json)
- [apps/x/packages/core/src/apps/constants.ts](apps/x/packages/core/src/apps/constants.ts)
- [apps/x/packages/shared/package.json](apps/x/packages/shared/package.json)
- [apps/x/pnpm-lock.yaml](apps/x/pnpm-lock.yaml)
- [apps/x/scripts/dev-sandbox.mjs](apps/x/scripts/dev-sandbox.mjs)

</details>



This page provides a high-level overview of the monorepo tooling, bundling strategies, continuous integration (CI) workflows, and distribution mechanisms for the Rowboat application. Detailed information on each topic is available in the linked child pages.

## Monorepo and Bundling

The Rowboat codebase is structured as a pnpm monorepo, which helps manage dependencies and shared packages across different applications like the Electron desktop app (`apps/x`), the Harbor server (`apps/harbor`), and the mobile client (`apps/mobile`). This setup uses pnpm workspaces, where packages like `@x/core` and `@x/shared` are linked into consuming applications [apps/x/pnpm-lock.yaml:63-64, 70-72]().

A key challenge in this monorepo is that Electron Forge's dependency walker cannot follow pnpm's symlinks [apps/x/apps/main/bundle.mjs:4-7](). To address this, the main Electron process is bundled into a single JavaScript file using `esbuild`. This process inlines most dependencies, eliminating the need for a complex `node_modules` structure in the final packaged application [apps/x/apps/main/bundle.mjs:4-10]().

Special handling is required for native Node.js modules such as `node-pty` (for terminal emulation) and `uiohook-napi` (for global keyboard hooks). These modules cannot be inlined by `esbuild` because they rely on platform-specific `.node` binaries. Instead, they are marked as external and their prebuilt binaries (or dynamically compiled ones for Linux) are staged into the final package's `node_modules` directory [apps/x/apps/main/bundle.mjs:31-36, 54-130]().

The build process also stages Agent Client Protocol (ACP) adapters, which are used for Code Mode. These adapters and their dependencies are carefully reconstructed into a shallow `node_modules` tree to avoid issues like Windows' `MAX_PATH` limit, which can occur with deeply nested dependency trees [apps/x/apps/main/forge.config.cjs:37-57]().

For a detailed explanation of the monorepo layout, package build order, `esbuild` configuration, native module handling, ACP adapter staging, and the development sandbox, see [Monorepo and Bundling](#10.1).

Sources: [apps/x/pnpm-lock.yaml:63-64, 70-72](), [apps/x/apps/main/bundle.mjs:4-10, 31-36, 54-130](), [apps/x/apps/main/forge.config.cjs:37-57]()

## Packaging and Distribution

The Rowboat desktop application is packaged and distributed using Electron Forge, which supports creating installers for various operating systems. The `forge.config.cjs` file defines the packaging process, including platform-specific makers and code signing configurations [apps/x/apps/main/forge.config.cjs:1-3]().

Electron Forge uses different "makers" to generate distributable formats:
- **DMG** for macOS (`@electron-forge/maker-dmg`) [apps/x/apps/main/forge.config.cjs:119-121]().
- **Squirrel.Windows** for Windows (`@electron-forge/maker-squirrel`) [apps/x/apps/main/forge.config.cjs:127]().
- **Debian (.deb)** and **RPM (.rpm)** for Linux (`@electron-forge/maker-deb`, `@electron-forge/maker-rpm`) [apps/x/apps/main/forge.config.cjs:116-117, 123-124]().
- **Zip archives** for all platforms (`@electron-forge/maker-zip`) [apps/x/apps/main/forge.config.cjs:129]().

Code signing and notarization are critical steps for secure distribution. macOS builds undergo Apple notarization, and Windows builds leverage Azure Trusted Signing for enhanced security and trust [apps/x/apps/main/forge.config.cjs:15-35](). The entire release process is automated via GitHub Actions, which handles building, signing, and publishing to GitHub releases, enabling the application's auto-updater functionality [.github/workflows/electron-build.yml:1-3]().

For a comprehensive guide on Electron Forge makers, code signing, notarization, Azure Trusted Signing, the GitHub release workflow, and the auto-updater, see [Packaging and Distribution](#10.2).

Sources: [apps/x/apps/main/forge.config.cjs:1-3, 15-35, 116-117, 119-121, 123-124, 127, 129](), [.github/workflows/electron-build.yml:1-3]()

## Testing

The Rowboat project employs a robust testing strategy using Vitest across its monorepo packages. This ensures the reliability and correctness of the application's core logic, shared utilities, and user interface components.

Testing is integrated into the CI pipeline through the `x-tests.yml` GitHub Actions workflow [.github/workflows/x-tests.yml:1-3](). This workflow runs Vitest suites for:
- **`@x/shared`**: Contains common utilities and types [apps/x/package.json:21, 25]().
- **`@x/core`**: Houses the agent execution core and business logic [apps/x/package.json:21, 26]().
- **`apps/renderer`**: Tests the Electron renderer process components [apps/x/package.json:21, 28]().
- **`apps/server`**: Tests the standalone Rowboat server [apps/x/package.json:21, 27]().
- **`apps/harbor`**: Includes conformance tests for the Harbor server, covering its REST/WebSocket/MCP interfaces and merge-fixture behavior [.github/workflows/x-tests.yml:57-60]().

The testing setup also includes snapshot testing and fixture patterns to ensure UI consistency and predictable data handling. Type checking is performed with `tsc --noEmit` to catch type errors early in the development cycle [apps/x/package.json:30-31]().

For an in-depth look at the Vitest suites, snapshot and fixture patterns, Harbor server conformance tests, and the `x-tests` CI workflow, see [Testing](#10.3).

Sources: [apps/x/package.json:21, 25-28, 30-31](), [.github/workflows/x-tests.yml:1-3, 57-60]()

### Build Process Architecture

The build process follows a strict dependency order: shared packages must be compiled before the application layers. The `generateAssets` hook in the Forge configuration manages this sequence [apps/x/apps/main/forge.config.cjs:187-264]().

#### Build Data Flow
```mermaid
graph TD
    subgraph "Source Code Space"
        shared_src["packages/shared"]
        core_src["packages/core"]
        preload_src["apps/preload"]
        renderer_src["apps/renderer"]
        main_src["apps/main"]
        harbor_src["apps/harbor"]
    end
    
    subgraph "Compilation Stage"
        harborDist["apps/harbor/dist"]
        sharedDist["packages/shared/dist"]
        coreDist["packages/core/dist"]
        preloadDist["apps/preload/dist"]
        rendererDist["apps/renderer/dist"]
        mainDist["apps/main/dist"]
    end
    
    subgraph "Bundling Stage"
        bundle_script["bundle.mjs"]
        bundledMain[".package/dist/main.cjs"]
    end
    
    subgraph "Staging Stage"
        packageDir[".package/"]
        stagedPreload[".package/preload/dist"]
        stagedRenderer[".package/renderer/dist"]
        stagedAcpAdapters[".package/node_modules/@agentclientprotocol/*-acp"]
        stagedNativeModules[".package/node_modules/{node-pty,uiohook-napi}"]
    end
    
    subgraph "Packaging Stage"
        forge["Electron Forge"]
        makers["Platform Makers"]
        out["out/"]
    end
    
    harbor_src -->|"pnpm -r build"| harborDist
    shared_src -->|"pnpm run build"| sharedDist
    core_src -->|"pnpm run build"| coreDist
    preload_src -->|"pnpm run build"| preloadDist
    renderer_src -->|"pnpm run dev"| rendererDist
    main_src -->|"tsc"| mainDist
    
    harborDist --> shared_src
    sharedDist --> core_src
    coreDist --> main_src
    coreDist --> preload_src
    coreDist --> renderer_src

    mainDist -->|"node bundle.mjs"| bundle_script
    bundle_script -->|"esbuild.build()"| bundledMain
    
    bundledMain --> packageDir
    preloadDist -->|"fs.cpSync"| stagedPreload
    rendererDist -->|"fs.cpSync"| stagedRenderer
    bundle_script --> stagedNativeModules
    forge --> stagedAcpAdapters

    packageDir -->|"electron-forge package"| forge
    forge --> makers
    makers --> out
```

Sources: [apps/x/apps/main/forge.config.cjs:187-264](), [apps/x/apps/main/bundle.mjs:25-52](), [apps/x/apps/main/package.json:11-13](), [apps/x/package.json:12](), [apps/x/apps/main/forge.config.cjs:37-57](), [apps/x/apps/main/bundle.mjs:54-130]()

### Forge Configuration

The Electron Forge configuration is defined in `forge.config.cjs`. This file must use CommonJS because Forge loads configurations using `require()`, which is incompatible with ESM files when `package.json` specifies `"type": "module"` [apps/x/apps/main/forge.config.cjs:1-3]().

#### Packager Configuration

The `packagerConfig` defines application metadata, security settings, and file inclusion rules [apps/x/apps/main/forge.config.cjs:143-183]().

| Setting | Value / Implementation | Purpose |
|:---|:---|:---|
| `executableName` | `rowboat` | Name of the final binary [apps/x/apps/main/forge.config.cjs:144]() |
| `osxSign` | `options` | Codesigning with `entitlements.plist` [apps/x/apps/main/forge.config.cjs:154-160]() |
| `osxNotarize` | `appleId`, `appleIdPassword`, `teamId` | Automated Apple notarization [apps/x/apps/main/forge.config.cjs:161-165]() |
| `prune` | `false` | Prevents Forge from analyzing `node_modules` symlinks [apps/x/apps/main/forge.config.cjs:169]() |
| `ignore` | `[/src\//, /node_modules\//, ...]` | Excludes source and unbundled deps [apps/x/apps/main/forge.config.cjs:170-176]() |

Sources: [apps/x/apps/main/forge.config.cjs:143-183]()

#### Platform Makers

The configuration defines makers for each target platform, using architecture-specific naming to avoid conflicts in multi-arch builds [apps/x/apps/main/forge.config.cjs:266-324]().

- **macOS**: `@electron-forge/maker-dmg` using `ULFO` format [apps/x/apps/main/forge.config.cjs:268-273]().
- **Windows**: `@electron-forge/maker-squirrel` for Squirrel.Windows installers, including Azure Trusted Signing configuration [apps/x/apps/main/forge.config.cjs:275-286]().
- **Linux**: `@electron-forge/maker-deb` and `@electron-forge/maker-rpm` for Debian and RedHat distributions [apps/x/apps/main/forge.config.cjs:288-319](). The Arch Linux (pacman) package is meant only for local builds and is skipped in CI [apps/x/apps/main/forge.config.cjs:8-12]().
- **Universal**: `@electron-forge/maker-zip` for all platforms [apps/x/apps/main/forge.config.cjs:321-323]().

Sources: [apps/x/apps/main/forge.config.cjs:8-12, 23-35, 266-324]()

### generateAssets Hook

The `generateAssets` hook is the core orchestrator of the Rowboat build pipeline. It ensures that the dependency tree is respected: `harbor` → `shared` → `core` → (`renderer`, `preload`, `main`) [apps/x/package.json:12](), [.github/workflows/x-tests.yml:31-36]().

#### Staging Logic
1. **Clean**: The staging directory `.package/` is deleted and recreated to ensure a fresh build [apps/x/apps/main/forge.config.cjs:194-198]().
2. **Build Packages**: `pnpm run build` is executed sequentially for `apps/harbor`, `packages/shared` and `packages/core` [apps/x/apps/main/forge.config.cjs:204-215](), [.github/workflows/x-tests.yml:31-36]().
3. **Build Apps**: `pnpm run build` is executed for the `renderer` (Vite), `preload` (tsc), and `main` (tsc) [apps/x/apps/main/forge.config.cjs:218-236]().
4. **Bundle**: `node bundle.mjs` is called to create the final bundled main process [apps/x/apps/main/forge.config.cjs:239-243]().
5. **Asset Copying**: The `dist` folders for `preload` and `renderer` are copied into the `.package/` staging directory [apps/x/apps/main/forge.config.cjs:246-257]().
6. **ACP Staging**: The `stageAcpAdapters` function reconstructs a shallow `node_modules` tree for ACP adapters to avoid Windows `MAX_PATH` limits while dereferencing pnpm symlinks [apps/x/apps/main/forge.config.cjs:37-57, 260-263]().

Sources: [apps/x/apps/main/forge.config.cjs:187-264](), [apps/x/package.json:7-13](), [.github/workflows/x-tests.yml:31-36]()

### Main Process Bundling

The bundling strategy is implemented in `bundle.mjs` using `esbuild`. This step is critical because it inlines all dependencies (including workspace packages) into a single file, eliminating the need for `node_modules` in the final package [apps/x/apps/main/bundle.mjs:4-7]().

#### Native Modules and External Dependencies
Native modules like `node-pty` and `uiohook-napi` cannot be inlined by esbuild because their loaders require `.node` binaries relative to their package directories [apps/x/apps/main/bundle.mjs:31-35](). The build system handles this by:
1. Marking them as `external` in the esbuild config [apps/x/apps/main/bundle.mjs:36]().
2. Staging only the current platform's prebuilt binaries into `.package/node_modules` [apps/x/apps/main/bundle.mjs:66-76, 119-122]().
3. Self-healing Linux builds by compiling `node-pty` via `node-gyp` if prebuilds are missing [apps/x/apps/main/bundle.mjs:82-102]().

#### esbuild Configuration
```javascript
await esbuild.build({
  entryPoints: ['./dist/main.js'],
  bundle: true,
  platform: 'node',
  target: 'node20',
  outfile: './.package/dist/main.cjs',
  external: ['electron', 'node-pty', 'uiohook-napi'],
  format: 'cjs',
  banner: { js: cjsBanner },
  define: {
    'import.meta.url': '__import_meta_url',
    'process.env.POSTHOG_KEY': JSON.stringify(process.env.VITE_PUBLIC_POSTHOG_KEY ?? ''),
    'process.env.POSTHOG_HOST': JSON.stringify(process.env.VITE_PUBLIC_POSTHOG_HOST ?? 'https://us.i.posthog.com'),
    'process.env.ROWBOAT_APP_VERSION': JSON.stringify(pkg.version ?? ''),
  },
});
```

Sources: [apps/x/apps/main/bundle.mjs:25-52](), [apps/x/apps/main/bundle.mjs:54-130]()

### CI/CD Pipeline

Rowboat uses GitHub Actions for automated builds across all major platforms. The primary workflow for the desktop app is `electron-build.yml` [.github/workflows/electron-build.yml:1-3]().

#### GitHub Actions Workflow Mapping
```mermaid
graph TD
    subgraph "CI Workflow: electron-build.yml"
        job_mac["build-macos"]
        job_linux["build-linux"]
        job_win["build-windows"]
    end

    subgraph "Execution Steps"
        step_version["Extract version & Update package.json"]
        step_cert["Import Code Signing Certificate (macOS)"]
        step_harbor_build["Build apps/harbor (link deps)"]
        step_pnpm_install["pnpm install --frozen-lockfile"]
        step_node_pty_build["Build node-pty native binary (Linux)"]
        step_forge_publish["npx electron-forge publish"]
        step_cleanup["Cleanup keychain (macOS)"]
        step_upload_artifacts["Upload workflow artifacts"]
    end

    job_mac --> step_version
    job_mac --> step_cert
    job_mac --> step_harbor_build
    job_mac --> step_pnpm_install
    step_pnpm_install --> step_forge_publish
    step_forge_publish --> step_cleanup
    step_cleanup --> step_upload_artifacts

    job_linux --> step_version
    job_linux --> step_harbor_build
    job_linux --> step_pnpm_install
    step_pnpm_install --> step_node_pty_build
    step_node_pty_build --> step_forge_publish
    step_forge_publish --> step_upload_artifacts

    job_win --> step_version
    job_win --> step_harbor_build
    job_win --> step_pnpm_install
    step_pnpm_install --> step_forge_publish
    step_forge_publish --> step_upload_artifacts
```

**Workflow Highlights**:
- **Versioning**: The workflow extracts the version from the git tag (e.g., `v0.1.0`) and updates the `version` field in both the root `apps/x/package.json` and `apps/x/apps/main/package.json` [.github/workflows/electron-build.yml:30-54]().
- **Harbor Build**: `apps/harbor` is built first to ensure its linked dependencies are available for `apps/x` [.github/workflows/electron-build.yml:86-88, 166-168, 211-213]().
- **Linux Native Build**: The Linux job explicitly rebuilds `node-pty` to ensure the `pty.node` binary is available for bundling [.github/workflows/electron-build.yml:174-185]().
- **Windows Signing**: Uses Azure Trusted Signing via `AZURE_CODE_SIGNING_DLIB` and `AZURE_METADATA_JSON` env vars [apps/x/apps/main/forge.config.cjs:23-35]().
- **Publishing**: Uses `electron-forge publish` with architecture flags to build and upload release assets directly to GitHub [.github/workflows/electron-build.yml:102-104, 189-191, 244-246]().

Sources: [.github/workflows/electron-build.yml:1-255](), [apps/x/apps/main/forge.config.cjs:15-35]()

---

# Page: Monorepo and Bundling

# Monorepo and Bundling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/electron-build.yml](.github/workflows/electron-build.yml)
- [.github/workflows/x-tests.yml](.github/workflows/x-tests.yml)
- [apps/x/CODE_MODE_ENGINES_PLAN.md](apps/x/CODE_MODE_ENGINES_PLAN.md)
- [apps/x/DEV_SANDBOX.md](apps/x/DEV_SANDBOX.md)
- [apps/x/apps/main/bundle.mjs](apps/x/apps/main/bundle.mjs)
- [apps/x/apps/main/forge.config.cjs](apps/x/apps/main/forge.config.cjs)
- [apps/x/apps/main/package.json](apps/x/apps/main/package.json)
- [apps/x/apps/main/src/node-guard.ts](apps/x/apps/main/src/node-guard.ts)
- [apps/x/apps/renderer/src/lib/code-mode-provisioning.ts](apps/x/apps/renderer/src/lib/code-mode-provisioning.ts)
- [apps/x/apps/server/src/config.ts](apps/x/apps/server/src/config.ts)
- [apps/x/package.json](apps/x/package.json)
- [apps/x/packages/core/package.json](apps/x/packages/core/package.json)
- [apps/x/packages/core/scripts/gen-engine-manifest.mjs](apps/x/packages/core/scripts/gen-engine-manifest.mjs)
- [apps/x/packages/core/src/apps/constants.ts](apps/x/packages/core/src/apps/constants.ts)
- [apps/x/packages/core/src/code-mode/acp/engine-manifest.ts](apps/x/packages/core/src/code-mode/acp/engine-manifest.ts)
- [apps/x/packages/core/src/code-mode/acp/engine-provisioner.ts](apps/x/packages/core/src/code-mode/acp/engine-provisioner.ts)
- [apps/x/packages/core/src/code-mode/types.ts](apps/x/packages/core/src/code-mode/types.ts)
- [apps/x/packages/shared/package.json](apps/x/packages/shared/package.json)
- [apps/x/pnpm-lock.yaml](apps/x/pnpm-lock.yaml)
- [apps/x/pnpm-workspace.yaml](apps/x/pnpm-workspace.yaml)
- [apps/x/scripts/dev-sandbox.mjs](apps/x/scripts/dev-sandbox.mjs)

</details>



This page details the monorepo structure, the build and bundling process for the Electron desktop application, and how native modules and Agent Client Protocol (ACP) adapters are handled. It also covers the development sandbox and server setup.

## pnpm Workspace Layout

The Rowboat codebase is organized as a pnpm monorepo. The root `apps/x/pnpm-workspace.yaml` file defines the workspace structure, including `apps/*` for applications and `packages/*` for shared libraries [apps/x/pnpm-workspace.yaml:1-2]().

```yaml
packages:
  - apps/*
  - packages/*
```

This setup allows for efficient dependency management and linking between internal packages. For example, the `apps/main` Electron application depends on `@x/client`, `@x/core`, `@x/server`, and `@x/shared`, which are all defined as `workspace:*` dependencies in its `package.json` [apps/x/apps/main/package.json:18-21]().

The `pnpm-lock.yaml` file at the root of `apps/x` [apps/x/pnpm-lock.yaml:1-25376]() tracks the exact versions of all dependencies, including those from the workspace.

### Special pnpm Configurations

The `pnpm-workspace.yaml` includes several specific configurations:
*   **`allowBuilds`**: Explicitly permits building certain packages that might have native components or require specific build steps, such as `node-pty` and `uiohook-napi` [apps/x/pnpm-workspace.yaml:5-15]().
*   **`overrides`**: Specifies dependency version overrides, for instance, `vscode-jsonrpc` to `8.2.0` [apps/x/pnpm-workspace.yaml:19-20]().
*   **`packageExtensions`**: Addresses issues with packages that might not correctly declare transitive dependencies. For example, `langium` is extended to include `vscode-jsonrpc` [apps/x/pnpm-workspace.yaml:25-28]().
*   **`catalog`**: Defines a catalog for common dependencies like `vitest` [apps/x/pnpm-workspace.yaml:30-31]().
*   **`onlyBuiltDependencies`**: Lists packages that should only be installed if they are built, rather than fetched from a registry [apps/x/pnpm-workspace.yaml:33-41]().
*   **`minimumReleaseAgeExclude`**: Excludes certain packages from minimum release age checks, often used for rapidly evolving or internal packages [apps/x/pnpm-workspace.yaml:43-100]().

Sources:
* [apps/x/pnpm-workspace.yaml:1-100]()
* [apps/x/pnpm-lock.yaml:1-25376]()
* [apps/x/apps/main/package.json:18-21]()

## Package Build Order

The build process for the Rowboat Electron application (`apps/x`) follows a specific order to ensure that inter-package dependencies are met. This is managed by the `npm run deps` script in the root `apps/x/package.json` [apps/x/package.json:12]().

The `deps` script executes the following sequence:
1.  `npm run protocol`: Builds `@rowboat/spaces-protocol` located in `harbor/packages/protocol`. This is a dependency for `@x/shared` [apps/x/package.json:13]().
2.  `npm run shared`: Builds `@x/shared` [apps/x/package.json:14]().
3.  `npm run core`: Builds `@x/core` [apps/x/package.json:15]().
4.  `npm run server`: Builds `apps/server` [apps/x/package.json:16]().
5.  `npm run client`: Builds `@x/client` [apps/x/package.json:17]().
6.  `npm run preload`: Builds `apps/preload` [apps/x/package.json:18]().

This ensures that shared libraries and core components are built before applications that depend on them.

The CI workflow `.github/workflows/x-tests.yml` also reflects this build order. For example, the `apps-x-vitest` job first builds `apps/harbor` (which includes `@rowboat/spaces-protocol`) before installing dependencies for `apps/x` and running tests [apps/x/.github/workflows/x-tests.yml:34-36]().

### Diagram: Package Build Order

```mermaid
graph TD
    A["apps/harbor (pnpm install --frozen-lockfile && pnpm -r build)"] --> B["apps/x/packages/shared (npm run build)"]
    B --> C["apps/x/packages/core (npm run build)"]
    C --> D["apps/x/apps/server (npm run build)"]
    D --> E["apps/x/packages/client (npm run build)"]
    E --> F["apps/x/apps/preload (npm run build)"]
    subgraph apps/x
        direction LR
        B
        C
        D
        E
        F
    end
    subgraph CI Workflow (.github/workflows/x-tests.yml)
        A
    end
    subgraph apps/x/package.json scripts
        A_script[npm run protocol]
        B_script[npm run shared]
        C_script[npm run core]
        D_script[npm run server]
        E_script[npm run client]
        F_script[npm run preload]
    end
    A_script --> B_script
    B_script --> C_script
    C_script --> D_script
    D_script --> E_script
    E_script --> F_script
```
Sources:
* [apps/x/package.json:12-18]()
* [apps/x/.github/workflows/x-tests.yml:34-36]()

## esbuild bundle.mjs

The Electron main process code, located in `apps/x/apps/main`, is bundled into a single JavaScript file using `esbuild`. This process is defined in `apps/x/apps/main/bundle.mjs` [apps/x/apps/main/bundle.mjs:1-209]().

The primary reasons for bundling are:
*   **pnpm symlinks**: pnpm uses symlinks for workspace packages. Electron Forge's dependency walker (`flora-colossus`) cannot follow these symlinks, leading to broken dependencies in packaged applications.
*   **Dependency Inlining**: Bundling inlines all dependencies into a single file, effectively eliminating the need for a `node_modules` directory in the final package.

The `bundle.mjs` script is invoked by the `build` script in `apps/x/apps/main/package.json` [apps/x/apps/main/package.json:10](), which is then called by Electron Forge's `generateAssets` hook during packaging.

The `esbuild` configuration in `bundle.mjs` specifies:
*   `entryPoints`: `./dist/main.js` [apps/x/apps/main/bundle.mjs:26]().
*   `bundle`: `true` [apps/x/apps/main/bundle.mjs:27]().
*   `platform`: `node` [apps/x/apps/main/bundle.mjs:28]().
*   `target`: `node20` [apps/x/apps/main/bundle.mjs:29]().
*   `outfile`: `./.package/dist/main.cjs` [apps/x/apps/main/bundle.mjs:30]().
*   `external`: `['electron', 'node-pty', 'uiohook-napi']` [apps/x/apps/main/bundle.mjs:36](). `electron` is provided by the runtime. `node-pty` and `uiohook-napi` are native modules that cannot be inlined and are handled separately (see Native Modules section).
*   `format`: `cjs` (CommonJS) to better handle dynamic `require()` calls from many dependencies [apps/x/apps/main/bundle.mjs:39]().
*   `banner`: Injects a CommonJS polyfill for `import.meta.url` [apps/x/apps/main/bundle.mjs:22, 41]().
*   `define`: Replaces `import.meta.url` with the polyfill and injects environment variables like `POSTHOG_KEY`, `POSTHOG_HOST`, and `ROWBOAT_APP_VERSION` at build time [apps/x/apps/main/bundle.mjs:43-51]().

Sources:
* [apps/x/apps/main/bundle.mjs:1-209]()
* [apps/x/apps/main/package.json:10]()

## Native Modules (node-pty, uiohook-napi)

Native Node.js modules like `node-pty` (for terminal emulation) and `uiohook-napi` (for global keyboard/mouse hooks, used for push-to-talk) cannot be bundled by `esbuild` because their loaders require `.node` binaries relative to their own package directories. Instead, these modules are kept external during bundling and are manually copied into the `.package/node_modules` directory within the Electron app's final structure.

The `bundle.mjs` script handles the staging of these native modules:

### node-pty
1.  **Locate Source**: The script finds the real path of `node-pty` by resolving pnpm's symlink [apps/x/apps/main/bundle.mjs:58-59]().
2.  **Create Destination**: A destination directory `.package/node_modules/node-pty` is created [apps/x/apps/main/bundle.mjs:60-62]().
3.  **Copy Files**: Essential files like `package.json` and the `lib` directory are copied [apps/x/apps/main/bundle.mjs:63-65]().
4.  **Stage Prebuilds**: Only the prebuilt binaries for the *current* platform are copied to avoid unnecessary size and code-signing issues on other platforms (e.g., Mach-O binaries on Windows) [apps/x/apps/main/bundle.mjs:66-76]().
5.  **Set Executable Permissions**: The `spawn-helper` binary within `node-pty`'s prebuilds is explicitly made executable (`0o755`) to prevent PTY spawn failures [apps/x/apps/main/bundle.mjs:77-80]().
6.  **Self-Healing (node-gyp rebuild)**: If a prebuilt binary for the host platform is not found (e.g., on Linux, which `node-pty` doesn't ship prebuilds for), the script attempts to compile the native module using `node-gyp rebuild` within the `node-pty` source directory. This ensures the app works on platforms without prebuilts and acts as a safety net for development and CI [apps/x/apps/main/bundle.mjs:81-102]().

### uiohook-napi
1.  **Locate Source**: Similar to `node-pty`, the real path of `uiohook-napi` is resolved [apps/x/apps/main/bundle.mjs:109]().
2.  **Create Destination**: A destination directory `.package/node_modules/uiohook-napi` is created [apps/x/apps/main/bundle.mjs:110-111]().
3.  **Copy Files**: `package.json` and the `dist` directory are copied [apps/x/apps/main/bundle.mjs:112-114]().
4.  **Stage Prebuilds**: Only the current platform's prebuilt binaries are copied [apps/x/apps/main/bundle.mjs:115-122]().
5.  **Stage node-gyp-build**: The `node-gyp-build` loader itself, which `uiohook-napi` uses to resolve its prebuilds, is also copied into `.package/node_modules` [apps/x/apps/main/bundle.mjs:123-128]().

This meticulous staging ensures that these critical native modules function correctly within the packaged Electron application across different operating systems.

Sources:
* [apps/x/apps/main/bundle.mjs:58-129]()
* [apps/x/pnpm-workspace.yaml:5-15]()
* [apps/x/.github/workflows/electron-build.yml:174-185]()

## ACP Adapter Staging

Agent Client Protocol (ACP) adapters, such as `@agentclientprotocol/claude-agent-acp` and `@agentclientprotocol/codex-acp`, are crucial for Code Mode. These adapters are spawned as separate Node.js processes and must exist as real on-disk files, making them incompatible with `esbuild`'s inlining. Electron Forge's default behavior of stripping `node_modules` from the workspace also necessitates special handling.

The `forge.config.cjs` file in `apps/x/apps/main` contains a custom staging mechanism (`stageAcpAdapters` function) to ensure these adapters and their dependencies are correctly included in the packaged application [apps/x/apps/main/forge.config.cjs:95-126]().

### Why Custom Staging?
*   **Dynamic Resolution**: Code Mode spawns each adapter using `node <entry>` and locates it via `require.resolve`. This requires the adapter to be a physical file.
*   **pnpm Symlinks**: pnpm's symlinked `node_modules` structure is not compatible with Forge's dependency resolution for this use case.
*   **Dependency Closure**: The full dependency closure of each adapter must be staged.

### Staging Process (`stageAcpAdapters`)
1.  **Identify Adapters**: The `ACP_ADAPTERS` array lists the adapters to be staged [apps/x/apps/main/forge.config.cjs:67-69]().
2.  **Exclude Native Engines**: The actual native engine binaries (e.g., `@anthropic-ai/claude-agent-sdk-*`) are *not* bundled. These are provisioned on demand into `~/.rowboat/engines` at runtime to keep the installer size small [apps/x/apps/main/forge.config.cjs:71-75](). The `isAcpNativeEngine` function identifies these packages [apps/x/apps/main/forge.config.cjs:73-75]().
3.  **Reconstruct `node_modules`**: The `stageAcpAdapters` function reconstructs an npm-style `node_modules` directory for the adapters. It dereferences pnpm's symlinks.
4.  **Hoisting and Nesting**:
    *   Packages are initially *hoisted* to the top-level `node_modules` to keep the dependency tree shallow and avoid Windows' `MAX_PATH` limit [apps/x/apps/main/forge.config.cjs:50-54, 113-117]().
    *   If a different version of a package is already hoisted, the conflicting version is *nested* under its requirer [apps/x/apps/main/forge.config.cjs:117-124]().
5.  **Recursive Installation**: The `install` function recursively copies dependencies, handling cycles and ensuring correct placement [apps/x/apps/main/forge.config.cjs:108-124]().
6.  **Verification**: A `verifyAcpStaging` function (not fully shown in provided code, but mentioned in comments) asserts that every dependency edge was correctly resolved and staged [apps/x/apps/main/forge.config.cjs:65]().

This complex staging process ensures that Code Mode functions correctly in the final packaged application without bloating the installer with large native engine binaries.

### Diagram: ACP Adapter Staging Logic

```mermaid
graph TD
    A[Start staging ACP Adapters] --> B{Is package a native engine?};
    B -- Yes --> C[Skip staging (provisioned on demand)];
    B -- No --> D{Is package already hoisted at root?};
    D -- Yes --> E{Is hoisted version identical?};
    E -- Yes --> F[Reuse existing hoisted package];
    E -- No --> G[Nest package under requirer];
    D -- No --> H[Hoist package to top-level node_modules];
    H --> I[Record hoisted version];
    G --> J[Copy package and its dependencies recursively];
    F --> J;
    C --> K[Continue to next package];
    J --> K;
    K --> L[End staging];

    subgraph stageAcpAdapters(apps/x/apps/main/forge.config.cjs)
        B
        C
        D
        E
        F
        G
        H
        I
        J
        K
    end
```
Sources:
* [apps/x/apps/main/forge.config.cjs:37-126]()
* [apps/x/packages/core/src/code-mode/acp/engine-provisioner.ts:1-12]()
* [apps/x/packages/core/src/code-mode/acp/engine-manifest.ts]() (not shown, but referenced)

## Dev Sandbox and Dev Server

Rowboat provides a development sandbox environment and a development server to facilitate local development and testing.

### Dev Sandbox

The `dev:sandbox` script in `apps/x/package.json` [apps/x/package.json:8]() is designed to launch a sandboxed development instance. This script executes `node scripts/dev-sandbox.mjs`.

The purpose of the dev sandbox is to:
*   **Isolate Instances**: Allow developers to run multiple Rowboat instances concurrently without conflicts.
*   **Custom Configuration**: Provide a clean environment for testing specific features or configurations.

The `DEV_SANDBOX.md` file (not fully shown) likely contains more details on how to use and configure this environment. A key aspect of sandboxing is managing ports and hostnames. For example, the `ROWBOAT_APPS_PORT` environment variable can override the default `APPS_PORT` (3210) for Rowboat Apps, ensuring that sandboxed instances use unique ports [apps/x/packages/core/src/apps/constants.ts:9-13](). The `appOrigin` function constructs the full URL for an app within this sandboxed environment, using a `*.apps.localhost` suffix [apps/x/packages/core/src/apps/constants.ts:50-51]().

### Dev Server

The main development server for the Electron application is launched via `npm run dev` in `apps/x/package.json` [apps/x/package.json:7](). This script uses `concurrently` to run both the renderer and main processes simultaneously:
1.  `npm run renderer`: Starts the renderer process (likely a Vite development server) [apps/x/package.json:9]().
2.  `npm run main`: Waits for the renderer to be available on `http://localhost:5173` using `wait-on`, then builds and starts the Electron main process [apps/x/package.json:17]().

This setup allows for hot-reloading and rapid iteration during development.

Sources:
* [apps/x/package.json:7-9]()
* [apps/x/package.json:17]()
* [apps/x/scripts/dev-sandbox.mjs]() (not shown, but referenced)
* [apps/x/packages/core/src/apps/constants.ts:9-13]()
* [apps/x/packages/core/src/apps/constants.ts:50-51]()
* [apps/x/DEV_SANDBOX.md]() (not shown, but referenced)

---

# Page: Packaging and Distribution

# Packaging and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/electron-build.yml](.github/workflows/electron-build.yml)
- [apps/x/apps/main/bundle.mjs](apps/x/apps/main/bundle.mjs)
- [apps/x/apps/main/forge.config.cjs](apps/x/apps/main/forge.config.cjs)
- [apps/x/apps/main/package.json](apps/x/apps/main/package.json)
- [apps/x/apps/main/src/menu.ts](apps/x/apps/main/src/menu.ts)
- [apps/x/apps/main/src/updater.ts](apps/x/apps/main/src/updater.ts)
- [apps/x/apps/main/src/zoom.ts](apps/x/apps/main/src/zoom.ts)
- [apps/x/apps/renderer/src/components/about-dialog.test.tsx](apps/x/apps/renderer/src/components/about-dialog.test.tsx)
- [apps/x/apps/renderer/src/components/about-dialog.tsx](apps/x/apps/renderer/src/components/about-dialog.tsx)
- [apps/x/apps/renderer/src/components/update-card.tsx](apps/x/apps/renderer/src/components/update-card.tsx)
- [apps/x/pnpm-lock.yaml](apps/x/pnpm-lock.yaml)

</details>



This document covers the build, packaging, and distribution system for the Rowboat desktop application (Rowboat X). It explains how the Electron app is bundled for production, platform-specific packaging configurations, code signing/notarization workflows, auto-update mechanisms, and the CI/CD pipeline for releases.

## Overview

The Rowboat desktop application uses **Electron Forge** as its build and distribution framework. The distribution pipeline consists of:

1.  **Pre-packaging build**: TypeScript compilation and esbuild bundling via the `generateAssets` hook.
2.  **Packaging**: Platform-specific packaging via Electron Forge makers.
3.  **Code signing**: macOS certificate signing/notarization and Windows Azure Trusted Signing.
4.  **Publishing**: GitHub Releases distribution using the `@electron-forge/publisher-github`.
5.  **Auto-updates**: Update delivery via a custom `updater.ts` implementation driving Electron's `autoUpdater`.

Sources: [apps/x/apps/main/forge.config.cjs:1-124](), [apps/x/apps/main/package.json:9-14](), [apps/x/apps/main/src/updater.ts:52-117]()

## Build System Architecture

### Bundle Process

The desktop app uses a **two-stage build process** to handle `pnpm` workspace dependencies and native modules. Electron Forge's default dependency walker cannot follow the symlinks used by `pnpm` for internal packages like `@x/core` and `@x/shared`. To resolve this, the main process is bundled into a single file using `esbuild`, while native modules are manually staged.

**Natural Language to Code Entity Space: Build Flow**

| Stage | Code Entity / Tool | Input | Output |
| :--- | :--- | :--- | :--- |
| **TS Compile** | `tsc` | `src/**/*.ts` | `dist/main.js` |
| **Asset Hook** | `generateAssets` | `forge.config.cjs` | `.package/` directory |
| **Bundling** | `bundle.mjs` | `dist/main.js` | `.package/dist/main.cjs` |
| **Native Staging** | `bundle.mjs` | `node_modules/` | `.package/node_modules/` |
| **Packaging** | `electron-forge package` | `.package/` | `out/Rowboat-darwin-arm64/` |

Sources: [apps/x/apps/main/bundle.mjs:1-10](), [apps/x/apps/main/forge.config.cjs:206-270]()

### esbuild Configuration

The `bundle.mjs` script creates a single CommonJS bundle. Since the final output is CJS but the source uses ESM patterns, a polyfill for `import.meta.url` is injected via a banner. Native modules like `node-pty` and `uiohook-napi` are marked as external because their loaders require platform-specific `.node` binaries relative to their own package directories.

```javascript
// apps/x/apps/main/bundle.mjs:25-52
await esbuild.build({
  entryPoints: ['./dist/main.js'],
  bundle: true,
  platform: 'node',
  target: 'node20',
  outfile: './.package/dist/main.cjs',
  external: ['electron', 'node-pty', 'uiohook-napi'],
  format: 'cjs',
  banner: { js: cjsBanner },
  define: {
    'import.meta.url': '__import_meta_url',
    'process.env.POSTHOG_KEY': JSON.stringify(process.env.VITE_PUBLIC_POSTHOG_KEY ?? ''),
    'process.env.POSTHOG_HOST': JSON.stringify(process.env.VITE_PUBLIC_POSTHOG_HOST ?? 'https://us.i.posthog.com'),
    'process.env.ROWBOAT_APP_VERSION': JSON.stringify(pkg.version ?? ''),
  },
});
```

Sources: [apps/x/apps/main/bundle.mjs:25-52](), [apps/x/apps/main/package.json:5-7]()

### Native Module and ACP Staging

Because Rowboat spawns separate processes for Code Mode adapters, these must be staged as real files rather than inlined. The `forge.config.cjs` includes a `stageAcpAdapters` function that reconstructs a flattened `node_modules` tree, dereferencing `pnpm` symlinks to avoid `MAX_PATH` limits on Windows while ensuring version conflicts are handled via nesting.

*   **node-pty**: Staged with platform-specific prebuilds. On Linux, if prebuilds are missing, it triggers a `node-gyp rebuild` during bundling [apps/x/apps/main/bundle.mjs:58-103]().
*   **ACP Adapters**: `@agentclientprotocol/claude-agent-acp` and `@agentclientprotocol/codex-acp` are staged into the app bundle so they can be located via `require.resolve` at runtime [apps/x/apps/main/forge.config.cjs:37-69]().

Sources: [apps/x/apps/main/bundle.mjs:54-130](), [apps/x/apps/main/forge.config.cjs:95-163]()

## Packaging Configuration

### packagerConfig

The `packagerConfig` defines the application identity and security permissions. It uses an `ignore` function to ensure only the `.package/` directory and staged native modules are included.

| Property | Value | Description |
| :--- | :--- | :--- |
| `executableName` | `rowboat` | Name of the binary [apps/x/apps/main/forge.config.cjs:203]() |
| `appBundleId` | `com.rowboat.app` | macOS Bundle ID [apps/x/apps/main/forge.config.cjs:204]() |
| `osxSign` | `entitlements.plist` | Entitlements for audio and sandbox [apps/x/apps/main/forge.config.cjs:208-212]() |
| `ignore` | `Function` | Filters out source files and workspace `node_modules` [apps/x/apps/main/forge.config.cjs:218-226]() |

Sources: [apps/x/apps/main/forge.config.cjs:202-231]()

## Platform-Specific Distribution

### Makers Configuration

Rowboat supports macOS, Windows, and Linux via specific makers.

```mermaid
graph LR
    Forge["Electron_Forge"] --> DMG["@electron-forge/maker-dmg_macOS"]
    Forge --> Squirrel["@electron-forge/maker-squirrel_Windows"]
    Forge --> Deb["@electron-forge/maker-deb_Linux"]
    Forge --> RPM["@electron-forge/maker-rpm_Linux"]
    Forge --> Zip["@electron-forge/maker-zip_Universal"]
```

*   **macOS**: Uses `ULFO` format for DMG creation with architecture-specific naming [apps/x/apps/main/forge.config.cjs:237-242]().
*   **Windows**: Uses Squirrel.Windows. It includes a custom `install-loading.gif` for the installer UI [apps/x/apps/main/forge.config.cjs:244-252]().
*   **Linux**: Generates `.deb` and `.rpm` packages. CI explicitly skips the Arch Linux (`pacman`) maker as it requires `makepkg` [apps/x/apps/main/forge.config.cjs:8-12]().

Sources: [apps/x/apps/main/forge.config.cjs:232-266]()

## Code Signing and Notarization

### macOS Notarization

For macOS, the app is signed and notarized using Apple ID credentials provided in the environment.

```javascript
// apps/x/apps/main/forge.config.cjs:213-217
osxNotarize: {
    appleId: process.env.APPLE_ID,
    appleIdPassword: process.env.APPLE_PASSWORD,
    teamId: process.env.APPLE_TEAM_ID
},
```

### Windows Azure Trusted Signing

Windows builds in CI use **Azure Trusted Signing**. The workflow downloads the Azure dlib and provides a `metadata.json` file. The `WINDOWS_SIGN` configuration in Forge points `signtool` to this dlib for cloud-based signing.

Sources: [apps/x/apps/main/forge.config.cjs:15-35](), [.github/workflows/electron-build.yml:236-258]()

## Auto-Update System

Rowboat implements a custom update flow in `updater.ts` that interacts with Electron's `autoUpdater` and `update.electronjs.org`.

### Update Lifecycle

1.  **Initialization**: `initUpdater()` sets the feed URL based on the platform and architecture [apps/x/apps/main/src/updater.ts:52-117]().
2.  **Staging**: When an update is downloaded, the `update-downloaded` event triggers.
3.  **Release Notes**: The system attempts to backfill release notes by fetching the GitHub API for the specific tag [apps/x/apps/main/src/updater.ts:124-141]().
4.  **UI Notification**: The renderer process displays an `UpdateCard` [apps/x/apps/renderer/src/components/update-card.tsx:20]().
5.  **Installation**: `quitAndInstallUpdate()` is called when the user clicks "Restart now" [apps/x/apps/main/src/updater.ts:161-164]().

**Natural Language to Code Entity Space: Updater Flow**

```mermaid
sequenceDiagram
    participant Main as "Main Process (updater.ts)"
    participant Squirrel as "Electron autoUpdater"
    participant GH as "GitHub API"
    participant Rend as "Renderer (UpdateCard.tsx)"

    Main->>Squirrel: checkForUpdates()
    Squirrel->>Squirrel: Download Update
    Squirrel->>Main: 'update-downloaded'
    Main->>GH: backfillReleaseNotes(tag)
    Main->>Rend: IPC 'updater:status' (ready)
    Rend->>Main: IPC 'updater:quitAndInstall'
    Main->>Squirrel: quitAndInstall()
```

Sources: [apps/x/apps/main/src/updater.ts:1-164](), [apps/x/apps/renderer/src/components/update-card.tsx:1-116]()

## CI/CD Pipeline

The release process is automated via GitHub Actions in `.github/workflows/electron-build.yml`.

### Release Workflow

1.  **Trigger**: On published release [ .github/workflows/electron-build.yml:3-5]().
2.  **Version Sync**: Extracts the version from the Git tag and updates all `package.json` files [ .github/workflows/electron-build.yml:30-55]().
3.  **Linux Native Build**: Explicitly builds `node-pty` for Linux-x64 to ensure the binary is present for staging [ .github/workflows/electron-build.yml:166-177]().
4.  **Publish**: Runs `electron-forge publish` which executes the build hooks and uploads artifacts to the GitHub release [ .github/workflows/electron-build.yml:98-99]().

Sources: [.github/workflows/electron-build.yml:1-270](), [apps/x/apps/main/package.json:9-14]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/x-tests.yml](.github/workflows/x-tests.yml)
- [apps/harbor/packages/server/src/directory.ts](apps/harbor/packages/server/src/directory.ts)
- [apps/harbor/packages/server/src/index.ts](apps/harbor/packages/server/src/index.ts)
- [apps/harbor/packages/server/test/auth-oidc.test.ts](apps/harbor/packages/server/test/auth-oidc.test.ts)
- [apps/harbor/packages/server/test/helpers.ts](apps/harbor/packages/server/test/helpers.ts)
- [apps/x/DEV_SANDBOX.md](apps/x/DEV_SANDBOX.md)
- [apps/x/apps/main/src/node-guard.ts](apps/x/apps/main/src/node-guard.ts)
- [apps/x/apps/renderer/src/components/chat-session.tsx](apps/x/apps/renderer/src/components/chat-session.tsx)
- [apps/x/apps/renderer/src/components/turn-conversation.tsx](apps/x/apps/renderer/src/components/turn-conversation.tsx)
- [apps/x/apps/renderer/src/lib/chat-conversation.ts](apps/x/apps/renderer/src/lib/chat-conversation.ts)
- [apps/x/apps/renderer/src/lib/session-chat/test-fixtures.ts](apps/x/apps/renderer/src/lib/session-chat/test-fixtures.ts)
- [apps/x/apps/renderer/src/lib/session-chat/turn-view.test.ts](apps/x/apps/renderer/src/lib/session-chat/turn-view.test.ts)
- [apps/x/apps/renderer/src/lib/session-chat/turn-view.ts](apps/x/apps/renderer/src/lib/session-chat/turn-view.ts)
- [apps/x/apps/server/src/config.ts](apps/x/apps/server/src/config.ts)
- [apps/x/package.json](apps/x/package.json)
- [apps/x/packages/core/src/apps/constants.ts](apps/x/packages/core/src/apps/constants.ts)
- [apps/x/packages/core/src/runtime/assembly/headless.test.ts](apps/x/packages/core/src/runtime/assembly/headless.test.ts)
- [apps/x/packages/core/src/runtime/tools/types.ts](apps/x/packages/core/src/runtime/tools/types.ts)
- [apps/x/packages/core/src/runtime/turns/api.ts](apps/x/packages/core/src/runtime/turns/api.ts)
- [apps/x/packages/core/src/runtime/turns/bridges/real-agent-resolver.test.ts](apps/x/packages/core/src/runtime/turns/bridges/real-agent-resolver.test.ts)
- [apps/x/packages/core/src/runtime/turns/bridges/real-tool-registry.test.ts](apps/x/packages/core/src/runtime/turns/bridges/real-tool-registry.test.ts)
- [apps/x/packages/core/src/runtime/turns/bridges/real-tool-registry.ts](apps/x/packages/core/src/runtime/turns/bridges/real-tool-registry.ts)
- [apps/x/packages/core/src/runtime/turns/fs-repo.ts](apps/x/packages/core/src/runtime/turns/fs-repo.ts)
- [apps/x/packages/core/src/runtime/turns/in-memory-turn-repo.ts](apps/x/packages/core/src/runtime/turns/in-memory-turn-repo.ts)
- [apps/x/packages/core/src/runtime/turns/repo.ts](apps/x/packages/core/src/runtime/turns/repo.ts)
- [apps/x/packages/shared/package.json](apps/x/packages/shared/package.json)
- [apps/x/scripts/dev-sandbox.mjs](apps/x/scripts/dev-sandbox.mjs)

</details>



This page details the testing methodologies and infrastructure employed across the Rowboat codebase. It covers the use of Vitest for unit and integration tests in the `core`, `shared`, and `renderer` packages, including snapshot and fixture patterns. It also describes the conformance tests for the Harbor server and the `x-tests` CI workflow that orchestrates these tests.

## Vitest Suites

The Rowboat monorepo utilizes [Vitest](https://vitest.dev/) as its primary testing framework. Tests are organized by package, with dedicated test suites for `@x/core`, `@x/shared`, and `apps/renderer`.

### Core Package Tests

The `@x/core` package, which contains the agent execution core, includes unit tests for its various components. For example, the `HeadlessAgentRunner` and related utilities are tested to ensure correct behavior of agent execution and turn processing [apps/x/packages/core/src/runtime/assembly/headless.test.ts:1-309]().

A key aspect of core testing involves the `ITurnRuntime` interface and its implementations. Tests often mock this interface to isolate the logic under test.

```typescript
class FakeRuntime implements ITurnRuntime {
    createInputs: CreateTurnInput[] = [];
    constructor(
        private readonly log: TEvent[],
        private readonly outcome: TurnOutcome,
    ) {}

    async createTurn(input: CreateTurnInput): Promise<string> {
        this.createInputs.push(input);
        return TURN_ID;
    }

    advanceTurn(): TurnExecution {
        return {
            events: (async function* () {})(),
            outcome: Promise.resolve(this.outcome),
        };
    }

    async getTurn() {
        return { turnId: TURN_ID, events: this.log };
    }

    async deleteTurn(): Promise<void> {}
}
```
*Code Citation: [apps/x/packages/core/src/runtime/assembly/headless.test.ts:139-163]()*

This `FakeRuntime` allows tests to control the events and outcomes of a turn, enabling focused testing of components that interact with the turn runtime [apps/x/packages/core/src/runtime/assembly/headless.test.ts:172-185]().

Another example is the `RealToolRegistry` which handles tool execution. Its tests verify how tool results are mapped, especially concerning error envelopes and success states [apps/x/packages/core/src/runtime/turns/bridges/real-tool-registry.test.ts:89-144](). It also ensures proper interaction with the `IAbortRegistry` for managing tool execution lifecycles [apps/x/packages/core/src/runtime/turns/bridges/real-tool-registry.test.ts:147-164]().

Sources:
* [apps/x/packages/core/src/runtime/assembly/headless.test.ts]()
* [apps/x/packages/core/src/runtime/turns/bridges/real-tool-registry.test.ts]()
* [apps/x/packages/core/src/runtime/turns/api.ts]()
* [apps/x/packages/core/src/runtime/tools/types.ts]()

### Shared Package Tests

The `@x/shared` package contains common utilities and types used across the monorepo. Its tests ensure the correctness of shared logic, such as data structures and helper functions. The `package.json` for `@x/shared` explicitly defines `vitest run` for its test script [apps/x/packages/shared/package.json:11]().

Sources:
* [apps/x/packages/shared/package.json]()

### Renderer Package Tests

The `apps/renderer` package, responsible for the Electron app's UI, includes tests for its presentation logic and data transformations. A significant portion of these tests focuses on how turn events are processed and rendered into conversational UI elements.

The `turn-view.ts` module, which derives view shapes from raw turn states, is extensively tested using fixtures. These tests verify:
*   **Overlay application**: How ephemeral streaming buffers (`LiveOverlay`) are accumulated and cleared [apps/x/apps/renderer/src/lib/session-chat/turn-view.test.ts:42-92]().
*   **Voice output processing**: Extraction of speakable segments from `<voice>` tags, including early clause emission logic [apps/x/apps/renderer/src/lib/session-chat/turn-view.test.ts:95-155]().
*   **Conversation item mapping**: How raw turn events are transformed into `ConversationItem` types (e.g., `ChatMessage`, `ToolCall`, `ErrorMessage`) [apps/x/apps/renderer/src/lib/session-chat/turn-view.test.ts:157-179]().

Test fixtures, defined in `test-fixtures.ts`, provide a consistent way to generate `TurnEvent` sequences for testing various scenarios [apps/x/apps/renderer/src/lib/session-chat/test-fixtures.ts:1-172]().

```typescript
// Compact turn-event builders for renderer tests. Sequences must satisfy the
// shared reducer's invariants (reduceTurn is what the store runs on them).

export type TEvent = z.infer<typeof TurnEvent>

export const TS = '2026-07-02T10:00:00Z'

export const FIXTURE_AGENT: z.infer<typeof ResolvedAgent> = {
  agentId: 'copilot',
  systemPrompt: 'SYS',
  model: { provider: 'openai', model: 'gpt-fixture' },
  tools: [],
}

export function user(text: string) {
  return { role: 'user' as const, content: text }
}

export function assistantText(text: string) {
  return { role: 'assistant' as const, content: text }
}

export function toolCallPart(id: string, name: string, args: unknown = {}) {
  return { type: 'tool-call' as const, toolCallId: id, toolName: name, arguments: args }
}

export function created(
  turnId: string,
  sessionId: string,
  input: ReturnType<typeof user> = user('hello'),
): Extract<TEvent, { type: 'turn_created' }> {
  return {
    type: 'turn_created',
    schemaVersion: 1,
    turnId,
    ts: TS,
    sessionId,
    agent: { requested: { agentId: 'copilot' }, resolved: FIXTURE_AGENT },
    context: [],
    input,
    config: { autoPermission: false, humanAvailable: true, maxModelCalls: 20 },
  }
}
// ... more fixture functions
```
*Code Citation: [apps/x/apps/renderer/src/lib/session-chat/test-fixtures.ts:5-46]()*

These fixtures allow for deterministic and repeatable testing of the `buildTurnConversation` function, which is central to rendering chat transcripts [apps/x/apps/renderer/src/lib/session-chat/turn-view.test.ts:157-179]().

Sources:
* [apps/x/apps/renderer/src/lib/session-chat/turn-view.ts]()
* [apps/x/apps/renderer/src/lib/session-chat/turn-view.test.ts]()
* [apps/x/apps/renderer/src/lib/session-chat/test-fixtures.ts]()
* [apps/x/apps/renderer/src/lib/chat-conversation.ts]()
* [apps/x/apps/renderer/src/components/chat-session.tsx]()
* [apps/x/apps/renderer/src/components/turn-conversation.tsx]()

### Snapshot Testing

While not explicitly detailed in the provided snippets, snapshot testing is a common pattern in UI-related tests (like those in `apps/renderer`). It involves capturing the rendered output of a component or the serialized state of an object and comparing it against a previously stored snapshot. This helps in detecting unintended UI changes or data structure modifications.

## Harbor Server Conformance Tests

The `apps/harbor` package, which implements the Spaces backend, has its own set of comprehensive conformance tests. These tests cover:
*   **Merge-fixture conformance**: Ensuring that the server correctly handles data merging logic.
*   **REST/WebSocket/MCP faces**: Verifying the functionality of its various communication interfaces.
*   **Spec §11 day-in-the-life**: A full end-to-end test scenario run on both in-memory and Postgres (using in-process PGlite) databases.
*   **Blob-store conformance**: Testing the storage and retrieval of binary data.

The `apps/harbor/package.json` defines `pnpm -r test` to run these tests [apps/harbor/packages/server/test/auth-oidc.test.ts:1-1](). The CI workflow specifically calls out these tests [apps/harbor/packages/server/test/auth-oidc.test.ts:1-1]().

Sources:
* [apps/harbor/packages/server/test/auth-oidc.test.ts]()
* [apps/harbor/packages/server/test/helpers.ts]()
* [apps/harbor/packages/server/src/index.ts]()
* [apps/harbor/packages/server/src/directory.ts]()

## CI Workflow: `x-tests.yml`

The `.github/workflows/x-tests.yml` GitHub Actions workflow orchestrates the testing process for the `apps/x` and `apps/harbor` components. This workflow is triggered on pull requests, pushes to `main`, and manual `workflow_dispatch` events [apps/x/packages/core/src/apps/constants.ts:1-1]().

### Workflow Structure

The workflow consists of several jobs:

1.  **`apps-x-vitest`**: Runs the Vitest suites for `apps/x` (including `packages/shared`, `packages/core`, and `apps/renderer`).
    *   **Setup**: Checks out code, sets up pnpm and Node.js.
    *   **Harbor Build**: Builds `apps/harbor` first because `apps/x` consumes `@rowboat/spaces-protocol` (from `harbor/packages/protocol`) and the stub Harbor (for core tests) via `link:` dependencies [apps/x/packages/core/src/apps/constants.ts:1-1]().
    *   **Install Dependencies**: Installs `apps/x` dependencies.
    *   **Linting**: Runs `npm run lint` for `apps/x` (excluding `apps/renderer` for now) [apps/x/packages/core/src/apps/constants.ts:1-1]().
    *   **Run Vitest Suites**: Executes `npm test` which, as defined in `apps/x/package.json`, runs tests for `shared`, `core`, `server`, and `renderer` sequentially [apps/x/package.json:20-24]().
    *   **Typecheck**: Runs `npm run typecheck` to catch type errors in test files [apps/x/packages/core/src/apps/constants.ts:1-1]().

2.  **`apps-harbor-vitest`**: Runs typechecking and tests for `apps/harbor`.
    *   **Setup**: Similar to `apps-x-vitest`.
    *   **Install Dependencies**: Installs `apps/harbor` dependencies.
    *   **Build Packages**: Builds all packages within the `apps/harbor` workspace.
    *   **Typecheck**: Runs `pnpm -r typecheck` for `apps/harbor` packages.
    *   **Run Tests**: Executes `pnpm -r test` for `apps/harbor` packages, covering conformance tests mentioned above [apps/x/packages/core/src/apps/constants.ts:1-1]().

3.  **`apps-x-electron-package`**: Performs a smoke test of the Electron app packaging process.
    *   **Setup**: Similar to previous jobs.
    *   **Harbor Build**: Builds `apps/harbor` as a dependency.
    *   **Install Dependencies**: Installs `apps/x` dependencies.
    *   **Package Electron app**: Runs `npm run package` in `apps/x/apps/main` with code signing skipped, verifying that the application can be successfully packaged [apps/x/packages/core/src/apps/constants.ts:1-1]().

### CI Workflow Diagram

```mermaid
graph TD
    A[Pull Request / Push to main / Workflow Dispatch] --> B{apps-x-vitest}
    A --> C{apps-harbor-vitest}
    A --> D{apps-x-electron-package}

    B -- Depends on --> B1[Checkout Code]
    B1 --> B2[Setup pnpm & Node.js]
    B2 --> B3[Build apps/harbor (link deps)]
    B3 --> B4[Install apps/x Dependencies]
    B4 --> B5[Lint apps/x]
    B5 --> B6[Run apps/x Vitest Suites]
    B6 --> B7[Typecheck apps/x Packages]

    C -- Depends on --> C1[Checkout Code]
    C1 --> C2[Setup pnpm & Node.js]
    C2 --> C3[Install apps/harbor Dependencies]
    C3 --> C4[Build apps/harbor Packages]
    C4 --> C5[Typecheck apps/harbor]
    C5 --> C6[Run apps/harbor Tests]

    D -- Depends on --> D1[Checkout Code]
    D1 --> D2[Setup pnpm & Node.js]
    D2 --> D3[Build apps/harbor (link deps)]
    D3 --> D4[Install apps/x Dependencies]
    D4 --> D5[Package Electron app (smoke test)]

    B6 -- Runs --> B6a[test:shared]
    B6a --> B6b[test:core]
    B6b --> B6c[test:server]
    B6c --> B6d[test:renderer]

    C6 -- Runs --> C6a[Merge-fixture conformance]
    C6a --> C6b[REST/WS/MCP faces]
    C6b --> C6c[Spec §11 day-in-the-life (memory/Postgres)]
    C6c --> C6d[Blob-store conformance]
```
*CI Workflow Overview*

Sources:
* [.github/workflows/x-tests.yml]()
* [apps/x/package.json]()
* [apps/x/packages/core/src/apps/constants.ts]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [apps/harbor/CONTRACT.md](apps/harbor/CONTRACT.md)
- [apps/harbor/packages/protocol/src/api.ts](apps/harbor/packages/protocol/src/api.ts)
- [apps/harbor/packages/server/src/http.ts](apps/harbor/packages/server/src/http.ts)
- [apps/harbor/packages/server/src/memory-store.ts](apps/harbor/packages/server/src/memory-store.ts)
- [apps/harbor/packages/server/src/migrations.ts](apps/harbor/packages/server/src/migrations.ts)
- [apps/harbor/packages/server/src/pg-store.ts](apps/harbor/packages/server/src/pg-store.ts)
- [apps/harbor/packages/server/src/service.ts](apps/harbor/packages/server/src/service.ts)
- [apps/harbor/packages/server/src/store.ts](apps/harbor/packages/server/src/store.ts)
- [apps/harbor/packages/server/test/api.test.ts](apps/harbor/packages/server/test/api.test.ts)
- [apps/harbor/packages/server/test/pg-store.test.ts](apps/harbor/packages/server/test/pg-store.test.ts)
- [apps/x/apps/main/src/ipc.ts](apps/x/apps/main/src/ipc.ts)
- [apps/x/apps/main/src/main.ts](apps/x/apps/main/src/main.ts)
- [apps/x/apps/renderer/src/App.tsx](apps/x/apps/renderer/src/App.tsx)
- [apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx](apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx)
- [apps/x/apps/renderer/src/components/chat-sidebar.tsx](apps/x/apps/renderer/src/components/chat-sidebar.tsx)
- [apps/x/apps/renderer/src/components/settings-dialog.tsx](apps/x/apps/renderer/src/components/settings-dialog.tsx)
- [apps/x/demo.gif](apps/x/demo.gif)
- [apps/x/packages/core/docs/turn-runtime-design.md](apps/x/packages/core/docs/turn-runtime-design.md)
- [apps/x/packages/core/src/config/turn_limits.test.ts](apps/x/packages/core/src/config/turn_limits.test.ts)
- [apps/x/packages/core/src/config/turn_limits.ts](apps/x/packages/core/src/config/turn_limits.ts)
- [apps/x/packages/core/src/di/container.ts](apps/x/packages/core/src/di/container.ts)
- [apps/x/packages/core/src/runtime/assembly/spawn-agent.test.ts](apps/x/packages/core/src/runtime/assembly/spawn-agent.test.ts)
- [apps/x/packages/core/src/runtime/assembly/spawn-agent.ts](apps/x/packages/core/src/runtime/assembly/spawn-agent.ts)
- [apps/x/packages/core/src/runtime/turns/bridges/index.ts](apps/x/packages/core/src/runtime/turns/bridges/index.ts)
- [apps/x/packages/core/src/runtime/turns/runtime.test.ts](apps/x/packages/core/src/runtime/turns/runtime.test.ts)
- [apps/x/packages/core/src/runtime/turns/runtime.ts](apps/x/packages/core/src/runtime/turns/runtime.ts)
- [apps/x/packages/core/src/spaces/client.ts](apps/x/packages/core/src/spaces/client.ts)
- [apps/x/packages/shared/src/index.ts](apps/x/packages/shared/src/index.ts)
- [apps/x/packages/shared/src/ipc.ts](apps/x/packages/shared/src/ipc.ts)
- [apps/x/packages/shared/src/turn-limits.ts](apps/x/packages/shared/src/turn-limits.ts)
- [apps/x/packages/shared/src/turns.test.ts](apps/x/packages/shared/src/turns.test.ts)
- [apps/x/packages/shared/src/turns.ts](apps/x/packages/shared/src/turns.ts)

</details>



This glossary defines technical terms, architectural components, and domain-specific jargon used across the Rowboat ecosystem (Desktop, Web, and CLI).

## Core Concepts & Domain Terms

### Brain
The central knowledge graph of Rowboat, which indexes a user's work (email, meetings, Slack, assistant conversations) into a living, Obsidian-style backlinked knowledge graph [README.md:61-63](). This graph is stored as plain Markdown files on the user's machine [README.md:177-179]().

### Workspace
The local directory (`~/.rowboat`) where all of Rowboat's data, including the knowledge graph, configurations, and session logs, are stored [apps/x/packages/shared/src/ipc.ts:158-162](). This adheres to the local-first philosophy.
Sources: [README.md:177-179](), [apps/x/packages/shared/src/ipc.ts:158-162]()

### Turn
A fundamental unit of agent execution, representing all work initiated by a single user input or steering message. A turn includes model requests, tool calls, permission checks, and ultimately, a final response or suspension [apps/x/packages/core/docs/turn-runtime-design.md:64-77]().
*   **Implementation:** The `TurnRuntime` class orchestrates the execution of a turn [apps/x/packages/core/src/runtime/turns/runtime.ts:86-126]().
Sources: [apps/x/packages/core/docs/turn-runtime-design.md:64-77](), [apps/x/packages/core/src/runtime/turns/runtime.ts:86-126]()

### Session
A higher-level concept that groups related turns into a continuous conversation. Sessions manage turn ordering, queued user messages, context construction, and pruning [apps/x/packages/core/docs/turn-runtime-design.md:81-95](). A turn can optionally belong to a session via `sessionId` [apps/x/packages/core/src/runtime/turns/runtime.ts:165-165]().
Sources: [apps/x/packages/core/docs/turn-runtime-design.md:81-95](), [apps/x/packages/core/src/runtime/turns/runtime.ts:165-165]()

### `reduceTurn`
A pure function that reconstructs the current state of a turn by replaying its append-only JSONL event log from the beginning [apps/x/packages/core/docs/turn-runtime-design.md:112-113](). This function is crucial for crash recovery and deterministic state reconstruction [apps/x/packages/core/docs/turn-runtime-design.md:29-30]().
Sources: [apps/x/packages/core/docs/turn-runtime-design.md:29-30](), [apps/x/packages/core/docs/turn-runtime-design.md:112-113]()

### Durable Barrier
A principle in the turn runtime design where any event representing an intent to perform an external side effect is successfully appended to the turn's JSONL log *before* the side effect begins [apps/x/packages/core/docs/turn-runtime-design.md:144-146](). This ensures conservative recovery semantics after interruptions [apps/x/packages/core/docs/turn-runtime-design.md:156-157]().
Sources: [apps/x/packages/core/docs/turn-runtime-design.md:144-146](), [apps/x/packages/core/docs/turn-runtime-design.md:156-157]()

### Skipper / Quick Ask
A global, floating companion window that allows users to quickly interact with Rowboat from anywhere on their desktop [apps/x/apps/main/src/ipc.ts:35-49](). It can be summoned via a global keyboard shortcut (e.g., `⌥⇧Space`) [apps/x/packages/shared/src/quick-ask-shortcut.js:1-1]().
*   **Implementation:** The `quick-ask.ts` module in the main process manages its lifecycle, positioning, and state [apps/x/apps/main/src/ipc.ts:35-49](). The `QuickAskSubmitPayload` schema defines the data submitted from the Quick Ask bar [apps/x/packages/shared/src/ipc.ts:56-86]().
Sources: [apps/x/apps/main/src/ipc.ts:35-49](), [apps/x/packages/shared/src/quick-ask-shortcut.js:1-1](), [apps/x/packages/shared/src/ipc.ts:56-86]()

### Code Mode
A feature that allows users to delegate coding tasks to AI agents (e.g., Claude Code or Codex) within Rowboat. It provides a dedicated UI for code sessions, git integration, and terminals [README.md:107-109]().
*   **Implementation:** The `CodeView` component renders the UI [apps/x/apps/renderer/src/App.tsx:53-53](), and the `CodeSessionService` in `@x/core` manages the underlying sessions [apps/x/apps/main/src/ipc.ts:77-77]().
Sources: [README.md:107-109](), [apps/x/apps/renderer/src/App.tsx:53-53](), [apps/x/apps/main/src/ipc.ts:77-77]()

### ACP (Agent Client Protocol)
The protocol used for communication between Rowboat and coding agents in Code Mode. It defines how agents receive instructions, execute commands, and report their status [apps/x/packages/shared/src/code-mode.js:30-30]().
Sources: [apps/x/packages/shared/src/code-mode.js:30-30]()

### Engine Manifest
A configuration file that describes the available coding engines (e.g., Claude Code, Codex) and how to provision them. Engines are provisioned into `~/.rowboat/engines` [apps/x/apps/main/src/ipc.ts:74-74]().
Sources: [apps/x/apps/main/src/ipc.ts:74-74]()

### Spaces
A collaborative feature within Rowboat, backed by the Harbor server, enabling shared workspaces and real-time interaction [apps/x/apps/renderer/src/App.tsx:42-42]().
*   **UI:** The `SpacesView` component renders the Spaces interface [apps/x/apps/renderer/src/App.tsx:42-42]().
*   **Client:** The `@x/core` spaces client handles communication with the Harbor server [apps/x/packages/core/src/spaces/client.ts:1-1]().
Sources: [apps/x/apps/renderer/src/App.tsx:42-42](), [apps/x/packages/core/src/spaces/client.ts:1-1]()

### Harbor
The backend server that powers the collaborative Spaces feature. It implements the Spaces Protocol, handling real-time updates, data storage (Postgres), and merge conflicts [apps/harbor/CONTRACT.md:1-3]().
*   **Architecture:** Features a single core service with HTTP, WebSocket, and MCP interfaces [apps/harbor/CONTRACT.md:15-18]().
*   **Storage:** Uses a Postgres-only driver for persistence [apps/harbor/CONTRACT.md:80-81]().
Sources: [apps/harbor/CONTRACT.md:1-81]()

### Change Set
In the context of Harbor, a change set represents a collection of modifications to a Space's content. These are processed by the merge engine to resolve conflicts [apps/harbor/CONTRACT.md:81-82]().
Sources: [apps/harbor/CONTRACT.md:81-82]()

### Merge Engine
A line-level three-way merge engine implemented in Harbor (`merge.ts`) that resolves conflicts in collaborative Spaces. This exact engine is designed to ship in the real Harbor server [apps/harbor/CONTRACT.md:20-22]().
Sources: [apps/harbor/CONTRACT.md:20-22]()

### Mini App
Customizable work surfaces built within Rowboat that can access tools and integrations. Users can build, share, and publish their own Mini Apps [README.md:115-118]().
*   **Implementation:** Managed by the apps server and host API in `@x/core` [apps/x/apps/main/src/ipc.ts:117-118]().
Sources: [README.md:115-118](), [apps/x/apps/main/src/ipc.ts:117-118]()

### Skill
A predefined capability or set of instructions that an agent can perform. Skills are part of the agent assembly process and can include things like code-with-agents, spaces interaction, or app navigation [apps/x/packages/core/src/runtime/assembly/spawn-agent.ts:1-1]().
Sources: [apps/x/packages/core/src/runtime/assembly/spawn-agent.ts:1-1]()

### Tool Domain
A categorization of tools based on their functionality (e.g., `files`, `memory`, `mcp`, `composio`, `browser`, `code`). This helps in managing permissions and tool discovery [apps/x/packages/shared/src/ipc.ts:5-5]().
Sources: [apps/x/packages/shared/src/ipc.ts:5-5]()

### Permission Classifier
A component responsible for classifying tool usage requests and determining if human approval is required or if a request can be auto-approved based on configured policies [apps/x/packages/core/src/runtime/turns/runtime.ts:78-78]().
Sources: [apps/x/packages/core/src/runtime/turns/runtime.ts:78-78]()

### Wiki Link
A Markdown-based internal link format used within Rowboat's knowledge graph to connect notes and other resources. These links are rewritten and managed by the workspace [apps/x/apps/renderer/src/lib/wiki-links.ts:57]().
Sources: [apps/x/apps/renderer/src/lib/wiki-links.ts:57]()

### Frontmatter
Metadata embedded at the beginning of Markdown files, typically in YAML format, used to define properties like tags, titles, or other structured data for notes [apps/x/apps/renderer/src/lib/frontmatter.ts:83-83]().
Sources: [apps/x/apps/renderer/src/lib/frontmatter.ts:83-83]()

### Base / View
A structured data view within Rowboat, similar to a database table or spreadsheet, built on top of Markdown files. `BasesView` is the component that renders these views [apps/x/apps/renderer/src/App.tsx:21-21]().
Sources: [apps/x/apps/renderer/src/App.tsx:21-21]()

### Live Note
A note that automatically updates its content based on real-time events, such as meeting transcriptions or ongoing conversations [apps/x/apps/renderer/src/App.tsx:39-39]().
*   **Implementation:** The `LiveNotesView` component displays live notes [apps/x/apps/renderer/src/App.tsx:39-39]().
Sources: [apps/x/apps/renderer/src/App.tsx:39-39]()

### Meeting Prep
An agent-driven feature that automatically prepares users for upcoming meetings by summarizing relevant context from their knowledge graph [README.md:98-99]().
Sources: [README.md:98-99]()

### MCP (Model Context Protocol)
An open protocol used by Rowboat to connect AI agents to external tools and services [README.md:188-190]().
*   **MCP Server:** A process that exposes tools to the Rowboat runtime [apps/x/apps/main/src/ipc.ts:13-13]().
*   **Tool Discovery:** Handled via the `mcp:listTools` IPC channel which returns a `ListToolsResponse` [apps/x/packages/shared/src/ipc.ts:5-5]().
Sources: [README.md:188-190](), [apps/x/apps/main/src/ipc.ts:13-13](), [apps/x/packages/shared/src/ipc.ts:5-5]()

### Composio
An integration platform that provides a catalog of pre-built tools for AI agents to interact with various third-party services (e.g., Slack, GitHub) [apps/x/apps/main/src/ipc.ts:114-114]().
*   **Integration:** Handled by `composioHandler` in the main process [apps/x/apps/main/src/ipc.ts:114-114]().
Sources: [apps/x/apps/main/src/ipc.ts:114-114]()

### PTT (Push-To-Talk)
A feature allowing users to activate voice input by holding down a specific key (e.g., `Right ⌘` on macOS or `Right Ctrl` on Windows) [apps/x/packages/shared/src/ptt-key.js:1-1]().
*   **Implementation:** The `initPtt` function in the main process sets up the global keyboard hook [apps/x/apps/main/src/ipc.ts:28-28]().
Sources: [apps/x/packages/shared/src/ptt-key.js:1-1](), [apps/x/apps/main/src/ipc.ts:28-28]()

### Service Logger
A mechanism for logging events and activities from various Rowboat services, often used for debugging and auditing. These logs can be stored as JSONL event logs [apps/x/packages/shared/src/service-events.js:1-1]().
Sources: [apps/x/packages/shared/src/service-events.js:1-1]()

### Credit Exhaustion
An event that occurs when a user's allocated credits for using hosted AI models or services run out. Rowboat handles this by displaying billing error dialogs and dispatching specific events [apps/x/apps/renderer/src/App.tsx:78-81]().
Sources: [apps/x/apps/renderer/src/App.tsx:78-81]()

---

## Natural Language to Code Entity Space

This diagram illustrates how high-level concepts in Rowboat map to specific code entities and their interactions.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        NL_Brain["Brain (Knowledge Graph)"]
        NL_Workspace["Workspace (~/.rowboat)"]
        NL_Turn["Turn (Agent Interaction)"]
        NL_Session["Session (Conversation Context)"]
        NL_QuickAsk["Skipper / Quick Ask"]
        NL_CodeMode["Code Mode"]
        NL_Spaces["Spaces (Collaboration)"]
        NL_Harbor["Harbor (Spaces Server)"]
        NL_MiniApp["Mini App"]
        NL_Skill["Skill"]
        NL_ToolDomain["Tool Domain"]
        NL_PermissionClassifier["Permission Classifier"]
        NL_WikiLink["Wiki Link"]
        NL_Frontmatter["Frontmatter"]
        NL_BaseView["Base / View"]
        NL_LiveNote["Live Note"]
        NL_MeetingPrep["Meeting Prep"]
        NL_MCP["MCP (Model Context Protocol)"]
        NL_Composio["Composio"]
        NL_PTT["PTT (Push-To-Talk)"]
        NL_ServiceLogger["Service Logger"]
        NL_CreditExhaustion["Credit Exhaustion"]
    end

    subgraph "Code Entities & Files"
        CE_WorkspaceRoot["workspace:getRoot (ipc.ts)"]
        CE_TurnRuntime["TurnRuntime (runtime.ts)"]
        CE_ReduceTurn["reduceTurn (turns.ts)"]
        CE_SessionBusEvent["SessionBusEvent (sessions.ts)"]
        CE_QuickAskSubmitPayload["QuickAskSubmitPayload (ipc.ts)"]
        CE_CodeView["CodeView (App.tsx)"]
        CE_CodeSessionService["CodeSessionService (ipc.ts)"]
        CE_EngineProvisioner["ensureEngine (ipc.ts)"]
        CE_SpacesView["SpacesView (App.tsx)"]
        CE_SpacesClient["@x/core/spaces/client.ts"]
        CE_HarborContract["CONTRACT.md"]
        CE_HarborService["service.ts (Harbor)"]
        CE_MergeEngine["merge.ts (Harbor)"]
        CE_AppsServer["appsServer (ipc.ts)"]
        CE_AgentResolver["IAgentResolver (runtime.ts)"]
        CE_ToolRegistry["IToolRegistry (runtime.ts)"]
        CE_PermissionClassifier["IPermissionClassifier (runtime.ts)"]
        CE_WikiLinksLib["lib/wiki-links.ts"]
        CE_FrontmatterLib["lib/frontmatter.ts"]
        CE_BasesView["BasesView (App.tsx)"]
        CE_LiveNotesView["LiveNotesView (App.tsx)"]
        CE_MeetingDetector["meetings/detector.js"]
        CE_MCPListTools["mcp:listTools (ipc.ts)"]
        CE_ComposioHandler["composioHandler (ipc.ts)"]
        CE_InitPTT["initPtt (ipc.ts)"]
        CE_ServiceEvents["service-events.js"]
        CE_BillingErrorDialog["BillingErrorDialog (App.tsx)"]
        CE_DispatchCreditExhausted["dispatchCreditExhausted (App.tsx)"]
    end

    NL_Brain --> CE_WorkspaceRoot
    NL_Workspace --> CE_WorkspaceRoot
    NL_Turn --> CE_TurnRuntime
    NL_Turn --> CE_ReduceTurn
    NL_Session --> CE_SessionBusEvent
    NL_QuickAsk --> CE_QuickAskSubmitPayload
    NL_CodeMode --> CE_CodeView
    NL_CodeMode --> CE_CodeSessionService
    NL_CodeMode --> CE_EngineProvisioner
    NL_Spaces --> CE_SpacesView
    NL_Spaces --> CE_SpacesClient
    NL_Harbor --> CE_HarborContract
    NL_Harbor --> CE_HarborService
    NL_Harbor --> CE_MergeEngine
    NL_MiniApp --> CE_AppsServer
    NL_Skill --> CE_AgentResolver
    NL_ToolDomain --> CE_ToolRegistry
    NL_PermissionClassifier --> CE_PermissionClassifier
    NL_WikiLink --> CE_WikiLinksLib
    NL_Frontmatter --> CE_FrontmatterLib
    NL_BaseView --> CE_BasesView
    NL_LiveNote --> CE_LiveNotesView
    NL_MeetingPrep --> CE_MeetingDetector
    NL_MCP --> CE_MCPListTools
    NL_Composio --> CE_ComposioHandler
    NL_PTT --> CE_InitPTT
    NL_ServiceLogger --> CE_ServiceEvents
    NL_CreditExhaustion --> CE_BillingErrorDialog
    NL_CreditExhaustion --> CE_DispatchCreditExhausted
```
Sources: [apps/x/packages/shared/src/ipc.ts:56-86](), [apps/x/packages/shared/src/ipc.ts:5-5](), [apps/x/packages/shared/src/ipc.ts:158-162](), [apps/x/packages/shared/src/turns.ts:32-32](), [apps/x/packages/shared/src/sessions.js:22-22](), [apps/x/packages/shared/src/service-events.js:1-1](), [apps/x/packages/shared/src/ptt-key.js:1-1](), [apps/x/apps/renderer/src/App.tsx:21-21](), [apps/x/apps/renderer/src/App.tsx:39-39](), [apps/x/apps/renderer/src/App.tsx:42-42](), [apps/x/apps/renderer/src/App.tsx:53-53](), [apps/x/apps/renderer/src/App.tsx:78-81](), [apps/x/apps/renderer/src/lib/wiki-links.ts:57](), [apps/x/apps/renderer/src/lib/frontmatter.ts:83-83](), [apps/x/apps/main/src/ipc.ts:13-13](), [apps/x/apps/main/src/ipc.ts:28-28](), [apps/x/apps/main/src/ipc.ts:74-74](), [apps/x/apps/main/src/ipc.ts:77-77](), [apps/x/apps/main/src/ipc.ts:114-114](), [apps/x/apps/main/src/ipc.ts:117-118](), [apps/x/packages/core/docs/turn-runtime-design.md:29-30](), [apps/x/packages/core/src/runtime/turns/runtime.ts:78-78](), [apps/x/packages/core/src/runtime/turns/runtime.ts:86-126](), [apps/x/packages/core/src/runtime/turns/runtime.ts:73-73](), [apps/x/packages/core/src/runtime/turns/runtime.ts:75-75](), [apps/x/packages/core/src/spaces/client.ts:1-1](), [apps/x/packages/core/src/meetings/detector.js:1-1](), [apps/harbor/CONTRACT.md:1-3](), [apps/harbor/CONTRACT.md:15-18](), [apps/harbor/CONTRACT.md:20-22]()

---

## Configuration & Infrastructure

| Term | Description | File Pointer |
| :--- | :--- | :--- |
| `ModelRef` | A unique identifier for an LLM (e.g., `openai:gpt-4o`). | [apps/x/packages/shared/src/ipc.ts:7-7]() |
| `mcp.json` | Configuration file for Model Context Protocol servers. | [apps/x/apps/renderer/src/components/settings-dialog.tsx:88-92]() |
| `Composio` | Integration platform for 3rd party services like Slack/GitHub tools. | [apps/x/apps/main/src/ipc.ts:114-114]() |
| `WorkDir` | The directory where local data is stored, defined in core config. | [apps/x/apps/main/src/ipc.ts:11-11]() |
| `RelPath` | A string type representing a path relative to the workspace root. | [apps/x/packages/shared/src/ipc.ts:4-4]()

### RAG (Retrieval-Augmented Generation)
A technique where the agent retrieves relevant documents before generating a response.
*   **Data Sources:** Configurations that point to external data like `gmail`, `slack`, or `github` [apps/x/packages/shared/src/ipc.ts:113-122]().
Sources: [apps/x/packages/shared/src/ipc.ts:113-122]()

### Live Notes
Notes that stay updated automatically by tracking topics or events across synced services [README.md:98-99]().
*   **Implementation:** The `LiveNoteSchema` defines the structure of live notes [apps/x/packages/shared/src/ipc.ts:11-11]().
Sources: [README.md:98-99](), [apps/x/packages/shared/src/ipc.ts:11-11]()