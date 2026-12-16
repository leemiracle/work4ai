<!-- source: DeepWiki mcp.deepwiki.com · repo holaboss-ai/holaOS · page 1 holaOS Overview · fetched 2026-11-16 -->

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

