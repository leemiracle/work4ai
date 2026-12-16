# Page: holaOS Overview

# holaOS Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [docs/images/banner.png](docs/images/banner.png)
- [docs/images/control-panel.png](docs/images/control-panel.png)
- [docs/images/desktop-workspace.png](docs/images/desktop-workspace.png)
- [docs/images/marketplace.png](docs/images/marketplace.png)
- [docs/images/mem-tree.png](docs/images/mem-tree.png)
- [scripts/install.sh](scripts/install.sh)
- [scripts/quick-install-mac.sh](scripts/quick-install-mac.sh)
- [sdk/bridge/package.json](sdk/bridge/package.json)

</details>



holaOS is a specialized agent environment designed for **long-horizon work**, **continuity**, and **self-evolution**. Unlike traditional agent frameworks that treat each interaction as a stateless task, holaOS provides a structured operating system layer that manages runtime state, durable memory, and tool integration [README.md:39-40]().

The core thesis of holaOS is **Environment Engineering**: the belief that the durability and capability of an agent system should be defined by its environment contract (workspace structure, memory surfaces, and capability projection) rather than being hard-coded into a specific agent "harness" or model [README.md:47-50]().

## System Architecture

The system is organized into three primary layers that separate the operator's interface from the execution logic and the agent's internal reasoning.

### High-Level Component Relationship
The following diagram illustrates how the "Natural Language Space" (User Intent/Instructions) translates into the "Code Entity Space" (Runtime processes and State).

```mermaid
graph TD
    subgraph "Natural_Language_Space_(Operator_Intent)"
        A["'Research this topic'"] --> B["AGENTS.md"]
        C["'Use the GitHub App'"] --> D["workspace.yaml"]
    end

    subgraph "Code_Entity_Space_(holaOS_System)"
        direction TB
        subgraph "Desktop_(Electron_Shell)"
            E["AppShell.tsx"]
            F["window.electronAPI"]
        end

        subgraph "Runtime_(Fastify_+_SQLite)"
            G["RuntimeStateStore_(runtime.db)"]
            H["ts-runner.ts_(AgentRunner)"]
            I["app-lifecycle-worker.ts"]
        end

        subgraph "Workspace_(Filesystem)"
            J["apps/"]
            K["skills/"]
            L[".holaboss/"]
        end
    end

    B --> H
    D --> I
    F -- "IPC Invoke" --> G
    H -- "Compiles Plan" --> J
    I -- "Manages" --> J
    H -- "Persists State" --> L
```
**Sources:** [README.md:40-43](), [AGENTS.md:1-23](), [INSTALL.md:141-154]()

---

## Major System Layers

### 1. Desktop Application
The **Desktop** is the operator-facing product surface. It is an Electron-based shell where users create, inspect, and operate workspaces [README.md:11-13]().
*   **Role:** Handles model configuration, workspace switching, and visualizes the agent's progress via components like `AppShell.tsx` and `ChatPane`.
*   **Connection:** Communicates with the embedded runtime via a type-safe IPC bridge defined in `preload.ts` and `window.electronAPI`.
*   **Details:** See [Desktop Application](#2).

### 2. Runtime
The **Runtime** is the portable execution layer. It is the "brain" of holaOS that manages the lifecycle of agents and apps [README.md:12-13]().
*   **Subsystems:** Consists of `api-server` (Fastify), `state-store` (SQLite-backed `runtime.db`), and `harness-host`.
*   **Responsibilities:** Compiles "Run Plans" via `workspace-runtime-plan.ts`, manages MCP (Model Context Protocol) sidecars, and handles memory recall/persistence via `SQLite vec` [README.md:49-50]().
*   **Details:** See [Runtime](#3).

### 3. Agent Harness
The **Agent Harness** is the swappable execution boundary. While the runtime prepares the environment, the harness is what actually invokes the LLM and handles the loop of thinking and tool calling.
*   **Implementation:** The runtime passes a compiled context to the harness, ensuring the agent only sees what it is authorized to access within its current workspace.
*   **Details:** See [Agent Execution & Run Compilation](#3.3).

---

## The Workspace Model

In holaOS, a **Workspace** is the primary unit of work. It is a directory on the filesystem that follows a strict contract, separating human-authored intent from machine-generated state [README.md:58-59]().

### Workspace Entity Mapping
This diagram bridges the conceptual workspace folders to the code entities that manage them.

```mermaid
graph LR
    subgraph "Workspace_Directory"
        W_YAML["workspace.yaml"]
        A_MD["AGENTS.md"]
        APPS["apps/"]
        SKILLS["skills/"]
        DOT_HB[".holaboss/"]
    end

    subgraph "Runtime_Logic"
        PLAN["workspace-runtime-plan.ts"]
        ALW["app-lifecycle-worker.ts"]
        RSS["RuntimeStateStore"]
    end

    W_YAML -- "Parsed by" --> PLAN
    APPS -- "Manifests loaded by" --> ALW
    A_MD -- "Injected into Prompt" --> PLAN
    DOT_HB -- "State tracked in" --> RSS
```
**Sources:** [README.md:49-50](), [AGENTS.md:1-4](), [INSTALL.md:112-121]()

### Core Workspace Components:
| Component | File/Path | Description |
| :--- | :--- | :--- |
| **Runtime Plan** | `workspace.yaml` | Defines active agents, skills, and installed apps. |
| **Instructions** | `AGENTS.md` | Human-authored standing policy for the agent [AGENTS.md:1-23](). |
| **Capabilities** | `apps/` | Modular building blocks providing tools and UI via `app.runtime.yaml` manifests. |
| **State & Memory** | `.holaboss/` | Machine-owned directory for session artifacts and continuity data [README.md:49-50](). |

---

## Child Sections

For detailed technical documentation, please refer to the following sections:

*   **[Getting Started & Installation](#1.1)**: Bootstrapping holaOS using the one-line installer (`install.sh`) or manual setup [INSTALL.md:17-23]().
*   **[Core Concepts & Workspace Model](#1.2)**: Deep dive into the shared vocabulary, the workspace structure, and Environment Engineering [README.md:39-65]().

**Sources:** [README.md:1-80](), [INSTALL.md:1-212](), [AGENTS.md:1-26](), [scripts/install.sh:1-113]().

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [docs/images/banner.png](docs/images/banner.png)
- [docs/images/control-panel.png](docs/images/control-panel.png)
- [docs/images/desktop-workspace.png](docs/images/desktop-workspace.png)
- [docs/images/marketplace.png](docs/images/marketplace.png)
- [docs/images/mem-tree.png](docs/images/mem-tree.png)
- [scripts/install.sh](scripts/install.sh)
- [scripts/quick-install-mac.sh](scripts/quick-install-mac.sh)
- [sdk/app-sdk/README.md](sdk/app-sdk/README.md)
- [sdk/app-sdk/package.json](sdk/app-sdk/package.json)
- [sdk/bridge/package.json](sdk/bridge/package.json)
- [sdk/runtime-client/src/request.ts](sdk/runtime-client/src/request.ts)
- [website/docs/content/docs/build/apps/troubleshooting.mdx](website/docs/content/docs/build/apps/troubleshooting.mdx)
- [website/docs/content/docs/contribute/start-developing/from-source.mdx](website/docs/content/docs/contribute/start-developing/from-source.mdx)
- [website/docs/content/docs/getting-started/quick-start.mdx](website/docs/content/docs/getting-started/quick-start.mdx)

</details>



This page provides a technical guide for bootstrapping a local **holaOS** development environment. holaOS is designed as a portable agent environment that separates the durable operating context (Environment) from the swappable execution subsystem (Harness) [website/docs/content/docs/getting-started/quick-start.mdx:42-50]().

## Installation Overview

Bootstrapping holaOS involves three main layers: the **Electron Desktop Shell**, the **Portable Runtime**, and the **Workspace**. The installation process ensures that the host machine has the correct Node.js environment, the runtime bundle is staged, and the desktop application can communicate with the embedded services.

### System Requirements
- **OS**: macOS (Apple Silicon recommended), Linux, or WSL [INSTALL.md:56-60](), [RELEASING.md:31-34]().
- **Shell**: `bash` and `curl` [INSTALL.md:58-59]().
- **Node.js**: Version `24` or newer [INSTALL.md:72-72](), [website/docs/content/docs/build/apps/troubleshooting.mdx:26-26]().
- **Package Manager**: `npm` [INSTALL.md:73-73]().

Sources: [INSTALL.md:54-83](), [website/docs/content/docs/build/apps/troubleshooting.mdx:26-26](), [README.md:9-10]().

---

## One-Line Installer

The recommended way to bootstrap a fresh machine is via the repository installer. This script automates prerequisite checks, managed Node.js installation, and repository bootstrapping.

```bash
curl -fsSL https://raw.githubusercontent.com/holaboss-ai/holaOS/main/scripts/install.sh | bash -s -- --launch
```

### Installer Logic and Data Flow
The `scripts/install.sh` script performs the following sequence:
1.  **OS Detection**: Identifies `macos` or `linux` using `uname -s` [scripts/install.sh:86-98]().
2.  **Git Provisioning**: Installs `git` via Homebrew (macOS) or system package managers like `apt`, `dnf`, or `pacman` (Linux) if missing [scripts/install.sh:215-235]().
3.  **Managed Node.js**: If a compatible Node.js version is missing, it downloads and extracts a standalone Node.js `24.14.1` binary into `${HOLABOSS_HOME}/node` (defaulting to `~/.holaboss/node`) and updates the shell `PATH` [scripts/install.sh:8-10](), [scripts/install.sh:242-290]().
4.  **Repository Setup**: Clones the repository into `~/holaboss-ai` by default [scripts/install.sh:6-6](), [scripts/install.sh:345-360]().
5.  **Environment Initialization**: Copies `apps/desktop/.env.example` to `apps/desktop/.env` [scripts/install.sh:377-383]().
6.  **Bootstrap Commands**: Executes `npm run desktop:install`, `npm run desktop:prepare-runtime:local`, and `npm run desktop:typecheck` [scripts/install.sh:385-392]().

**Diagram: Installation Data Flow**
Title: Bootstrap and Environment Initialization
```mermaid
graph TD
    subgraph "Host_Machine"
        Installer["scripts/install.sh"]
        NodeBin["~/.holaboss/node/bin/node"]
        RepoDir["~/holaboss-ai"]
    end

    subgraph "External_Sources"
        GH["GitHub (holaboss-ai/holaOS)"]
        NodeJS["nodejs.org (v24.14.1)"]
    end

    Installer -->|"1. curl/extract"| NodeBin
    Installer -->|"2. git clone"| RepoDir
    GH -->|"Repo Source"| RepoDir
    NodeJS -->|"Binary"| NodeBin
    
    RepoDir -->|"3. npm run desktop:install"| Deps["apps/desktop/node_modules/"]
    RepoDir -->|"4. cp .env.example"| EnvFile["apps/desktop/.env"]
    RepoDir -->|"5. prepare-runtime:local"| StagedRuntime["apps/desktop/out/runtime-&lt;platform&gt;/"]
```
Sources: [scripts/install.sh:6-10](), [scripts/install.sh:242-260](), [scripts/install.sh:377-392](), [INSTALL.md:17-40](), [INSTALL.md:107-110]().

---

## Manual Installation

For developers who prefer to manage their own toolchain, the following steps replicate the automated installer's behavior.

### 1. Prerequisites
Ensure `git`, `node` (v24+), and `npm` are in your path [INSTALL.md:69-74]().
```bash
node --version # Must be >= 24
```

### 2. Clone and Install Dependencies
```bash
git clone https://github.com/holaboss-ai/holaOS.git
cd holaOS
npm run desktop:install
```
The `desktop:install` command sets up the Electron application dependencies under `apps/desktop/` [INSTALL.md:102-110]().

### 3. Environment Configuration
The desktop application requires specific environment variables to function. The minimum required is a remote base URL [website/docs/content/docs/contribute/start-developing/from-source.mdx:79-80]().
```bash
cp apps/desktop/.env.example apps/desktop/.env
```
Key variables in `apps/desktop/.env`:
- `HOLABOSS_BACKEND_BASE_URL`: The control plane endpoint [website/docs/content/docs/contribute/start-developing/from-source.mdx:79-79]().
- `HOLABOSS_DESKTOP_USER_DATA_DIR`: Custom path for local data (defaults to `holaboss-local-dev` in dev) [website/docs/content/docs/build/apps/troubleshooting.mdx:38-38]().

Sources: [INSTALL.md:85-121](), [website/docs/content/docs/contribute/start-developing/from-source.mdx:58-80]().

---

## Runtime Staging

A critical step in the setup is "staging" the runtime. The Desktop application does not run the runtime directly from source; it expects a packaged bundle in `apps/desktop/out/runtime-<platform>/` [website/docs/content/docs/build/apps/troubleshooting.mdx:43-43]().

### Staging Options
| Command | Source | Script/Effect |
| :--- | :--- | :--- |
| `npm run desktop:prepare-runtime:local` | Local `runtime/` source | Rebuilds from local code [INSTALL.md:171-177]() |
| `npm run desktop:prepare-runtime` | GitHub Releases | Downloads latest published bundle [INSTALL.md:179-185]() |

### Implementation: Bundle Verification
The staging process ensures that the internal packages and the runtime bundle are synchronized:
- **`package-metadata.json`**: Verification file that must exist in the staged bundle [website/docs/content/docs/build/apps/troubleshooting.mdx:46-46]().
- **Staged Assets**: The bundle must contain `bin/sandbox-runtime`, `runtime/metadata.json`, and the API server entry point [website/docs/content/docs/build/apps/troubleshooting.mdx:47-47]().

**Diagram: Runtime Staging and Execution Mapping**
Title: Bridging Code Entities to Runtime Assets
```mermaid
graph LR
    subgraph "Code_Entity_Space"
        LocalSource["runtime/api-server/src"]
        AppSDK["sdk/app-sdk/src"]
        BridgeSDK["sdk/bridge/src"]
    end

    subgraph "Asset_Space_(apps/desktop/out/runtime-.../)"
        Metadata["package-metadata.json"]
        RuntimeExec["runtime/api-server/dist/index.mjs"]
        Launcher["bin/sandbox-runtime"]
    end

    subgraph "System_Processes"
        MainProc["Electron_Main_Process"]
        ApiServer["Fastify_Server_(Port_5160)"]
    end

    LocalSource -->|"npm run desktop:prepare-runtime:local"| RuntimeExec
    MainProc -->|"Launches via Launcher"| ApiServer
    ApiServer -->|"Reads"| Metadata
    AppSDK -->|"Compiled to dist/"| MainProc
```
Sources: [website/docs/content/docs/build/apps/troubleshooting.mdx:41-55](), [INSTALL.md:171-185](), [sdk/app-sdk/package.json:67-67]().

---

## Launching the Environment

Once dependencies are installed and the runtime is staged, start the development loop:

```bash
npm run desktop:dev
```

### The `predev` Lifecycle
The `npm run desktop:dev` command triggers a `predev` hook that validates the environment before Electron starts [INSTALL.md:154-154]().
1.  **Runtime Check**: Automatically checks for a staged runtime bundle under `apps/desktop/out/runtime-<platform>`. If missing or stale, it triggers `desktop:prepare-runtime:local` [INSTALL.md:154-154]().
2.  **Process Launch**: Starts the Vite renderer dev server, the Electron main/preload watcher, and the Electron app [INSTALL.md:148-152]().

### First Workspace Creation
Upon launch, the user is presented with three options to initialize their environment [website/docs/content/docs/getting-started/quick-start.mdx:42-46]():
- **Blank workspace**: Starts with an empty agent context and no pre-installed apps.
- **Marketplace Template**: Fork a pre-built workspace from the marketplace; agent identity and apps are pre-configured.
- **Local folder**: Point Desktop at an existing workspace directory.

The embedded runtime binds to `127.0.0.1:5160` in dev mode [website/docs/content/docs/build/apps/troubleshooting.mdx:33-33](). If health checks fail, the system logs can be inspected via `curl http://127.0.0.1:5160/healthz` or by checking `runtime.log` in the `userData` directory [website/docs/content/docs/build/apps/troubleshooting.mdx:35-36]().

Sources: [INSTALL.md:140-154](), [website/docs/content/docs/getting-started/quick-start.mdx:40-50](), [website/docs/content/docs/build/apps/troubleshooting.mdx:31-40]().

---

# Page: Core Concepts & Workspace Model

# Core Concepts & Workspace Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [docs/images/banner.png](docs/images/banner.png)
- [docs/images/control-panel.png](docs/images/control-panel.png)
- [docs/images/desktop-workspace.png](docs/images/desktop-workspace.png)
- [docs/images/marketplace.png](docs/images/marketplace.png)
- [docs/images/mem-tree.png](docs/images/mem-tree.png)
- [shared/onboarding-contract.ts](shared/onboarding-contract.ts)

</details>



This page defines the shared vocabulary and structural model of `holaOS`. It covers the environment engineering thesis, the relationship between the Desktop and Runtime, and the detailed filesystem contract of a Workspace.

## The holaOS Thesis: Environment Engineering

`holaOS` is built on the principle of **Environment Engineering**: the idea that long-horizon agent systems should be defined by a durable environment contract rather than a specific model or agent loop. 

By separating the **Agent Harness** (the swappable execution subsystem) from the **Runtime** (the environment layer), `holaOS` ensures that workspace structure, memory, and capabilities remain stable even if the underlying LLM or orchestration logic changes [README.md:47-55]().

### System Architecture Overview

The system is divided into three distinct layers:

| Layer | Role | Primary Responsibility |
| :--- | :--- | :--- |
| **Desktop** | Operator UI | Managing workspaces, model selection, and user interaction [README.md:11-13](). |
| **Runtime** | Execution Layer | Portable service owning memory, app orchestration, and state [README.md:12-13](). |
| **Agent Harness** | Execution Boundary | Swappable subsystem that executes the agent loop using tools like MCP [README.md:41-46](). |

### Logical Data Flow: Natural Language to Code Entities

The following diagram illustrates how high-level conceptual requests (Natural Language Space) are transformed into concrete code entities and state transitions (Code Entity Space).

**Diagram: Concept to Code Mapping**
```mermaid
graph TD
  subgraph "Natural Language Space"
    A["'Run this workflow'"]
    B["'Remember my preference'"]
    C["'Use this tool'"]
  end

  subgraph "Code Entity Space"
    A --> D["RuntimeQueueWorker"]
    D --> E["NativeRunnerExecutor"]
    E --> F["TurnResult"]
    
    B --> G["MemoryUpdateProposal"]
    G --> H["RuntimeStateStore: memory_entries"]
    
    C --> I["app.runtime.yaml"]
    I --> J["RuntimeAppLifecycleWorker"]
  end

  subgraph "Persistence"
    F --> K["workspace.yaml"]
    H --> L["memory/*.md"]
    J --> M[".holaboss/runtime.db"]
  end
```
Sources: [README.md:47-55](), [README.md:66-74](), [AGENTS.md:4-5]()

---

## Core Vocabulary

*   **Workspace**: The primary unit of work. A directory containing authored files, configuration, and local state [README.md:56-59]().
*   **Runtime**: The portable service that orchestrates execution and manages the `runtime.db` [README.md:12-13]().
*   **Operator Surface**: Active contexts like browser tabs or file views used as "anchors" for agent reasoning (e.g., "what I'm looking at") [README.md:56-59]().
*   **Memory**: Durable knowledge (facts, procedures) stored in Markdown and indexed in SQLite via `sqlite-vec` [README.md:47-55]().
*   **Continuity**: Runtime-owned state (turn results, session snapshots) that allows a session to resume without losing context [README.md:51-54]().
*   **Template**: A reusable scaffold used to materialize new workspaces [shared/onboarding-contract.ts:40-44]().
*   **App**: A capability module defined by a manifest that provides tools or integrations [README.md:41-46]().
*   **Skill**: A reusable instruction pack or capability stored within the workspace [shared/onboarding-contract.ts:18-24]().
*   **Integration**: A managed connection to an external service (e.g., GitHub, Slack) where credentials are brokered by the runtime [README.md:41-46]().
*   **MCP (Model Context Protocol)**: The standard interface used to project tools from apps to the agent [AGENTS.md:4-5]().

---

## Workspace Directory Structure

The workspace model is strictly partitioned between human-authored policy, runtime-managed state, and durable memory.

### The OS Root
The `os-root` is the base directory for the runtime. It houses the global state and individual workspaces.

```text
os-root/
├── state/
│   ├── host-state.db       # SQLite: Global registry, profiles, and catalog
│   └── runtime-config.json # Model provider configurations
├── workspace/
│   ├── .holaboss/          # Global sidecar registry
│   └── <workspace-id>/     # The individual Workspace (see below)
└── memory/
    ├── preference/         # User preferences (Markdown)
    └── workspace/
        └── <workspace-id>/ # Workspace-specific memory (Markdown + Vector Index)
```
Sources: [README.md:47-55](), [README.md:66-74]()

### The Workspace Directory (`<workspace-id>/`)
This directory contains the authored environment and local execution state.

*   **`workspace.yaml`**: The root manifest. Defines agents, installed apps, and tool configs.
*   **`AGENTS.md`**: Standing instructions and policy for the workspace [AGENTS.md:1-4]().
*   **`apps/`**: Contains local apps. Each must have a manifest defining its lifecycle and MCP tools.
*   **`skills/`**: Contains local skills or instruction sets.
*   **`.holaboss/`**: Internal runtime state for the workspace.
    *   `state/runtime.db`: Scoped database for sessions, turns, and memory metadata [README.md:47-55]().
    *   `state/workspace_id`: Identity marker for the workspace.

---

## State & Persistence Model

`holaOS` uses a hybrid persistence model to balance performance, human-readability, and durability.

### Runtime State Store (`runtime.db`)
This SQLite database is the source of truth for execution state and local workspace management [README.md:47-55]().

**Key Components:**
*   **Workspaces**: Registry of known workspace paths and their metadata.
*   **Agent Session Inputs**: The queue for incoming agent tasks and turn requests.
*   **Turn Results**: Snapshots of every execution turn, including tool calls and model outputs.
*   **Memory Entries**: Metadata and vector index pointers for Markdown-based memory [README.md:66-74]().

### Memory & Continuity Tiers
Memory is processed in phases to ensure the system remains responsive and context-aware.

1.  **Immediate Continuity**: Session-scoped runtime state that tracks current status and input [README.md:51-54]().
2.  **Proactive Evolve**: A background process that summarizes work activity into durable memory [README.md:66-74]().

**Diagram: Workspace Execution & State Flow**
```mermaid
graph LR
  subgraph "Runtime Process"
    RE["NativeRunnerExecutor"]
    RW["RuntimeQueueWorker"]
    SS["RuntimeStateStore (SQLite)"]
  end

  subgraph "Filesystem"
    WY["workspace.yaml"]
    MD["memory/*.md"]
    CL["apps/*/app.runtime.yaml"]
  end

  WY --> RW
  CL --> RW
  RW --> RE
  RE --> SS
  SS -.-> MD
```
Sources: [README.md:47-55](), [README.md:66-74](), [shared/onboarding-contract.ts:54-66]()

### Execution Summary Table

| Artifact | Location | Owner | Purpose |
| :--- | :--- | :--- | :--- |
| **Runner Request** | Memory (Compiled) | `NativeRunnerExecutor` | Merged context and tool definitions sent to the Agent Harness. |
| **Turn Result** | `runtime.db` | `RuntimeStateStore` | Durable record of tokens, tool executions, and status [README.md:51-54](). |
| **Proposals** | `runtime.db` | `EvolveWorker` | Staged memory or skill candidates awaiting human review [README.md:60-64](). |
| **MCP Host** | Process | `WorkspaceMcpHost` | Manages lifecycle and communication with app-provided tool servers [AGENTS.md:4-5](). |

Sources: [README.md:47-55](), [README.md:66-74](), [AGENTS.md:1-5]()

---

# Page: Desktop Application

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/electron/main.ts](apps/desktop/electron/main.ts)
- [apps/desktop/electron/preload.ts](apps/desktop/electron/preload.ts)
- [apps/desktop/src/components/layout/new-shell/NewAppShell.tsx](apps/desktop/src/components/layout/new-shell/NewAppShell.tsx)
- [apps/desktop/src/components/layout/new-shell/Sidebar.tsx](apps/desktop/src/components/layout/new-shell/Sidebar.tsx)
- [apps/desktop/src/components/layout/new-shell/state/ui.ts](apps/desktop/src/components/layout/new-shell/state/ui.ts)
- [apps/desktop/src/components/onboarding/FirstWorkspacePane.tsx](apps/desktop/src/components/onboarding/FirstWorkspacePane.tsx)
- [apps/desktop/src/components/panes/ChatPane/index.tsx](apps/desktop/src/components/panes/ChatPane/index.tsx)
- [apps/desktop/src/lib/StoplightContext.tsx](apps/desktop/src/lib/StoplightContext.tsx)
- [apps/desktop/src/lib/workspaceDesktop.tsx](apps/desktop/src/lib/workspaceDesktop.tsx)
- [apps/desktop/src/types/electron.d.ts](apps/desktop/src/types/electron.d.ts)

</details>



The Desktop Application serves as the primary **Operator Surface** for holaOS. Built on Electron, it provides a high-performance, multi-process environment that orchestrates the local [Runtime](#3), manages agent interactions through a specialized tri-pane layout, and provides a secure bridge between the web-based UI and the underlying operating system.

## System Architecture & Process Model

The application operates using a multi-process architecture to ensure isolation, security, and responsiveness. The **Main Process** [apps/desktop/electron/main.ts:1-80]() acts as the privileged orchestrator, while the **Renderer Process** handles the React-based UI shell.

### Process Roles
*   **Main Process (Node.js):** Manages window lifecycles, native menu integration, SQLite database bootstrapping via `better-sqlite3` [apps/desktop/electron/main.ts:52-52](), and the execution of the embedded runtime via `spawn` [apps/desktop/electron/main.ts:83-83](). It also manages `BrowserView` instances for isolated workspace browsing [apps/desktop/electron/main.ts:60-60]().
*   **Renderer Process (Chromium):** Runs the React application defined in `apps/desktop/src`. It is responsible for the `NewAppShell` [apps/desktop/src/components/layout/new-shell/NewAppShell.tsx:40-52]() and all interactive workspace panes.
*   **Preload Script:** Establishes a secure, type-safe IPC bridge using Electron's `contextBridge` and `ipcRenderer` [apps/desktop/electron/preload.ts:1-1]().
*   **Runtime Process:** An independent process spawned by the Main process that hosts the Agent Harness and API server.

### Process Interaction Diagram

```mermaid
graph TD
    subgraph "Desktop Application (Electron)"
        Main["Main Process (main.ts)"]
        Renderer["Renderer Process (React UI)"]
        Preload["Preload Bridge (preload.ts)"]
    end

    subgraph "Embedded Services"
        Runtime["holaOS Runtime (api-server)"]
        DB[("runtime.db (SQLite)")]
    end

    Renderer -- "window.electronAPI" --> Preload
    Preload -- "ipcRenderer.invoke()" --> Main
    Main -- "spawn / http" --> Runtime
    Runtime -- "better-sqlite3" --> DB
    Main -- "better-sqlite3" --> DB
```
Sources: [apps/desktop/electron/main.ts:52-83](), [apps/desktop/src/components/layout/new-shell/NewAppShell.tsx:40-52](), [apps/desktop/electron/preload.ts:1-1]()

## Core Components

### [Electron Main Process](#2.1)
The entry point of the application. It handles environment configuration via `loadDesktopEnv` [apps/desktop/electron/main.ts:6-6](), initializes Sentry for error tracking [apps/desktop/electron/main.ts:10-33](), and manages the `BrowserView` instances used for isolated workspace browsing. It orchestrates local state via `bootstrapLocalControlPlaneDatabase` [apps/desktop/electron/main.ts:132-132]() and handles app updates via `electron-updater` [apps/desktop/electron/main.ts:54-57]().

### [IPC Bridge & window.electronAPI](#2.2)
A critical security boundary defined in `preload.ts` [apps/desktop/electron/preload.ts:316-410]() that exposes restricted native capabilities to the UI. It provides type-safe namespaces (documented in `electron.d.ts`) for:
*   **`fs`**: Scoped file system access for the File Explorer.
*   **`workspace`**: Management of local workspace configurations and agent sessions.
*   **`runtime`**: Channel for runtime status and configuration [apps/desktop/electron/preload.ts:273-286]().
*   **`auth`**: Integration with `better-auth/electron` for secure session management [apps/desktop/electron/main.ts:49-51]().

### [App Shell & Layout System](#2.3)
The `NewAppShell.tsx` [apps/desktop/src/components/layout/new-shell/NewAppShell.tsx:40-52]() implements a flexible layout using [Jotai](https://jotai.org/) for state management. It manages global state for:
*   **Sidebar**: A resizable navigation component [apps/desktop/src/components/layout/new-shell/Sidebar.tsx:120-132]() that switches between `home`, `issues`, `inbox`, `artifacts`, and `automations` [apps/desktop/src/components/layout/new-shell/state/ui.ts:32-37]().
*   **Focus Mode**: A manual "focus on chat" override that collapses the shell to a chat-only canvas [apps/desktop/src/components/layout/new-shell/state/ui.ts:79-82]().
*   **Stoplight Compensation**: Opt-in macOS traffic-light padding for frameless windows [apps/desktop/src/lib/StoplightContext.tsx:1-27]().

### [Workspace Panes](#2.4)
The functional areas of the workspace:
*   **ChatPane**: Primary interface for agent interaction, featuring streaming, execution timelines, and slash commands [apps/desktop/src/components/panes/ChatPane/index.tsx:1-252]().
*   **Center**: The middle section of the tri-pane layout [apps/desktop/src/components/layout/new-shell/NewAppShell.tsx:157-157]() which hosts the `BrowserPane` or `FileExplorerPane`.
*   **Sidebar Sections**: Surfacing `Recent Items` (URLs and Files) [apps/desktop/src/components/layout/new-shell/Sidebar.tsx:108-111]() and `Workspace Artifacts` [apps/desktop/src/components/layout/new-shell/Sidebar.tsx:101-101]().

### [Onboarding, Auth & Marketplace](#2.5)
Handles the "First Run" experience through `FirstWorkspacePane` [apps/desktop/src/components/onboarding/FirstWorkspacePane.tsx:40-64]() which guides users through naming and folder selection [apps/desktop/src/components/onboarding/FirstWorkspacePane.tsx:178-218]().

## Technical Stack

| Category | Technology | Usage |
| :--- | :--- | :--- |
| **Framework** | Electron | Desktop shell and process management |
| **UI Library** | React | Component-based interface |
| **State** | Jotai | Atomic state management [apps/desktop/src/components/layout/new-shell/state/ui.ts:1-1]() |
| **Database** | SQLite (`better-sqlite3`) | Local state and runtime storage [apps/desktop/electron/main.ts:52-52]() |
| **Icons** | Lucide React | Consistent iconography across the shell [apps/desktop/src/components/panes/ChatPane/index.tsx:21-61]() |
| **Styling** | Tailwind CSS | Utility-first styling with `cn` helper [apps/desktop/src/lib/utils.ts]() |

Sources: [apps/desktop/electron/main.ts:49-80](), [apps/desktop/src/components/layout/new-shell/state/ui.ts:1-169]()

## Entity Mapping

The following diagram bridges the high-level UI concepts to their underlying code entities and state atoms.

```mermaid
graph LR
    subgraph "UI Space"
        S["Sidebar"]
        CP["Chat Panel"]
        WS["Workspace Switcher"]
        ST["Settings"]
    end

    subgraph "Code Space (Atoms & Components)"
        S_Atom["sidebarCollapsedAtom"]
        W_Atom["sidebarWidthAtom"]
        F_Atom["focusModeAtom"]
        C_Atom["chatPanelViewAtom"]
        
        Sidebar_Comp["Sidebar.tsx"]
        Chat_Comp["ChatPane/index.tsx"]
    end

    S --> Sidebar_Comp
    Sidebar_Comp -.-> S_Atom
    Sidebar_Comp -.-> W_Atom
    CP --> Chat_Comp
    Chat_Comp -.-> F_Atom
    Chat_Comp -.-> C_Atom
```
Sources: [apps/desktop/src/components/layout/new-shell/Sidebar.tsx:120-132](), [apps/desktop/src/components/layout/new-shell/state/ui.ts:7-113](), [apps/desktop/src/components/panes/ChatPane/index.tsx:1-252]()

---

# Page: Electron Main Process

# Electron Main Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/electron/auth-protocol-registration.test.mjs](apps/desktop/electron/auth-protocol-registration.test.mjs)
- [apps/desktop/electron/main.ts](apps/desktop/electron/main.ts)
- [apps/desktop/electron/preload.ts](apps/desktop/electron/preload.ts)
- [apps/desktop/scripts/local-windows-output.test.mjs](apps/desktop/scripts/local-windows-output.test.mjs)
- [apps/desktop/scripts/run-electron-builder.mjs](apps/desktop/scripts/run-electron-builder.mjs)
- [apps/desktop/scripts/run-packaged.mjs](apps/desktop/scripts/run-packaged.mjs)
- [apps/desktop/src/components/panes/ChatPane/index.tsx](apps/desktop/src/components/panes/ChatPane/index.tsx)
- [apps/desktop/src/types/electron.d.ts](apps/desktop/src/types/electron.d.ts)
- [runtime/deploy/bootstrap/windows.mjs](runtime/deploy/bootstrap/windows.mjs)

</details>



The **Electron Main Process** serves as the privileged orchestrator of the holaOS desktop application. It is responsible for managing the lifecycle of the embedded Node.js/Python runtime, handling secure file system access, providing a multi-tab `BrowserView` system, and bootstrapping the local SQLite state. It acts as the bridge between the high-level React UI (Renderer) and the low-level operating system capabilities.

## Runtime Lifecycle Management

The main process manages the "Embedded Runtime"—a portable distribution of the holaOS API server and its dependencies (Node.js and Python).

### Bootstrapping & Status
The system tracks the runtime state through several phases: `disabled`, `missing`, `starting`, `running`, `stopped`, or `error` [apps/desktop/electron/preload.ts:273-273]().
- **Process Execution**: The runtime is launched using `node:child_process.spawn` [apps/desktop/electron/main.ts:83-83](). On Windows, this involves a specialized bootstrap script that resolves the toolchain root and sandbox paths [runtime/deploy/bootstrap/windows.mjs:75-130]().
- **Environment Loading**: Before initialization, the process calls `loadDesktopEnv()` to populate required environment variables [apps/desktop/electron/main.ts:6-6]().
- **Error Handling**: The process listens for `uncaughtException` and specifically swallows `EPIPE` errors to prevent benign teardown races from triggering error modals [apps/desktop/electron/main.ts:45-47]().

### Process Monitoring
The main process monitors the runtime child process. If the process crashes or fails to start, the `RuntimeStatusPayload` captures the `lastError` and `pid` to inform the UI [apps/desktop/electron/preload.ts:275-286]().

**Sources:** [apps/desktop/electron/main.ts:6-85](), [apps/desktop/electron/preload.ts:273-286](), [runtime/deploy/bootstrap/windows.mjs:75-130]()

## Workspace Isolation & SQLite Bootstrapping

holaOS implements workspace isolation by ensuring each workspace has its own directory structure and local state.

- **SQLite Bootstrapping**: The main process uses `better-sqlite3` [apps/desktop/electron/main.ts:52-52]() to bootstrap several local stores via `control-plane-owned-state.js`:
    - `bootstrapLocalControlPlaneDatabase`: Initializes the primary desktop state [apps/desktop/electron/main.ts:132-132]().
    - `createLocalWorkspaceRegistry`: Manages the list of known workspaces [apps/desktop/electron/main.ts:136-136]().
    - `createLocalAppCatalogStore`: Stores metadata for available workspace apps [apps/desktop/electron/main.ts:133-133]().
- **Git Integration**: Workspaces are initialized as Git repositories via `ensureWorkspaceGitRepo` [apps/desktop/electron/main.ts:138-138]().
- **Marketplace Integration**: The main process registers handlers for marketplace operations, including listing templates and materializing them into workspaces [apps/desktop/electron/main.ts:121-124]().

**Sources:** [apps/desktop/electron/main.ts:52-52](), [apps/desktop/electron/main.ts:132-138](), [apps/desktop/electron/main.ts:121-124]()

## BrowserView & Tab Management

The desktop shell provides a sophisticated multi-tab browser experience using Electron `BrowserView` objects. This allows the Agent and the User to operate in isolated "Spaces".

### Desktop Browser Service
The main process initializes a local HTTP server using `node:http` to facilitate communication and proxying [apps/desktop/electron/main.ts:101-106]().
- **Observability**: Network requests and console logs from `BrowserView` instances are captured. The system enforces limits like `BROWSER_REQUEST_HISTORY_LIMIT` and `BROWSER_OBSERVABILITY_ENTRY_LIMIT` to maintain performance [apps/desktop/electron/main.ts:168-191]().
- **Space Isolation**: Tabs are categorized into `user` or `agent` spaces [apps/desktop/src/types/electron.d.ts:229-229]().
- **Lifecycle Management**: The `createAgentSessionLifecycle` utility manages the transition of browser control between the user and the agent [apps/desktop/electron/main.ts:194-194]().

### Tab Features
- **Downloads**: Managed via `createBrowserPaneDownloads`, tracking status like `progressing`, `completed`, or `interrupted` [apps/desktop/electron/main.ts:164-166](), [apps/desktop/src/types/electron.d.ts:273-273]().
- **Popups**: Handled by `createBrowserPanePopups` to manage window-open requests from within tabs [apps/desktop/electron/main.ts:156-158]().
- **User Lock**: `createBrowserUserLock` allows users to explicitly take control of a browser surface, preventing agent interference [apps/desktop/electron/main.ts:193-193]().

**Sources:** [apps/desktop/electron/main.ts:156-194](), [apps/desktop/src/types/electron.d.ts:229-280]()

## IPC Architecture

Communication between the Renderer and Main process is governed by `ipcMain` handlers and the `contextBridge`.

### IPC Command Flow
The following diagram illustrates how a request from the UI (Renderer) flows through the IPC bridge to the Main process.

**Title: IPC Command Flow (Natural Language to Code Entities)**
```mermaid
graph TD
    subgraph "Renderer Process (ChatPane)"
        A["User requests file list"] --> B["window.electronAPI.fs.listDirectory()"]
    end

    subgraph "Preload Script (preload.ts)"
        B --> C["ipcRenderer.invoke('fs:list-directory')"]
    end

    subgraph "Main Process (main.ts)"
        C --> D["ipcMain.handle('fs:list-directory')"]
        D --> E["node:fs.readdirSync()"]
    end

    subgraph "OS / File System"
        E --> F["Workspace Directory"]
    end
```
**Sources:** [apps/desktop/electron/preload.ts:1-20](), [apps/desktop/electron/main.ts:68-98](), [apps/desktop/src/components/panes/ChatPane/index.tsx:117-119]()

### Protocol Registration
The main process handles deep-linking and authentication callbacks by registering a custom protocol. It uses `app.setAsDefaultProtocolClient` with specific arguments to ensure secondary instances pass the URL back to the primary instance [apps/desktop/electron/auth-protocol-registration.test.mjs:12-20]().

**Title: Code Entity Mapping (Bridge to Implementation)**
```mermaid
graph LR
    subgraph "Preload (electron.d.ts)"
        P1["window.electronAPI.runtime.getStatus"]
        P2["window.electronAPI.browser.capturePage"]
    end

    subgraph "Main Process (main.ts)"
        M1["ipcMain.handle('runtime:get-status')"]
        M2["BrowserView.webContents.capturePage()"]
    end

    P1 -- "IPC Invoke" --> M1
    P2 -- "IPC Invoke" --> M2
```
**Sources:** [apps/desktop/src/types/electron.d.ts:275-286](), [apps/desktop/electron/main.ts:60-80]()

## Preload & ContextBridge Bridge

The `preload.ts` script uses `contextBridge.exposeInMainWorld` to create a type-safe API for the renderer.

| Namespace | Responsibility |
| :--- | :--- |
| `fs` | File system operations, directory listing (`listDirectory`), and file previews [apps/desktop/electron/preload.ts:9-85](). |
| `browser` | Tab management, observability records, and screenshot capture [apps/desktop/electron/preload.ts:133-257](). |
| `runtime` | Accessing `RuntimeStatusPayload` and `RuntimeConfigPayload` [apps/desktop/electron/preload.ts:273-304](). |
| `workspace` | Control plane operations and session management [apps/desktop/src/types/electron.d.ts:82-88](). |

**Sources:** [apps/desktop/electron/preload.ts:1-304](), [apps/desktop/src/types/electron.d.ts:1-300]()

## App Update & Telemetry

- **Auto-Update**: The main process integrates `electron-updater` to handle background updates [apps/desktop/electron/main.ts:54-57]().
- **Sentry Integration**: Initialized early in the lifecycle [apps/desktop/electron/main.ts:10-33](). `attachScreenshot` is disabled by default to minimize idle CPU usage [apps/desktop/electron/main.ts:14-23]().
- **BFF Fetch**: A specialized handler `installBffFetchHandler` is used to proxy requests from the renderer to the Backend-For-Frontend (BFF) layer [apps/desktop/electron/main.ts:145-145]().

**Sources:** [apps/desktop/electron/main.ts:10-57](), [apps/desktop/electron/main.ts:145-145]()

---

# Page: IPC Bridge & window.electronAPI

# IPC Bridge & window.electronAPI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/electron/browser-pane/tab-state.ts](apps/desktop/electron/browser-pane/tab-state.ts)
- [apps/desktop/electron/browser-popup-preload.test.mjs](apps/desktop/electron/browser-popup-preload.test.mjs)
- [apps/desktop/electron/main.ts](apps/desktop/electron/main.ts)
- [apps/desktop/electron/preload.ts](apps/desktop/electron/preload.ts)
- [apps/desktop/src/components/layout/new-shell/Center.tsx](apps/desktop/src/components/layout/new-shell/Center.tsx)
- [apps/desktop/src/components/layout/new-shell/TopChrome.tsx](apps/desktop/src/components/layout/new-shell/TopChrome.tsx)
- [apps/desktop/src/components/layout/new-shell/useChatLayout.ts](apps/desktop/src/components/layout/new-shell/useChatLayout.ts)
- [apps/desktop/src/components/panes/ChatPane/index.tsx](apps/desktop/src/components/panes/ChatPane/index.tsx)
- [apps/desktop/src/types/electron.d.ts](apps/desktop/src/types/electron.d.ts)

</details>



The IPC (Inter-Process Communication) Bridge serves as the strictly typed boundary between the Electron Main process (Node.js) and the Renderer process (React UI). This bridge is implemented using Electron's `contextBridge` to expose a secure, limited API surface under the `window.electronAPI` namespace, ensuring that the UI cannot access sensitive Node.js primitives directly while still performing complex system operations.

## Architecture Overview

The bridge follows a "Namespace" pattern where related functions are grouped into logical domains (e.g., `fs`, `workspace`, `browser`). It primarily utilizes three communication patterns:
1.  **Invoke/Handle**: Asynchronous request-response pairs for data fetching and mutations.
2.  **Publisher/Subscriber**: One-way events from Main to Renderer (e.g., download progress, file changes).
3.  **Streaming Handle**: Specialized patterns for real-time updates like runtime status or browser state.

### Data Flow Diagram

The following diagram illustrates how a UI component interacts with the system through the bridge.

"IPC Data Flow: UI to System"
```mermaid
graph TD
    subgraph "RendererProcess(UI)"
        A["ReactComponent"] -- "calls" --> B["window.electronAPI.fs.listDirectory"]
        C["window.electronAPI.browser.onTabListUpdate"] -- "listens" --> D["UIStateStore"]
    end

    subgraph "PreloadScript(Bridge)"
        B -- "ipcRenderer.invoke" --> E[("IPCTunnel")]
        F[("IPCTunnel")] -- "callback" --> C
    end

    subgraph "MainProcess(Node.js)"
        E -- "ipcMain.handle" --> G["FileSystemHandler"]
        H["BrowserManager"] -- "webContents.send" --> F
    end

    G -- "returns" --> E
```
Sources: [apps/desktop/electron/preload.ts:1-318](), [apps/desktop/src/types/electron.d.ts:3-300]()

---

## The `window.electronAPI` Surface

The API is defined globally in `electron.d.ts` and implemented in `preload.ts`. It is partitioned into several functional namespaces.

### 1. File System (`fs`)
Provides managed access to the local filesystem, specifically scoped to workspace directories and user-selected paths.

| Function | Description | Return Type |
| :--- | :--- | :--- |
| `listDirectory` | Lists files/folders at a path | `Promise<LocalDirectoryResponse>` |
| `readFilePreview` | Gets metadata and content for previewing | `Promise<FilePreviewPayload>` |
| `createEntry` | Creates a new file or directory | `Promise<void>` |
| `watchFilePreview` | Subscribes to changes for a specific file | `Promise<string>` (subId) |

Sources: [apps/desktop/electron/preload.ts:9-85](), [apps/desktop/src/types/electron.d.ts:4-88]()

### 2. Workspace & Runtime (`workspace`, `runtime`)
Handles the lifecycle of the embedded holaOS runtime and the management of individual workspaces.

"Runtime Lifecycle and IPC Entities"
```mermaid
graph LR
    subgraph "CodeEntitySpace"
        API["window.electronAPI.runtime"]
        STATUS["RuntimeStatusPayload"]
        CONFIG["RuntimeConfigPayload"]
        UPDATE["RuntimeConfigUpdatePayload"]
    end

    subgraph "SystemState"
        API -- "getStatus()" --> STATUS
        API -- "getConfig()" --> CONFIG
        API -- "updateConfig()" --> UPDATE
    end

    STATUS -- "contains" --> S1["status: 'running' | 'error'"]
    STATUS -- "contains" --> S2["executablePath"]
    CONFIG -- "contains" --> C1["modelProxyBaseUrl"]
```
Sources: [apps/desktop/electron/preload.ts:273-303](), [apps/desktop/src/types/electron.d.ts:273-300]()

### 3. Browser Management (`browser`)
Controls the `BrowserView` instances used for both "User" and "Agent" web browsing spaces. This namespace is critical for the "Operator Surface" where the user supervises agent actions.

*   **State Management**: `onTabListUpdate` provides real-time updates on open tabs across spaces [apps/desktop/electron/preload.ts:208-214]().
*   **Navigation**: Functions like `newTab`, `closeTab`, and `setActiveTab` target specific workspace/tab identifiers [apps/desktop/electron/preload.ts:335-345]().
*   **Downloads**: The `onDownloadProgress` listener tracks active transfers initiated within the embedded browser [apps/desktop/electron/preload.ts:230-237]().

Sources: [apps/desktop/electron/preload.ts:168-248](), [apps/desktop/src/types/electron.d.ts:168-263]()

---

## Type-Safe Contracts

The bridge relies on shared interfaces to ensure the Main process and Renderer agree on data structures. Key contracts include:

### Operator Surface Payload
Defines the metadata for an active workspace surface (browser, editor, terminal, or app surface).
*   `surface_id`: Unique identifier for the view.
*   `surface_type`: One of `"browser"`, `"editor"`, `"terminal"`, or `"app_surface"`.
*   `mutability`: Controls if the user can take over an agent-owned surface (`"inspect_only"`, `"takeover_allowed"`, `"agent_owned"`).

Sources: [apps/desktop/src/types/electron.d.ts:230-246](), [apps/desktop/electron/preload.ts:182-198]()

### Runtime Status
The `RuntimeStatusPayload` is the primary health indicator for the application, used by the shell to gate UI access.

| Field | Type | Description |
| :--- | :--- | :--- |
| `status` | `RuntimeStatus` | `starting`, `running`, `stopped`, or `error` |
| `available` | `boolean` | Whether the runtime binary is found and executable |
| `url` | `string \| null` | The local Fastify API server address |
| `pid` | `number \| null` | The OS process ID of the `api-server` |

Sources: [apps/desktop/src/types/electron.d.ts:273-286](), [apps/desktop/electron/preload.ts:273-286]()

---

## Implementation Patterns

### Invoke Pattern
Used for one-off requests. The Renderer calls an async function which the Main process handles via `ipcMain.handle`.
*   **Example**: `window.electronAPI.browser.setActiveTab(id)` calls `ipcRenderer.invoke("browser:setActiveTab", id)` [apps/desktop/electron/preload.ts:344]().

### Listener Pattern
Used for event streams. The Renderer registers a callback that is triggered when the Main process sends a message via `ipcRenderer.on`.
*   **Example**: `onTabListUpdate` registers a listener for the `browser:tabList` channel [apps/desktop/electron/preload.ts:208-214]().

### Specialized Preloads
Beyond the primary bridge, holaOS uses specialized preloads for specific window types:
*   **Browser Popups**: `browserPopupPreload.ts` injects a loading overlay and spinner into OAuth/auth-style popup windows to provide feedback during page transitions [apps/desktop/electron/browser-popup-preload.test.mjs:16-38]().
*   **Popup Policy**: The system enforces that popups stay parented to the `mainWindow` and are `fullscreenable: false` to prevent OAuth flows from hijacking the workspace view [apps/desktop/electron/browser-popup-preload.test.mjs:51-73]().

Sources: [apps/desktop/electron/preload.ts:1-318](), [apps/desktop/electron/browser-pane/tab-state.ts:1-21]()

---

# Page: App Shell & Layout System

# App Shell & Layout System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/electron/windows-packaging.test.mjs](apps/desktop/electron/windows-packaging.test.mjs)
- [apps/desktop/scripts/npm-runner.mjs](apps/desktop/scripts/npm-runner.mjs)
- [apps/desktop/src/components/layout/AppShell.tsx](apps/desktop/src/components/layout/AppShell.tsx)
- [apps/desktop/src/components/layout/NotificationToastStack.tsx](apps/desktop/src/components/layout/NotificationToastStack.tsx)
- [apps/desktop/src/components/layout/new-shell/ChatPanel.tsx](apps/desktop/src/components/layout/new-shell/ChatPanel.tsx)
- [apps/desktop/src/components/layout/new-shell/IssuesSidebar.test.mjs](apps/desktop/src/components/layout/new-shell/IssuesSidebar.test.mjs)
- [apps/desktop/src/components/layout/new-shell/NewAppShell.test.mjs](apps/desktop/src/components/layout/new-shell/NewAppShell.test.mjs)
- [apps/desktop/src/components/layout/new-shell/NewAppShell.tsx](apps/desktop/src/components/layout/new-shell/NewAppShell.tsx)
- [apps/desktop/src/components/layout/new-shell/NotificationStack.tsx](apps/desktop/src/components/layout/new-shell/NotificationStack.tsx)
- [apps/desktop/src/components/layout/new-shell/Overlays.tsx](apps/desktop/src/components/layout/new-shell/Overlays.tsx)
- [apps/desktop/src/components/layout/new-shell/SearchDialog.tsx](apps/desktop/src/components/layout/new-shell/SearchDialog.tsx)
- [apps/desktop/src/components/layout/new-shell/Sidebar.tsx](apps/desktop/src/components/layout/new-shell/Sidebar.tsx)
- [apps/desktop/src/components/layout/new-shell/TeammatesPane.tsx](apps/desktop/src/components/layout/new-shell/TeammatesPane.tsx)
- [apps/desktop/src/components/layout/new-shell/WorkspaceSurfaces.test.mjs](apps/desktop/src/components/layout/new-shell/WorkspaceSurfaces.test.mjs)
- [apps/desktop/src/components/layout/new-shell/state/ui.ts](apps/desktop/src/components/layout/new-shell/state/ui.ts)
- [apps/desktop/src/components/onboarding/FirstWorkspacePane.tsx](apps/desktop/src/components/onboarding/FirstWorkspacePane.tsx)
- [apps/desktop/src/lib/StoplightContext.tsx](apps/desktop/src/lib/StoplightContext.tsx)
- [apps/desktop/src/lib/workspaceDesktop.tsx](apps/desktop/src/lib/workspaceDesktop.tsx)
- [runtime/deploy/build_runtime_root.test.mjs](runtime/deploy/build_runtime_root.test.mjs)

</details>



The App Shell is the primary React-based container for the holaOS desktop interface. It manages the layout system, workspace state synchronization, and the routing of agent-produced outputs to the appropriate UI surfaces. holaOS currently maintains two shell architectures: the legacy **AppShell** and the modern **NewAppShell**.

## New Shell Architecture

The `NewAppShell` (implemented in `NewAppShell.tsx`) represents the current evolution of the holaOS interface, moving towards a flexible, tab-based workspace model with a persistent sidebar and a dedicated chat panel.

### Layout Modes
The layout is determined by `useChatLayout()`, which switches between two primary modes:
*   **Split Mode**: Displays a center canvas (tabs/surfaces) and a right-aligned `ChatPanel` [apps/desktop/src/components/layout/new-shell/NewAppShell.tsx:139-159]().
*   **Focus Mode**: Collapses the center canvas to provide a chat-centric experience. This is triggered either manually or automatically when no tabs are open [apps/desktop/src/components/layout/new-shell/state/ui.ts:74-82]().

### Sidebar & Navigation
The `Sidebar` serves as the global navigation hub, managed via `sidebarSectionAtom` [apps/desktop/src/components/layout/new-shell/state/ui.ts:38-41]().
*   **Workspace Switcher**: Allows rapid switching between local environments [apps/desktop/src/components/layout/new-shell/Sidebar.tsx:196]().
*   **Sections**: Includes "Home" (workspace navigation), "Agent Team" (issues/teammates), "Inbox" (proposals), and "Artifacts" [apps/desktop/src/components/layout/new-shell/Sidebar.tsx:224-232]().
*   **Resize Logic**: Supports interactive width adjustment between `SIDEBAR_MIN_WIDTH` (220px) and `SIDEBAR_MAX_WIDTH` (480px) [apps/desktop/src/components/layout/new-shell/Sidebar.tsx:134-166]().

Sources: [apps/desktop/src/components/layout/new-shell/NewAppShell.tsx:40-161](), [apps/desktop/src/components/layout/new-shell/Sidebar.tsx:120-222](), [apps/desktop/src/components/layout/new-shell/state/ui.ts:7-113]()

## Component Hierarchy & State Flow

The shell utilizes **Jotai** for atomic state management, allowing components like the `SearchDialog` or `Sidebar` to trigger layout changes without prop-drilling.

### New Shell Entity Mapping
```mermaid
graph TD
    subgraph "NewAppShell (Renderer)"
        NAS["NewAppShell.tsx"] --> SB["Sidebar.tsx"]
        NAS --> TC["TopChrome.tsx"]
        NAS --> C["Center.tsx"]
        NAS --> CP["ChatPanel.tsx"]
    end

    subgraph "Global Overlays"
        NAS --> SD["SearchDialog.tsx"]
        NAS --> NTD["NewTabDialog.tsx"]
        NAS --> NID["NewIssueDialog.tsx"]
    end

    subgraph "State Management (Jotai)"
        FMA["focusModeAtom"]
        SSA["sidebarSectionAtom"]
        ITA["internalTabsAtom"]
    end

    SB -- "setSection" --> SSA
    TC -- "render tabs" --> ITA
    CP -- "toggle focus" --> FMA
    C -- "render active" --> ITA
```
Sources: [apps/desktop/src/components/layout/new-shell/NewAppShell.tsx:40-69](), [apps/desktop/src/components/layout/new-shell/state/ui.ts:1-169](), [apps/desktop/src/components/layout/new-shell/state/internalTabs.ts:1-73]()

## Workspace Surfaces & Panes

The "Center" of the shell renders various surfaces based on the active tab or navigation state.

### Internal Surfaces
These are specialized React-based views for workspace management:
*   **IssuesBoardPane**: A Kanban-style board for tracking agent tasks, filtered by status (e.g., `todo`, `in_progress`, `done`) [apps/desktop/src/components/layout/new-shell/IssuesBoardPane.tsx:86-115]().
*   **TeammatesPane**: Manages the agent roster, including custom instructions, capabilities, and skills (stored as `SKILL.md` files) [apps/desktop/src/components/layout/new-shell/TeammatesPane.tsx:55-106]().
*   **WorkspaceDashboardPane**: Provides an overview of workspace activity and high-priority issues [apps/desktop/src/components/layout/new-shell/WorkspaceDashboardPane.tsx:124-132]().

### Browser & Files
The shell integrates native `BrowserView` instances through the `BrowserPane` and file management via the `FileExplorerPane`. The `browserViewSuspendedAtom` automatically detaches the native browser layer when React-based overlays (like `SearchDialog`) are open to prevent rendering collisions [apps/desktop/src/components/layout/new-shell/state/ui.ts:156-168]().

Sources: [apps/desktop/src/components/layout/new-shell/TeammatesPane.tsx:38-106](), [apps/desktop/src/components/layout/new-shell/Center.tsx:38-46](), [apps/desktop/src/components/layout/new-shell/state/ui.ts:156-168]()

## Layout Logic & Resizing

### Resizing Constraints
Both the Sidebar and Chat Panel support interactive dragging:
| Component | Atom | Min Width | Max Width | Default |
| :--- | :--- | :--- | :--- | :--- |
| **Sidebar** | `sidebarWidthAtom` | 220px | 480px | 260px |
| **Chat Panel** | `chatPanelWidthAtom` | 360px | 720px | 480px |

Sources: [apps/desktop/src/components/layout/new-shell/state/ui.ts:17-23](), [apps/desktop/src/components/layout/new-shell/state/ui.ts:107-113]()

### macOS Traffic Light Compensation
On macOS, frameless windows require a gutter for window controls (close/min/max). The `StoplightProvider` and `useStoplightCompensation` hook provide a 60px padding (`STOPLIGHT_PAD_PX`) to the leftmost panel header, but only when not in fullscreen mode [apps/desktop/src/lib/StoplightContext.tsx:38-96]().

Sources: [apps/desktop/src/lib/StoplightContext.tsx:1-96]()

## Onboarding & Creation Flow

The `FirstWorkspacePane` manages the multi-step wizard for new users:
1.  **Name**: User defines the workspace name [apps/desktop/src/components/onboarding/FirstWorkspacePane.tsx:178-194]().
2.  **Folder**: User selects a local directory (default sandbox or custom) [apps/desktop/src/components/onboarding/FirstWorkspacePane.tsx:216-220]().
3.  **Layout**: User chooses between "Workspace" (Split) or "Chat" (Focus) mode [apps/desktop/src/components/onboarding/FirstWorkspacePane.tsx:77-82]().

The creation process is handled by `createWorkspace` in `useWorkspaceDesktop`, which manages phases from `creating_workspace` to `finalizing` [apps/desktop/src/lib/workspaceDesktop.tsx:154-158]().

Sources: [apps/desktop/src/components/onboarding/FirstWorkspacePane.tsx:40-160](), [apps/desktop/src/lib/workspaceDesktop.tsx:144-199]()

## Global Systems

### Search & Command Palette
The `SearchDialog` (triggered by `Cmd+K`) provides a universal entry point for:
*   Switching workspaces.
*   Opening internal surfaces (Dashboard, Board, Teammates).
*   Creating new issues or sessions.

### Notification Stack
The `NotificationStack` renders ephemeral toasts and persistent task proposals. Proposals are filtered to ensure users are not double-notified of tasks already seen in the sidebar [apps/desktop/src/components/layout/new-shell/NewAppShell.tsx:166]().

### Runtime Status Gating
The shell monitors `runtimeStatus` to gate interactions. If the runtime is not `running`, the UI may display blocking screens or loading states [apps/desktop/src/lib/workspaceDesktop.tsx:185-194]().

Sources: [apps/desktop/src/components/layout/new-shell/SearchDialog.tsx:7-75](), [apps/desktop/src/components/layout/new-shell/NotificationStack.tsx:1-10](), [apps/desktop/src/lib/workspaceDesktop.tsx:183-199]()

---

# Page: Workspace Panes

# Workspace Panes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/electron/browser-pane/tab-state.ts](apps/desktop/electron/browser-pane/tab-state.ts)
- [apps/desktop/electron/browser-popup-preload.test.mjs](apps/desktop/electron/browser-popup-preload.test.mjs)
- [apps/desktop/src/components/auth/CodexOAuthModal.tsx](apps/desktop/src/components/auth/CodexOAuthModal.tsx)
- [apps/desktop/src/components/integration/IntegrationLogo.tsx](apps/desktop/src/components/integration/IntegrationLogo.tsx)
- [apps/desktop/src/components/layout/new-shell/Center.tsx](apps/desktop/src/components/layout/new-shell/Center.tsx)
- [apps/desktop/src/components/layout/new-shell/FilePreviewPane.tsx](apps/desktop/src/components/layout/new-shell/FilePreviewPane.tsx)
- [apps/desktop/src/components/layout/new-shell/TopChrome.tsx](apps/desktop/src/components/layout/new-shell/TopChrome.tsx)
- [apps/desktop/src/components/layout/new-shell/useChatLayout.ts](apps/desktop/src/components/layout/new-shell/useChatLayout.ts)
- [apps/desktop/src/components/panes/BackgroundTasksPane.tsx](apps/desktop/src/components/panes/BackgroundTasksPane.tsx)
- [apps/desktop/src/components/panes/BrowserPane.tsx](apps/desktop/src/components/panes/BrowserPane.tsx)
- [apps/desktop/src/components/panes/ChatPane.test.mjs](apps/desktop/src/components/panes/ChatPane.test.mjs)
- [apps/desktop/src/components/panes/ChatPane/AssistantTurn/IntegrationProposalCard.tsx](apps/desktop/src/components/panes/ChatPane/AssistantTurn/IntegrationProposalCard.tsx)
- [apps/desktop/src/components/panes/ChatPane/Composer/index.tsx](apps/desktop/src/components/panes/ChatPane/Composer/index.tsx)
- [apps/desktop/src/components/panes/InternalSurfacePane.tsx](apps/desktop/src/components/panes/InternalSurfacePane.tsx)
- [sdk/editor/src/MarkdownEditor.tsx](sdk/editor/src/MarkdownEditor.tsx)

</details>



Individual panes represent the core functional units of the holaOS desktop interface. They are managed within the tri-pane layout system—primarily through the `Center` component in the new shell—and communicate with the [Runtime API Server]() via the [IPC Bridge](). Each pane is responsible for a specific domain: communication, file management, web browsing, application surfaces, or automation scheduling.

## ChatPane

The `ChatPane` is the primary interface for human-agent interaction. It handles message streaming, execution tracing, and model configuration.

### Implementation and Data Flow
The pane utilizes a streaming handle pattern to receive real-time updates from the runtime. It manages a complex internal state for the `Composer` (input area), which supports slash commands, file attachments, and reasoning effort toggles.

*   **Streaming:** Displays messages as they are produced by the agent, including "thinking" blocks and tool execution traces [apps/desktop/src/components/panes/ChatPane.test.mjs:29-32]().
*   **Execution Timeline:** Renders turns to show step-by-step progress, including tool calls and status transitions. It distinguishes between standard turns and "Lab Controller" sessions used for onboarding [apps/desktop/src/components/panes/ChatPane.test.mjs:44-46]().
*   **Onboarding Variant:** A specialized mode that bypasses normal session logic to enter a `workspace_onboarding` session immediately, utilizing survey-style alignment cards [apps/desktop/src/components/panes/ChatPane.test.mjs:84-95]().
*   **Attachments:** Handles local and workspace files. It validates model support for image inputs using `supportsImageInput` [apps/desktop/src/components/panes/ChatPane.test.mjs:37-38]().
*   **Reasoning Effort:** Supports an "effective thinking value" passed to the runtime to control model reasoning depth [apps/desktop/src/components/panes/ChatPane.test.mjs:145-147]().

### Chat Interaction Logic
The following diagram illustrates how a user message in the `ChatPane` triggers a sequence of events across the system.

**Chat Interaction Logic**
```mermaid
sequenceDiagram
    participant U as "User (ChatPane)"
    participant IPC as "window.electronAPI"
    participant R as "Runtime (Runner Worker)"
    participant S as "State Store (SQLite)"

    U->>IPC: "workspace.createAgentSessionTurn(sessionId, input)"
    IPC->>R: "POST /workspaces/:id/sessions/:id/turns"
    R->>S: "Insert TurnRecord"
    R-->>U: "Return Stream Handle"
    loop "Streaming Events"
        R->>U: "'thinking' | 'trace_step' | 'text_delta'"
        U->>U: "Update UI State"
    end
    R->>S: "Update Session State"
```
Sources: [apps/desktop/src/components/panes/ChatPane.test.mjs:48-50](), [apps/desktop/src/components/panes/ChatPane.test.mjs:145-147]()

---

## FileExplorerPane & FilePreviewPane

The file management system is split between the directory listing (`FileExplorerPane`) and the content viewer (`FilePreviewPane`).

### Key Features
*   **File Previewing:** The `FilePreviewPane` uses `window.electronAPI.fs.readFilePreview` to determine how to render a file based on its `kind` (image, pdf, presentation, table, or text) [apps/desktop/src/components/layout/new-shell/FilePreviewPane.tsx:41-44]().
*   **Specialized Editors:** 
    *   **SpreadsheetEditor:** Renders `.csv` or `.xlsx` data using a grid interface [apps/desktop/src/components/layout/new-shell/FilePreviewPane.tsx:137-142]().
    *   **MarkdownEditor:** A Tiptap-based editor from `@holaboss/editor` supporting GFM tables and slash commands [sdk/editor/src/MarkdownEditor.tsx:185-187]().
    *   **HtmlPreviewFrame:** Renders `.html` files in a sandboxed environment [apps/desktop/src/components/layout/new-shell/FilePreviewPane.tsx:160-164]().
*   **File Watcher & Drafts:** The `useFileDraft` hook manages local unsaved changes (`draft`) and re-baselines content if the disk version changes, tracked via `preview.modifiedAt` [apps/desktop/src/components/layout/new-shell/FilePreviewPane.tsx:201-203]().

### File System Entity Mapping
This diagram bridges the UI representation of files to the underlying Electron/Node.js filesystem APIs.

**FileSystem Entity Mapping**
```mermaid
graph TD
    subgraph "UI Space (FilePreviewPane)"
        A["FilePreviewPane"] --> B["SpreadsheetEditor"]
        A --> C["MarkdownEditor"]
        A --> D["PresentationPreview"]
    end

    subgraph "Code Entity Space (Electron/FS)"
        E["window.electronAPI.fs.readFilePreview"]
        F["window.electronAPI.fs.writeTextFile"]
        G["window.electronAPI.fs.deletePath"]
    end

    A -- "fetches via" --> E
    C -- "saves via" --> F
    A -- "removes via" --> G
```
Sources: [apps/desktop/src/components/layout/new-shell/FilePreviewPane.tsx:41-44](), [apps/desktop/src/components/layout/new-shell/FilePreviewPane.tsx:211-215](), [apps/desktop/src/components/layout/new-shell/TopChrome.tsx:162-164]()

---

## BrowserPane

The `BrowserPane` manages Electron `BrowserView` instances, partitioned into **User** and **Agent** spaces to ensure isolation of sessions and cookies.

*   **Tab State Management:** Managed via `createBrowserPaneTabState`, which handles the lifecycle of `BrowserView` objects and their associated metadata (history, console entries, requests) [apps/desktop/electron/browser-pane/tab-state.ts:16-21]().
*   **Space Isolation:** The system maintains separate `BrowserTabSpaceState` for user and agent contexts, allowing agents to browse without polluting user sessions [apps/desktop/electron/browser-pane/tab-state.ts:136-144]().
*   **Navigation:** Implements standard browser controls with URL normalization that converts plain text into search queries or adds missing protocols [apps/desktop/src/components/panes/BrowserPane.tsx:86-113]().
*   **Popups:** Uses `browserPopupPreload.ts` to inject a loading overlay and manage OAuth-style popup windows, ensuring they remain parented to the main window [apps/desktop/electron/browser-popup-preload.test.mjs:16-27]().

Sources: [apps/desktop/electron/browser-pane/tab-state.ts:62-88](), [apps/desktop/src/components/panes/BrowserPane.tsx:183-189](), [apps/desktop/electron/browser-popup-preload.test.mjs:51-63]()

---

## Internal & Dashboard Panes

These panes provide specialized workspace management views.

### InternalSurfacePane
A multi-purpose renderer for system-generated content or workspace files.
*   **Path Resolution:** Includes robust logic for resolving relative paths to absolute workspace paths using `resolveWorkspacePreviewPath` [apps/desktop/src/components/panes/InternalSurfacePane.tsx:227-235]().
*   **Dirty State:** Tracks unsaved changes via `isDirtyRef` to prevent data loss during external file refreshes [apps/desktop/src/components/panes/InternalSurfacePane.tsx:153-154]().

### Dashboard & Social Panes
*   **WorkspaceDashboardPane:** Provides a high-level overview of the current workspace [apps/desktop/src/components/layout/new-shell/Center.tsx:75-75]().
*   **TeammatesPane:** Manages agent and human collaborators within the workspace [apps/desktop/src/components/layout/new-shell/Center.tsx:73-73]().
*   **IssuesBoardPane & IssueDetailPane:** Dedicated surfaces for tracking tasks and detailed issue statuses [apps/desktop/src/components/layout/new-shell/Center.tsx:66-71]().

### Background & Automation Panes
*   **BackgroundTasksPane:** Monitors long-running operations and agent background activities [apps/desktop/src/components/panes/BackgroundTasksPane.tsx]().
*   **AutomationsPane:** (Reference to existing system) Manages cronjobs and scheduled agent turns.

Sources: [apps/desktop/src/components/layout/new-shell/Center.tsx:54-76](), [apps/desktop/src/components/panes/InternalSurfacePane.tsx:130-152]()

---

# Page: Onboarding, Auth & Marketplace

# Onboarding, Auth & Marketplace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/electron/auth-protocol-registration.test.mjs](apps/desktop/electron/auth-protocol-registration.test.mjs)
- [apps/desktop/index-branding.test.mjs](apps/desktop/index-branding.test.mjs)
- [apps/desktop/index.html](apps/desktop/index.html)
- [apps/desktop/scripts/local-windows-output.test.mjs](apps/desktop/scripts/local-windows-output.test.mjs)
- [apps/desktop/scripts/run-electron-builder.mjs](apps/desktop/scripts/run-electron-builder.mjs)
- [apps/desktop/scripts/run-packaged.mjs](apps/desktop/scripts/run-packaged.mjs)
- [apps/desktop/src/components/auth/AuthPanel-branding.test.mjs](apps/desktop/src/components/auth/AuthPanel-branding.test.mjs)
- [apps/desktop/src/components/auth/AuthPanel.tsx](apps/desktop/src/components/auth/AuthPanel.tsx)
- [apps/desktop/src/components/auth/SignInScreen.test.mjs](apps/desktop/src/components/auth/SignInScreen.test.mjs)
- [apps/desktop/src/components/auth/SignInScreen.tsx](apps/desktop/src/components/auth/SignInScreen.tsx)
- [apps/desktop/src/components/layout/new-shell/NewAppShell.tsx](apps/desktop/src/components/layout/new-shell/NewAppShell.tsx)
- [apps/desktop/src/components/layout/new-shell/Sidebar.tsx](apps/desktop/src/components/layout/new-shell/Sidebar.tsx)
- [apps/desktop/src/components/layout/new-shell/state/ui.ts](apps/desktop/src/components/layout/new-shell/state/ui.ts)
- [apps/desktop/src/components/onboarding/FirstWorkspacePane.tsx](apps/desktop/src/components/onboarding/FirstWorkspacePane.tsx)
- [apps/desktop/src/lib/StoplightContext.tsx](apps/desktop/src/lib/StoplightContext.tsx)
- [apps/desktop/src/lib/workspaceDesktop.tsx](apps/desktop/src/lib/workspaceDesktop.tsx)
- [runtime/deploy/bootstrap/windows.mjs](runtime/deploy/bootstrap/windows.mjs)

</details>



This section documents the entry-point experiences for holaOS, including the initial workspace creation flow, the multi-provider authentication system, billing management, and the extensible Marketplace for apps and templates.

## Workspace Onboarding Flow

The onboarding process is designed to transition a user from a fresh installation to a functional workspace. This flow is primarily managed by `NewAppShell` and specialized step components coordinated by the `useWorkspaceDesktop` hook.

### First Workspace Creation
When no workspaces exist (detected via `hasHydratedWorkspaceList` and `hasWorkspaces`), the UI presents the `FirstWorkspacePane` in "full" variant [apps/desktop/src/components/layout/new-shell/NewAppShell.tsx:131-137](). 

The creation process follows a three-step wizard [apps/desktop/src/components/onboarding/FirstWorkspacePane.tsx:27-32]():
1.  **Name**: Users pick a workspace name [apps/desktop/src/components/onboarding/FirstWorkspacePane.tsx:178-188]().
2.  **Folder**: Users choose between a default path (within the `sandboxRoot`) or a custom directory via `chooseWorkspaceFolder` [apps/desktop/src/components/onboarding/FirstWorkspacePane.tsx:216-235]().
3.  **Layout**: Users select a "Main View" preference: **Workspace** (split layout) or **Chat** (canvas mode) [apps/desktop/src/components/onboarding/FirstWorkspacePane.tsx:254-265]().

### Creation Lifecycle (`CreatingView`)
Once the user confirms, `isCreatingWorkspace` becomes true, and the UI switches to `CreatingView` [apps/desktop/src/components/onboarding/FirstWorkspacePane.tsx:162-171](). This view tracks the internal phases:
- `creating_workspace`
- `copying_browser_profile`
- `importing_browser_profile`
- `finalizing`

These phases are driven by the `workspaceCreatePhase` state in the desktop library [apps/desktop/src/lib/workspaceDesktop.tsx:154-159]().

**Sources:**
- `apps/desktop/src/components/layout/new-shell/NewAppShell.tsx`
- `apps/desktop/src/components/onboarding/FirstWorkspacePane.tsx`
- `apps/desktop/src/lib/workspaceDesktop.tsx`

## Authentication & Identity

holaOS implements a hybrid authentication model that supports both a managed Holaboss account and direct connections to LLM providers.

### AuthPanel Implementation
The `AuthPanel` serves as the central configuration hub for identity and model routing.
- **Managed Auth**: Uses `useDesktopAuthSession` to manage the Holaboss account lifecycle [apps/desktop/src/lib/workspaceDesktop.tsx:14]().
- **Direct Providers**: Users can configure "OpenAI Compatible", "Anthropic Native", or "Ollama" endpoints by providing their own API keys.
- **Model Routing**: The panel allows selecting specific models for different system roles like **Background Tasks**, **Recall Embeddings**, and **Image Generation**.

### Protocol Registration & Auth Callbacks
To handle OAuth redirects back to the desktop app, holaOS registers a custom protocol (`AUTH_CALLBACK_PROTOCOL`). 

| Mechanism | Code Entity / Logic |
| :--- | :--- |
| **Protocol Registration** | `app.setAsDefaultProtocolClient` is called in the main process [apps/desktop/electron/auth-protocol-registration.test.mjs:17-20](). |
| **Launch Target** | `defaultAppLaunchTargetArg()` ensures protocol-spawned instances target the correct entry point [apps/desktop/electron/auth-protocol-registration.test.mjs:13-16](). |
| **Dev Recovery** | `loadRecoveredDevLaunchContext` allows dev-mode instances to persist the VITE server URL across protocol spawns [apps/desktop/electron/auth-protocol-registration.test.mjs:30-32](). |
| **Single Instance** | `singleInstanceLock` prevents auth callbacks from opening duplicate windows [apps/desktop/electron/auth-protocol-registration.test.mjs:49-57](). |

**Sources:**
- `apps/desktop/electron/auth-protocol-registration.test.mjs`
- `apps/desktop/src/lib/auth/authClient.ts`
- `apps/desktop/src/lib/workspaceDesktop.tsx`

## Marketplace & App Catalog

The Marketplace allows users to extend workspaces with "Apps" (functional integrations) and "Templates".

### App Display Resolution
Apps in the catalog self-declare a `provider_id` in their `app.runtime.yaml` [apps/desktop/src/lib/workspaceDesktop.tsx:23-27](). The desktop shell resolves these to user-friendly names and logos using Composio toolkit metadata [apps/desktop/src/lib/workspaceDesktop.tsx:75-87]().

### Integration Binding
When an app requires a third-party connection (e.g., Slack, GitHub), the `useIntegrationBinding` hook manages the OAuth flow:
- **Polling**: Uses a progressive poll cadence starting at 800ms and backing off to 3s [apps/desktop/src/lib/workspaceDesktop.tsx:96-110]().
- **Focus-Awareness**: `sleepUntilFocusOrTimeout` triggers an immediate poll when the user switches back from their browser to the holaOS window [apps/desktop/src/lib/workspaceDesktop.tsx:116-142]().

### Data Flow: Marketplace to Runtime
The following diagram illustrates how a marketplace selection results in a running app.

**Marketplace Installation Flow**
```mermaid
sequenceDiagram
    participant UI as "AppCatalogCard"
    participant WDS as "useWorkspaceDesktop"
    participant IPC as "window.electronAPI.workspace"
    participant RT as "Runtime (api-server)"

    UI->>WDS: "onInstall(appId, connectionId)"
    WDS->>IPC: "installApp(workspaceId, appId, connectionId)"
    IPC->>RT: "POST /workspaces/:id/apps"
    Note over RT: "Fetch app.runtime.yaml"
    RT->>RT: "Setup Environment & MCP Sidecar"
    RT-->>UI: "Update State to 'installed'"
```

**Sources:**
- `apps/desktop/src/lib/workspaceDesktop.tsx`
- `apps/desktop/src/components/layout/new-shell/Sidebar.tsx`

## Billing & Credits

Billing is integrated to provide transparency for managed model usage via the `DesktopBillingProvider` [apps/desktop/src/components/layout/new-shell/NewAppShell.tsx:44-48]().

- **CreditsPill**: Displays current balance in the UI.
- **BillingSummaryCard**: Provides a breakdown of the current plan and usage.
- **Stoplight Compensation**: On macOS, the shell reserves `STOPLIGHT_PAD_PX` (60px) to avoid colliding with window controls [apps/desktop/src/lib/StoplightContext.tsx:43-59]().

### Entity Mapping: Billing & UI State
The following diagram maps UI billing concepts to their code representations and data sources.

**Billing Code Entities**
```mermaid
graph TD
    subgraph "UI_Shell"
        NAS["NewAppShell"]
        DBP["DesktopBillingProvider"]
        SC["StoplightProvider"]
    end

    subgraph "State_Atoms"
        FMA["focusModeAtom"]
        WVM["workspaceMainViewModeMapAtom"]
    end

    subgraph "Logic"
        UWD["useWorkspaceDesktop"]
        USC["useStoplightCompensation"]
    end

    NAS --> DBP
    NAS --> SC
    DBP --> UWD
    SC --> USC
    UWD --> FMA
    UWD --> WVM
```

**Sources:**
- `apps/desktop/src/components/layout/new-shell/NewAppShell.tsx`
- `apps/desktop/src/lib/StoplightContext.tsx`
- `apps/desktop/src/components/layout/new-shell/state/ui.ts`

---

# Page: Runtime

# Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/api-server/src/app.test.ts](runtime/api-server/src/app.test.ts)
- [runtime/api-server/src/app.ts](runtime/api-server/src/app.ts)
- [runtime/api-server/src/index.ts](runtime/api-server/src/index.ts)
- [runtime/api-server/src/runtime-sentry.ts](runtime/api-server/src/runtime-sentry.ts)
- [runtime/api-server/tsup.config.ts](runtime/api-server/tsup.config.ts)
- [runtime/harness-host/package.json](runtime/harness-host/package.json)
- [runtime/harness-host/src/index.test.ts](runtime/harness-host/src/index.test.ts)
- [runtime/harness-host/src/index.ts](runtime/harness-host/src/index.ts)
- [runtime/state-store/src/store.test.ts](runtime/state-store/src/store.test.ts)
- [runtime/state-store/src/store.ts](runtime/state-store/src/store.ts)

</details>



The **holaOS Runtime** is a portable, headless execution engine responsible for managing workspaces, orchestrating agent runs, and maintaining the system's state. It is designed to be environment-agnostic, allowing it to run embedded within the [Desktop Application](#2) via Electron or as a standalone service in a server environment.

The runtime is composed of three primary sub-packages:
1.  **`api-server`**: A Fastify-based HTTP interface for external control and worker orchestration [runtime/api-server/src/app.ts:10-185]().
2.  **`state-store`**: A persistence layer backed by SQLite [runtime/state-store/src/store.ts:1-22]().
3.  **`harness-host`**: The execution boundary where agent logic actually runs, wrapping core agent libraries like `@mariozechner/pi-coding-agent` [runtime/harness-host/package.json:23-28]().

### System Architecture & Code Mapping

The following diagram illustrates how high-level runtime concepts map to specific classes and files within the codebase.

**Runtime Entity Map**
```mermaid
graph TD
    subgraph "API Space [runtime/api-server]"
        [FastifyInstance] --> [RuntimeQueueWorker]
        [FastifyInstance] --> [RuntimeAppLifecycleExecutor]
        [FastifyInstance] --> [NativeRunnerExecutor]
        [FastifyInstance] --> [RuntimeCronWorker]
    end

    subgraph "Persistence [runtime/state-store]"
        [RuntimeStateStore] --> ["runtime.db (SQLite)"]
        [RuntimeStateStore] --> ["host-state.db (SQLite)"]
        [RuntimeStateStore] --> ["control-plane.db (SQLite)"]
    end

    subgraph "Execution [runtime/harness-host]"
        [NativeRunnerExecutor] -- "spawns" --> [ts-runner.ts]
        [ts-runner.ts] -- "executes" --> [holaboss-harness-host]
        [holaboss-harness-host] -- "runs" --> ["pi-coding-agent"]
    end

    [FastifyInstance] -- "reads/writes" --> [RuntimeStateStore]
    [RuntimeQueueWorker] -- "triggers" --> [NativeRunnerExecutor]

    style [FastifyInstance] stroke-dasharray: 5 5
```
Sources: [runtime/api-server/src/app.ts:10-185](), [runtime/api-server/src/runner-worker.ts:188-191](), [runtime/state-store/src/store.ts:15-22](), [runtime/harness-host/src/index.ts:68-97]()

---

### Core Subsystems

#### 3.1 Runtime API Server
The `api-server` is the entry point for all runtime operations. It uses **Fastify** to expose REST endpoints for workspace management, session control, and application lifecycle. It initializes background workers such as `RuntimeQueueWorker`, `RuntimeCronWorker`, and `RuntimeEvolveWorker` to handle asynchronous logic [runtime/api-server/src/app.ts:42-77]().
*   **Key File**: [runtime/api-server/src/app.ts:10-185]()
*   **For details, see [Runtime API Server](#3.1)**

#### 3.2 State Store
The `state-store` provides a unified interface for interacting with SQLite databases. It manages `host-state.db` (for global settings), `control-plane.db` (for user profiles and catalog), and workspace-specific `runtime.db` files (located in `.holaboss/state/`) [runtime/state-store/src/store.ts:15-22](). It handles schema migrations via `MigrationRunner` [runtime/state-store/src/store.ts:9-13]().
*   **Key Class**: `RuntimeStateStore` in [runtime/state-store/src/store.ts:37-40]()
*   **For details, see [State Store](#3.2)**

#### 3.3 Agent Execution & Run Compilation
When an agent "run" is triggered, the runtime compiles a **Workspace Runtime Plan**. This involves resolving environment variables, staging Model Context Protocol (MCP) servers, and preparing the harness environment for execution using the `NativeRunnerExecutor` [runtime/api-server/src/runner-worker.ts:188-191]().
*   **Key File**: [runtime/api-server/src/ts-runner.ts:1-21]()
*   **For details, see [Agent Execution & Run Compilation](#3.3)**

#### 3.4 Memory, Continuity & Evolve
holaOS implements a multi-layer memory model. The `RuntimeEvolveWorker` proactively processes session history to promote relevant information into durable memory, ensuring continuity across agent sessions [runtime/api-server/src/app.ts:49-51]().
*   **Key Class**: `RuntimeEvolveWorker` in [runtime/api-server/src/evolve-worker.ts:1-10]()
*   **For details, see [Memory, Continuity & Evolve](#3.4)**

#### 3.5 App Lifecycle & MCP Integration
Workspaces can host local applications defined in `app.runtime.yaml`. The `RuntimeAppLifecycleExecutor` manages the setup, health-checking, and execution of these apps [runtime/api-server/src/app-lifecycle-worker.ts:97-99](), including the orchestration of MCP hosts to expose app tools [runtime/api-server/src/workspace-mcp-host.ts:1-20]().
*   **Key File**: [runtime/api-server/src/app-lifecycle-worker.ts:93-99]()
*   **For details, see [App Lifecycle & MCP Integration](#3.5)**

---

### Deployment Modes

The runtime is designed to be portable and can be launched in different modes depending on the environment.

| Mode | Port (Default) | Context |
| :--- | :--- | :--- |
| **Embedded** | `3060` (or dynamic) | Launched by Electron; `HOLABOSS_EMBEDDED_RUNTIME` is set to `1` [runtime/api-server/src/index.ts:54-55](). |
| **Standalone** | `3060` | Launched via `node dist/index.mjs` or binary [runtime/api-server/src/index.ts:93-105](). |

Sources: [runtime/api-server/src/index.ts:52-59](), [runtime/api-server/src/index.ts:92-105]()

### Execution Flow

The following diagram bridges the gap between a user request and the code entities that execute it.

**Run Execution Lifecycle**
```mermaid
sequenceDiagram
    participant API as "app.ts (Fastify)"
    participant QW as "RuntimeQueueWorker"
    participant RE as "NativeRunnerExecutor"
    participant TS as "ts-runner.ts"
    participant HH as "harness-host"

    Note over API: POST /api/v1/workspaces/:id/sessions/:id/runs
    API->>QW: push(input_id)
    QW->>RE: execute(run_id)
    Note over RE: Compiles Workspace Plan
    RE->>TS: spawnChildProcess(ts-runner.mjs)
    TS->>HH: runHarnessHostCli(command)
    HH-->>TS: stream(RunnerEvent)
    TS-->>RE: stream(RunnerEvent)
    RE-->>API: WebSocket/SSE Stream
```
Sources: [runtime/api-server/src/app.ts:187-191](), [runtime/api-server/src/runner-worker.ts:188-191](), [runtime/harness-host/src/index.ts:68-97]()

---
**Sources:**
- [runtime/api-server/src/app.ts:10-211]()
- [runtime/api-server/src/index.ts:52-105]()
- [runtime/api-server/src/runner-worker.ts:188-191]()
- [runtime/state-store/src/store.ts:1-125]()
- [runtime/harness-host/src/index.ts:68-97]()
- [runtime/harness-host/package.json:23-28]()

---

# Page: Runtime API Server

# Runtime API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/implementation_notes/fix-claim-input-lease-expire-implementation-notes.html](docs/implementation_notes/fix-claim-input-lease-expire-implementation-notes.html)
- [runtime/api-server/src/app.test.ts](runtime/api-server/src/app.test.ts)
- [runtime/api-server/src/app.ts](runtime/api-server/src/app.ts)
- [runtime/api-server/src/cron-worker.test.ts](runtime/api-server/src/cron-worker.test.ts)
- [runtime/api-server/src/cron-worker.ts](runtime/api-server/src/cron-worker.ts)
- [runtime/api-server/src/queue-worker.test.ts](runtime/api-server/src/queue-worker.test.ts)
- [runtime/api-server/src/queue-worker.ts](runtime/api-server/src/queue-worker.ts)
- [runtime/api-server/src/runner-worker.test.ts](runtime/api-server/src/runner-worker.test.ts)
- [runtime/api-server/src/runner-worker.ts](runtime/api-server/src/runner-worker.ts)
- [runtime/api-server/src/runtime-config.test.ts](runtime/api-server/src/runtime-config.test.ts)
- [runtime/api-server/src/runtime-config.ts](runtime/api-server/src/runtime-config.ts)
- [runtime/state-store/src/store.test.ts](runtime/state-store/src/store.test.ts)
- [runtime/state-store/src/store.ts](runtime/state-store/src/store.ts)

</details>



The Runtime API Server is a Fastify-based HTTP service that serves as the central orchestration layer for holaOS. It manages workspace lifecycles, agent execution queues, background workers (Cron, Evolve, Queue), and provides the API surface used by the Desktop Application and the Agent Harness.

## Server Architecture & Lifecycle

The server is defined in `runtime/api-server/src/app.ts`. It can run in several modes, primarily as an embedded server within the Electron Desktop app or as a standalone process for remote deployments.

### Launch Modes and Ports
- **Initialization**: The `buildRuntimeApiServer` function [runtime/api-server/src/app.ts:212-248]() configures the server with required services including the `RuntimeStateStore`, `QueueWorker`, and `AppLifecycleExecutor`.
- **Health Checks**: A `/healthz` endpoint [runtime/api-server/src/app.ts:2214-2228]() is used to verify server readiness.
- **Body Limits**: The server defaults to a 10MB body limit [runtime/api-server/src/app.ts:206]().

### Key Service Providers
The server injects several specialized services to handle domain-specific logic:
- **`RuntimeStateStore`**: The SQLite-backed persistence layer [runtime/state-store/src/store.ts:1-344]().
- **`FilesystemMemoryService`**: Manages the markdown-based memory tree on disk [runtime/api-server/src/app.ts:101-104]().
- **`RuntimeAppLifecycleExecutor`**: Handles starting and stopping workspace applications (Docker Compose or Subprocesses) [runtime/api-server/src/app.ts:97-98]().
- **`FileRuntimeConfigService`**: Manages model configuration and product auth tokens [runtime/api-server/src/app.ts:110-113]().

### Code Entity Mapping: Server Startup
The following diagram shows how the natural language concept of "Server Startup" maps to specific code entities.

**Title: Runtime API Server Initialization**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Start Server"]
        B["Setup Persistence"]
        C["Init Workers"]
    end

    subgraph "Code Entity Space"
        A1["buildRuntimeApiServer()"]
        B1["RuntimeStateStore"]
        C1["RuntimeQueueWorker"]
        C2["RuntimeCronWorker"]
        C3["RuntimeEvolveWorker"]
        
        A1 --> B1
        A1 --> C1
        A1 --> C2
        A1 --> C3
    end

    A -- "implements" --> A1
    B -- "uses" --> B1
    C -- "spawns" --> C1
```
Sources: [runtime/api-server/src/app.ts:212-248](), [runtime/api-server/src/queue-worker.ts:112-157]()

---

## Endpoint Families

The API is organized into several functional families:

| Family | Purpose | Key Implementation |
| :--- | :--- | :--- |
| **Workspaces** | CRUD for workspaces, template application, and configuration. | `app.ts` (GET `/workspaces`) |
| **Sessions/Runs** | Managing agent chat sessions and enqueuing new inputs. | `app.ts` (POST `/workspaces/:id/sessions`) |
| **App Lifecycle** | Starting/Stopping MCP servers and web apps defined in `workspace.yaml`. | `workspace-apps.ts` |
| **Memory** | Searching and updating the long-term markdown memory. | `memory.ts`, `user-memory-proposals.ts` |
| **Integrations** | Managing OAuth connections and Composio tools. | `integrations.ts`, `oauth-service.ts` |

Sources: [runtime/api-server/src/app.ts:182-186](), [runtime/api-server/src/app.ts:250-500]()

---

## Background Workers

The API server manages several long-running workers that process asynchronous tasks.

### 1. Queue Worker (`RuntimeQueueWorker`)
The primary driver of agent execution. It polls the `agent_session_inputs` table for `QUEUED` items [runtime/api-server/src/queue-worker.ts:112-132]().
- **Lease Model**: Uses `claimInputs()` to prevent multiple workers from picking up the same session simultaneously [runtime/api-server/src/queue-worker.ts:213-245]().
- **Concurrency**: Configurable via `HB_QUEUE_WORKER_CONCURRENCY`, defaulting to 5 [runtime/api-server/src/queue-worker.ts:61-68]().
- **Execution**: Delegates the actual run to `processClaimedInput` [runtime/api-server/src/queue-worker.ts:141-151]().

### 2. Cron Worker (`RuntimeCronWorker`)
Handles scheduled tasks defined in the workspace.
- **Logic**: Determines the next run time using `CronExpressionParser` and enqueues tasks when due [runtime/api-server/src/cron-worker.ts:4-14]().
- **Delivery**: Supports `session_run` (starting a subagent) or `notification` (UI toast) [runtime/api-server/src/cron-worker.ts:136-146]().

### 3. Evolve Worker (`RuntimeEvolveWorker`)
The "proactive" engine of holaOS. It analyzes recent turns to propose:
- **Skill Candidates**: New tools the agent could benefit from [runtime/api-server/src/app.ts:49-50]().
- **Memory Promotions**: Moving session context into durable long-term memory [runtime/api-server/src/app.ts:51-51]().

### 4. Runner Worker Pipeline
When a user sends a message, it is processed by the `NativeRunnerExecutor`.

1.  **Request Encoding**: Encodes the run request into a base64 string [runtime/api-server/src/runner-worker.ts:47-49]().
2.  **Environment Preparation**: Bundled Node.js and Python runtimes are added to the `PATH` [runtime/api-server/src/runner-worker.ts:73-101]().
3.  **Harness Invocation**: Spawns the Agent Harness process using a command template [runtime/api-server/src/runner-worker.ts:1-12]().

**Title: Agent Execution Data Flow**
```mermaid
sequenceDiagram
    participant API as "Fastify App"
    participant DB as "RuntimeStateStore"
    participant QW as "RuntimeQueueWorker"
    participant RW as "NativeRunnerExecutor"
    participant H as "Agent Harness"

    API->>DB: enqueueInput()
    QW->>DB: claimInputs()
    QW->>RW: run(payload)
    RW->>H: spawnShellCommand()
    H-->>RW: stdout (JSON Events)
    RW->>DB: updateInput(status: "DONE")
```
Sources: [runtime/api-server/src/queue-worker.ts:112-157](), [runtime/api-server/src/runner-worker.ts:11-12]()

---

## Configuration Management

The `FileRuntimeConfigService` handles the resolution of model providers and authentication tokens.

- **Storage**: Persists settings to `state/runtime-config.json` [runtime/api-server/src/runtime-config.ts:81-87]().
- **Model Proxy**: Defaults to `holaboss_model_proxy` for managed model access [runtime/api-server/src/runtime-config.ts:26-27]().
- **Desktop Browser**: Manages configuration for the `DesktopBrowserToolService`, including allowed domains and auth tokens [runtime/api-server/src/runtime-config.ts:14-20]().

Sources: [runtime/api-server/src/runtime-config.ts:30-49](), [runtime/api-server/src/app.ts:110-113]()

---

# Page: State Store

# State Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/api-server/src/app.test.ts](runtime/api-server/src/app.test.ts)
- [runtime/api-server/src/app.ts](runtime/api-server/src/app.ts)
- [runtime/api-server/src/turn-memory-writeback.test.ts](runtime/api-server/src/turn-memory-writeback.test.ts)
- [runtime/api-server/src/turn-memory-writeback.ts](runtime/api-server/src/turn-memory-writeback.ts)
- [runtime/state-store/src/cli.test.ts](runtime/state-store/src/cli.test.ts)
- [runtime/state-store/src/cli.ts](runtime/state-store/src/cli.ts)
- [runtime/state-store/src/debug-cli.test.ts](runtime/state-store/src/debug-cli.test.ts)
- [runtime/state-store/src/debug-cli.ts](runtime/state-store/src/debug-cli.ts)
- [runtime/state-store/src/index.ts](runtime/state-store/src/index.ts)
- [runtime/state-store/src/store.test.ts](runtime/state-store/src/store.test.ts)
- [runtime/state-store/src/store.ts](runtime/state-store/src/store.ts)

</details>



The **State Store** (`@holaboss/runtime-state-store`) is the persistence layer for the holaOS runtime. It manages a multi-layered SQLite architecture that tracks the lifecycle of workspaces, agent sessions, execution history, memory entries, and background jobs [runtime/state-store/src/store.ts:1-63]().

## RuntimeStateStore

The core of the package is the `RuntimeStateStore` class, which provides a type-safe interface for database operations [runtime/state-store/src/store.ts:11-12](). It utilizes `better-sqlite3` for synchronous database access and `sqlite-vec` for vector-based similarity searches required by the memory system [runtime/state-store/src/store.ts:1-7]().

### Database Resolution & Hierarchy
holaOS uses a split-database strategy to separate global host state from isolated workspace state [runtime/state-store/src/store.ts:15-22]().

| Database File | Environment Variable | Purpose |
| :--- | :--- | :--- |
| `host-state.db` | `HOLABOSS_HOST_STATE_DB_PATH` | Global registry of workspaces and local host configuration [runtime/state-store/src/store.ts:15-18](). |
| `control-plane.db` | `HOLABOSS_CONTROL_PLANE_DB_PATH` | Shared metadata: User profiles, App Catalog, and global Integration connections [runtime/state-store/src/store.ts:17](). |
| `runtime.db` | `HOLABOSS_RUNTIME_DB_PATH` | **Workspace-scoped**: Located inside `.holaboss/state/` within each workspace. Contains sessions, history, and local memory [runtime/state-store/src/store.ts:19-22](). |

### Workspace Identity
Workspaces are tracked via a local identity file `.holaboss/state/workspace_id` [runtime/state-store/src/store.ts:23](). This allows the `RuntimeStateStore` to verify that a database entry correctly points to the intended directory, preventing data corruption if folders are moved [runtime/state-store/src/store.ts:109-131]().

Sources: [runtime/state-store/src/store.ts:1-36](), [runtime/state-store/src/store.test.ts:31-66](), [runtime/state-store/src/store.test.ts:112-182]()

## Record Families

The store manages several distinct families of records, categorized by their role in the environment.

### Workspace & Session Management
- **`WorkspaceRecord`**: Metadata including onboarding status, icon, and the active agent harness [runtime/state-store/src/store.ts:133-158]().
- **`AgentSessionRecord`**: Represents a specific conversation or task thread [runtime/state-store/src/store.ts:160-171]().
- **`SessionRuntimeStateRecord`**: Real-time status of a session (e.g., `IDLE`, `BUSY`), including heartbeats and worker leases [runtime/state-store/src/index.ts:84]().

### Execution & Queueing
- **`SessionInputRecord`**: A queue of pending instructions. Supports priority and idempotency [runtime/state-store/src/index.ts:82]().
- **`PostRunJobRecord`**: Background tasks (e.g., `SESSION_CHECKPOINT`) triggered after a turn completes [runtime/state-store/src/index.ts:79]().
- **`TurnResultRecord`**: The outcome of a single execution turn, including tool calls and usage [runtime/state-store/src/index.ts:88]().
- **`OutputEventRecord`**: Incremental streaming events (e.g., text deltas) [runtime/state-store/src/index.ts:57]().

### Proactive & Memory Records
- **`TaskProposalRecord`**: Suggested actions generated by the agent for user approval [runtime/state-store/src/index.ts:89]().
- **`MemoryEntryRecord`**: Durable knowledge fragments categorized by `scope` (session, workspace, user) [runtime/state-store/src/index.ts:24]().
- **`MemoryUpdateProposalRecord`**: Proposed changes to the agent's long-term memory [runtime/state-store/src/index.ts:52]().
- **`CronjobRecord`**: Scheduled tasks within a workspace [runtime/state-store/src/index.ts:18]().

Sources: [runtime/state-store/src/store.ts:133-213](), [runtime/state-store/src/index.ts:1-92]()

## Execution State Flow

The following diagram maps how the `RuntimeStateStore` entities facilitate the transition from user input to result.

**Execution State Flow**
```mermaid
graph TD
    subgraph "State Store (runtime.db)"
        Input["SessionInputRecord"]
        State["SessionRuntimeStateRecord"]
        Turn["TurnResultRecord"]
        Output["OutputEventRecord"]
    end

    subgraph "Code Entity Space"
        API["runtime/api-server/src/app.ts"]
        Worker["RuntimeQueueWorker"]
        Runner["NativeRunnerExecutor"]
    end

    API -- "store.createSessionInput()" --> Input
    Worker -- "store.claimNextInput()" --> Input
    Runner -- "store.updateSessionRuntimeState('BUSY')" --> State
    Runner -- "store.appendOutputEvent()" --> Output
    Runner -- "store.createTurnResult()" --> Turn
    Runner -- "store.updateSessionRuntimeState('IDLE')" --> State
```
Sources: [runtime/api-server/src/app.ts:44-46](), [runtime/api-server/src/app.ts:188-191](), [runtime/state-store/src/cli.ts:183-210]()

## Debug CLI

The `holaboss-runtime` CLI tool provides a human-friendly interface for inspecting the state of a running system without querying the API [runtime/state-store/src/debug-cli.ts:2-13]().

### Commands
- `migrations`: Shows current `user_version` and pending schema updates [runtime/state-store/src/debug-cli.ts:99-115]().
- `tables`: Lists all tables and their row counts [runtime/state-store/src/debug-cli.ts:117-149]().
- `dump <table>`: Prints rows as JSON with optional `--limit` and `--where` filters [runtime/state-store/src/debug-cli.ts:151-183]().
- `jobs`: Aggregates counts of pending queue, cron, and post-run jobs [runtime/state-store/src/debug-cli.ts:222-250]().

**CLI Mapping Architecture**
```mermaid
graph LR
    subgraph "Terminal"
        CMD["holaboss-runtime dump workspaces"]
    end

    subgraph "debug-cli.ts"
        PA["parseArgs()"]
        EX["commands.dump()"]
    end

    subgraph "State Store"
        RSS["RuntimeStateStore"]
        DB[("runtime.db / host-state.db")]
    end

    CMD --> PA
    PA --> EX
    EX --> RSS
    RSS --> DB
```
Sources: [runtime/state-store/src/debug-cli.ts:37-69](), [runtime/state-store/src/debug-cli.ts:151-183](), [runtime/state-store/src/debug-cli.test.ts:18-32]()

## Memory & Continuity Integration

The state store is the primary sink for the `turn-memory-writeback` process. After an agent turn, the system extracts durable memory candidates and persists them back to the store [runtime/api-server/src/turn-memory-writeback.ts:34-52]().

- **Interaction Memory**: Turn results are processed into "Interaction Leaves" and "Interaction Entities" to maintain conversational continuity [runtime/api-server/src/turn-memory-writeback.ts:15-19]().
- **Rebuild Pipeline**: The `queueInteractionEntityRebuild` function ensures that semantic summaries and embeddings are updated asynchronously after memory writes [runtime/api-server/src/turn-memory-writeback.ts:148-180]().
- **Vector Indexing**: Uses `sqlite-vec` to manage `MemoryEmbeddingIndexRecord` entries, enabling the `RuntimeStateStore` to perform similarity searches across workspace and user scopes [runtime/state-store/src/index.ts:25-29]().

Sources: [runtime/api-server/src/turn-memory-writeback.ts:1-52](), [runtime/api-server/src/turn-memory-writeback.ts:148-202](), [runtime/state-store/src/store.ts:7-13]()

---

# Page: Agent Execution & Run Compilation

# Agent Execution & Run Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/api-server/src/agent-runtime-config.test.ts](runtime/api-server/src/agent-runtime-config.test.ts)
- [runtime/api-server/src/agent-runtime-config.ts](runtime/api-server/src/agent-runtime-config.ts)
- [runtime/api-server/src/claimed-input-executor.test.ts](runtime/api-server/src/claimed-input-executor.test.ts)
- [runtime/api-server/src/claimed-input-executor.ts](runtime/api-server/src/claimed-input-executor.ts)
- [runtime/api-server/src/harness-conformance.test.ts](runtime/api-server/src/harness-conformance.test.ts)
- [runtime/api-server/src/harness-registry.test.ts](runtime/api-server/src/harness-registry.test.ts)
- [runtime/api-server/src/harness-registry.ts](runtime/api-server/src/harness-registry.ts)
- [runtime/api-server/src/ts-runner-contracts.ts](runtime/api-server/src/ts-runner-contracts.ts)
- [runtime/api-server/src/ts-runner.test.ts](runtime/api-server/src/ts-runner.test.ts)
- [runtime/api-server/src/ts-runner.ts](runtime/api-server/src/ts-runner.ts)
- [runtime/harness-host/src/contracts.test.ts](runtime/harness-host/src/contracts.test.ts)
- [runtime/harness-host/src/contracts.ts](runtime/harness-host/src/contracts.ts)
- [runtime/harnesses/src/desktop-browser-tools.ts](runtime/harnesses/src/desktop-browser-tools.ts)
- [runtime/harnesses/src/pi.test.ts](runtime/harnesses/src/pi.test.ts)
- [runtime/harnesses/src/pi.ts](runtime/harnesses/src/pi.ts)

</details>



The Agent Execution and Run Compilation layer is responsible for transforming high-level user instructions and workspace configurations into a concrete, executable plan for an AI agent. This process spans from the initial "Turn" request in the API server to the final event stream emitted by a specialized harness host.

## Turn Lifecycle & Execution Flow

The lifecycle of an agent execution (a "Turn") is managed by `ts-runner.ts` [runtime/api-server/src/ts-runner.ts:1-1](). It coordinates the transition from a natural language request to a structured execution context.

### 1. Plan Compilation
When a request enters `runTsRunnerCli` [runtime/api-server/src/ts-runner.ts:220-220](), the system first compiles a `CompiledWorkspaceRuntimePlan` using `compileWorkspaceRuntimePlanFromWorkspace` [runtime/api-server/src/ts-runner.ts:26-26](). This plan identifies which agent is active, its base prompt, and the required tool allowlist.

### 2. Context & Memory Projection
The runner assembles several layers of context to provide the agent with continuity:
*   **Recalled Memory:** Loaded via `buildRecalledWorkspaceMemoryContext` [runtime/api-server/src/ts-runner.ts:85-85]() and injected into the bootstrap state.
*   **Operator Surface:** Captures the state of the desktop (e.g., active browser tabs) via `AgentOperatorSurfaceContext` [runtime/api-server/src/ts-runner.ts:37-37]().
*   **User Proposals:** Pending memory updates are injected via `pendingUserMemoryContextFromProposals` [runtime/api-server/src/ts-runner.ts:87-87]().
*   **Scratchpad:** Local session notes are retrieved via `readSessionScratchpad` [runtime/api-server/src/ts-runner.ts:86-86]().

### 3. Runtime Configuration Projection
The `projectAgentRuntimeConfig` function [runtime/api-server/src/agent-runtime-config.ts:9-28]() transforms the raw workspace plan and gathered context into a final configuration. This includes:
*   **Prompt Layering:** Composing system prompts from multiple sections (e.g., `runtime_core`, `session_policy`, `workspace_policy`) using `composeAgentPrompt` [runtime/api-server/src/agent-runtime-config.ts:10-10]().
*   **Capability Manifest:** A structured declaration of what the agent can do in the current context, built via `buildAgentCapabilityManifest` [runtime/api-server/src/agent-runtime-config.ts:5-5]().
*   **Model Client Resolution:** Determining the specific provider (OpenAI, Anthropic, etc.) and credentials required via `resolveRuntimeModelClient` [runtime/api-server/src/agent-runtime-config.ts:10-10]().

### 4. Harness Dispatch
The runtime selects a harness (typically `pi`) via `harness-registry.ts` [runtime/api-server/src/harness-registry.ts:132-132](). The registry coordinates the staging of skills, commands, and MCP tools before spawning the `harness-host` process via `executeRunnerRequest` [runtime/api-server/src/claimed-input-executor.ts:21-21]().

### Execution Data Flow

The following diagram bridges the Natural Language space (User Instruction) to the Code Entity space (Runner and Harness Host).

Title: Agent Execution Data Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        UserRequest["User Instruction & Attachments"]
    end

    subgraph "ApiServerSpace"["Code Entity Space: runtime/api-server"]
        TS["ts-runner.ts: runTsRunnerCli"]
        Plan["runner-prep.ts: compileWorkspaceRuntimePlan"]
        Config["agent-runtime-config.ts: projectAgentRuntimeConfig"]
        Registry["harness-registry.ts: resolveRuntimeHarnessPlugin"]
    end

    subgraph "HarnessHostSpace"["Code Entity Space: runtime/harness-host"]
        HHost["index.ts: Harness Host CLI"]
        PiH["pi.ts: piHarnessDefinition"]
        Tools["desktop-browser-tools.ts: DESKTOP_BROWSER_TOOL_IDS"]
    end

    UserRequest --> TS
    TS --> Plan
    Plan --> Config
    Config --> Registry
    Registry --> HHost
    HHost --> PiH
    PiH --> Tools
    PiH -- "RunnerOutputEvent" --> TS
```
**Sources:** [runtime/api-server/src/ts-runner.ts:220-230](), [runtime/api-server/src/agent-runtime-config.ts:37-89](), [runtime/harnesses/src/pi.ts:10-11](), [runtime/api-server/src/claimed-input-executor.ts:18-23]()

---

## Agent Runtime Configuration

The `AgentRuntimeConfig` is the bridge between the Workspace's static configuration and the LLM's dynamic execution context.

### Prompt Layering & Precedence
Prompts are composed of layers with specific priorities defined in `agent-runtime-config.test.ts` [runtime/api-server/src/agent-runtime-config.test.ts:145-154]().

| Layer ID | Source / Purpose | Priority |
| :--- | :--- | :--- |
| `runtime_core` | Core holaOS system instructions | High |
| `execution_policy` | Doctrine on verification and mutation | High |
| `session_policy` | Instructions specific to session kind (e.g. Subagent) | Medium |
| `capability_policy` | Documentation for available tools | Medium |
| `workspace_policy` | Instructions from workspace config | Medium |

**Sources:** [runtime/api-server/src/agent-runtime-config.test.ts:145-154](), [runtime/api-server/src/agent-runtime-config.ts:91-115]()

### Model Client Configuration
The runtime resolves model references to specific API configurations via `resolveRuntimeModelClient` [runtime/api-server/src/agent-runtime-config.ts:141-153](). It supports several provider kinds:
*   `holaboss_proxy`: Managed proxy for centralized access.
*   `openai_compatible`: Direct access to OpenAI, Groq, etc.
*   `anthropic_native`: Direct access to Anthropic SDK.

**Sources:** [runtime/api-server/src/agent-runtime-config.ts:163-170]()

---

## Harness Host & Event Contracts

The `harness-host` is a standalone process that executes the agent's logic. It communicates with the runtime via a standardized JSON event stream.

### The Pi Harness
The primary harness, `pi`, uses the `@mariozechner/pi-coding-agent` library [runtime/api-server/src/claimed-input-executor.ts:109-111](). It is responsible for:
1.  **Skill Loading:** Resolving workspace skills via `resolveWorkspaceSkills` [runtime/api-server/src/ts-runner.ts:70-70]().
2.  **Tool Injection:** Merging browser tools and MCP tools into the agent's environment via `buildHarnessHostRequest` [runtime/harnesses/src/pi.ts:32-32]().
3.  **Session Management:** Managing context window limits and persistence via `persistWorkspaceHarnessSessionId` [runtime/api-server/src/ts-runner.ts:29-31]().

### Event Stream Contract
The host emits `RunnerOutputEvent` objects [runtime/harness-host/src/contracts.ts:23-30]().

| Event Type | Description |
| :--- | :--- |
| `thinking_delta` | Incremental tokens from the model's reasoning process [runtime/harness-host/src/contracts.ts:11-11](). |
| `output_delta` | Incremental tokens for the final response [runtime/harness-host/src/contracts.ts:12-12](). |
| `tool_call` | Notification of tool invocation [runtime/harness-host/src/contracts.ts:13-13](). |
| `run_completed` | Terminal event indicating success [runtime/harness-host/src/contracts.ts:18-18](). |
| `run_failed` | Terminal event indicating an error [runtime/harness-host/src/contracts.ts:19-19](). |

**Sources:** [runtime/harness-host/src/contracts.ts:7-19](), [runtime/api-server/src/claimed-input-executor.ts:88-88]()

### Mapping Natural Language to Code Entities

This diagram illustrates how a user's instruction is parsed and mapped to internal tool definitions and execution handlers.

Title: Instruction to Tool Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        SlashCmd["/skill (Slash Command)"]
        UserText["'Draft a summary'"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        P_Prompt["agent-runtime-config.ts: projectAgentRuntimeConfig"]
        S_Resolve["workspace-skills.ts: resolveWorkspaceSkills"]
        T_Registry["harness-registry.ts: requireRuntimeHarnessPlugin"]
        T_Pi["pi.ts: buildHarnessHostRequest"]
    end

    SlashCmd --> P_Prompt
    P_Prompt --> S_Resolve
    S_Resolve --> T_Registry
    T_Registry --> T_Pi
    UserText --> P_Prompt
```
**Sources:** [runtime/api-server/src/ts-runner.ts:69-71](), [runtime/api-server/src/agent-runtime-config.ts:37-89](), [runtime/harnesses/src/pi.ts:32-76]()

---

## MCP & App Staging

Before an agent runs, the runtime must ensure all requested tools are available.

1.  **MCP Sidecars:** If a workspace defines local MCP servers, `ts-runner.ts` triggers `startWorkspaceMcpSidecar` [runtime/api-server/src/ts-runner.ts:81-83]().
2.  **App Lifecycle:** Apps providing tools must be running. `RuntimeAppLifecycleExecutor` [runtime/api-server/src/ts-runner.ts:12-14]() manages their state.
3.  **Tool Map:** A final map of `tool_id` to `server_id` is passed to the harness, allowing it to route tool calls correctly via `mcpServerIdMap` [runtime/api-server/src/ts-runner.ts:20-20]().

**Sources:** [runtime/api-server/src/ts-runner.ts:11-26](), [runtime/api-server/src/runner-prep.ts:20-26]()

---

# Page: Memory, Continuity & Evolve

# Memory, Continuity & Evolve

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/api-server/src/backend-agent-runs-contract.ts](runtime/api-server/src/backend-agent-runs-contract.ts)
- [runtime/api-server/src/bridge-worker.test.ts](runtime/api-server/src/bridge-worker.test.ts)
- [runtime/api-server/src/bridge-worker.ts](runtime/api-server/src/bridge-worker.ts)
- [runtime/api-server/src/evolve-skill-review.ts](runtime/api-server/src/evolve-skill-review.ts)
- [runtime/api-server/src/evolve.test.ts](runtime/api-server/src/evolve.test.ts)
- [runtime/api-server/src/evolve.ts](runtime/api-server/src/evolve.ts)
- [runtime/api-server/src/image-generation.ts](runtime/api-server/src/image-generation.ts)
- [runtime/api-server/src/integration-context-fetch.test.ts](runtime/api-server/src/integration-context-fetch.test.ts)
- [runtime/api-server/src/integration-context-fetch.ts](runtime/api-server/src/integration-context-fetch.ts)
- [runtime/api-server/src/integration-memory.test.ts](runtime/api-server/src/integration-memory.test.ts)
- [runtime/api-server/src/integration-memory.ts](runtime/api-server/src/integration-memory.ts)
- [runtime/api-server/src/interaction-memory.test.ts](runtime/api-server/src/interaction-memory.test.ts)
- [runtime/api-server/src/interaction-memory.ts](runtime/api-server/src/interaction-memory.ts)
- [runtime/api-server/src/memory-model-client.test.ts](runtime/api-server/src/memory-model-client.test.ts)
- [runtime/api-server/src/memory-model-client.ts](runtime/api-server/src/memory-model-client.ts)
- [runtime/api-server/src/memory-recall.ts](runtime/api-server/src/memory-recall.ts)
- [runtime/api-server/src/memory.test.ts](runtime/api-server/src/memory.test.ts)
- [runtime/api-server/src/memory.ts](runtime/api-server/src/memory.ts)
- [runtime/api-server/src/runtime-ai-monitoring.test.ts](runtime/api-server/src/runtime-ai-monitoring.test.ts)
- [runtime/api-server/src/runtime-ai-monitoring.ts](runtime/api-server/src/runtime-ai-monitoring.ts)
- [runtime/api-server/src/turn-memory-writeback.test.ts](runtime/api-server/src/turn-memory-writeback.test.ts)
- [runtime/api-server/src/turn-memory-writeback.ts](runtime/api-server/src/turn-memory-writeback.ts)
- [runtime/api-server/src/workspace-memory.test.ts](runtime/api-server/src/workspace-memory.test.ts)
- [runtime/harness-host/src/harness-ai-monitoring.ts](runtime/harness-host/src/harness-ai-monitoring.ts)
- [runtime/state-store/src/index.ts](runtime/state-store/src/index.ts)

</details>



This page documents the holaOS memory architecture, which separates immediate session continuity from long-term knowledge evolution. The system employs a multi-layered model to ensure that agents remain contextually aware across turns while systematically promoting transient observations into durable workspace knowledge.

## Four-Layer Memory Model

The holaOS memory system is structured into four distinct layers, moving from highly volatile runtime state to stable, human-verified knowledge.

| Layer | Storage Location | Persistence Lifecycle | Purpose |
|:---|:---|:---|:---|
| **Session Continuity** | `runtime.db` | Immediate (Post-Turn) | Stores `TurnResultRecord`, `SessionMessageRecord`, and `SessionInputRecord` to maintain the immediate conversation thread. |
| **Interaction Memory** | `InteractionLeafRecord` | Immediate (Post-Turn) | Granular "leaves" of interaction history associated with specific entities (projects, workflows, people). |
| **Integration Memory** | `IntegrationLeafRecord` | Periodic / Manual | Snapshots of external state (Gmail threads, GitHub issues) projected into a semantic tree. |
| **Durable Recalled Memory** | `workspace/<id>/.holaboss/memory/` | Queued (Evolve Worker) | Verified facts and procedures indexed via `MEMORY.md` and vector embeddings. |

Sources: `[runtime/state-store/src/index.ts:24-91]()`, `[runtime/api-server/src/turn-memory-writeback.ts:34-52]()`, `[runtime/api-server/src/interaction-memory.ts:251-264]()`

## Immediate Continuity & Interaction Memory

Immediately after a turn completes, the runtime executes a writeback process via `writeTurnDurableMemory`. This ensures the next turn has access to a "Compaction Boundary"—a snapshot of the agent's state that prevents context window overflow while preserving essential progress.

### Interaction Memory Tree
The system organizes interaction history into a hierarchical tree structure defined in `interaction-memory.ts`.
1. **Interaction Leaves**: Every significant interaction is persisted as an `InteractionLeafRecord`. These are "atomic" memory units containing a title, summary, and content `[runtime/api-server/src/interaction-memory.ts:251-264]()`.
2. **Entity Assignment**: The `persistInteractionCandidate` function matches new memories to existing `InteractionEntityRecord` types (e.g., `project`, `workflow`, `person`) or creates new ones if confidence exceeds `ENTITY_CREATE_CONFIDENCE_THRESHOLD` (0.68) `[runtime/api-server/src/interaction-memory.ts:31-32]()`, `[runtime/api-server/src/interaction-memory.ts:266-271]()`.
3. **Semantic Rebuild**: To optimize retrieval, the system periodically calls `rebuildInteractionEntityTree`. This uses an LLM to generate high-level summaries of branches in the interaction tree, which are then embedded for vector search `[runtime/api-server/src/interaction-memory.ts:117-140]()`, `[runtime/api-server/src/turn-memory-writeback.ts:204-231]()`.

**Diagram: Post-Turn Interaction Writeback**
```mermaid
graph TD
    subgraph "Code Entity Space: runtime/api-server/src/"
        TMW["turn-memory-writeback.ts:writeTurnDurableMemory"]
        IM["interaction-memory.ts:persistInteractionCandidate"]
        RS["rebuildInteractionEntityTree"]
    end

    subgraph "State Store: runtime.db"
        TR["TurnResultRecord"]
        IL["InteractionLeafRecord"]
        IE["InteractionEntityRecord"]
        SN["SemanticMemoryNodeRecord"]
    end

    TR --> TMW
    TMW -- "candidate" --> IM
    IM -- "upsert" --> IL
    IM -- "match/create" --> IE
    IE --> RS
    IL --> RS
    RS -- "summarize & embed" --> SN
```
Sources: `[runtime/api-server/src/turn-memory-writeback.ts:155-202]()`, `[runtime/api-server/src/interaction-memory.ts:266-271]()`, `[runtime/api-server/src/interaction-memory.ts:117-140]()`

## Integration Memory

Integration memory captures state from external tools (e.g., Gmail, GitHub, Slack) and projects them into the same semantic tree structure used for interactions.

### Context Fetching
The `fetchIntegrationContextForConnection` function orchestrates the ingestion of external data `[runtime/api-server/src/integration-context-fetch.ts:60-91]()`.
* **Tool Execution**: It uses the `ComposioApiClient` to run actions like `GMAIL_LIST_THREADS` or `GITHUB_LIST_REPOSITORY_ISSUES` `[runtime/api-server/src/integration-context-fetch.test.ts:64-158]()`.
* **Leaf Persistence**: Fetched items are converted into `IntegrationLeafCandidate` objects and persisted via `persistIntegrationCandidate` in `integration-memory.ts` `[runtime/api-server/src/integration-memory.ts:167-188]()`.
* **Tree Rebuilding**: Similar to interactions, `rebuildIntegrationTree` creates a navigable hierarchy of the external data, making it searchable by the agent `[runtime/api-server/src/integration-memory.ts:123-148]()`.

Sources: `[runtime/api-server/src/integration-context-fetch.ts:16-50]()`, `[runtime/api-server/src/integration-memory.ts:167-188]()`

## The Evolve Worker

The `Evolve` phase is a decoupled, asynchronous process that handles "heavy" memory tasks and skill promotion.

### Memory Update Proposals
The system uses `MemoryUpdateProposalRecord` to manage changes to durable knowledge.
* **Extraction**: `extractDurableMemoryCandidatesFromModel` identifies potential facts or procedures from turn history `[runtime/api-server/src/turn-memory-writeback.ts:25-30]()`.
* **Governance**: `governanceRuleForMemoryType` determines if a memory candidate requires manual operator approval before being written to the filesystem `[runtime/api-server/src/turn-memory-writeback.ts:20-21]()`.

### Skill Candidates & Promotion
The system identifies reusable workflows as `EvolveSkillCandidateRecord`.
* **Skill Review**: The system analyzes turn sequences to find repeatable patterns `[runtime/api-server/src/evolve-skill-review.ts:23-29]()`.
* **Proposal**: A `TaskProposalRecord` is generated with `proposalSource = "evolve"`. Upon human approval in the Desktop UI, these are promoted to live skills in the workspace `[runtime/state-store/src/store.ts:89-90]()`.

Sources: `[runtime/api-server/src/turn-memory-writeback.ts:25-30]()`, `[runtime/api-server/src/evolve.ts:143-166]()`

## Memory Recall & Embedding Index

holaOS uses a model-mediated recall system to select relevant context before a turn starts.

### Retrieval Pipeline
The `retrieveWorkspaceMemory` and `retrieveInteractionMemory` functions provide a unified search interface `[runtime/api-server/src/workspace-memory.ts:17-18]()`, `[runtime/api-server/src/interaction-memory.ts:291-298]()`.
1. **FTS Search**: Performs a Full-Text Search on `SemanticMemorySearchDocRecord` to find keyword matches `[runtime/api-server/src/interaction-memory.ts:25-27]()`.
2. **Vector Search**: Uses `queryMemoryModelEmbedding` to generate vectors and searches `MemoryEmbeddingIndexRecord` for semantic similarity `[runtime/api-server/src/memory-model-client.ts:40-43]()`, `[runtime/state-store/src/store.ts:25]()`.
3. **Recency Bias**: Recent interaction leaves are prioritized to maintain the "flow" of current tasks `[runtime/api-server/src/interaction-memory.ts:26-27]()`.

**Diagram: Memory Recall & Retrieval**
```mermaid
graph TD
    subgraph "Agent Harness"
        TR["ts-runner.ts:compileRunPlan"]
    end

    subgraph "Recall Services"
        RWM["workspace-memory.ts:retrieveWorkspaceMemory"]
        RIM["interaction-memory.ts:retrieveInteractionMemory"]
        MMC["memory-model-client.ts:queryMemoryModelEmbedding"]
    end

    subgraph "State Store: runtime.db"
        FTS["FTS Index (SearchDocs)"]
        VEC["Vector Index (Embeddings)"]
    end

    TR -- "query" --> RWM
    TR -- "query" --> RIM
    RIM -- "input" --> MMC
    MMC -- "vector" --> VEC
    RIM -- "keywords" --> FTS
    RWM --> FTS
```
Sources: `[runtime/api-server/src/workspace-memory.ts:16-18]()`, `[runtime/api-server/src/interaction-memory.ts:272-298]()`, `[runtime/api-server/src/memory-model-client.ts:40-43]()`

## Proactive Architecture

The proactive architecture allows the system to generate "Task Proposals" based on background analysis via a remote bridge.

* **Remote Bridge**: `RuntimeRemoteBridgeWorker` polls a remote service (configured via `PROACTIVE_BRIDGE_BASE_URL`) for proactive jobs `[runtime/api-server/src/bridge-worker.ts:129-169]()`.
* **Native Execution**: Jobs like `task_proposal.create` are handled by `executeBridgeJobNatively`, which interacts with the local `RuntimeStateStore` to alert the operator `[runtime/api-server/src/bridge-worker.ts:15-19]()`.

Sources: `[runtime/api-server/src/bridge-worker.ts:129-169]()`, `[runtime/api-server/src/bridge-worker.ts:15-19]()`

---

# Page: App Lifecycle & MCP Integration

# App Lifecycle & MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/api-server/src/app-lifecycle-worker.test.ts](runtime/api-server/src/app-lifecycle-worker.test.ts)
- [runtime/api-server/src/app-lifecycle-worker.ts](runtime/api-server/src/app-lifecycle-worker.ts)
- [runtime/api-server/src/workspace-apps.ts](runtime/api-server/src/workspace-apps.ts)
- [runtime/api-server/src/workspace-mcp-host.test.ts](runtime/api-server/src/workspace-mcp-host.test.ts)
- [runtime/api-server/src/workspace-mcp-host.ts](runtime/api-server/src/workspace-mcp-host.ts)
- [runtime/api-server/src/workspace-mcp-sidecar.test.ts](runtime/api-server/src/workspace-mcp-sidecar.test.ts)
- [runtime/api-server/src/workspace-mcp-sidecar.ts](runtime/api-server/src/workspace-mcp-sidecar.ts)
- [runtime/api-server/src/workspace-runtime-plan.test.ts](runtime/api-server/src/workspace-runtime-plan.test.ts)
- [runtime/api-server/src/workspace-runtime-plan.ts](runtime/api-server/src/workspace-runtime-plan.ts)

</details>



This section documents the orchestration of workspace applications and the management of Model Context Protocol (MCP) servers within the holaOS runtime. The system handles the transition from static YAML declarations to live, healthy processes that provide tools and interfaces to agents.

## Workspace Runtime Plan Compilation

Before any application or MCP server is started, the runtime must compile the `workspace.yaml` and associated `AGENTS.md` files into a unified execution plan. This is handled by the `workspace-runtime-plan.ts` module, which acts as the "compiler" for the environment engineering layer.

### Plan Compilation Flow

1.  **YAML Loading**: The `workspace.yaml` is parsed into a `JsonRecord` using `loadWorkspaceRuntimePlanDocument` [runtime/api-server/src/workspace-runtime-plan.ts:205-224]().
2.  **Reference Resolution**: References to external prompt files (like `AGENTS.md`) are resolved via `collectWorkspaceRuntimePlanReferences` and embedded into the plan [runtime/api-server/src/workspace-runtime-plan.ts:111-111]().
3.  **Application Resolution**: App manifests (`app.runtime.yaml`) located in the `apps/` directory are validated and assigned unique ports [runtime/api-server/src/workspace-runtime-plan.ts:116-116]().
4.  **MCP Registry Assembly**: Local and remote MCP servers are validated, and a `workspace_mcp_catalog` is built for internal tools [runtime/api-server/src/workspace-runtime-plan.ts:112-114]().
5.  **Checksumming**: A `config_checksum` is generated to detect changes and trigger restarts [runtime/api-server/src/workspace-runtime-plan.ts:115-115]().

### Data Structures

| Type | Description |
| :--- | :--- |
| `CompiledWorkspaceRuntimePlan` | The final output containing all resolved agents, apps, and tools [runtime/api-server/src/workspace-runtime-plan.ts:106-118](). |
| `ResolvedApplication` | A validated application entry with allocated ports and lifecycle commands [runtime/api-server/src/workspace-runtime-plan.ts:82-104](). |
| `ResolvedMcpServerConfig` | Configuration for an MCP server, including environment variables and transport [runtime/api-server/src/workspace-runtime-plan.ts:59-67](). |

**Sources:** [runtime/api-server/src/workspace-runtime-plan.ts:1-265](), [runtime/api-server/src/workspace-apps.ts:215-230]()

---

## App Lifecycle Management

The `RuntimeAppLifecycleExecutor` is responsible for the operational state of applications [runtime/api-server/src/app-lifecycle-worker.ts:52-55](). It manages starting, stopping, and health-checking processes using three primary strategies: **Docker Compose**, **Subprocess**, and **Shell Lifecycle**.

### Execution Strategies

1.  **Docker Compose**: If a `docker-compose.yml` is present, the runtime uses `startComposeAppTarget` [runtime/api-server/src/app-lifecycle-worker.ts:16-16](). It automatically patches the compose file via `patchComposePorts` to map internal container ports to the ports allocated by the runtime [runtime/api-server/src/app-lifecycle-worker.ts:202-220]().
2.  **Shell Lifecycle**: Used when the app manifest defines explicit `setup`, `start`, and `stop` shell commands. The `startShellLifecycleAppTarget` method handles the sequential execution of setup and start [runtime/api-server/src/app-lifecycle-worker.ts:18-18]().
3.  **Subprocess**: A fallback managed via `startSubprocessAppTarget` for simple apps where a single `start_command` is provided [runtime/api-server/src/app-lifecycle-worker.ts:17-17]().

### Lifecycle State Machine

The worker maintains in-memory maps to track state:
- `shellLifecycleProcesses`: Tracks active child processes [runtime/api-server/src/app-lifecycle-worker.ts:134-134]().
- `shellLifecyclePorts`: Tracks allocated ports for known apps [runtime/api-server/src/app-lifecycle-worker.ts:135-135]().
- `appStartOperations`: Deduplicates concurrent start requests for the same app [runtime/api-server/src/app-lifecycle-worker.ts:136-136]().

#### App Lifecycle Sequence
The following diagram illustrates the transition from a `CompiledWorkspaceRuntimePlan` to a running application.

```mermaid
sequenceDiagram
    participant W as "workspace-runtime-plan.ts"
    participant L as "RuntimeAppLifecycleExecutor"
    participant S as "RuntimeStateStore"
    participant P as "OS Process"

    W->>L: "startApp(params)"
    L->>S: "allocateAppPort(workspaceId, appId)"
    S-->>L: "{ http: 18081, mcp: 13101 }"
    L->>L: "buildAppSetupEnv()"
    Note over L: "Inject HOLABOSS_USER_ID, etc."
    L->>P: "spawnShellCommand(startCommand)"
    L->>L: "isAppHealthy(resolvedApp)"
    Note over L: "Probes HTTP/MCP targets"
    P-->>L: "200 OK"
    L-->>W: "AppLifecycleActionResult (status: 'started')"
```

**Sources:** [runtime/api-server/src/app-lifecycle-worker.ts:57-89](), [runtime/api-server/src/app-lifecycle-worker.ts:134-142](), [runtime/api-server/src/workspace-apps.ts:113-149]()

---

## MCP Sidecar & Host Management

holaOS uses a "Sidecar" pattern to manage MCP servers that are specific to a workspace (e.g., tools that interact with the local filesystem).

### Workspace MCP Sidecar
The `workspace-mcp-sidecar.ts` module manages the lifecycle of the MCP host process via `startWorkspaceMcpSidecar` [runtime/api-server/src/workspace-mcp-sidecar.ts:8-8]().

-   **Port Allocation**: Dynamically finds an available local port for the sidecar [runtime/api-server/src/workspace-mcp-sidecar.ts:21-21]().
-   **State Persistence**: Tracks the PID and URL in `workspace-mcp-sidecar-state.json` via `writeWorkspaceMcpSidecarState` [runtime/api-server/src/workspace-mcp-sidecar.ts:179-193]().
-   **Readiness**: Polls the sidecar URL using `workspaceMcpIsReady` until it returns a successful response [runtime/api-server/src/workspace-mcp-sidecar.ts:218-225]().

### Workspace MCP Host
The host process implements the MCP protocol in `workspace-mcp-host.ts`. It uses `inspectWorkspaceTools` to load the `workspace_mcp_catalog` and exposes tools via `StreamableHTTPServerTransport` [runtime/api-server/src/workspace-mcp-host.ts:95-111](), [runtime/api-server/src/workspace-mcp-host.ts:178-180]().

#### MCP Architecture Entities
This diagram maps the code entities involved in bridging the Agent's tool requests to actual code execution.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["ts-runner.ts"]
        B["workspace-mcp-sidecar.ts"]
        C["workspace-mcp-host.ts"]
        D["app-lifecycle-worker.ts"]
        E["workspace-tool-loader.ts"]
    end

    subgraph "System Logic"
        F["Agent Harness Session"]
        G["Sidecar Manager"]
        H["MCP SSE Server"]
        I["Lifecycle Executor"]
        J["Node Tool Loader"]
    end

    A -- "initiates" --> F
    F -- "requests tools" --> G
    B -- "manages" --> G
    B -- "spawns" --> C
    C -- "implements" --> H
    D -- "manages apps" --> I
    C -- "calls" --> E
    E -- "implements" --> J
```

**Sources:** [runtime/api-server/src/workspace-mcp-sidecar.ts:12-46](), [runtime/api-server/src/workspace-mcp-host.ts:159-187](), [runtime/api-server/src/workspace-tool-loader.ts:9-13]()

---

## Isolated Environment Injection

When an application or MCP server is started, the runtime injects a specific set of environment variables via `buildAppSetupEnv` [runtime/api-server/src/app-setup-env.ts:5-8]().

### Key Injected Variables

| Variable | Source / Purpose |
| :--- | :--- |
| `HOLABOSS_USER_ID` | The unique ID of the current operator [runtime/api-server/src/app-setup-env.ts:11-11](). |
| `HOLABOSS_WORKSPACE_ID` | The ID of the active workspace [runtime/api-server/src/app-setup-env.ts:12-12](). |
| `HOLABOSS_RUNTIME_API_URL` | The URL where the app can call back into the runtime [runtime/api-server/src/app-setup-env.ts:13-13](). |
| `PORT` / `HTTP_PORT` | The allocated HTTP port for the application [runtime/api-server/src/app-setup-env.ts:15-16](). |
| `MCP_PORT` | The allocated port for the app's MCP server [runtime/api-server/src/app-setup-env.ts:17-17](). |

### Orphan Cleanup
The runtime includes a safety mechanism to kill processes holding onto allocated ports. The `buildPortListenerKillCommand` in `runtime-shell.ts` generates platform-specific commands to identify and terminate these processes [runtime/api-server/src/runtime-shell.ts:11-14]().

**Sources:** [runtime/api-server/src/app-setup-env.ts:1-25](), [runtime/api-server/src/app-lifecycle-worker.ts:9-14](), [runtime/api-server/src/runtime-shell.ts:1-14]()

---

# Page: App Development

# App Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASING.md](RELEASING.md)
- [runtime/api-server/src/app-lifecycle-worker.test.ts](runtime/api-server/src/app-lifecycle-worker.test.ts)
- [runtime/api-server/src/app-lifecycle-worker.ts](runtime/api-server/src/app-lifecycle-worker.ts)
- [runtime/api-server/src/workspace-apps.ts](runtime/api-server/src/workspace-apps.ts)
- [runtime/api-server/src/workspace-runtime-plan.test.ts](runtime/api-server/src/workspace-runtime-plan.test.ts)
- [runtime/api-server/src/workspace-runtime-plan.ts](runtime/api-server/src/workspace-runtime-plan.ts)
- [sdk/app-sdk/README.md](sdk/app-sdk/README.md)
- [sdk/app-sdk/package.json](sdk/app-sdk/package.json)
- [sdk/bridge/src/index.ts](sdk/bridge/src/index.ts)
- [sdk/bridge/src/types.ts](sdk/bridge/src/types.ts)
- [sdk/bridge/src/workspace-outputs.ts](sdk/bridge/src/workspace-outputs.ts)
- [sdk/runtime-client/src/request.ts](sdk/runtime-client/src/request.ts)
- [website/docs/content/docs/build/apps/troubleshooting.mdx](website/docs/content/docs/build/apps/troubleshooting.mdx)
- [website/docs/content/docs/contribute/start-developing/from-source.mdx](website/docs/content/docs/contribute/start-developing/from-source.mdx)
- [website/docs/content/docs/getting-started/quick-start.mdx](website/docs/content/docs/getting-started/quick-start.mdx)

</details>



App development on holaOS focuses on **Environment Engineering**: creating specialized, agent-ready workspaces where AI models can interact with tools, persistent state, and custom UIs. Apps in holaOS are not just web views; they are lifecycle-managed processes that extend the agent's capabilities via the **Model Context Protocol (MCP)**.

### The App Model

An app in holaOS is defined by its directory structure and a mandatory manifest file. Apps can be "Built-in" (shipped with the OS), "Marketplace" (installed from the catalog), or "Local" (developed directly inside a workspace).

#### Core Components
*   **`app.runtime.yaml`**: The source of truth for the app's identity, lifecycle commands, health checks, and MCP tool definitions. It defines how the runtime should `setup`, `start`, and `stop` the application [runtime/api-server/src/workspace-runtime-plan.ts:97-103]().
*   **MCP Server**: A sidecar process (or integrated route) that exposes tools to the Agent Harness. The runtime manages these via `workspace-mcp-sidecar.ts` and `workspace-mcp-host.ts`.
*   **App Surface**: An embedded UI (typically a web app) rendered within the Desktop's `AppSurfacePane`.

### Development Workflow

The high-level loop for building an app involves:
1.  **Manifesting**: Defining the `app_id` and lifecycle in `app.runtime.yaml` [runtime/api-server/src/workspace-apps.ts:215-219]().
2.  **Registration**: Adding the app to the `applications` list in the `workspace.yaml` [runtime/api-server/src/workspace-runtime-plan.test.ts:143-145]().
3.  **Implementation**: Building an MCP server and/or a frontend using the Bridge and App SDKs.
4.  **Verification**: Using the Runtime API to `install-archive` or manually trigger `setup` and `start`, ensuring health probes pass [website/docs/content/docs/build/apps/troubleshooting.mdx:102-109]().

### System Architecture: App to Runtime

The following diagram illustrates how an App's code entities interact with the holaOS Runtime and Desktop layers, bridging the gap between the local filesystem and the agent's toolset.

**App Connectivity Bridge**
```mermaid
graph TD
    subgraph "AppSpace [Local Filesystem]"
        Manifest["app.runtime.yaml"]
        BridgeSDK["@holaboss/bridge"]
        AppUI["App Frontend (Web/Iframe)"]
        MCPServer["MCP Server (Process)"]
    end

    subgraph "RuntimeSpace [api-server]"
        LifecycleWorker["app-lifecycle-worker.ts"]
        PlanCompiler["workspace-runtime-plan.ts"]
        SetupEnv["app-setup-env.ts"]
        RuntimeStatus["/api/v1/runtime/status"]
    end

    subgraph "DesktopSpace"
        SurfacePane["AppSurfacePane.tsx"]
        Gallery["AppsGallery.tsx"]
    end

    Manifest -- "parsed by" --> PlanCompiler
    PlanCompiler -- "orchestrates" --> LifecycleWorker
    LifecycleWorker -- "executes in" --> SetupEnv
    SetupEnv -- "spawns" --> MCPServer
    BridgeSDK -- "calls" --> RuntimeStatus
    SurfacePane -- "renders" --> AppUI
```
Sources: [website/docs/content/docs/build/apps/troubleshooting.mdx:99-111](), [runtime/api-server/src/app-lifecycle-worker.ts:39-50](), [sdk/app-sdk/README.md:3-5]()

---

### Subsystems & SDKs

#### 1. App Manifest (`app.runtime.yaml`)
The manifest dictates how the runtime manages the app's process. It includes `lifecycle` scripts (setup/start), `healthchecks` for both the web surface and the MCP endpoint, and the `env_contract` which specifies required environment variables [runtime/api-server/src/workspace-runtime-plan.ts:82-104]().
*   **For details, see [app.runtime.yaml Manifest](#4.1)**

#### 2. Bridge SDK (`@holaboss/bridge`)
The Bridge SDK is a Node.js-compatible library used by the app's backend/MCP server. It provides helpers to:
*   **Proxy Integrations**: Call external APIs using `createIntegrationClient` without handling raw credentials.
*   **Publish Outputs**: Create durable records in the workspace via `createAppOutput` or `updateAppOutput`.
*   **Context Recovery**: Extract session and workspace IDs from incoming MCP headers using `resolveHolabossTurnContext`.
*   **For details, see [Bridge SDK (@holaboss/bridge)](#4.2)**

#### 3. App SDK (`@holaboss/app-sdk`)
The App SDK is primarily used by the app's frontend. It contains a type-safe OpenAPI client generated via **Kubb**, allowing the UI to interact with the holaOS Runtime API (e.g., reading marketplace templates or managing workspace files) [sdk/app-sdk/README.md:3-6](). It exports subpaths for `core`, `react` (TanStack Query hooks), and `zod` schemas [sdk/app-sdk/package.json:9-60]().
*   **For details, see [App SDK (@holaboss/app-sdk)](#4.3)**

#### 4. App Builder SDK & UI Libraries (Experimental)
The experimental next-generation surface for rapid app development. It provides high-level primitives like `connection`, `resource`, and `action` to auto-derive MCP servers [sdk/app-builder-sdk](). It is paired with `@holaboss/ui` for shared component primitives and `@holaboss/editor` for rich-text editing.
*   **For details, see [App Builder SDK & UI Libraries (Experimental)](#4.4)**

### Tooling & Runtime Interaction

When an app starts, the runtime reconciles the tools defined in the manifest. The `AppLifecycleExecutor` (implemented in `app-lifecycle-worker.ts`) ensures the process is healthy before the agent harness attempts to call any associated MCP tools [runtime/api-server/src/app-lifecycle-worker.ts:57-65]().

**Lifecycle and SDK Interaction**
```mermaid
sequenceDiagram
    participant App as App Process
    participant RW as app-lifecycle-worker.ts
    participant SDK as @holaboss/app-sdk
    participant API as Runtime API Server

    RW->>App: spawn(start_command)
    RW->>App: poll isAppHealthy(HTTP/MCP)
    App-->>RW: 200 OK
    Note over App, SDK: App UI loads in Desktop
    SDK->>API: createAppClient()
    SDK->>API: listMarketplaceTemplates()
    API-->>SDK: MarketplaceTemplate[]
```
Sources: [runtime/api-server/src/app-lifecycle-worker.test.ts:44-84](), [sdk/app-sdk/README.md:33-44](), [sdk/runtime-client/src/request.ts:209-213]()

### Distribution

Apps can be shared via the **Marketplace**. The `AppsGallery` component in the desktop allows users to browse and install apps. Installation typically involves the runtime downloading an archive, extracting it to the `apps/` directory, and executing the `setup` lifecycle command [website/docs/content/docs/build/apps/troubleshooting.mdx:102-104](). The `app-sdk` provides the `useListMarketplaceTemplates` hook to facilitate browsing these apps within the UI [sdk/app-sdk/README.md:59-67]().

---

# Page: app.runtime.yaml Manifest

# app.runtime.yaml Manifest

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/api-server/src/app-lifecycle-worker.test.ts](runtime/api-server/src/app-lifecycle-worker.test.ts)
- [runtime/api-server/src/app-lifecycle-worker.ts](runtime/api-server/src/app-lifecycle-worker.ts)
- [runtime/api-server/src/resolved-app-bootstrap-shared.ts](runtime/api-server/src/resolved-app-bootstrap-shared.ts)
- [runtime/api-server/src/workspace-apps.ts](runtime/api-server/src/workspace-apps.ts)
- [runtime/api-server/src/workspace-runtime-plan.test.ts](runtime/api-server/src/workspace-runtime-plan.test.ts)
- [runtime/api-server/src/workspace-runtime-plan.ts](runtime/api-server/src/workspace-runtime-plan.ts)

</details>



The `app.runtime.yaml` file is the primary configuration contract between a workspace application and the holaOS runtime. It defines how an app is installed, how its lifecycle is managed, how the agent communicates with it via the Model Context Protocol (MCP), and what external integrations it requires.

## Manifest Structure

The manifest is a YAML mapping that must be located at the root of an application directory or at the `config_path` specified in the `workspace.yaml` [runtime/api-server/src/workspace-apps.ts:169-176]().

### Core Fields

| Field | Type | Description |
| :--- | :--- | :--- |
| `app_id` | `string` | Unique identifier. Must match the ID declared in `workspace.yaml` [runtime/api-server/src/workspace-apps.ts:215-230](). |
| `lifecycle` | `object` | Commands for `setup`, `start`, and `stop` operations [runtime/api-server/src/workspace-apps.ts:233-237](). |
| `healthchecks`| `object` | Probes used by the runtime to verify app readiness (supports `api` or `mcp` targets) [runtime/api-server/src/workspace-apps.ts:38-43](). |
| `mcp` | `object` | Configuration for the MCP server including `transport`, `port`, `path`, and a list of `tools` [runtime/api-server/src/workspace-apps.ts:32-37](). |
| `env_contract`| `string[]` | List of required environment variables to be injected or validated [runtime/api-server/src/workspace-apps.ts:44-44](). |
| `integrations`| `object[]` | Declarations for third-party provider access (provider, capability, scopes) [runtime/api-server/src/workspace-apps.ts:45-45](). |
| `data_schema` | `any` | Optional Tier 2 data layer schema applied to the workspace database before start [runtime/api-server/src/workspace-apps.ts:53-58](). |

Sources: [runtime/api-server/src/workspace-apps.ts:30-59](), [runtime/api-server/src/workspace-apps.ts:215-245]()

---

## Lifecycle Management

The runtime manages apps through three primary commands defined in the `lifecycle` block.

*   **`setup`**: Executed during the app installation phase. The runtime tracks setup completion in the state store via `appBuildHasCompletedSetup` [runtime/api-server/src/app-lifecycle-worker.ts:144-147]().
*   **`start`**: The command to launch the application process.
*   **`stop`**: An optional command to gracefully shut down the application.

### Process Resolution Flow
The `RuntimeAppLifecycleExecutor` determines the execution strategy based on the manifest content:

1.  **Shell Lifecycle**: Used if `lifecycle.start` is defined. The command is executed via `spawnShellCommand` which handles platform-specific shell wrapping [runtime/api-server/src/app-lifecycle-worker.ts:13-14]().
2.  **Docker Compose**: If the app contains a `docker-compose.yml`, the runtime uses `patchComposePorts` to dynamically assign host ports before calling `docker compose up` [runtime/api-server/src/app-lifecycle-worker.ts:202-210]().
3.  **Port Management**: In embedded mode, the runtime uses `portsForWorkspaceApp` to allocate unique ports from the `RuntimeStateStore` to avoid collisions [runtime/api-server/src/workspace-apps.ts:124-149]().

Sources: [runtime/api-server/src/app-lifecycle-worker.ts:52-89](), [runtime/api-server/src/app-lifecycle-worker.ts:202-216](), [runtime/api-server/src/workspace-apps.ts:113-149]()

---

## Healthchecks and MCP

The runtime will not route traffic or register tools until an app passes its healthchecks.

### Health Probes
The function `isAppHealthy` performs probes based on the `healthCheck.target` [runtime/api-server/src/app-lifecycle-worker.test.ts:44-44]():
*   **`mcp`**: Probes the MCP endpoint (e.g., `http://localhost:PORT/mcp/health`) [runtime/api-server/src/app-lifecycle-worker.test.ts:63-70]().
*   **`api`**: Probes a standard HTTP endpoint (e.g., `/healthz`) [runtime/api-server/src/app-lifecycle-worker.test.ts:73-83]().

### MCP Configuration
The `mcp` block defines how the Agent Harness connects to the app:
*   **`transport`**: Defines the protocol (e.g., `http-sse`) [runtime/api-server/src/workspace-apps.ts:33-33]().
*   **`tools`**: A list of tool names exported by the app. These are parsed into `mcpTools` in the `ParsedInstalledApp` record [runtime/api-server/src/workspace-apps.ts:21-28]().

### Lifecycle and Health Data Flow
This diagram illustrates how the `AppLifecycleExecutor` transitions an app from the manifest definition to a healthy running state.

**Diagram: Manifest to Running Process**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["app.runtime.yaml"] -- "Parsed by" --> B["parseInstalledAppRuntime()"]
        B -- "Returns" --> C["ParsedInstalledApp"]
        C -- "Used in" --> D["RuntimeAppLifecycleExecutor.startApp()"]
        D -- "Allocates via" --> E["portsForWorkspaceApp()"]
        D -- "Spawns via" --> F["spawnShellCommand()"]
        F -- "Probes via" --> G["isAppHealthy()"]
    end

    subgraph "System State"
        G -- "Healthy" --> H["rememberShellLifecycleAppPorts()"]
        H -- "Registers" --> I["shellLifecyclePorts Map"]
    end
```
Sources: [runtime/api-server/src/workspace-apps.ts:215-245](), [runtime/api-server/src/app-lifecycle-worker.ts:52-89](), [runtime/api-server/src/app-lifecycle-worker.ts:108-118]()

---

## Integrations and Environment Contract

Apps request access to external providers via the `integrations` array, which is resolved during plan compilation.

### Integration Requirements
The runtime uses `parseResolvedIntegrationRequirements` to process requirements including `provider`, `capability`, `scopes`, and `credential_source` [runtime/api-server/src/workspace-apps.ts:7-10]().

### Environment Injection
When an app starts, the runtime builds an isolated environment via `buildAppSetupEnv` [runtime/api-server/src/app-lifecycle-worker.ts:9-9](). This includes:
*   Standard holaOS variables (e.g., `HOLABOSS_USER_ID`, `HOLABOSS_WORKSPACE_ID`).
*   Contract-required variables defined in the manifest.
*   Integration-specific credentials.

Sources: [runtime/api-server/src/workspace-runtime-plan.ts:218-251](), [runtime/api-server/src/workspace-apps.ts:44-45]()

---

## Manifest Resolution and Validation

The resolution pipeline ensures that `workspace.yaml` declarations are backed by valid manifest files.

1.  **Reference Collection**: `collectWorkspaceRuntimePlanReferences` scans `workspace.yaml` for `config_path` entries pointing to manifests [runtime/api-server/src/workspace-runtime-plan.test.ts:11-24]().
2.  **Plan Compilation**: `compileWorkspaceRuntimePlan` merges the workspace config with the loaded app manifests into a `CompiledWorkspaceRuntimePlan` [runtime/api-server/src/workspace-runtime-plan.ts:106-118]().
3.  **Validation**: `parseInstalledAppRuntime` validates that the `app_id` in the YAML file matches the directory/workspace declaration [runtime/api-server/src/workspace-apps.ts:215-230]().

### Resolution Logic Diagram
This diagram shows how the `WorkspaceRuntimePlan` acts as the bridge between the high-level `workspace.yaml` and the specific `app.runtime.yaml` files.

**Diagram: Manifest Resolution Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Config["workspace.yaml"]
        AppFile["app.runtime.yaml"]
    end

    subgraph "Code Entity Space"
        P["compileWorkspaceRuntimePlan()"]
        WA["parseInstalledAppRuntime()"]
        RSS["RuntimeStateStore"]

        Config -- "Provides YAML" --> P
        P -- "Calls" --> WA
        WA -- "Loads" --> AppFile
        P -- "Calculates" --> Checksum["config_checksum"]
        P -- "Generates" --> Plan["CompiledWorkspaceRuntimePlan"]
    end
```
Sources: [runtime/api-server/src/workspace-runtime-plan.ts:106-118](), [runtime/api-server/src/workspace-apps.ts:215-245]()

---

# Page: Bridge SDK (@holaboss/bridge)

# Bridge SDK (@holaboss/bridge)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASING.md](RELEASING.md)
- [sdk/app-sdk/README.md](sdk/app-sdk/README.md)
- [sdk/app-sdk/package.json](sdk/app-sdk/package.json)
- [sdk/bridge/.gitignore](sdk/bridge/.gitignore)
- [sdk/bridge/src/index.ts](sdk/bridge/src/index.ts)
- [sdk/bridge/src/types.ts](sdk/bridge/src/types.ts)
- [sdk/bridge/src/workspace-outputs.ts](sdk/bridge/src/workspace-outputs.ts)
- [sdk/runtime-client/src/request.ts](sdk/runtime-client/src/request.ts)
- [website/docs/content/docs/build/apps/troubleshooting.mdx](website/docs/content/docs/build/apps/troubleshooting.mdx)
- [website/docs/content/docs/contribute/start-developing/from-source.mdx](website/docs/content/docs/contribute/start-developing/from-source.mdx)
- [website/docs/content/docs/getting-started/quick-start.mdx](website/docs/content/docs/getting-started/quick-start.mdx)

</details>



The `@holaboss/bridge` package is a narrow, runtime-facing helper library designed for workspace apps. It provides the necessary plumbing for apps to interact with the holaOS runtime without requiring direct access to sensitive provider credentials or complex environment discovery logic. It is distributed as a dual-module (ESM/CJS) package.

## Core Responsibilities

The SDK handles five primary technical concerns for workspace apps:
1.  **Integration Proxying**: Routing provider calls through the runtime broker via `createIntegrationClient` [sdk/bridge/src/integration-proxy.ts:2-2]().
2.  **Durable Outputs**: Publishing records that persist in the workspace beyond a single agent turn via `createAppOutput` and `updateAppOutput` [sdk/bridge/src/workspace-outputs.ts:33-128]().
3.  **Session Artifacts**: Publishing turn-scoped results that appear in the assistant's execution timeline via `publishSessionArtifact` [sdk/bridge/src/workspace-outputs.ts:135-175]().
4.  **Context Extraction**: Resolving workspace and session identity from incoming MCP (Model Context Protocol) headers [sdk/bridge/src/turn-context.ts:4-4]().
5.  **Resource Presentation**: Building stable links for the desktop shell to route users back into specific app views [sdk/bridge/src/presentation.ts:3-3]().

**Sources:** [sdk/bridge/src/index.ts:1-29](), [sdk/bridge/src/types.ts:1-123]()

## Code Entity Map: Bridge to Runtime

The following diagram illustrates how the high-level Bridge SDK functions map to specific runtime API endpoints and internal logic.

### Bridge-to-Runtime Interaction
```mermaid
graph TD
    subgraph "@holaboss/bridge"
        A["createIntegrationClient(provider)"]
        B["createAppOutput(request)"]
        C["updateAppOutput(id, request)"]
        D["publishSessionArtifact(ctx, req)"]
        E["resolveHolabossTurnContext(headers)"]
        K["syncAppResourceOutput(ctx, input)"]
    end

    subgraph "holaOS Runtime API (runtime/api-server)"
        F["POST /api/v1/integrations/broker/proxy"]
        G["POST /api/v1/outputs"]
        H["PATCH /api/v1/outputs/:outputId"]
        I["POST /api/v1/agent-sessions/:sessionId/artifacts"]
    end

    A -->|"integration-proxy.ts"| F
    B -->|"workspace-outputs.ts"| G
    C -->|"workspace-outputs.ts"| H
    D -->|"workspace-outputs.ts"| I
    K --> B
    K --> C
    K --> D
    E -.->|"reads headers"| J["x-holaboss-session-id"]
```
**Sources:** [sdk/bridge/src/workspace-outputs.ts:41-144](), [sdk/bridge/src/types.ts:14-27](), [sdk/bridge/src/index.ts:1-14]()

## Environment Resolution

The SDK relies on specific environment variables to locate the runtime and authorize requests. These are typically injected into the app process by the runtime's lifecycle workers.

| Variable | Role | Behavior |
| :--- | :--- | :--- |
| `HOLABOSS_APP_GRANT` | Auth token | Required for all brokered integration calls [sdk/bridge/src/env.ts:1-5](). |
| `HOLABOSS_WORKSPACE_ID` | Identity | Primary workspace ID; used as fallback for turn context [sdk/bridge/src/env.ts:10-15](). |
| `WORKSPACE_API_URL` | Base URL | The endpoint for the local runtime API server [sdk/bridge/src/env.ts:20-25](). |

**Sources:** [sdk/bridge/src/workspace-outputs.ts:1-16](), [sdk/bridge/src/env.ts:1-30]()

## Integration Proxy

Apps use `createIntegrationClient` to make authenticated calls to external providers (e.g., Google, Slack) without managing OAuth tokens directly. The runtime broker handles the actual credential injection.

*   **Implementation**: Logic resides in `integration-proxy.ts`.
*   **Behavior**: The client provides a `proxy<T>(request)` method that wraps the runtime's integration broker endpoint [sdk/bridge/src/types.ts:14-16]().

**Sources:** [sdk/bridge/src/integration-proxy.ts:2-2](), [sdk/bridge/src/types.ts:1-12]()

## Workspace Outputs and Artifacts

The SDK distinguishes between **Durable Outputs** (workspace-level state) and **Session Artifacts** (turn-level execution results).

### Publishing Flow
```mermaid
sequenceDiagram
    participant App as "Workspace App"
    participant Bridge as "@holaboss/bridge"
    participant Runtime as "Runtime API"

    App->>Bridge: createAppOutput({ status: 'published', ... })
    Note over Bridge: canPublishAppOutputs() check
    Bridge->>Runtime: POST /api/v1/outputs (initial create)
    Runtime-->>Bridge: { output: { id: 'out_123' } }
    Bridge->>Runtime: PATCH /api/v1/outputs/out_123 (if status != draft)
    Runtime-->>Bridge: { output: { ... } }
    Bridge-->>App: WorkspaceOutputPayload
```
**Sources:** [sdk/bridge/src/workspace-outputs.ts:33-83](), [sdk/bridge/src/workspace-outputs.ts:90-128]()

### Key Functions

*   **`createAppOutput(request)`**: Creates a record in the workspace. If a status other than `draft` is requested, the helper performs a two-step creation: first creating the record, then immediately patching it with `updateAppOutput` [sdk/bridge/src/workspace-outputs.ts:69-80]().
*   **`publishSessionArtifact(context, request)`**: Associates a result with a specific `sessionId`. This is typically used within MCP tool handlers to show results in the chat timeline [sdk/bridge/src/workspace-outputs.ts:135-175]().
*   **`syncAppResourceOutput(context, input)`**: A high-level orchestrator that decides whether to update an existing output, publish a session artifact, or create a new workspace output based on the provided context [sdk/bridge/src/workspace-outputs.ts:190-238]().
*   **`resolveHolabossTurnContext(headers)`**: Extracts `x-holaboss-workspace-id`, `x-holaboss-session-id`, and `x-holaboss-input-id` from incoming request headers [sdk/bridge/src/turn-context.ts:4-4]().

**Sources:** [sdk/bridge/src/workspace-outputs.ts:1-238](), [sdk/bridge/src/types.ts:23-27]()

## Resource Presentation

The `buildAppResourcePresentation` helper creates a standardized metadata object that tells the holaOS Desktop how to route a user back to the app.

*   **Path Normalization**: The helper ensures the `path` always begins with a leading `/` [sdk/bridge/src/presentation.ts:3-3]().
*   **Desktop Integration**: When an output or artifact with this presentation is clicked in the Chat Pane or File Explorer, the desktop shell opens the app in the shared app surface and deep-links to the specified route [sdk/bridge/src/types.ts:18-21]().

**Sources:** [sdk/bridge/src/presentation.ts:1-10](), [sdk/bridge/src/types.ts:92-118]()

---

# Page: App SDK (@holaboss/app-sdk)

# App SDK (@holaboss/app-sdk)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASING.md](RELEASING.md)
- [sdk/app-sdk/README.md](sdk/app-sdk/README.md)
- [sdk/app-sdk/package.json](sdk/app-sdk/package.json)
- [sdk/runtime-client/src/core.ts](sdk/runtime-client/src/core.ts)
- [sdk/runtime-client/src/methods/workspaces.ts](sdk/runtime-client/src/methods/workspaces.ts)
- [sdk/runtime-client/src/request.ts](sdk/runtime-client/src/request.ts)
- [sdk/runtime-client/tsconfig.json](sdk/runtime-client/tsconfig.json)
- [website/docs/content/docs/build/apps/troubleshooting.mdx](website/docs/content/docs/build/apps/troubleshooting.mdx)
- [website/docs/content/docs/contribute/start-developing/from-source.mdx](website/docs/content/docs/contribute/start-developing/from-source.mdx)
- [website/docs/content/docs/getting-started/quick-start.mdx](website/docs/content/docs/getting-started/quick-start.mdx)

</details>



The `@holaboss/app-sdk` package is the primary TypeScript interface for interacting with the Holaboss product API. It provides a type-safe, auto-generated client that includes Zod schemas for validation and TanStack Query (React Query) hooks for seamless integration into the Desktop Application's frontend and other TypeScript consumers.

## Purpose and Scope

The SDK serves as the bridge between the React-based UI (Desktop) and the backend REST API (the Hono server that fronts the Python services). By centralizing the API contract, it ensures that changes in the OpenAPI specification are automatically propagated to the frontend, preventing type mismatches and runtime errors.

- **Type Safety**: Provides TypeScript interfaces for all API requests and responses [sdk/app-sdk/package.json:4-5]().
- **Data Validation**: Exports Zod schemas for every API entity, allowing for runtime validation [sdk/app-sdk/README.md:27-27]().
- **State Management**: Generates React Query hooks (`useQuery`, `useMutation`) to handle caching, loading states, and revalidation [sdk/app-sdk/README.md:26-26]().
- **Portability**: While primarily used by the Desktop app, it is designed to be usable by any TypeScript-based consumer, supporting both ESM and CJS outputs [sdk/app-sdk/package.json:6-19]().

Sources: [sdk/app-sdk/package.json:1-19](), [sdk/app-sdk/README.md:1-30]()

---

## Architecture and Data Flow

The SDK is built using a code-generation pipeline that transforms the OpenAPI specification into a functional TypeScript library.

### Code Generation Pipeline

The pipeline utilizes **Kubb** to process the OpenAPI definition [sdk/app-sdk/package.json:68-68](). The process is orchestrated through several plugins:
1. **@kubb/plugin-oas**: Parses the OpenAPI specification [sdk/app-sdk/package.json:111-111]().
2. **@kubb/plugin-ts**: Generates TypeScript types and interfaces [sdk/app-sdk/package.json:113-113]().
3. **@kubb/plugin-zod**: Generates Zod schemas for schema validation [sdk/app-sdk/package.json:114-114]().
4. **@kubb/plugin-client**: Generates the core fetch-based client [sdk/app-sdk/package.json:110-110]().
5. **@kubb/plugin-react-query**: Generates hooks for frontend state management [sdk/app-sdk/package.json:112-112]().

### System Integration Diagram

The following diagram illustrates how the SDK bridges the "Natural Language Space" (API Concepts) to the "Code Entity Space" (Generated Hooks/Clients).

**SDK Generation and Consumption Flow**
```mermaid
graph TD
    subgraph "Backend Space"
        OAS["OpenAPI Spec (/api/marketplace/openapi.json)"]
    end

    subgraph "SDK Generation (Kubb)"
        KUBB["kubb generate"]
        TS_GEN["@kubb/plugin-ts"]
        ZOD_GEN["@kubb/plugin-zod"]
        RQ_GEN["@kubb/plugin-react-query"]
        
        KUBB --> TS_GEN
        KUBB --> ZOD_GEN
        KUBB --> RQ_GEN
    end

    subgraph "App SDK (@holaboss/app-sdk)"
        CLIENT["createAppClient"]
        SCHEMAS["Zod Schemas (@holaboss/app-sdk/zod)"]
        HOOKS["useQuery / useMutation (@holaboss/app-sdk/react)"]
    end

    subgraph "Desktop Application"
        UI["React Components"]
        UI --> HOOKS
        HOOKS --> CLIENT
    end

    OAS --> KUBB
    TS_GEN --> CLIENT
    ZOD_GEN --> SCHEMAS
    RQ_GEN --> HOOKS
    CLIENT -.->|"HTTP Requests"| OAS
```
Sources: [sdk/app-sdk/package.json:68-114](), [sdk/app-sdk/README.md:21-30](), [sdk/app-sdk/README.md:81-85]()

---

## Implementation Details

### Subpath Exports

The SDK utilizes package exports to provide targeted entry points for different environments [sdk/app-sdk/package.json:9-60]().

| Subpath | Target | Content |
| :--- | :--- | :--- |
| `@holaboss/app-sdk/core` | Node.js, Electron Main | Generated fetch functions and `createAppClient` [sdk/app-sdk/README.md:25-25]() |
| `@holaboss/app-sdk/react` | React Frontend | Generated TanStack Query hooks [sdk/app-sdk/README.md:26-26]() |
| `@holaboss/app-sdk/zod` | Validation | Generated Zod schemas [sdk/app-sdk/README.md:27-27]() |
| `@holaboss/app-sdk/clients/app` | Advanced | Low-level client configuration [sdk/app-sdk/README.md:28-28]() |

### Build Pipeline (tsdown)

The SDK uses `tsdown` for its bundling process [sdk/app-sdk/package.json:67-67](). This produces optimized ESM and CJS outputs, ensuring the SDK can be used in the Electron main process (CJS) and the Vite-based renderer (ESM) [sdk/app-sdk/package.json:6-19]().

### Request Logic and Retries

The SDK incorporates robust request handling logic in its core request utility, including transient error detection and automatic retries for idempotent operations [sdk/runtime-client/src/request.ts:56-75]().

- **Transient Errors**: Errors like `ECONNREFUSED`, `socket hang up`, or `fetch failed` trigger retries [sdk/runtime-client/src/request.ts:63-74]().
- **Retry Strategy**: `GET` requests and explicitly marked idempotent requests (via `retryTransientErrors: true`) retry up to 3 times with exponential backoff [sdk/runtime-client/src/request.ts:213-234]().
- **Timeout Management**: Default timeout is set to 15,000ms, configurable per client or per request [sdk/runtime-client/src/request.ts:211-211]().

**Request Execution Flow**
```mermaid
graph TD
    REQ["Request Called"] --> GET_URL["options.getBaseURL()"]
    GET_URL --> BUILD["buildUrl()"]
    BUILD --> FETCH["requestOnce()"]
    FETCH --> OK{Response OK?}
    OK -- "Yes" --> PARSE["JSON.parse()"]
    OK -- "No" --> TRANS{isTransient?}
    TRANS -- "Yes & Attempts < 3" --> SLEEP["sleep(250 * attempt)"]
    SLEEP --> GET_URL
    TRANS -- "No" --> THROW["Throw Error"]
    PARSE --> RETURN["Return T"]
```
Sources: [sdk/runtime-client/src/request.ts:1-241](), [sdk/runtime-client/src/core.ts:88-104]()

---

## Desktop Integration

The Desktop application links to the SDK via a `file:` dependency in its `package.json`. This allows for local development where changes to the SDK are immediately available to the Desktop app without requiring a publish cycle to npm.

### Local Linkage Diagram

**Dependency and Build Relationship**
```mermaid
graph LR
    subgraph "Workspace Root"
        SDK["sdk/app-sdk"]
        DESKTOP["desktop/"]
    end

    DESKTOP -- "file: dependency" --> SDK
    
    subgraph "Desktop Build Lifecycle"
        PREDEV["npm run desktop:dev (predev)"]
        TYPECHECK["npm run desktop:typecheck"]
        PREPARE["npm run desktop:prepare-runtime:local"]
        
        PREDEV --> SDK
        TYPECHECK --> SDK
        PREPARE --> SDK
    end
```
Sources: [website/docs/content/docs/contribute/start-developing/from-source.mdx:22-33](), [website/docs/content/docs/contribute/start-developing/from-source.mdx:81-101]()

### Development Workflow

1. **Pre-development**: The `desktop:dev` command validates the environment and ensures a local runtime bundle exists [website/docs/content/docs/contribute/start-developing/from-source.mdx:35-35]().
2. **Type Checking**: The `desktop:typecheck` command relies on the generated types in the SDK to validate API interactions across the UI [website/docs/content/docs/contribute/start-developing/from-source.mdx:91-93]().
3. **Troubleshooting**: If the SDK or runtime behaves unexpectedly, developers are encouraged to check `curl http://127.0.0.1:5160/healthz` or inspect `runtime.log` [website/docs/content/docs/build/apps/troubleshooting.mdx:31-36]().

Sources: [website/docs/content/docs/contribute/start-developing/from-source.mdx:1-118](), [website/docs/content/docs/build/apps/troubleshooting.mdx:1-150]()

---

## Release and Distribution

The SDK is published to npm as `@holaboss/app-sdk` [sdk/app-sdk/package.json:2-2](). 

- **Versioning**: Follows Semantic Versioning. During `0.x`, breaking changes are permitted on minor bumps [sdk/app-sdk/README.md:69-80]().
- **Build Step**: The `prepublishOnly` script ensures a fresh `tsdown` build is generated before publishing [sdk/app-sdk/package.json:71-71]().
- **Source of Truth**: The `src/generated/` tree is committed to the repository. Codegen is a deliberate manual action reviewed in PRs [sdk/app-sdk/README.md:82-90]().
- **CI/CD**: Runtime bundles and SDKs are published via GitHub Actions once workflows are green [RELEASING.md:5-25]().

Sources: [sdk/app-sdk/package.json:2-71](), [sdk/app-sdk/README.md:69-90](), [RELEASING.md:1-28]()

---

# Page: App Builder SDK & UI Libraries (Experimental)

# App Builder SDK & UI Libraries (Experimental)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-sdk.yml](.github/workflows/publish-sdk.yml)
- [RELEASING.md](RELEASING.md)
- [apps/desktop/src/components/layout/new-shell/FilePreviewPane.tsx](apps/desktop/src/components/layout/new-shell/FilePreviewPane.tsx)
- [apps/desktop/src/components/panes/InternalSurfacePane.tsx](apps/desktop/src/components/panes/InternalSurfacePane.tsx)
- [sdk/app-sdk/README.md](sdk/app-sdk/README.md)
- [sdk/app-sdk/package.json](sdk/app-sdk/package.json)
- [sdk/bridge/src/index.ts](sdk/bridge/src/index.ts)
- [sdk/bridge/src/types.ts](sdk/bridge/src/types.ts)
- [sdk/bridge/src/workspace-outputs.ts](sdk/bridge/src/workspace-outputs.ts)
- [sdk/editor/src/MarkdownEditor.tsx](sdk/editor/src/MarkdownEditor.tsx)
- [sdk/runtime-client/src/request.ts](sdk/runtime-client/src/request.ts)
- [website/docs/content/docs/build/apps/troubleshooting.mdx](website/docs/content/docs/build/apps/troubleshooting.mdx)
- [website/docs/content/docs/contribute/start-developing/from-source.mdx](website/docs/content/docs/contribute/start-developing/from-source.mdx)
- [website/docs/content/docs/getting-started/quick-start.mdx](website/docs/content/docs/getting-started/quick-start.mdx)

</details>



This section documents the experimental next-generation development surface for holaOS. These libraries are designed to move beyond low-level API calls toward a structured, primitive-based approach for building workspace apps and shared UI components.

## App Builder SDK Primitives

The `@holaboss/app-builder-sdk` (located in `sdk/app-builder-sdk`) introduces five orthogonal primitives that define the lifecycle and capabilities of a workspace app. This SDK aims to provide a unified transport layer and automatic Model Context Protocol (MCP) server derivation.

### The Five Primitives

| Primitive | Role | Code Entity |
| :--- | :--- | :--- |
| **Connection** | Manages external service authentication and state. | `ConnectionProvider` |
| **Resource** | Defines data entities (e.g., a "Ticket" or "Document"). | `ResourceDefinition` |
| **Action** | Encapsulates mutations or side-effects. | `ActionHandler` |
| **Sync** | Handles periodic or event-driven data ingestion. | `SyncEngine` |
| **Start** | Defines the entry point for long-running app processes. | `AppLauncher` |

### Data Flow and Architecture

The SDK utilizes a SQLite state backend to maintain local persistence for apps, ensuring that state survives runtime restarts. It abstracts the underlying transport (HTTP/MCP) using adapters, allowing the same logic to serve as a web surface or a tool-calling interface for agents.

**SDK Transport and Derivation Flow**

```mermaid
graph TD
    subgraph "App Logic Space"
        A["App Definition"] --> B["Connection Primitive"]
        A --> C["Resource Primitive"]
        A --> D["Action Primitive"]
    end

    subgraph "SDK Core (@holaboss/app-builder-sdk)"
        B & C & D --> E["Primitive Orchestrator"]
        E --> F["SQLite State Backend"]
        E --> G["MCP Server Auto-Deriver"]
    end

    subgraph "Runtime Interface"
        G --> H["MCP Transport Adapter"]
        E --> I["HTTP Transport Adapter"]
    end

    H --> J["Agent Harness (Tool Calling)"]
    I --> K["Desktop UI (App Surface)"]
```

Sources: `sdk/app-builder-sdk` (Architecture overview), `sdk/bridge/src/types.ts:1-27`().

---

## UI Library (@holaboss/ui)

The `@holaboss/ui` package provides a shared component library used across the desktop and web surfaces. It focuses on high-level layouts and data-dense components optimized for workspace operations.

### Key Components

*   **DashboardShell**: The top-level wrapper for workspace dashboards, providing consistent padding and header structures.
*   **DataTable**: A robust table component with built-in support for sorting, filtering, and holaOS-specific cell renderers.
*   **StatPill**: A specialized UI element for displaying metrics (e.g., token usage, task counts) within the `TopChrome` or `Dashboard`.
*   **Primitives**: Low-level building blocks (Buttons, Inputs, Dialogs) that ensure visual consistency with the holaOS design system.

### Distribution and CI
The library is published via GitHub Actions to the npm registry. The workflow validates the `dist` contents by walking the `package.json` exports to ensure all referenced files (ESM/CJS) exist after the build step.

Sources: `.github/workflows/publish-sdk.yml:7-60`(), `sdk/app-sdk/package.json:1-60`().

---

## Markdown Editor (@holaboss/editor)

The `@holaboss/editor` is a Tiptap-based Markdown editor used primarily in the desktop's `InternalSurfacePane` and `FilePreviewPane`. It provides a "What You See Is What You Get" (WYSIWYG) experience while maintaining a clean Markdown round-trip.

### Implementation Details
The editor is built on Tiptap v3 and utilizes several key extensions:
*   **CodeBlockLowlight**: Provides syntax highlighting for ~37 languages using `lowlight` [sdk/editor/src/MarkdownEditor.tsx:156-164]().
*   **Markdown Extension**: Handles the conversion between ProseMirror's document model and GFM (GitHub Flavored Markdown) [sdk/editor/src/MarkdownEditor.tsx:185-186]().
*   **SlashCommand**: An experimental extension for triggering actions via the `/` key [sdk/editor/src/MarkdownEditor.tsx:186-186]().

### File Preview Integration
In the desktop application, the editor is wrapped by `FilePreviewPane.tsx`. It manages file drafts and saves changes back to the filesystem via the `window.electronAPI.fs.writeTextFile` bridge.

**File Preview and Editor Interaction**

```mermaid
sequenceDiagram
    participant UI as "FilePreviewPane (Desktop)"
    participant SDK as "MarkdownEditor (@holaboss/editor)"
    participant IPC as "window.electronAPI.fs"
    participant Disk as "Local Filesystem"

    UI->>IPC: "readFilePreview(filePath)"
    IPC->>Disk: "Read file content"
    Disk-->>UI: "FilePreviewPayload"
    UI->>SDK: "Set value={preview.content}"
    
    Note over SDK: User edits Markdown
    
    SDK->>UI: "onChange(markdown)"
    UI->>UI: "setDraft(markdown)"
    
    Note over UI: User presses Cmd+S
    
    UI->>IPC: "writeTextFile(path, draft)"
    IPC->>Disk: "Atomic write to disk"
    Disk-->>UI: "Updated FilePreviewPayload"
```

Sources: `apps/desktop/src/components/layout/new-shell/FilePreviewPane.tsx:4-13`(), `apps/desktop/src/components/layout/new-shell/FilePreviewPane.tsx:147-173`(), `sdk/editor/src/MarkdownEditor.tsx:119-189`().

---

## App SDK (@holaboss/app-sdk)

While the App Builder SDK is experimental, the `@holaboss/app-sdk` is the stable, generated client used for interacting with the holaOS product API.

### Subpath Architecture
The SDK is split into several entry points to minimize bundle size and support different environments:

| Subpath | Purpose |
| :--- | :--- |
| `@holaboss/app-sdk/core` | Base fetch functions and `createAppClient`. Used in Electron Main/Preload. |
| `@holaboss/app-sdk/react` | Generated TanStack Query hooks for UI development. |
| `@holaboss/app-sdk/zod` | Zod schemas for runtime validation of API responses. |

### Client Configuration
The client uses a custom request function (`createRequestFn`) that supports transient error retries and AbortSignal for request cancellation.

**Code Entity Mapping: API Request Logic**
```mermaid
graph LR
    subgraph "Consumer Code"
        A["useListMarketplaceTemplates"] -- calls --> B["listMarketplaceTemplates"]
    end

    subgraph "@holaboss/app-sdk/core"
        B -- uses --> C["createAppClient"]
        C -- configures --> D["RequestFn"]
    end

    subgraph "Request Lifecycle (sdk/runtime-client/src/request.ts)"
        D -- invokes --> E["requestOnce"]
        E -- handles --> F["isTransientRuntimeError"]
        E -- parses --> G["runtimeErrorFromBody"]
    end
```

Sources: `sdk/app-sdk/README.md:21-30`(), `sdk/runtime-client/src/request.ts:56-119`(), `sdk/runtime-client/src/request.ts:209-241`().

---

# Page: Build, Packaging & Release

# Build, Packaging & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish-linux-runtime.yml](.github/workflows/publish-linux-runtime.yml)
- [apps/desktop/README.md](apps/desktop/README.md)
- [runtime/deploy/build_runtime_root.mjs](runtime/deploy/build_runtime_root.mjs)
- [runtime/deploy/package_runtime_node_bundle.test.mjs](runtime/deploy/package_runtime_node_bundle.test.mjs)
- [runtime/deploy/package_windows_runtime.mjs](runtime/deploy/package_windows_runtime.mjs)
- [runtime/deploy/private-linux-runtime-release-workflow.test.mjs](runtime/deploy/private-linux-runtime-release-workflow.test.mjs)

</details>



This page provides a high-level overview of the holaOS multi-platform build and release pipeline. The system is designed to produce two primary artifacts: a portable **Runtime Bundle** (containing the API server, Node.js, and Python environments) and a packaged **Electron Desktop Application** that embeds this runtime.

The pipeline is automated via GitHub Actions, handling everything from type-checking and unit testing to macOS notarization and Windows code-signing.

### Pipeline Overview

The release process follows a specific dependency graph:
1.  **Core Validation**: CI jobs verify the SDKs (`@holaboss/bridge`, `@holaboss/app-sdk`) and Runtime components.
2.  **Runtime Assembly**: Platform-specific bundles are created for Linux, macOS, and Windows.
3.  **Desktop Staging**: The Electron build process pulls the appropriate runtime bundle.
4.  **Packaging & Signing**: `electron-builder` packages the app, applying OS-specific signatures.
5.  **Distribution**: Artifacts are uploaded to GitHub Releases, and update manifests are generated.

#### System Flow: From Source to Release

The following diagram illustrates how the CI system interacts with the build scripts and configuration files to produce a release.

```mermaid
graph TD
    subgraph "CI Workflow [.github/workflows/ci.yml]"
        A["desktop-typecheck"] --> B["runtime-tests"]
        B --> C["ensure-release"]
        C --> D["publish-linux-runtime"]
        C --> E["release-macos-desktop"]
    end

    subgraph "Build Entity Space"
        D --> F["package_linux_runtime.sh"]
        E --> G["package_macos_runtime.sh"]
        G --> H["build_runtime_root.mjs"]
        H --> I["electron-builder.config.cjs"]
    end

    subgraph "Release Assets"
        F --> J["holaboss-runtime-linux-x64.tar.gz"]
        I --> K["holaOS.dmg / holaOS.exe"]
        I --> L["latest.yml / beta.yml"]
    end
```
**Sources:** [.github/workflows/ci.yml:47-165](), [.github/workflows/publish-linux-runtime.yml:135-145](), [runtime/deploy/build_runtime_root.mjs:1-20]()

---

### Runtime Bundle Packaging
The runtime is the engine of holaOS. It is packaged as a self-contained bundle to ensure that the Desktop application does not depend on the user's local Node.js or Python installations.

*   **Assembly**: The `build_runtime_root.mjs` script assembles `api-server`, `state-store`, and `harness-host` into a single directory structure [runtime/deploy/build_runtime_root.mjs:156-180]().
*   **Toolchains**: Platform scripts (e.g., `package_linux_runtime.sh`, `package_windows_runtime.mjs`) embed a managed Node.js runtime and a portable Python distribution via `stage_python_runtime.mjs` [runtime/deploy/package_linux_runtime.sh:116-122](), [runtime/deploy/package_windows_runtime.mjs:71-77]().
*   **Launchers**: On Windows, native launchers are generated using `buildWindowsRuntimeLauncherSource` to bootstrap the environment [runtime/deploy/package_windows_runtime.mjs:128-140]().
*   **Metadata**: Every bundle contains a `package-metadata.json` file defining the `toolchain_id` and versions of bundled runtimes [runtime/deploy/package_linux_runtime.sh:146-159](), [runtime/deploy/package_windows_runtime.mjs:240-250]().

For details, see [Runtime Bundle Packaging](#5.1).

**Sources:** [runtime/deploy/build_runtime_root.mjs:156-180](), [runtime/deploy/package_linux_runtime.sh:146-159](), [runtime/deploy/package_windows_runtime.mjs:128-140](), [apps/desktop/README.md:65-67]()

---

### Electron Build & Distribution
The Desktop application is built using Electron and React. The build process is orchestrated by `electron-builder`, which handles the embedding of the runtime bundle into the application's resources.

*   **Staging**: The `prepare:runtime` scripts fetch the correct runtime (via `HOLABOSS_RUNTIME_DIR`, `HOLABOSS_RUNTIME_TARBALL`, or local fallback) before packaging [apps/desktop/README.md:80-92]().
*   **Windows Packaging**: On Windows, the process involves staging native command launchers for Node and NPM within the bundle [runtime/deploy/package_windows_runtime.mjs:191-217]().
*   **Release Channels**: The system supports `latest` and `beta` channels. Releases on the `beta` channel must be marked as `prerelease` in the CI metadata [runtime/deploy/private-linux-runtime-release-workflow.test.mjs:26-27]().

For details, see [Electron Build & Distribution](#5.2).

**Sources:** [apps/desktop/README.md:108-113](), [runtime/deploy/package_windows_runtime.mjs:191-217](), [runtime/deploy/private-linux-runtime-release-workflow.test.mjs:26-27]()

---

### CI/CD Pipeline
The automation heart of holaOS is the GitHub Actions `ci.yml` workflow. It manages the lifecycle from pull request validation to the final production release.

| Job Name | Responsibility |
| :--- | :--- |
| `desktop-typecheck` | Validates TypeScript integrity of the Electron app [ci.yml:48-71](). |
| `runtime-tests` | Runs suites for `state-store` and `harness-host` [ci.yml:73-104](). |
| `sdk-app-sdk` | Builds and tests the `@holaboss/app-sdk` library [ci.yml:105-133](). |
| `runtime-api-server` | Performs type-checking and tests for the API server [ci.yml:134-165](). |
| `ensure-release` | Validates release tags (format: `holaOS-YYYY.MDD.R`) and computes metadata [ci.yml:166-218](). |
| `publish-linux-runtime` | Builds and uploads Linux x64 runtime bundles to GitHub [publish-linux-runtime.yml:63-181](). |

For details, see [CI/CD Pipeline](#5.3).

**Sources:** [.github/workflows/ci.yml:1-218](), [.github/workflows/publish-linux-runtime.yml:1-181]()

### Release Versioning Logic
Versions are validated against a strict temporal schema: `holaOS-YYYY.MDD.R`.

```mermaid
graph LR
    subgraph "CI Metadata Validation [.github/workflows/ci.yml]"
        Input["inputs.release_tag"] --> Regex["grep -Eq '^holaOS-[0-9]+\.[0-9]+\.[0-9]+$'"]
        Regex --> Success["release_version"]
        Success --> ChannelCheck["release_channel == 'beta' ? prerelease : latest"]
    end
```
**Sources:** [.github/workflows/ci.yml:187-210](), [.github/workflows/publish-linux-runtime.yml:78-102]()

---

# Page: Runtime Bundle Packaging

# Runtime Bundle Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/electron/windows-packaging.test.mjs](apps/desktop/electron/windows-packaging.test.mjs)
- [apps/desktop/scripts/npm-runner.mjs](apps/desktop/scripts/npm-runner.mjs)
- [apps/desktop/scripts/runtime-bundle-state.mjs](apps/desktop/scripts/runtime-bundle-state.mjs)
- [apps/desktop/scripts/runtime-bundle-state.test.mjs](apps/desktop/scripts/runtime-bundle-state.test.mjs)
- [apps/desktop/src/components/layout/AppShell.tsx](apps/desktop/src/components/layout/AppShell.tsx)
- [runtime/deploy/bootstrap/shared.sh](runtime/deploy/bootstrap/shared.sh)
- [runtime/deploy/build_runtime_root.mjs](runtime/deploy/build_runtime_root.mjs)
- [runtime/deploy/build_runtime_root.test.mjs](runtime/deploy/build_runtime_root.test.mjs)
- [runtime/deploy/package_linux_runtime.sh](runtime/deploy/package_linux_runtime.sh)
- [runtime/deploy/package_macos_runtime.sh](runtime/deploy/package_macos_runtime.sh)
- [runtime/deploy/package_runtime_node_bundle.test.mjs](runtime/deploy/package_runtime_node_bundle.test.mjs)
- [runtime/deploy/package_windows_runtime.mjs](runtime/deploy/package_windows_runtime.mjs)
- [runtime/deploy/prune_packaged_tree.mjs](runtime/deploy/prune_packaged_tree.mjs)
- [runtime/deploy/prune_packaged_tree.test.mjs](runtime/deploy/prune_packaged_tree.test.mjs)

</details>



The Runtime Bundle Packaging system is responsible for assembling the portable, multi-platform holaOS runtime. This process involves bundling the Node.js and Python toolchains, the core runtime application logic, and platform-specific launchers into a single, isolated directory structure that can be embedded within the Desktop application or deployed standalone.

### Overview of Packaging Flow

The packaging pipeline transforms source code and external dependencies into a "Runtime Bundle". This bundle is defined by a specific `TOOLCHAIN_ID` which encapsulates the versions of Node.js, NPM, and Python used during the build [runtime/deploy/package_linux_runtime.sh:75-76]().

#### Packaging Architecture
The following diagram illustrates the flow from source entities to the final packaged bundle.

**Runtime Assembly Pipeline**
```mermaid
graph TD
    subgraph "Source_Space"
        A["build_runtime_root.mjs"]
        B["stage_python_runtime.mjs"]
        C["prune_packaged_tree.mjs"]
    end

    subgraph "Platform_Packagers"
        D["package_linux_runtime.sh"]
        E["package_macos_runtime.sh"]
        F["package_windows_runtime.mjs"]
    end

    subgraph "Output_Bundle"
        G["/runtime (App Logic)"]
        H["/node-runtime (Toolchain)"]
        I["/python-runtime (Toolchain)"]
        J["/bin/sandbox-runtime (Launcher)"]
        K["package-metadata.json"]
    end

    D & E & F -->|Invokes| A
    D & E & F -->|Invokes| B
    D & E & F -->|Invokes| C
    
    A --> G
    D & E & F --> H
    B --> I
    D & E & F --> J
    D & E & F --> K
```
Sources: [runtime/deploy/package_linux_runtime.sh:78-90](), [runtime/deploy/package_macos_runtime.sh:84-90](), [runtime/deploy/package_windows_runtime.mjs:16-18]()

---

### Platform Packagers

Each supported platform has a dedicated packager script that handles the nuances of that OS (e.g., shell scripts for Unix-like systems, Node.js scripts for Windows).

#### Linux and macOS (`.sh`)
The Linux and macOS packagers follow a similar bash-based workflow:
1.  **Incremental Cache Gate**: Computes a content hash over all source inputs (src, package.json, shared contracts). If the hash matches the existing `.cache-key`, the build is skipped [runtime/deploy/package_macos_runtime.sh:45-90]().
2.  **Toolchain Resolution**: Defines default versions (e.g., Node `24.14.1`) and calculates a `TOOLCHAIN_ID` [runtime/deploy/package_linux_runtime.sh:51-76]().
3.  **Node.js Staging**: Downloads and installs a local Node.js and NPM instance into a staging directory. macOS uses `bun add` for speed [runtime/deploy/package_macos_runtime.sh:131-144](), while Linux uses `npm install` [runtime/deploy/package_linux_runtime.sh:109]().
4.  **Runtime Root Assembly**: Executes `build_runtime_root.mjs` using the newly staged Node.js binary to assemble the runtime application code [runtime/deploy/package_linux_runtime.sh:78-90]().
5.  **Python Staging**: Calls `stage_python_runtime.mjs` to fetch and configure the embedded Python environment [runtime/deploy/package_linux_runtime.sh:126]().
6.  **Launcher Creation**: Generates the `bin/sandbox-runtime` bash script which exports necessary environment variables like `HOLABOSS_RUNTIME_TOOLCHAIN_ROOT` and updates the `PATH` [runtime/deploy/package_linux_runtime.sh:128-146]().

#### Windows (`.mjs`)
The Windows packager is implemented in JavaScript to ensure compatibility with Windows environments without requiring a complex bash setup.
-   **Native Requirement**: It enforces that it must run on a `win32` host [runtime/deploy/package_windows_runtime.mjs:66-70]().
-   **Launchers**: It generates two types of launchers: a `.mjs` launcher that calls `startWindowsRuntime` [runtime/deploy/package_windows_runtime.mjs:128-140]() and a `.cmd` batch file [runtime/deploy/package_windows_runtime.mjs:142-161]().
-   **Command Shims**: It stages Windows-specific POSIX-style shims (e.g., `npm`, `npx`) and `.cmd` wrappers for the bundled Node.js environment [runtime/deploy/package_windows_runtime.mjs:191-217]().

Sources: [runtime/deploy/package_linux_runtime.sh:1-166](), [runtime/deploy/package_macos_runtime.sh:1-207](), [runtime/deploy/package_windows_runtime.mjs:1-221]()

---

### Key Components

#### 1. `build_runtime_root.mjs`
This script is the core assembler for the runtime application logic.
-   **Shared Contracts**: It mirrors the repo-level `shared/` tree into the bundle to ensure the API server can resolve cross-package contracts [runtime/deploy/build_runtime_root.mjs:81-86]().
-   **Workspace Rewriting**: Mutates `package.json` files to rewrite `workspace:*` dependencies into relative `file:../` paths so the staged runtime can be installed without the outer repo structure [runtime/deploy/build_runtime_root.mjs:174-205]().
-   **Symlink Materialization**: Replaces absolute symlinks (often created by `bun install`) with the actual files/directories they point to, preventing dangling links when the staging directory is deleted [runtime/deploy/build_runtime_root.mjs:114-152]().

#### 2. `prune_packaged_tree.mjs`
To minimize bundle size, this script removes unnecessary files from the `node_modules` and runtime tree.
-   **Suffix Pruning**: Removes `.d.ts`, `.map`, `.md`, `.c`, `.pdb`, and other development artifacts [runtime/deploy/prune_packaged_tree.mjs:7-22]().
-   **Embedded Skill Preservation**: Explicitly avoids pruning `SKILL.md` and support files inside `embedded-skills` directories, as these are required for agent execution [runtime/deploy/prune_packaged_tree.mjs:59-73]().
-   **Binary Optimization**: Prunes `koffi` native binaries that do not match the target platform (e.g., removing `win32_` binaries on macOS) [runtime/deploy/prune_packaged_tree.mjs:98-124]().
-   **Dangling Symlink Cleanup**: Performs a recursive pass to remove any symlinks whose targets no longer exist after pruning [runtime/deploy/prune_packaged_tree.mjs:183-198]().

#### 3. `sandbox-runtime` Launchers
The launchers act as the entry point for the runtime. They perform critical environment setup:
-   **Environment Injection**: Sets `HOLABOSS_RUNTIME_ROOT`, `HOLABOSS_RUNTIME_APP_ROOT`, and `HOLABOSS_RUNTIME_TOOLCHAIN_ROOT` [runtime/deploy/package_linux_runtime.sh:137-139]().
-   **Path Management**: Prepends the bundled Node.js and Python `bin` directories to the system `PATH` [runtime/deploy/package_linux_runtime.sh:140]().
-   **Node Binary Resolution**: Specifically exports `HOLABOSS_RUNTIME_NODE_BIN` to point to the bundled executable [runtime/deploy/package_linux_runtime.sh:142]().

Sources: [runtime/deploy/build_runtime_root.mjs:81-205](), [runtime/deploy/prune_packaged_tree.mjs:1-231](), [runtime/deploy/package_linux_runtime.sh:128-146]()

---

### Package Metadata and Configuration

The packaging process outputs a `package-metadata.json` file. This file is consumed by the Desktop application to understand the capabilities and versions of the embedded runtime.

| Field | Description |
| :--- | :--- |
| `platform` | The target OS (linux, macos, windows) |
| `toolchain_id` | A unique string identifying the specific toolchain build [runtime/deploy/package_linux_runtime.sh:75-76]() |
| `bundled_node_version` | The version of Node.js included in the bundle [runtime/deploy/package_linux_runtime.sh:51-52]() |
| `bundled_python_version` | The version of Python included in the bundle [runtime/deploy/package_linux_runtime.sh:60]() |
| `bundled_python_target` | The specific target triple for the Python build (e.g., `x86_64-apple-darwin`) [runtime/deploy/package_macos_runtime.sh:117]() |

**Stale Bundle Detection**
The Desktop build scripts use `runtimeBundleIsStale` to compare the `mtime` of the `package-metadata.json` against the newest `mtime` of the runtime source inputs [apps/desktop/scripts/runtime-bundle-state.mjs:164-170](). This ensures the local development environment automatically rebuilds the runtime when core files are edited.

**Bundle Verification**
```mermaid
graph TD
    subgraph "Desktop_Verification_Logic"
        A["resolveRuntimeBundleState()"]
        B["runtimeBundleExists()"]
        C["runtimeBundleIsStale()"]
    end

    subgraph "Filesystem_Check"
        D["package-metadata.json"]
        E["requiredRuntimePathGroups"]
    end

    A -->|Determines| E
    B -->|Checks existence of| E
    C -->|Compares mtime of| D
```

Sources: [runtime/deploy/package_linux_runtime.sh:150-163](), [apps/desktop/scripts/runtime-bundle-state.mjs:12-67](), [apps/desktop/scripts/runtime-bundle-state.mjs:164-170]()

---

# Page: Electron Build & Distribution

# Electron Build & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish-linux-runtime.yml](.github/workflows/publish-linux-runtime.yml)
- [apps/desktop/README.md](apps/desktop/README.md)
- [apps/desktop/electron/app-update-config.test.mjs](apps/desktop/electron/app-update-config.test.mjs)
- [apps/desktop/electron/auth-protocol-registration.test.mjs](apps/desktop/electron/auth-protocol-registration.test.mjs)
- [apps/desktop/electron/notarize-app.test.mjs](apps/desktop/electron/notarize-app.test.mjs)
- [apps/desktop/electron/release-channel-policy.test.mjs](apps/desktop/electron/release-channel-policy.test.mjs)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/desktop/scripts/local-windows-output.test.mjs](apps/desktop/scripts/local-windows-output.test.mjs)
- [apps/desktop/scripts/run-electron-builder.mjs](apps/desktop/scripts/run-electron-builder.mjs)
- [apps/desktop/scripts/run-packaged.mjs](apps/desktop/scripts/run-packaged.mjs)
- [apps/desktop/scripts/write-app-update-config.mjs](apps/desktop/scripts/write-app-update-config.mjs)
- [bun.lock](bun.lock)
- [runtime/deploy/bootstrap/windows.mjs](runtime/deploy/bootstrap/windows.mjs)
- [runtime/deploy/private-linux-runtime-release-workflow.test.mjs](runtime/deploy/private-linux-runtime-release-workflow.test.mjs)

</details>



The holaOS desktop application uses `electron-builder` to package the Electron shell along with a pre-compiled runtime bundle. This pipeline manages platform-specific code signing (including Azure Trusted Signing for Windows), macOS notarization, and the generation of update manifests for different release channels.

## Build Configuration & Orchestration

The primary configuration resides in `electron-builder.config.cjs`. This file dynamically resolves the target platform and release channel (e.g., `latest` or `beta`) to adjust packaging behavior and update endpoints.

### Packaged Configuration
Before the Electron build begins, the `write-packaged-config.mjs` script generates a `holaboss-config.json` file. This file is embedded in the application resources and contains:
*   **Service URLs**: Base URLs for Auth, Backend, Marketplace, and Proactive services.
*   **App Update State**: Whether updates are enabled and the target channel.
*   **macOS Security**: Keychain access groups for WebAuthn/TouchID.

### Runtime Embedding
The build process expects a staged runtime bundle (produced by scripts like `stage-runtime-bundle.mjs` or `prepare-runtime-local.mjs`) to exist in the `desktop/out/` directory [apps/desktop/package.json:30-37](). The `beforePack` hook validates the presence of this bundle before proceeding. The runtime is included via `extraResources` and filtered to include the binary and language runtimes.

**Release Pipeline Data Flow**
The following diagram illustrates the flow from environment variables and staged assets to the final distribution artifacts.

Title: Release Pipeline Data Flow
```mermaid
graph TD
    subgraph "Input_Space"
        ENV["process.env (HOLABOSS_RELEASE_CHANNEL)"]
        STAGED_RUNTIME["apps/desktop/out/runtime-macos/"]
        PKG_JSON["apps/desktop/package.json"]
    end

    subgraph "Build_Entity_Space"
        WPC["write-packaged-config.mjs"]
        REB["run-electron-builder.mjs"]
        WAUC["write-app-update-config.mjs"]
    end

    subgraph "Output_Artifacts"
        CONFIG_JSON["holaboss-config.json"]
        APP_UPDATE_YML["app-update.yml"]
        EXE_DMG["Installer (.exe / .dmg)"]
    end

    ENV --> WPC
    STAGED_RUNTIME --> WPC
    WPC --> CONFIG_JSON
    PKG_JSON --> REB
    REB --> WAUC
    WAUC --> APP_UPDATE_YML
    REB --> EXE_DMG
```
Sources: [apps/desktop/package.json:30-51](), [apps/desktop/scripts/run-electron-builder.mjs:56-84](), [apps/desktop/scripts/write-app-update-config.mjs:1-10]()

## macOS Release Pipeline

The macOS pipeline involves a multi-step security sequence to ensure the application passes Gatekeeper checks.

1.  **Code Signing**: Managed by `electron-builder`. For local testing, ad-hoc signing is forced via `--config.mac.identity=-` [apps/desktop/package.json:46-49]().
2.  **Update Config Injection**: The `afterPack` hook calls `write-app-update-config.mjs` to generate an `app-update.yml` inside the `.app` bundle.
3.  **Notarization**: Production signing and notarization are handled in GitHub Actions once Apple secrets are configured [apps/desktop/README.md:198-202](). The `notarize-app.mjs` script utilizes `@electron/notarize` [apps/desktop/electron/notarize-app.test.mjs:15-16]().

### Update Manifest Generation
The script `write-app-update-config.mjs` ensures that the `electron-updater` in the main process knows where to check for new releases [apps/desktop/scripts/write-app-update-config.mjs:1-10](). The desktop application uses `electron-updater` to track and apply updates [apps/desktop/package.json:82]().

Sources: [apps/desktop/package.json:46-49](), [apps/desktop/README.md:198-202](), [apps/desktop/electron/notarize-app.test.mjs:8-16]()

## Windows Release Pipeline

The Windows build produces an NSIS installer and supports specific output directory management for local development.

*   **Output Management**: For local Windows packaging, `run-electron-builder.mjs` generates a fresh output directory (e.g., `out/release-local-YYYY-MM-DD...`) unless running in CI [apps/desktop/scripts/run-electron-builder.mjs:51-54, 73-84]().
*   **Packaged Runner**: The `run-packaged.mjs` script is capable of locating these timestamped local release candidates by sorting by modification time [apps/desktop/scripts/run-packaged.mjs:19-48]().
*   **Installer**: Generates a standard `nsis` target for `x64` architecture [apps/desktop/package.json:50-51]().

Sources: [apps/desktop/scripts/run-electron-builder.mjs:51-84](), [apps/desktop/scripts/run-packaged.mjs:19-48](), [apps/desktop/package.json:50-51]()

## Release Channels & Updates

holaOS supports two primary release channels: `latest` (stable) and `beta` (prerelease).

### Channel Logic
The release channel is typically determined via the `release_channel` input in the CI workflow [`.github/workflows/ci.yml:32-40`]().
*   **Latest**: Default channel. Requires `prerelease` to be false [`.github/workflows/ci.yml:207-210`]().
*   **Beta**: Marked as a prerelease in GitHub [`.github/workflows/ci.yml:203-206`]().

### CI Integration
The GitHub Actions CI workflow (`.github/workflows/ci.yml`) coordinates these builds. It validates release tags against the `holaOS-YYYY.MDD.R` pattern [`.github/workflows/ci.yml:188-191`]().

**CI Release Coordination**
Title: CI Build and Distribution Logic
```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions (ci.yml)"
    participant REB as "run-electron-builder.mjs"
    participant GH as "GitHub Releases (holaOS-releases)"

    GHA->>GHA: "ensure-release (Validate Tag)"
    GHA->>REB: "Run dist:win/mac (env: HOLABOSS_RELEASE_TAG)"
    REB->>REB: "Compute Version from Tag"
    REB->>REB: "Exec electron-builder"
    REB->>GH: "Upload Installer (.exe/.dmg)"
    REB->>GH: "Upload Update Manifest (latest.yml/beta.yml)"
```
Sources: [`.github/workflows/ci.yml:166-218`](), [apps/desktop/scripts/run-electron-builder.mjs:28-36, 57-71]()

## Key Scripts & Functions

| Script / Function | File | Purpose |
| :--- | :--- | :--- |
| `versionFromReleaseTag` | `run-electron-builder.mjs` | Extracts `X.Y.Z` version from `holaOS-X.Y.Z` tags [apps/desktop/scripts/run-electron-builder.mjs:28-36](). |
| `buildLocalWindowsOutputDir` | `run-electron-builder.mjs` | Generates unique output paths for local Windows builds [apps/desktop/scripts/run-electron-builder.mjs:51-54](). |
| `localReleaseCandidates` | `run-packaged.mjs` | Finds and sorts local packaged binaries for testing [apps/desktop/scripts/run-packaged.mjs:19-48](). |
| `ensure-release` job | `.github/workflows/ci.yml` | Validates release metadata and outputs `release_sha`, `release_tag`, and `release_channel` [`.github/workflows/ci.yml:166-218`](). |

Sources: [apps/desktop/scripts/run-electron-builder.mjs:28-54](), [apps/desktop/scripts/run-packaged.mjs:19-48](), [`.github/workflows/ci.yml:166-218`]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish-linux-runtime.yml](.github/workflows/publish-linux-runtime.yml)
- [.github/workflows/publish-sdk.yml](.github/workflows/publish-sdk.yml)
- [SECURITY.md](SECURITY.md)
- [apps/desktop/README.md](apps/desktop/README.md)
- [runtime/deploy/private-linux-runtime-release-workflow.test.mjs](runtime/deploy/private-linux-runtime-release-workflow.test.mjs)

</details>



The holaOS CI/CD infrastructure manages the automated validation, packaging, and distribution of the desktop application, the portable runtime, and the developer SDKs. The pipeline is implemented primarily through GitHub Actions, utilizing a combination of matrix builds for cross-platform support and gated release workflows for production stability.

## CI Workflow Overview

The primary CI workflow is triggered on pull requests and pushes to the `main` branch, excluding documentation-only changes `[.github/workflows/ci.yml:3-11]()`. It executes a suite of parallel jobs to validate the various sub-packages of the monorepo.

### Core Validation Jobs

| Job Name | Scope | Key Commands |
| :--- | :--- | :--- |
| `desktop-typecheck` | Electron desktop shell | `bun install`, `bun run desktop:typecheck` |
| `runtime-tests` | State store & Harness host | `bun --filter=@holaboss/runtime-state-store run test`, `bun --filter=@holaboss/runtime-harness-host run test` |
| `sdk-app-sdk` | `@holaboss/app-sdk` | `bun --filter=@holaboss/app-sdk run typecheck`, `bun run test`, `bun run build` |
| `runtime-api-server` | Fastify API server | `bun --filter=@holaboss/runtime-api-server run typecheck`, `bun run test`, `bun run build` |

Sources: `[.github/workflows/ci.yml:47-165]()`

### Data Flow: Runtime Dependency Chain
The `runtime-api-server` and `runtime-tests` jobs explicitly build their dependencies within the monorepo before execution. For example, `runtime-api-server` builds `@holaboss/runtime-state-store` `[.github/workflows/ci.yml:154-155]()`, and `runtime-tests` builds both the state store and the harness host `[.github/workflows/ci.yml:93-98]()`.

## Release Lifecycle & Gates

The release process is a multi-stage pipeline triggered via `workflow_dispatch` `[.github/workflows/ci.yml:12-40]()`. It uses "gates" to ensure metadata consistency before initiating expensive cross-platform builds.

### 1. Metadata & Release Creation (`ensure-release`)
This job validates the input parameters and computes metadata for the release.
*   **Tag Validation**: Enforces the format `holaOS-YYYY.MDD.R` (e.g., `holaOS-2025.210.1`) `[.github/workflows/ci.yml:187-191]()`.
*   **Channel Enforcement**: Ensures that `beta` channel releases are marked as `prerelease` and `latest` channel releases are not `[.github/workflows/ci.yml:199-210]()`.
*   **Tag Availability**: Checks the `holaboss-ai/holaOS-releases` repository to ensure the tag is not already in use `[.github/workflows/ci.yml:221-240]()`.

### 2. Private Linux Runtime Workflow
The `publish-linux-runtime.yml` workflow provides a specialized pipeline for building the portable Linux environment.
*   **Architecture Gating**: Explicitly requires a Linux x64 runner `[.github/workflows/publish-linux-runtime.yml:122-133]()`.
*   **Bundle Assembly**: Executes `package_linux_runtime.sh` to assemble the environment and compresses it into `holaboss-runtime-linux-x64.tar.gz` `[.github/workflows/publish-linux-runtime.yml:141-144]()`.
*   **Manifest Generation**: Produces a JSON manifest containing the `sha256` checksum and `git_sha` of the build `[.github/workflows/publish-linux-runtime.yml:152-163]()`.
*   **Verification**: Uses `tar -tzf` to verify that the critical `bin/sandbox-runtime` binary exists within the generated archive `[.github/workflows/publish-linux-runtime.yml:165-167]()`.

Sources: `[.github/workflows/ci.yml:167-240]()`, `[.github/workflows/publish-linux-runtime.yml:122-181]()`, `[runtime/deploy/private-linux-runtime-release-workflow.test.mjs:10-52]()`

## Release Pipeline Architecture

The following diagram illustrates the flow from code push to distributed assets, highlighting the interaction between the core CI and the specialized runtime publishers.

**Diagram: Release Asset Flow**
```mermaid
graph TD
    Trigger["workflow_dispatch (Manual)"] --> Ensure["ensure-release Job"]
    Ensure --> Meta["Compute Release Metadata"]
    
    subgraph "Specialized Publishers"
        LinuxRuntime["publish-linux-runtime.yml"]
    end
    
    Meta -- "workflow_call" --> LinuxRuntime
    
    subgraph "Linux Runtime Pipeline"
        Pack["package_linux_runtime.sh"]
        Tar["tar -czf (Archive)"]
        Manifest["Generate Manifest JSON"]
        Verify["Verify bin/sandbox-runtime"]
    end
    
    LinuxRuntime --> Pack
    Pack --> Tar
    Tar --> Manifest
    Manifest --> Verify
    
    Verify --> Upload["Upload Release Assets"]
    Upload --> GH_Release["GitHub Release (holaOS-releases)"]
```
Sources: `[.github/workflows/ci.yml:167-218]()`, `[.github/workflows/publish-linux-runtime.yml:135-181]()`, `[runtime/deploy/private-linux-runtime-release-workflow.test.mjs:54-70]()`

## SDK Publishing Workflow

The `@holaboss/bridge`, `@holaboss/app-sdk`, and `@holaboss/ui` packages are published to npm via `.github/workflows/publish-sdk.yml`. This workflow is triggered by version tags or manual dispatch `[.github/workflows/publish-sdk.yml:3-23]()`.

### Validation and Build Steps
1.  **Resolve Package**: Extracts the package name (e.g., `bridge` or `app-sdk`) and version from the git tag or manual input `[.github/workflows/publish-sdk.yml:44-61]()`.
2.  **Verify Dist**: A custom Node.js script walks the `exports`, `main`, `module`, and `types` fields in `package.json` to ensure every referenced file actually exists in the `dist/` directory before publishing `[.github/workflows/publish-sdk.yml:142-181]()`.
3.  **Dry Run**: Executes `npm pack --dry-run` to allow manual inspection of the final tarball contents in the action logs `[.github/workflows/publish-sdk.yml:183-189]()`.
4.  **OIDC Auth**: Uses GitHub's OIDC `id-token: write` permission for secure npm publishing `[.github/workflows/publish-sdk.yml:24-26]()`.

Sources: `[.github/workflows/publish-sdk.yml:1-233]()`

## CI/CD Entity Mapping

This table associates the logical pipeline stages with the specific scripts and configurations that implement them.

| Pipeline Entity | Code Symbol / Path | Role |
| :--- | :--- | :--- |
| **Release Logic** | `ensure-release` | Validates versioning and computes release metadata `[.github/workflows/ci.yml:167]()`. |
| **Linux Packager** | `package_linux_runtime.sh` | Script that assembles the portable Linux runtime bundle `[.github/workflows/publish-linux-runtime.yml:143]()`. |
| **Asset Verifier** | `archive_listing_path` | Logic that verifies the internal structure of runtime archives `[.github/workflows/publish-linux-runtime.yml:165]()`. |
| **SDK Resolver** | `steps.resolve.outputs` | Extracts package metadata from tags like `@holaboss/ui@1.0.0` `[.github/workflows/publish-sdk.yml:45]()`. |
| **Dependency Manager** | `dependabot.yml` | Manages weekly updates for npm and GitHub Actions dependencies `[.github/dependabot.yml:1-24]()`. |

**Diagram: Build Configuration Mapping**
```mermaid
graph LR
    subgraph "CI Workflow [.github/workflows/ci.yml]"
        CI_Job["runtime-api-server"]
    end

    subgraph "Runtime Packages"
        RS["@holaboss/runtime-state-store"]
        RA["@holaboss/runtime-api-server"]
    end

    subgraph "SDK Packages"
        SDK["@holaboss/app-sdk"]
    end

    CI_Job -- "builds first" --> RS
    CI_Job -- "typechecks" --> RA
    RA -- "depends on" --> RS
    
    subgraph "SDK Publisher [.github/workflows/publish-sdk.yml]"
        Val["validate"]
        Build["build"]
        Pub["publish"]
    end

    Val -- "verifies directory" --> Build
    Build -- "runs script" --> ExportVerify["node verify-exports.js"]
    ExportVerify -- "success" --> Pub
```
Sources: `[.github/workflows/ci.yml:154-165]()`, `[.github/workflows/publish-sdk.yml:33-233]()`, `[.github/dependabot.yml:1-24]()`

---

# Page: Multi-Runtime & Isolated Launch Scripts

# Multi-Runtime & Isolated Launch Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/scripts/runtime-bundle-state.mjs](apps/desktop/scripts/runtime-bundle-state.mjs)
- [apps/desktop/scripts/runtime-bundle-state.test.mjs](apps/desktop/scripts/runtime-bundle-state.test.mjs)
- [docs/implementation_notes/multi-runtime-launch-scripts-implementation-notes.html](docs/implementation_notes/multi-runtime-launch-scripts-implementation-notes.html)
- [package.json](package.json)
- [runtime/deploy/bootstrap/shared.sh](runtime/deploy/bootstrap/shared.sh)
- [runtime/deploy/package_linux_runtime.sh](runtime/deploy/package_linux_runtime.sh)
- [runtime/deploy/package_macos_runtime.sh](runtime/deploy/package_macos_runtime.sh)
- [scripts/desktop-dev-isolated.mjs](scripts/desktop-dev-isolated.mjs)
- [scripts/isolated-runtime-launchers.mjs](scripts/isolated-runtime-launchers.mjs)
- [scripts/isolated-runtime-launchers.test.mjs](scripts/isolated-runtime-launchers.test.mjs)
- [scripts/runtime-start-isolated.mjs](scripts/runtime-start-isolated.mjs)

</details>



This page documents the scripts and utilities used to manage multiple, isolated instances of the holaOS runtime and desktop environment. These tools facilitate parallel development, automated evaluation, and testing by providing stable port allocation and filesystem isolation.

## Overview of Isolated Launchers

The core logic for managing multiple instances resides in `scripts/isolated-runtime-launchers.mjs`. This module provides the infrastructure to launch both the Electron desktop and the standalone runtime in isolated environments, ensuring that configuration, state databases, and network ports do not conflict between instances [scripts/isolated-runtime-launchers.mjs:1-18]().

### Key Environment Variables
- `HOLABOSS_MULTI_RUNTIME_HOME`: Defines the base directory for all isolated instances. Defaults to `~/.holaos` [scripts/isolated-runtime-launchers.mjs:31-31, 89-91]().
- `HOLABOSS_DESKTOP_USER_DATA_PATH`: Overrides the Electron user data directory for desktop isolation [docs/implementation_notes/multi-runtime-launch-scripts-implementation-notes.html:12-12]().
- `HB_SANDBOX_ROOT`: Sets the root directory for the runtime sandbox, containing workspace, memory, and state [runtime/deploy/bootstrap/shared.sh:22-26]().

## Implementation & Data Flow

The system uses a stable hashing mechanism to derive network ports from the instance's filesystem path. This ensures that a named instance (e.g., "feature-dev") always attempts to use the same port across restarts, while different instances are assigned unique ports within a defined range [scripts/isolated-runtime-launchers.mjs:109-118]().

### Port Allocation Ranges
| Instance Type | Start Port | Range Size |
| :--- | :--- | :--- |
| Desktop Runtime | 39160 | 2000 |
| Standalone Runtime | 42160 | 2000 |

*Sources: [scripts/isolated-runtime-launchers.mjs:26-29]()*

### Logical Flow: Isolated Desktop Launch
The `launchIsolatedDesktop` function orchestrates the startup of a secondary Electron instance [scripts/isolated-runtime-launchers.mjs:4-6]().

1. **Path Resolution**: Generates a user data path under `~/.holaos/desktop/<name>` [scripts/isolated-runtime-launchers.mjs:93-95]().
2. **Port Derivation**: Calculates a stable port for the embedded runtime based on that path [scripts/isolated-runtime-launchers.mjs:120-125]().
3. **Bundle Validation**: Checks if the runtime bundle is missing or stale using `runtimeBundleIsStale` [apps/desktop/scripts/runtime-bundle-state.mjs:164-170]().
4. **Execution**: Spawns the Electron process with `--user-data-dir` and environment overrides to point the UI at the existing dev server (defaulting to `http://localhost:5173`) [scripts/isolated-runtime-launchers.mjs:30-30, 238-245]().

### Code Entity Relationship: Launcher to Runtime
This diagram illustrates how the launcher scripts bridge the gap between high-level user commands and the low-level runtime bootstrap process.

Title: Launcher to Runtime Bootstrap Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Launch isolated runtime'" ]
        B["'Run memory evals'"]
    end

    subgraph "Code Entity Space (scripts/)"
        C["runtime-start-isolated.mjs"]
        D["isolated-runtime-launchers.mjs"]
        E["launchStandaloneRuntime()"]
    end

    subgraph "Runtime Bootstrap (runtime/deploy/)"
        F["sandbox-runtime (bash)"]
        G["shared.sh"]
        H["holaboss_runtime_prepare_roots()"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E -- "executes" --> F
    F -- "sources" --> G
    G --> H
```
*Sources: [scripts/runtime-start-isolated.mjs:1-6](), [scripts/isolated-runtime-launchers.mjs:4-6](), [runtime/deploy/package_macos_runtime.sh:174-192](), [runtime/deploy/bootstrap/shared.sh:21-46]()*

## Script Directory Reference

### Core Launchers
- **`scripts/isolated-runtime-launchers.mjs`**: The central library for path sanitization, port derivation (`stablePortForPath`), and process spawning [scripts/isolated-runtime-launchers.mjs:109-118]().
- **`scripts/desktop-dev-isolated.mjs`**: Entry point for `bun run desktop:dev:isolated`. Launches a secondary Electron shell [scripts/desktop-dev-isolated.mjs:1-6]().
- **`scripts/runtime-start-isolated.mjs`**: Entry point for `bun run runtime:start:isolated`. Launches a standalone API server [scripts/runtime-start-isolated.mjs:1-6]().

### Maintenance & Evaluation
- **`scripts/memory-eval.mjs`**: Triggered via `bun run memory:eval`, used for running automated evaluations against specific memory states [package.json:27-27]().
- **`scripts/memory-cleanup.mjs`**: Triggered via `bun run memory:cleanup`, manages the pruning of old or redundant memory entries [package.json:26-26]().
- **`scripts/sync-embedded-skills.mjs`**: Synchronizes built-in agent skills into the runtime environment.

### Development Helpers
- **`apps/desktop/scripts/runtime-bundle-state.mjs`**: Provides utilities to determine if the runtime needs rebuilding. It tracks `runtimeSourceInputs` including `runtime/api-server`, `runtime/state-store`, and `shared/` [apps/desktop/scripts/runtime-bundle-state.mjs:38-64]().
- **`runtime/deploy/bootstrap/shared.sh`**: Shell library used by the packaged runtime to initialize the environment, including `holaboss_runtime_prepare_roots` which sets up the workspace, memory, and state directories [runtime/deploy/bootstrap/shared.sh:21-46]().

## Runtime Bundling Logic

Before an isolated instance launches, the system ensures a valid runtime bundle exists in `out/runtime-<platform>`. The bundling process is handled by platform-specific scripts:
- `runtime/deploy/package_macos_runtime.sh` [runtime/deploy/package_macos_runtime.sh:1-13]()
- `runtime/deploy/package_linux_runtime.sh` [runtime/deploy/package_linux_runtime.sh:1-13]()

These scripts use an incremental cache gate based on a content hash of all source files that influence the bundle [runtime/deploy/package_macos_runtime.sh:45-80]().

Title: Runtime Bundle Dependency Graph
```mermaid
graph TD
    subgraph "Source Inputs"
        S1["runtime/api-server/src"]
        S2["runtime/state-store/src"]
        S3["runtime/harness-host/src"]
        S4["shared/"]
    end

    subgraph "Packaging Process"
        P1["build_runtime_root.mjs"]
        P2["stage_python_runtime.mjs"]
        P3["prune_packaged_tree.sh"]
    end

    subgraph "Output Bundle"
        O1["node-runtime/"]
        O2["python-runtime/"]
        O3["runtime/ (TS API)"]
        O4["package-metadata.json"]
    end

    S1 & S2 & S3 & S4 --> P1
    P1 --> O3
    P2 --> O2
    P3 --> O1 & O3
    O1 & O2 & O3 --> O4
```
*Sources: [runtime/deploy/package_macos_runtime.sh:45-80, 93-96](), [apps/desktop/scripts/runtime-bundle-state.mjs:38-64]()*

## Usage Examples

### Launching a Named Desktop Instance
To start a second desktop instance for a specific feature branch:
```bash
bun run desktop:dev:isolated -- feature-xyz
```
This creates an isolated profile at `~/.holaos/desktop/feature-xyz` [scripts/desktop-dev-isolated.mjs:22-22]().

### Launching an Evaluation Runtime
To start a runtime specifically for memory evaluations on a custom port:
```bash
bun run runtime:start:evals -- memory-evals-2 --port 43001
```
*Sources: [scripts/runtime-start-isolated.mjs:26-26]()*

---

# Page: Documentation Site (website/)

# Documentation Site (website/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/docs/content/docs/contribute/start-developing/index.mdx](website/docs/content/docs/contribute/start-developing/index.mdx)
- [website/docs/package.json](website/docs/package.json)
- [website/docs/tsconfig.json](website/docs/tsconfig.json)

</details>



The `website/` directory contains the source for the official **holaOS** documentation site. It has transitioned to a modern stack using [React Router](https://reactrouter.com/) and [Fumadocs](https://fumadocs.vercel.app/) to provide a high-performance, type-safe documentation experience. The site serves as the technical and conceptual manual for the system, bridging the "Environment Engineering" thesis with deep-dive internals for contributors.

## System Architecture

The documentation site is a React-based application deployed as a Cloudflare Worker. It leverages MDX for content, Tailwind CSS for styling, and Fumadocs for documentation primitives like search, navigation, and UI components.

### Documentation Data Flow
The following diagram maps the documentation build and deployment process to the code entities and tools involved.

**Doc Site Build & Deploy**
```mermaid
graph TD
  subgraph "Source_Space"
    MDX["MDX Content (.mdx)"]
    APP_ROUTER["app/routes.ts"]
    CONFIG["tsconfig.json"]
  end

  subgraph "Build_Space"
    RR_BUILD["'react-router build'"]
    FUMA_MDX["fumadocs-mdx"]
    VITE["vite.config.ts"]
  end

  subgraph "Deployment_Space"
    WRANGLER["wrangler (Cloudflare)"]
    ENV_INTERFACE["Env interface"]
    PROD_BUILD["build/server/index.js"]
  end

  MDX --> FUMA_MDX
  FUMA_MDX --> RR_BUILD
  APP_ROUTER --> RR_BUILD
  CONFIG --> RR_BUILD
  VITE --> RR_BUILD
  RR_BUILD --> PROD_BUILD
  PROD_BUILD --> WRANGLER
  WRANGLER --> ENV_INTERFACE
```
Sources: [website/docs/package.json:6-17](), [website/docs/package.json:25-27](), [website/docs/tsconfig.json:1-21]()

## Build & Development Configuration

The site configuration utilizes Vite and React Router's framework capabilities. It is configured for strict TypeScript compliance and uses Biome for linting and formatting.

*   **Framework**: React Router v7 (formerly Remix) [website/docs/package.json:32-32]().
*   **Documentation Engine**: Fumadocs Core and UI for MDX processing and layout [website/docs/package.json:25-27]().
*   **Styling**: Tailwind CSS v4 [website/docs/package.json:45-45]().
*   **Deployment**: Wrangler for Cloudflare Pages/Workers integration [website/docs/package.json:48-48]().

### Local Development Loops
Developers can run the documentation site locally using standard scripts. Note that the site requires Bun or Node.js for the build pipeline.

| Command | Purpose |
| --- | --- |
| `npm run dev` | Starts the React Router development server [website/docs/package.json:7-7]() |
| `npm run build` | Compiles the application for production [website/docs/package.json:6-6]() |
| `npm run types:check` | Runs type generation for routes and MDX, then executes `tsc` [website/docs/package.json:9-9]() |
| `npm run cf:types` | Generates Cloudflare Worker environment types using Wrangler [website/docs/package.json:13-13]() |

Sources: [website/docs/package.json:5-17](), [website/docs/tsconfig.json:3-21]()

## Content Structure & Components

The documentation content is primarily located in `website/docs/content/docs/`. It uses MDX to allow embedding React components within technical guides.

*   **`content/docs/contribute/`**: Contains internal developer guides, including the "Start Developing" loop [website/docs/content/docs/contribute/start-developing/index.mdx:1-113]().
*   **Search Integration**: Powered by `fumadocs-core`, providing a performant search index for technical symbols and prose [website/docs/package.json:25-25]().

### Bridging Natural Language to Code
The documentation serves to link conceptual terminology to the actual file structure and development commands.

**Concept to Code Mapping**
```mermaid
graph LR
  subgraph "Natural_Language_Concepts"
    DEV_LOOP["Development Loop"]
    RUNTIME_BUNDLE["Runtime Bundle"]
    APP_SDK["App SDK"]
  end

  subgraph "Code_Entity_Space"
    DESKTOP_DEV["'npm run desktop:dev'"]
    PREPARE_SCRIPT["prepare-runtime-local.mjs"]
    SDK_SCRIPT["ensure-app-sdk.mjs"]
  end

  DEV_LOOP --> DESKTOP_DEV
  RUNTIME_BUNDLE --> PREPARE_SCRIPT
  APP_SDK --> SDK_SCRIPT
```
Sources: [website/docs/content/docs/contribute/start-developing/index.mdx:12-36](), [website/docs/content/docs/contribute/start-developing/index.mdx:99-107]()

## Contributing to Docs

Documentation is treated as code with a strict verification pipeline:
1.  **MDX Standards**: Content is written in `.mdx` files under the `content/` directory.
2.  **Type Safety**: The `types:check` script ensures that MDX content and React components are correctly typed [website/docs/package.json:9-9]().
3.  **Formatting**: Biome is used to maintain consistent code style across the documentation source [website/docs/package.json:11-12]().
4.  **Deployment**: Preview and production deployments are managed via Wrangler to Cloudflare [website/docs/package.json:14-16]().

---

## Child Pages

### [holaOS Concepts Documentation](#6.1)
Maps the conceptual documentation (Environment Engineering, Workspace Model, Memory) to the underlying architectural decisions in the `runtime/` and `harness/` packages. For details, see [holaOS Concepts Documentation](#6.1).

### [Build-on-holaOS Developer Docs](#6.2)
Detailed mapping of developer-facing guides to source code, covering Runtime APIs, Desktop Internals, and the App/Bridge SDKs. For details, see [Build-on-holaOS Developer Docs](#6.2).

---

# Page: holaOS Concepts Documentation

# holaOS Concepts Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/docs/content/docs/contribute/start-developing/index.mdx](website/docs/content/docs/contribute/start-developing/index.mdx)
- [website/docs/package.json](website/docs/package.json)
- [website/docs/tsconfig.json](website/docs/tsconfig.json)

</details>



This page provides a technical mapping of the **holaOS** environment model to its implementation within the codebase. It covers the core thesis of environment engineering, the workspace filesystem contract, the agent harness execution boundary, and the multi-layered memory system.

## System Architecture & Environment Engineering

The core thesis of holaOS is **Environment Engineering**: the separation of a durable environment contract from a swappable execution subsystem (the harness). This ensures that workspace structure, memory, and capabilities remain consistent even if the underlying AI model or executor changes.

### Natural Language to Code Entity Mapping: Overview

The following diagram bridges conceptual system layers to their primary code implementations and local development loops.

```mermaid
graph TD
    subgraph "Operator Space (Desktop)"
        UI["AppShell.tsx"]
        Main["electron/main.ts"]
        DevLoop["npm run desktop:dev"]
    end

    subgraph "Environment Layer (Runtime)"
        RT_API["runtime/api-server/src/app.ts"]
        State["runtime/state-store (SQLite)"]
        Bundle["desktop/out/runtime-platform"]
        Watch["watch-runtime-bundle.mjs"]
    end

    subgraph "Execution Boundary (Harness)"
        H_Host["runtime/harness-host/src/index.ts"]
        Pi_H["runtime/harness-host/src/pi.ts"]
        Registry["harness-registry.ts"]
    end

    UI -- "IPC Bridge" --> Main
    Main -- "HTTP Localhost (Port 5160)" --> RT_API
    RT_API -- "Reads/Writes" --> State
    Watch -- "Polls" --> RT_API
    DevLoop -- "Triggers" --> Watch
    RT_API -- "Invokes via Registry" --> H_Host
    H_Host -- "Dispatches" --> Pi_H
```
**Sources:** [website/docs/content/docs/contribute/start-developing/index.mdx:8-17](), [website/docs/content/docs/contribute/start-developing/index.mdx:85-90](), [website/docs/content/docs/contribute/start-developing/index.mdx:99-106]()

## The Workspace Model

A **Workspace** is the primary unit of work and environment artifact. It is defined by a specific directory structure that separates human-authored policy from runtime-generated state.

### Filesystem Layout and Code Roles

| Path | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `workspace.yaml` | Root runtime plan | Defines applications, skills, and commands. |
| `AGENTS.md` | Standing Policy | Durable workspace ledger for stable instructions and facts. |
| `apps/` | Capability Modules | Local workspace-specific application extensions. |
| `.holaboss/` | Internal State | Hidden directory for runtime-owned state and metadata. |
| `skills/` | Instruction Packs | Reusable situational workflows and instruction sets. |

**Sources:** [website/docs/content/docs/contribute/start-developing/index.mdx:8-9]()

## Development & Runtime Lifecycle

The runtime is packaged as a standalone bundle that the desktop application consumes. During development, the system uses a sophisticated staging and watching mechanism to ensure the UI and runtime remain in sync.

### Runtime Staging Pipeline

```mermaid
graph TD
    Source["runtime/ source tree"]
    Packager["runtime/deploy/package_platform_runtime"]
    Staged["desktop/out/runtime-platform"]
    Metadata["package-metadata.json"]
    Electron["Electron Main Process"]

    Source -- "npm run desktop:prepare-runtime:local" --> Packager
    Packager -- "Stages" --> Staged
    Staged -- "Contains" --> Metadata
    Electron -- "Spawns" --> Staged
```

### Key Development Scripts
- `desktop/scripts/ensure-runtime-bundle.mjs`: Validates that the staged runtime is fresh enough for the current source [website/docs/content/docs/contribute/start-developing/index.mdx:33-36]().
- `desktop/scripts/watch-runtime-bundle.mjs`: Polls source paths (api-server, state-store, harness-host) and rebuilds the bundle on change [website/docs/content/docs/contribute/start-developing/index.mdx:40-50]().
- `desktop/scripts/runtime-bundle-state.mjs`: The source-of-truth list of files that determine if a runtime bundle is stale [website/docs/content/docs/contribute/start-developing/index.mdx:52-62]().

**Sources:** [website/docs/content/docs/contribute/start-developing/index.mdx:19-50](), [website/docs/content/docs/contribute/start-developing/index.mdx:99-106]()

## Network & Port Configuration

The system uses specific ports to manage communication between the desktop shell and the embedded or standalone runtime.

| Context | Default Port | Notes |
| :--- | :--- | :--- |
| Embedded Desktop Runtime | `5160` | Used instead of 5060 to avoid Node.js fetch blocks [website/docs/content/docs/contribute/start-developing/index.mdx:85-86](). |
| Packaged Standalone Runtime | `8080` | Default unless `SANDBOX_AGENT_BIND_PORT` is overridden [website/docs/content/docs/contribute/start-developing/index.mdx:87](). |
| Direct API Server (`index.mjs`) | `3060` | Default unless `SANDBOX_RUNTIME_API_PORT` is set [website/docs/content/docs/contribute/start-developing/index.mdx:88](). |
| Vite Renderer (Dev) | `5173` | Standard Vite port cleared by `kill-port` during `predev` [website/docs/content/docs/contribute/start-developing/index.mdx:31](). |

**Sources:** [website/docs/content/docs/contribute/start-developing/index.mdx:83-95]()

## Documentation System

The documentation site is built using **Fumadocs** and **React Router**, providing a modern MDX-based developer experience.

- **Framework**: React Router v7 with Vite [website/docs/package.json:22-47]().
- **Content Engine**: Fumadocs for MDX processing and UI components [website/docs/package.json:25-27]().
- **Styling**: Tailwind CSS v4 [website/docs/package.json:45]().
- **Deployment**: Targeted for Cloudflare Pages via Wrangler [website/docs/package.json:13-16]().

**Sources:** [website/docs/package.json:1-50](), [website/docs/tsconfig.json:1-22]()

---

# Page: Build-on-holaOS Developer Docs

# Build-on-holaOS Developer Docs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASING.md](RELEASING.md)
- [sdk/app-sdk/README.md](sdk/app-sdk/README.md)
- [sdk/app-sdk/package.json](sdk/app-sdk/package.json)
- [sdk/runtime-client/src/request.ts](sdk/runtime-client/src/request.ts)
- [website/docs/content/docs/build/apps/troubleshooting.mdx](website/docs/content/docs/build/apps/troubleshooting.mdx)
- [website/docs/content/docs/contribute/desktop/model-configuration.mdx](website/docs/content/docs/contribute/desktop/model-configuration.mdx)
- [website/docs/content/docs/contribute/start-developing/from-source.mdx](website/docs/content/docs/contribute/start-developing/from-source.mdx)
- [website/docs/content/docs/contribute/start-developing/index.mdx](website/docs/content/docs/contribute/start-developing/index.mdx)
- [website/docs/content/docs/getting-started/quick-start.mdx](website/docs/content/docs/getting-started/quick-start.mdx)

</details>



This page provides a technical map for developers working within the `holaOS` codebase or building extensions for it. It bridges the conceptual documentation found in the `website/docs/docs/build-on-holaos/` directory with the actual implementation across the `runtime/`, `desktop/`, and `sdk/` packages.

## Runtime Architecture & APIs

The `holaOS` runtime is a portable service that manages workspace execution, agent sessions, and the state store. It can be embedded within the Electron desktop shell or deployed as a standalone service [website/docs/content/docs/contribute/start-developing/index.mdx:8-10]().

### API Server Surface
The runtime exposes a Fastify-based HTTP server [website/docs/content/docs/contribute/start-developing/index.mdx:85-88](). The port varies by environment:
*   **Embedded (Desktop):** `127.0.0.1:5160` [website/docs/content/docs/build/apps/troubleshooting.mdx:33-33](). Note that `5160` is used because Node's fetch stack blocks `5060` [website/docs/content/docs/build/apps/troubleshooting.mdx:39-39]().
*   **Standalone/Direct:** `127.0.0.1:3060` [website/docs/content/docs/build/apps/troubleshooting.mdx:63-63]().
*   **Packaged/Deploy:** `0.0.0.0:8080` [website/docs/content/docs/build/apps/troubleshooting.mdx:62-62]().

The server orchestrates background workers, including the `RuntimeQueueWorker` for session inputs and the `RuntimeAppLifecycleExecutor` for workspace applications [website/docs/content/docs/contribute/start-developing/index.mdx:14-17]().

### State Store Implementation
The runtime manages persistence via SQLite databases [website/docs/content/docs/build/apps/troubleshooting.mdx:131-140]():
1.  **Host State (`host-state.db`):** Global registry of workspaces and user profiles [website/docs/content/docs/build/apps/troubleshooting.mdx:139-139]().
2.  **Control Plane (`control-plane.db`):** Manages higher-level orchestration and managed sessions [website/docs/content/docs/build/apps/troubleshooting.mdx:140-140]().
3.  **Runtime State (`runtime.db`):** Scoped to each workspace under `.holaboss/state/`, containing session history and memory [website/docs/content/docs/build/apps/troubleshooting.mdx:141-141]().

**Data Flow: From Request to State**

```mermaid
graph TD
    subgraph "API Server [runtime/api-server]"
        R["Incoming Request"] --> H["Fastify Route Handler"]
    end

    subgraph "State Store [runtime/state-store]"
        H --> SS["RuntimeStateStore Class"]
        SS --> DB[("runtime.db (SQLite)")]
        SS --> CP[("host-state.db")]
    end

    subgraph "Worker Layer"
        H --> QW["RuntimeQueueWorker"]
        QW --> CLAIM["Claim Session Input"]
    end

    CLAIM --> EX["ts-runner.ts"]
```
Sources: [website/docs/content/docs/build/apps/troubleshooting.mdx:131-141](), [website/docs/content/docs/contribute/start-developing/index.mdx:106-107]()

## Run Compilation & Execution

Before an agent executes, the runtime "compiles" a plan from workspace configuration files [website/docs/content/docs/contribute/start-developing/index.mdx:8-10]().

### The Compilation Pipeline
1.  **Plan Compilation:** The runtime reads `workspace.yaml` and app manifests to generate a runtime plan [website/docs/content/docs/build/apps/troubleshooting.mdx:131-137]().
2.  **Context Projection:** Transforms the plan into an agent runtime configuration, resolving model providers and system prompt layers from `AGENTS.md` [website/docs/content/docs/build/apps/troubleshooting.mdx:131-136]().
3.  **Harness Execution:** The `ts-runner` spawns the harness process with the compiled configuration [website/docs/content/docs/contribute/start-developing/index.mdx:14-17]().

**Execution Logic Bridge**

```mermaid
graph LR
    subgraph "Authored Space (Filesystem)"
        W["workspace.yaml"]
        AM["AGENTS.md"]
    end

    subgraph "Compiler [runtime/api-server]"
        W --> CP["compileWorkspaceRuntimePlan()"]
        AM --> CP
    end

    subgraph "Projection [runtime/api-server]"
        CP --> PARC["projectAgentRuntimeConfig()"]
        PARC --> ARC["AgentRuntimeConfig"]
    end

    subgraph "Harness Space [runtime/api-server]"
        ARC --> HH["runTsRunnerCli()"]
        HH --> PH["Spawn Harness Process"]
    end
```
Sources: [website/docs/content/docs/build/apps/troubleshooting.mdx:131-137](), [website/docs/content/docs/contribute/start-developing/index.mdx:58-62]()

## Model Configuration & Proxy

The runtime resolves model settings from `runtime-config.json`, environment variables, and built-in defaults [website/docs/content/docs/contribute/desktop/model-configuration.mdx:110-113]().

*   **Model Proxy:** By default, requests use the `holaboss_proxy` for managed setups [website/docs/content/docs/contribute/desktop/model-configuration.mdx:23-23]().
*   **Direct Providers:** The runtime supports direct connections to `openai_compatible`, `anthropic_native`, `openrouter`, `gemini`, and `ollama` [website/docs/content/docs/contribute/desktop/model-configuration.mdx:21-28]().
*   **Reasoning Effort:** Selected in the chat composer and passed as `thinking_value` to the `/api/v1/agent-sessions/queue` endpoint [website/docs/content/docs/contribute/desktop/model-configuration.mdx:63-70]().

## App Development & SDKs

Workspace apps are runtime-managed services extending agent capabilities via MCP [website/docs/content/docs/build/apps/troubleshooting.mdx:99-101]().

### App SDK (@holaboss/app-sdk)
The `app-sdk` is a generated TypeScript client using Kubb [sdk/app-sdk/README.md:5-5]().
*   **Core:** Non-React consumers and Electron main/preload [sdk/app-sdk/README.md:25-25]().
*   **React:** TanStack Query hooks for UIs [sdk/app-sdk/README.md:26-26]().
*   **Zod:** Runtime validation schemas [sdk/app-sdk/README.md:27-27]().

### App Lifecycle & Manifest
The runtime manages apps based on `apps/<app-id>/app.runtime.yaml` [website/docs/content/docs/build/apps/troubleshooting.mdx:99-99]():
*   **Setup/Start:** Declares lifecycle commands for the runtime to execute [website/docs/content/docs/build/apps/troubleshooting.mdx:99-99]().
*   **Health:** Runtime monitors apps via `/api/v1/apps/ports` and MCP path resolution [website/docs/content/docs/build/apps/troubleshooting.mdx:100-101]().
*   **Troubleshooting:** Per-app logs are available via `GET /api/v1/apps/<app_id>/setup-log` [website/docs/content/docs/build/apps/troubleshooting.mdx:107-108]().

| Component | Path / Reference | Role |
| --- | --- | --- |
| **App SDK** | `sdk/app-sdk` | Generated OpenAPI client and React hooks [sdk/app-sdk/package.json:4-4]() |
| **Runtime Client** | `sdk/runtime-client` | Low-level fetch wrapper with retry logic [sdk/runtime-client/src/request.ts:209-213]() |
| **App Manifest** | `app.runtime.yaml` | Declares setup, start, and MCP tools [website/docs/content/docs/build/apps/troubleshooting.mdx:99-101]() |

Sources: [sdk/app-sdk/README.md:23-29](), [sdk/runtime-client/src/request.ts:56-75](), [website/docs/content/docs/build/apps/troubleshooting.mdx:99-108]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/images/banner.png](docs/images/banner.png)
- [docs/images/control-panel.png](docs/images/control-panel.png)
- [docs/images/desktop-workspace.png](docs/images/desktop-workspace.png)
- [docs/images/marketplace.png](docs/images/marketplace.png)
- [docs/images/mem-tree.png](docs/images/mem-tree.png)
- [runtime/api-server/src/agent-capability-registry.test.ts](runtime/api-server/src/agent-capability-registry.test.ts)
- [runtime/api-server/src/agent-capability-registry.ts](runtime/api-server/src/agent-capability-registry.ts)
- [runtime/api-server/src/agent-runtime-prompt.test.ts](runtime/api-server/src/agent-runtime-prompt.test.ts)
- [runtime/api-server/src/agent-runtime-prompt.ts](runtime/api-server/src/agent-runtime-prompt.ts)
- [runtime/api-server/src/app.test.ts](runtime/api-server/src/app.test.ts)
- [runtime/api-server/src/app.ts](runtime/api-server/src/app.ts)
- [runtime/api-server/src/claimed-input-executor.test.ts](runtime/api-server/src/claimed-input-executor.test.ts)
- [runtime/api-server/src/claimed-input-executor.ts](runtime/api-server/src/claimed-input-executor.ts)
- [runtime/api-server/src/main-session-event-worker.test.ts](runtime/api-server/src/main-session-event-worker.test.ts)
- [runtime/api-server/src/main-session-event-worker.ts](runtime/api-server/src/main-session-event-worker.ts)
- [runtime/api-server/src/runtime-agent-tools.test.ts](runtime/api-server/src/runtime-agent-tools.test.ts)
- [runtime/api-server/src/runtime-agent-tools.ts](runtime/api-server/src/runtime-agent-tools.ts)
- [runtime/api-server/src/session-checkpoint.test.ts](runtime/api-server/src/session-checkpoint.test.ts)
- [runtime/api-server/src/session-checkpoint.ts](runtime/api-server/src/session-checkpoint.ts)
- [runtime/harness-host/src/pi.test.ts](runtime/harness-host/src/pi.test.ts)
- [runtime/harness-host/src/pi.ts](runtime/harness-host/src/pi.ts)
- [runtime/harnesses/src/model-routing.ts](runtime/harnesses/src/model-routing.ts)
- [runtime/harnesses/src/runtime-agent-tools.ts](runtime/harnesses/src/runtime-agent-tools.ts)
- [runtime/harnesses/src/runtime-capability-tools.ts](runtime/harnesses/src/runtime-capability-tools.ts)
- [runtime/harnesses/src/runtime-tool-capability-client.ts](runtime/harnesses/src/runtime-tool-capability-client.ts)
- [runtime/state-store/src/store.test.ts](runtime/state-store/src/store.test.ts)
- [runtime/state-store/src/store.ts](runtime/state-store/src/store.ts)

</details>



This glossary defines the core technical terms, domain concepts, and architectural components of the holaOS codebase. It serves as a reference for developers to understand the specific vocabulary used in code comments, variable names, and documentation.

## Core System Entities

### Workspace
The primary unit of isolation and data ownership in holaOS. A workspace is a directory containing the agent's environment, including its configuration (`workspace.yaml`), files, apps, and local state.
*   **Code Pointer:** [runtime/state-store/src/store.ts:133-158]() (WorkspaceRecord definition), [runtime/state-store/src/store.ts:31-45]() (Identity and filesystem markers).
*   **Implementation:** Workspaces are represented in the database via `WorkspaceRecord`. They are identified on the filesystem by a hidden `.holaboss/state/workspace_id` file [runtime/state-store/src/store.test.ts:44-46]().

### Runtime
The portable execution engine that powers holaOS. It consists of an API server, a state store (SQLite), and the agent harness. It can run embedded within the Electron app or as a standalone service.
*   **Code Pointer:** [runtime/api-server/src/app.ts:212-250]() (BuildRuntimeApiServerOptions), [runtime/api-server/src/app.ts:1145-1170]() (Server bootstrap).
*   **Implementation:** Managed as a background process. It handles queue workers (`RuntimeQueueWorker`), cron jobs (`RuntimeCronWorker`), and the evolution pipeline (`RuntimeEvolveWorker`) [runtime/api-server/src/app.ts:42-61]().

### Agent Harness
The stable execution boundary where LLMs interact with tools, skills, and the environment. It abstracts specific model implementations from the operational logic.
*   **Code Pointer:** [runtime/harness-host/src/pi.ts:120-127]() (PiSessionHandle), [runtime/api-server/src/claimed-input-executor.ts:31-35]() (Harness adapter resolution).
*   **Implementation:** The primary harness is `pi` (based on `pi-coding-agent`), which manages tool definitions, MCP bindings, and session state [runtime/harness-host/src/pi.ts:17-39]().

### Operator Surface
The UI area where a user (Operator) or an Agent can interact with the system. Surfaces include the Browser, Editor, and App Surfaces.
*   **Code Pointer:** [runtime/api-server/src/agent-runtime-prompt.ts:30-44]() (AgentOperatorSurfaceContext).

## Execution & Memory Concepts

### Turn
A single cycle of agent execution, beginning with an input (user message or cron trigger) and ending with a result.
*   **Code Pointer:** [runtime/api-server/src/claimed-input-executor.ts:15-18]() (processClaimedInput), [runtime/api-server/src/claimed-input-executor.ts:63-68]() (Turn output capture).

### Session Context Compression (Compaction)
A safety mechanism that summarizes old conversation history to stay within LLM context limits while preserving goals and progress.
*   **Code Pointer:** [runtime/api-server/src/session-checkpoint.ts:44-58]() (Compaction logic), [runtime/harness-host/src/pi.ts:209-211]() (Context window thresholds).
*   **Implementation:** Uses a `SessionManager` to perform "Safe Session Compaction," merging structured checkpoints back into the live session [runtime/api-server/src/claimed-input-executor.test.ts:141-178]().

### Evolve
A background process where the system analyzes past turns to promote useful patterns into "Skills" or permanent memory.
*   **Code Pointer:** [runtime/api-server/src/evolve-worker.ts:48-50]() (RuntimeEvolveWorker), [runtime/api-server/src/evolve.ts:51-52]().

### Skill
A reusable, structured prompt or tool definition stored as Markdown within the workspace, often generated by the Evolve process.
*   **Code Pointer:** [runtime/api-server/src/claimed-input-executor.ts:74-77]() (resolveWorkspaceSkills), [runtime/api-server/src/claimed-input-executor.test.ts:124-139]() (Skill fixture creation).

## Technical Jargon & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **MCP** | Model Context Protocol. A standard for connecting AI models to data sources and tools. | [runtime/api-server/src/app.ts:149-151]() |
| **RAG** | Retrieval-Augmented Generation. Used to recall local workspace facts into the agent's prompt. | [README.md:49-50]() |
| **Lab** | A temporary "draft" workspace used for onboarding or isolated task experimentation. | [runtime/state-store/src/store.test.ts:68-90]() |
| **Teammate** | A specialized agent persona with specific capabilities (e.g., "General", "Research"). | [runtime/state-store/src/store.ts:38-59]() |
| **Proposal** | A suggested change to memory or a task that requires user approval. | [runtime/api-server/src/app.ts:26-28]() |

## Architectural Mapping

### Natural Language to Code Entity Space: Execution Pipeline
This diagram bridges high-level concepts of "running a task" to the specific classes and files that handle them.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["'Run an Agent Task'"]
        B["'Save Progress'"]
        C["'Call a Tool'"]
    end

    subgraph "Code Entity Space"
        A1["claimed-input-executor.ts"]
        A2["processClaimedInput()"]
        B1["session-checkpoint.ts"]
        B2["RuntimeStateStore.db"]
        C1["runtime-agent-tools.ts"]
        C2["McpServerDefinition"]
    end

    A --> A1
    A1 --> A2
    B --> B1
    B1 --> B2
    C --> C1
    C1 --> C2
```
**Sources:** [runtime/api-server/src/claimed-input-executor.ts:15-23](), [runtime/api-server/src/session-checkpoint.ts:1-20](), [runtime/api-server/src/runtime-agent-tools.ts:32-35]().

### Natural Language to Code Entity Space: System Services
This diagram maps core system capabilities to the internal services that implement them.

```mermaid
graph LR
    subgraph "System Capability"
        S1["'Auto-fetch Data'"]
        S2["'Run Apps'"]
        S3["'Search Web'"]
    end

    subgraph "Code Entity Space"
        C1["RuntimeIntegrationContextAutofetchWorker"]
        C2["RuntimeAppLifecycleExecutor"]
        C3["DesktopBrowserToolService"]
        D1["integrations.ts"]
        D2["app-lifecycle-worker.ts"]
    end

    S1 --> C1
    C1 --> D1
    S2 --> C2
    C2 --> D2
    S3 --> C3
```
**Sources:** [runtime/api-server/src/app.ts:138-140](), [runtime/api-server/src/app.ts:97-99](), [runtime/api-server/src/app.ts:116-119]().

## Component Definitions

### Runtime API Server (`app.ts`)
The Fastify-based entry point for the runtime. It coordinates all background workers and provides the REST/WebSocket interface for the Desktop app.
*   **Code Pointer:** [runtime/api-server/src/app.ts:10-40]().

### State Store (`RuntimeStateStore`)
The persistence layer. It manages two SQLite databases: `host-state.db` for global metadata and `runtime.db` (per workspace) for session-specific data.
*   **Code Pointer:** [runtime/state-store/src/store.ts:15-30]().

### Agent Prompt Composer (`agent-runtime-prompt.ts`)
The logic responsible for assembling the system prompt, context messages, and capability policies into a final payload for the LLM.
*   **Code Pointer:** [runtime/api-server/src/agent-runtime-prompt.ts:138-145]() (AgentPromptComposition).

### App Lifecycle Executor (`app-lifecycle-worker.ts`)
Manages the lifecycle of workspace apps (Dashboard, Automations), including setup, health checks, and port allocation.
*   **Code Pointer:** [runtime/api-server/src/app.ts:92-99]().

**Sources:** [runtime/api-server/src/app.ts:1-150](), [runtime/state-store/src/store.ts:1-100](), [runtime/api-server/src/claimed-input-executor.ts:1-100](), [runtime/harness-host/src/pi.ts:1-100]().