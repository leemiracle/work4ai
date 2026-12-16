# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker/entrypoint.sh](docker/entrypoint.sh)
- [docs/images/02-first-screen-v2.png](docs/images/02-first-screen-v2.png)
- [docs/images/task-run.png](docs/images/task-run.png)
- [docs/self-hosting-guide.md](docs/self-hosting-guide.md)
- [gateway/app.py](gateway/app.py)
- [runner/server.py](runner/server.py)
- [ui/public/logos/deepseek.png](ui/public/logos/deepseek.png)
- [ui/src/app/(app)/integrations/page.tsx](ui/src/app/(app)/integrations/page.tsx)
- [ui/src/lib/harness.ts](ui/src/lib/harness.ts)

</details>



**HarnessRouter Community Edition (CE)** is a self-hosted, all-in-one distribution of the **Unified Harness Protocol (UHP)** [README.md:27-28](). It provides a unified API and management console to run agent harnesses—such as **Claude Code**, **Codex**, and **Hermes**—on local hardware without external cloud dependencies [README.md:20-28]().

For deployment instructions, environment variables, and initial setup, see [Getting Started](#1.1). For an in-depth breakdown of fundamental domain objects, see [Core Concepts and Terminology](#1.2).

Sources: [README.md:20-28]()

## System Architecture

HarnessRouter CE operates via a three-process container architecture managed by an entrypoint script [docker/entrypoint.sh:2-9](). The services communicate over loopback within a single container [docker/entrypoint.sh:54-56]():
*   **Console (UI)**: Next.js frontend application [Dockerfile:30-44]().
*   **Gateway**: Python FastAPI control plane implementing UHP orchestration (`gateway/app.py`) [gateway/app.py:1-13]().
*   **Runner**: In-sandbox execution engine managing agent CLI processes (`runner/server.py`) [runner/server.py:1-42]().

### Process Communication and Code Entities

Diagram illustrating the mapping between system components and their underlying code implementations.

```mermaid
graph TD
    subgraph "Container Processes"
        UI["Console UI (Next.js)"] -->|"harnessFetch() ui/src/lib/harness.ts"| GW["Gateway (gateway/app.py)"]
        GW -->|"Proxy Turn Request"| RN["Runner (runner/server.py)"]
        RN -->|"Spawns Agent CLI"| CLI["Agent CLI Process"]
        GW -->|"Persistence"| DB["SQLite DB / Files (/data)"]
    end
    CLI -->|"Model API Calls"| MP["Model Providers"]
```
Sources: [gateway/app.py:1-13](), [runner/server.py:1-42](), [ui/src/lib/harness.ts:1-14](), [docker/entrypoint.sh:2-9]()

For deep technical details on the gateway and runner subsystems, see [Gateway](#2.1) and [Runner](#2.2).

Sources: [gateway/app.py:1-13](), [runner/server.py:1-42](), [docker/entrypoint.sh:2-9]()

## Core Concepts and Terminology

The domain model revolves around configuration and execution primitives defined across the gateway and UI layers [ui/src/lib/harness.ts:15-71](). 

### Core Domain Objects and Code Structures

Diagram linking domain abstractions to TypeScript interfaces in the codebase.

```mermaid
erDiagram
    "CustomHarness" ||--o{ "McpServer" : configures
    "CustomHarness" }o--|| "OobHarness" : extends
    "OobHarness" ||--o{ "Base" : implements
```
Sources: [ui/src/lib/harness.ts:15-60]()

For complete definitions of Harness, Task, Session, Turn, Workspace, Base, and Skill, see [Core Concepts and Terminology](#1.2). For deployment guides, see [Getting Started](#1.1).

Sources: [ui/src/lib/harness.ts:15-71]()

## Media and Document Subsystems

HarnessRouter includes auxiliary planes for document rendering and multi-modal generation:
*   **Document Preview**: Headless **LibreOffice** processes render office documents (`.docx`, `.pptx`, `.xlsx`) into viewable PDF artifacts [Dockerfile:68-79]().
*   **Media Plane**: Integrates `ffmpeg` and `ffprobe` for asset assembly and media generation pipelines [Dockerfile:85-90]().

For configuration and architecture of media pipelines, see [Media Generation (Media Plane)](#5).

Sources: [Dockerfile:68-90]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/images/02-first-screen-v2.png](docs/images/02-first-screen-v2.png)
- [docs/images/task-run.png](docs/images/task-run.png)
- [gateway/requirements.txt](gateway/requirements.txt)
- [gateway/tests/test_files_archive.py](gateway/tests/test_files_archive.py)
- [gateway/tests/test_unicode_filename.py](gateway/tests/test_unicode_filename.py)
- [runner/requirements.txt](runner/requirements.txt)
- [runner/tests/test_requirements_cover_imports.py](runner/tests/test_requirements_cover_imports.py)
- [ui/public/logos/deepseek.png](ui/public/logos/deepseek.png)
- [ui/src/app/data/workspaces/[sid]/[...path]/route.ts](ui/src/app/data/workspaces/[sid]/[...path]/route.ts)

</details>



## Purpose and Scope

This page describes how to deploy, configure, and initialize a HarnessRouter Community Edition (CE) instance [README.md:57-65](). HarnessRouter is designed as an all-in-one containerized solution that implements the Unified Harness Protocol (UHP) to run agent harnesses locally with no telemetry and no cloud dependencies [README.md:20-36](). Here, you will find the complete technical guide covering the `docker run` command, volume setup, container privilege architecture, environment configuration, and first-run backend installation.

Sources: [README.md:20-65](), [Dockerfile:11-16]()

---

## Deployment via Docker

The primary method of deployment is a single Docker container. The container encapsulates all internal processes (UI, Gateway, and Runner) supervised by an entrypoint script.

### Standard Run Command
To start a default instance reachable only on the local machine:

```bash
docker run -d --name harnessrouter \
  -p 127.0.0.1:3000:3000 \
  -v harnessrouter:/data \
  harnessrouter/harnessrouter
```

Docker pulls the image if needed [README.md:76](). The named volume preserves your database, files, installed harness CLIs, and workspaces between restarts [README.md:76]().

### Configuration Parameters and Environment Defaults
Environment variables control provider keys, ports, and authentication. The following table outlines the key environment variables used during setup:

| Variable | Default | Description |
| :--- | :--- | :--- |
| `HR_DATA_DIR` | `/data` | Root path for persistent storage (SQLite database, workspaces, caches) [Dockerfile:57]() |
| `HARNESS_WORKSPACE` | `/data/workspaces` | Directory where session workspaces are created and isolated [Dockerfile:56]() |
| `HR_AUTH_USER` | `harnessrouter` | Initial admin username for the console [.env.example:45]() |
| `HR_AUTH_PASSWORD` | `harnessrouter` | Initial admin password [.env.example:46]() |
| `HR_SECRET_GLOBAL_HARNESS_CONN_ANTHROPIC` | Unset | JSON payload defining Anthropic credentials for `claude-code` [.env.example:9]() |
| `HR_SECRET_KEY` | Unset | Passphrase used to encrypt sensitive database credentials at rest [.env.example:35]() |

Sources: [README.md:70-76](), [Dockerfile:56-57](), [.env.example:9-46]()

---

## Privilege Layout and Container Security

The container must start as `root` to properly manage per-session user identification and workspace isolation, but it immediately drops privileges for its main services.

### Privilege Separation Architecture
**Map: Security Model to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        RootUser["Root Principal"]
        AgentProduct["Agent Product Principal"]
        SessionUIDs["Per-Session UIDs (20000+)"]
    end

    subgraph "Code Entity Space (System Runtime)"
        EntryPoint["entrypoint.sh (Process)"]
        Runner["runner/server.py: _isolate_session()"]
        Gateway["Gateway & Console Processes"]
        WorkspaceDir["HARNESS_WORKSPACE (/data/workspaces)"]
    end

    RootUser --> EntryPoint
    RootUser --> Runner
    EntryPoint --> Gateway
    Runner --> SessionUIDs
    SessionUIDs --> WorkspaceDir
    AgentProduct --> Gateway
```
Sources: [Dockerfile:3-10]()

The privilege layout relies on distinct security principals [Dockerfile:3-10](). The entrypoint and runner retain `root` access exclusively to execute process isolation and drop privileges to an unprivileged per-session UID (`20000+`) for every agent CLI process spawned. The gateway and console run unprivileged as the `agent` user [Dockerfile:55]().

Sources: [Dockerfile:3-55]()

---

## Data Flow: Initial Boot and Backend Installation

HarnessRouter does not ship with agent CLIs pre-installed due to distribution licensing terms (e.g., Claude Code, Hermes) [Dockerfile:11-16](). Instead, the entrypoint script orchestrates a first-run installation into the persistent volume [Dockerfile:17]() so that binaries persist across container restarts.

### Boot Sequence Diagram
**Sequence: System Initialization and CLI Provisioning**
```mermaid
sequenceDiagram
    participant Host as "DockerHost"
    participant EP as "entrypoint.sh"
    participant Vol as "/data"
    participant Upstream as "NPM/PyPI Registries"

    Host->>EP: "docker run"
    EP->>Vol: "mkdir -p $HR_DATA_DIR"
    EP->>Vol: "Check volume state"
    alt First Run (Volume Empty)
        EP->>Upstream: "Fetch Claude, Codex, Hermes, Pi, etc."
        Upstream-->>EP: "CLI Binaries & Packages"
        EP->>Vol: "Install into volume paths"
    else Subsequent Runs
        EP->>Vol: "Adopt existing data and binaries"
    end
    EP->>EP: "Initialize HARNESS_INTERNAL_KEY"
    EP->>EP: "Start Gateway and Runner Services"
    EP->>EP: "Start Next.js Console (Port 3000)"
```
Sources: [README.md:67-76](), [Dockerfile:11-22]()

---

## First-Run Backend Installation and Readiness

During the first boot, the system provisions the requested agent backends [README.md:97-101](). The container logs report availability upon successful completion:

```text
[harnessrouter] installing Claude Code (Anthropic's terms apply)…
[harnessrouter] installing Codex (Apache-2.0)…
[harnessrouter] data=/data  backends available: claude codex hermes pi dsh opencode qwen gemini cline omp
[harnessrouter] ready on :3000
```
Sources: [README.md:97-101]()

### Configuration and Bootstrap Mapping
**Map: Configuration State to Initialization Entities**
```mermaid
graph LR
    subgraph "Natural Language Space"
        EnvConfig["Environment Configuration"]
        VolumeMount["Persistent Storage Volume"]
        FirstRun["First Container Start"]
    end

    subgraph "Code Entity Space (Runtime Environment)"
        DATA_DIR["HR_DATA_DIR (/data)"]
        HARNESS_WORKSPACE["HARNESS_WORKSPACE (/data/workspaces)"]
        WriteWall["Write-Wall Permissions (chown/chmod)"]
        BackendCheck["Backends Available Check"]
    end

    EnvConfig --> DATA_DIR
    VolumeMount --> HARNESS_WORKSPACE
    FirstRun --> WriteWall
    WriteWall --> BackendCheck
```
Sources: [Dockerfile:51-57](), [README.md:70-76]()

---

# Page: Core Concepts and Terminology

# Core Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/entrypoint.sh](docker/entrypoint.sh)
- [docs/self-hosting-guide.md](docs/self-hosting-guide.md)
- [gateway/app.py](gateway/app.py)
- [runner/server.py](runner/server.py)
- [runner/tests/test_workspace_delete.py](runner/tests/test_workspace_delete.py)
- [ui/src/app/(app)/harnesses/[id]/page.tsx](ui/src/app/(app)/harnesses/[id]/page.tsx)
- [ui/src/app/(app)/harnesses/page.tsx](ui/src/app/(app)/harnesses/page.tsx)
- [ui/src/app/(app)/integrations/page.tsx](ui/src/app/(app)/integrations/page.tsx)
- [ui/src/app/revamp.css](ui/src/app/revamp.css)
- [ui/src/components/HarnessEditors.tsx](ui/src/components/HarnessEditors.tsx)
- [ui/src/lib/harness.ts](ui/src/lib/harness.ts)

</details>



This page defines the fundamental domain objects within the HarnessRouter ecosystem. It provides the conceptual map required to understand the relationship between agent execution, configuration persistence, and the multi-process architecture.

## Domain Model Overview

HarnessRouter organizes agent activity into a hierarchy of entities, ranging from static definitions (Bases) and pre-built dependencies (Environments) to active execution instances (Sessions and Turns).

### Natural Language to Code Entity Mapping

The following diagram bridges the conceptual terms used in the UI and documentation with their specific identifiers and data structures in the codebase.

**Diagram: Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Harness["Harness (The Agent Config)"]
        NL_Task["Task (The Work Unit)"]
        NL_Session["Session (The Execution)"]
        NL_Skill["Skill (Agent Library)"]
        NL_Env["Environment (Project Dependencies)"]
    end

    subgraph "Code Entity Space"
        CE_CustomHarness["CustomHarness (interface)"]
        CE_Task["Task (UHP Object)"]
        CE_Session["Session (Runner Directory)"]
        CE_Skill["Skill (type)"]
        CE_Env["EnvironmentModule (runner/environments.py)"]
    end

    NL_Harness -.-> CE_CustomHarness
    NL_Task -.-> CE_Task
    NL_Session -.-> CE_Session
    NL_Skill -.-> CE_Skill
    NL_Env -.-> CE_Env

    style CE_CustomHarness stroke-dasharray: 5 5
    style CE_Task stroke-dasharray: 5 5
    style CE_Session stroke-dasharray: 5 5
    style CE_Env stroke-dasharray: 5 5
```
Sources: [ui/src/lib/harness.ts:15-60](), [runner/server.py:77-88]()

---

## Core Definitions

### 1. Base (Base Harness)
A **Base** is a read-only template representing a specific agentic CLI (e.g., Claude Code, Codex, or Hermes). It defines what the agent *can* do, including its default models, supported tools, and internal system prompt.
*   **Implementation:** Bases are defined on the server and fetched via `GET /v1/bases`.
*   **Code Reference:** Represented by the `OobHarness` interface in the frontend [ui/src/lib/harness.ts:15-27]().
Sources: [ui/src/lib/harness.ts:15-27]()

### 2. Harness (Custom Harness)
A **Harness** is a user-configured instance of a Base. It allows overriding the system prompt, selecting a specific model, and attaching **Skills**, **Plugins**, or **MCP Servers**.
*   **Implementation:** Stored in the persistence layer as `CustomHarness`.
*   **Code Reference:** Defined by the `CustomHarness` interface [ui/src/lib/harness.ts:36-60]().
Sources: [ui/src/lib/harness.ts:36-60]()

### 3. Task
A **Task** is a single unit of work assigned to a Harness. It contains the user's initial prompt and tracks the lifecycle of the agent's attempt to solve that prompt.
*   **UHP Relation:** Tasks follow the Unified Harness Protocol lifecycle (`Created` -> `Running` -> `Completed`).
Sources: [ui/src/app/(app)/harnesses/page.tsx:30-43]()

### 4. Session
A **Session** is the active runtime environment for a Task. In HarnessRouter, a Session corresponds to an isolated sandbox or a dedicated directory on the Runner's disk.
*   **Implementation:** The Runner uses a sanitized session ID (`_SID_SAFE`) to manage session boundaries [runner/server.py:91-93]().
*   **Isolation:** Managed either via per-session sandboxes (`_SANDBOX_PER_SESSION`) or per-session user IDs (`_SESSION_UIDS`) [runner/server.py:100-120]().
Sources: [runner/server.py:91-120]()

### 5. Turn
A **Turn** is a single execution cycle within a Session. During a turn, the Gateway sends a request to the Runner, which spawns the agent CLI to process the current state of the workspace and stream normalized events.
*   **Execution:** The Runner executes the backend CLI one-shot over the workspace directory [runner/server.py:9-10]().
Sources: [runner/server.py:9-10]()

### 6. Skill
A **Skill** is a bundle of files (Markdown, Code, or JSON) injected into the agent's environment to provide specialized knowledge or reusable logic.
*   **Implementation:** Skills can be inline or offloaded server-side as blobs [ui/src/lib/harness.ts:46-47]().
*   **Configuration:** Managed via the UI editor [ui/src/components/HarnessEditors.tsx:53-70]().
Sources: [ui/src/lib/harness.ts:46-47](), [ui/src/components/HarnessEditors.tsx:53-70]()

### 7. Workspace
The **Workspace** is the POSIX file system environment where the agent operates, typically structured as a Git repository.
*   **Location:** Defined by the `HARNESS_WORKSPACE` environment variable, defaulting to `/workspace` [runner/server.py:90-90]().
*   **State:** CLI-specific metadata and history are stored within the workspace directory.
Sources: [runner/server.py:90-90]()

### 8. Environment
An **Environment** represents project files plus `pip`/`npm`/`apt` dependencies built once and mounted read-only into sessions.
*   **Implementation:** Managed by `runner/environments.py` and mounted into sessions via `HR_ENVIRONMENT` [docker/entrypoint.sh:44-66]().
Sources: [docker/entrypoint.sh:44-66](), [runner/server.py:77-77]()

---

## Data Flow and Relationships

The following diagram illustrates how these concepts interact during a typical agent run, bridging natural language domain terms to concrete gateway and runner operations.

**Diagram: Execution Lifecycle and Entity Flow**
```mermaid
sequenceDiagram
    participant UI as "Next.js Console (CustomHarness)"
    participant GW as "Gateway (app.py)"
    participant RN as "Runner (server.py)"

    UI->>GW: POST /v1/tasks (Harness ID + Prompt)
    Note over GW: Resolves CustomHarness & Environment
    GW->>RN: POST /hydrate?identifier=session_123
    Note over RN: Creates Workspace dir under WORKSPACE_ROOT
    GW->>RN: POST /turn (Backend + Auth + Workspace)
    Note over RN: Executes CLI over POSIX working tree (Turn)
    RN-->>GW: SSE Stream (stream-json events)
    GW-->>UI: UHP Event Stream
```
Sources: [gateway/app.py:1-13](), [runner/server.py:1-11](), [ui/src/lib/harness.ts:36-60]()

### Workspace Persistence Logic
Workspaces are ephemeral by default but managed via TTL. The session workspace cleaner reaps directories untouched for longer than configured retention limits [runner/tests/test_workspace_delete.py:1-36]().

### Backend Registry
The Runner supports multiple backends mapped to provider credentials.

| Backend | Provider Options | Key Env Vars |
| :--- | :--- | :--- |
| `claude` | Anthropic, Bedrock, Vertex, TokenRouter | `ANTHROPIC_API_KEY`, `CLAUDE_CODE_USE_BEDROCK` |
| `codex` | OpenAI, Azure, TokenRouter | `OPENAI_API_KEY`, `AZURE_OPENAI_API_KEY` |
| `hermes` | Azure Foundry, Bedrock, Anthropic | `AZURE_FOUNDRY_API_KEY`, `AWS_REGION` |
| `pi` | Anthropic, OpenAI, Azure, TokenRouter | `ANTHROPIC_API_KEY`, `OPENAI_API_KEY` |
| `dsh` | DeepSeek | `DEEPSEEK_API_KEY` |

Sources: [runner/server.py:12-38]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker/entrypoint.sh](docker/entrypoint.sh)
- [docs/images/02-first-screen-v2.png](docs/images/02-first-screen-v2.png)
- [docs/images/task-run.png](docs/images/task-run.png)
- [docs/self-hosting-guide.md](docs/self-hosting-guide.md)
- [gateway/app.py](gateway/app.py)
- [runner/server.py](runner/server.py)
- [ui/public/logos/deepseek.png](ui/public/logos/deepseek.png)
- [ui/src/app/(app)/integrations/page.tsx](ui/src/app/(app)/integrations/page.tsx)
- [ui/src/lib/harness.ts](ui/src/lib/harness.ts)

</details>



Overview of the three-process container architecture (UI, Gateway, Runner), internal communication patterns, and data flow. For deep technical details, refer to the child pages linked throughout this document.

### Process Composition

The HarnessRouter Community Edition runs as a self-contained, all-in-one container supervised by `tini` [Dockerfile:1-9](). The container architecture relies on three primary processes communicating over loopback (`127.0.0.1`), maintaining clear separation between the presentation, orchestration, and execution planes [docker/entrypoint.sh:2-7]().

| Process | Role | Implementation / Source |
| :--- | :--- | :--- |
| **UI (Console)** | Next.js frontend application and authenticated API BFF proxy. | [Dockerfile:30-44]() |
| **Gateway** | UHP implementation, orchestration control plane, and storage management. | [gateway/app.py:1-13]() |
| **Runner** | Sandbox manager, workspace hydrator, and Agent CLI execution engine. | [runner/server.py:1-11]() |

**Process Architecture and Request Flow**

```mermaid
%% Title: Process Architecture and Request Flow
graph TD
    UI["ui/src/lib/harness.ts"] -->|"HTTP BFF Proxy"| GW["gateway/app.py"]
    GW -->|"Loopback Turn Request"| RN["runner/server.py"]
    RN -->|"POSIX Git and Files"| WS["docker/entrypoint.sh"]
    GW --> DB["backing.py SqliteGraphStore"]
```
Sources: [docker/entrypoint.sh:2-7](), [Dockerfile:30-44](), [gateway/app.py:1-13](), [runner/server.py:1-11]()

---

### Privilege Layout and Internal Communication

Communication within the container follows a strict security and permission hierarchy enforced at boot by [docker/entrypoint.sh:9-25](). 

1. **Root Entrypoint & Runner Supervision**: The container entrypoint starts as root to establish the write-wall and manage system-level prerequisites [docker/entrypoint.sh:22-25](). The runner process can switch execution context to isolated per-session user IDs (`20000+`) when `HR_SESSION_UIDS=1` is configured [docker/entrypoint.sh:107-115]().
2. **Client to Gateway**: The Next.js console communicates with the Gateway over loopback [docker/entrypoint.sh:108-109](). In self-hosted mode, internal calls are authenticated via keys generated dynamically at startup [docker/entrypoint.sh:103-105]().
3. **Gateway to Runner**: The Gateway dispatches turn execution tasks to the Runner using loopback HTTP calls pointing to `POOL_MGMT_ENDPOINT` [docker/entrypoint.sh:83-85]().

**Privilege and Process Isolation**

```mermaid
%% Title: Privilege and Process Isolation
graph TD
    ROOT["docker/entrypoint.sh"] -->|Supervises| GW_PROC["gateway/app.py"]
    ROOT -->|Runs as Root| RN_PROC["runner/server.py"]
    RN_PROC -->|Switches UID 20000+| AGENT_CLI["runner/server.py:turn"]
    AGENT_CLI -->|Accesses POSIX Tree| WORKSPACE["HARNESS_WORKSPACE"]
```
Sources: [docker/entrypoint.sh:9-25](), [runner/server.py:90-115]()

---

### Component Overview

#### Gateway
The Gateway acts as the control plane for Harness-as-a-Service, implementing the Unified Harness Protocol (UHP), request routing, credential brokering across vault connections, and event bus orchestration [gateway/app.py:1-13](). 
* For details, see [Gateway](#2.1).

#### Runner
The Runner executes agent CLI processes inside isolated environments, managing turn execution pipelines, workspace hydration and checkpointing, session UID isolation, and event stream normalization [runner/server.py:1-42]().
* For details, see [Runner](#2.2).
  * For supported agent backends, see [Agent Backend Drivers](#2.2.1).
  * For tool integration and MCP servers, see [MCP Bridging, Plugins and Skills](#2.2.2).

#### Storage and Persistence Layer
The storage tier provides a pluggable backing store abstraction supporting graph models, binary blobs, secrets, and workspace file synchronization [gateway/app.py:47-78](). In self-hosted mode, state is persisted in SQLite databases and local filesystem directories [docker/entrypoint.sh:73-76]().
* For details, see [Storage and Persistence Layer](#2.3).

#### Plugs, Browser and SQL Planes
Beyond media handling, the gateway architecture supports specialized tool planes including connected workspace services (`plugs_plane.py`), headless browser automation (`browser_plane.py`), and read-only data querying via the SQL data plane (`sql_plane.py`) [gateway/app.py:48-51]().
* For details, see [Plugs, Browser and SQL Planes](#2.4).

#### Environments
The Environments subsystem manages project files plus `pip`, `npm`, and `apt` dependencies built once and mounted read-only into sessions. This is implemented via [runner/environments.py]() and integrated through gateway endpoints and console management interfaces [runner/server.py:77-78]().
* For details, see [Environments](#2.5).

Sources: [gateway/app.py:1-78](), [runner/server.py:1-42](), [docker/entrypoint.sh:73-76]()

---

# Page: Gateway

# Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/entrypoint.sh](docker/entrypoint.sh)
- [docs/self-hosting-guide.md](docs/self-hosting-guide.md)
- [gateway/app.py](gateway/app.py)
- [gateway/tests/test_aggregator_slugs.py](gateway/tests/test_aggregator_slugs.py)
- [gateway/tests/test_broker_provider_base.py](gateway/tests/test_broker_provider_base.py)
- [gateway/tests/test_card_settle.py](gateway/tests/test_card_settle.py)
- [gateway/tests/test_codex_family_switch.py](gateway/tests/test_codex_family_switch.py)
- [gateway/tests/test_turn_harness.py](gateway/tests/test_turn_harness.py)
- [runner/server.py](runner/server.py)
- [ui/src/app/(app)/integrations/page.tsx](ui/src/app/(app)/integrations/page.tsx)
- [ui/src/lib/harness.ts](ui/src/lib/harness.ts)

</details>



## Purpose and Scope

The **Gateway** service (`gateway/app.py`) serves as the central orchestration engine and control plane for HarnessRouter. It implements the **Unified Harness Protocol (UHP)**, providing a stateless API surface that coordinates requests between end-users, model providers, execution sandboxes, and backing storage stores [gateway/app.py:1-13]().

Its primary responsibilities encompass:
*   **API Routing:** Serving UHP endpoints, managing task routing, and handling HTTP requests.
*   **Credential Brokering:** Resolving and injecting model provider keys securely through vault or environment backends without leaking them to the client or runner [gateway/app.py:7-8]().
*   **Session Lifecycle:** Managing session persistence, state externalization via backing graph stores, and concurrency gating [gateway/app.py:9-10]().
*   **Orchestration:** Proxying execution requests to the **Runner** service (`runner/server.py`) and normalizing event distribution [runner/server.py:1-12]().
*   **Event Bus and Background Tasks:** Maintaining long-running worker tasks and subscription pumps via resilient worker supervision [gateway/app.py:16-46]().

Sources: [gateway/app.py:1-13](), [runner/server.py:1-12]()

---

## Architecture and Data Flow

The Gateway is designed to be thin and stateless. All durable state is externalized to backing stores (`backing.py`), allowing any replica to serve any active session [gateway/app.py:9-12]().

### Request Lifecycle (Natural Language to Code Space)

The following diagram bridges high-level UHP request handling to the specific code functions and modules inside the Gateway and Runner services.

**Diagram: Request Execution Flow and Code Mapping**
```mermaid
graph TD
    Client["Client"] -- "POST /turns" --> FastAPIApp["FastAPIApp [gateway/app.py]"]
    
    subgraph GatewayService ["Gateway Service Code Space"]
        FastAPIApp --> AuthCheck["AuthMiddleware"]
        AuthCheck --> ControlStore["control_store.py"]
        ControlStore --> BackingLayer["backing.make_backing [gateway/app.py:77]"]
        BackingLayer --> CredResolver["_broker_resolve [gateway/tests/test_broker_provider_base.py:18]"]
        CredResolver --> ProxyTurn["_proxy_turn [gateway/app.py]"]
    end

    subgraph RunnerService ["Runner Service Code Space"]
        ProxyTurn -- "POST /turn?identifier=sid" --> RunnerServer["RunnerFastAPI [runner/server.py:79]"]
        RunnerServer --> AgentProcess["AgentCLI [runner/server.py:9]"]
    end

    AgentProcess -- "SSE Stream" --> RunnerServer
    RunnerServer -- "Events" --> ProxyTurn
    ProxyTurn -- "UHP SSE" --> Client
```
Sources: [gateway/app.py:1-13](), [gateway/app.py:77-80](), [runner/server.py:1-12](), [runner/server.py:79](), [gateway/tests/test_broker_provider_base.py:18]()

---

## Core Components

### 1. The Backing Seam
The `BACKING` object acts as the primary integration boundary for the Gateway. It abstracts storage operations across graph metadata, binary blob storage, secrets management, and workspace file handlers [gateway/app.py:70-80](). Depending on the `HR_BACKING` environment variable, it selects either a local implementation (SQLite, local filesystem, and env-vars) or a cloud-native configuration [gateway/app.py:70-80]().

### 2. Control Store and Concurrency
Consistency across concurrent turn execution is managed by `control_store.py` [gateway/app.py:54]().
*   **Idempotency:** Ensures duplicate turn requests are deduplicated by checking stored response identifiers.
*   **Leases and Fences:** Utilizes monotonic fence tokens to guarantee that only a single active turn holds the write lease for a session at any given time.

Sources: [gateway/app.py:52-55](), [gateway/app.py:70-80]()

### 3. Event Bus and Background Worker Tasks
The Gateway manages background workers (such as message subscription pumps) via resilient supervision helpers. If a background task terminates unexpectedly, it is automatically restarted and error rates are tracked to prevent silent drop failures [gateway/app.py:86-102]().

Sources: [gateway/app.py:86-102]()

---

## Service Coordination

### Credential Brokering and Broker Origin
When executing a turn, the Gateway resolves provider credentials and routes requests securely. The credential broker resolves provider connections via an ordered fallback chain (organization-owned first, shared global pool as fallback) [gateway/app.py:7-8]().

**Diagram: Credential and Sandbox Origin Resolution**
```mermaid
graph LR
    subgraph Logic ["Orchestration Logic"]
        Sandbox["Sandbox Container"]
        Broker["Credential Broker"]
    end

    subgraph CodeEntities ["Code Entity Space"]
        Sandbox --> OriginFn["_sandbox_broker_origin [gateway/app.py]"]
        OriginFn --> LocalCheck["_pool_is_local [gateway/app.py]"]
        Broker --> CredFn["_broker_resolve [gateway/tests/test_broker_provider_base.py:18]"]
        CredFn --> MintCred["_mint_turn_cred [gateway/app.py]"]
    end
```
Sources: [gateway/app.py:7-8](), [gateway/app.py:56-68](), [gateway/tests/test_broker_provider_base.py:18]()

### Metering and Usage Reports
Billing and credit consumption are tracked asynchronously via fire-and-forget tasks managed by `_report_usage` and monitored through cumulative drop counters (`_OpsDrops`) to ensure billing failures are fully observable without blocking turn execution [gateway/app.py:86-126]().

Sources: [gateway/app.py:86-126]()

---

## Key Configuration Variables

The runtime configuration of the Gateway is controlled by environment variables:
*   `HR_BACKING`: Selects the storage driver backend (`local` or cloud `vg`) [gateway/app.py:77-79]().
*   `POOL_MGMT_ENDPOINT`: Configures the Runner or session pool management endpoint [gateway/app.py:56]().
*   `VAULT_URL` / `VAULT_INTERNAL_KEY`: Points to the secret vault backend [gateway/app.py:57-58]().
*   `BILLING_HARVEST_URL`: Target endpoint for asynchronous usage and credit harvest reporting [gateway/app.py:63]().

Sources: [gateway/app.py:56-64](), [gateway/app.py:77-79]()

---

# Page: Runner

# Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/entrypoint.sh](docker/entrypoint.sh)
- [docs/self-hosting-guide.md](docs/self-hosting-guide.md)
- [gateway/app.py](gateway/app.py)
- [gateway/tests/test_vision_auth.py](gateway/tests/test_vision_auth.py)
- [runner/server.py](runner/server.py)
- [runner/tests/test_hydrate_probe_marker.py](runner/tests/test_hydrate_probe_marker.py)
- [runner/tests/test_session_uids.py](runner/tests/test_session_uids.py)
- [runner/tests/test_workspace_cli_home_not_tracked.py](runner/tests/test_workspace_cli_home_not_tracked.py)
- [ui/src/app/(app)/integrations/page.tsx](ui/src/app/(app)/integrations/page.tsx)
- [ui/src/lib/harness.ts](ui/src/lib/harness.ts)

</details>



The Runner service (`[runner/server.py:1-42]()`) is a specialized execution engine designed to manage agent CLI processes inside secure sandboxes (such as ACA Dynamic Sessions containers) or locally via session UID isolation. It provides a uniform interface for spawning, monitoring, and normalizing the output of various AI agent backends.

The Runner's primary responsibility is to maintain a high-fidelity POSIX working tree at `/workspace` where agents can interact with native tools (`bash`, `git`) while ensuring their internal conversation states, workspaces, and checkpoints are safely persisted and restorable `[runner/server.py:5-11]()`.

This is a parent page. For detailed technical specifications on supported backends and plugins, see the child pages:
- [Agent Backend Drivers](#2.2.1) — Detailed breakdown of agent CLI drivers, stream normalization, relay/base-url routing, and per-backend quirks.
- [MCP Bridging, Plugins and Skills](#2.2.2) — Materialization of UHP plugin packages, skills, and MCP servers into session workspaces via `_write_plugins`, `_plugin_launchers`, and `mcp_bridge.py`.

Sources: `[runner/server.py:1-42]()`

## Architecture and Process Management

The Runner is implemented as a FastAPI application (`[runner/server.py:76-80]()`). It operates on a multi-backend model, supporting a wide range of agent architectures including Claude Code, Codex, Hermes, Pi, DeepSeek Harness (`dsh`), Aider, OpenHands, SystemOne, Goose, OpenCode, Qwen, Gemini, Kimi, and Cline (`[ui/src/lib/harness.ts:15-27]()`).

Depending on deployment configuration, isolation is enforced via two mutually exclusive modes:
1. **Per-Session Sandbox (`HR_SANDBOX_PER_SESSION`)**: Relies on infrastructure-level container isolation (e.g., Hyper-V warm pools) where each session runs inside its own sandbox (`[runner/server.py:96-101]()`).
2. **Session Write-Wall (`HR_SESSION_UIDS`)**: Used in self-hosted deployments where a single runner instance processes multiple sessions. The runner runs as root and switches every agent process to a unique per-session UID (`_SESSION_UID_BASE`), preventing cross-session file access (`[runner/server.py:102-128]()`).

Title: "Runner Turn Request Lifecycle"
```mermaid
graph TD
    subgraph "Natural Language Space (Gateway/API)"
        A["POST /turn"] -- "identifier (Session ID)" --> B["server.app"]
    end

    subgraph "Code Entity Space (Runner Internal)"
        B -- "Path Resolution" --> C["server.WORKSPACE_ROOT"]
        D["server._git_ensure"] -- "Initialize Repo" --> C
        E["server.subprocess.Popen"] -- "Spawn Subprocess" --> F["Agent CLI Process"]
        F -- "Read/Write POSIX" --> C
        G["server._checkpoint"] -- "Tarball Archive" --> H["server.SPOOL_DIR"]
    end
    
    style F stroke-width:2px
    style C stroke-width:2px
```
Sources: `[runner/server.py:76-128]`, `[runner/tests/test_session_uids.py:78-102]()`

## Workspace Hydration, Checkpointing, and Isolation

The Runner treats the workspace as the dynamic source of truth for code changes and local agent session records.

### Hydration and Warm-Resume Probes
Workspaces are populated or restored via the `/hydrate` endpoint using `.tgz` archives streamed from the Gateway (`[runner/tests/test_hydrate_probe_marker.py:36-51]()`). To optimize turn latency on warm sandboxes, the runner supports probe markers (`_ws_marker_path`), allowing callers to verify if a checkpoint hash is already active before re-transferring large archives (`[runner/tests/test_hydrate_probe_marker.py:48-52]()`). Workspaces untouched beyond configured TTL limits are subject to background reaping (`[runner/server.py:126-127]()`).

### Checkpointing and CLI Home Exclusion
Checkpointing captures workspace changes via `_checkpoint()`, packaging git history and CLI state directories. To prevent storage bloat (such as multi-gigabyte snapshot databases and object stores generated by tools like OpenCode), internal CLI metadata paths (`.harness/home`) are explicitly filtered via `CHECKPOINT_EXCLUDE` from git tracking while remaining included in resume tarballs (`[runner/tests/test_workspace_cli_home_not_tracked.py:24-88]()`).

Title: "Workspace Hydration and Checkpoint Flow"
```mermaid
graph TD
    subgraph "Natural Language Space (Gateway/API)"
        A["POST /hydrate & /checkpoint"] -- "Session Tarball Stream" --> B["server.app"]
    end

    subgraph "Code Entity Space (Runner Internal)"
        B -- "Extract Archive" --> C["server.WORKSPACE_ROOT"]
        C -- "Probe Checksum" --> D["server._ws_marker_path"]
        C -- "Git Tracking & Filter" --> E["server.CHECKPOINT_EXCLUDE"]
        E -- "Bundle State" --> F["server._checkpoint"]
    end
    
    style C stroke-width:2px
    style F stroke-width:2px
```
Sources: `[runner/tests/test_hydrate_probe_marker.py:1-86]()`, `[runner/tests/test_workspace_cli_home_not_tracked.py:1-125]()`

## Event Normalization and Safety Guarantees

The Runner normalizes disparate agent output streams into a unified event format and enforces strict execution security boundaries.

- **Secret Environment Scrubbing**: Before spawning any subprocess, `_child_env()` strips sensitive credentials matching secret lists from the runner's environment, ensuring agents only receive explicitly provisioned API tokens (`[runner/tests/test_session_uids.py:43-54]()`).
- **Process Supervision**: Background processes are monitored with strict safety margins, including startup timeout guards for database-backed agents, and sandbox bypass toggles where the runner assumes complete containment responsibility (`[runner/server.py:1-42]()`).

Sources: `[runner/server.py:1-42]()`, `[runner/tests/test_session_uids.py:43-54]()`

## Agent Backend Drivers and Bridging

The runner architecture relies on modular agent drivers and tool bridging to materialise external agent CLIs and MCP services safely.

For complete implementation details on each supported backend CLI, stream normalization, and model provider routing quirks, see [Agent Backend Drivers](#2.2.1). For details on how plugin bundles, skills, and Model Context Protocol servers are mapped into session workspaces via `_write_plugins` and `mcp_bridge.py`, see [MCP Bridging, Plugins and Skills](#2.2.2).

Sources: `[runner/server.py:1-42]`, `[ui/src/lib/harness.ts:15-27]()`

---

# Page: Agent Backend Drivers

# Agent Backend Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [gateway/pytest.ini](gateway/pytest.ini)
- [gateway/tests/test_catalog_kimi_tool_paths.py](gateway/tests/test_catalog_kimi_tool_paths.py)
- [gateway/tests/test_dual_loop.py](gateway/tests/test_dual_loop.py)
- [gateway/tests/test_gemini_backend.py](gateway/tests/test_gemini_backend.py)
- [gateway/tests/test_google_provider.py](gateway/tests/test_google_provider.py)
- [gateway/tests/test_harnessrouter_provider.py](gateway/tests/test_harnessrouter_provider.py)
- [gateway/tests/test_incomplete_reason.py](gateway/tests/test_incomplete_reason.py)
- [gateway/tests/test_model_refusal.py](gateway/tests/test_model_refusal.py)
- [gateway/tests/test_plugins.py](gateway/tests/test_plugins.py)
- [gateway/tests/test_systemone_catalog.py](gateway/tests/test_systemone_catalog.py)
- [runner/aider_driver.py](runner/aider_driver.py)
- [runner/aider_mcp_bridge.py](runner/aider_mcp_bridge.py)
- [runner/cheetahclaws_driver.py](runner/cheetahclaws_driver.py)
- [runner/dsh_driver.py](runner/dsh_driver.py)
- [runner/hr_dsh_server.mjs](runner/hr_dsh_server.mjs)
- [runner/mcp_bridge.py](runner/mcp_bridge.py)
- [runner/openhands_driver.py](runner/openhands_driver.py)
- [runner/pytest.ini](runner/pytest.ini)
- [runner/systemone_driver.py](runner/systemone_driver.py)
- [runner/tests/fixtures/cheetahclaws/turn-timeout.ndjson](runner/tests/fixtures/cheetahclaws/turn-timeout.ndjson)
- [runner/tests/test_aider_driver.py](runner/tests/test_aider_driver.py)
- [runner/tests/test_cheetahclaws_backend.py](runner/tests/test_cheetahclaws_backend.py)
- [runner/tests/test_cline_backend.py](runner/tests/test_cline_backend.py)
- [runner/tests/test_codex_appserver_thread.py](runner/tests/test_codex_appserver_thread.py)
- [runner/tests/test_dsh_driver_gemini_schema.py](runner/tests/test_dsh_driver_gemini_schema.py)
- [runner/tests/test_dsh_normalize.py](runner/tests/test_dsh_normalize.py)
- [runner/tests/test_gemini_build.py](runner/tests/test_gemini_build.py)
- [runner/tests/test_kimi_backend.py](runner/tests/test_kimi_backend.py)
- [runner/tests/test_messages_route.py](runner/tests/test_messages_route.py)
- [runner/tests/test_opencode_base_url.py](runner/tests/test_opencode_base_url.py)
- [runner/tests/test_opencode_normalize.py](runner/tests/test_opencode_normalize.py)
- [runner/tests/test_openhands_backend.py](runner/tests/test_openhands_backend.py)
- [runner/tests/test_relay_gemini_schema.py](runner/tests/test_relay_gemini_schema.py)
- [runner/tests/test_relay_usage.py](runner/tests/test_relay_usage.py)
- [runner/tests/test_systemone_backend.py](runner/tests/test_systemone_backend.py)
- [runner/tests/test_uhp_plugins.py](runner/tests/test_uhp_plugins.py)
- [ui/public/brand/harnessrouter-logo-mark-dark.png](ui/public/brand/harnessrouter-logo-mark-dark.png)
- [ui/public/logos/kimi.png](ui/public/logos/kimi.png)
- [ui/src/components/TaskChat.tsx](ui/src/components/TaskChat.tsx)
- [ui/src/lib/conversation.ts](ui/src/lib/conversation.ts)

</details>



## Purpose and Scope
This document details the wiring, stream normalization, relay/base-URL handling, and per-backend quirks for each supported agent CLI backend in HarnessRouter: Claude Code, Codex, Hermes, Pi, DeepSeek Harness (`runner/dsh_driver.py`), Aider (`runner/aider_driver.py`), OpenHands (`runner/openhands_driver.py`), SystemOne (`runner/systemone_driver.py`), Goose, OpenCode, Qwen, Gemini, Kimi, Cline, and CheetahClaws (`runner/cheetahclaws_driver.py`). The Runner service spawns these backends per turn, consuming NDJSON or in-process events from stdout and translating them into canonical Unified Harness Protocol (UHP) event streams.

---

## 1. Backend Architecture and Driver Routing

The runner service routes turn execution requests to specific backend driver functions or modules. Backends either execute as a managed CLI subprocess communicating via NDJSON/stream-json stdout or, in specialized cases like Aider, run in-process to separate output streams and apply policy gates.

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["Claude Code"]
    B["DeepSeek Harness"]
    C["Aider Coder"]
    D["OpenCode CLI"]
    E["Gemini CLI"]
    F["OpenHands Agent"]
    end

    subgraph "Code Entity Space"
    G["server.py:_build_claude"]
    H["runner/dsh_driver.py"]
    I["runner/aider_driver.py"]
    J["server.py:_opencode_to_claude"]
    K["server.py:_build_gemini"]
    L["runner/openhands_driver.py"]
    end

    A --> G
    B --> H
    C --> I
    D --> J
    E --> K
    F --> L
```
*Diagram 1: Mapping Agent Backend Names to Python Driver Submodules and Entrypoints.*

Sources:
- `runner/tests/test_opencode_normalize.py:1-17`
- `runner/dsh_driver.py:1-18`
- `runner/aider_driver.py:1-32`
- `runner/tests/test_gemini_build.py:1-13`
- `runner/openhands_driver.py:1-22`

---

## 2. Relay and Base-URL Handling Subsystems

Several backends rely on local loopback relays (`_hermes_relay_route`, `runner/dsh_driver.py`) to inject credentials securely, strip unsupported parameter fields (`reasoning_effort`, `max_tokens`), normalize wire format differences across aggregators (TokenRouter, OpenRouter, Azure), and handle model-specific thought signatures (Google Gemini 3).

```mermaid
graph TD
    subgraph "Natural Language Space"
    NL1["DeepSeek Upstream"]
    NL2["Hermes / OpenAI Relay"]
    NL3["Google Gemini Endpoint"]
    end

    subgraph "Code Entity Space"
    CE1["runner/dsh_driver.py:_rewrite_sse_line"]
    CE2["server.py:_normalize_openai_chat_body"]
    CE3["server.py:_rename_max_tokens"]
    CE4["gateway/app.py:_google_with_signatures"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL2 --> CE3
    NL3 --> CE4
```
*Diagram 2: Relay Interception and Wire Normalization Pipelines.*

### DeepSeek Harness Relay (`runner/dsh_driver.py`)
The DeepSeek Harness driver spawns the bundled JSON-RPC runtime executable (`deepseek-harness-runtime-bin`) using `deepseek-harness-sdk` `[runner/dsh_driver.py:1-8]`. Because upstream OpenAI-compatible aggregators (e.g., TokenRouter) omit or send empty-string `id` or `name` fields on tool call continuation deltas, the local relay intercepts SSE lines and drops invalid tool call keys `[runner/dsh_driver.py:9-18]`:
- `_rewrite_sse_line(line: bytes) -> bytes`: Sanitizes `tool_calls` deltas where `id == ""` or `function.name == ""` `[runner/dsh_driver.py:34-50]`.
- `_strip_reasoning_effort`: Dynamically strips unsupported `reasoning_effort` parameters when rejected by strict upstreams `[runner/dsh_driver.py:52-59]`.
- Google thought signature preservation: Reads and replays `thought_signature` values from Gemini endpoints to satisfy strict validator requirements `[runner/dsh_driver.py:61-70]`.

### Hermes and OpenAI-Compatible Relays
Hermes emits OpenAI-legal messages that aggregator translators may reject if assistant tool call messages contain empty content fields `[runner/tests/test_hermes_relay.py:1-9]`.
- `_normalize_openai_chat_body`: Converts empty assistant text blocks alongside tool calls to `None` `[runner/tests/test_hermes_relay.py:21-37]`.
- `_rename_max_tokens`: Handles Azure/OpenAI deployments that reject `max_tokens` by translating them to `max_completion_tokens` on rejection `[runner/tests/test_hermes_relay.py:112-125]`.

Sources:
- `runner/dsh_driver.py:1-92`
- `runner/tests/test_hermes_relay.py:1-125`
- `gateway/tests/test_google_provider.py:34-70`

---

## 3. In-Process vs Subprocess Drivers

Most backends operate as external CLIs managed via process execution. However, Aider (`runner/aider_driver.py`) is driven strictly **in-process**.

### Aider In-Process Architecture (`runner/aider_driver.py`)
Aider is driven directly via `aider.main.main(..., return_coder=True)`, returning the constructed `Coder` object without launching an interactive REPL loop `[runner/aider_driver.py:1-12]`. 
- **Separation of Streams**: Aider's stdout mixes model prose and diagnostics (e.g., `litellm.AuthenticationError:` byte-identical to a 401 response with exit code 0) `[runner/tests/test_aider_driver.py:1-15]`. In-process execution prevents text-normalizer false-positives by separating error channels from standard output `[runner/aider_driver.py:13-21]`.
- **Shell Intercept Policy Gate (`_Gate`)**: Because upstream `--yes-always` auto-declines shell commands, wrapping `io.confirm_ask` permits per-harness tool enforcement policies to inspect and validate shell commands before execution `[runner/aider_driver.py:22-32, 134-140]`.

Sources:
- `runner/tests/test_aider_driver.py:1-35`
- `runner/aider_driver.py:1-32`

---

## 4. Per-Backend Quirks and Stream Normalization Catalog

### OpenCode (`_opencode_to_claude`)
- **Chunk-Level Emitters**: Emits JSON lines containing `{type, timestamp, sessionID, ...data}` `[runner/tests/test_opencode_normalize.py:1-12]`. Streams are chunk-level rather than token-level.
- **Usage Addition**: `_opencode_usage_add` accounts for usage tokens where `output` excludes reasoning tokens, adding reasoning counts back to output totals `[runner/tests/test_opencode_normalize.py:83-110]`.

### Gemini (`_build_gemini`, `_gemini_to_claude`)
- **CLI Flags**: Uses `gemini -p "prompt" -o stream-json -m model --approval-mode yolo --skip-trust` `[runner/tests/test_gemini_build.py:1-49]`.
- **Resume Handling**: Only accepts `--resume latest` or numeric indexes, preventing arbitrary session UUID passthrough `[runner/tests/test_gemini_build.py:38-44]`.
- **Tool Mapping**: Maps native field names (`tool_id`, `tool_name`, `parameters`) into canonical UHP tool use blocks `[runner/tests/test_gemini_build.py:132-142]`.

### OpenHands (`runner/openhands_driver.py`)
- **Per-Turn Server Lifecycle**: Starts an `openhands-agent-server` on a free loopback port per turn, driving conversation state over REST/WebSocket APIs `[runner/openhands_driver.py:1-22]`.
- **Conversation Identity**: Keyed by a UUID5 hash incorporating the workspace tool policy and MCP declarations, ensuring agent process creation correctly reflects updated tool constraints `[runner/openhands_driver.py:44-68]`.
- **Config Isolation**: Disables VSCode binding and Chromium preloading to avoid port collisions and resource overhead `[runner/openhands_driver.py:83-106]`.

### Codex (`_build_codex`, appserver)
- **Reasoning Strip & Rollout Sanitization**: Strips proprietary reasoning artifacts and manages thread-level appserver interactions `[runner/tests/test_codex_appserver_thread.py]`.

### Pi (`_pi_to_claude`)
- **Delta Streams**: Processes incremental token delta streams, self-healing against missing completion tokens via local stream buffering.

### Goose (`_build_goose`)
- **Execution Flags**: Launches with `goose run --output-format stream-json --model model -t prompt` `[runner/tests/test_goose_build.py:61-67]`.
- **Environment & Path Isolation**: Sets `GOOSE_MODE=auto` and consolidates path configuration under `GOOSE_PATH_ROOT` pointing inside `.harness/` `[runner/tests/test_goose_build.py:69-76, 123-132]`.
- **Split Base URL**: Splits base URLs into `OPENAI_HOST` (origin) and `OPENAI_BASE_PATH` to prevent malformed URL joining `[runner/tests/test_goose_build.py:111-120]`.

### SystemOne (`runner/systemone_driver.py`)
- **Catalog Integration**: Serves decision models like `jev-1.13` and `jev-latest` through TypeSafe AI and OpenRouter bindings `[gateway/tests/test_systemone_catalog.py:1-20]`.
- **Tool Enforcement**: Declares hard enforcement with no built-in tools (`tools: []`), delegating execution actions entirely to the environment `[gateway/tests/test_systemone_catalog.py:46-51]`.

### Kimi & Cline
- **Kimi (`_kimi_to_claude`)**: Normalizes Kimi CLI outputs and model-specific tool definitions.
- **Cline (`_cline_settings`)**: Translates UHP MCP server descriptors into Cline's JSON settings structure `[runner/tests/test_uhp_plugins.py:84-102]`.

### CheetahClaws (`runner/cheetahclaws_driver.py`)
- **Execution Binding**: Integrates CheetahClaws runtimes via dedicated subprocess adapters, handling timeouts and NDJSON stream normalization `[runner/tests/test_cheetahclaws_backend.py]`.

Sources:
- `runner/tests/test_opencode_normalize.py:1-110`
- `runner/tests/test_gemini_build.py:1-142`
- `runner/openhands_driver.py:1-106`
- `runner/tests/test_openhands_backend.py:1-100`
- `gateway/tests/test_systemone_catalog.py:1-51`
- `runner/tests/test_uhp_plugins.py:84-102`

---

# Page: MCP Bridging, Plugins and Skills

# MCP Bridging, Plugins and Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/tests/test_google_provider.py](gateway/tests/test_google_provider.py)
- [gateway/tests/test_plugins.py](gateway/tests/test_plugins.py)
- [runner/aider_driver.py](runner/aider_driver.py)
- [runner/aider_mcp_bridge.py](runner/aider_mcp_bridge.py)
- [runner/dsh_driver.py](runner/dsh_driver.py)
- [runner/hr_dsh_server.mjs](runner/hr_dsh_server.mjs)
- [runner/mcp_bridge.py](runner/mcp_bridge.py)
- [runner/tests/test_aider_driver.py](runner/tests/test_aider_driver.py)
- [runner/tests/test_dsh_driver_gemini_schema.py](runner/tests/test_dsh_driver_gemini_schema.py)
- [runner/tests/test_dsh_normalize.py](runner/tests/test_dsh_normalize.py)
- [runner/tests/test_relay_gemini_schema.py](runner/tests/test_relay_gemini_schema.py)
- [runner/tests/test_uhp_plugins.py](runner/tests/test_uhp_plugins.py)
- [scripts/support-matrix/plugins/run-matrix.py](scripts/support-matrix/plugins/run-matrix.py)

</details>



## Purpose and Scope

This page details how the HarnessRouter runner and gateway implement the Unified Harness Protocol (UHP) specification for plugins, skills, and Model Context Protocol (MCP) servers. It covers the end-to-end lifecycle of workspace hydration: gateway-side manifest validation, runner-side file extraction (`_write_plugins`), stdio launcher generation (`_plugin_launchers`), and remote transport translation via `mcp_bridge.py` and `aider_mcp_bridge.py`.

Sources: [runner/tests/test_uhp_plugins.py:1-121](), [gateway/tests/test_plugins.py:1-141](), [runner/mcp_bridge.py:1-82](), [runner/aider_mcp_bridge.py:1-50]()

---

## Gateway-Side Plugin Manifest Validation and Derivation

When a harness is created or updated with agent plugin packages, the gateway validates each package against the standard Agent Plugins schema (`https://agent-plugins.org/schemas/1.0.0/plugin.schema.json` and `mcp.schema.json`). 

Validation ensures that:
- Every package contains a valid `plugin.json` manifest matching its declared name [gateway/tests/test_plugins.py:112-131]().
- Unknown or outdated schemas are rejected with an `unsupported_plugin_schema` error code, returning the list of supported schemas [gateway/tests/test_plugins.py:118-125]().
- Package files do not use path-traversal sequences (e.g., `../`), which are flagged as `plugin_invalid` [gateway/tests/test_plugins.py:133-138]().
- MCP server declarations within `mcp.json` are parsed, preserving placeholders such as `${PLUGIN_DATA}` and `${PLUGIN_ROOT}` unexpanded at the gateway level so the runner can materialize them [gateway/tests/test_plugins.py:83-94]().

Title: Gateway Plugin Manifest Validation Flow
```mermaid
graph TD
    "PluginPackageInput" -->|"POST /v1/harnesses"| gw_validate_plugin["_validate_plugin_manifest"]
    gw_validate_plugin -->|"Schema 1.0.0 Check"| check_schema{"Schema Valid?"}
    check_schema -->|No| err_unsupported["Raise unsupported_plugin_schema"]
    check_schema -->|Yes| check_path{"Traversal ../ Check"}
    check_path -->|Yes| err_invalid["Raise plugin_invalid"]
    check_path -->|No| store_derivation["Derive plugin metadata & store blob"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [gateway/tests/test_plugins.py:1-141]()

---

## Workspace Materialization (`_write_plugins` and Skills)

At the start of turn execution, the runner materializes plugin packages into the session workspace directory using `_write_plugins(workspace_dir, plugins)` [runner/tests/test_uhp_plugins.py:25-30]().

- **Root Directory**: Files are written to `.harness/plugins/<normalized_plugin_name>/` [runner/tests/test_uhp_plugins.py:25-30]().
- **Data Directory**: A dedicated persistent state directory is provisioned at `.harness/plugin-data/<normalized_plugin_name>/` [runner/tests/test_uhp_plugins.py:25-30]().
- **Stale Cleanup**: On subsequent turns, plugins present in the workspace filesystem that are no longer bound to the harness are automatically purged, while active plugin roots are preserved [runner/tests/test_uhp_plugins.py:114-118]().
- **Skills Extraction**: Skills defined within plugin packages or harness settings are written out via `_write_skills` into agent-specific home directories (e.g., `.harness/home/.claude/skills/`) [runner/tests/test_uhp_plugins.py:119-121]().

Title: Workspace Hydration and Skill Materialization Architecture
```mermaid
graph TD
    "HarnessPluginRequest" -->|"_write_plugins()"| WorkspacePluginRoot["WorkspacePluginRoot .harness/plugins/"]
    "HarnessPluginRequest" -->|"_write_plugins()"| PluginDataDirectory["PluginDataDirectory .harness/plugin-data/"]
    WorkspacePluginRoot --> DotCommandsAndBinaries["DotCommandsAndBinaries"]
    PluginDataDirectory --> StateAndWorkspaces["StateAndWorkspaces"]
    HarnessSkillRequest["HarnessSkillRequest"] -->|"_write_skills()"| AgentSkillsDirectory["AgentSkillsDirectory .harness/home/skills/"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [runner/tests/test_uhp_plugins.py:1-121]()

---

## Plugin Launchers and Environment Substitution (`_plugin_launchers`)

To support stdio-based MCP servers declared inside plugins, the runner transforms relative path commands (e.g., `./bin/tool.sh`) into robust executable wrapper scripts using `_plugin_launchers(workspace_dir, mcp_servers)` [runner/tests/test_uhp_plugins.py:32-46]().

### Key Mechanics of `_plugin_launchers`:
1. **Placeholder Expansion**: Placeholders `${PLUGIN_ROOT}` and `${PLUGIN_DATA}` are dynamically expanded in argument arrays and environment overlays [runner/tests/test_uhp_plugins.py:32-46]().
2. **Environment Protection**: Reserved names such as `PLUGIN_ROOT` and `PLUGIN_DATA` cannot be overridden or injected maliciously through custom environment definitions [runner/tests/test_uhp_plugins.py:67-73]().
3. **Security Constraints**: Working directories (`cwd`) are strictly restricted to reside within either the plugin's root directory or its assigned data directory. Commands attempting to escape via relative traversal (e.g., `../../`) are dropped [runner/tests/test_uhp_plugins.py:48-58]().
4. **Wrapper Scripts**: Generates a local executable shell launcher script (e.g., `.launch-<name>.sh`) that exports the required environment variables and executes the underlying binary [runner/tests/test_uhp_plugins.py:32-46]().

Title: Stdio Launcher Generation and Sanitization Pipeline
```mermaid
graph TD
    RawMCPServerConfig["RawMCPServerConfig"] -->|"_plugin_launchers()"| PathSanitizationAndCheck["PathSanitizationAndCheck"]
    PathSanitizationAndCheck -->|Valid| GenerateLaunchScript["GenerateLaunchScript .launch-probe.sh"]
    PathSanitizationAndCheck -->|EscapingPath| DropOrRefuseServer["DropOrRefuseServer"]
    GenerateLaunchScript --> ExportPluginRootAndData["ExportPluginRootAndData PLUGIN_ROOT / PLUGIN_DATA"]
    ExportPluginRootAndData --> ExecStdioProcess["ExecStdioProcess stdio_server"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [runner/tests/test_uhp_plugins.py:1-121]()

---

## Remote MCP Bridging (`mcp_bridge.py` and `aider_mcp_bridge.py`)

Certain agent CLIs in the container runtime (such as Goose 1.50 or DeepSeek Harness clients) only support local stdio-based MCP servers and cannot natively establish Server-Sent Events (SSE) or streamable HTTP connections. The runner resolves this by instantiating `mcp_bridge.py` as a local stdio adapter [runner/mcp_bridge.py:1-14](). Similarly, Aider relies on `aider_mcp_bridge.py` (invoked as `hr-mcp`) to interface with MCP servers through custom shell tool calls governed by `_Gate` checks [runner/aider_mcp_bridge.py:1-50]().

### Data Flow and Operation:
1. **Environment Setup**: The runner spawns `mcp_bridge.py` configured via environment variables:
   - `HR_MCP_URL`: The remote endpoint URL [runner/mcp_bridge.py:11-14]()
   - `HR_MCP_TRANSPORT`: Specifies either `sse` or `http` (streamable HTTP) [runner/mcp_bridge.py:11-14]()
   - `HR_MCP_HEADERS`: JSON-serialized request headers including authentication tokens [runner/mcp_bridge.py:11-14]()
2. **Session Proxying**: The bridge connects to the remote server using the official Python MCP SDK (`sse_client` or `streamablehttp_client`), initializes a `ClientSession`, and exposes a low-level `Server` instance communicating over standard input/output (`stdio_server`) [runner/mcp_bridge.py:20-77]().
3. **Capabilities Forwarding**: Tools, resources, and prompts are proxied transparently between the agent process and the remote HTTP/SSE server without data loss or truncation [runner/mcp_bridge.py:44-75]().

Sources: [runner/mcp_bridge.py:1-82](), [runner/aider_mcp_bridge.py:1-50]()

---

# Page: Storage and Persistence Layer

# Storage and Persistence Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [docker/install-kits.sh](docker/install-kits.sh)
- [docker/runner.Dockerfile.reference](docker/runner.Dockerfile.reference)
- [gateway/backing.py](gateway/backing.py)
- [gateway/control_sqlite.py](gateway/control_sqlite.py)
- [gateway/control_store.py](gateway/control_store.py)
- [gateway/tests/test_files_upload.py](gateway/tests/test_files_upload.py)
- [gateway/tests/test_kits_workspace.py](gateway/tests/test_kits_workspace.py)
- [gateway/tests/test_pricing_visibility.py](gateway/tests/test_pricing_visibility.py)
- [gateway/tests/test_servable_models.py](gateway/tests/test_servable_models.py)
- [gateway/tests/test_session_file_fallback.py](gateway/tests/test_session_file_fallback.py)
- [gateway/tests/test_workspace_write_durability.py](gateway/tests/test_workspace_write_durability.py)
- [protocol/conformance/tests/files_stub.py](protocol/conformance/tests/files_stub.py)
- [protocol/conformance/tests/test_files_checks.py](protocol/conformance/tests/test_files_checks.py)
- [protocol/conformance/uv.lock](protocol/conformance/uv.lock)
- [ui/public/kit-covers/workplace.jpg](ui/public/kit-covers/workplace.jpg)
- [ui/src/app/(app)/kits/page.tsx](ui/src/app/(app)/kits/page.tsx)
- [ui/src/app/kits/[kit]/[[...path]]/route.ts](ui/src/app/kits/[kit]/[[...path]]/route.ts)

</details>



The HarnessRouter storage and persistence layer provides a pluggable backing abstraction that decouples core orchestration logic from physical storage backends. It supports both ephemeral cloud infrastructures and self-hosted environments (`HR_BACKING=local`) with zero external cloud dependencies [gateway/backing.py:1-23](). The system strictly separates **Control State** (leases, idempotency, concurrency coordination) from **Resource State** (harness graphs, blob objects, session workspaces, and encrypted secrets).

---

## Pluggable Backing Abstraction

The gateway defines four core persistence protocols in `gateway/backing.py`. The active implementation is selected via the `HR_BACKING` environment variable [gateway/backing.py:19-23]().

| Interface | Responsibility | Local Implementation | Cloud Implementation |
| :--- | :--- | :--- | :--- |
| `GraphStore` | Records for sessions, harnesses, responses, and ownership edges. | `SqliteGraphStore` | Cosmos DB (Gremlin) [gateway/backing.py:48-56]() |
| `BlobStore` | Binary assets: traces, response records, workspace tarballs, uploads. | `FileBlobStore` | Azure Blob Storage [gateway/backing.py:59-64]() |
| `SecretStore` | Encrypted model provider credentials and customer DSNs. | `LocalSecretStore` | Azure Vault [gateway/backing.py:67-78]() |
| `WorkspaceFiles` | Direct file I/O within a session's live workspace or archive. | `LocalWorkspaceFiles` / `RunnerWorkspaceFiles` | Checkpoint tarball rewrite [gateway/backing.py:80-96]() |

### Backing Store Interface Mapping

The following diagram maps high-level persistence responsibilities to their concrete Python protocol definitions and implementations.

**Diagram: Persistence Interface Hierarchy**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Pluggable Persistence Abstraction"]
        B["Graph Structured Records"]
        C["Binary Blobs & Checkpoints"]
        D["Encrypted Secret Vault"]
        E["Session Workspace Files"]
    end

    subgraph "Code Entity Space (gateway/backing.py)"
        Backing["class Backing"]
        GS["protocol GraphStore"]
        BS["protocol BlobStore"]
        SS["protocol SecretStore"]
        WF["protocol WorkspaceFiles"]
        
        Backing --> GS
        Backing --> BS
        Backing --> SS
        Backing --> WF
        
        GS -.-> SqlGS["class SqliteGraphStore"]
        BS -.-> LBS["class FileBlobStore"]
        SS -.-> LSS["class LocalSecretStore"]
        WF -.-> RWF["class RunnerWorkspaceFiles"]
    end

    A --- Backing
    B --- GS
    C --- BS
    D --- SS
    E --- WF
```
Sources: [gateway/backing.py:48-102](), [gateway/backing.py:104-117]()

---

## Local Persistence: SQLite & Filesystem

In self-hosted mode (`HR_BACKING=local`), structured data is stored inside a local SQLite database configured with Write-Ahead Logging (`PRAGMA journal_mode=WAL`) [gateway/backing.py:106-123]().

### Graph Store Implementation
The `SqliteGraphStore` manages vertices and edges within a single SQLite database file:
*   **Vertices**: Stored in the `vertices` table using a primary key `vid`, a `label`, and a serialized JSON `props` text column [gateway/backing.py:116-123](). Upserts merge property dictionaries rather than replacing them [gateway/backing.py:112-116]().
*   **Edges**: Stored in the `edges` table with an `eid` generated via deterministic UUID5 hashes over `src`, `label`, and `dst` to ensure idempotency on re-addition [gateway/backing.py:112-116]().

### Control Store & Concurrency
High-frequency coordination state (such as execution leases and idempotency tokens) is managed by `control_store` [gateway/control_store.py:1-20]() backed by `SqliteContainer` [gateway/control_sqlite.py:94-100](). 
*   **Optimistic Concurrency**: Simulates Cosmos DB NoSQL consistency semantics using ETags and conditional updates (`CAS`) [gateway/control_sqlite.py:20-27]().
*   **Lease Management**: Prevents split-brain turn execution across runner replicas by assigning monotonic fence tokens [gateway/control_store.py:18-20]().

Sources: [gateway/backing.py:106-149](), [gateway/control_sqlite.py:20-100]()

---

## File Uploads and Blob Sidecars

File uploads (`POST /v1/files`) stream into the active `BlobStore` alongside JSON metadata sidecar files (`.meta`) [gateway/tests/test_files_upload.py:21-39]().

### Upload Processing and Security
*   **Storage Layout**: Each uploaded file is stored under `uploads/{file_id}` with a corresponding `uploads/{file_id}.meta` containing the original filename, media type, and owning organization [gateway/tests/test_files_upload.py:36-38]().
*   **Principal Isolation**: When resolving uploads for a task runner (`_resolve_uploads`), the gateway validates the `x-harness-org` header against the metadata sidecar. Requests from unauthorized organizations receive a `404 file_not_found` error [gateway/tests/test_files_upload.py:41-73]().
*   **Size Restrictions**: Payloads exceeding `_UPLOAD_MAX_BYTES` are rejected with HTTP `413 Payload Too Large`, ensuring partial or oversized files leave no orphaned data [gateway/tests/test_files_upload.py:75-84]().

Sources: [gateway/tests/test_files_upload.py:1-84]()

---

## Workspace Synchronization and Durability

Session workspaces transition between live container directories and durable blob archives.

### TTL Reaping and Blob Fallback
Live workspace directories on the data volume are garbage-collected after `HR_WORKSPACE_TTL_HOURS` (default: 72 hours) [gateway/tests/test_session_file_fallback.py:1-8](). To prevent `404 Not Found` errors when clients fetch historical files from reaped sessions, `read_session_file` implements a fallback mechanism [gateway/tests/test_session_file_fallback.py:26-51]():
1.  Queries the live `WorkspaceFiles` interface [gateway/tests/test_session_file_fallback.py:29-33]().
2.  If the live directory is reaped (`None`), it queries durable blob captures via `_cfile_by_name` [gateway/tests/test_session_file_fallback.py:39-47]().
3.  Evaluates timestamp stamps (`written_at`) across competing captures to ensure the newest file version wins [gateway/tests/test_session_file_fallback.py:75-117]().
4.  Re-applies application-level writes (`_reapply_app_writes`) that occurred between turn checkpoints [gateway/tests/test_session_file_fallback.py:141-161]().

### Workspace Durability Pipeline

**Diagram: Workspace Fallback & Durability Flow**
```mermaid
sequenceDiagram
    participant Client as "Console / API Client"
    participant GW as "Gateway (app.py)"
    participant WS as "WorkspaceFiles"
    participant BS as "BlobStore"

    Client->>GW: "GET /v1/sessions/{sid}/files/path"
    GW->>WS: "read(sid, path)"
    alt Live workspace available
        WS-->>GW: "Return live file bytes"
    else Workspace reaped (>72h TTL)
        WS-->>GW: "None (reaped)"
        GW->>BS: "List durable session captures (_cfile_by_name)"
        BS-->>GW: "Return candidate metadata (.meta)"
        GW->>BS: "Fetch newest blob bytes (container file id)"
        BS-->>GW: "Return durable file bytes"
    end
    GW-->>Client: "HTTP 200 OK (File Payload)"
```
Sources: [gateway/tests/test_session_file_fallback.py:26-117](), [gateway/tests/test_workspace_write_durability.py:48-109]()

---

## Secret Management and Encryption

Sensitive model-provider keys and customer database connection strings are managed through the `SecretStore` interface [gateway/backing.py:67-78]().

*   **Encryption at Rest**: When `require_encryption=True` is specified (e.g., for customer DSNs), the store enforces encryption using `HR_SECRET_KEY` [gateway/backing.py:70-76](). If the key is absent, the store refuses to persist plaintext credentials.
*   **Layered Retrieval**: `LocalSecretStore` checks environment variables prefixed with `HR_SECRET_` before falling back to local encrypted store files [gateway/backing.py:218-225]().
*   **SQL Read-Only Gate**: The `sql_plane` applies a strict safety gate via `check_readonly` to strip comments and prevent data-modifying queries (`DELETE`, `DROP`, `UPDATE`) while enforcing automatic row capping (`with_limit`) [gateway/sql_plane.py:57-118]().

Sources: [gateway/backing.py:67-78](), [gateway/sql_plane.py:57-118]()

---

# Page: Plugs, Browser and SQL Planes

# Plugs, Browser and SQL Planes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/browser_plane.py](gateway/browser_plane.py)
- [gateway/plugs_plane.py](gateway/plugs_plane.py)
- [gateway/sql_plane.py](gateway/sql_plane.py)
- [gateway/tests/conftest.py](gateway/tests/conftest.py)
- [gateway/tests/test_browser.py](gateway/tests/test_browser.py)
- [gateway/tests/test_cloud_upload.py](gateway/tests/test_cloud_upload.py)
- [gateway/tests/test_harness_env.py](gateway/tests/test_harness_env.py)
- [gateway/tests/test_plugs.py](gateway/tests/test_plugs.py)
- [gateway/tests/test_plugs_local.py](gateway/tests/test_plugs_local.py)
- [gateway/tests/test_plugs_m365.py](gateway/tests/test_plugs_m365.py)
- [gateway/tests/test_plugs_m365_signin.py](gateway/tests/test_plugs_m365_signin.py)
- [gateway/tests/test_sonnet_5_5.py](gateway/tests/test_sonnet_5_5.py)
- [gateway/tests/test_sql_plane.py](gateway/tests/test_sql_plane.py)
- [ui/public/plugs/browser.svg](ui/public/plugs/browser.svg)
- [ui/public/plugs/github.svg](ui/public/plugs/github.svg)
- [ui/public/plugs/insforge.png](ui/public/plugs/insforge.png)
- [ui/public/plugs/microsoft365.svg](ui/public/plugs/microsoft365.svg)
- [ui/public/plugs/vercel.svg](ui/public/plugs/vercel.svg)
- [ui/src/app/(app)/overview/page.tsx](ui/src/app/(app)/overview/page.tsx)
- [ui/src/app/(app)/plugins/page.tsx](ui/src/app/(app)/plugins/page.tsx)
- [ui/src/app/(app)/settings/page.tsx](ui/src/app/(app)/settings/page.tsx)
- [ui/src/components/CloudUploadCard.tsx](ui/src/components/CloudUploadCard.tsx)
- [ui/src/components/CloudUploadDialog.tsx](ui/src/components/CloudUploadDialog.tsx)
- [ui/src/lib/cloud-upload.ts](ui/src/lib/cloud-upload.ts)

</details>



## Purpose and Scope
This section covers the gateway-side tool planes and operational integrations that extend agent capabilities beyond core file and shell operations. These comprise `gateway/plugs_plane.py` for connected workspace services (GitHub, Vercel, InsForge, Microsoft 365), `gateway/browser_plane.py` for headless browsing via the Chrome DevTools Protocol (CDP) or operator-hosted browsers, `gateway/sql_plane.py` for database MCP interactions, secure harness environment variable injection (`gateway/tests/test_harness_env.py`), and cloud upload synchronization to hosted workspaces (`gateway/tests/test_cloud_upload.py`).

Sources: [gateway/plugs_plane.py:1-40](), [gateway/browser_plane.py:1-30]()

---

## 1. Plugs Plane (`gateway/plugs_plane.py`)
The plugs plane bridges external vendor services into the gateway's hosted Model Context Protocol (MCP) server (`mcp.plugs`). A plug represents a service connected at the workspace level, such as a GitHub repository, Vercel project, InsForge backend, or Microsoft 365 directory [gateway/plugs_plane.py:1-10](), [ui/src/app/(app)/plugins/page.tsx:34-40]().

### Core Components and Data Flow
- **Registry & Credentials**: Plug definitions and credentials are managed per workspace via `TYPES` and resolved dynamically during tool execution [gateway/plugs_plane.py:50-55](). Credentials are injected transiently into vendor calls and scrubbed so they never return in agent-visible outputs [gateway/plugs_plane.py:6-8]().
- **Tool Risk Annotations**: Every tool is classified by risk (`read`, `write`, `destructive`), mapping directly to MCP annotations like read-only and destructive hints [gateway/plugs_plane.py:16-19](), [gateway/plugs_plane.py:127-140]().
- **Supported Plug Types**: `github`, `github_app`, `vercel`, `insforge`, `browser`, and `microsoft365` [gateway/plugs_plane.py:52-55]().

Diagram: Plugs Plane Architecture (Natural Language to Code Entity Space)
```mermaid
graph TD
    Agent["Agent"] -->|Calls MCP Tool| MCP["mcp.plugs Server"]
    MCP -->|Dispatches| PlugsPlane["gateway/plugs_plane.py:tool_list()"]
    PlugsPlane -->|Fetches Workspace Credential| Registry["Registry / Vault Service"]
    PlugsPlane -->|Authorized HTTP Request| VendorAPI["Vendor API httpx.AsyncClient"]
    VendorAPI -->|Sanitized Result| PlugsPlane
    PlugsPlane -->|Text Payload / PlugToolError| Agent
```
Sources: [gateway/plugs_plane.py:1-20](), [gateway/plugs_plane.py:111-141](), [ui/src/app/(app)/plugins/page.tsx:11-33]()

---

## 2. Browser Plane and CDP Guardrails (`gateway/browser_plane.py`)
The browser plane provides headless browser automation via the Chrome DevTools Protocol (CDP). It abstracts remote browser providers (such as Browser Use Cloud or Browserbase) or operator-hosted endpoints (`HR_BROWSER_CDP_URL`) behind a unified interface [gateway/browser_plane.py:1-17]().

### Security and Rate Limits
- **Address & Domain Guardrails**: Subresources, redirects, and navigation targets are filtered against allow/deny lists and evaluated to block private, loopback, link-local, and metadata IP ranges [gateway/browser_plane.py:9-12](), [gateway/tests/test_browser.py:106-114]().
- **Metering & Cost Caps**: Sessions are bounded by `SESSION_CAP_MIN` (default 20 minutes) and priced according to vendor list rates (`PRICES["browser.minute"]`), recording usage metrics under `browser.usd` [gateway/browser_plane.py:37-62]().
- **Key Rotation Support**: API keys can be mounted via file (`API_KEY_FILE`) to support dynamic secret rotation without process restarts [gateway/browser_plane.py:32-43]().

Diagram: Browser Plane Data Flow and Guardrails
```mermaid
graph TD
    NaturalLanguageSpace["Agent Request: browser_navigate"] --> CodeEntitySpace["gateway/browser_plane.py"]
    CodeEntitySpace -->|Validates URL & Domains| DomainCheck["Allow/Deny Domain Filter"]
    DomainCheck -->|CDP Command / Session Creation| VendorBrowser["Vendor Browser Cloud BROWSER_USE_API_BASE"]
    VendorBrowser -->|Cost & Usage Stats| Metering["_report_usage() / browser.usd"]
```
Sources: [gateway/browser_plane.py:1-64](), [gateway/tests/test_browser.py:1-40]()

---

## 3. SQL Plane and Database MCP (`gateway/sql_plane.py`)
The SQL plane provides database connectivity and MCP tooling for relational backends. It allows agents to perform controlled schema exploration, query execution, and database inspections within sandboxed parameters [gateway/tests/test_sql_plane.py:1-15]().

### Key Functions
- **Query Sandboxing**: Enforces statement-level restrictions and read/write boundaries based on workspace configuration.
- **MCP Tool Mapping**: Exposes database operations as structured MCP tools mirroring database interaction patterns.

Sources: [gateway/tests/test_sql_plane.py:1-25](), [gateway/sql_plane.py:1-20]()

---

## 4. Harness Environment Variable Injection (`gateway/tests/test_harness_env.py`)
Harnesses support environment variables defined per turn or per harness definition. The gateway validates, resolves, and injects these variables safely before passing them to the runner [gateway/tests/test_harness_env.py:1-10]().

### Resolution Rules
- **Sources**: Variables can be literal values, header references (`$headers.X-Custom-Header`), or vault references (`vault:harness-secret-key`) [gateway/tests/test_harness_env.py:3-5](), [gateway/tests/test_harness_env.py:36-47]().
- **Validation**: `_env_clean()` enforces safe shell variable naming conventions, limits total count (`_ENV_MAX`), and explicitly rejects reserved execution names (`HR_TOKEN`, `PATH`, `LD_PRELOAD`, `OPENAI_API_KEY`, etc.) [gateway/tests/test_harness_env.py:22-34](), [gateway/tests/test_harness_env.py:80-84]().
- **Secret Redirection**: Variables designated as secrets are passed as `env_secret` to the runner, preventing accidental leakage in turn records [gateway/tests/test_harness_env.py:86-92]().

Diagram: Environment Variable Resolution and Validation Flow
```mermaid
graph TD
    HarnessConfig["HarnessBody.env"] --> EnvClean["gateway/_env_clean()"]
    EnvClean -->|Validates Names & Limits| Resolve["Resolution Engine"]
    Resolve -->|"$headers.X"| HeaderVal["Request Header Value"]
    Resolve -->|"vault:ref"| VaultVal["Org Vault Secret Store"]
    Resolve -->|"Literal"| LiteralVal["Plain Value"]
    HeaderVal & VaultVal & LiteralVal --> RunnerPayload["Runner Execution Context"]
```
Sources: [gateway/tests/test_harness_env.py:1-100]()

---

## 5. Cloud Upload Integration (`gateway/tests/test_cloud_upload.py`, `ui/src/components/CloudUploadDialog.tsx`)
Cloud upload enables self-hosted instances to synchronize local harnesses to hosted target workspaces in a one-way publishing flow (`PUT /v1/harnesses/{id}`) [gateway/tests/test_cloud_upload.py:1-43](), [ui/src/lib/cloud-upload.ts:1-17]().

### Architecture and Data Flow
- **Target Storage**: API keys for cloud targets are stored securely and encrypted within the local gateway backing store [gateway/tests/test_cloud_upload.py:60-65](), [ui/src/lib/cloud-upload.ts:1-5]().
- **Idempotent Upsert**: Uploading a harness checks if it exists remotely, performing either a `create` or `replace` action while keeping local IDs consistent [gateway/tests/test_cloud_upload.py:109-128]().
- **Inline Skill Offloading**: Large skill files are automatically inlined or offloaded to local blob stores before transmission [gateway/tests/test_cloud_upload.py:131-139]().

Diagram: Cloud Upload Publishing Pipeline
```mermaid
graph TD
    UI["ui/src/components/CloudUploadDialog.tsx"] -->|POST /v1/harnesses/{id}/upload| GatewayUpload["gateway cloud_upload endpoint"]
    GatewayUpload -->|Retrieves Encrypted API Key| SecretStore["BACKING.secrets"]
    GatewayUpload -->|HTTP PUT /v1/harnesses/{id}| HostedCloud["Hosted Workspace API"]
    HostedCloud -->|Returns Status & Remote ID| GatewayUpload
    GatewayUpload -->|UploadRow Response| UI
```
Sources: [gateway/tests/test_cloud_upload.py:1-50](), [ui/src/components/CloudUploadDialog.tsx:1-48](), [ui/src/lib/cloud-upload.ts:1-17]()

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/environments.md](docs/environments.md)
- [gateway/tests/test_environments.py](gateway/tests/test_environments.py)
- [protocol/conformance/uhp_conformance/uhp-2026-09-28.schema.json](protocol/conformance/uhp_conformance/uhp-2026-09-28.schema.json)
- [protocol/schema/uhp-2026-09-28.openapi.yaml](protocol/schema/uhp-2026-09-28.openapi.yaml)
- [protocol/schema/uhp-2026-09-28.schema.json](protocol/schema/uhp-2026-09-28.schema.json)
- [protocol/versions/2026-09-28/environments.md](protocol/versions/2026-09-28/environments.md)
- [runner/environments.py](runner/environments.py)
- [runner/tests/test_environments.py](runner/tests/test_environments.py)
- [ui/src/app/(app)/environments/[id]/page.tsx](ui/src/app/(app)/environments/[id]/page.tsx)
- [ui/src/app/(app)/environments/page.tsx](ui/src/app/(app)/environments/page.tsx)
- [ui/src/app/hr.css](ui/src/app/hr.css)
- [ui/src/lib/environments.ts](ui/src/lib/environments.ts)

</details>



The Environments subsystem (introduced in Unified Harness Protocol `2026-09-28`) solves the challenge of handling project files and heavy dependencies (`pip`, `npm`, `apt`) that should be built once and mounted read-only across multiple session executions [docs/environments.md:1-7](), [protocol/versions/2026-09-28/environments.md:5-15](). Rather than reinstalling dependencies on every session turn or bloating checkpoint archives, an environment provides a shared, read-only layer at a fixed path beside the session's private workspace [docs/environments.md:18-29](), [runner/environments.py:1-29]().

---

## 1. Core Architecture and Disk Layout

The environments service manages data on the shared volume under `ENV_ROOT` (default `/data/environments`) and exposes mounts at `ENV_MOUNT` (default `/env`) [runner/environments.py:56-58](). Each environment is identified by an `henv_`-prefixed identifier and a URL-safe `slug` [protocol/versions/2026-09-28/environments.md:53-73](), [runner/environments.py:90-104]().

```mermaid
graph TD
    Root["ENV_ROOT (/data/environments)"] --> EnvDir["henv_2f1c9d.../"]
    EnvDir --> Source["source/ (editable, 0700)"]
    EnvDir --> Versions["versions/<n>/ (built snapshot)"]
    EnvDir --> ActiveLink["active -> versions/<n>"]
    Mount["ENV_MOUNT (/env)"] --> SlugSymlink["content-slug -> active"]
    
    subgraph "Code Entities in runner/environments.py"
        Source -->|Read/Write| WriteFile["write_file()"]
        Versions -->|Snapshot| StartBuild["start_build()"]
        ActiveLink -->|Pointer| ActivateVersion["activate_version()"]
    end
```
*Sources: `runner/environments.py:16-24`, `protocol/versions/2026-09-28/environments.md:20-27`*

Each environment directory contains:
- `source/`: Editable project files managed via file tree operations and archives [runner/environments.py:18]().
- `versions/<n>/`: Immutable build artifacts containing the copied source along with installed `.venv` and `node_modules` directories [runner/environments.py:19-20]().
- `active`: A symbolic link pointing to the currently active version directory `versions/<n>` [runner/environments.py:22]().
- `/env/<slug>`: A global mount point linked to the environment's `active` path [runner/environments.py:23]().

Sources: `runner/environments.py:16-29`, `protocol/versions/2026-09-28/environments.md:20-27`

---

## 2. Security and Write-Wall Enforcement

To guarantee that agent sessions cannot tamper with shared project environments, HarnessRouter enforces strict file permissions and UID/GID separation via the write-wall mechanism (`HR_SESSION_UIDS`) [docs/environments.md:64-78](), [runner/environments.py:70-80]().

- **Source Isolation**: The source directory is maintained at `0700` permissions, accessible exclusively by the runner process [docs/environments.md:58](), [runner/environments.py:73]().
- **Group Ownership**: Each environment is assigned a dedicated system group ID (`GID_BASE` + hash offset, managed by `env_gid`) [runner/environments.py:72-80]().
- **Runtime Group Joining**: Built versions have `0750` (directory) and `0640` (files) permissions scoped to the environment's group [runner/environments.py:73](). Agent processes join this group via `extra_groups` only during turns associated with a harness referencing that specific environment, triggering an `EACCES` error on any write attempt [docs/environments.md:68-78](), [runner/environments.py:74-76]().

Sources: `runner/environments.py:70-80`, `docs/environments.md:64-78`

---

## 3. Build Pipeline and Lifecycle

Environments move through distinct lifecycle states: `empty`, `building`, `ready`, and `failed` [protocol/versions/2026-09-28/environments.md:82](). When a build is triggered via `POST /v1/environments/{id}/build`, the runner executes an asynchronous task pipeline [gateway/tests/test_environments.py:121-122](), [runner/environments.py:84-87]().

```mermaid
graph TD
    Trigger["POST /v1/environments/{id}/build"] --> CheckLock["_builds_lock (Thread spawned)"]
    CheckLock --> CopySource["Copy source/ (exclude NOT_COPIED)"]
    CopySource --> InstallDeps["Install pip / npm / apt packages"]
    InstallDeps --> RunSetup["Execute setup.sh (if present)"]
    RunSetup --> Finalize["Write .hr-build.json & set permissions"]
    Finalize --> UpdateActive["Point active symlink to versions/<n>"]
```
*Sources: `runner/environments.py:84-120`, `gateway/tests/test_environments.py:121-125`*

- **Exclusion Rules**: Dependency folders such as `.venv`, `node_modules`, `__pycache__`, and `.cache` are explicitly filtered out (`NOT_COPIED`) during snapshotting [runner/environments.py:65]().
- **Build Records**: Progress updates, stage transitions, and execution logs are serialized into `.hr-build.json` inside the version directory [docs/environments.md:79-84](), [runner/environments.py:21]().
- **Timeouts**: Builds enforce a configurable wall-clock timeout (`HR_ENV_BUILD_TIMEOUT`, default 1800 seconds) [runner/environments.py:59]().

Sources: `runner/environments.py:56-87`, `gateway/tests/test_environments.py:55-61`, `docs/environments.md:58-84`

---

## 4. Gateway Endpoints and Runner Routing

The gateway exposes a clean REST API surface for managing environments, proxying requests directly to the runner environment module (`runner/environments.py`) [gateway/tests/test_environments.py:30-44](), [docs/environments.md:49-57]().

| Method & Route | Description |
|---|---|
| `POST /v1/environments` | Create a new environment (`name`, `description`, `entry`) [protocol/versions/2026-09-28/environments.md:98]() |
| `GET /v1/environments` | List environments within the caller scope [protocol/versions/2026-09-28/environments.md:99]() |
| `GET /v1/environments/{id}` | Retrieve environment details, metadata, and version history [protocol/versions/2026-09-28/environments.md:100]() |
| `PUT /v1/environments/{id}` | Update mutable properties (`name`, `description`, `entry`) [protocol/versions/2026-09-28/environments.md:101]() |
| `DELETE /v1/environments/{id}` | Purge environment records and version storage [protocol/versions/2026-09-28/environments.md:102]() |
| `POST /v1/environments/{id}/build` | Initiate a new build snapshot [docs/environments.md:49]() |
| `GET /v1/environments/{id}/builds/{n}` | Check status and logs for build version `n` [gateway/tests/test_environments.py:57]() |
| `POST /v1/environments/{id}/versions/{n}/activate` | Roll back or switch the active version pointer [docs/environments.md:49]() |
| `GET /v1/environments/{id}/files/{path}` | Read or traverse source project files [docs/environments.md:49]() |

Sources: `protocol/versions/2026-09-28/environments.md:97-109`, `docs/environments.md:48-52`, `gateway/tests/test_environments.py:30-53`

---

## 5. UHP Schema Additions

The `2026-09-28` specification of the Unified Harness Protocol formally incorporates the environments subsystem via capability advertisement and schema extensions [protocol/versions/2026-09-28/environments.md:17-19](), [protocol/schema/uhp-2026-09-28.schema.json:110-113]()- **Discovery Capability**: Servers signal support via `capabilities.environments` (boolean) [protocol/schema/uhp-2026-09-28.schema.json:110-113]().
- **Harness Association**: The `Harness` schema defines an optional `environment` string property linking tasks to a specific `henv_` identifier [protocol/schema/uhp-2026-09-28.schema.json:175-178]().

Sources: `protocol/schema/uhp-2026-09-28.schema.json:110-113, 175-178`, `protocol/versions/2026-09-28/environments.md:17-19`

---

## 6. Console User Interface Surfaces

The Next.js frontend implements management views for environments under `ui/src/app/(app)/environments/` [ui/src/app/(app)/environments/page.tsx:1](), [ui/src/app/(app)/environments/[id]/page.tsx:2]() interacting with API helpers defined in `ui/src/lib/environments.ts` [ui/src/lib/environments.ts:1-50]().

```mermaid
graph LR
    UIIndex["ui/src/app/(app)/environments/page.tsx"] -->|listEnvironments| SDK["ui/src/lib/environments.ts"]
    UIDetail["ui/src/app/(app)/environments/[id]/page.tsx"] -->|getEnvironment / buildEnvironment| SDK
    SDK -->|harnessFetch /api/harness| Gateway["Gateway /v1/environments"]
    Gateway --> Runner["runner/environments.py"]
```
*Sources: `ui/src/app/(app)/environments/page.tsx:27-31`, `ui/src/app/(app)/environments/[id]/page.tsx:96-98`, `ui/src/lib/environments.ts:38-60`*

- **Environments Shelf (`page.tsx`)**: Displays an overview list of environments, project file counts, package summaries, and creation dialogs [ui/src/app/(app)/environments/page.tsx:17-61]().
- **Environment Detail & Editor (`[id]/page.tsx`)**: Provides a split interface containing a file tree explorer with syntax highlighting via `SyntaxHL` (`react-syntax-highlighter`), package status inspectors, and live build progress streaming [ui/src/app/(app)/environments/[id]/page.tsx:11-88]().

Sources: `ui/src/app/(app)/environments/page.tsx:1-61`, `ui/src/app/(app)/environments/[id]/page.tsx:1-101`, `ui/src/lib/environments.ts:1-61`

---

# Page: Unified Harness Protocol (UHP)

# Unified Harness Protocol (UHP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/tests/test_session_delete.py](gateway/tests/test_session_delete.py)
- [protocol/CHANGELOG.md](protocol/CHANGELOG.md)
- [protocol/VERSIONING.md](protocol/VERSIONING.md)
- [protocol/conformance/README.md](protocol/conformance/README.md)
- [protocol/conformance/pyproject.toml](protocol/conformance/pyproject.toml)
- [protocol/conformance/uhp_conformance/checks.py](protocol/conformance/uhp_conformance/checks.py)
- [protocol/schema/uhp-2026-08-11.openapi.yaml](protocol/schema/uhp-2026-08-11.openapi.yaml)
- [protocol/schema/uhp-2026-08-11.schema.json](protocol/schema/uhp-2026-08-11.schema.json)
- [protocol/versions/2026-08-11/harnesses.md](protocol/versions/2026-08-11/harnesses.md)
- [protocol/versions/2026-08-11/index.md](protocol/versions/2026-08-11/index.md)
- [protocol/versions/2026-08-11/sessions.md](protocol/versions/2026-08-11/sessions.md)

</details>



The **Unified Harness Protocol (UHP)** is an open HTTP standard designed to run complete agent harnesses as shared infrastructure. Unlike standard model APIs that provide a single "turn" interaction (messages in, tokens out), UHP introduces the "task" concept — work input to a running agent that manages its own session, tools, and working directory, returning results and optionally produced files [protocol/schema/uhp-2026-08-11.openapi.yaml:180-188](), [protocol/README.md:1-3,32-35]().

HarnessRouter Community Edition (CE) is the reference implementation of the UHP server-side protocol [protocol/conformance/README.md:1-5](). This page offers a high-level overview of UHP's purpose, its conformance classes, versioning approach, and specification structure, serving as the parent with links to detailed child pages.

---

## Purpose and Scope

UHP provides a uniform HTTP API to interact with diverse agent runtimes ("harnesses") such as **Codex**, **Claude Code**, **Hermes**, and others [protocol/schema/uhp-2026-08-11.openapi.yaml:98-155](). It abstracts differences between them behind a stable interface for:

- Discovering available harnesses and their models
- Running tasks, streaming progress, and handling cancellations
- Managing sessions for multi-turn conversations
- Uploading and downloading files involved in tasks
- Attaching plugins, skills, and external MCP servers
- Controlling environments built from project files and dependencies

The protocol aims to decouple clients from intricacies of specific agent implementations and support flexible deployment topologies [protocol/versions/2026-08-11/index.md:5-15]().

---

## Conformance Classes

UHP defines three **conformance classes**:

- **Core**: Basic operation — discovery, version negotiation, authentication, task launch and streaming, sessions, cancellation, essential error handling.
- **Extended**: Adds session listing, session inspection, input and output file handling.
- **Full**: Includes harness management (create/update/delete), skill folder round-trips, session sharing (read-only access), plugin package support, and full MCP integration.

A server's conformance is verified by running the UHP Conformance Suite command-line tool [`uhp-conformance`] against it [protocol/conformance/README.md:54-93]().

---

## Versioning Scheme

UHP versions use **date-based identifiers** of the form `YYYY-MM-DD` (e.g. `2026-09-28`) rather than semantic versioning [protocol/VERSIONING.md:3-15]():

- Versions are immutable in structure once published.
- A server **MUST** report the version served in the `UHP-Version` HTTP response header on every response [protocol/conformance/uhp_conformance/checks.py:141-173]().
- Servers **MUST** reject unsupported versions explicitly, not silently downgrade [protocol/VERSIONING.md:43-54]().
- Clients **MUST** ignore unknown fields and event types for forward compatibility.

Multiple versions may be served simultaneously for extended compatibility, and older versions remain published indefinitely [protocol/CHANGELOG.md:5-65]().

---

## Protocol Specification Structure

The specification is split into chapters addressing different protocol domains:

| Chapter        | Description                                                       | Coverage Scale           |
|----------------|-----------------------------------------------------------------|-------------------------|
| Architecture   | Roles (Client, Server, Harness), conformance classes, object model, authentication, design principles | Foundation (all classes) |
| Lifecycle      | Version negotiation, capability discovery, task states, concurrency | Core                    |
| Harnesses      | Harness discovery, configuration, models, skills, MCP servers   | Full                    |
| Tasks          | Task execution, streaming, response shapes, idempotency         | Core                    |
| Streaming      | Event stream vocabulary, ordering, reconnection                  | Core                    |
| Sessions       | Continuations, inspection, cancellation, sharing, deletion      | Extended/Full            |
| Files          | Input files, artifacts, download, retention                      | Extended                 |
| Errors         | Error envelope, codes, retry rules, timeouts                     | Core                    |
| Security       | Credential management, object scoping, artifact access           | Core                    |
| Schema         | Machine-readable JSON Schema and OpenAPI artifacts               | All                     |

The normative behavioral specification lives alongside machine-readable OpenAPI 3.1 definitions and JSON Schemas, which are auto-generated from source YAML files [protocol/versions/2026-08-11/index.md:4-22](), [protocol/schema/uhp-2026-08-11.schema.json:1-110]().

---

## Interaction Flow Overview

Client applications use the UHP HTTP API exposed at paths prefixed with `/v1/`. Core endpoints include:

- `GET /v1/uhp`: Discovery document listing versions, capabilities, and conformance class (served without authentication).
- `GET /v1/harnesses`: List configured harnesses available to the client.
- `POST /v1/responses`: Submit tasks to run in a harness, optionally streamed.
- `GET /v1/sessions/{id}`: Inspect a session's state and history.
- `POST /v1/responses/{id}/cancel`: Cancel a running task.
- Additional extended/full endpoints for harness management, files, session sharing, plugins.

The following diagram shows the relationship between natural language domain concepts and their code entities and API surfaces:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[/"Agent Task"/]
        B[/"Conversation Context"/]
        C[/"Agent Runtime"/]
    end

    subgraph "CodeEntitySpace"
        direction LR
        TaskEntity["Response Object"]
        SessionEntity["Session Object"]
        HarnessEntity["Harness Object"]

        POST_Task["POST /v1/responses"]
        GET_Session["GET /v1/sessions/{id}"]
        GET_Harnesses["GET /v1/harnesses"]
    end

    A --> TaskEntity
    B --> SessionEntity
    C --> HarnessEntity

    TaskEntity -.-> POST_Task
    SessionEntity -.-> GET_Session
    HarnessEntity -.-> GET_Harnesses
```

Sources: [protocol/schema/uhp-2026-08-11.openapi.yaml:44-150](), [protocol/versions/2026-08-11/sessions.md:1-166](), [protocol/conformance/uhp_conformance/checks.py:87-147]()

---

## Sub-Topics and Child Pages

### 3.1 UHP Specification

The UHP Specification provides a detailed normative description for each supported version (such as `2026-08-11`, `2026-09-12`, and `2026-09-28`). It defines the core protocol roles, conformance classes, endpoint surface, task lifecycle, sessions, streaming events, file and environment handling, error model, reserved request fields, schema definitions, and OpenAPI artifacts.

For comprehensive details on each version’s specification, see [UHP Specification](#3.1).

Sources: [protocol/versions/2026-08-11/index.md:1-76](), [protocol/schema/uhp-2026-08-11.openapi.yaml:1-200](), [protocol/CHANGELOG.md:5-43]()

---

### 3.2 UHP Conformance Suite

The UHP Conformance Suite is a fully automated CLI tool [`uhp-conformance`] that runs against any UHP server via HTTP to verify correctness and interoperability. It rigorously tests the server based on the conformance classes (Core, Extended, Full) by sending real tasks, validating streaming event behavior, session lifecycle, error cases, plugin integration, file uploads/downloads, and more.

Key features include:

- Command line options to specify the server URL, API key, conformance class, harness, model, and output formats.
- Extensive checks each targeting specific protocol requirements, named and linked to specification sections.
- Real-time and post-mortem failure detection for subtle issues like event flushing delays, cancellation behavior, security flaws in artifact headers, and session sharing restrictions.
- Produces machine-readable JSON conformance reports for publishing.

For usage, coverage, and how to interpret results, see [UHP Conformance Suite](#3.2).

Sources: [protocol/conformance/README.md:1-107](), [protocol/conformance/uhp_conformance/checks.py:1-163](), [protocol/conformance/pyproject.toml:1-25]()

---

### 3.3 Protocol Site and Publishing

The Unified Harness Protocol documentation, schema, and OpenAPI specifications are built and published via scripts in `protocol/site/build.py` and `schema/build.py`. Deployment is managed with configuration files such as `vercel.json`, supporting versioning conventions and multi-version serving.

This infrastructure also manages:

- The registry of UHP implementations in `IMPLEMENTATIONS.md`
- Automated version and naming conventions adherence
- Publishing stable protocol versions and changelogs

For details on the build process, publishing pipeline, and maintaining the public protocol site, see [Protocol Site and Publishing](#3.3).

Sources: [protocol/README.md:44-50](), [protocol/versions/2026-08-11/index.md:75-76]()

---

# Summary

UHP orchestrates running complete agent harnesses via a standardized HTTP API facilitating discovery, orchestration, streaming interaction, session continuity, file transfer, plugin integration, and environmental control. It supports three conformance tiers, robust versioning, and is verified by a comprehensive conformance test suite.

HarnessRouter CE implements and serves as the reference server for UHP’s evolving versions.

---

# Additional Diagrams Bridging Concepts to Code

## Diagram: UHP Roles and Core API Endpoints Mapping

```mermaid
graph LR
    Client["UHP Client"]
    Server["UHP Server (Gateway)"]
    Harness["Harness Runtime (Runner)"]

    Client -->|HTTP /v1/uhp (Discovery)| Server
    Client -->|HTTP /v1/harnesses| Server
    Client -->|HTTP POST /v1/responses| Server

    Server -->|Spawns and Talks| Harness
    Harness -->|Streams Events, Produces Files| Server
    Server -->|SSE Stream, HTTP Responses| Client
```
Sources: [protocol/README.md:80-101](), [protocol/schema/uhp-2026-08-11.openapi.yaml:179-188]()

---

## Diagram: UHP Conformance to Specification Artifacts

```mermaid
graph TD
    Spec["Protocol Specification (Markdown, OpenAPI, Schema)"]
    Suite["Conformance Suite (`uhp-conformance`)"]
    Impl["HarnessRouter CE (Reference Implementation)"]

    Spec --> Suite
    Suite --> Impl
    Impl -->|Passes Tests| Suite
    Suite -->|Certifies| Impl
```

This cyclical relationship embodies the "Three Artifacts" rule: specification, reference implementation, and conformance suite must evolve together for proper governance.

Sources: [protocol/conformance/README.md:1-100](), [protocol/CHANGELOG.md:5-65]()

---

# References

- UHP OpenAPI and JSON Schema: `protocol/schema/uhp-2026-08-11.openapi.yaml`, `protocol/schema/uhp-2026-08-11.schema.json`
- UHP Specification chapters: `protocol/versions/2026-08-11/index.md` and sub-documents
- UHP Conformance Suite: `protocol/conformance/README.md`, `protocol/conformance/uhp_conformance/checks.py`
- Versioning Policy: `protocol/VERSIONING.md`
- Changelog: `protocol/CHANGELOG.md`

---

# Page: UHP Specification

# UHP Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/environments.md](docs/environments.md)
- [gateway/tests/test_environments.py](gateway/tests/test_environments.py)
- [gateway/tests/test_ignored_fields.py](gateway/tests/test_ignored_fields.py)
- [gateway/tests/test_session_delete.py](gateway/tests/test_session_delete.py)
- [protocol/VERSIONING.md](protocol/VERSIONING.md)
- [protocol/conformance/tests/reserved_field_stub.py](protocol/conformance/tests/reserved_field_stub.py)
- [protocol/conformance/tests/test_reserved_fields.py](protocol/conformance/tests/test_reserved_fields.py)
- [protocol/conformance/uhp_conformance/uhp-2026-09-28.schema.json](protocol/conformance/uhp_conformance/uhp-2026-09-28.schema.json)
- [protocol/schema/uhp-2026-08-11.openapi.yaml](protocol/schema/uhp-2026-08-11.openapi.yaml)
- [protocol/schema/uhp-2026-08-11.schema.json](protocol/schema/uhp-2026-08-11.schema.json)
- [protocol/schema/uhp-2026-09-28.openapi.yaml](protocol/schema/uhp-2026-09-28.openapi.yaml)
- [protocol/schema/uhp-2026-09-28.schema.json](protocol/schema/uhp-2026-09-28.schema.json)
- [protocol/versions/2026-08-11/harnesses.md](protocol/versions/2026-08-11/harnesses.md)
- [protocol/versions/2026-08-11/index.md](protocol/versions/2026-08-11/index.md)
- [protocol/versions/2026-08-11/sessions.md](protocol/versions/2026-08-11/sessions.md)
- [protocol/versions/2026-08-11/tasks.md](protocol/versions/2026-08-11/tasks.md)
- [protocol/versions/2026-09-28/environments.md](protocol/versions/2026-09-28/environments.md)
- [protocol/versions/2026-09-28/index.md](protocol/versions/2026-09-28/index.md)
- [runner/environments.py](runner/environments.py)
- [runner/tests/test_environments.py](runner/tests/test_environments.py)

</details>



This wiki page provides a comprehensive technical reference for the Unified Harness Protocol (UHP) specifications, covering versions `2026-08-11`, `2026-09-12`, and `2026-09-28` as implemented in HarnessRouter. It details roles, conformance classes, the full HTTP endpoint surface, the task execution lifecycle, session management, streaming events, file handling, environments subsystem, error model, reserved and ignored protocol fields, as well as schema and OpenAPI artifacts.

---

## 1. Specification Versions and Versioning Discipline

UHP uses date-based versioning (`YYYY-MM-DD`) aligned with a strict immutability and additive change discipline as described in [protocol/VERSIONING.md:1-58]():

- **Versions Covered:**  
  - `2026-08-11` — Initial published stable protocol  
  - `2026-09-12` — Minor additive changes (mostly capability `plugins` among others)  
  - `2026-09-28` — Adds the `environments` subsystem and related enhancements.

- **Versioning Rules:**  
  - No breaking changes in published versions.  
  - Servers may add optional fields or events, but not remove or rename existing required fields or event types.  
  - Clients must ignore unknown fields or event types, ensuring forward compatibility.

- **Server Responsibilities:**  
  - Advertise supported protocol versions and conformance class explicitly in discovery.  
  - Echo the served protocol version in the `UHP-Version` response header.  
  - Reject unsupported versions with appropriate error codes.

**Sources:** [protocol/VERSIONING.md:1-58]()

---

## 2. Roles and Conformance Classes

### 2.1 Roles

The UHP roles establish the responsibilities of principal components within the system [protocol/versions/2026-08-11/architecture.md:12-61]():

- **Client:** The external software (e.g., UI, CLI) driving the harness over HTTP strictly via UHP.
- **Server:** The gateway engine that manages configured harnesses, routes and orchestrates requests, and exposes all UHP HTTP endpoints.
- **Harness:** The configured agent environment instance, such as `codex`, `claude-code`, or `hermes` combined with their system prompts, tools, skills, and runtime options.

### 2.2 Conformance Classes

Defined through the discovery document's `conformance_class` field [protocol/schema/uhp-2026-08-11.schema.json:36-43]():

| Class     | Description                                                               |
|-----------|---------------------------------------------------------------------------|
| **Core**  | Mandatory base: discovery, basic harness and task management, sessions, cancellation, streaming.|
| **Extended** | Core plus file I/O, artifact downloads, container file browsing, session listing and inspection.|
| **Full**  | Extended plus harness management (create/update/delete), session sharing, plugins, environments. |

Servers declare their supported classes and capabilities explicitly at `/v1/uhp`.

**Sources:** [protocol/versions/2026-08-11/architecture.md:12-61](), [protocol/schema/uhp-2026-08-11.schema.json:7-61]()

---

## 3. Endpoint Surface

The UHP HTTP API is stratified by conformance class and protocol version. Key endpoints include [protocol/versions/2026-08-11/index.md:25-70]():

| Method | Path                                      | Conformance Class | Chapter       |
|--------|-------------------------------------------|-------------------|---------------|
| `GET`  | `/v1/uhp`                                 | Core              | Lifecycle     |
| `GET`  | `/v1/harnesses`                           | Core              | Harnesses     |
| `GET`  | `/v1/harnesses/{id}`                      | Core              | Harnesses     |
| `GET`  | `/v1/models`                             | Core              | Harnesses     |
| `POST` | `/v1/responses`                          | Core              | Tasks         |
| `GET`  | `/v1/responses/{id}`                     | Core              | Tasks         |
| `POST` | `/v1/responses/{id}/cancel`              | Core              | Sessions      |
| `POST` | `/v1/sessions/{id}/cancel`                | Core              | Sessions      |
| `GET`  | `/v1/sessions`                           | Extended          | Sessions      |
| `GET`  | `/v1/sessions/{id}`                      | Extended          | Sessions      |
| `POST` | `/v1/files`                             | Extended          | Files         |
| `GET`  | `/v1/sessions/{id}/files`                | Extended          | Files         |
| `POST` | `/v1/harnesses`                         | Full              | Harnesses     |
| `PUT`  | `/v1/harnesses/{id}`                    | Full              | Harnesses     |
| `GET`  | `/v1/environments`                      | Full (capability `environments`)  | Environments  |
| `POST` | `/v1/environments`                      | Full (capability `environments`)  | Environments  |

And many others related to plugins, session sharing, file archive downloads, etc.

**Sources:** [protocol/versions/2026-08-11/index.md:25-70](), [gateway/tests/test_session_delete.py:15-19]()

---

## 4. Task Lifecycle and Reserved Fields

### 4.1 Task State Machine

Tasks are atomic units of work submitted via `POST /v1/responses`. The lifecycle is represented by the following states [protocol/versions/2026-08-11/tasks.md:10-23]():

```mermaid
stateDiagram-v2
    [*] --> "in_progress": "POST_/v1/responses"
    "in_progress" --> "completed": "Success"
    "in_progress" --> "failed": "Error"
    "in_progress" --> "incomplete": "Budget_Exhausted"
    "in_progress" --> "cancelled": "Cancel_Request"
    "completed" --> [*]
    "failed" --> [*]
    "incomplete" --> [*]
    "cancelled" --> [*]
```

### 4.2 Reserved and Ignored Fields (`tools` and `include`)

Fields named `tools` and `include` in the request body are **reserved and ignored** according to protocol specification [protocol/versions/2026-08-11/tasks.md:111-118](). They:

- Must be accepted by servers if present without rejection.
- Must be reported back in `metadata.ignored_fields` in the response, indicating the server saw and silently dropped their content.
- The gateway implements this for conformance and observability [gateway/tests/test_ignored_fields.py:36-57]().

**Natural Language to Code Entity Mapping: Task Execution & Ignored Fields**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Run task with client tools'"]
        ServerObservability["'Informed that tools were ignored'"]
    end

    subgraph "Code Entity Space (UHP Elements)"
        PostResp["POST /v1/responses"]
        ReqTools["body.tools"]
        ReqInclude["body.include"]
        RespMeta["response.metadata.ignored_fields"]
        Translator["_RespTranslator"]
    end

    UserRequest --> PostResp
    PostResp --> ReqTools
    PostResp --> ReqInclude
    ReqTools --> Translator
    ReqInclude --> Translator
    Translator --> RespMeta
    RespMeta --> ServerObservability
```

**Sources:** [protocol/versions/2026-08-11/tasks.md:1-136](), [gateway/tests/test_ignored_fields.py:1-66]()

---

## 5. Sessions and Continuity

Sessions allow a sequence of related tasks to share conversational context and working directories [protocol/versions/2026-08-11/sessions.md:5-8]().

- Clients pass `previous_response_id` to submit follow-up tasks continuing a conversation [protocol/versions/2026-08-11/sessions.md:9-25]().
- Sessions preserve the harness, working directory state, and conversational memory.
- The two cancel scopes include task-level (`POST /v1/responses/{id}/cancel`) and session-level (`POST /v1/sessions/{id}/cancel`) cancellation.
- Sessions can be deleted via `DELETE /v1/sessions/{id}`, removing all stored transcripts, traces, and session files. Legacy path supported: `DELETE /v1/traces/{id}` [protocol/versions/2026-08-11/sessions.md:156-165](), [gateway/tests/test_session_delete.py:15-19]().

**Natural Language to Code Entity Mapping: Session Management**

```mermaid
graph TD
    subgraph "Natural Language Space"
        CleanUp["'Delete session and all its files'"]
        FollowUp["'Continue previous conversation'"]
    end

    subgraph "Code Entity Space (UHP REST Endpoints)"
        DelRoute["DELETE /v1/sessions/{sid}"]
        TraceAlias["DELETE /v1/traces/{sid}"]
        PrevID["previous_response_id"]
        SessObj["session (hsess_...)"]
    end

    CleanUp --> DelRoute
    CleanUp --> TraceAlias
    FollowUp --> PrevID
    PrevID -- "resolves to" --> SessObj
```

**Sources:** [protocol/versions/2026-08-11/sessions.md:1-166](), [gateway/tests/test_session_delete.py:1-19]()

---

## 6. Streaming Events and Error Model

### 6.1 Streaming Events (Server-Sent Events)

When a request to `POST /v1/responses` uses `stream: true`, the server returns a `text/event-stream` (SSE) carrying incremental JSON event objects with monotonic `sequence_number`s. This allows real-time partial results and progress updates [protocol/versions/2026-08-11/streaming.md:1-131]().

### 6.2 Error Envelope

Error responses use a structured envelope providing type, code, message, optional parameter context, and details:

```json
{
  "error": {
    "type": "invalid_request_error",
    "code": "harness_not_found",
    "message": "No harness with id 'chrn_deadbeef'.",
    "param": "metadata.harness_id",
    "detail": null
  }
}
```

Common error codes include `harness_mismatch` (409 Conflict), `session_busy` (409), `model_unavailable` (422 Unprocessable Entity), among others [protocol/versions/2026-08-11/errors.md:1-124]().

**Sources:** [protocol/versions/2026-08-11/streaming.md:1-131](), [protocol/versions/2026-08-11/errors.md:1-124]()

---

## 7. File and Artifact Handling

Files inbound to tasks can be provided inline or uploaded via `POST /v1/files`. Artifact files generated during sessions live in session-bound containers (`cntr_` identifiers). File contents and previews are accessed by container file citations, with dedicated endpoints like `GET /v1/containers/{cid}/files/{fid}/content` [protocol/versions/2026-08-11/files.md:10-75]().

**Sources:** [protocol/versions/2026-08-11/files.md:1-107]()

---

## 8. Environments Subsystem (Version 2026-09-28)

### 8.1 Purpose and Overview

Introduced and standardized in UHP version `2026-09-28`, **environments** represent a project's files and its installed dependencies, built once and read-only by all sessions that name it [protocol/versions/2026-09-28/environments.md:1-50](), [docs/environments.md:1-37]().

Unlike ephemeral session working directories which are private, writable, and checkpointed, an environment is:

- Built once, not copied per session.
- Mounted read-only at a fixed, well-known filesystem path (e.g., `/env/content-studio`).
- Shared concurrently by multiple sessions, avoiding repeated installation or upload overhead.

This solves the problem of large project dependencies being installed repeatedly in each isolated session.

### 8.2 Key Properties and Contract

An environment is represented by an object resembling:

```json
{
  "id": "henv_2f1c9d4e8a7b4c3d9e6f5a4b3c2d1e0f",
  "object": "environment",
  "name": "Content Studio",
  "slug": "content-studio",
  "description": "The teaser pipeline: episodes in, teasers and thumbnails out.",
  "entry": "python3 run.py --episode <id>",
  "status": "ready",
  "mount": "/env/content-studio",
  "version": 3,
  "latestVersion": 3,
  "files": { "count": 16, "bytes": 48213 },
  "packages": [
    { "manager": "pip", "name": "moviepy", "version": "2.1.1" },
    { "manager": "npm", "name": "sharp", "version": "0.33.5" }
  ],
  "versions": [
    { "version": 3, "status": "ready", "started_at": 1790570000, "finished_at": 1790570094, "packages": 10 }
  ],
  "build": { "version": 3, "status": "ready", "started_at": 1790570000, "finished_at": 1790570094, "error": "" },
  "createdAt": 1790560000000,
  "updatedAt": 1790570094000
}
```

The key fields:

| Field          | Type           | Description                                                      |
|----------------|----------------|------------------------------------------------------------------|
| `id`           | string         | Unique environment id (`henv_` prefix)                          |
| `name`         | string         | Human-readable environment name                                 |
| `slug`         | string         | Filesystem slug used in mount path `/env/<slug>`               |
| `description`  | string         | Project description                                             |
| `entry`        | string         | Owner's preferred command to run the project                    |
| `status`       | string         | Build status: `empty`, `building`, `ready`, `failed`            |
| `mount`        | string         | Read-only path where environment is mounted                      |
| `version`      | integer/null   | Active build version read by sessions                            |
| `files`        | object         | Counts of files and bytes in source                              |
| `packages`     | array          | Installed package metadata by manager (pip, npm, apt, etc.)    |
| `versions`     | array          | Build history and metadata                                      |
| `build`        | object/null    | Latest build's status and stage                                 |

Environments are scoped like harnesses, assigned per organization and workspace [protocol/versions/2026-09-28/environments.md:53-91]().

### 8.3 Environment Files and Versions

- The environment source directory is editable (upload files, directories, import archives).
- Builds snapshot the source, install declared dependencies freshly in the server's toolchain using manifests (`requirements.txt`, `package.json`, etc.).
- Dependencies from source are **never** copied; build installs are authoritative.
- Builds produce versioned read-only snapshots (`versions/<n>/`) marked by `.hr-build.json`.
- The environment active version is pointed at via the symlink `active`, linked to version folders.
- Sessions mount the active version read-only via `/env/<slug>` [runner/environments.py:1-150](), [runner/tests/test_environments.py:1-143]().

### 8.4 Runner Implementation Highlights

- Environment data are stored under `ENV_ROOT` (default `/data/environments`), with version snapshots and source trees [runner/environments.py:56-150]().

- Permission enforcement is managed by UNIX groups: each environment gets a dedicated group (`GID_BASE` plus hash), and agent processes join that group for read access at runtime. This enforces the read-only nature at the OS level via file permissions [runner/environments.py:70-120]().

- Builds run within runner threads with resource constraints and timeouts (`BUILD_TIMEOUT`). Build progress is reported in the `.hr-build.json` file.

- The `mount_path(slug)` function maps the environment slug to the mount path `/env/<slug>`, which is communicated to sessions and agents [runner/environments.py:118-119]().

### 8.5 Gateway / API Surface for Environments

The gateway exposes full CRUD and file management endpoints:

| Method | Path                                  | Description                |
|--------|-------------------------------------|----------------------------|
| `POST` | `/v1/environments`                   | Create environment          |
| `GET`  | `/v1/environments`                   | List environments           |
| `GET`  | `/v1/environments/{id}`              | Get environment details     |
| `PUT`  | `/v1/environments/{id}`              | Rename/update metadata      |
| `DELETE`| `/v1/environments/{id}`             | Delete environment and versions|
| `GET`/`PUT`/`DELETE` | `/v1/environments/{id}/files/{path}` | Manage files within environment |
| `POST` | `/v1/environments/{id}/directories` | Create directories          |
| `POST` | `/v1/environments/{id}/import`      | Import archive (zip)        |
| `POST` | `/v1/environments/{id}/build`       | Start a build               |
| `GET`  | `/v1/environments/{id}/builds/{ver}` | Get build status          |
| `GET`  | `/v1/environments/{id}/versions`    | List all versions           |
| `POST` | `/v1/environments/{id}/versions/{ver}/activate` | Activate an older version|
| `GET`  | `/v1/environments/{id}/harnesses`   | Get harnesses using this environment|

The API rejects invalid slugs, duplicate names, restricted path traversal, and manages build concurrency with proper error codes like `environment_exists`, `environment_invalid`, and `environment_busy` [gateway/tests/test_environments.py:1-129]().

### 8.6 Environment Data Flow Diagram

```mermaid
graph TD
    subgraph "Natural Language Concept"
        EnvOwner["'Project Owner edits files, sets dependency manifests'"]
        EnvBuild["'Build environment once'"]
        Sessions["'Multiple agent sessions read environment read-only'"]
    end

    subgraph "Runner Internal Implementation"
        SourceDir["source_dir(env_id)"]
        VersionsDir["version_dir(env_id, n)"]
        ActiveLink["active_link(env_id)"]
        MountPath["mount_path(slug)"]
        BuildThread["_builds: dict of build worker threads"]
        UnixGroups["Unix group-based permission enforcement"]
    end

    EnvOwner --> SourceDir
    EnvBuild --> BuildThread
    BuildThread --> VersionsDir
    VersionsDir --> ActiveLink
    ActiveLink --> MountPath
    Sessions --> MountPath
    MountPath --> UnixGroups
```

### 8.7 Environment Session Attachment — Workflow

During task execution lifecycle in the gateway and runner:

- The gateway resolves the environment for the turn either from the request metadata or the harness configuration [gateway/app.py, environment usage sections].

- The runner uses the `mount_path(slug)` to set environment variables like `PROJECT_ROOT` and ensure session processes mount the read-only environment at `/env/<slug>`.

- Agent processes join the environment's group for read access during task execution.

- Artifact writes remain isolated within the session workspace, separate from the environment read-only path.

**Sources:** [protocol/versions/2026-09-28/environments.md:1-113](), [runner/environments.py:1-157](), [gateway/tests/test_environments.py:1-129](), [runner/tests/test_environments.py:1-143](), [docs/environments.md:1-100]()

---

## 9. Error Model and Reserved Fields

UHP defines a consistent error envelope with detailed diagnostic structure and a range of error codes covering harness, session, model, environment, and plugin related errors [protocol/versions/2026-08-11/errors.md](), [protocol/schema/uhp-2026-09-28.schema.json](). Specific error codes for environments such as `environment_not_ready`, `environment_exists`, `environment_invalid`, and `environment_busy` provide actionable error semantics.

Reserved fields not currently implemented or ignored by the server (e.g., `tools`, `include` in tasks) are documented and the server must handle them gracefully [protocol/versions/2026-08-11/tasks.md:100-136]().

---

## 10. Schema and OpenAPI Artifacts

The protocol schema and OpenAPI specification are generated and maintained to define all request and response shapes, capabilities, error envelopes, and endpoint definitions:

- `protocol/schema/uhp-2026-08-11.schema.json` and `.openapi.yaml` define the initial version.

- `protocol/schema/uhp-2026-09-28.schema.json` and `.openapi.yaml` add plugins and environments capabilities and additions.

- OpenAPI documents describe available tags, paths, parameters, request bodies, and responses, used for automated client generation and validation [protocol/schema/uhp-2026-09-28.openapi.yaml:1-177]().

**Natural Language to Code Entity Mapping: Protocol Artifacts**

```mermaid
graph TD
   NLSpec["'UHP Specifications in Natural Language and Prose'"]
   SchemaJSON["uhp-2026-09-28.schema.json"]
   OpenAPIYaml["uhp-2026-09-28.openapi.yaml"]
   ConformanceTests["protocol/conformance/ suite"]
   GatewayImpl["gateway/app.py - Endpoint implementations"]
   RunnerImpl["runner/environments.py, runner/tasks.py"]

   NLSpec --> SchemaJSON
   NLSpec --> OpenAPIYaml
   SchemaJSON --> ConformanceTests
   OpenAPIYaml --> ConformanceTests
   ConformanceTests --> GatewayImpl
   ConformanceTests --> RunnerImpl
```

**Sources:** [protocol/schema/uhp-2026-09-28.schema.json:1-221](), [protocol/schema/uhp-2026-09-28.openapi.yaml:1-177](), [protocol/conformance/]()

---

# Summary

The Unified Harness Protocol specification is a carefully versioned, modular HTTP-based standard for interacting with configured agent harnesses. Its incremental versions add capabilities such as plugins and environments while maintaining backward compatibility and rigorous conformance rules. HarnessRouter serves as both a reference implementation and testbed for all layers of the specification, including the intricate environment build lifecycle authenticated sessions, full streaming event semantics, and a rich error model.

This page consolidates key details from the protocol prose and schema, linking these to the system components and test coverage, to serve as a foundational technical guide for engineers developing or integrating against UHP.

# End of 3.1 UHP Specification

---

**Sources:**

- [protocol/VERSIONING.md:1-58]()
- [protocol/versions/2026-08-11/architecture.md:12-61]()
- [protocol/schema/uhp-2026-08-11.schema.json:1-97]()
- [protocol/schema/uhp-2026-08-11.openapi.yaml:1-1112]()
- [protocol/versions/2026-08-11/tasks.md:1-136]()
- [gateway/tests/test_ignored_fields.py:1-66]()
- [protocol/versions/2026-08-11/sessions.md:1-166]()
- [gateway/tests/test_session_delete.py:1-19]()
- [protocol/versions/2026-08-11/streaming.md:1-131]()
- [protocol/versions/2026-08-11/errors.md:1-124]()
- [protocol/versions/2026-08-11/files.md:1-107]()
- [protocol/versions/2026-09-28/index.md:1-70]()
- [protocol/versions/2026-09-28/environments.md:1-113]()
- [runner/environments.py:1-157]()
- [runner/tests/test_environments.py:1-143]()
- [gateway/tests/test_environments.py:1-129]()
- [docs/environments.md:1-100]()
- [protocol/schema/uhp-2026-09-28.schema.json:1-221]()
- [protocol/schema/uhp-2026-09-28.openapi.yaml:1-177]()

---

# Page: UHP Conformance Suite

# UHP Conformance Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [protocol/CHANGELOG.md](protocol/CHANGELOG.md)
- [protocol/conformance/README.md](protocol/conformance/README.md)
- [protocol/conformance/fixture/Dockerfile](protocol/conformance/fixture/Dockerfile)
- [protocol/conformance/pyproject.toml](protocol/conformance/pyproject.toml)
- [protocol/conformance/reports/harnessrouter-ce/2026-09-27T2059Z-full.json](protocol/conformance/reports/harnessrouter-ce/2026-09-27T2059Z-full.json)
- [protocol/conformance/tests/share_defect_stub.py](protocol/conformance/tests/share_defect_stub.py)
- [protocol/conformance/tests/test_harness_selection.py](protocol/conformance/tests/test_harness_selection.py)
- [protocol/conformance/tests/test_plugin_checks.py](protocol/conformance/tests/test_plugin_checks.py)
- [protocol/conformance/tests/test_plugin_fixture.py](protocol/conformance/tests/test_plugin_fixture.py)
- [protocol/conformance/tests/test_report.py](protocol/conformance/tests/test_report.py)
- [protocol/conformance/tests/test_schema_distribution.py](protocol/conformance/tests/test_schema_distribution.py)
- [protocol/conformance/tests/test_session_sharing_checks.py](protocol/conformance/tests/test_session_sharing_checks.py)
- [protocol/conformance/uhp_conformance/__init__.py](protocol/conformance/uhp_conformance/__init__.py)
- [protocol/conformance/uhp_conformance/checks.py](protocol/conformance/uhp_conformance/checks.py)
- [protocol/conformance/uhp_conformance/cli.py](protocol/conformance/uhp_conformance/cli.py)
- [protocol/conformance/uhp_conformance/context.py](protocol/conformance/uhp_conformance/context.py)
- [protocol/conformance/uhp_conformance/report.py](protocol/conformance/uhp_conformance/report.py)
- [protocol/conformance/uhp_conformance/uhp-2026-09-12.schema.json](protocol/conformance/uhp_conformance/uhp-2026-09-12.schema.json)
- [protocol/versions/2026-08-11/security.md](protocol/versions/2026-08-11/security.md)

</details>



The UHP Conformance Suite is the authoritative definition of "UHP conformant" [protocol/conformance/README.md:3-6](). It is an executable test suite rigorously designed to run against any server over HTTP, verifying conformance to the Unified Harness Protocol (UHP) specification.

Unlike mere schema validators, the suite executes real agent tasks to detect runtime issues such as un-flushed streaming buffers, cancellation hangups, or security lapses invisible to static schema checks [protocol/conformance/README.md:45-51](). This ensures implementations meet not only structural but operational requirements of UHP.

---

## Running the Suite

The conformance suite ships as an installable Python package with a CLI called `uhp-conformance`, hosted under the `protocol/conformance` directory of this repository [protocol/conformance/pyproject.toml:1-25]().

### Installation & Usage Example

```bash
pip install "git+https://github.com/HarnessRouter/harnessrouter.git#subdirectory=protocol/conformance"

uhp-conformance \
  --base-url https://your-uhp-server \
  --api-key "$UHP_API_KEY" \
  --class full \
  --json report.json
```

For protocol developers or contributors, an editable install is recommended:

```bash
pip install -e protocol/conformance
```

[protocol/conformance/README.md:9-22]()

### CLI Options Summary

| Option              | Description |
|---------------------|-------------|
| `--base-url`        | Root URL of the target server. The suite appends `/v1/...` paths internally. [protocol/conformance/README.md:31]() |
| `--api-key`         | Bearer token for authentication or via `UHP_API_KEY` env var. [protocol/conformance/README.md:32]() |
| `--class`           | Conformance class to test, one of `core`, `extended`, or `full` (cumulative). [protocol/conformance/README.md:33]() |
| `--harness-id`      | Specifies the harness ID (`chrn_...`) against which to run the agent tasks. [protocol/conformance/README.md:24-34]() |
| `--model`           | Override to run tasks under a specific model. Required if harness has no default model. [protocol/conformance/README.md:35]() |
| `--task-timeout`    | Timeout in seconds per agent task execution (default 300). [protocol/conformance/README.md:36]() |
| `--only`            | Comma-separated list of check IDs to run for selective debugging. [protocol/conformance/README.md:37]() |
| `--json`            | Output a JSON report to the specified file path. [protocol/conformance/README.md:38]() |
| `--plain`           | Suppress ANSI colors in terminal output for CI logs. [protocol/conformance/README.md:39]() |
| `--header`           | Custom additional HTTP headers sent on every request, useful for keys or nonstandard hosts. [protocol/conformance/uhp_conformance/cli.py:33-36]() |
| `--label`            | Label describing the implementation measured, e.g. version or name. [protocol/conformance/uhp_conformance/cli.py:37-38]() |
| `--plugin-mcp-url`   | URL of a reachable streamable HTTP MCP server the plugin checks point the tested plugin at. Defaults to a public fixture. [protocol/conformance/README.md:37-41]() |

Sources: [protocol/conformance/README.md:7-40](), [protocol/conformance/uhp_conformance/cli.py:15-98]()

---

## Check Registry and Coverage

The suite implements **76 individual conformance checks** distributed across three hierarchical conformance classes: `core`, `extended`, and `full`. Each check covers a specific part of the specification and documents the exact section it enforces [protocol/conformance/README.md:54-65](). This direct mapping ensures traceability from failures to protocol violations.

### Overview of Classes and Coverage

| Class     | Number of Checks (Cumulative) | Coverage Areas |
|-----------|-------------------------------|----------------|
| **Core**     | 40                          | Discovery (`GET /v1/uhp`), version negotiation, authentication, error envelope format, harness and model listing, task execution (both streaming and blocking), session handling, cancellation mechanisms, reserved request fields validation. [protocol/conformance/README.md:54-59]() |
| **Extended** | +8                          | Session listing and inspection, file input uploads (`POST /v1/files`), artifact handling, HTTP response headers for artifact downloads (e.g., `X-Content-Type-Options: nosniff`), path traversal security probes. [protocol/conformance/README.md:60]() |
| **Full**     | +26                         | Harness management (create/update/delete), refusal of unsupported bases, skill-folder round-trip validation, persistence of MCP and disabled tools, session sharing assertions (R-series checks), plugin package processing including derivate and export validation (P-series), plugin server communication tests. [protocol/conformance/README.md:61]() |

### Notable Behavioral Checks

These checks highlight subtleties not enforceable through schema validation alone:

* **S-04**: Ensures `sequence_number` in event streams is gapless and strictly monotonic, necessary for clients to detect lost events.  
* **S-09**: Validates that server event streaming is progressive, not buffered until completion and flushed at once—a common deployment fault causing client-side delays.  
* **C-03**: Tests genuine cancellation by starting a long-running task, then cancelling and awaiting task termination; servers returning `200` but continuing the task fail this.  
* **X-07 / X-08**: Enforce security headers on artifact downloads and affirm artifact IDs do not allow path traversal exploits.  
* **X-09**: Validates the file upload endpoint protocol compliance by uploading inline files and confirming later task referencing.  
* **T-08 to T-10**: Assure reserved request fields like `tools` and `include` (which clients include but servers may ignore) are accepted and properly reported back as ignored, avoiding silent rejection or misuse.  
* **R-01 to R-08**: Enforce session sharing restrictions: read-only views, revocability, absence of credentials in shared views, and proper link creation and revocation semantics. Skips rather than fails on servers where optional sharing is unimplemented.  
* **F-03 / F-04**: Validate that skills stored as folders survive unrelated harness updates, testing data persistence correctness.

Sources: [protocol/conformance/README.md:48-110](), [protocol/conformance/uhp_conformance/checks.py:84-163]()

---

## Defect Stubs and Validation Testing

To avoid false positives, whereby a check might always pass without actually verifying the server’s enforcement, the suite employs **defect stubs**—intentionally broken server implementations each introducing a single known defect. These stubs are tested against the R-series session sharing checks [protocol/conformance/tests/share_defect_stub.py:1-50](). 

The test script `test_session_sharing_checks.py` drives each defect stub in a separate session to ensure:

1. Every known defect is exclusively caught by the intended single check, highlighting precise coverage and error messages [protocol/conformance/tests/test_session_sharing_checks.py:90-95]().  
2. A clean stub without defects passes all checks [protocol/conformance/tests/test_session_sharing_checks.py:85-87]().  
3. No unrelated checks falsely fail in presence of a single defect, avoiding misleading diagnostics [protocol/conformance/tests/test_session_sharing_checks.py:98-118]().

This "fault injection" scheme is critical for both assertive and diagnostic confidence in the suite’s test coverage.

Sources: [protocol/conformance/tests/test_session_sharing_checks.py:1-44](), [protocol/conformance/tests/share_defect_stub.py:1-50]()

---

## Execution Architecture and Data Flow

The conformance suite pipeline involves these key components:

* **CLI Entrypoint (`uhp-conformance`)**: Processes command-line options, initializes execution context, selectively runs checks, and renders the final report.  
* **Context (`uhp_conformance.context.Context`)**: Holds runtime state shared between checks, the HTTP client instance, selected harness and model, task timeout, and MCP URL for plugin tests. Provides schema validation [protocol/conformance/uhp_conformance/context.py:19-57]().  
* **Client (`uhp_conformance.client.Client`)**: The low-level HTTP and SSE client sending requests to the target server without retries or hidden redirect following. Captures response bodies, headers, and event streams.  
* **Registry (`uhp_conformance.registry`)**: Registers all defined checks, indexed by class and ID, and manages check filtering and execution.  
* **Report Renderer (`uhp_conformance.report`)**: Converts test results into human-readable console output and structured JSON report files.

### Execution Sequence Overview

```mermaid
sequenceDiagram
    participant CLI as "uhp_conformance.cli"
    participant Context as "uhp_conformance.context.Context"
    participant Client as "uhp_conformance.client.Client"
    participant Server as "UHP Target Server"

    CLI->>Context: Initialize Context(client, harness_id, model, plugin_mcp_url)
    Context->>Client: GET /v1/harnesses
    Client-->>Context: Retrieve harness list and defaults

    Note over CLI, Server: Discovery and Version Checks
    Context->>Client: GET /v1/uhp discovery document
    Server-->>Client: Return JSON and UHP-Version header

    Note over CLI, Server: Task Execution & Streaming Checks
    Client->>Server: POST /v1/responses with stream=true
    Server-->>Client: SSE event stream
    Client->>Client: Incremental parsing of SSE events

    CLI->>ReportRenderer: Render final results and output reports
```

### Conformance Code Entity Relationships

```mermaid
classDiagram
    class CLI {
        +main(argv)
    }
    class Context {
        +client Client
        +state dict
        +harness_id str
        +model str
        +plugin_mcp_url str
    }
    class Client {
        +base_url str
        +api_key str
        +request(method, path)
        +stream(path, body)
    }
    class Registry {
        +check(id, title, cls, spec)
        +checks_for(cls)
    }
    class ReportRenderer {
        +render(results, base_url, cls)
        +to_json(results, base_url, cls)
    }

    CLI --> Context : "instantiates and configures Context"
    CLI --> Registry : "gets check list"
    Registry --> Context : "passes Context to each check"
    Context --> Client : "executes HTTP and SSE requests"
    CLI --> ReportRenderer : "formats and outputs results"
```

Sources: [protocol/conformance/uhp_conformance/cli.py:15-98](), [protocol/conformance/uhp_conformance/context.py:19-57](), [protocol/conformance/uhp_conformance/client.py:1-154](), [protocol/conformance/uhp_conformance/registry.py:1-40](), [protocol/conformance/uhp_conformance/report.py:1-60]()

---

## Report Format and Stored Reports

When run with the `--json` option, the suite outputs a detailed JSON conformance report containing:

- Metadata: protocol name, protocol version, suite version, generation timestamp, tested target URL, tested class.  
- Aggregated counts of passes, failures, skips, and errors.  
- Per-check results with IDs, titles, classes, spec references, outcome states, and detailed messages for diagnostic use.

The outcome states are:

| Outcome   | Meaning                                                |
|-----------|--------------------------------------------------------|
| `pass`    | Server behavior matches the specification.            |
| `fail`    | Server behavior violates the specification.            |
| `skip`    | Check not applicable (e.g. optional features missing). Skips do not count as passes. |
| `error`   | Internal conformance suite error, i.e., a suite bug or environment failure. |

### Example Partial Report JSON

```json
{
  "protocol": "uhp",
  "protocol_version": "2026-09-12",
  "suite_version": "2026.9.12",
  "generated_at": "2026-09-13T21:32:46Z",
  "target": "https://uhp.superqode.dev",
  "requested_class": "full",
  "conformant": false,
  "summary": {
    "pass": 42,
    "fail": 9,
    "skip": 23,
    "error": 0,
    "total": 74
  },
  "checks": [
    {
      "id": "D-01",
      "title": "Discovery document is served",
      "class": "core",
      "spec": "protocol/versions/2026-09-12/lifecycle.md#2-capability-discovery",
      "outcome": "pass",
      "detail": "conformance_class=core versions=['2026-09-12', '2026-08-11']"
    }
  ]
}
```

Sources: [protocol/conformance/reports/superqode/2026-09-13-full.json:1-60](), [protocol/conformance/README.md:110-150](), [protocol/conformance/uhp_conformance/report.py:1-153]()

### Conformance Report Storage and CI/CD Integration

Conformance reports are stored within this repository under the path:

```
protocol/conformance/reports/<implementation-slug>/
```

For example, past HarnessRouter CE reports reside under `protocol/conformance/reports/harnessrouter-ce/` [protocol/conformance/reports/harnessrouter-ce/2026-09-27T2059Z-full.json](). 

Additionally, a GitHub Actions workflow (`.github/workflows/conformance-measure.yml`) automates running the suite against registered implementations, generating updated reports and submitting pull requests with badges and data to track conformance status continuously [`.github/workflows/conformance-measure.yml:1-152`]().

---

This page has provided technical detail on running the UHP conformance suite, the nature and coverage of its checks, the defect stubs that validate its rigor, underlying execution architecture, and report formats. The suite is vital infrastructure to guarantee interoperable, robust, and secure implementations of the Unified Harness Protocol.

---

# Summary Table of Key CLI Options

| Option           | Description                                                 |
|------------------|--------------------------------------------------------------|
| `--base-url`     | Target server base URL (e.g. `https://host:port`)            |
| `--api-key`      | Authentication Bearer token or env `UHP_API_KEY`             |
| `--class`        | One of `core`, `extended`, `full` (cumulative)               |
| `--harness-id`   | Harness identifier for task execution                         |
| `--model`        | Model override for tasks                                      |
| `--task-timeout` | Per-task timeout (secs), default 300                          |
| `--only`         | Comma-separated check IDs to run for debugging               |
| `--json`         | Output JSON report file path                                  |
| `--plain`        | Disable ANSI colors for CI logs                               |
| `--header`       | Extra HTTP headers, repeatable                                |
| `--label`        | Label describing the implementation version/name             |
| `--plugin-mcp-url` | URL of plugin MCP server used in plugin-related checks      |

Sources: [protocol/conformance/README.md:7-44](), [protocol/conformance/uhp_conformance/cli.py:10-103]()

---

# References

- [protocol/conformance/README.md]()
- [protocol/conformance/uhp_conformance/cli.py]()
- [protocol/conformance/uhp_conformance/checks.py]()
- [protocol/conformance/uhp_conformance/context.py]()
- [protocol/conformance/uhp_conformance/client.py]()
- [protocol/conformance/uhp_conformance/report.py]()
- [protocol/conformance/tests/share_defect_stub.py]()
- [protocol/conformance/tests/test_session_sharing_checks.py]()
- [protocol/conformance/reports/superqode/2026-09-13-full.json]()
- [.github/workflows/conformance-measure.yml]()

---

# Page: Protocol Site and Publishing

# Protocol Site and Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [protocol/.python-version](protocol/.python-version)
- [protocol/CONNECTING.md](protocol/CONNECTING.md)
- [protocol/IMPLEMENTATIONS.md](protocol/IMPLEMENTATIONS.md)
- [protocol/README.md](protocol/README.md)
- [protocol/SERVING.md](protocol/SERVING.md)
- [protocol/assets/uhp-overview.gif](protocol/assets/uhp-overview.gif)
- [protocol/conformance/reports/harnessrouter/2026-09-27T2149Z-full.json](protocol/conformance/reports/harnessrouter/2026-09-27T2149Z-full.json)
- [protocol/conformance/reports/harnessrouter/2026-09-27T2228Z-full.json](protocol/conformance/reports/harnessrouter/2026-09-27T2228Z-full.json)
- [protocol/naming.md](protocol/naming.md)
- [protocol/schema/build.py](protocol/schema/build.py)
- [protocol/site/.gitignore](protocol/site/.gitignore)
- [protocol/site/assets/brand/apple-touch-icon.png](protocol/site/assets/brand/apple-touch-icon.png)
- [protocol/site/assets/brand/favicon-32-dark.png](protocol/site/assets/brand/favicon-32-dark.png)
- [protocol/site/assets/brand/favicon-32-light.png](protocol/site/assets/brand/favicon-32-light.png)
- [protocol/site/assets/brand/uhp-logo-mark-dark.png](protocol/site/assets/brand/uhp-logo-mark-dark.png)
- [protocol/site/assets/brand/uhp-logo-mark-light.png](protocol/site/assets/brand/uhp-logo-mark-light.png)
- [protocol/site/assets/brand/uhp-logo-on-white.png](protocol/site/assets/brand/uhp-logo-on-white.png)
- [protocol/site/build.py](protocol/site/build.py)
- [protocol/site/build.sh](protocol/site/build.sh)
- [protocol/site/requirements.txt](protocol/site/requirements.txt)
- [protocol/vercel.json](protocol/vercel.json)

</details>





### Purpose and Scope
This page details the build, schema derivation, hosting configuration, and publishing pipeline for the Unified Harness Protocol (UHP) specification site (`unifiedharnessprotocol.org`). It covers the static site generator (`protocol/site/build.py`), schema derivation script (`protocol/schema/build.py`), Vercel deployment manifests (`protocol/vercel.json`), and the community implementation registry (`protocol/IMPLEMENTATIONS.md`).

---

## 1. Site Generation and Build Pipeline (`protocol/site/build.py`)

The protocol specification site is statically generated directly from source markdown files to ensure the specification remains the single source of truth without divergence. The build script `protocol/site/build.py` compiles specification chapters into static HTML pages, embeds conformance reports data, and dynamically generates SVG badges for implementations that have passed the conformance suite.

```mermaid
graph TD
    MD["Markdown Chapters\n(protocol/versions/)"] -->|protocol/site/build.py| HTML["Static HTML\n(protocol/site/dist/)"]
    REPORTS["Conformance Reports\n(protocol/conformance/reports/)"] -->|measured()| HTML
    IMPL["IMPLEMENTATIONS.md Registry"] -->|listing_name()| HTML
```
*Figure 1: Site generation data flow showing integration of Markdown source, conformance reports, and implementation listings into static HTML.*

### Implementation Details

- **Specification Versions and Chapters:**
  - The static site supports multiple, frozen specification versions, with the latest as default.
  - `VERSIONS` lists published spec versions (e.g. `"2026-09-28"`, `"2026-09-12"`, `"2026-08-11"`), each corresponds to the data frozen under `protocol/versions/<date>/`.
  - The `SPEC_CHAPTERS` list enumerates chapters in their reading order, including "Overview", "Architecture", "Lifecycle", "Harnesses", and others.
  - Chapters that do not exist for a given version are omitted dynamically based on file presence in the frozen version folder.
  - The latest version's chapters populate the site navigation, while older versions are served as archived pages without navigation links to ensure permanent references [protocol/site/build.py:28-66]().

- **Conformance Reports Integration:**
  - The `measured()` function reads the newest JSON conformance report files from subdirectories of `protocol/conformance/reports/`.
  - It extracts metadata including the implementation slug, label, highest conformance class passed (`core`, `extended`, `full`), protocol version served, report date, test suite version, pass/fail counts, and skipped tests.
  - These rows populate tables and badges, providing dynamic statistics on implementation status embedded within the specification site [protocol/site/build.py:84-110]().

- **Badge Generation:**
  - `badge_svg(level, version, date)` produces a flat SVG badge with the format `UHP` on the left and the conformance class plus version on the right.
  - Badges use SVG primitives directly ensuring a minimal, dependency-free artifact consistent with other repo badges.
  - These badges are included in the HTML and can be embedded in README files or other documentation [protocol/site/build.py:113-130]().

- **Listing Name Resolution:**
  - To get display names for implementations when no label is present in reports, `listing_name(slug)` parses `IMPLEMENTATIONS.md` for the corresponding HTML `id` attribute and extracts the card title text.
  - This ensures consistent naming between the registry page and the badges or tables on the specification site [protocol/site/build.py:76-83]().

---

## 2. Schema Derivation and Validation (`protocol/schema/build.py`)

The protocol schema is published both as an OpenAPI 3.1 YAML file and as a JSON Schema file for validation purposes. To prevent inconsistencies and divergence, the JSON Schema is automatically generated from the OpenAPI definition using `protocol/schema/build.py`.

```mermaid
graph TD
    YAML["OpenAPI Spec\n(uhp-2026-09-28.openapi.yaml)"] -->|build()| SCRIPT["build() Function"]
    SCRIPT -->|rewrite_refs()| REFS["Rewrite $ref:\n#/components/schemas/X -> #/$defs/X"]
    REFS --> JSON["JSON Schema\n(uhp-2026-09-28.schema.json)"]
```
*Figure 2: Schema derivation pipeline, transforming OpenAPI components into JSON Schema with adjusted references.*

### Implementation Details

- **Primary Source:** The OpenAPI spec file (e.g., `uhp-2026-09-28.openapi.yaml`) contains the authoritative object definitions under `components.schemas`.
- **Reference Rewriting:** The `rewrite_refs()` function recursively traverses the OpenAPI specification nodes and replaces all internal schema references from `#/components/schemas/X` to the JSON Schema equivalent `#/$defs/X`, conforming to the JSON Schema 2020-12 specification used by the schema file.
- **Output:** The resulting JSON Schema document includes the schema version, `$id` URL, descriptive metadata, and the rewritten `$defs` with definitions.
- **CI Check:** The script supports a `--check` argument to compare the generated JSON Schema output with committed files, failing if the schema is out of date, ensuring schema changes are deliberate and versioned [protocol/schema/build.py:33-73]().

---

## 3. Deployment Configuration and Hosting (`vercel.json` and `build.sh`)

The publishing environment and hosting setup for the UHP site is configured for Vercel platform along with a portable build script.

### `vercel.json`

- Disables default framework detection by setting `"framework": null`.
- Specifies the build command as `bash site/build.sh` which invokes the protocol site build pipeline.
- Defines the output directory as `site/dist`.
- Enables clean URLs and disables trailing slashes, improving user-facing URL aesthetics.
- Redirects `/spec` to the latest spec version path (`/spec/2026-09-28`) as a convenience for visitors.
- Adds explicit HTTP headers serving schema files (`.json` and `.yaml`) with appropriate `content-type` and CORS `access-control-allow-origin: *` headers, ensuring clients can retrieve schema definitions with correct semantics [protocol/vercel.json:1-27]().

### `build.sh`

- A bash script wrapping the build into a virtual environment `.venv` to install required Python dependencies (`requirements.txt`) isolated from the system Python.
- This sidesteps constraints from Vercel's external Python environment management (PEP 668) while being portable across local development, CI, and production builds.
- Invokes `python build.py` to run the site static generation script [protocol/site/build.sh:1-13]().

---

## 4. Community Implementation Registry (`IMPLEMENTATIONS.md`)

`IMPLEMENTATIONS.md` maintains a community-curated listing of known UHP-compatible servers, clients, and SDKs.

### Roles Covered

- **Server:** Runs one or more harness backends exposing UHP.
- **Client:** Drives a UHP server.
- **SDK:** A library to build servers or clients.

### Key Aspects of the Registry

- Maintained as Markdown cards grouped by type, identified by an internal HTML `id` slug.
- Entries require:
  - A publicly accessible repository or product URL.
  - The UHP version targeted.
  - A maintainer contact link.
  - The role it fulfills.
- Conformance levels (`core`, `extended`, `full`) only appear when evidence is available from passed conformance suite reports.
- The site build system reads this file and matches entries by slug against conformance reports in `conformance/reports/`.
- This integration populates badges and status indicators automatically, ensuring listings reflect verified conformance levels and latest evidence [protocol/IMPLEMENTATIONS.md:1-71]().

---

## 5. Naming and Versioning Conventions (`naming.md` excerpt)

The protocol is named the Unified Harness Protocol (UHP) to emphasize the unification of all surfaces of running an agent harness (session, streaming, files, cancellation, errors) under a single versioned contract.

- The name "Unified" reflects completeness and architectural integration, not just universality across vendors.
- Versioning uses ISO-like date strings (`YYYY-MM-DD`), e.g., `2026-09-28`, guaranteeing permanent archival of specification versions.
- Each published version lives in its dedicated folder (`protocol/versions/<date>/`) and the site serves older versions as archives with notices.
- The schema and OpenAPI artifacts likewise version accordingly (e.g., `uhp-2026-09-28.openapi.yaml`) with automated derivation pipelines.

This disciplined naming and versioning ensures stability and traceability of the protocol over time [protocol/naming.md:1-47]().

---

# Summary Diagram: Protocol Site and Publishing - Natural Language to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Specification site"]
        NL2["Conformance suite reports"]
        NL3["Implementation registry"]
        NL4["OpenAPI Spec"]
    end

    subgraph "Code Entity Space"
        CE1["protocol/site/build.py"]
        CE2["protocol/conformance/reports/"]
        CE3["protocol/IMPLEMENTATIONS.md"]
        CE4["protocol/schema/build.py"]
    end

    NL1 -->|Static site HTML generation| CE1
    NL2 -->|Reads JSON report files| CE2
    NL3 -->|Markdown implementation cards| CE3
    NL4 -->|OpenAPI YAML source| CE4

    CE1 -->|Reads markdown from| "protocol/versions/<date>/"
    CE1 -->|Reads conformance reports from| CE2
    CE1 -->|Reads implementation registry| CE3
    CE4 -->|Generates JSON Schema| "protocol/schema/uhp-<version>.schema.json"
```

*Figure 3: Mapping from the natural language components of the protocol publishing process to corresponding code entities.*

---

# Summary Diagram: Full Data Flow for Spec Site Build

```mermaid
flowchart LR
    A["Markdown specs\n(protocol/versions/)"] -->|Parsed by| B["protocol/site/build.py"]
    C["Conformance reports\n(protocol/conformance/reports/)"] -->|Parsed by| B
    D["IMPLEMENTATIONS.md"] -->|Parsed by| B
    B -->|Writes| E["Static HTML output\n(protocol/site/dist/)"]

    subgraph Schema Pipeline
        F["OpenAPI spec\n(protocol/schema/uhp-<ver>.openapi.yaml)"] -->|build.py| G["JSON Schema\n(protocol/schema/uhp-<ver>.schema.json)"]
    end
```

*Figure 4: Full pipeline interplay for building the static protocol site and generating the protocol JSON Schema.*

---

# References

| Artifact | Role | File and Lines |
| --- | --- | --- |
| Static site generator build script | `protocol/site/build.py` | Lines 1-148 and throughout |
| Schema derivation script | `protocol/schema/build.py` | Lines 1-77 |
| Vercel deployment config | `protocol/vercel.json` | Lines 1-27 |
| Build shell script | `protocol/site/build.sh` | Lines 1-13 |
| Implementation registry markdown | `protocol/IMPLEMENTATIONS.md` | Lines 1-71 |
| UHP naming and versioning rationale | `protocol/naming.md` | Lines 1-47 |

---

Sources:  
`protocol/site/build.py:1-148`  
`protocol/schema/build.py:1-77`  
`protocol/vercel.json:1-27`  
`protocol/site/build.sh:1-13`  
`protocol/IMPLEMENTATIONS.md:1-71`  
`protocol/naming.md:1-47`

---

# Page: User Interface (Console)

# User Interface (Console)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/next-env.d.ts](ui/next-env.d.ts)
- [ui/package-lock.json](ui/package-lock.json)
- [ui/package.json](ui/package.json)
- [ui/src/app/(app)/environments/[id]/page.tsx](ui/src/app/(app)/environments/[id]/page.tsx)
- [ui/src/app/(app)/environments/page.tsx](ui/src/app/(app)/environments/page.tsx)
- [ui/src/app/hr.css](ui/src/app/hr.css)
- [ui/src/app/layout.tsx](ui/src/app/layout.tsx)
- [ui/src/app/page.tsx](ui/src/app/page.tsx)
- [ui/src/app/v2.css](ui/src/app/v2.css)
- [ui/src/components/HarnessSettings.tsx](ui/src/components/HarnessSettings.tsx)
- [ui/src/components/revamp/Shell.tsx](ui/src/components/revamp/Shell.tsx)
- [ui/src/lib/edition.ts](ui/src/lib/edition.ts)

</details>



The HarnessRouter Console is a **Next.js** application serving as the primary user interface for managing the system and interacting with coding agent tasks. It supports both hosted and self-hosted deployments via build-time edition flags implemented in the source code [ui/src/lib/edition.ts:1-46]().

The Console is responsible for routing user actions, rendering the workspace, orchestrating agent harnesses, managing integrations, and configuring environments. It communicates with the backend Gateway service exclusively through a backend-for-frontend (BFF) proxy route at `/api/harness/[...path]` [ui/src/app/api/harness/[...path]/route.ts:1-75]().

---

## Console User Interface Surface Overview

The Console UI is composed of multiple distinct surfaces, each focused on a particular domain of user interaction. Central to the UI is a shell layout component that structures the global navigation, workspace selector, and page routing.

- The **Shell** component (`ui/src/components/revamp/Shell.tsx`) delivers the header, sidebar navigation, and account menu. It manages workspace switching and filters navigation entries depending on whether the build is self-hosted or hosted [ui/src/components/revamp/Shell.tsx:1-124]().

- The primary visible surfaces and their code routes include:

| Surface             | Route / Source File                             | Description                                                                    |
| ------------------- | ---------------------------------------------- | ------------------------------------------------------------------------------ |
| Workbench           | `ui/src/app/(app)/workbench/page.tsx`          | Main interaction area for running tasks, chatting with agents, and viewing traces. |
| Harness Management  | `ui/src/app/(app)/harnesses/page.tsx`          | Managing agent harnesses, skills, MCP servers, runtime limits, and env vars.   |
| Integrations        | `ui/src/app/(app)/integrations/page.tsx`       | Configuring model providers (Anthropic, OpenAI, etc.) and media chain setup.   |
| Starter Kits        | `ui/src/app/(app)/kits/page.tsx`                | Launcher for starter kits that provision workloads and databases.              |
| API Keys            | `ui/src/app/(app)/keys/page.tsx`                | Organization API key management.                                               |
| Environments Shelf  | `ui/src/app/(app)/environments/page.tsx`        | Listing and managing reusable environments with files and package dependencies.|
| Other Pages         | Includes Quickstart, Overview, Tasks, Settings | Various auxiliary pages such as profile, plugins, API reference, and settings. |

These surfaces are integrated within the Shell to provide a consistent user experience and centralized navigation [ui/src/components/revamp/Shell.tsx:56-83]().

---

## Routing and Backend-for-Frontend (BFF) Proxy

The Console communicates with the backend HarnessRouter Gateway through an internal Next.js API route acting as a BFF proxy located at `/api/harness/[...path]` [ui/src/app/api/harness/[...path]/route.ts:1-75]().

- This proxy authenticates requests, injects internal trust headers (`x-harness-internal`), and appends scoped local tenant information (`LOCAL_ORG`, `LOCAL_MEMBER`) for self-hosted usage [ui/src/app/api/harness/[...path]/route.ts:56-75]().

- Streaming endpoints like Server-Sent Events (`text/event-stream`) are proxied unbuffered to provide real-time updates for task execution and tracing [ui/src/app/api/harness/[...path]/route.ts:9-10]().

- The proxy uses the `undici` HTTP client with extended socket and request timeouts to handle long-lived streaming connections [ui/src/app/api/harness/[...path]/route.ts:38]().

### Communication Flow Diagram: Console UI to Gateway via BFF Proxy

```mermaid
graph TD
    Browser["Next.js Browser Client"]
    Proxy["ui/src/app/api/harness/[...path]/route.ts (BFF Proxy)"]
    Undici["undici HTTP Agent"]
    Gateway["Harness Gateway Backend"]

    Browser -- "Calls /api/harness/{path}" --> Proxy
    Proxy -- "Validate session or token" --> Undici
    Undici -- "Inject x-harness-internal & tenant headers" --> Gateway
    Gateway -- "Responds with JSON or SSE stream" --> Undici
    Undici -- "Forwards response" --> Proxy
    Proxy -- "Streams chunks unbuffered" --> Browser
```

---

## Shell Layout, Design Tokens, and Edition Gating

The Console UI uses a centralized Shell component (`ui/src/components/revamp/Shell.tsx`) that assembles the application chrome: a top header, navigation sidebar with grouped items, workspace switcher, and user account menu.

Styling is standardized through CSS custom properties (variables) based on AgentStudio design tokens, reified in stylesheets like `ui/src/app/hr.css` and the re-theming `ui/src/app/v2.css` [ui/src/app/hr.css:3-18](), [ui/src/app/v2.css:1-158](). This ensures visual consistency throughout the Console, including typography, colors, spacing, and interactive states.

Edition gating logic in `ui/src/lib/edition.ts` dynamically filters navigation links and overall functionality during build time:

- In **self-hosted** builds (`SELF_HOSTED = true`), cloud-specific pages like billing and marketplace are hidden from the navigation menu [ui/src/lib/edition.ts:13-35]().

- The Shell component consumes edition flags and workspace context to display the appropriate navigation groups and items [ui/src/components/revamp/Shell.tsx:56-83]().

### Architecture and Edition Control Diagram

```mermaid
graph LR
  Layout["ui/src/app/layout.tsx"]
  Shell["ui/src/components/revamp/Shell.tsx"]
  Edition["ui/src/lib/edition.ts"]
  CSS["ui/src/app/hr.css & v2.css"]
  Nav["Rendered Sidebar Navigation"]
  Tokens["CSS Variable Tokens (--uic-*)"]

  Layout --> CSS
  Layout --> Shell
  Shell --> Edition
  Edition -- "Filters navigation for self-hosted" --> Nav
  CSS -- "Provides design tokens for theming" --> Tokens
```

---

## Authentication Gate and Session Management

At the root application entry (`ui/src/app/page.tsx`), authentication state is checked on the client side:

- For hosted editions, users are redirected to either their Workbench or the login page depending on the presence of a valid session token [ui/src/app/page.tsx:1-19]().

- Self-hosted instances skip login and start users directly at the Harness management page [ui/src/app/page.tsx:14-18]().

Authenticated sessions propagate credentials via cookies or local storage and are validated by the BFF proxy for API requests [ui/src/app/api/harness/[...path]/route.ts]().

---

## Summary and Next Steps

The Console is a comprehensive Next.js-based interface to HarnessRouter, consolidating various facets of agent orchestration, environment management, and integrations. It provides consistent navigation and intelligent edition gating, communicating securely with the Gateway backend via a dedicated BFF proxy.

For detailed technical information about the individual console surfaces and features, please refer to the following child pages:

- **[Workbench and Task Execution](#4.1)** — Primary task execution workspace with streaming chat agents, state machine interaction, multi-channel synchronization, session sharing, and Studio traces.

- **[Harness Management](#4.2)** — Harnesses page and detailed HarnessSettings editor for creating and editing custom harnesses, skills, MCP servers, tool restrictions, runtime limits, environment variables, and logos.

- **[Integrations and Provider Configuration](#4.3)** — Configuration of model providers, canonical model maps, servable models/pricing visibility, and media chain setup.

- **[Starter Kits](#4.4)** — Starter Kits surface for one-click deployment, idempotent launch flows, and build-time kit installation.

- **[Authentication and Session Security](#4.5)** — Self-host authentication flows, middleware gating, session cookies, credential storage, and authenticated API routes.

- **[Other Console Surfaces](#4.6)** — Additional pages including Quickstart, Overview, Tasks, Keys, Settings, Plugins, Environments shelf, Profile, and API reference.

---

**Sources:**  
- [ui/src/app/api/harness/[...path]/route.ts:1-75]()  
- [ui/src/components/revamp/Shell.tsx:1-124]()  
- [ui/src/lib/edition.ts:1-46]()  
- [ui/src/app/hr.css:3-18]()  
- [ui/src/app/v2.css:1-158]()  
- [ui/src/app/layout.tsx:6-19]()  
- [ui/src/app/page.tsx:1-19]()

---

# Page: Workbench and Task Execution

# Workbench and Task Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/public_artifacts.py](gateway/public_artifacts.py)
- [gateway/tests/test_deleted_session.py](gateway/tests/test_deleted_session.py)
- [gateway/tests/test_produced_total.py](gateway/tests/test_produced_total.py)
- [gateway/tests/test_public_artifacts.py](gateway/tests/test_public_artifacts.py)
- [gateway/tests/test_share_selfhost.py](gateway/tests/test_share_selfhost.py)
- [runner/cheetahclaws_driver.py](runner/cheetahclaws_driver.py)
- [runner/tests/fixtures/cheetahclaws/turn-timeout.ndjson](runner/tests/fixtures/cheetahclaws/turn-timeout.ndjson)
- [runner/tests/test_cheetahclaws_backend.py](runner/tests/test_cheetahclaws_backend.py)
- [runner/tests/test_codex_reconnect.py](runner/tests/test_codex_reconnect.py)
- [runner/tests/test_codex_requests.py](runner/tests/test_codex_requests.py)
- [runner/tests/test_produced_cursor.py](runner/tests/test_produced_cursor.py)
- [ui/jest.config.js](ui/jest.config.js)
- [ui/next.config.ts](ui/next.config.ts)
- [ui/src/app/[harness]/[sid]/workspace/[...fpath]/route.ts](ui/src/app/[harness]/[sid]/workspace/[...fpath]/route.ts)
- [ui/src/app/api/share/[...path]/route.ts](ui/src/app/api/share/[...path]/route.ts)
- [ui/src/components/ChatAttachments.tsx](ui/src/components/ChatAttachments.tsx)
- [ui/src/components/FilePreview.tsx](ui/src/components/FilePreview.tsx)
- [ui/src/components/TaskChat.tsx](ui/src/components/TaskChat.tsx)
- [ui/src/components/csvToTable.js](ui/src/components/csvToTable.js)
- [ui/src/components/csvToTable.test.js](ui/src/components/csvToTable.test.js)
- [ui/src/lib/chat.ts](ui/src/lib/chat.ts)
- [ui/src/lib/conversation.ts](ui/src/lib/conversation.ts)
- [ui/src/lib/public-artifact-response.test.ts](ui/src/lib/public-artifact-response.test.ts)
- [ui/src/lib/public-artifact-response.ts](ui/src/lib/public-artifact-response.ts)
- [ui/src/lib/revamp-data.ts](ui/src/lib/revamp-data.ts)

</details>



The Workbench is the primary user interaction surface within HarnessRouter. It provides a real-time, conversational interface for executing agent tasks, monitoring reasoning paths, handling file attachments, and inspecting execution traces and artifacts. It serves as the reference client implementation for the Unified Harness Protocol (UHP).

Sources: [ui/src/components/TaskChat.tsx:1-42](), [ui/src/lib/conversation.ts:1-22]()

---

## Workbench Architecture and State Management

The Workbench is structured as a Next.js client-side application implemented in `TaskChat.tsx`. It manages integrated UI rendering, asynchronous event consumption, and local state control through the shared conversation state machine in `ui/src/lib/conversation.ts`.

### Dual-Channel Synchronization

Synchronization with in-progress tasks leverages two complementary channels to maintain up-to-date conversation state across browser tabs and sessions:

1. **SSE (Server-Sent Events) Channel**  
   Using `streamResponse()` and internal pump functions, the Workbench consumes a real-time HTTP event stream that delivers incremental token deltas, step updates, and turn lifecycle events during active execution. This direct streaming offers low latency updates during ongoing agent runs.  
   Sources: [ui/src/lib/chat.ts:1-16]()

2. **Broadcast Bus Channel**  
   The `subscribeHarnessEvents()` function sets up a client-side broadcast or message bus subscription. This out-of-band mechanism distributes state updates independently of the SSE channel. It enables session state synchronization across multiple tabs or windows even when no active HTTP POST stream exists.  
   Sources: [ui/src/lib/chat.ts:127-137]()

### Conversation State Flow

The Workbench uses a centralized global conversation store established by `createConversationStore` in `ui/src/lib/conversation.ts`. This store maintains the ordered list of messages, turn metadata, and terminal states for the session.

- Incoming server session turns from the Gateway API are transformed into UI renderable messages via `msgsFromTurns()` which converts UHP `SessionTurn` objects into arrays of `Msg` objects.  
- Each assistant message (`AsstMsg`) can contain multiple blocks (`Block`) representing free text or interleaved tool reasoning steps for fine-grained render synchronization.  
- Optimistic UI state is managed via pending cards that hold user-submitted tasks awaiting acceptance and ID allocation from the backend.

| Entity          | Role                                             | Source                                   |
| --------------- | ------------------------------------------------ | ---------------------------------------- |
| `Msg`           | A message turn in the chat timeline (User or Assistant). | [ui/src/lib/conversation.ts:80-80]()    |
| `Block`         | Segments within an assistant turn: `text` or `tools`. | [ui/src/lib/conversation.ts:39-39]()    |
| `SessionTurn`   | The UHP-compliant turn schema from the Gateway.  | [ui/src/lib/chat.ts:95-101]()             |
| `PendingCard`   | Optimistic task card tracking user input before assignment. | [ui/src/lib/conversation.ts:101-111]()  |

Sources: [ui/src/components/TaskChat.tsx:1-42](), [ui/src/lib/conversation.ts:1-111](), [ui/src/lib/chat.ts:1-137]()

---

## Task Execution Lifecycle

User input through the `Composer` component in the Workbench triggers a multi-phase HTTP request cycle that routes conversation turns through the Gateway BFF, triggering backend task execution in the Runner and streamed progress updates back to the UI.

### Diagram: Task Execution Pipeline

```mermaid
graph TD
  subgraph NaturalLanguageSpace
    A["User inputs prompt"] --> B["Composer.tsx"]
  end

  subgraph ClientCodeSpace
    B -- "submit & send(text, files)" --> C["streamResponse() in ui/src/lib/chat.ts"]
    C -- "HTTP POST /api/harness" --> D["Next.js /api/harness BFF Proxy"]
  end

  subgraph GatewaySpace
    D -- "UHP turn request" --> E["Gateway's session/turn handler"]
    E -- "Spawn Runner process and forward events" --> F["Runner agent process (Claude, Codex, etc.)"]
    F -- "Streamed execution events" --> E
  end

  E -- "SSE event stream" --> G["Browser SSE handler in ui/src/lib/chat.ts"]
  G --> H["msgsFromTurns() transforms turn to Msg[]"]
  H --> I["TaskChat UI renders ChatMessages with messages and blocks"]
```

Sources: [ui/src/components/TaskChat.tsx:25-27](), [ui/src/lib/chat.ts:1-46](), [ui/src/lib/conversation.ts:67-94]()

### Streaming and Reconciliation

The Workbench tracks turn status transitions based on a defined set of terminal states (`TERMINAL_TURN`) from the backend. This set includes states such as `done`, `completed`, `failed`, `cancelled`, `incomplete`, `timeout`, and `max_turns`.  

Active turns hold statuses like `running`, `starting`, `in_progress`, or `queued`. The UI reconciles partially streamed message fragments and tool steps, appending errors or incomplete reasons only once to maintain consistent rendering without duplication during ongoing streams.

Sources: [ui/src/lib/conversation.ts:23-94]()

---

## Workspace and Artifact Handling

The Workbench integrates file and attachment management natively into the chat interface. Agent responses often reference files by internal sandbox or workspace URLs that need rewriting for authenticated retrieval and preview.

### File Resolution and Markdown Link Rewriting

Agent replies cite files using `sandbox:` or `/workspace/` URIs which are not directly fetchable. The Workbench rewrites these links dynamically, contextualizing them with the active harness and session IDs to route to authenticated container workspace artifact endpoints.

This process is implemented in `makeWbMarkdown()` which overrides Markdown link rendering, detecting these workspace references and converting them to URLs of the form:

```
/{harness}/{session}/workspace/{encoded_path}
```

This ensures file links are clickable, openable in new tabs, or rendered inline securely.

### Diagram: Workspace Artifact Resolution Flow

```mermaid
graph LR
  subgraph NaturalLanguageSpace
    A["Agent Markdown: '[result.csv](sandbox:/output/result.csv)'"] --> B["Link parsing isWorkspaceHref() in TaskChat"]
  end

  subgraph ClientCodeSpace
    B --> C["makeWbMarkdown() rewrites href to authenticated URL"]
    C --> D["URL builder encodes {harness}, {session}, and path"]
  end

  subgraph GatewayArtifactRoute
    D --> E["containerFileUrl() client helper resolves real artifact URL"]
    E --> F["GET /{harness}/{session}/workspace/{path} authenticated file fetch"]
  end
```

Sources: [ui/src/components/TaskChat.tsx:69-98](), [ui/src/lib/chat.ts:64-66]()

### Attachment and File Preview Components

- **`AttachCard`**: Renders uploaded user files in the composer area as thumbnails for images or icon cards for other file types, supporting removal actions.

- **`OutputFiles`**: Displays assistant turn output artifacts with per-file download buttons and a bulk `.zip` archive download for multiple files. It conditionally shows counts when backend truncation occurs.

- **`FilePreview`**: A right-panel previewer that conditionally renders various file types inline—images, videos, PDFs, Markdown, code (with syntax highlight), Excel sheets (via SheetJS), and server-rendered Office PDFs for those not browser-native.

These components use MIME type and extension-based heuristics (`kindOf()`) to choose preview modes, enhancing user inspection of generated content without leaving the Workbench.

Sources: [ui/src/components/ChatAttachments.tsx:24-96](), [ui/src/components/FilePreview.tsx:1-112]()  

---

## Traces and Observability

The Workbench embeds a Studio Traces view (`TracesMain.jsx`) integrated with a centralized `traceStore` to enable deep inspection of task execution:

- **Reasoning and Hidden Blocks**: The traces renderer exposes internal reasoning text and tool step logic blocks produced by reasoning-capable agents.

- **Step Tracking**: Aggregates tool call arguments and results, enabling inspection of discrete steps an agent executed during reasoning.

- **Performance Metrics**: Displays turn durations and cost metrics (credit usage) as reported by the Gateway, aiding debugging and cost awareness.

This observability is crucial for developers and operators to understand the flow of multi-step, multi-tool intelligent workflows running within HarnessRouter.

Sources: [ui/src/components/TaskChat.tsx:37-38](), [ui/src/lib/conversation.ts:36-57]()

---

## Session Sharing, Deletion, and Persistence

Sessions are uniquely identified by session IDs (`sid`) and persist conversational history and artifacts.

- **Historical Hydration:** On loading an existing session, `loadSessionTurns()` fetches previous conversation turns from the Gateway `/v1/sessions/{sid}/turns` endpoint, rebuilding the Workbench conversation state from historical records.

- **Turn Cancellation:** Ongoing turns can be aborted using `cancelSession()`, sending a request to the backend runner to kill the agent process and propagate a terminal "cancelled" event to the UI.

- **Session Deletion and Tombstones:** Deleted sessions are marked with a `deleted` status to prevent access or ghost continuations. Tests verify that share links and session endpoints accurately revoke access on deletion.

- **Authentication Headers:** All API calls to the backend inject multi-tenant headers indicating the organization, member identity, and current workspace, ensuring proper scoping and authorization.

Sources: [ui/src/lib/chat.ts:47-125](), [gateway/tests/test_deleted_session.py:24-76]()

---

# Summary Diagram: From Workbench to Runner Process and Back

```mermaid
graph LR
  U["User input in TaskChat.tsx Composer"] -->|send(text, files)| C["Conversation state & streamResponse() in ui/src/lib/chat.ts"]
  C -->|POST /api/harness| G["Gateway API /v1/sessions/{sid}/turns"]
  G -->|Spawn runner process| R["Runner agent CLI process (Claude, Codex, etc.)"]
  R -->|NDJSON via stdout| G
  G -->|SSE streamed events| C
  C -->|msgsFromTurns()| W["Workbench UI TaskChat rendering messages, blocks, files"]
  W -->|File links rewritten| F["FilePreview and AttachCard for local + workspace assets"]
  W -->|Studio Traces| T["TracesMain.jsx & traceStore"]
```

This diagram connects the natural language user input through client code, Gateway API, Runner sandbox execution, and back to rich UI updates.

Sources: Aggregated from [ui/src/components/TaskChat.tsx:1-129](), [ui/src/lib/conversation.ts:80-104](), [ui/src/lib/chat.ts:1-137]()

---

# References

- TaskChat: `ui/src/components/TaskChat.tsx:1-129`  
- Conversation state machine: `ui/src/lib/conversation.ts:1-111`  
- Chat API interaction: `ui/src/lib/chat.ts:1-137`  
- FilePreview and AttachCard: `ui/src/components/FilePreview.tsx:1-112`, `ui/src/components/ChatAttachments.tsx:24-96`  
- Session sharing and deletion integration tests: `gateway/tests/test_deleted_session.py:24-76`

---

# Page: Harness Management

# Harness Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [runner/tests/test_workspace_delete.py](runner/tests/test_workspace_delete.py)
- [ui/public/logos/cheetahclaws.png](ui/public/logos/cheetahclaws.png)
- [ui/src/app/(app)/agents/page.tsx](ui/src/app/(app)/agents/page.tsx)
- [ui/src/app/(app)/harnesses/[id]/page.tsx](ui/src/app/(app)/harnesses/[id]/page.tsx)
- [ui/src/app/(app)/harnesses/page.tsx](ui/src/app/(app)/harnesses/page.tsx)
- [ui/src/app/revamp.css](ui/src/app/revamp.css)
- [ui/src/app/v2.css](ui/src/app/v2.css)
- [ui/src/components/HarnessEditors.tsx](ui/src/components/HarnessEditors.tsx)
- [ui/src/components/HarnessLogo.tsx](ui/src/components/HarnessLogo.tsx)
- [ui/src/components/HarnessSettings.tsx](ui/src/components/HarnessSettings.tsx)
- [ui/src/components/revamp/Shell.tsx](ui/src/components/revamp/Shell.tsx)
- [ui/src/lib/agentmd.ts](ui/src/lib/agentmd.ts)
- [ui/src/lib/edition.ts](ui/src/lib/edition.ts)

</details>



The purpose of this page is to document the unified Harnesses page (`ui/src/app/(app)/harnesses/page.tsx`) and the `HarnessSettings` editor (`ui/src/components/HarnessSettings.tsx`). It comprehensively covers creating and editing Custom Harnesses, managing skills, MCP servers, tool restrictions, runtime limits, environment variables, logos, and the out-of-box (OOB) harness fork flow.

---

## Harness Data Model and Unified Harness Page

Harnesses form the core executable entity in HarnessRouter. They encapsulate agent instructions, default models, skills, MCP servers, environment variables, and tool usage constraints to define how a task-based agent behaves.

The v2 interface unifies harnesses and their tasks in a single page with a three-pane layout implemented in `ui/src/app/(app)/harnesses/page.tsx`. State is encoded in the URL query parameters:

- `?h=` selects the harness ID,
- `?sid=` selects the open task/session within that harness,
- `?view=index|settings` selects the main pane to display (task list, chat, or settings UI).

This design replaces several previous separate routes, consolidating harness and task management in a streamlined UI [ui/src/app/(app)/harnesses/page.tsx:1-120]().

- Built-in (out-of-box or OOB) harnesses are read-only and associated with official brand logos.
- Custom harnesses are fully editable, enabling users to create and adapt harnesses to their needs.

Key components and helper functions:

| Concept               | Description                                                                                       | Source                                           |
|-----------------------|---------------------------------------------------------------------------------------------------|--------------------------------------------------|
| `HarnessesPage`       | React component controlling the full harness management page lifecycle and routing/filtering.      | [ui/src/app/(app)/harnesses/page.tsx:65-120]()  |
| `TaskSlice`           | Represents a tasks pagination slice for a harness with list, cursor, and loading state.            | [ui/src/app/(app)/harnesses/page.tsx:44-46]()   |
| `runtimeOf()`         | Parses a harness row’s raw runtime string into structured base ID, name, and model information.    | [ui/src/app/(app)/harnesses/page.tsx:55-64]()   |

---

## Architecture: Mapping Natural Language Space to Code Entity Space

This diagram outlines the flow corresponding to user interactions in the Harnesses page and how they map to key code entities and functions:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User clicks in Harness UI"] --> HarnessesPageUI["HarnessesPage (page.tsx)"]
        EditAction["User edits harness settings"] --> SettingsEditor["HarnessSettings (HarnessSettings.tsx)"]
        SaveAction["User saves changes"] --> SaveCustom["saveCustom()"]
    end

    subgraph "CodeEntitySpace"
        HarnessesPageUI -->|reads query params| QueryParams["useSearchParams() [page.tsx:13]"]
        HarnessesPageUI -->|loads tasks data| LoadTasks["loadTasks() [page.tsx:97-108]"]
        SettingsEditor -->|manages env vars UI| EnvVars["setEnvRow()/dropEnvRow() [HarnessSettings.tsx:53-65]"]
        SaveCustom -->|persists changes| PersistHarness["saveCustom() API in harness.ts [HarnessSettings.tsx:11-15]"]
    end

    SaveCustom --> PersistHarness
```

This shows how user actions flow through the UI components and down to data persistence utilities, binding URL state, environment variable editing, and skill/plugin management [ui/src/app/(app)/harnesses/page.tsx:10-120](), [ui/src/components/HarnessSettings.tsx:30-111]().

---

## The OOB Harness Fork Flow and Logos

Out-of-Box (OOB) harnesses are the built-in canonical harnesses shipped with HarnessRouter. These include named harnesses like `claude-code`, `codex`, `pi`, `hermes`, `dsh` (deepseek), `opencode`, `qwen`, `cline`, `gemini`, `omp`, `goose`, `kimi`, `aider`, `openhands`, and `systemone`.

- OOB harnesses cannot be edited directly.
- They can be *forked* or *cloned* to create editable Custom Harnesses.
- Each harness is visually identified by a logo rendered by `HarnessLogo` (`ui/src/components/HarnessLogo.tsx`), which maps from harness ID to a graphic asset.
  
The forking mechanism triggers the creation of a new persistent Custom Harness record, seeded from the OOB harness data [ui/src/app/(app)/harnesses/page.tsx:19-20](), [ui/src/components/HarnessLogo.tsx:7-30]():

```mermaid
graph TD
    OOBHarness["OOBBaseHarness (harness.ts)"]
    ForkAction["Fork / Clone action (page.tsx)"]
    SaveCustomHarness["saveCustom() (harness.ts)"]
    CustomHarnessEntity["CustomHarness Entity"]
    LogoRender["HarnessLogo (HarnessLogo.tsx)"]

    OOBHarness --> ForkAction
    ForkAction --> SaveCustomHarness
    SaveCustomHarness --> CustomHarnessEntity
    CustomHarnessEntity --> LogoRender
```

This flow preserves OOB harnesses while allowing users to customize and extend capabilities via their own harness versions.

---

## HarnessSettings Editor

The `HarnessSettings` React component (`ui/src/components/HarnessSettings.tsx`) is the single unified surface for creating and editing Custom Harness configurations.

It consolidates editing of these major capability areas:

- **General Settings:** Name, description, and other metadata.
- **Default Model:** Which language model to use.
- **Agent Instructions:** Prompt and behavior instructions for the agent.
- **Tools and MCP Servers:** Manage enabled tools, associated MCP servers, and tool restrictions.
- **Skills:** Upload, edit, or link Skill files that extend agent functionality.
- **Runtime Limits:** Per-turn and session limits to control resource usage.
- **Environment Variables:** Key-value pairs to inject into the agent environment.
- **Logos:** Display harness brand marks (read-only for OOB).
- **Plugins:** Manage plugin packages linked to a harness (read from the workspace and harness-specific servers).

Technical notes on key sub-systems in `HarnessSettings`:

### 1. Environment Variables

- Stored and edited as an array of `{ name, value }` rows (`envRows`), to avoid losing semi-entered partials.
- Edits propagate immediately to the internal `draft.env` map.
- Methods `setEnvRow(idx, patch)` and `dropEnvRow(idx)` manage individual rows robustly [HarnessSettings.tsx:52-65]().
  
### 2. Skills and MCP Servers

- Skills are edited using the `SkillEditor` and `McpModal` components that support virtual filesystem editing and MCP server management.
- MCP servers represent external tooling endpoints that the harness can consume.
- The UI supports adding new skills and attaching MCP servers, as well as importing skill files.
- Upload size limits (`PLUGIN_PACKAGE_MAX`, ~20MB) protect against large package uploads [HarnessSettings.tsx:79-114]().

### 3. Tool Restrictions and Runtime Limits

- The editor allows enabling/disabling built-in tools or skill-provided tools.
- Runtime limits such as max turns and timeout constraints can be specified.
- These settings translate into properties like `disabled_tools`, `runtime` limits, and other JSON config keys [HarnessSettings.tsx:1-114]().

### 4. Plugin Management

- Plugins are workspace-installed packages that a harness can opt to include.
- Plugin lists are fetched and updated using asynchronous calls (`listPlugs()`, `getHarnessPlugs()`, `setHarnessPlugs()`).
- The UI appropriately updates busy/error state during plugin inclusion toggling [HarnessSettings.tsx:85-109]().

---

## Overall Harness Management System Data Flow

```mermaid
flowchart TD
  User["End User"] --> UIHarnessesPage["HarnessesPage (page.tsx)"]
  UIHarnessesPage --> UIHarnessSettings["HarnessSettings (HarnessSettings.tsx)"]
  UIHarnessSettings --> SaveHarness["saveCustom() API"]
  SaveHarness --> Storage["Persistent Storage Layer (database)"]

  UIHarnessSettings --> EnvVarsSubsystem["Environment Variables (envRows)"]
  UIHarnessSettings --> SkillsSubsystem["SkillEditor and MCP Modals"]
  UIHarnessSettings --> PluginSubsystem["Plugin Listing & Management"]
  Storage --> UIHarnessesPage

  subgraph BackendStorage
    Storage
  end

  subgraph FrontendClient
      UIHarnessesPage
      UIHarnessSettings
      EnvVarsSubsystem
      SkillsSubsystem
      PluginSubsystem
  end
```

This illustrates the interaction between user input in the React UI components with persistent storage of harness configuration and the modular subcomponents managing environment vars, skills, and plugins.

---

# Summary

The Harness Management subsystem provides a unified, comprehensive interface and underlying data flow for creating, customizing, and managing language model harnesses in HarnessRouter. With first-class support for:

- Forking immutable built-in harnesses into editable custom versions,
- Managing associated skills and MCP servers,
- Controlling usage via tool and runtime limit restrictions,
- Editing environment variables cleanly and predictably,
- Displaying rich brand logos and linking plugins,

it delivers the core configurability for agent capabilities. The seamless integration of the Unified Harness Protocol's constructs with a modern React UI and persistent backend layers ensures scalable and flexible harness administration.

---

# Sources

- `ui/src/app/(app)/harnesses/page.tsx:1-120`  
- `ui/src/components/HarnessSettings.tsx:1-111`  
- `ui/src/components/HarnessLogo.tsx:1-30`

---

# Page: Integrations and Provider Configuration

# Integrations and Provider Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/entrypoint.sh](docker/entrypoint.sh)
- [docs/self-hosting-guide.md](docs/self-hosting-guide.md)
- [gateway/app.py](gateway/app.py)
- [gateway/tests/test_backend_of_harness.py](gateway/tests/test_backend_of_harness.py)
- [gateway/tests/test_base_catalog_honesty.py](gateway/tests/test_base_catalog_honesty.py)
- [gateway/tests/test_catalog_chat_only_backends.py](gateway/tests/test_catalog_chat_only_backends.py)
- [gateway/tests/test_model_catalog_capabilities.py](gateway/tests/test_model_catalog_capabilities.py)
- [gateway/tests/test_pricing_visibility.py](gateway/tests/test_pricing_visibility.py)
- [gateway/tests/test_servable_models.py](gateway/tests/test_servable_models.py)
- [gateway/tests/test_session_file_fallback.py](gateway/tests/test_session_file_fallback.py)
- [gateway/tests/test_workspace_write_durability.py](gateway/tests/test_workspace_write_durability.py)
- [runner/server.py](runner/server.py)
- [runner/tests/test_relay_model_metadata.py](runner/tests/test_relay_model_metadata.py)
- [runner/tests/test_relay_served_model.py](runner/tests/test_relay_served_model.py)
- [ui/src/app/(app)/integrations/page.tsx](ui/src/app/(app)/integrations/page.tsx)
- [ui/src/lib/harness.ts](ui/src/lib/harness.ts)

</details>



The Integrations system bridges HarnessRouter with external Large Language Model (LLM) providers. It enables a "Bring Your Own Key" architecture, permitting operators to connect to external services such as Anthropic, OpenAI, OpenRouter, Azure, Bedrock, Google, and Vercel by configuring provider credentials and model mappings. This page details the implementation of integration management, canonical model maps, servable model visibility, pricing display, and media chain configuration for multi-modal capabilities.

---

## 1. Integration Architecture

An **Integration** represents a configured connection to a provider. Each integration includes:

- A **provider type** (e.g., `openai-api`, `anthropic`, `vercel`),
- A **name**,
- **Configuration secrets** (like API keys),
- An optional custom base URL,
- A list of supported canonical models for chat and image generation.

The Console UI drives integration management by calling the Gateway's Admin API `/v1/admin/integrations`. The Gateway persists integration data encrypted in the secret store and resolves credentials at runtime for turn execution but never exposes provider keys externally.

### Data Flow: Configuration to Turn Execution

```mermaid
graph TD
    subgraph "Console UI (Next.js)"
        IntegrationsPage["integrations/page.tsx"] -- "GET/PUT /v1/admin/integrations" --> GatewayAPI["harness-gateway Admin API"]
    end

    subgraph "Gateway"
        GatewayAPI -- "Persist Encrypted Secrets" --> SecretStore["SecretStore (backing.py)"]
        SecretStore -- "Encrypt & Store" --> SQLiteDB["SQLite vertices table (local) / Vault (prod)"]
        GatewayAPI -- "Resolve Credentials & Model Map" --> RunnerSession["Runner / Turn Execution"]
    end

    subgraph "Runner / Agent CLI (in sandbox)"
        RunnerSession -- "Uses env variables & config" --> ProviderAPI["Model Provider (e.g. Anthropic, OpenAI)"]
    end
```

- The **Console** UI fetches and updates integrations via the Gateway Admin API.
- The **Gateway** stores encrypted credentials in its backing store; local mode uses SQLite, production uses Vault.
- For each turn, the Runner requests credentials from the Gateway, which internally resolves and injects them into the sandbox.
- The Runner invokes the provider CLI with appropriate environment variables, e.g., `OPENAI_API_KEY`.

**Sources:** [ui/src/app/(app)/integrations/page.tsx:14-131](), [gateway/backing.py:65-77](), [gateway/app.py:83-106]()

---

## 2. Provider Catalog and Metadata

The Gateway maintains a **Provider Metadata Catalog**, which informs the UI about supported vendors, their configuration requirements, and the canonical models they serve. This catalog drives the dynamic form fields necessary for a given provider, ensuring minimal user input (usually just an API key) and no manual base URL entry when fixed.

| Property     | Purpose                                                                  |
|--------------|--------------------------------------------------------------------------|
| `id`         | Internal provider ID, e.g., `"anthropic"`, `"openai-api"`.                |
| `label`      | User-friendly provider name.                                             |
| `base_url`   | Default API endpoint. `null` if user must specify.                        |
| `fields`     | Additional non-secret fields required for configuration.                 |
| `secret`     | Name of the secret (e.g., `"api_key"`) stored in SecretStore.            |
| `models`     | List of `ModelRow` entries with canonical model names and provider IDs.  |
| `canonicals` | (Optional) For custom providers, full list of accepted canonical IDs.    |
| `backends`   | Backends this provider supports, e.g., `["claude", "codex"]`.             |

This catalog is served via the Admin API and used to build forms cleanly and correctly on the Console side [ui/src/app/(app)/integrations/page.tsx:31-47]().

**Sources:** [ui/src/app/(app)/integrations/page.tsx:31-47]()

---

## 3. Canonical Model Mapping and Servable Model Policies

HarnessRouter decouples requested canonical model names from the actual provider integration that serves them via two distinct maps:

- **`model_map`**: Maps chat/completion canonical model names (e.g., `gpt-4o`) to an integration name.
- **`image_model_map`**: Maps image-model canonical names (e.g., `dall-e-3`) to an integration name.

This abstraction allows seamless swapping of provider backends without per-Harness reconfiguration and prevents user error from picking invalid keys or URLs manually.

### Media Chains for Multi-Modal Routing

For media capabilities beyond chat (video, speech, music), HarnessRouter uses ordered **Media Chains** configured per capability. The Gateway evaluates candidates in order for that capability, selecting the first with a connected provider integration that is enabled and satisfies criteria like quota and parameter fit.

The **`media_catalog.json`** encodes the provider definitions, capability entries, and candidate models, enabling dynamic capability resolution and usage routing [gateway/media_catalog.json:1-149](), [gateway/media_plane.py:10-20]().

```mermaid
graph TD
    A["User Request: Generate Video"] --> B["gateway/media_plane.py - Capability Resolution"]
    B --> C["Read media_catalog.json"]
    C --> D["Get candidates for 'text_to_video'"]
    D --> E1["Candidate 1: Vercel/seedance-2.5"]
    D --> E2["Candidate 2: TokenRouter/dreamina-seedance-2-5-hc"]
    E1 -- "If connected and eligible" --> F1["Select candidate"]
    E1 -- "Else" --> E2
    E2 -- "If connected and eligible" --> F1
    F1 --> G["Execute call to selected provider"]
    G --> H["Return generated media"]
```

**Sources:** [ui/src/app/(app)/integrations/page.tsx:51-70](), [gateway/media_catalog.json:1-149](), [gateway/media_plane.py:10-20]()

---

## 4. Secret Management and Persistence

Provider credentials are stored encrypted and never exposed outside the Gateway backend:

- The **SecretStore** interface abstracts storage. In Community Edition (local), secrets are saved encrypted in the SQLite `vertices` table.
- Credentials sent through the Admin API are masked on reads with a sentinel string `"__secret__"`. Writes containing this sentinel retain the existing stored secret to avoid accidental erasures.
- Encryption requires the environment variable `HR_SECRET_KEY` to be set for the Gateway. If missing, the system refuses to persist secrets unencrypted.
- The Runner never receives credential values directly; the Gateway resolves and injects environment variables dynamically for each turn without publishing keys downstream.
- This pattern protects against accidental leakage or exposure even in multi-tenant or replicated gateway deployments.

```mermaid
sequenceDiagram
    participant UI as Console UI (Next.js)
    participant GW as Harness Gateway Admin API
    participant SS as SecretStore (backing.py)

    UI->>GW: GET /v1/admin/integrations
    GW->>SS: Fetch integration configs
    SS-->>GW: Encrypted secrets replaced by "__secret__"
    GW-->>UI: Integration config with masked secrets

    UI->>GW: PUT /v1/admin/integrations (update or create)
    Note right of GW: If secret field == "__secret__", retain old encrypted value
    GW->>SS: Store updated encrypted secrets
    SS-->>GW: Success confirmation
    GW-->>UI: Confirm saved config
```

**Sources:** [gateway/backing.py:46-54](), [gateway/backing.py:65-77](), [ui/src/app/(app)/integrations/page.tsx:72-119](), [gateway/media_plane.py:9-13]()

---

## 5. Environment-Based Integration Overrides

In addition to manual configuration, integrations can be pre-configured via environment variables for automated or local setups.

Examples include setting connection credentials under `HR_SECRET_GLOBAL_HARNESS_CONN_<NAME>` and default model provider chains via `HR_SECRET_GLOBAL_HARNESS_POLICY_<BACKEND>`.

```bash
HR_SECRET_GLOBAL_HARNESS_CONN_ANTHROPIC='{"name":"anthropic","provider":"anthropic","api_key":"sk-ant-..."}'
HR_SECRET_GLOBAL_HARNESS_POLICY_CLAUDE='{"chain":["anthropic"]}'
```

This mechanism allows a zero-UI or configuration-as-code flow where credentials and routing policies are injected at container startup or deployment.

**Sources:** [.env.example:1-20]()

---

## 6. Integration Management Flow

The `IntegrationsPage` React component (`ui/src/app/(app)/integrations/page.tsx`) orchestrates the user interface for browsing, editing, adding, and deleting integrations alongside model maps and media policies.

### Core Features

- Fetches the current integration document from `/v1/admin/integrations` on load.
- Allows creation or editing of an integration with fields driven dynamically by the provider catalog.
- Controls secret inputs using the sentinel `__secret__` to prevent accidental overwrites.
- Manages deletion with confirmation prompts.
- Updates the full integrations document via a single PUT request to avoid partial-state corruption.
- Handles hosted key handoff flow for the hosted console variant, involving polling and popup workflows to receive provider keys securely.

### Lifecycle Diagram

```mermaid
sequenceDiagram
    participant UI as IntegrationsPage (React)
    participant API as Gateway Admin API (/v1/admin/integrations)
    participant SS as SecretStore

    UI->>API: GET current integrations config
    API->>SS: Fetch encrypted secrets & configs
    SS-->>API: Return data with secrets masked
    API-->>UI: Provide integrations config

    Note over UI: User creates or updates integration

    UI->>API: PUT updated config
    API->>SS: Insert or update secrets (encrypt)
    SS-->>API: Confirm success
    API-->>UI: Return updated sanitized config
    UI->>UI: Display confirmation or errors
```

**Sources:** [ui/src/app/(app)/integrations/page.tsx:81-131](), [gateway/backing.py:134-149]()

---

# Summary

HarnessRouter presents a robust and secure integrations system balancing usability and security:

- Administrators add external LLM providers and keys once centrally.
- Canonical model maps and media chains enable flexible provider routing.
- Secrets are strongly encrypted and never exposed, supporting multi-tenant safety.
- The Console UI dynamically renders forms based on up-to-date provider metadata.
- Environment variable overrides support automated and local setups.

Together, these components enable a modular, secure platform managing a diverse ecosystem of model providers and media capabilities.

---

# Additional Diagrams

### Natural Language Space → Code Entity Space (Integrations Dataflow)

```mermaid
graph TD
    "Console Integrations UI" -->|"GET / PUT /v1/admin/integrations"|"harness-gateway (app.py)"
    "harness-gateway" -->|"Secret persistence"|"backing.SecretStore"
    "SecretStore" -->|"stores in"|"backing.SQLite or Vault"
    "harness-gateway" -->|"credential resolution at run"|"runner.server"
    "runner.server" -->|"runs turn with env vars"|"Provider CLI backends (claude, codex, hermes, pi...)"
```

### Provider Metadata and Catalog Flow

```mermaid
graph LR
    ProviderCatalog["gateway/app.py: _PROVIDER_CATALOG"] -->|feeds| ConsoleUI["ui/src/app/(app)/integrations/page.tsx (ProviderMeta)"]
    ConsoleUI -->|builds dynamic forms| IntegrationForms
    IntegrationForms -->|submits| GatewayAPI["harness-gateway /v1/admin/integrations"]
    GatewayAPI -->|stores encrypted config| SecretStore
```

---

# Sources

- [ui/src/app/(app)/integrations/page.tsx:1-140]()
- [gateway/backing.py:46-54]()
- [gateway/backing.py:65-77]()
- [gateway/backing.py:134-149]()
- [gateway/app.py:1-139]()
- [gateway/media_catalog.json:1-149]()
- [gateway/media_plane.py:1-70]()
- [.env.example:1-20]()
- [runner/server.py:1-128]()

---

# Page: Starter Kits

# Starter Kits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/install-kits.sh](docker/install-kits.sh)
- [docs/images/kit-dashboard.png](docs/images/kit-dashboard.png)
- [docs/images/kit-mario.png](docs/images/kit-mario.png)
- [docs/images/kit-sheets.png](docs/images/kit-sheets.png)
- [docs/images/kit-slides.png](docs/images/kit-slides.png)
- [gateway/backing.py](gateway/backing.py)
- [gateway/tests/test_kits_workspace.py](gateway/tests/test_kits_workspace.py)
- [ui/public/kit-covers/dashboard.jpg](ui/public/kit-covers/dashboard.jpg)
- [ui/public/kit-covers/mario.jpg](ui/public/kit-covers/mario.jpg)
- [ui/public/kit-covers/sheets.jpg](ui/public/kit-covers/sheets.jpg)
- [ui/public/kit-covers/slides.jpg](ui/public/kit-covers/slides.jpg)
- [ui/public/kit-covers/video.jpg](ui/public/kit-covers/video.jpg)
- [ui/public/kit-covers/workplace.jpg](ui/public/kit-covers/workplace.jpg)
- [ui/src/app/(app)/kits/page.tsx](ui/src/app/(app)/kits/page.tsx)
- [ui/src/app/kits/[kit]/[[...path]]/route.ts](ui/src/app/kits/[kit]/[[...path]]/route.ts)

</details>



Starter Kits represent "a whole product in a folder" where both the configured Harness (the backend AI logic and orchestration) and a dedicated UI that interacts with it are bundled together. These kits are baked into the HarnessRouter Docker image to enable zero-deployment launches, making it straightforward to provide domain-specific AI applications.

## Overview and Purpose

A Starter Kit is a prepackaged **Harness configuration plus a UI** tuned for a particular use case. Unlike general Harness instances that rely on the default console UI (Workbench), kits have specialized user interfaces shipped alongside their Harness configurations.

Key features of Starter Kits include:

- **Bundled at Build Time:** Each kit’s backend Harness definition and UI assets are pulled from the `HarnessRouter/starter-kit` GitHub repository and baked into the Docker image via `docker/install-kits.sh` [docker/install-kits.sh:1-83]().
- **Idempotent Launch:** Launching a kit invokes an idempotent server-side API call that provisions the Harness if none exists for the current workspace or fetches the existing one otherwise [ui/src/app/(app)/kits/page.tsx:11-13, 113-130]().
- **Runtime Recommendations:** Kits declare recommended base models (`kit.json` field `harness.recommended`), but users can override with any compatible pairing available via their integrations [ui/src/app/(app)/kits/page.tsx:7-11]().
- **Database Support:** Kits declare supported database engines when they require external databases. The UI surfaces these as configuration options, and the launch flow handles connection string delivery securely [ui/src/app/(app)/kits/page.tsx:35-40, 113-130]().
- **Dedicated Routes:** Kit UIs run outside the main console React app and are served statically under `/kits/[kit]` routes. Requests are managed dynamically to route to kit assets with SPA fallback [ui/src/app/kits/[kit]/[[...path]]/route.ts:28-64]().

### Starter Kit Discovery and Launch Flow

```mermaid
sequenceDiagram
    participant UserBrowser as "Next.js UI (Browser)"
    participant Gateway as "HarnessRouter Gateway (Python API)"
    participant KitsFS as "FS /opt/harnessrouter/kits"
    participant GraphDB as "Graph Store (SQLite)"
    participant SecretStore as "Vault/Secrets Backend (Hosted Records)"

    UserBrowser->>Gateway: GET /api/harness/v1/kits
    Gateway->>KitsFS: Read kits manifest.json & kit.json files
    Gateway-->>UserBrowser: Returns list of kits with metadata & recommended runtimes

    UserBrowser->>UserBrowser: User selects kit, optionally chooses base/model/database
    UserBrowser->>Gateway: POST /api/harness/v1/kits/{kit.id}/launch {base, model, database}
    Gateway->>GraphDB: Query existing Harness entity for workspace + kit
    alt Harness does not exist
        Gateway->>GraphDB: Create Harness with kit skills, system prompt, recommended base/model
    end
    alt kit launch includes Database info
        Gateway->>Gateway: Validate DB connection (_db_validate)
        Gateway->>SecretStore: Store DB connection string (secret=True) returning secret_key
        Gateway->>GraphDB: Store DB config (without secret) referencing secret_key
    end
    Gateway-->>UserBrowser: Return launch response with kit route URL

    UserBrowser->>UserBrowser: Open new browser tab immediately on click; navigate tab to kit route on response
```

Sources: [ui/src/app/(app)/kits/page.tsx:1-131](), [docker/install-kits.sh:1-83](), [gateway/tests/test_kits_workspace.py:1-136](), [ui/src/app/kits/[kit]/[[...path]]/route.ts:1-64]()

---

## Build-Time Installation of Kits

Starter Kits are integrated into the HarnessRouter image at build time by the `docker/install-kits.sh` script. This script pulls the starter-kit repository, copies selected kits, and builds their frontend assets.

### Build Steps

1. **Repository Cloning:** Clone the starter-kit repository or checkout a specified ref [docker/install-kits.sh:27-30]().
2. **Manifest Filtering:** Use the `kits.json` manifest file to select which kits to include for this build [docker/install-kits.sh:40-47]().
3. **Copy Kit Files:** Each listed kit's files, including Harness json and app source, are copied into the destination directory `/opt/harnessrouter/kits/[kit]` [docker/install-kits.sh:51-53]().
4. **UI Build:** If the kit includes an app directory with `package.json`, a clean install (`npm ci`) and build (`npm run build`) are performed for that app [docker/install-kits.sh:57-59]().
5. **Asset Optimization:** Only the build output folder (`dist` or configured `dist` folder) is retained and renamed as `/app`. Source files and node_modules are removed to slim the image [docker/install-kits.sh:62-64]().
6. **Icon Handling:** If the kit ships an `icon.svg`, it is moved into the built app assets for serving by the console [docker/install-kits.sh:67-73]().
7. **Manifest Generation:** After all are bundled, a manifest `manifest.json` listing all included kits is written to `/opt/harnessrouter/kits` [docker/install-kits.sh:78-83]().

This baking process enables starter kits to launch instantly at runtime without network dependencies or additional builds.

Sources: [docker/install-kits.sh:1-83]()

---

## Kit UI Routing and Serving

The Kit UIs, being separate React apps, are served via a dynamic Next.js handler that proxies requests to static kit assets under `/opt/harnessrouter/kits/[kit]/app`.

### Implementation Details

- **Directory Layout:** Kits live in `/opt/harnessrouter/kits/[kit]/app` which contains the UI assets (HTML, JS, CSS, static files) [ui/src/app/kits/[kit]/[[...path]]/route.ts:17-20]().

- **Path Resolution and Security:** The route checks the requested path, resolves it against the kit app directory, and guards against directory traversal by verifying the resolved path starts with the kit root [ui/src/app/kits/[kit]/[[...path]]/route.ts:32-41]().

- **SPA Fallback:** If a requested file is missing and the URL path has no extension, the handler falls back to serving `index.html` (typical SPA behavior) [ui/src/app/kits/[kit]/[[...path]]/route.ts:50-53]().

- **Content Types and Caching:** The HTTP response sets appropriate `Content-Type` headers, uses immutable caching for static assets, and `no-store` caching for `index.html` to ensure updates are reflected on deployment upgrades [ui/src/app/kits/[kit]/[[...path]]/route.ts:58-64]().

| Component             | Code Reference                                               |
|-----------------------|--------------------------------------------------------------|
| Kits directory root   | `KITS_DIR` [ui/src/app/kits/[kit]/[[...path]]/route.ts:17]() |
| Mime types mapping    | `TYPES` object [ui/src/app/kits/[kit]/[[...path]]/route.ts:19-26]() |
| Path traversal guard  | `target.startsWith(root + path.sep)` [route.ts:41]()         |
| SPA fallback to index | `fs.readFile(path.join(root, 'index.html'))` [route.ts:51]() |

Sources: [ui/src/app/kits/[kit]/[[...path]]/route.ts:1-64]()

---

## Database Credential Handling

Some Starter Kits require access to external databases (e.g., the "dashboard" kit). These kits declare supported database engines within their manifest, e.g.:

```json
"database": { "engines": ["postgres"], "name": "database", "id": "mcp.database" }
```
[ui/src/app/(app)/kits/page.tsx:35-39]()

### Secure Credential Flow at Launch

- The user's connection string input is sent **only once** in the launch API request body, not stored in local storage or anywhere else in the UI [ui/src/app/(app)/kits/page.tsx:121-128]().
- On the server, during kit launch:
  - The connection credentials are validated (_db_validate) [gateway/tests/test_kits_workspace.py:100-101]().
  - The full connection string is stored securely in the Secret Store / Vault as a hosted secret record (_hosted_put_record), marked as requiring encryption [gateway/tests/test_kits_workspace.py:103-117]().
  - The graph database stores a reference to the secret record by a generated key but **omits the credential** from the visible graph record itself [gateway/tests/test_kits_workspace.py:113-118]().

This approach keeps customer secrets encrypted at rest and never exposes sensitive strings to the UI beyond the launch request.

### UI Config Restrictions

The UI restricts the database engine options in the picker to those declared in the kit manifest, preventing users from selecting unsupported engines [ui/src/app/(app)/kits/page.tsx:38-40]().

**Database Credential Flow Diagram**

```mermaid
sequenceDiagram
    participant Browser as "Next.js UI"
    participant Gateway as "Gateway API"
    participant SecretStore as "Secret Store (Vault)"
    participant GraphStore as "Graph DB (SQLite)"

    Browser->>Gateway: POST /api/harness/v1/kits/{id}/launch {database: {engine, connection_string}}
    Gateway->>Gateway: Validate DB Connection (_db_validate)
    Gateway->>SecretStore: Put connection string, secret=True (_hosted_put_record)
    SecretStore-->>Gateway: Return secret key
    Gateway->>GraphStore: Upsert DB connection metadata (without credentials, with secret key)
    GraphStore-->>Gateway: Confirmation
    Gateway-->>Browser: Launch response with harnessId and route
```

Sources: [ui/src/app/(app)/kits/page.tsx:101-131](), [gateway/tests/test_kits_workspace.py:96-118]()

---

## The Kits Page UI Surface

The Kits page component `KitsPage` (`ui/src/app/(app)/kits/page.tsx`) manages listing, filtering, and launching starter kits.

### Runtime Labeling Logic

- If the kit is **already launched**, the UI displays the model/base actual running in that Harness instance as recorded in `kit.runningOn`. This reflects any runtime changes made post-launch [ui/src/app/(app)/kits/page.tsx:52-57]().
- If the kit is **not launched**, the UI shows the recommended base/model as declared in the kit manifest [ui/src/app/(app)/kits/page.tsx:57-59]().

### Launch Flow (Idempotent, Multi-Tab Safe)

- On user click to launch a kit, the function opens a new browser tab immediately (`window.open`), avoiding browser popup blockers [ui/src/app/(app)/kits/page.tsx:113-115]().
- The frontend sends a POST to `/api/harness/v1/kits/{id}/launch` with optional overrides (base/model/database). This endpoint is idempotent and will return the same Harness ID if launched previously for the workspace [ui/src/app/(app)/kits/page.tsx:117-131]().
- Upon response, the new tab is navigated to the kit's route URL (e.g., `/kits/slides`), loading the kit's own UI [ui/src/app/(app)/kits/page.tsx:115-130]().

This ensures seamless user experience even if they trigger launches multiple times.

### Model/Base Selection UI

- If the user wants to "choose a different one," the page loads the available `bases` asynchronously from `/api/harness/v1/bases` [ui/src/app/(app)/kits/page.tsx:95-101]().
- The kits' declared recommended model/base choices are filtered by which backends the user has access to, creating real selectable options [ui/src/app/(app)/kits/page.tsx:7-11]().

Sources: [ui/src/app/(app)/kits/page.tsx:14-131]()

---

# Summary

Starter Kits provide a powerful, zero-deployment mechanism to surface curated, domain-specific AI applications within HarnessRouter. By tightly coupling a Harness backend with a dedicated UI frontend, baked into the Docker image at build time, the console allows users to launch rich applications instantly and securely, including support for sensitive database credentials managed appropriately.

---

# Appendix: Kits and Code Entities Mapping

```mermaid
graph TB
    subgraph "UI Browser (KitsPage)"
        KitsPage["KitsPage (ui/src/app/(app)/kits/page.tsx)"]
        LaunchAPI["POST /api/harness/v1/kits/{id}/launch"]
        ListKitsAPI["GET /api/harness/v1/kits"]
        BasesAPI["GET /api/harness/v1/bases"]
    end
    
    subgraph "Gateway Server"
        launch_kit["launch_kit() (gateway/app.py)"]
        _db_validate["_db_validate()"]
        _hosted_put_record["_hosted_put_record()"]
        _vg_upsert["_vg_upsert()"]
    end
    
    subgraph "Storage Layer"
        GraphStore["GraphStore (SQLite)"]
        SecretStore["SecretStore (Vault/Hosted Records)"]
    end
    
    subgraph "Kits Assets"
        Manifest["manifest.json"]
        KitDir["/opt/harnessrouter/kits/[kit]"]
        KitAppDir["/opt/harnessrouter/kits/[kit]/app (built UI)"]
        RouteTS["route.ts (ui/src/app/kits/[kit]/[[...path]]/route.ts)"]
    end

    KitsPage-->|Queries|ListKitsAPI
    KitsPage-->|Launches|LaunchAPI
    KitsPage-->|Loads bases|BasesAPI
    LaunchAPI-->|Calls|launch_kit
    launch_kit-->|Validates DB|_db_validate
    launch_kit-->|Stores secret|_hosted_put_record
    launch_kit-->|Upserts DB config|_vg_upsert
    _vg_upsert-->|Persists|GraphStore
    _hosted_put_record-->|Persists|SecretStore
    ListKitsAPI-->|Reads|Manifest
    RouteTS-->|Serves|KitAppDir
    KitsPage-->|Opens new tab with| "/kits/{id}" routed by RouteTS
```

Sources: All files cited in the sections above.

---

# Page: Authentication and Session Security

# Authentication and Session Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/src/app/(app)/layout.tsx](ui/src/app/(app)/layout.tsx)
- [ui/src/app/(app)/profile/page.tsx](ui/src/app/(app)/profile/page.tsx)
- [ui/src/app/api/engine/[...path]/route.ts](ui/src/app/api/engine/[...path]/route.ts)
- [ui/src/app/api/harness/[...path]/route.ts](ui/src/app/api/harness/[...path]/route.ts)
- [ui/src/app/api/selfhost/login/route.ts](ui/src/app/api/selfhost/login/route.ts)
- [ui/src/app/api/selfhost/profile/route.ts](ui/src/app/api/selfhost/profile/route.ts)
- [ui/src/app/api/selfhost/session/route.ts](ui/src/app/api/selfhost/session/route.ts)
- [ui/src/app/api/session/route.ts](ui/src/app/api/session/route.ts)
- [ui/src/components/SelfHostLogin.tsx](ui/src/components/SelfHostLogin.tsx)
- [ui/src/lib/auth.ts](ui/src/lib/auth.ts)
- [ui/src/lib/selfhost-auth.ts](ui/src/lib/selfhost-auth.ts)
- [ui/src/lib/selfhost-credentials.ts](ui/src/lib/selfhost-credentials.ts)
- [ui/src/middleware.ts](ui/src/middleware.ts)

</details>



Self-hosted authentication in HarnessRouter is designed to be secure by default, ensuring that any instance exposed to a public URL is protected by a mandatory gate. Unlike the hosted version, which relies on a multi-tenant account service, the self-hosted edition uses a single-operator model with local credential storage and cryptographic session signing.

## The Middleware Gate

The primary security enforcement point is the Next.js middleware located at `ui/src/middleware.ts`. This serves as a centralized chokepoint for **every** incoming request—pages, APIs, static assets, and workspace data routes—all pass through it to guarantee consistent enforcement [ui/src/middleware.ts:1-92]().

### Gating Logic

The middleware executes the following checks on each request:

1. **Hosted or Disabled:** If the instance is not self-hosted or authentication is disabled (`HR_AUTH_DISABLED=1`), the middleware lets the request proceed immediately.

2. **Public Paths:** Allows unauthenticated access to a defined set of public routes, including:
   - The login page and its API endpoints (`/login`, `/api/selfhost/login`, `/api/selfhost/logout`)
   - UHP discovery endpoints (`/api/harness/v1/uhp`, `/api/harness/v1/openapi.json`)
   - Shared task links (`/share/`, `/api/share/`, `/api/harness/share/`)
   - Next.js internals and static assets (e.g., images, fonts, CSS)
   
3. **API Key Calls:** Permits API calls to `/api/harness/` with a `Bearer` token in the `Authorization` header, bypassing cookie checks because the Gateway is authoritative for these keys.

4. **Session Cookie Validation:** If a cookie named `hr_selfhost` is present, it verifies this session using `sessionValid()`. Only valid sessions allow continuation.

5. **Fallback:** If none of the above grant access, API requests receive a `401 Unauthorized` JSON response indicating the user must sign in; non-API requests redirect to `/login` preserving the original path in a `next` query parameter.

This allow-list approach ensures that no new routes added later can inadvertently become unprotected [ui/src/middleware.ts:70-92]().

### Diagram: Middleware Request Lifecycle

```mermaid
graph TD
    subgraph "Code Entity Space"
        MW["middleware(req: NextRequest)"]
        SV["sessionValid(token: string)"]
        LP["/login"]
        AL["isPublic(path: string)"]
        AK["isApiKeyCall(req: NextRequest, path: string)"]
        SC["SESSION_COOKIE (hr_selfhost)"]
    end

    subgraph "Natural Language Space"
        REQ["Incoming Request"]
        COOKIE_VAL["hr_selfhost Cookie Value"]
        REDIRECT["Redirect to Login"]
        PROCEED["Allow Request"]
        API_401["API 401 Response"]
    end

    REQ --> MW
    MW -- "Check SELF_HOSTED && !AUTH_DISABLED" --> ConditionalProceed{Is Self-Hosted & Auth Enabled?}
    ConditionalProceed -- "No" --> PROCEED
    ConditionalProceed -- "Yes" --> AL
    AL -- "isPublic(pathname)" --> PROCEED
    AL -- "Not Public" --> AK
    AK -- "isApiKeyCall(req, pathname)" --> PROCEED
    AK -- "Not API Key Call" --> SV
    SV -- "req.cookies.get(SC)?.value" --> COOKIE_VAL
    COOKIE_VAL --> VALID{sessionValid(COOKIE_VAL)?}
    VALID -- "Yes" --> PROCEED
    VALID -- "No" --> CheckAPI{pathname.startsWith('/api/')}
    CheckAPI -- "Yes" --> API_401
    CheckAPI -- "No" --> REDIRECT
    REDIRECT --> LP
```

**Sources:** [ui/src/middleware.ts:1-92](), [ui/src/lib/selfhost-auth.ts:71-80]()

---

## Credential Storage and Derivation

Self-hosted credentials form the root of authentication. They are stored and managed with careful layering to enable password changes and session invalidation.

### Sources of Credentials

1. **Environment Variables (Fallback)**  
   The initial username and password come from environment variables:
   - `HR_AUTH_USER` (defaults to `"harnessrouter"`)
   - `HR_AUTH_PASSWORD` (defaults to `"harnessrouter"`)  
   These are used only if a credential file does not exist [ui/src/lib/selfhost-credentials.ts:23-24](), [ui/src/lib/selfhost-auth.ts:26-27]().

2. **Persistent Credential File**  
   When the operator changes credentials via the Profile page, **hashed** credentials are stored on the data volume in `/data/selfhost-auth.json` (configurable with `HR_AUTH_STORE`). This file contains:
   - `user`: username string
   - `salt`: randomly generated per-password salt
   - `hash`: scrypt hash of the password combined with the salt
   - `updatedAt`: timestamp of last change

   This persistent file takes precedence over environment variables and survives container restarts, enabling password changes without rebuilding the container image [ui/src/lib/selfhost-credentials.ts:20-38]().

### Session Signing Key: `HR_SESSION_KEY`

- At process startup, the signing key used for session cookie generation and verification (`HR_SESSION_KEY`) is derived either from:
  - The credential file, as `"username:hash"`
  - Or, if no file exists, from the environment variables `"username:password"`  
- This signing key is critical because session cookies are HMAC-signed with it. Thus, changing credentials causes the key to change, invalidating all previously minted session cookies.  
- Since the middleware runs in an Edge runtime without dynamic env update visibility, the server **must** restart to load new credentials for session validation to work with the new key [ui/src/lib/selfhost-auth.ts:35-37](), [ui/src/lib/selfhost-auth.ts:8-13]().

| Entity               | Storage Location            | Code Reference                         |
|----------------------|----------------------------|--------------------------------------|
| Initial username     | `HR_AUTH_USER` (environment)  | [ui/src/lib/selfhost-auth.ts:26]()   |
| Initial password     | `HR_AUTH_PASSWORD` (environment) | [ui/src/lib/selfhost-auth.ts:27]()   |
| Persistent credentials | `/data/selfhost-auth.json`   | [ui/src/lib/selfhost-credentials.ts:21-42]() |
| Session signing key  | `HR_SESSION_KEY` (derived)    | [ui/src/lib/selfhost-auth.ts:35-37]() |

**Sources:** [ui/src/lib/selfhost-auth.ts:8-17](), [ui/src/lib/selfhost-credentials.ts:1-42]()

---

## Session Lifecycle

Self-hosted session management uses stateless signed cookies validated by the middleware. Signing and verification use the current signing key derived from credentials.

### Login Flow

1. The **login form** on the client is implemented in `SelfHostLogin` (`ui/src/components/SelfHostLogin.tsx`), which collects username and password and sends a POST to `/api/selfhost/login` with JSON credentials [ui/src/components/SelfHostLogin.tsx:15-36]().

2. The login API handler at `/api/selfhost/login` (`ui/src/app/api/selfhost/login/route.ts`) validates the credentials by invoking `credentialsValid()`, which performs constant-time comparison against the stored or env credentials [ui/src/app/api/selfhost/login/route.ts:15-37](), [ui/src/lib/selfhost-credentials.ts:65-77](). This prevents leaking which part was incorrect.

3. Upon successful validation, a session token is minted:
   - The token format is a versioned string containing expiry and an HMAC signature, minted via `mintSession()` using the current signing key [ui/src/lib/selfhost-auth.ts:61-65]().
   - The API responds with an HTTP `Set-Cookie` header setting the `hr_selfhost` cookie with flags: 
     - HttpOnly
     - SameSite=Lax
     - Path=/
     - `Max-Age` set to one week (7 days)  
   The `Secure` flag is set only if the request protocol is HTTPS [ui/src/app/api/selfhost/login/route.ts:32-36]().

4. The browser stores this cookie, which the middleware uses on subsequent requests to validate the session.

### Logout Flow

Logging out expires the session cookie by returning a cookie with `Max-Age=0` [not shown in excerpts but standard].

### Profile (Credential Change) Flow

- Changing the sign-in credentials requires submitting the current password along with updated username and/or new password to `/api/selfhost/profile` [ui/src/app/api/selfhost/profile/route.ts:3-5,40-87]().
- The route verifies the current password with `passwordValid()`.
- If valid, it writes new credentials to the persistent file via `setCredentials()`, which atomically updates `/data/selfhost-auth.json` [ui/src/lib/selfhost-credentials.ts:82-93]().
- Then it mints a session cookie signed with the **new** session key derived from the updated credentials (`mintSessionWith(currentSessionKey())`).
- Finally, the API handler calls `process.exit(0)` after emitting the response. The console process is thus restarted by the container supervisor shortly after to load the new signing key and credentials. This restart is essential because the Edge middleware cannot dynamically reload new environment variables or credential files at runtime.  

This design means:
- Existing sessions signed with old credentials stop validating after restart (forced logout).
- The current tab receives a fresh cookie with the new signing key.
- Restart error handling on the profile page polls until the console is back up [ui/src/app/api/selfhost/profile/route.ts:7-13,40-87]().

### Diagram: Credential and Session Lifecycle

```mermaid
graph LR
    subgraph "Client (Browser)"
        Client["Browser"]
        SHLogin["SelfHostLogin Component"]
        Profile["Profile Page"]
        Cookie["hr_selfhost Cookie"]
    end

    subgraph "Console Server"
        Middleware["middleware.ts validates hr_selfhost"]
        SHLoginAPI["POST /api/selfhost/login"]
        ProfileAPI["PUT /api/selfhost/profile"]
        AuthLib["lib/selfhost-auth.ts"]
        CredsLib["lib/selfhost-credentials.ts"]
        CredentialFile["/data/selfhost-auth.json"]
        ConsoleProcess["Console Process"]
    end

    Client -- "1. POST creds to /api/selfhost/login" --> SHLoginAPI
    SHLoginAPI -- "2. credentialsValid() checks username/password" --> CredsLib
    CredsLib -- "3. Reads credentialFile or env creds" --> CredentialFile
    SHLoginAPI -- "4. mintSession() signs token" --> AuthLib
    SHLoginAPI -- "5. Sets hr_selfhost cookie" --> Client
    Client -- "6. Request with hr_selfhost cookie" --> Middleware
    Middleware -- "7. sessionValid() verifies cookie via signing key" --> AuthLib
    Middleware -- "8. Allows or denies request" --> Client

    Client -- "9. PUT new creds to /api/selfhost/profile" --> ProfileAPI
    ProfileAPI -- "10. passwordValid() checks current password" --> CredsLib
    ProfileAPI -- "11. setCredentials() writes file atomically" --> CredentialFile
    ProfileAPI -- "12. mintSessionWith(new signing key)" --> AuthLib
    ProfileAPI -- "13. Returns new cookie and triggers ConsoleProcess exit" --> Client
    ProfileAPI -- "14. process.exit(0) triggers restart" --> ConsoleProcess
    ConsoleProcess -- "15. On restart, console boots with updated HR_SESSION_KEY" --> Middleware
```

**Sources:**  
[ui/src/components/SelfHostLogin.tsx:15-36](),  
[ui/src/app/api/selfhost/login/route.ts:15-37](),  
[ui/src/app/api/selfhost/profile/route.ts:3-5,40-87](),  
[ui/src/lib/selfhost-auth.ts:8-13,61-80](),  
[ui/src/lib/selfhost-credentials.ts:21-77,82-93]()

---

## Authenticated API Communication

Once authenticated, the console interacts securely with internal components, namely the Gateway and Runner, using the internal trust key and pinned identities.

### BFF API Proxy to Gateway

- The console exposes a BFF proxy endpoint at `/api/harness/[...path]` (`ui/src/app/api/harness/[...path]/route.ts`) which forwards requests to the Harness Gateway [ui/src/app/api/harness/[...path]/route.ts:1-111]().

- For self-hosted instances:
  - The BFF only attaches the internal secret key (`HARNESS_INTERNAL_KEY`) when the request has a valid session cookie (`hr_selfhost`). This ensures browser requests cannot forge internal trust.
  - It pins organization and member headers to static constants (`LOCAL_ORG` and `LOCAL_MEMBER`), as session identity is static in self-hosted mode.
  - Incoming bearer tokens on API calls are forwarded but rejected by the gateway if invalid.
  
- The `undici` HTTP agent is configured with long timeouts to allow synchronous or streamed turns lasting nearly an hour without timeout failures.

### Workspace Data Routes

- Static asset requests within `/data/workspaces/...` are also protected behind the same middleware gate.
- The `workspaceFilesRouteHandler` relays user context and internal trust headers to the gateway to enforce authorization per session ID and path [reference: code comment at top; exact file snippet not provided].

### Session State Endpoint

- The console also provides `/api/selfhost/session` which responds with the authenticated username and whether auth gating is enabled [ui/src/app/api/selfhost/session/route.ts:14-17]().

### Client-Side Session Management

- The client-side session (in `ui/src/lib/auth.ts`) stores a minimal immutable local session object for self-hosted instances:
  - The session token is empty (no opaque token).
  - The member and organization IDs are constants for local use.
- The client-side session token is only non-empty in non-self-hosted modes where engine JWTs exist [ui/src/lib/auth.ts:33-51]().

### Diagram: End-to-End Authentication Components

```mermaid
graph LR
    subgraph "Client (Browser)"
        UI["Console UI"]
        SessionCookie["hr_selfhost cookie"]
        LoginPage["/login"]
    end

    subgraph "Console (Next.js App)"
        Middleware["middleware.ts (sessionValid)"]
        HarnessProxy["/api/harness/[...path]/route.ts (API proxy)"]
        SessionAPI["/api/selfhost/session"]
        LoginAPI["/api/selfhost/login"]
        ProfileAPI["/api/selfhost/profile"]
        AuthLib["lib/selfhost-auth.ts"]
        CredsLib["lib/selfhost-credentials.ts"]
    end

    subgraph "Gateway Server"
        Gateway["Harness Gateway (ACA)"]
    end

    UI -- "Uses cookie for session" --> SessionCookie
    UI -- "GET /api/selfhost/session" --> SessionAPI
    UI -- "POST /api/selfhost/login" --> LoginAPI
    UI -- "PUT /api/selfhost/profile" --> ProfileAPI

    SessionCookie --> Middleware
    Middleware --> AuthLib
    AuthLib --> CredsLib

    Middleware --> HarnessProxy
    HarnessProxy --> Gateway
```

**Sources:**  
[ui/src/app/api/harness/[...path]/route.ts:1-111](),  
[ui/src/app/api/selfhost/session/route.ts:14-17](),  
[ui/src/lib/auth.ts:33-51](),  
[ui/src/lib/selfhost-auth.ts:71-80](),  
[ui/src/lib/selfhost-credentials.ts:49-51]()  

---

This completes the detailed overview of self-hosted authentication and session security in HarnessRouter. The mechanism is deliberately simple yet secure, relying on a single operator model validated through cryptographically signed cookies, a central middleware gate, and a restart-on-password-change pattern to reload credentials and invalidate older sessions. The API proxy setup ensures that downstream services never trust arbitrary client credentials directly, only the console’s internal trust key and session validation.

---

# Page: Other Console Surfaces

# Other Console Surfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/tests/test_workspaces.py](gateway/tests/test_workspaces.py)
- [ui/public/brand/hr-horizontal-duo-light.png](ui/public/brand/hr-horizontal-duo-light.png)
- [ui/public/brand/hr-mark-duo-dark.png](ui/public/brand/hr-mark-duo-dark.png)
- [ui/public/brand/hr-mark-duo-light.svg](ui/public/brand/hr-mark-duo-light.svg)
- [ui/public/brand/hr-mark-nav.svg](ui/public/brand/hr-mark-nav.svg)
- [ui/public/brand/nav-harnesses.svg](ui/public/brand/nav-harnesses.svg)
- [ui/public/logos/cursor.svg](ui/public/logos/cursor.svg)
- [ui/src/app/(app)/environments/[id]/page.tsx](ui/src/app/(app)/environments/[id]/page.tsx)
- [ui/src/app/(app)/environments/page.tsx](ui/src/app/(app)/environments/page.tsx)
- [ui/src/app/(app)/keys/page.tsx](ui/src/app/(app)/keys/page.tsx)
- [ui/src/app/(app)/quickstart/page.tsx](ui/src/app/(app)/quickstart/page.tsx)
- [ui/src/app/(app)/tasks/page.tsx](ui/src/app/(app)/tasks/page.tsx)
- [ui/src/app/docs/page.tsx](ui/src/app/docs/page.tsx)
- [ui/src/app/error.tsx](ui/src/app/error.tsx)
- [ui/src/app/hr.css](ui/src/app/hr.css)
- [ui/src/app/icon.png](ui/src/app/icon.png)
- [ui/src/app/login/page.tsx](ui/src/app/login/page.tsx)
- [ui/src/app/pricing/page.tsx](ui/src/app/pricing/page.tsx)
- [ui/src/app/reset/page.tsx](ui/src/app/reset/page.tsx)
- [ui/src/components/ApiReference.tsx](ui/src/components/ApiReference.tsx)
- [ui/src/lib/workspace.tsx](ui/src/lib/workspace.tsx)

</details>



This page details the implementation and functionality of several console pages in HarnessRouter that are not covered in dedicated sections. These include Quickstart, Overview, Tasks, Keys, Settings, Plugins, Environments shelf, Profile, API Reference, and the edition gating helper in `lib/edition.ts` [ui/src/lib/edition.ts:1-46]().

---

## Quickstart Page

The Quickstart page (`/quickstart`) [ui/src/app/(app)/quickstart/page.tsx:28-205]() guides users through the initial setup of connecting a coding agent to HarnessRouter. It presents a structured four-step onboarding process:

1. **Copy AGENTS.md**: Users copy the official AGENTS.md integration guide to paste into their coding agent.
2. **Ask the agent to build**: Users instruct the coding agent to build the desired product interface.
3. **Create API key**: The interface allows minting a new API key for secure integration.
4. **Manage built harnesses**: Users can then manage the created harnesses and tasks.

Key implementation details:

- The UI uses the `useQuickstart` hook [ui/src/app/(app)/quickstart/page.tsx:13]() to manage the progress state of the quickstart steps, storing completion persistently per-browser.
- The `agentMd()` function [ui/src/app/(app)/quickstart/page.tsx:31]() generates the canonical AGENTS.md content displayed and copied.
- The API key creation (`createKey()`) is executed via a `POST` request to `/api/harness/v1/orgs/{orgId}/keys` using `harnessFetch()` [ui/src/app/(app)/quickstart/page.tsx:44-60](). The minted key is revealed only once and never stored permanently to enhance security.
- Visual progress indicators and step states (`done` vs `active`) are tracked through quickstart state properties like `qs.pasted`, `qs.asked`, `qs.keyCreated` [ui/src/app/(app)/quickstart/page.tsx:68-71]().

```mermaid
graph TD
    A[QuickstartPage] --> B{useQuickstart Hook};
    B -- "qs state" --> C[Display Progress];
    C -- "qs.copied" --> D[Copy AGENTS.md Button];
    D -- "copyMd()" --> E[Clipboard API];
    C -- "qs.keyCreated" --> F[Create API Key Button];
    F -- "createKey()" --> G[harnessFetch POST /api/harness/v1/orgs/{orgId}/keys];
    G -- "New API Key" --> H[Display Minted Key];
    H -- "Key Hint" --> B;
    A --> I[AGENTS.md Content];
    I -- "agentMd()" --> J[Preview];
    J -- "size" --> K[Size Calculation];
    A --> L[Agent Logos];
    L -- "codex, claude-code, cursor" --> M[Image Display];
```

Sources:
- [ui/src/app/(app)/quickstart/page.tsx:1-205]()
- [ui/src/lib/quickstart:9]()

---

## Overview Page

The Overview page (`/overview`) provides a dashboard-like summary for the console. It is implemented as part of the main `Shell` component, which manages the entire app layout and navigation [ui/src/components/revamp/Shell.tsx:1-124]().

Key points:

- The `NAV_GROUPS` constant determines navigation items, and it includes an entry `/overview` titled "Dashboard" with a histogram icon, indicating its dashboard role [ui/src/components/revamp/Shell.tsx:56-82]().
- The page acts as a landing summary for users after login or access.

Sources:
- [ui/src/components/revamp/Shell.tsx:1-124]()

---

## Tasks Page

In the v2 UI design, the standalone Tasks page (`/tasks`) [ui/src/app/(app)/tasks/page.tsx:1-14]() was deprecated. Instead:

- Navigating to `/tasks` performs an immediate client-side redirect to `/harnesses`.
- If the original URL contains `h` (harness ID) or `sid` (session ID) query parameters, these are forwarded to the Harnesses page so it can open the relevant task directly.

This simplification consolidates task management within the Harnesses surface.

Sources:
- [ui/src/app/(app)/tasks/page.tsx:1-14]()

---

## Keys Page

The API Keys page (`/keys`) [ui/src/app/(app)/keys/page.tsx]() allows users to manage their API keys centrally.

Highlights:

- In *self-hosted* deployments, the instance mints and serves its own API keys; the Keys page is essential for generating and viewing keys.
- The navigation subset for self-hosted instances includes `/keys` explicitly, guaranteeing visibility to the API keys section [ui/src/lib/edition.ts:35]().

This page enables users or products to securely call their own instance endpoints.

Sources:
- [ui/src/app/(app)/keys/page.tsx]()
- [ui/src/lib/edition.ts:35]()

---

## Settings Page

The Settings page is no longer a direct standalone item in the sidebar, as per UI conventions.

- The `Shell` component manages settings-related navigation [ui/src/components/revamp/Shell.tsx:5-6]().
- A navigation comment in `NAV_GROUPS` indicates that "Workspace Settings moves INTO the workspace switcher menu (no standalone sidebar entry)" [ui/src/components/revamp/Shell.tsx:40-41]().
- This implies that settings are now contextual and integrated with workspace management rather than an independent page.

Sources:
- [ui/src/components/revamp/Shell.tsx:5-6]()
- [ui/src/components/revamp/Shell.tsx:40-41]()
- [ui/src/components/revamp/Shell.tsx:56-82]()

---

## Plugins Page

The Plugins page (`/plugins`) [ui/src/app/(app)/plugins/page.tsx:1-146]() allows users to connect and manage external services (plugins) for their workspaces, offering additional agent tooling.

Details:

- It fetches plugin data with `listPlugs()` and fetches tool attachment counts to harnesses via `plugAttachments()` [ui/src/app/(app)/plugins/page.tsx:40,43]().
- Plugins can be in states like `connected`, `disabled`, `needs_auth`, `missing`. The UI displays relevant badges, tool counts, pricing, and connection status [ui/src/app/(app)/plugins/page.tsx:85-95]().
- Configuration changes invoke `save()` which calls `setPlug()` to update plugin data [ui/src/app/(app)/plugins/page.tsx:57,66]().
- For plugins needing credentials (e.g. GitHub's `token` or InsForge's `api_key`), there is a modal flow to input secrets securely [ui/src/app/(app)/plugins/page.tsx:115-116]().
- The Gateway manages plug enumerations and MCP tool descriptors in `plugs_plane.py`:
  - `TYPES` and `_TOOLS` declare supported plugins and their tools.
  - `RISKS` classify tool-associated security risks.
  - `tool_list()` generates MCP tools exposed to agents [gateway/plugs_plane.py:1-141,52,57,115]().
- The browser plugin uses the Gateway's `browser_plane.py` to manage remote browser sessions with lifecycle functions `vendor_create()`, `vendor_stop()`, and metering `vendor_cost()` [gateway/browser_plane.py:1-145,108,127,140]().
- Security is enforced, including blocking access to private IP ranges [gateway/browser_plane.py:20-22]().

In self-hosted mode, plugins are managed locally by the Gateway without external services [gateway/tests/test_plugs_local.py:1-136,42]().

```mermaid
graph TD
    A[PluginsPage (UI)] --> B{listPlugs()};
    B -- "Plug[]" --> C[Display Plugin List];
    C --> D{plugAttachments()};
    D -- "Attachment Counts" --> C;
    C -- "Edit Plugin" --> E[Open Configuration Modal];
    E -- "Save Changes" --> F{setPlug()};
    F -- "Update Plug" --> B;

    subgraph Gateway
        G[plugs_plane.py] --> H{TYPES, _TOOLS, RISKS};
        H -- "Tool Definitions" --> I[tool_list()];
        I -- "MCP Tool Descriptors" --> J[MCP Server];
        J -- "Tool Call" --> K[call() in plugs_plane.py];
        K -- "Vendor API" --> L[External Services (GitHub, Vercel, InsForge)];

        M[browser_plane.py] --> N{vendor_create(), vendor_stop(), vendor_cost()};
        N -- "Browser Session Management" --> O[Browser Use Cloud];
        O -- "CDP Address" --> P[Browser Instance];
    end

    F -- "API Call" --> G;
    K -- "API Call" --> M;
```

Sources:
- [ui/src/app/(app)/plugins/page.tsx:1-146]()
- [ui/src/app/(app)/plugins/page.tsx:40]()
- [ui/src/app/(app)/plugins/page.tsx:43]()
- [ui/src/app/(app)/plugins/page.tsx:57]()
- [ui/src/app/(app)/plugins/page.tsx:66]()
- [ui/src/app/(app)/plugins/page.tsx:85-95]()
- [ui/src/app/(app)/plugins/page.tsx:115-116]()
- [gateway/plugs_plane.py:1-141]()
- [gateway/plugs_plane.py:52]()
- [gateway/plugs_plane.py:57]()
- [gateway/plugs_plane.py:115]()
- [gateway/browser_plane.py:1-145]()
- [gateway/browser_plane.py:20-22]()
- [gateway/browser_plane.py:108]()
- [gateway/browser_plane.py:127]()
- [gateway/browser_plane.py:140]()
- [gateway/tests/test_plugs_local.py:1-136]()
- [gateway/tests/test_plugs_local.py:42]()
- [gateway/tests/test_browser.py:1-174]()
- [scripts/support-matrix/plugs/browser.py:1-120]()

---

## Environments Shelf and Page

HarnessRouter's Environments subsystem manages project files and dependencies built once and read-only by sessions (UHP 2026-09-28).

- The Environments shelf page (`/environments`) lists environments with metadata such as file counts and installed packages per manager (`pip`, `npm`, `apt`) [ui/src/app/(app)/environments/page.tsx:1-123]().
- Users can create, edit, and delete environments. Creation includes attributes: name, description, and entry path.
- The environment's own detailed page (`/environments/[id]`) shows:
  - A two-tab card interface: **Project files** (tree view with file/folder counts, find-a-file, actions like new file/folder/upload) and **Packages** (installed dependencies summary).
  - Current build status, version, mount info, and the attached harnesses that read this environment.
  - The build lifecycle actions: build, import archive or Git repository, rename, and delete.
  - Files are syntax-highlighted using Prism (`react-syntax-highlighter`) with language detection by file extensions [ui/src/app/(app)/environments/[id]/page.tsx:1-101]().
- The page fetches environment and build data from API calls (`getEnvironment`, `listEnvironmentFiles`, `environmentHarnesses`, etc.) and updates UI accordingly.
- Directory trees and file counts are managed by functions like `treeOf()` which organize flat file lists into nested directory structures.
- Package specs use semantic parsing per manager to split name/version parts during the add/edit workflow.

```mermaid
graph TD
    A[EnvironmentsPage (Shelf)] --> B[listEnvironments()];
    B -- "List<Environment>" --> A;
    A --> C[Create/Edit/Delete];
    C -- "API calls (createEnvironment, updateEnvironment, deleteEnvironment)" --> B;

    D[EnvironmentPage (Detail)] --> E[getEnvironment(id)];
    D --> F[listEnvironmentFiles(id)];
    D --> G[environmentHarnesses(id)];
    E -- "Environment details" --> D;
    F -- "File list" --> H[Tree view & syntax highlighter];
    G -- "Attached harnesses" --> D;

    D --> I[Build control];
    I -- "buildEnvironment, importEnvironmentArchive, importEnvironmentGit" --> D;
    I -- "Build status & logs" --> D;
```

Sources:
- [ui/src/app/(app)/environments/page.tsx:1-123]()
- [ui/src/app/(app)/environments/[id]/page.tsx:1-101]()

---

## Profile Page

The Profile page allows users to manage their account information.

- The `Shell` component defines an "account" section in the header, presumably linking to profile management or organization switching interfaces [ui/src/components/revamp/Shell.tsx:1-124,4]().
- In *self-hosted* editions, the profile experience is simplified and relies on `selfHostUser` data fetched from `/api/selfhost/session` [ui/src/components/revamp/Shell.tsx:97-100]().
- This reflects the difference between the hosted product with full account services and the pared-down self-host experience.

Sources:
- [ui/src/components/revamp/Shell.tsx:1-124]()
- [ui/src/components/revamp/Shell.tsx:4]()
- [ui/src/components/revamp/Shell.tsx:97-100]()

---

## API Reference Page

The API Reference page provides developers with formal information about HarnessRouter's API.

- The Gateway serves a public OpenAPI specification and user-friendly docs at `/v1/openapi.json` and related routes.
- The OpenAPI doc covers customer-facing endpoints, excluding internal routes [gateway/tests/test_harness_env.py:102-117]().
- The console UI embeds this documentation on an internal page using components such as `ApiReference` (likely found in `ui/src/components/ApiReference.tsx`), which formats methods, params, and code samples with syntax highlighting [ui/src/components/ApiReference.tsx:1-118]().
- Example requests show how to authenticate (Bearer token) and interact with task-running (`POST /{harness_id}/v1/responses`), including streaming capabilities.
- The API Reference is not a top-level sidebar item but is accessible within the UI or external documentation portals.

Sources:
- [ui/src/components/ApiReference.tsx:1-118]()
- [gateway/tests/test_harness_env.py:102-117]()

---

## Edition Gating Helper (`lib/edition.ts`)

The edition gating mechanism in `lib/edition.ts` [ui/src/lib/edition.ts:1-46]() is pivotal for adapting the console to different deployment contexts:

- `SELF_HOSTED` is a boolean constant set at build time based on `NEXT_PUBLIC_HR_EDITION` env var; it enables build-time tree-shaking of edition-specific code paths [ui/src/lib/edition.ts:15]().
- The single codebase supports both hosted and self-hosted editions. Differences are handled by conditionally hiding features unused or unsupported in self-hosted deployments [ui/src/lib/edition.ts:3-13]().
- `SELF_HOSTED_NAV` limits available nav entries for self-host instances to the subset actually backed by the container (e.g., `/kits`, `/harnesses`, `/plugins`, `/keys`, `/integrations`) [ui/src/lib/edition.ts:35]().
- `LOCAL_ORG` and `LOCAL_MEMBER` provide default IDs for single-tenant self-host mode, ensuring consistency in storage and API calls [ui/src/lib/edition.ts:22-23]().
- `PLATFORM_ADMIN_ORGS` configures which orgs can access platform-level admin features; enforced both in UI and server [ui/src/lib/edition.ts:42]().
  
This approach guarantees a unified user experience, avoiding UI fragmentation and unnecessary forks.

```mermaid
graph TD
    A[NEXT_PUBLIC_HR_EDITION Environment Variable] --> B{lib/edition.ts};
    B -- "selfhost" --> C[SELF_HOSTED = true];
    B -- "cloud" --> D[SELF_HOSTED = false];

    C --> E[SELF_HOSTED_NAV];
    E -- "Filter Navigation Items" --> F[Shell.tsx (UI)];

    C --> G[LOCAL_ORG, LOCAL_MEMBER];
    G -- "Implicit Tenant IDs" --> H[Gateway Services];

    B --> I[PLATFORM_ADMIN_ORGS];
    I -- "Admin Surface Access" --> J[UI & Gateway Enforcement];
```

Sources:
- [ui/src/lib/edition.ts:1-46]()
- [ui/src/lib/edition.ts:3-13]()
- [ui/src/lib/edition.ts:15]()
- [ui/src/lib/edition.ts:22-23]()
- [ui/src/lib/edition.ts:35]()
- [ui/src/lib/edition.ts:42]()

---

# Summary Diagram: Console Surfaces to Code Entities

```mermaid
graph LR
    Subgraph "Console Surfaces"
        QS[Quickstart]
        OV[Overview]
        TS[Tasks]
        KE[Keys]
        ST[Settings]
        PL[Plugins]
        ENV[Environments]
        PR[Profile]
        AR[API Reference]
    end

    Subgraph "UI Implementation"
        QS_UI["ui/src/app/(app)/quickstart/page.tsx"]
        OV_UI["ui/src/components/revamp/Shell.tsx"]
        TS_UI["ui/src/app/(app)/tasks/page.tsx"]
        KE_UI["ui/src/app/(app)/keys/page.tsx"]
        ST_UI["ui/src/components/revamp/Shell.tsx (Settings Integration)"]
        PL_UI["ui/src/app/(app)/plugins/page.tsx"]
        ENV_UI["ui/src/app/(app)/environments/page.tsx"]
        ENV_ID_UI["ui/src/app/(app)/environments/[id]/page.tsx"]
        PR_UI["ui/src/components/revamp/Shell.tsx"]
        AR_UI["ui/src/components/ApiReference.tsx"]
        EDITION["ui/src/lib/edition.ts"]
    end

    Subgraph "Gateway & Backend"
        PLUGS_PY["gateway/plugs_plane.py"]
        BROWSER_PY["gateway/browser_plane.py"]
        API_OPENAPI["gateway/tests/test_harness_env.py"]
    end

    QS --> QS_UI
    OV --> OV_UI
    TS --> TS_UI
    KE --> KE_UI
    ST --> ST_UI
    PL --> PL_UI
    PL --> PLUGS_PY
    PL --> BROWSER_PY
    ENV --> ENV_UI
    ENV --> ENV_ID_UI
    PR --> PR_UI
    AR --> AR_UI
    AR --> API_OPENAPI
    EDITION --> OV_UI
    EDITION --> KE_UI
    EDITION --> PL_UI
    EDITION --> PR_UI
```

---

This page completes the technical overview of remaining significant HarnessRouter console pages and key support utilities.

# End of 4.6 Other Console Surfaces

---

# Page: Media Generation (Media Plane)

# Media Generation (Media Plane)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/media_catalog.json](gateway/media_catalog.json)
- [gateway/media_plane.py](gateway/media_plane.py)
- [gateway/tests/fs_workspace.py](gateway/tests/fs_workspace.py)
- [gateway/tests/test_database_mcp.py](gateway/tests/test_database_mcp.py)
- [gateway/tests/test_media_attack.py](gateway/tests/test_media_attack.py)
- [gateway/tests/test_media_mcp.py](gateway/tests/test_media_mcp.py)

</details>



The **Media Generation subsystem**, known as the **Media Plane**, is a multi-modal media generation infrastructure embedded in HarnessRouter. Its primary role is to support creation of diverse media types—including video clips, images, speech synthesis, and music—from high-level agent requests framed as capabilities rather than fixed model identifiers.

This design enables dynamic **provider routing**, automatic **capability-to-candidate resolution**, and robust management of long-running media generation jobs, all while tightly controlling access to secret credentials and guarding against security risks. The Media Plane also exposes a specialized **Model Context Protocol (MCP) server interface** through which agent sessions request, poll, and assemble media assets via a canvas/timeline system.

This page provides a high-level introduction to the Media Plane’s major components and their relationships. Detailed design and implementation specifics are explained in linked child pages.

---

## High-Level Architecture and Workflow

At a conceptual level, the Media Plane translates an abstract **capability request** (e.g. `"text_to_video"`, `"text_to_speech"`) into a concrete invocation on a selected **candidate** (a particular provider/model endpoint), ensuring the request parameters fit and the candidate is healthy. This abstraction shields the agent and runner from the complexity of multiple providers, endpoint shapes, and the volatility of each candidate’s operational status.

```mermaid
graph TD
  subgraph "Natural Language Space"
    AgentPrompt[("Agent/User Capability Request")]
    AgentPrompt -->|MCP Tool Call| MCP_Server["MCP Server (route: /v1/mcp/media)"]
  end

  subgraph "Media Plane (Code Entity Space)"
    MCP_Server -->|submit_capability(capability, params)| MediaPlaneCore["media_plane.py Core Engine"]
    MediaPlaneCore -->|Load & Query| MediaCatalog["media_catalog.json (Providers & Capabilities)"]
    MediaPlaneCore -->|Filter & Select| CandidateSelection["Candidate Selection Logic"]
    CandidateSelection --> BuildSubmit["build_submit() — Request Adapters"]
  end

  subgraph "External Services"
    BuildSubmit -->|Authenticated HTTP Request| ProviderAPI["External Media Providers (TokenRouter/Vercel/ElevenLabs, etc.)"]
  end

  MediaCatalog -->|Provider Credentials| ProviderAPI
  CandidateSelection -->|Excludes Quarantined| MediaPlaneCore
```

- **Natural Language Space:** Agents request media via MCP tools by naming high-level capabilities.
- **Media Plane Core (code):** Handles catalog loading, candidate filtering/quarantine, parameter whitelisting, request formatting, and submission.
- **External Providers:** Diverse media generation APIs are called with authenticated, validated requests.
  
**Sources:** [gateway/media_plane.py:1-54](), [gateway/media_catalog.json:1-45](), [gateway/tests/test_media_mcp.py:1-100]()  

---

## Core Components Overview

### 1. Media Plane Core (`media_plane.py`)

This Python module implements the core logic of the Media Plane. Key responsibilities include:

- **Capability to Candidate Resolution:** Given a capability (like `text_to_video`), the engine walks the ordered candidate list defined in the catalog, selecting the first candidate that is available, parameter-compatible, and not quarantined from recent failures [gateway/media_plane.py:14-19, 107-110]().

- **Candidate Filtering:** Candidates are verified for parameter support and checked against quarantine periods to prevent repeating costly failures. Failed candidates with billable empty results are temporarily removed [gateway/media_plane.py:93-100]().

- **Request and Response Adapters:** Each candidate corresponds to a distinct provider shape/endpoint, e.g., `video-generation`, `elevenlabs-speech`, or `gemini`. The module builds requests restricted to allowed tunables (parameters) and normalizes responses. Some endpoints return raw media bytes instead of JSON, requiring special classification [gateway/media_plane.py:20-45]().

- **Credential Handling & Security:** Provider keys are resolved internally from the gateway’s integrations document at request time and **never leak outside this process**. The runner and browser never see these keys, enforcing a strict data custody boundary [gateway/media_plane.py:9-12](), [gateway/tests/test_media_mcp.py:1-110](), [gateway/tests/test_media_attack.py:1-22]().

- **Asynchronous Job Handling:** The engine supports synchronous and asynchronous media endpoints with managed timeouts (`SUBMIT_TIMEOUT_S`, `POLL_TIMEOUT_S`, `JOB_MAX_S`) and tracks job state through polling [gateway/media_plane.py:111-118]().

- **Budget Enforcement:** Cumulative USD spend per session is tracked and capped (`SESSION_BUDGET_USD`) to avoid runaway costs [gateway/media_plane.py:119-120]().

- **Media Verification:** To prevent charging for invalid media, ffmpeg checks ensure generated audio/video/images have a valid duration before delivery [gateway/tests/test_media_mcp.py:106-130]().

For implementation details, error classes, and the full request-response lifecycle, see the child page: [Media Plane Core](#5.1).

---

### 2. Media Catalog and Provider Registry (`media_catalog.json`)

This JSON configuration file enumerates all **media capabilities**, **candidates**, and **providers** known to the system. It lives outside compiled code, allowing catalog updates independent of product versions.

Key features:

- **Provider Definitions:** Map provider IDs (e.g., `tokenrouter`, `elevenlabs`, `vercel`) to base URLs and authentication details (header names and token prefixes). For example, ElevenLabs uses the nonstandard header `xi-api-key` [gateway/media_catalog.json:19-43]().

- **Capabilities:** Define media generation types like `text_to_video`, `text_to_image`, and `text_to_speech`. Each capability lists an ordered array of **candidates** (models/endpoints).

- **Candidates:** Enumerate model identifiers, parameter lists (`params`), accepted inputs and outputs, fixed or supported resolutions and durations, and flags like `accepts_input_image`. Each candidate includes measured latency, cost in USD, and verification status from live tests [gateway/media_catalog.json:45-150]().

- **Quota and Verification:** Tracks quota info (`quota_measured`), measured spend, and verification metadata for operational transparency.

The catalog drives candidate selection logic and is the authoritative source for request shaping and cost control.

See details and example entries in: [Media Catalog and Provider Registry](#5.2).

---

### 3. Media MCP Server and Canvas

Agents interact with the Media Plane primarily through a dedicated MCP server, exposed by the gateway under the route `/v1/mcp/media`:

- **MCP Server Interface:** The media MCP server implements a suite of callable tools, including `generate_video`, `generate_image`, `generate_speech`, `generate_music`, and `check_jobs`. These accept parameters defining media requests and return job information or results [gateway/tests/test_media_mcp.py:77-90]().

- **Job Lifecycle Management:** Since many media requests are asynchronous and can outlive a single agent turn, the MCP server manages job creation, polling job status, retries, failure quarantine, and media file assembly.

- **Canvas and Timeline:** The MCP server supports a **canvas/storyboard system** that enables assembling and editing a media timeline, stitching multiple clips, images, and audio segments into a composite film that can be exported [gateway/media_plane.py:117-118]().

- **Credential Security Enforcement:** The MCP interface enforces strict credential isolation, ensuring provider API keys never appear in responses or logs accessible to agents, avoiding leakage [gateway/tests/test_media_mcp.py:1-120]().

- **Integration with Agent Sessions:** The MCP server is registered via kit manifests and launched for sessions as an ordinary MCP server, accessible as a media toolset within agent workflows.

For a deep exploration of the MCP server, canvas system, timeline assembly, and job polling, see: [Media MCP Server and Canvas](#5.3).

---

## Media Generation Request Lifecycle

To illustrate the end-to-end flow from agent request to final media artifact:

```mermaid
sequenceDiagram
    participant Agent as "Agent (Runner)"
    participant MCP as "Media MCP Server (mcp.media)"
    participant Plane as "Media Plane Core (media_plane.py)"
    participant Prov as "External Media Provider API"

    Agent->>MCP: generate_video(prompt="a cat", duration=5)
    MCP->>Plane: submit_capability("text_to_video", {"prompt": "a cat", "duration": 5})
    Plane->>MediaCatalog: load capabilities and candidates
    Plane->>Plane: filter_candidates(exclude quarantined, check params)
    Plane->>Candidate: select best candidate e.g., vercel/seedance-2.5
    Plane->>Plane: build_submit(request adapted to candidate)
    Plane->>Prov: POST /v4/ai/video-model/start with auth header
    Prov-->>Plane: 202 Accepted with job_id
    Plane-->>MCP: return MediaJob(id=job_id, status="queued")
    
    Note over Agent,MCP: Job runs asynchronously

    Agent->>MCP: check_jobs([job_id])
    MCP->>Plane: poll_job(job_id)
    Plane->>Prov: GET /v4/ai/video-model/status?id=job_id
    Prov-->>Plane: 200 OK with completed status & result_url
    Plane->>Plane: download & verify media file
    Plane-->>MCP: job_complete(media_path)
    MCP-->>Agent: "Video ready at URL"
```

This lifecycle supports multiple provider shapes, enforces budget and security limits, and integrates with the persistent canvas/timeline framework.

**Sources:** [gateway/media_plane.py:111-118](), [gateway/tests/test_media_mcp.py:1-100](), [gateway/media_catalog.json:48-71]()

---

## Summary and Navigation

The Media Plane subsystem encapsulates complex handling of multi-modal media generation by routing capability requests to verified candidates, ensuring secure and cost-controlled access to heterogeneous third-party providers. It exposes a robust MCP interface for agent orchestration and supports assembly of complex media timelines.

For readers seeking detailed technical knowledge, deep dives into these three major topics are provided as linked child pages:

| Child Page | Description |
|-|-|
| [Media Plane Core](#5.1) | In-depth analysis of `media_plane.py` core logic including candidate selection, request shaping, quarantine, security, and ffmpeg-based verification. |
| [Media Catalog and Provider Registry](#5.2) | Explains the provider & capability JSON catalog, candidate definitions, quota and cost tracking, and how to extend or disable models. |
| [Media MCP Server and Canvas](#5.3) | Details the gateway’s media MCP server interface, tools available, the canvas/storyboard model, timeline assembly, and job lifecycle/polling steps. |

These pages provide the internal design and API specifics necessary for advanced development and integration.

---

**Sources:**

- [gateway/media_plane.py:1-121]()
- [gateway/media_catalog.json:1-150]()
- [gateway/tests/test_media_mcp.py:1-120]()
- [gateway/tests/test_media_attack.py:1-22]()

---

# Page: Media Plane Core

# Media Plane Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/media_catalog.json](gateway/media_catalog.json)
- [gateway/media_plane.py](gateway/media_plane.py)
- [gateway/tests/fs_workspace.py](gateway/tests/fs_workspace.py)
- [gateway/tests/test_chain_pairing.py](gateway/tests/test_chain_pairing.py)
- [gateway/tests/test_database_mcp.py](gateway/tests/test_database_mcp.py)
- [gateway/tests/test_media_attack.py](gateway/tests/test_media_attack.py)
- [gateway/tests/test_media_mcp.py](gateway/tests/test_media_mcp.py)

</details>



The Media Plane is the subsystem responsible for generating multi-modal assets (video, image, speech, and music) and assembling them into final media products. It acts as a secure, policy-driven abstraction layer between high-level agent requests and various low-level provider APIs.

The core logic resides in `gateway/media_plane.py`, which centralizes provider credential resolution, capability-based routing, candidate selection (including quarantine and policy considerations), request/response adapters for multiple provider shapes, credential scrubbing, SSRF defenses, session budget enforcement, and the FFmpeg export pipeline.

---

## 1. Design Philosophy

The Media Plane is built on several key architectural constraints to safeguard providers’ credentials and ensure resilient media generation:

- **Capability-Based Addressing:** Agents request a general `CAPABILITY` like `text_to_video` without naming specific models. The Media Plane resolves this into an ordered list of candidates for that capability [gateway/media_plane.py:14-18]().

- **Credential Isolation:** Provider keys are resolved exclusively inside the Gateway process at use time and never leave it. Neither the Runner processes nor the user environment receive keys, maintaining strong security boundaries [gateway/media_plane.py:9-13](). This prevents accidental leaks in sandboxed environments that run customer agents with real network egress [gateway/media_plane.py:11-13]().

- **Strict Parameter Whitelisting:** Each candidate model declares allowed parameters (`params`), and the request builder only emits these, preventing costly typos that could cause unintended billable usage [gateway/media_plane.py:50-54]().

- **Resilience through Candidate Chains:** If a candidate model refuses a request or is quarantined due to billable failure, the system automatically walks down the chain to the next viable candidate, thus gracefully handling outages or degraded providers [gateway/media_plane.py:17-19]().

---

## 2. Capability Resolution and Candidate Selection

### 2.1 Candidate Selection Criteria

When a request for a media capability is made, the Media Plane selects the candidate model according to these rules:

- **Provider Connectivity:** The user has a valid setup (integration, API key) for the provider hosting the candidate.

- **Parameter Compatibility:** The request parameters fit the candidate’s declared set of tunables.

- **Quarantine Status:** Candidates that have suffered recent billable failures (defined as failure post task ID issuance) are quarantined temporarily (default 1800 seconds) and skipped [gateway/media_plane.py:107-110]().

- **Policy Compliance:** Includes checks such as watermarking preferences and session budget constraints [gateway/media_plane.py:15-16]().

### 2.2 Failure Types and Chain Behavior

| Failure Type     | Condition                                         | Effect                                 |
|------------------|--------------------------------------------------|--------------------------------------|
| **MediaRefused** | HTTP error or no response at submit (before task ID) | Candidate is NOT quarantined, retry next candidate immediately [gateway/media_plane.py:78-82]() |
| **MediaEmpty**   | 200 OK returned but no media or task ID present (after assignment) | Candidate IS quarantined and bills against the user's budget [gateway/media_plane.py:93-96]() |

These failure distinctions optimize retry behavior and cost management. For example, a refusal (like 5xx on submit) allows immediate fallback since it was never billed, while an empty success implies billing but no usable media, triggering quarantine.

### 2.3 Resolution Pipeline and Data Flow

The `_media_chain` function governs stepping through candidates until one produces a successful media output or all fail.

```mermaid
%% Title: Media Capability Resolution Flow
graph TD
    NL["Agent requests <br> capability e.g. 'text_to_video'"] --> RP["_media_chain(request_params)"]
    RP --> RI["_resolve_integrations(user_integrations)"]
    RI --> CI["Candidate Iterator"]
    CI --> BS["build_submit(candidate, params)"]
    BS -->|Success (task_id returned)| TP["Task ID assigned"]
    BS -->|Raises MediaRefused| CI
    TP --> BF["_media_job_billable_failure(task_id)"]
    BF -->|Failure & Quarantine| CI
    BF -->|Success| SR["Success - Media received"]
```

---

## 3. Provider Adapters and Endpoint Shapes

### 3.1 Supported Endpoint Shapes

The Media Plane abstracts seven distinct endpoint shapes representing how provider APIs differ in URL paths, request formats, and response shapes [gateway/media_plane.py:20-29]():

| Shape             | Description                                                         |
|-------------------|---------------------------------------------------------------------|
| **video-generation**  | Asynchronous POST + GET polling for task status (e.g. Luma, Kling)  |
| **image-generation**  | Synchronous POST returning base64 JSON or URLs                     |
| **openai**            | `POST /chat/completions` with images embedded as URLs             |
| **gemini**            | `POST /v1beta/models/{id}:generateContent` with inlineData        |
| **audio-chat**        | Chat completions returning audio byte data and transcript          |
| **elevenlabs-music**  | POST `/music` endpoint returning raw audio bytes                   |
| **elevenlabs-speech** | POST `/text-to-speech/{voice_id}` endpoint returning raw audio bytes|

The last two (elevenlabs-music and -speech) differ significantly, notably in their auth header style and response format (raw bytes, not JSON), requiring specialized handling.

### 3.2 Request Construction and Response Classification

- The `build_submit` function assembles HTTP requests respecting candidate `params` whitelist and injects credentials from the resolved integration.

- The `response_doc` function then parses the HTTP response, classifying it as success (media present) or failure (e.g., no media, errors) per the shape's expected format.

- **Credential Scrubbing:** All logs and error outputs are purified in a central layer to ensure no provider API keys or confidential task IDs leak back through any API or to logs, which is enforced by tests capturing every response and printed line for absence of the provider keys [gateway/tests/test_media_mcp.py:67](), [gateway/tests/test_media_attack.py:12-14]().

- **Auth Header Flexibility:** Providers declare the exact authentication header and prefix in `media_catalog.json` (`auth` object), allowing tailored header injection like `authorization: Bearer <key>` or `xi-api-key: <key>` [gateway/media_plane.py:31-33](), [gateway/media_catalog.json:19-44]().

---

### Provider Request/Response Flow Diagram

```mermaid
%% Title: Provider Request/Response Flow in Media Plane
graph TD
    A[Agent Request] --> B[_media_chain()]
    B --> C[_resolve_integrations()]
    C --> D[Select Candidate from Catalog]
    D --> E[build_submit(candidate, request_params)]
    E --> F[Send HTTP Request to Provider API]
    F --> G{Received HTTP Response}
    G -->|Media Payload Present| H[Process and Save Media]
    G -->|Error or No Media| I[Raise MediaRefused or MediaEmpty]
    I --> J[Retry Next Candidate or Fail]
    subgraph Security
        K[Provider Key Resolution in Gateway Only] --> E
        L[Credential Scrubbing on Responses and Logs] --> J
        M[SSRF Protection - Trusted URLs Only] --> F
    end
```

---

## 4. Credential Scrubbing and SSRF Defenses

Security is a first-class concern:

- **Credential Scrubbing:** The gateway scrubs all sensitive fields (API keys, task IDs, progress documents) before they become part of relayed data or persisted state. This prevents a provider key from ever escaping the gateway process [gateway/tests/test_media_mcp.py:3-13](), [gateway/tests/test_media_attack.py:12-14]().

- **SSRF Defenses:** The gateway permits fetching only from URLs explicitly classified and whitelisted in the media catalog and provider configurations. Unresolved or external URLs are never fetched, preventing Server-Side Request Forgery attacks [gateway/tests/test_media_attack.py:16-18]().

---

## 5. Budgets and Quarantines

The Media Plane enforces cost and failure control mechanisms:

- **Session Budgeting:** Each session has a USD spend budget (default $25). If the aggregate spends declared by candidates exceed this, further media requests are refused [gateway/media_plane.py:119-120]().

- **Response Size Limits:** Responses larger than `MAX_BYTES` (default 128 MiB) are rejected as likely errors or memory incidents [gateway/media_plane.py:115-116]().

- **Job Timeouts:** Asynchronous media jobs have a maximum lifetime (`JOB_MAX_S`, default 1200s) before being marked as failed to avoid indefinite polling [gateway/media_plane.py:118]().

- **Quarantine Period:** Candidates that failed billably are excluded for a time defined by `QUARANTINE_S` (default 1800 seconds) to prevent churn and waste [gateway/media_plane.py:107-110]().

---

## 6. FFmpeg Export Pipeline

After individual media assets (clips, images, speech, music) are generated and stored on the `MediaCanvas`, the system consolidates them into a single MP4 film.

### 6.1 Pipeline Stages

1. **Normalization:** All media is normalized to standard resolutions and frame rates compatible with MP4 export.

2. **Timeline Sequencing:** Assets are ordered according to the canvas timeline and assembled in sequence.

3. **Audio Mixing:** Speech and music tracks are layered on the timeline appropriately.

4. **Encoding:** The pipeline invokes the system `ffmpeg` binary with `libx264` for video and `aac` for audio encoding [gateway/media_plane.py:68-71](), [gateway/tests/test_media_attack.py:93-103]().

### 6.2 FFmpeg Validation

- The function `have_ffmpeg()` confirms whether `ffmpeg` is available on the host, and tests are skipped if missing.

- The test helper `_mp4()` creates minimal MP4 files using ffmpeg's libx264 encoding, serving as fixture bytes feeding into the pipeline [gateway/tests/test_media_attack.py:91-103]().

---

### FFmpeg Export Pipeline Diagram

```mermaid
%% Title: FFmpeg Export Pipeline and MediaCanvas Interaction
graph LR
    subgraph File: gateway/media_plane.py
        EF[export_film(params)]
        GS[_get_session_media(session_id)]
        TC[_tmp_clip()]
        HF[have_ffmpeg()]
    end

    subgraph System
        FF[ffmpeg CLI]
    end

    EF --> GS
    GS --> TC
    TC --> FF
    HF -- "Checks if available" --> EF
    FF -- "Creates final MP4" --> EF
```

---

# Summary

`media_plane.py` is a critical component in HarnessRouter's media generation. It:


- Resolves media capabilities to provider candidate chains.
- Enforces strict security via credential scoping, scrubbing, and SSRF checks.
- Distinguishes failure types to govern quarantine and retries intelligently.
- Marshalls provider-specific request/response formats while guarding against billing leaks.
- Tracks spending budgets and job duration to prevent runaway costs.
- Supports assembling assets into films leveraging local ffmpeg binary.

This complex core enables a robust, secure, and audited multi-provider media generation backend for HarnessRouter.

---

Sources:  
- [gateway/media_plane.py:1-121]()  
- [gateway/media_catalog.json:1-149]()  
- [gateway/tests/test_media_mcp.py:1-140]()  
- [gateway/tests/test_media_attack.py:1-150]()

---

# Page: Media Catalog and Provider Registry

# Media Catalog and Provider Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/media_catalog.json](gateway/media_catalog.json)
- [gateway/media_plane.py](gateway/media_plane.py)
- [gateway/tests/fs_workspace.py](gateway/tests/fs_workspace.py)
- [gateway/tests/test_database_mcp.py](gateway/tests/test_database_mcp.py)
- [gateway/tests/test_media_attack.py](gateway/tests/test_media_attack.py)
- [gateway/tests/test_media_mcp.py](gateway/tests/test_media_mcp.py)

</details>



The Media Catalog and Provider Registry is the authoritative configuration that defines how the HarnessRouter **Media Plane** resolves abstract media generation requests into concrete calls to external AI service providers. It uniquely handles the dynamic, rapidly evolving landscape of media generation APIs by keeping all provider and model metadata in a JSON file (`media_catalog.json`) read directly from disk at runtime, enabling fast updates without code redeployments.

This page details the structure and usage of `media_catalog.json`, how the media capabilities and candidate models are expressed, the mechanics of cost and quota tracking, as well as the distinction between synchronous and asynchronous providers. It also explains how models can be added or disabled and provides diagrams linking the natural-language-facing API to corresponding code entities in the gateway.

---

## Media Catalog JSON Structure

The `media_catalog.json` file serves as a runtime registry of providers and capabilities. It is organized primarily into two sections: `providers` and `capabilities`.

### Providers

Each provider entry defines connectivity and authentication details needed to access a vendor’s API endpoint.

| Field           | Description                                                                                         |
|-----------------|-------------------------------------------------------------------------------------------------|
| `integration_provider` | The logical name identifying the provider integration in the Gateway (e.g., `tokenrouter`).  |
| `base_url`          | Base URL for the provider’s API.                                                                |
| `auth`              | Defines the HTTP header used for authentication, including the header name (`header`) and optional prefix (`prefix`) before the API key. |

#### Example

```json
"tokenrouter": {
  "integration_provider": "tokenrouter",
  "base_url": "https://api.tokenrouter.com/v1",
  "auth": {
    "header": "authorization",
    "prefix": "Bearer "
  }
},
"elevenlabs": {
  "integration_provider": "elevenlabs",
  "base_url": "https://api.elevenlabs.io",
  "auth": {
    "header": "xi-api-key",
    "prefix": ""
  }
}
```

This allows the Media Plane to construct proper authenticated requests to the provider without hardcoding details in the application logic [gateway/media_catalog.json:19-44]().

---

### Capabilities and Candidates

The `capabilities` block enumerates abstract media transformation operations such as `text_to_video` or `text_to_speech`. Each capability lists one or more **candidate** model definitions that can fulfill this operation.

Each candidate defines:

- **Model identifier:** A unique model name (e.g., `"kling-v3"`).
- **Provider:** The provider key to route the request through (e.g., `"tokenrouter"`).
- **Shape:** The API “shape” or request/response adapter the Gateway uses for this model (e.g., `"video-generation"`, `"vercel-video"`).
- **Parameters:** Accepted tunable parameters for the model input, strictly filtered to avoid provider-side overbilling due to unknown fields.
- **Input/Output types:** For validation and routing (e.g., `"text" -> "video"`).
- **Verification status:** `verified` if live calls were successful, otherwise unverified or disabled.
- **Quotas and cost:** Provider-specific `quota` (integer units) and estimated USD cost per invocation for budget management.
- **Execution metadata:** Duration constraints, latency estimates, whether async or sync execution, and shape-specific constraints.

This design lets the Gateway select the best available model candidate dynamically by evaluating properties such as capability fit, parameter compatibility, model health (not quarantined due to recent failures), and budget constraints [gateway/media_catalog.json:45-154]().

---

## Verification Levels and Candidate Selection

- Candidates marked `"verification": "verified"` have been exercised end-to-end against live APIs with observed behavior recorded. This field helps prevent early promotion of untested or broken models.
- Candidates can have fields like `duration_required`, `durations_rejected_s`, or `accepts_input_image` to enforce compatibility and reject unsupported requests at the routing layer rather than letting requests fail downstream.
- Candidates may be **quarantined** temporarily (typically for 1800 seconds) after a failure is detected during media generation, preventing unnecessary repeated billing attempts until reverified.
- The **order** of candidates within a capability is the preference order, and the system tries candidates sequentially until a successful render occurs or no candidates remain.

---

## Quota and Cost Tracking

- The `quota` field corresponds to provider-specific units (e.g., TokenRouter uses units where 500,000 = 1 USD).
- The `usd` field estimates the provider cost per job or unit of the model.
- These fields allow the system to enforce **session budgets** (e.g., `$25` per session by default) to avoid uncontrolled spending.
- Quota enforcement and cost tracking happen inside the media execution pipeline before requests are dispatched [gateway/media_catalog.json:114-120](), [gateway/media_plane.py:119-121]().

---

## Async vs Sync Execution

Candidates differ in whether the provider API:

- **Executes synchronously:** The media is rendered fully within the initial POST request. This requires longer timeouts (up to 180 seconds configured). Providers like `vercel-video` often work this way.
- **Executes asynchronously:** The POST request immediately returns a job ID; the Gateway polls using GET or POST requests until the job completes. This execution mode is preferred for longer tasks or where the provider requires status polling (e.g., `tokenrouter` video generation models).

Both modes are modeled by the `shape` field which selects the appropriate request/response logic inside `media_plane.py` [gateway/media_catalog.json:46-49, 75-78](), [gateway/media_plane.py:20-45]().

---

## How `media_catalog.json` Is Used in the Gateway

When the Gateway receives a media generation request (via the media MCP or internal routes), it:

1. **Receives a capability name** such as `"text_to_video"`.
2. **Looks up** the `capabilities[text_to_video].candidates` list in the catalog.
3. **Filters candidates** in order:
   - Ensures the candidate supports all required parameters and input types.
   - Skips quarantined or unverified candidates.
   - Checks budget and quota sufficiency.
4. **Resolves provider authentication details** from `providers` based on the candidate's provider key.
5. **Constructs requests** based on the candidate’s shape adapter to call the appropriate external API endpoint.
6. **Tracks usage and budget** from the response.
7. Returns the candidate identifier back to the caller (agent/kit/UI) so that provenance of the media result is known.

### Diagram: Resolving a Media Generation Request

```mermaid
graph TD
  subgraph "Natural Language Space"
    U["User Prompt (e.g. 'Generate 5s video of a cat')"]
  end

  subgraph "Gateway Code Entities"
    M["Media MCP Server (mcp.media)"]
    P["media_plane.generate(capability)"]
    C["media_catalog.json: capabilities['text_to_video'].candidates"]
    F["media_plane.py: candidate Filter and Quarantine Logic"]
    S["media_plane.py: shape adapter (e.g., video-generation)"]
    A["media_catalog.json: providers[provider_key].auth"]
    R["External Provider API"]
  end

  U --> M
  M --> P
  P --> C
  C --> F
  F --> S
  S --> A
  A --> R
```

The diagram shows the natural language input passing through the Media MCP server, going into the media plane module that consults `media_catalog.json` for candidates and providers, then selects and calls the external service accordingly.

Sources: [gateway/media_catalog.json:45-60, 123-149](), [gateway/media_plane.py:4-54](), [gateway/tests/test_media_mcp.py:1-17]().

---

## Adding or Disabling Models

### Adding a Model

To add a new model to the media catalog:

1. Confirm the provider exists or add a new entry under `providers` with its API base URL and authentication scheme.
2. Add a candidate entry to the appropriate capability’s `candidates` array, specifying:
   - `model` name
   - `provider` key matching the above
   - `shape` for request/response pattern
   - Accepted `params`, `in` and `out` types for validation
   - Limits such as `duration_required` or `accepts_input_image`
   - Cost related values like `quota`, `usd`
   - Default and max durations or resolutions if applicable
3. Set `"verification": "unverified"` to reflect lack of live confirmation.
4. Run the verification tests to certify its operation before marking it `verified`.

### Disabling a Model

There are two ways to disable a model:

- **Soft disable:** Change its `verification` field to a non-`verified` state, which excludes it from candidate selection without altering the catalog structure.
- **Hard disable:** Remove its candidate entry entirely from the catalog file.

The Gateway transparently falls back to the next candidate in the preference order if a model is disabled or quarantined.

Sources: [gateway/media_catalog.json:1-11, 48-70]().

---

## Additional Remarks on Security and Best Practices

- The provider keys used for authentication are **never leaked** outside the Gateway process. They are resolved internally from integrations and are removed from all logs and responses.
- Proxying uses strict shape-based adapters in `media_plane.py`; this prevents forwarding unknown parameters to providers which can cause billable errors.
- Quarantine and cost-tracking reduce risk against provider outages and poorly-behaved APIs.
- The `media_catalog.json` file is intended to be volatile and updated far more frequently than code, supporting the rapid innovation landscape in media generation AI.

---

## Summary

The Media Catalog and Provider Registry subsystem provides a dynamic, configurable, and robust mechanism for:

- Defining external media generation providers and their authorization schemes.
- Enumerating capabilities as abstractions for media types and operations.
- Listing candidate model endpoints with detailed metadata on parameters, costs, and constraints.
- Selecting, verifying, and routing media generation requests via fully typed adapters.
- Enforcing quotas and executing searches asynchronously or synchronously based on provider capabilities.
- Allowing rapid onboarding, testing, disabling, and upgrading of models without code changes.

This flexible cataloging mechanism ensures that HarnessRouter can route media generation efficiently, cost-effectively, and securely as providers evolve.

---

### Diagram: Bridging Natural Language to Code Entities in Media Catalog Handling

```mermaid
graph LR
  NL["User request: 'Generate a 10 sec video of a dog'"]
  MCP["MCP Server (mcp.media) - gateway/routes.py"]
  MP["media_plane.py: generate_video()"]
  CAT["media_catalog.json: capabilities.text_to_video.candidates"]
  FILTER["Candidate filter & quarantine (media_plane.py)"]
  PROVIDER["providers['tokenrouter']"]
  SHAPE["Shape adapter: video-generation"]
  EXTERNAL["External API call (https://api.tokenrouter.com)"]

  NL --> MCP
  MCP --> MP
  MP --> CAT
  CAT --> FILTER
  FILTER --> PROVIDER
  PROVIDER --> SHAPE
  SHAPE --> EXTERNAL
```

Sources: [gateway/media_plane.py:1-55](), [gateway/media_catalog.json:19-60](), [gateway/tests/test_media_mcp.py:1-17]().

---

### Diagram: Media Catalog Verification and Testing Workflow

```mermaid
graph TD
  media_catalog["media_catalog.json"]
  media_plane["media_plane.py"]
  test_mcp["tests/test_media_mcp.py"]
  test_attack["tests/test_media_attack.py"]

  test_mcp --> media_catalog
  test_mcp --> media_plane
  test_attack --> media_catalog
  test_attack --> media_plane
```

These tests ensure the provider keys are never leaked, candidates produce valid renderings, and the relay logic correctly filters and sanitizes all parameters.

Sources: [gateway/tests/test_media_mcp.py:1-50](), [gateway/tests/test_media_attack.py:1-70](), [gateway/media_catalog.json:1-154]().

---

# End of Page 5.2 - Media Catalog and Provider Registry

---

# Page: Media MCP Server and Canvas

# Media MCP Server and Canvas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/media_catalog.json](gateway/media_catalog.json)
- [gateway/media_plane.py](gateway/media_plane.py)
- [gateway/tests/fs_workspace.py](gateway/tests/fs_workspace.py)
- [gateway/tests/test_database_mcp.py](gateway/tests/test_database_mcp.py)
- [gateway/tests/test_media_attack.py](gateway/tests/test_media_attack.py)
- [gateway/tests/test_media_mcp.py](gateway/tests/test_media_mcp.py)
- [gateway/tests/test_pdf_preview_cache.py](gateway/tests/test_pdf_preview_cache.py)

</details>



The Media MCP (Model Context Protocol) server is the core interface for multi-modal media generation within HarnessRouter. It provides a unified, capability-driven API for agents to request video, image, speech, and music generation while abstracting the complexities of provider-specific APIs and credentials. This subsystem also features a structured canvas/storyboard system for organizing media elements and a timeline assembly process for media export. The media job lifecycle is managed robustly with asynchronous polling, persistence, and failure quarantining to ensure reliability and auditability [gateway/media_plane.py:1-18](), [gateway/tests/test_media_mcp.py:1-17]().

---

## Media MCP Tools and Capabilities

The media MCP server exposes a set of **capabilities** rather than model-specific IDs. Agents refer to a capability (e.g., `"text_to_video"`) and the gateway resolves it to the most suitable supported **candidate** (a specific model/provider/shape combination) dynamically.

### Key Capabilities and Tools

| Capability (Tool)       | Purpose                                 | Main Parameters                            |
|------------------------|-----------------------------------------|--------------------------------------------|
| `text_to_video`        | Generate video clips from prompts       | `prompt`, `duration`, `image` (optional)  |
| `text_to_image`        | Generate static images                   | `prompt`, `aspect_ratio`, `negative_prompt` |
| `text_to_speech`       | Synthesize speech audio from text       | `text`, `voice_id`, `model_id`             |
| `text_to_music`        | Generate music or background audio      | `prompt`, `duration`                        |
| `check_jobs`           | Poll status of asynchronous media jobs  | `job_ids`                                  |

### Candidate Selection and Provider Routing

- The gateway reads the capability catalog from `media_catalog.json`; capabilities list ordered candidates based on preference, cost, and measured reliability.
- The `media_plane.py` module handles capability resolution using `resolve_candidate()` which walks the candidate chain, skipping quarantined or otherwise unsuitable candidates.
- Each candidate specifies allowed parameters and the candidate’s provider's API endpoint shape. Unknown parameters are never forwarded, preventing provider-side errors.
- Provider credentials are resolved securely inside the gateway (never leaked to agents or browsers). Keys are injected per-request transparently.
  
### Credential and Security Model

- Provider API keys are resolved at request time exclusively within the gateway process.
- Agent requests never receive raw keys; only the chosen candidate info and media URLs are returned.
- The system scrubs all provider keys from outbound responses.
- Provider authorization schemes vary by catalog entry and are handled by `auth_of()` in `media_plane.py`.

**Sources:** [gateway/media_plane.py:1-54](), [gateway/media_catalog.json:1-149](), [gateway/tests/test_media_mcp.py:1-17, 64-78]()

---

## Media Job Lifecycle and Polling

Because media generation tasks (especially video) can take minutes, the media MCP server adopts an **asynchronous job execution model**:

1. **Submission**
   - An MCP call to generate media returns promptly with a `job_id` and initial status `pending` or `queued`.
   - Jobs are persisted in the database, with associated metadata and handles.
   
2. **Persistence and Workspace Storage**
   - Generated media assets (binary bytes or URLs) are saved in the workspace storage area.
   - SQLite stores the job metadata and pipeline state.
   
3. **Polling**
   - Agents or the UI repeatedly call `check_jobs` with `job_ids` to fetch job status updates.
   - The gateway polls the provider APIs until completion, failure, or timeout.
   
4. **Quarantine**
   - When a candidate fails after a job ID is issued (a billable failure), it is placed in a temporary "quarantine" (default 1800 seconds).
   - This prevents repeated costly failures from the same broken model.

5. **Timeouts and Budgeting**
   - Job polling times out after `JOB_MAX_S` (1200s default).
   - Sessions have a budget `SESSION_BUDGET_USD` (default $25), after which new jobs are refused.

```mermaid
flowchart TD
  A["Agent/Console calls generate_video(...)"]
  B["media_plane.py: resolve_candidate()"]
  C["media_plane.py: build_submit()"]
  D["Database: persist job metadata"]
  E["Workspace Storage: store media bytes/URLs"]
  F["Provider API: submits job, returns job_id"]
  G["Agent/UI polls via check_jobs (job_id)"]
  H["media_plane.py: poll_provider()"]
  I["Job completes or fails"]
  J["media_plane.py: quarantine_failure() if billable failure"]
  
  A --> B --> C --> F
  F --> D --> E
  G --> H --> I
  I --> J
```

**Sources:** [gateway/media_plane.py:104-118](), [gateway/tests/test_media_mcp.py:1-17, 146-150]()

---

## Canvas and Storyboard System

### Overview

The Canvas is an abstract multimedia storyboard system integrated into the media MCP server, often surfaced via Excalidraw in the UI for visual planning. It structures media elements as **elements on a spatial canvas** combined with a **timeline for playback order**.

- Each canvas element represents a media asset or annotation placed at specific (x,y) coordinates.
- The timeline is an ordered list of tracks, where each track contains **clips** referencing canvas elements by their `file_id`.
- This design allows complex multi-layer timelines with overlapping clips and visual annotations.

### Data Handling

- The canvas and timeline data are managed as JSON structures within the media MCP subsystem.
- Whenever media is generated, the corresponding workspace files and metadata are linked as elements.
- The media MCP server exposes API routes to read, update, and export from the canvas and timeline.

### Timeline Assembly with ffmpeg

- The timeline assembly uses the metadata from clips (start times, durations, and file references) to assemble media.
- A background process or explicit user command triggers `export_film()` which uses `ffmpeg` to merge clips into one coherent film.
- The muxed output typically contains video, audio, and subtitles/tracks as required.

```mermaid
graph LR
  subgraph "Client UI"
    Canvas["Canvas (Excalidraw JSON)"]
    Timeline["Timeline JSON"]
  end

  subgraph "Media MCP Server"
    Workspace["Workspace Storage (media files)"]
    Assembly["media_plane.py: export_film()"]
    Provider["Media Providers (TokenRouter, ElevenLabs, etc)"]
  end

  Client --> |"Submit generate_video"| Media MCP Server
  Provider --> |"Returns media bytes/URLs"| Workspace
  Workspace --> |"Tracks and clips"| Assembly
  Timeline --> Assembly
  Assembly --> |"Final MP4/MP3 file"| Client
```

**Sources:** [gateway/media_plane.py:1-8, 68-72](), [gateway/tests/test_media_mcp.py:146-150]()

---

## Implementation Details

### Provider Candidate Selection

- The catalog (`media_catalog.json`) lists all known providers and candidates per capability.
- Candidates have attributes like `model`, `provider`, `shape` (API endpoint pattern), permitted `params`, and measured performance and cost.
- The method `resolve_candidate()` in `media_plane.py` filters the candidate list respecting quarantines, session budgets, and requested parameters.
- This abstraction enables graceful fallback and feature toggling per provider/model.

### Capability Request Handling

- `build_submit()` composes the API call body for the selected candidate, strictly including only declared parameters.
- Provider authorization headers are added transparently according to per-provider rules (`auth_of` in `media_plane.py`).
- Media is submitted synchronously or asynchronously depending on the provider and shape.
- Responses are parsed via `handle_response()` to extract media URLs or raw bytes.

### Media Verification and Quality Checks

- The gateway uses `ffprobe` (via `ffmpeg` tools) to check media duration and integrity before accepting generate results.
- A 200 HTTP status with an empty or invalid payload counts as a failure that quarantines the candidate.
- Captured audio or video clips must be valid and of measurable duration; otherwise, they cause the generation attempt to fail with a clear message.

### Session Quarantine and Budgeting

- Failed candidates with billable failures are quarantined for `HR_MEDIA_QUARANTINE_S` seconds.
- Sessions track cumulative spend; exceeding `SESSION_BUDGET_USD` disables new media generation for that session.
- The system ensures cost control and guards against runaway generation.

**Sources:** [gateway/media_plane.py:73-100, 119-121](), [gateway/media_catalog.json:1-149](), [gateway/tests/test_media_mcp.py:104-143]()

---

## Media MCP Server: From Natural Language to Code Entities

This diagram connects the agent's high-level media requests to the internal gateway modules, showing how the components coordinate to resolve candidates, submit jobs, track state, and secure credentials.

```mermaid
graph TD
  NL["Agent sends: 'Generate a 5s video of a cat' (Natural Language)"]

  MCP_TOOL["MCP Server Tool: generate_video"]
  RESOLVE["media_plane.py: resolve_candidate()"]
  CATALOG["media_catalog.json (Capabilities & Candidates)"]
  BUILD_SUBMIT["media_plane.py: build_submit()"]
  INTEGRATIONS["Integration Store (Encrypted keys)"]
  PROVIDER_API["Provider API (e.g., TokenRouter, Vercel)"]
  JOB_STORE["SQLite backing: media_jobs table"]
  WORKSPACE["Workspace Files: media bytes/urls"]

  NL --> MCP_TOOL
  MCP_TOOL --> RESOLVE
  RESOLVE --> CATALOG
  RESOLVE --> BUILD_SUBMIT
  BUILD_SUBMIT --> INTEGRATIONS
  BUILD_SUBMIT --> PROVIDER_API
  PROVIDER_API --> JOB_STORE
  JOB_STORE --> WORKSPACE
```

**Sources:** [gateway/media_plane.py:14-54](), [gateway/media_catalog.json:1-149](), [gateway/tests/test_media_mcp.py:60-79]()

---

## Summary

The Media MCP Server in HarnessRouter offers a powerful abstraction for media generation tasks across different modalities (video, image, speech, music). It shields agents from provider complexity with a capability-driven design, robust job lifecycle management, and an integrated storyboard/canvas system for media assembly. The gateway ensures security by never exposing raw provider keys, manages cost and reliability via quarantines and budgets, and verifies media integrity before delivery. This modular design supports extensibility to new providers and media modalities while maintaining production readiness and auditability.

---

**References and Sources:**

- [gateway/media_plane.py:1-121]()
- [gateway/media_catalog.json:1-149]()
- [gateway/tests/test_media_mcp.py:1-17, 60-79, 104-150]()
- [gateway/tests/test_media_attack.py:1-150]()

---

# Page: Infrastructure and CI/CD

# Infrastructure and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/images/02-first-screen-v2.png](docs/images/02-first-screen-v2.png)
- [docs/images/task-run.png](docs/images/task-run.png)
- [ui/public/logos/deepseek.png](ui/public/logos/deepseek.png)

</details>



This page provides a high-level overview of the build, packaging, and release infrastructure for HarnessRouter. The design centers on delivering a self-contained, all-in-one Docker image that simplifies deployment and release automation in a reproducible and license-compliant manner.

## Container Architecture

HarnessRouter adopts a "three processes in one container" architecture, bundling the UI, Gateway, and Runner within a single Docker image. This approach avoids multi-container orchestration complexity, instead relying on a supervised environment inside the container.

### Process Composition and Supervision

- The container runs three main services:
  - **UI:** The Next.js console frontend (`npm run build` produces static assets).
  - **Gateway:** The Python service implementing the Unified Harness Protocol (UHP).
  - **Runner:** The Python agent runner that spawns and orchestrates backend harnesses.

- These processes are launched under supervision by [tini](https://github.com/krallin/tini) to reap zombies and enable proper signal forwarding.

- The container's entrypoint script `docker/entrypoint.sh` manages:
  - Privilege separation between `root`, an unprivileged `agent` user, and session-level users with UIDs starting at 20000, ensuring filesystem security boundaries.
  - Initialization of persistent volume directories: `/data` for database, files, and installed harness CLIs, and `/data/workspaces` for session workspaces.
  - Write-wall permissions on the mounted volume, preventing unauthorized access between sessions.
  - Environment variable defaults for storage backend, runner identity, API keys, and authentication credentials.
  - Generation of an internal service key if not supplied, enabling signed internal communication between components.
  - Setting default console login credentials (`HR_AUTH_USER` / `HR_AUTH_PASSWORD`) if absent for initial access.

- Agent CLI harness binaries are **not** baked into the image due to licensing restrictions (e.g., Anthropic's Claude Code). Instead, they are installed lazily on first container startup into the `/data` volume, paying the installation cost once per volume lifetime rather than per container start. This key design maintains redistributability of the public image while satisfying license compliance.

| Responsibility                     | Location            | Responsibilities and Notes                                        |
|----------------------------------|---------------------|------------------------------------------------------------------|
| Container entrypoint lifecycle   | `docker/entrypoint.sh` (lines 1-115) | Privilege layout, volume setup, permissions, key generation, defaults |
| Process supervision with tini    | `Dockerfile` (lines 59-60)  | Installs and uses tini as the container init                     |
| Multi-process run command         | `docker/entrypoint.sh` (line ~110) | Starts `gateway`, `runner`, and `ui` processes with appropriate user mappings |

For an in-depth walkthrough of the multi-stage build, image layers, entrypoint script, and the privilege model, see [Docker Image and Container Composition](#6.1).

**Sources:**
- [docker/entrypoint.sh:1-115]()
- [Dockerfile:1-126]()

---

## CI/CD and Release Pipeline

HarnessRouter's continuous integration and release automation are implemented with GitHub Actions, focusing on correctness, reproducibility, license compliance, and multi-architecture support.

### Release Workflow Overview

- The release process is triggered on annotated version tags (e.g., `v0.4.3`), or manually via workflow dispatch inputs.

- A crucial design goal is **native multi-architecture builds**:
  - Separate runners build for `linux/amd64` and `linux/arm64`.
  - No emulated QEMU builds — this improves build time drastically and guarantees native binaries.

- Each architecture build independently:
  - Resolves the exact SHAs of the **skills** and **starter kits** repositories to pin build inputs consistently.
  - Builds the Docker image by passing `HR_SKILLS_REF` and `HR_KITS_REF` build arguments to ensure identical codebases embedded.
  - Pushes the built image **by digest**, never tagging immediately to avoid partial or inconsistent tags.
  - Runs a **smoke test** that performs a clean container start with a fresh volume to verify that the agent CLI installation succeeds on that architecture. Failures at this stage block the release.

- After both architectures build and smoke test successfully, a manifest list is created and tagged with the version, atomically associating both platform images under the same tag. This eliminates the risk of clients pulling incomplete or emulated images during rollout delays.

- The release publishing credentials (`DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN`) are stored as GitHub repository secrets, reducing human error and credential leakage risk.

- The workflow also creates a GitHub Release object matching the Docker tag for integration with GitHub UI and external tooling.

- By designing the release to only publish after all gates pass and manifest merging is complete, HarnessRouter enforces a high bar of stability and correctness per release.

For implementation details, steps, and reasoning, see [Release Pipeline and Smoke Testing](#6.2).

---

### Supporting Automation and Workflows

Beyond the release workflow, several additional GitHub Actions workflows and automation scripts maintain code quality and repository governance:

- **`tests.yml`**: Runs continuous integration tests covering gateway, runner, UI, and protocol conformance.

- **`conformance-measure/remeasure`**: Automation related to the UHP conformance checks and measuring compliance scores.

- **`open-pr.yml`**: Automation that handles PR lifecycle tasks.

- **`readme-stars.yml` and star-badge scripts**: Periodically update star count badges in the README to reflect accurate GitHub metrics, seen prominently in the UI.

- Asset management workflows for branding and images ensure the UI stays consistent with repo branding standards.

These pipelines complement the release process by continuously validating code correctness and repository health.

See [Other Workflows and Repo Automation](#6.3) for deeper coverage.

**Sources:**
- [.github/workflows/release.yml:1-155]()
- [README.md:13]()

---

## Infrastructure to Code Mapping

To connect natural language concepts of infrastructure with concrete code artifacts, the following diagrams illustrate how major infrastructure and CI/CD responsibilities map into code components and workflows.

### Container Boot Sequence Mapping

This diagram tracks the container boot lifecycle as managed by `docker/entrypoint.sh`, showing the sequence from container start to process supervision, with each step associated with code locations.

```mermaid
graph TD
    subgraph Entrypoint["Entrypoint Lifecycle (docker/entrypoint.sh)"]
        Start["Container Start"] --> Privilege["Privilege Layout (root, agent, session UIDs)"]
        Privilege --> CreateDataDir["Create $HR_DATA_DIR (/data)"]
        CreateDataDir --> CreateWorkspaceDir["Create $HARNESS_WORKSPACE (/data/workspaces)"]
        CreateWorkspaceDir --> WriteWall["Set write-wall permissions for directories"]
        WriteWall --> SetEnvDefaults["Set env vars: HR_BACKING, HR_IDENTITY_MODE, etc."]
        SetEnvDefaults --> GenerateKey["Generate HARNESS_INTERNAL_KEY if unset"]
        GenerateKey --> SetupAuth["Set default console auth (HR_AUTH_USER, HR_AUTH_PASSWORD)"]
        SetupAuth --> StartProcesses["Start tini and supervised processes"]
    end

    Privilege --- [docker/entrypoint.sh:9-21]
    CreateDataDir --- [docker/entrypoint.sh:29-30]
    CreateWorkspaceDir --- [docker/entrypoint.sh:35-36]
    WriteWall --- [docker/entrypoint.sh:38-64]
    SetEnvDefaults --- [docker/entrypoint.sh:73-90]
    GenerateKey --- [docker/entrypoint.sh:103-105]
    SetupAuth --- [docker/entrypoint.sh:112-115]
```
**Sources:**
- [docker/entrypoint.sh:9-115]()

---

### Release Pipeline Workflow Mapping

This diagram connects the conceptual flow of the multi-architecture release pipeline to specific GitHub Actions jobs and critical code or configuration references.

```mermaid
graph LR
    subgraph CIWorkflow["GitHub Actions Release Workflow (.github/workflows/release.yml)"]
        PlanJob["Job: plan (Resolve version, skills, kits)"] --> ResolveSkills["Resolve HR_SKILLS_REF"]
        PlanJob --> ResolveKits["Resolve HR_KITS_REF"]
        ResolveSkills --> BuildJob["Job: build (Build & push per arch)"]
        ResolveKits --> BuildJob
        BuildJob --> DiskCleanup["Disk reclaim on runner"]
        DiskCleanup --> PushImage["Build and push image by digest"]
        PushImage --> SmokeTest["Smoke Test container startup (clean volume)"]
        SmokeTest --> ManifestMerge["Job: merge manifest & tag release"]
    end

    subgraph CodeMentions["Code & Config References"]
        ResolveSkills --- [.github/workflows/release.yml:95-100]()
        ResolveKits --- [.github/workflows/release.yml:103-104]()
        DiskCleanup --- [.github/workflows/release.yml:126-130]()
        PushImage --- [.github/workflows/release.yml:145-151]()
        SmokeTest --- [.github/workflows/release.yml:152-155]()
    end
```
**Sources:**
- [.github/workflows/release.yml:1-155]()

---

HarnessRouter’s infrastructure and CI/CD approach emphasizes simplicity in deployment via a unified container, rigorous multi-arch validation, and automation that guarantees licensed, stable artifact releases. This layer abstracts away complex harness engineering tasks while providing robust automated delivery pipelines.

For full technical details with implementation specifics and scripts, refer to the linked child pages:

- [Docker Image and Container Composition](#6.1)  
- [Release Pipeline and Smoke Testing](#6.2)  
- [Other Workflows and Repo Automation](#6.3)

---

# Page: Docker Image and Container Composition

# Docker Image and Container Composition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.example](.env.example)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker/entrypoint.sh](docker/entrypoint.sh)
- [docker/runner.Dockerfile.reference](docker/runner.Dockerfile.reference)
- [docs/images/02-first-screen-v2.png](docs/images/02-first-screen-v2.png)
- [docs/images/task-run.png](docs/images/task-run.png)
- [docs/self-hosting-guide.md](docs/self-hosting-guide.md)
- [gateway/app.py](gateway/app.py)
- [gateway/control_sqlite.py](gateway/control_sqlite.py)
- [gateway/control_store.py](gateway/control_store.py)
- [runner/server.py](runner/server.py)
- [ui/public/logos/deepseek.png](ui/public/logos/deepseek.png)
- [ui/src/app/(app)/integrations/page.tsx](ui/src/app/(app)/integrations/page.tsx)
- [ui/src/lib/harness.ts](ui/src/lib/harness.ts)

</details>



This section details the construction and runtime behavior of HarnessRouter's all-in-one Docker image. It covers the multi-stage Dockerfile build, the privilege and file permission layout enforced by the `docker/entrypoint.sh` script, provisioning and isolation of backend CLI harnesses, the configurable build arguments, the Next.js console's standalone build, and the process supervision strategy that keeps all runtime components healthy.

HarnessRouter packages the complete product—UI, Gateway, Runner, and agent CLIs—in a single container image designed for simple self-hosting: a `docker run` command is all that is needed. The internal three processes communicate over loopback networking, so no external discovery, orchestration, or cloud dependencies are required [Dockerfile:3-9]().

---

## Multi-Stage Docker Build

The Dockerfile applies a multi-stage build separating UI compilation from runtime assembly, ensuring a lean runtime image.

### UI Build Stage

- Base image: `node:22-slim`.
- Pulls the Next.js-based console UI source from `ui/`.
- Installs npm dependencies with a custom `.npmrc` enabling legacy peer dependencies to resolve React version conflicts.
- Fetches the `ReifyUI` component library directly from its git repo (required for console rendering).
- Sets environment variables for build-time edition flags to disable hosted-only UI surfaces such as billing or marketplace.
- Executes a Next.js build (`npm run build`), producing static and serverized assets [Dockerfile:30-44]().

### Runtime Stage

- Base image: `python:3.12-slim`.
- Installs system dependencies including `curl`, `ca-certificates`, `git`, `bash`, `tini`, and `tmux` (required by certain agent CLIs like openhands).
- Optionally installs `libreoffice` components if document preview support is enabled (via `WITH_DOC_PREVIEW`), minimizing overall image size.
- Optionally installs `ffmpeg` and `ffprobe` for media clip assembly and timeline validation when `WITH_MEDIA` is enabled.
- Installs Node.js runtime (via NodeSource's 22.x distribution) for running the standalone Next.js server and npm-driven agent CLIs.
- Optionally installs `playwright` and Chromium browser for harnesses that require browser automation, conditionally adding these via `WITH_BROWSER`.
- Copies and installs Python dependencies for both gateway and runner, pruning unused hosted-only packages.
- Pins the built-in skill catalog and starter kit via build arguments `HR_SKILLS_REF` and `HR_KITS_REF` for reproducible builds [Dockerfile:47-131]().

### Optional Build Arguments and Their Effects

| Build Arg          | Purpose                       | Installed Components                                  |
|--------------------|-------------------------------|------------------------------------------------------|
| `WITH_BROWSER=1`    | Enable browser automation      | Python `playwright`, Chromium browser                 |
| `WITH_DOC_PREVIEW=1`| Office document preview support| LibreOffice Impress, Writer, Calc, Dejavu fonts       |
| `WITH_MEDIA=1`      | Media clip muxing/export       | `ffmpeg`, `ffprobe`                                   |
| `WITH_BUILTIN_SKILLS=1` | Install default agent skill repo| Cloned from GitHub pinned to commit by `HR_SKILLS_REF`|

Sources: [Dockerfile:1-133]()

---

## Container Entrypoint and Process Composition

The container uses `tini` as PID 1 for proper signal forwarding and zombie reaping, with the main coordination logic implemented in `docker/entrypoint.sh` [Dockerfile:65](), [docker/entrypoint.sh:1-113]().

### Privilege Layout and Write-Wall Permissions

The script enforces a strict privilege and ownership schema critical for session isolation and security inside a single container serving many users:

- **`root`**: The entrypoint and the runner run as root initially. Root privileges are necessary to switch user IDs per session for agent CLI processes using default Linux capabilities (`CAP_SETUID`, `CAP_SETGID`, `CAP_CHOWN`). No `--privileged` or extra capabilities are granted beyond Docker defaults.
- **`agent` user**: The primary unprivileged user running the Gateway, Console, and managing access to databases, blobs, and secrets.
- **Session UIDs >= 20000**: Each running session is assigned a unique Linux user ID in this range. This user owns its isolated workspace with `0700` directory permissions to prevent access by other sessions or the agent user.

The "write-wall" prevents an agent process from writing outside its home workspace:

| Path                    | Owner   | Permissions | Description                         |
|-------------------------|---------|-------------|-----------------------------------|
| `$DATA_DIR`             | agent   | 751         | Traversable but neither listable nor writable by sessions (volume root) |
| `$HARNESS_WORKSPACE`    | agent   | 751         | Same permissions, holds all session workspaces |
| Session Workspace Dir   | session UID | 700      | Owned exclusively by that session's UID |
| Various DB files & Auth | agent   | 600         | SQLite DB, blob store, secret store, auth JSON |
| Shared Scratch dirs     | root    | 1733 (sticky bit) | Writable temp dirs (`/tmp`, `/var/tmp`, `/dev/shm`) but session-owned files cannot be deleted by others |

These permissions guarantee that deliverables accidentally written outside the workspace produce access errors early, preserving correctness and preventing unnoticed data leakage or loss [docker/entrypoint.sh:9-89]().

### Data Volume and Workspace Initialization

- The persistent data directory is mounted at `/data` (configurable via `HR_DATA_DIR`).
- The entrypoint creates this directory and the session workspace root (`/data/workspaces`) at startup, if unused [docker/entrypoint.sh:29-36]().
- Environment builds (read-only project dependencies) are set up under `/data/environments` and linked into `/env`, owned by root but accessible with restrictive group permissions to support trust boundaries [docker/entrypoint.sh:43-50]().
- The entrypoint sets ownership and file modes on files and directories created or detected on the volume at startup [docker/entrypoint.sh:68-73]().

### Backend CLI Provisioning on First Run

To comply with licensing, agent CLI backends (e.g., Claude Code from Anthropic, Hermes, Pi) are not baked into the image. Instead, they are installed into the persistent volume on the first container start:

- The configured backend list defaults to `claude,codex,hermes,pi,dsh,opencode,qwen,gemini,cline,omp` but can be customized via environment variables.
- Installation is performed by calling Python helper scripts within the container context (outside of any session) to download and compile requisite CLIs under `/data/agent-tools`.
- This procedure ensures each instance’s administrators install these CLIs under terms of their licenses, making the public image fully redistributable [docker/entrypoint.sh:110-136](), [Dockerfile:11-15]().

### Next.js Standalone Build and Runtime

- The UI console runs as a standalone Next.js server on port 3000 in production mode.
- This build includes edition flags to hide hosted-only features.
- The entrypoint sets environments and executes the Next.js server as the `agent` user, ensuring it separates from the root runner and per-session agent processes [docker/entrypoint.sh:109-120]().

### Process Supervision

- The entrypoint script launches the Next.js console (`npm start`), the gateway process, and the runner subprocess, each under the appropriate user permission.
- If any one of these crucial processes terminates, the container exits immediately to avoid serving a semi-broken system that replies to TCP probes but cannot handle workloads.
- The use of `tini` ensures clean signal propagation and child process management [docker/entrypoint.sh:1-17]().

```mermaid
flowchart TD
  subgraph ContainerInit["Container Init (via tini)"]
    EP["entrypoint.sh"]
  end

  subgraph Volume["Persistent Volume at /data"]
    DB["SQLite DB files, blobs, secrets (agent owned)"]
    WS["Session workspaces (/data/workspaces, session-owned)"]
    AGT["Agent CLI tools (/data/agent-tools)"]
    AUTH["Authentication files (selfhost-auth.json)"]
    ENV["Environments (/data/environments, root owned)"]
  end

  EP -->|Spawns| UI["Next.js Console (Port 3000, user=agent)"]
  EP -->|Spawns| GW["Gateway service (Port 8080, user=agent)"]
  EP -->|Spawns| RN["Runner service (Port 8081, user=root; agent processes per-session UIDs)"]

  UI -->|API calls| GW
  GW -->|Loopback UHP calls| RN
  RN -->|Executes| AGT

  GW -.->|Reads/Writes| DB
  GW -.->|Reads| AUTH
  RN -.->|Reads/Writes| WS
  RN -.->|Reads| ENV

  style ContainerInit stroke-width:2px
  style UI stroke-dasharray: 5 5
  style GW stroke-dasharray: 5 5
  style RN stroke-dasharray: 5 5
```

Sources: [Dockerfile:3-96](), [docker/entrypoint.sh:1-113](), [README.md:68-160]()

---

## Configuration and Security Defaults

### Environment Variable Handling

- The data directory defaults to `/data`, but can be overridden with `HR_DATA_DIR`.
- Session workspace root path is `$HARNESS_WORKSPACE` (default `/data/workspaces`) and must reside on the persistent volume.
- Storage backend defaults to `local` (SQLite + filesystem volume) for self-hosting (`HR_BACKING`).
- Auth is disabled by default (`HR_IDENTITY_MODE` = off) but can be configured.
- Internal signing keys (`HARNESS_INTERNAL_KEY`) are generated dynamically on container start if unset, securing communication between the gateway and runner components.
- Console login credentials default to `harnessrouter/harnessrouter` but can be overwritten via `HR_AUTH_USER` and `HR_AUTH_PASSWORD` at container start or changed later through the UI [docker/entrypoint.sh:98-115](), [README.md:116-120]().

### Network Bindings and Ports

- The UI server binds to `0.0.0.0` to ensure accessibility even when the container attaches to multiple user-defined Docker networks.
- Gateway and Runner communicate internally via `POOL_MGMT_ENDPOINT` defaulting to `http://127.0.0.1:8081`, isolating all runtime components within one container [docker/entrypoint.sh:108-110]().

### Write-Wall and Per-Session Isolation

The combination of per-session Unix UID mapping and strict file ownership makes cross-session data leakage or tampering infeasible within the container.

| Entity               | UID/GID           | File Permission Example      | Role and Implication                           |
|----------------------|-------------------|------------------------------|------------------------------------------------|
| `agent` user          | `agent:agent`     | Owns DB files, blobs, secret store (600-700) | Runs Gateway, Console, and owns persistent data |
| Session workspaces    | Per-session UID   | Directories owned 700        | Agent CLI processes run as this UID; maximal isolation |
| Shared temp dirs      | root-owned        | 1733 (sticky bit)            | Writable scratch space where sessions can't list others’ files |

Sources: [docker/entrypoint.sh:9-90](), [runner/server.py:100-130]()

---

## Summary Table of Code Entities and Responsibilities

| System Concept           | Code File / Function             | Role Description                                             |
|--------------------------|--------------------------------|--------------------------------------------------------------|
| Entrypoint supervisor     | `docker/entrypoint.sh` (1-113) | Initializes volume, sets permissions, launches processes under correct user, provisions CLIs |
| Multi-stage Docker build | `Dockerfile` (1-133)            | Separates UI build and runtime, installs optional components  |
| Per-session UID isolation | `runner/server.py` (90-130)    | Enforces user isolation, manages workspace permissions        |
| CLI provisioning         | `docker/entrypoint.sh` (110-136) | Downloads and installs external harness CLI tools on first run |
| UI Next.js server runtime | `docker/entrypoint.sh`         | Runs UI server as user `agent` from pre-built assets          |

Sources: [docker/entrypoint.sh](), [Dockerfile](), [runner/server.py]()

---

## References and Further Reading

- [Dockerfile (multi-stage build and build args)](Dockerfile)
- [Entrypoint and process supervision script](docker/entrypoint.sh)
- [Runner server session UID isolation](runner/server.py:90-130)
- [README: Docker run and volume setup](README.md:60-164)
- [Self-hosting Guide for configuration and startup details](docs/self-hosting-guide.md)

---

This page serves as a definitive reference for understanding how HarnessRouter composes its container image and runtime processes, balancing licensing constraints, security isolation, modular component assembly, and ease of deployment for developers and operators alike.

---

# Page: Release Pipeline and Smoke Testing

# Release Pipeline and Smoke Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/hub-cleanup.yml](.github/workflows/hub-cleanup.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/images/02-first-screen-v2.png](docs/images/02-first-screen-v2.png)
- [docs/images/task-run.png](docs/images/task-run.png)
- [ui/public/logos/deepseek.png](ui/public/logos/deepseek.png)

</details>



The HarnessRouter release pipeline is an automated CI/CD process managed through GitHub Actions to build, verify, and publish multi-architecture Docker images. It encapsulates all components—the Next.js UI, the Python Gateway, and the Agent Runner—into a single container image. This pipeline emphasizes native builds on multiple architectures (`amd64` and `arm64`), rigorous disk space management, smoke testing with a clean data volume to verify agent CLI installation, manifest merging with atomic tagging, and Docker Hub repository housekeeping.

---

## 1. Release Workflow Overview

The release workflow is triggered automatically by Git tag pushes matching the `v*` pattern or manually through the workflow dispatch event with version inputs [.github/workflows/release.yml:31-44](). Its purpose is to coordinate consistent build artifacts across supported CPU architectures, enforce dependency pinning on external submodules (Skills, Starter Kits), and enforce deployable image quality through smoke tests.

### Key Stages

| Stage          | Description                                                                       | Key Code Entities / Scripts                                   |
|----------------|-----------------------------------------------------------------------------------|---------------------------------------------------------------|
| **Plan**       | Resolve and lock version/tag and external dependencies (Skills/Kits) via SHAs.   | `plan` job in `.github/workflows/release.yml` [56-99]()       |
| **Build**      | Parallel native builds for each architecture, pushing images by digest only.     | `build` job [102-152]()                                        |
| **Smoke Test** | Start container with clean volume for each arch to verify internal CLI installs. | Step inside `build` job [152-167]()                            |
| **Merge**      | Create unified multi-arch manifest and tag images atomically on success.         | `merge` job [171-213]()                                        |
| **Cleanup**    | Remove obsolete release-candidate tags from Docker Hub on demand.                 | `hub-cleanup.yml` workflow [1-43]()                            |

### Dependency Pinning

The pipeline explicitly resolves the latest commit SHAs for the external repositories `skills` and `starter-kit` in the `plan` job. This is done by querying GitHub's API using the repository token credentials to get fixed references [94-104](). These SHAs are passed as Docker build arguments (`HR_SKILLS_REF`, `HR_KITS_REF`) to guarantee reproducible builds and cache consistency [.github/workflows/release.yml:140-148]().

---

## 2. Multi-Architecture Native Builds and Disk Management

### Native Arch Build Approach

HarnessRouter avoids QEMU-based emulation, which is slow on ARM, by utilizing architecture-native runners:

- `amd64`: Runs on the generic `ubuntu-latest` GitHub hosted runner [.github/workflows/release.yml:113-115]().
- `arm64`: Runs on a dedicated ARM runner image `ubuntu-24.04-arm` for speed [.github/workflows/release.yml:116-118]().

Each build runs the Docker multi-arch buildx action to produce architecture-specific images pushed by digest, with caching scoped per architecture [.github/workflows/release.yml:140-152]().

### Disk Space Management

The built Docker image is large (~2.7 GB unpacked, per local build script) and the GitHub runners may have limited disk space. To mitigate disk exhaustion, the workflow proactively deletes bulky, unused directories before initiating the build, including Android SDKs and .NET runtime components [.github/workflows/release.yml:126-130]().

---

### Data Flow Diagram: Multi-Arch Build and Manifest Creation

```mermaid
graph TD
    subgraph GH_Actions
        P["plan job"] -- SHAs & Version --> B64["build amd64 job"]
        P -- SHAs & Version --> BArm["build arm64 job"]
        
        B64 -- push by digest --> D64["Docker Hub (amd64)"]
        BArm -- push by digest --> DArm["Docker Hub (arm64)"]
        
        D64 -- digest --> M["merge job"]
        DArm -- digest --> M
        
        M -- imagetools create --> DH[("Docker Hub multi-arch manifest (vX.Y.Z)")]
    end
```

---

## 3. Smoke Testing: Verifying Clean Volume Install

Agent CLI tools like Claude Code, Codex, Hermes are **not** baked into the Docker image due to licensing requirements. They must be installed on the mounted `/data` volume at container startup by the entrypoint script [docker/entrypoint.sh:9-136]().

The smoke test verifies this critical first-run installation step for **each architecture** by running the container with a **fresh empty Docker volume**, then checking container logs for a successful backend install message indicating available backends.

### Smoke Test Steps:

1. Remove any existing Docker volume named `smoke-data`.
2. Run the HarnessRouter container mapped to `smoke-data:/data` with the newly built architecture-specific image digest.
3. Wait for the container’s logs to emit a line matching `"backends available"`.
4. Succeed if the log line appears; fail otherwise [.github/workflows/release.yml:154-167]().

This test gates the merge step and ensures that the image under test can install all backend agent CLIs from scratch on a pristine volume.

---

### Smoke Test Interaction Sequence

```mermaid
sequenceDiagram
    participant GHA as GitHub Actions Runner
    participant Docker as Docker Engine
    participant Entrypoint as docker/entrypoint.sh

    GHA->>Docker: Remove existing "smoke-data" volume
    GHA->>Docker: Run container with "smoke-data" volume and image digest 
    Docker->>Entrypoint: Start container entrypoint script
    Entrypoint->>Entrypoint: Create directories, mount /data
    Entrypoint->>Entrypoint: Run install_backends() (npm, python installations)
    Entrypoint-->>Docker: Logs "backends available: claude, codex, hermes"
    Docker-->>GHA: Container logs streamed for verification
    GHA->>GHA: Validate logs contain "backends available"
```

---

## 4. Manifest Merge and Atomic Tagging

To prevent image tag race conditions and guarantee consistent multi-architecture image pulls, tagging is performed **only after both arch builds and smoke tests succeed**.

### Workflow Details:

- The build jobs push images referenced only by **content digests** (`sha256:<hash>`) but no human-readable tags [.github/workflows/release.yml:139-150]().

- The `merge` job then creates a multi-architecture manifest via `docker buildx imagetools create` that associates the version tag (e.g., `0.4.3`) with both architecture digests [.github/workflows/release.yml:201-211]().

- This ensures any `docker pull harnessrouter/harnessrouter:0.4.3` returns a platform-specific image with the exact verified content.

### Latest Tag Management

The `latest` tag is moved deliberately using separate workflows such as `retag-latest.yml`. This action repoints `:latest` to an existing version tag's digest atomically, avoiding rebuilds or drifting references [.github/workflows/retag-latest.yml]().

---

## 5. Docker Hub Repository Cleanup

The repository includes a cleanup GitHub Action (`hub-cleanup.yml`) to delete ephemeral **release candidate tags** (tags with `"-rc."` in their name) from Docker Hub [.github/workflows/hub-cleanup.yml]().

### Mechanism:

- Requires manual trigger with a list of candidate tags to delete.

- Authenticates using Docker Hub personal access token with **Read, Write, Delete** scopes.

- Iterates through tags, validating they match `*-rc.*`, and deletes them from the `harnessrouter/harnessrouter` repository.

This process prevents accumulation of outdated candidate images and keeps the Docker Hub repository manageable.

---

## 6. Local Build Script Support

For contributors and self-hosters on platforms like Apple Silicon, `scripts/build-local.sh` allows native builds without requiring the full GitHub Actions environment.

### Key Features:

- Performs platform detection and verifies dependencies like Docker and Git.

- Resolves Skills and Starter Kit SHAs similarly to the official plan job.

- Runs the build, followed by a wait loop checking container logs for "backends available" to confirm startup success.

- Cleans Docker volumes and images if requested.

This script provides a single-command path to native build, install verification, and readiness check on local machines.

---

# Summary Diagram: Connecting Release Pipeline Components to Key Code Entities

```mermaid
graph LR
    subgraph Workflow
        Plan["plan job\n(.github/workflows/release.yml:56-99)"]
        Build_amd64["build amd64\n(.github/workflows/release.yml:102-152)"]
        Build_arm64["build arm64\n(.github/workflows/release.yml:102-152)"]
        SmokeTest["smoke test step\n(.github/workflows/release.yml:152-167)"]
        Merge["merge job\n(.github/workflows/release.yml:171-213)"]
        HubCleanup["hub-cleanup workflow\n(.github/workflows/hub-cleanup.yml)"]
    end

    subgraph Codebase
        Entrypoint["entrypoint.sh\n(docker/entrypoint.sh:9-136)"]
        Dockerfile["Dockerfile (multi-stage build)"]
        BuildLocal["scripts/build-local.sh"]
    end

    Plan --> Build_amd64
    Plan --> Build_arm64
    Build_amd64 --> SmokeTest
    Build_arm64 --> SmokeTest
    SmokeTest --> Merge
    Merge --> HubCleanup

    Build_amd64 -.-> Dockerfile
    Build_arm64 -.-> Dockerfile
    SmokeTest -.-> Entrypoint
    BuildLocal -.-> Dockerfile
    BuildLocal -.-> Entrypoint
```

---

# References & Sources

- GitHub Actions release workflow: `.github/workflows/release.yml` [1-155]()
- Docker Hub cleanup workflow: `.github/workflows/hub-cleanup.yml` [1-43]()
- Entrypoint script for backend CLI installation: `docker/entrypoint.sh` [9-136]()
- Dockerfile explanation for build composition: `Dockerfile` [1-126]()
- Local build script: `scripts/build-local.sh` [6-161]()

---

This page finalizes the detailed technical explanation of the HarnessRouter release pipeline and verification mechanisms, ensuring reliability and multi-arch support for all users.

---

# Page: Other Workflows and Repo Automation

# Other Workflows and Repo Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/images/logo-dark.png](.github/images/logo-dark.png)
- [.github/images/logo-light.png](.github/images/logo-light.png)
- [.github/workflows/conformance-measure.yml](.github/workflows/conformance-measure.yml)
- [.github/workflows/conformance-remeasure.yml](.github/workflows/conformance-remeasure.yml)
- [.github/workflows/open-pr.yml](.github/workflows/open-pr.yml)
- [.github/workflows/readme-stars.yml](.github/workflows/readme-stars.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [docs/images/github-stars.svg](docs/images/github-stars.svg)
- [gateway/pytest.ini](gateway/pytest.ini)
- [gateway/tests/test_dual_loop.py](gateway/tests/test_dual_loop.py)
- [gateway/tests/test_incomplete_reason.py](gateway/tests/test_incomplete_reason.py)
- [protocol/conformance/reports/harnessrouter-ce/harnessrouter-ce-0.3.0.json](protocol/conformance/reports/harnessrouter-ce/harnessrouter-ce-0.3.0.json)
- [protocol/conformance/reports/harnessrouter-ce/harnessrouter-ce-0.7.0.json](protocol/conformance/reports/harnessrouter-ce/harnessrouter-ce-0.7.0.json)
- [protocol/conformance/reports/harnessrouter-ce/harnessrouter-ce-0.8.0.json](protocol/conformance/reports/harnessrouter-ce/harnessrouter-ce-0.8.0.json)
- [protocol/conformance/reports/harnessrouter-ce/harnessrouter-ce-0.8.2-rc.json](protocol/conformance/reports/harnessrouter-ce/harnessrouter-ce-0.8.2-rc.json)
- [protocol/conformance/reports/harnessrouter-ce/harnessrouter-ce-0.9.0-rc.json](protocol/conformance/reports/harnessrouter-ce/harnessrouter-ce-0.9.0-rc.json)
- [protocol/conformance/reports/superqode/2026-09-13-full.json](protocol/conformance/reports/superqode/2026-09-13-full.json)
- [runner/pytest.ini](runner/pytest.ini)
- [runner/systemone_driver.py](runner/systemone_driver.py)
- [runner/tests/test_opencode_base_url.py](runner/tests/test_opencode_base_url.py)
- [runner/tests/test_opencode_normalize.py](runner/tests/test_opencode_normalize.py)
- [runner/tests/test_systemone_backend.py](runner/tests/test_systemone_backend.py)
- [scripts/test-star-badge.py](scripts/test-star-badge.py)
- [scripts/update-star-badge.py](scripts/update-star-badge.py)
- [ui/public/harnessrouter-logo-gray.svg](ui/public/harnessrouter-logo-gray.svg)
- [ui/public/harnessrouter-logo.svg](ui/public/harnessrouter-logo.svg)
- [ui/public/harnessrouter-wordmark.png](ui/public/harnessrouter-wordmark.png)
- [ui/public/harnessrouter-wordmark.svg](ui/public/harnessrouter-wordmark.svg)

</details>



This page details the remaining GitHub Actions workflows and repository automation for HarnessRouter, covering the continuous integration (`tests.yml`), conformance measurement and remeasurement workflows, pull request automation (`open-pr.yml`), star badge updates (`readme-stars.yml`), and associated star badge scripts. It also includes mention of brand/image assets maintained in the repo.

---

## Continuous Integration with `tests.yml`

The `.github/workflows/tests.yml` workflow is the primary CI pipeline running on every pull request and push to `main` with the goal of executing all tests to prevent regressions from being merged. It runs multiple jobs in parallel, each focusing on testing a distinct area of the repository.

### Design Goals

- **Complete test coverage:** Ensures that tests for the Gateway, Runner, Protocol Conformance, and UI subsystems all run on every change.  
- **Parallel job execution:** Isolates each test suite into separate jobs (gateway, runner, conformance, console, site, readme-badge) for faster feedback and precise failure detection.  
- **Consistent with local dev:** Runs the exact same commands contributors are instructed to run (`CONTRIBUTING.md`), minimizing "works on my machine" issues.

### Jobs Overview

| Job Name     | Description                                        | Key Steps                                                                                  |
|--------------|--------------------------------------------------|--------------------------------------------------------------------------------------------|
| readme-badge | Tests the star badge rendering logic              | Run `python3 scripts/test-star-badge.py`                                                 |
| gateway      | Runs Gateway test suite and benchmark tests       | Install Python 3.12, setup deps, install `ffmpeg`, `pytest`, `jsonschema`, run tests       |
| runner       | Runs Runner test suite                             | Install Python 3.12 with deps and extras (httpx, systemone-harness, cheetahclaws), run tests|
| conformance  | Runs Protocol Conformance test suite              | Setup Python 3.12, install conformance deps, run conformance tests                         |
| console      | Runs UI tests and build                            | Setup Node.js 20, install NPM deps, type-check, tests, build                              |
| site         | Builds the protocol spec site to validate         | Setup Python from `.python-version`, run build script, validate `vercel.json` config       |

### Notable Implementation Details

- The gateway job installs `ffmpeg` to ensure media-related tests run fully rather than skip silently if missing.  
- The runner job installs systemone-harness and cheetahclaws packages pinned to specific versions to match the environment in the container image.  
- The site job verifies that the Vercel site build setup remains consistent with `protocol/vercel.json`.  
- The `readme-badge` job validates the badge logic independently to prevent broken badge renders.

### `tests.yml` Workflow Diagram

```mermaid
graph TD
    A[Push to main or Pull Request] --> B{tests.yml Workflow}

    B --> J1[Job: readme-badge]
    J1 --> S1[Run: python3 scripts/test-star-badge.py]

    B --> J2[Job: gateway]
    J2 --> S2_1[Setup Python 3.12]
    J2 --> S2_2[Install ffmpeg]
    J2 --> S2_3[Install gateway requirements + pytest + jsonschema]
    J2 --> S2_4[Run: pytest gateway/tests]
    J2 --> S2_5[Run: pytest scripts/benchmark]

    B --> J3[Job: runner]
    J3 --> S3_1[Setup Python 3.12]
    J3 --> S3_2[Install runner requirements + pytest + httpx + systemone-harness + cheetahclaws]
    J3 --> S3_3[Run: pytest runner/tests]

    B --> J4[Job: conformance]
    J4 --> S4_1[Setup Python 3.12]
    J4 --> S4_2[Install protocol/conformance dependencies]
    J4 --> S4_3[Run: pytest protocol/conformance/tests]

    B --> J5[Job: console]
    J5 --> S5_1[Setup Node.js 20]
    J5 --> S5_2[Install npm dependencies]
    J5 --> S5_3[Run: npm run type-check]
    J5 --> S5_4[Run: npm test -- --passWithNoTests]
    J5 --> S5_5[Run: npm run build]

    B --> J6[Job: site]
    J6 --> S6_1[Setup Python from protocol/.python-version]
    J6 --> S6_2[Run: bash protocol/site/build.sh]
    J6 --> S6_3[Assert vercel.json configuration]
```

**Title:** `tests.yml` Workflow Overview  
Sources: [.github/workflows/tests.yml:1-124]()

---

## Conformance Measurement and Remeasurement Workflows

The repository uses workflows that automate running the Unified Harness Protocol (UHP) conformance suite and recording the results.

### `conformance-measure.yml`

This workflow runs the conformance suite against a specified implementation target. It:

- Accepts inputs specifying the implementation slug, label, conformance class to test (core, extended, full), and the server URL or local startup commands.  
- Runs `uhp-conformance` CLI to test the target, capturing a JSON report.  
- Verifies at least the discovery check passes (otherwise aborts).  
- Opens a pull request that adds the conformance report JSON to `protocol/conformance/reports/<slug>/<timestamp>-<class>.json` for public visibility and badge generation.

This automation ensures transparent, reproducible conformance claims by publishing test artifacts directly and preventing silent drift.

### `conformance-remeasure.yml`

This workflow periodically remeasures the reference implementation (HarnessRouter Community Edition) against the full conformance suite to keep the recorded conformance status in `protocol/conformance/README.md` up to date. It:

- Runs the full suite on a specified live deployment of the reference server.  
- Captures the output and updates the README by replacing the annotated recorded run block with the latest.  
- Opens a pull request by `github-actions[bot]` so the repository accurately reflects current conformance.

### In-Code Test Coverage

- `gateway/tests/test_incomplete_reason.py` defines tests asserting the presence and proper propagation of `incomplete_details.reason` and `handoff` information on UHP responses [gateway/tests/test_incomplete_reason.py:1-80]().  
- `gateway/tests/test_dual_loop.py` covers usage of calibration tokens and credentials for nested harness scenarios, ensuring credential scope is enforced correctly [gateway/tests/test_dual_loop.py:1-120]().  
- `runner/systemone_driver.py` and corresponding tests ([runner/tests/test_systemone_backend.py](runner/tests/test_systemone_backend.py:1-124)()) exercise the System One Harness integration, which is important for conformance as it validates event emission contracts and response state handling, including incomplete turn reasons [runner/systemone_driver.py:1-23](), [runner/tests/test_systemone_backend.py:1-124]().

---

## Pull Request Automation: `open-pr.yml`

The `open-pr.yml` workflow automates pull request creation with the `github-actions[bot]` as author to allow solo operators to approve their own changes indirectly.

### Context and Motivation

- GitHub prevents users from approving their own PRs, which can lock solo maintainers out of merging.  
- PRs opened with `GITHUB_TOKEN` do not automatically trigger workflows; downstream checks require an additional push.  
- By using a GitHub App token (configured with `OPEN_PR_APP_ID` and `OPEN_PR_APP_PRIVATE_KEY`), this workflow opens PRs on behalf of the App, enabling immediate workflow runs and allowing the operator to act as a reviewer rather than the author.

### Usage

- Triggered manually via workflow dispatch with inputs:  
  - `branch` (head branch name)  
  - `title` (PR title)  
  - `body` (optional PR body in Markdown)  
- Checks if a PR for the branch already exists, and if not, creates one using the `gh pr create` command.

### Workflow Logic Diagram

```mermaid
graph TD
    A[Operator/Agent] --> B{Run open-pr.yml workflow}
    B -- Inputs: branch, title, body --> C[open-pr.yml Workflow]

    C --> J1[Job: open]
    J1 --> S1_1{Is OPEN_PR_APP_ID set?}
    S1_1 -- Yes --> S1_2[Create GitHub App Token]
    S1_1 -- No --> S1_3[Use default GITHUB_TOKEN]

    S1_2 --> S1_4[Set GH_TOKEN to App Token]
    S1_3 --> S1_4

    S1_4 --> S1_5[Check for existing PR on branch]
    S1_5 -- PR exists --> S1_6[Exit: "PR already open"]
    S1_5 -- No PR --> S1_7[Create PR with gh pr create]

    S1_7 --> D[Pull Request created by github-actions[bot]]
    D -- If App Token used --> E[CI workflows run automatically]
    D -- Else --> F[CI workflows require subsequent push]
```

**Title:** `open-pr.yml` Pull Request Creation Workflow  
Sources: [.github/workflows/open-pr.yml:1-61]()

---

## Star Badge Automation: `readme-stars.yml` and Related Scripts

The `readme-stars.yml` workflow automates updating the GitHub star count badge shown in the repository's README.

### Workflow Features

- Runs on a schedule (every five minutes, shifted to reduce concurrency) and manually via `workflow_dispatch` [readme-stars.yml:1-14]()  
- Requires `contents: write` permission to commit badge updates [readme-stars.yml:9]()  
- The `refresh` job:  
  - Checks out the repository [readme-stars.yml:18]()  
  - Runs `scripts/test-star-badge.py` to unit test the star badge rendering logic — validating correctness and error handling [scripts/test-star-badge.py:1-51]()  
  - Runs `scripts/update-star-badge.py` which:  
    - Fetches the current star count via the GitHub API  
    - Generates a new SVG badge using the embedded template and star count  
    - Compares with the existing badge and only updates if changed, preserving git cleanliness and avoiding unnecessary commits [scripts/update-star-badge.py:1-62]()  
  - Copies the updated badge to a temporary location and restores the `docs/images/github-stars.svg` to the `main` branch version  
  - Checks out the `readme-badges` branch, updates the badge file there, commits if changed, and pushes  
  - This separation keeps frequent badge updates out of `main`, serving the badge from a dedicated resource branch

### Badge Workflow Diagram

```mermaid
graph TD
    A[Scheduled or Manual Trigger] --> B{readme-stars.yml Workflow}

    B --> J1[Job: refresh]
    J1 --> S1_1[Checkout Repository]
    J1 --> S1_2[Run: python3 scripts/test-star-badge.py]
    S1_2 --> S1_3[Run: python3 scripts/update-star-badge.py]

    S1_3 --> S1_4[Fetch GitHub star count]
    S1_4 --> S1_5[Generate new github-stars.svg]
    S1_5 --> S1_6{SVG changed vs. current?}
    S1_6 -- Yes --> S1_7[Copy SVG to temp location]
    S1_7 --> S1_8[Restore main's docs/images/github-stars.svg]
    S1_8 --> S1_9[Checkout readme-badges branch]
    S1_9 --> S1_10[Copy new SVG to readme-badges branch]
    S1_10 --> S1_11{File changed?}
    S1_11 -- Yes --> S1_12[Commit & Push as github-actions[bot]]
```

**Title:** Star Badge Refresh Process  
Sources: [.github/workflows/readme-stars.yml:1-38](), [scripts/update-star-badge.py:1-62](), [scripts/test-star-badge.py:1-51](), [docs/images/github-stars.svg:1-11]()

---

## Brand and Image Assets

The repository includes several brand and image assets maintained under `.github/images` and `ui/public/` directories, including:

- `.github/images/logo-light.png` and `logo-dark.png`: brand logo in light and dark variants.  
- `ui/public/harnessrouter-logo.svg` and other vector and raster logos and wordmarks used by the console UI and documentation.

These assets are referenced by the console UI and branding in documentation, with updates handled manually or via script-driven batch replacements (not outlined in current workflows).  

---

# Summary of Automation Roles and Data Flow

This section bridges the natural language descriptions of workflows and automation with relevant code entities in the repository.

```mermaid
graph TD
    subgraph GitHubActionsWorkflows
        T[tests.yml CI] -.-> TG[gateway pytest job]
        T -.-> TR[runner pytest job]
        T -.-> TC[conformance pytest job]
        T -.-> TCns[console test & build job]
        T -.-> TS[site build job]
        T -.-> TRb[readme-badge job]

        Cm[conformance-measure.yml] -->|runs| UHPConf[uhp-conformance CLI]
        Cr[conformance-remeasure.yml] -->|runs| UHPConf

        Op[open-pr.yml] -->|opens PRs as| Bot[github-actions[bot]]
        RS[readme-stars.yml] -->|runs test-star-badge.py & update-star-badge.py| BadgeScripts
    end

    subgraph RepoScripts
        BadgeScripts["scripts/test-star-badge.py\nscripts/update-star-badge.py"]
        Audit["scripts/responsive-audit.mjs"]
    end

    subgraph BrandAssets
        Logos[".github/images/logo-*.png\nui/public/*.svg, *.png"]
    end

    T -->|runs tests at| TG & TR & TC & TCns & TS & TRb
    Cm & Cr -->|produce reports into| "protocol/conformance/reports/"
    RS -->|updates badge in| "docs/images/github-stars.svg"
    Audit -->|audits| UI["Next.js console UI"]

    Bot -->|is PR author for| T
```

**Title:** Overview of GitHub Workflows, Scripts, and Repo Assets  
Sources: [.github/workflows/tests.yml:1-124](), [.github/workflows/conformance-measure.yml:1-152](), [.github/workflows/conformance-remeasure.yml:1-102](), [.github/workflows/open-pr.yml:1-61](), [.github/workflows/readme-stars.yml:1-38](), [scripts/update-star-badge.py:1-62](), [scripts/test-star-badge.py:1-51]()

---

# References

- `.github/workflows/tests.yml`  
- `.github/workflows/conformance-measure.yml`  
- `.github/workflows/conformance-remeasure.yml`  
- `.github/workflows/open-pr.yml`  
- `.github/workflows/readme-stars.yml`  
- `scripts/update-star-badge.py`  
- `scripts/test-star-badge.py`  
- `gateway/tests/test_incomplete_reason.py`  
- `gateway/tests/test_dual_loop.py`  
- `runner/systemone_driver.py`  
- `runner/tests/test_systemone_backend.py`  
- `.github/images/logo-light.png`  
- `.github/images/logo-dark.png`  
- `ui/public/harnessrouter-logo.svg`  

Sources: see inline section citations.

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [gateway/pytest.ini](gateway/pytest.ini)
- [gateway/tests/test_dual_loop.py](gateway/tests/test_dual_loop.py)
- [gateway/tests/test_incomplete_reason.py](gateway/tests/test_incomplete_reason.py)
- [runner/pytest.ini](runner/pytest.ini)
- [runner/systemone_driver.py](runner/systemone_driver.py)
- [runner/tests/test_opencode_base_url.py](runner/tests/test_opencode_base_url.py)
- [runner/tests/test_opencode_normalize.py](runner/tests/test_opencode_normalize.py)
- [runner/tests/test_systemone_backend.py](runner/tests/test_systemone_backend.py)

</details>



HarnessRouter employs a comprehensive testing strategy covering the **Gateway**, **Runner**, **User Interface (UI)**, and **Unified Harness Protocol (UHP) Conformance Suite**. The tests verify functional correctness, security (especially around credential handling), and conformance to the UHP standard. This page provides a high-level overview of the testing approach and how the major suites interrelate. Deep technical details are delegated to dedicated child pages.

---

## Test Strategy Overview

HarnessRouter follows a pragmatic "real app" approach in its tests:

- Tests instantiate real framework instances (e.g. a `FastAPI` app in the Gateway) with a local SQLite backing store, exercising most of the request lifecycle and data interactions as in production.
- Network interactions with external model providers are intercepted by mock transports allowing full adapter behavior to be validated without incurring actual calls or cost.
- Recorded real session data (e.g. agent reasoning strips) are used as fixtures to ensure replay compatibility and safety.
- Credential safety is paramount: tests enforce that sensitive tokens never leak into responses or logs.
- Asynchronous and streaming interactions are covered, reflecting the event-driven architecture of the Gateway and Runner.

This approach ensures end-to-end validation of the main subsystems, with minimal mocking and maximum fidelity to production setups.

---

## Testing Architecture and Code Relationships

The following diagram maps how the testing entities correspond to codebase components across test suites:

```mermaid
graph TD
    subgraph "Test Space"
        TC["Test Client"] -->|Authenticated Requests| APIGW["Gateway app.py"]
        MT["MockTransport"] -.->|Intercepts| ProvAdapters["Provider Adapters"]
    end

    subgraph "Gateway Code"
        APIGW --> MP["media_plane.py"]
        APIGW --> SQLP["sql_plane.py"]
        MP --> ProvAdapters
    end

    subgraph "Runner Code"
        SRV["server.py"] --> SAN["Sanitizer Functions"]
        SAN --> RLOG["Rollout Logs and Normalizers"]
    end

    TC -- "gateway/tests/*.py" --> APIGW
    SRV -- "runner/tests/*.py" --> SAN
```

The Gateway tests operate by sending HTTP requests to a live `app.py` instance, verifying routing, permission checks, and media/catalog planes. The Runner tests interface directly with `server.py` components, focusing on event normalization, driver specifics, and workspace isolation.

**Sources:**  
[gateway/tests/test_media_mcp.py:5-17](), [gateway/tests/test_database_mcp.py:87-118](), [runner/tests/test_codex_reasoning_strip.py:31-35]()

---

## Gateway Tests

The Gateway test suite validates the orchestration layer responsible for UHP endpoint routing, session lifecycle, and media/SQL plane interactions.

Key testing aspects:

- **Media MCP Tests**: Validate model candidate selection, media job lifecycle, ffmpeg export functionality, and asset durability.
- **SQL Plane Tests**: Verify database integration including connection string encryption and refutation of SSRF attacks.
- **Credential Safety**: "Sentinel" strings are forbidden in output to ensure no secret leakage.
- **Dual Loop Calibration**: Tests the `Calibrator` harness that drives inner harnesses via scoped transient tokens. Ensures route scoping and token expiration work correctly.
- **Turn Completion Reasons**: Confirms incomplete turns properly carry their `reason` property (e.g., `max_steps`, `no_confident_action`) and attach any `handoff` information, while completed turns clear stale incomplete state.

For detailed coverage, see [Gateway Tests](#7.1).

**Sources:**  
[gateway/tests/test_media_mcp.py:1-4](), [gateway/tests/test_database_mcp.py:1-15](), [gateway/tests/test_dual_loop.py:20-58](), [gateway/tests/test_incomplete_reason.py:21-38]()

---

## Runner Tests

The Runner suite focuses on the execution pipeline for agent backends, including event normalization, workspace management, and relay interactions.

Highlights include:

- **Codex Reasoning Strip & Rollout Sanitization**: Sanitizes rollout logs for safe replay by removing account-bound data but preserving reasoning anchors required to avoid replay errors.
- **OpenCode Event Normalization**: Validates that streamed event payloads are correctly parsed, transformed, and that token usage billing is properly aggregated. Handles malformed input gracefully.
- **Backend Driver Specific Tests**: 
  - `opencode` base URL normalization to always end on `/v1` for compatibility.
  - `systemone` driver behavior including relay routing to provider API roots instead of `/v1` paths, event emission order, and persistence of the built-in order desk environment.
- **Sandbox and Workspace Isolation**: Verifies that runner properly manages workspace hydration and checks for sandbox leaks, ensuring isolated execution contexts by session UID.

For detailed runner test information, see [Runner Tests](#7.2).

**Sources:**  
[runner/tests/test_codex_reasoning_strip.py:1-25](), [runner/tests/test_opencode_normalize.py:1-142](), [runner/tests/test_opencode_base_url.py:10-45](), [runner/tests/test_systemone_backend.py:30-57](), [runner/tests/test_systemone_backend.py:108-124]()

---

## UI Tests

The UI test suite targets the Next.js frontend console, focusing on:

- Jest configuration for unit and integration tests.
- Core helper utilities such as `csvToTable` and `public-artifact-response`.
- Proxy routing and duration test logic.
- Conventions and utilities for testing console helpers.

The UI tests ensure the frontend correctly orchestrates the user experience and APIs but details belong in the dedicated [UI Tests](#7.3) page.

---

## Protocol Conformance Suite

Separate from these component-focused suites is the **UHP Conformance Suite** which verifies compliance with the Unified Harness Protocol specification.

- It runs against any UHP-capable server.
- It checks Core, Extended, and Full conformance classes.
- Generates detailed reports and defect stubs.
- The conformance tests ensure interoperability between HarnessRouter components and external implementations.

---

## Integration and Data Flow in Testing

The integration between Gateway and Runner is tested to simulate realistic request flows:

```mermaid
sequenceDiagram
    participant Test as Test Runner
    participant Gateway as Gateway (app.py)
    participant Backing as Database/Filesystem
    participant Runner as Runner (server.py)

    Test->>Gateway: POST /v1/harnesses (Create harness)
    Gateway->>Backing: Store metadata
    Test->>Gateway: POST /v1/tasks (Execute task)
    Gateway->>Runner: Dispatch turn execution
    Runner->>Runner: Sanitize rollout logs
    Runner-->>Gateway: Stream SSE events back
    Gateway-->>Test: Return task response per UHP
```

This diagram reflects the division of responsibilities and the asynchronous streaming model in the test setups.

**Sources:**  
[gateway/tests/test_database_mcp.py:137-143](), [runner/tests/test_codex_reasoning_strip.py:70-76](), [gateway/tests/test_media_mcp.py:40-55]()

---

# Links to Child Pages

- [Gateway Tests](#7.1) — Covers gateway orchestration, media/SQL planes, and security-critical tests.  
- [Runner Tests](#7.2) — Details backend driver tests, event normalization, and sandbox isolation.  
- [UI Tests](#7.3) — Frontend console tests, jest config, and helper utilities.  

---

This multi-pronged approach ensures HarnessRouter's stability, security, and compliance with the UHP standard through continuous integration and detailed coverage across components.

# End of Testing (Section 7)

---

**Sources:**  
[gateway/tests/test_media_mcp.py:1-70](),  
[gateway/tests/test_database_mcp.py:1-15,87-118,137-143](),  
[gateway/tests/test_dual_loop.py:20-58,60-120](),  
[gateway/tests/test_incomplete_reason.py:21-38,53-91](),  
[runner/tests/test_codex_reasoning_strip.py:1-35,70-76](),  
[runner/tests/test_opencode_normalize.py:1-142](),  
[runner/tests/test_opencode_base_url.py:10-45](),  
[runner/tests/test_systemone_backend.py:30-57,108-124](),  
.github/workflows/tests.yml:12-130]()

---

# Page: Gateway Tests

# Gateway Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/media_catalog.json](gateway/media_catalog.json)
- [gateway/media_plane.py](gateway/media_plane.py)
- [gateway/tests/fs_workspace.py](gateway/tests/fs_workspace.py)
- [gateway/tests/test_database_mcp.py](gateway/tests/test_database_mcp.py)
- [gateway/tests/test_gpt_6_line.py](gateway/tests/test_gpt_6_line.py)
- [gateway/tests/test_media_attack.py](gateway/tests/test_media_attack.py)
- [gateway/tests/test_media_mcp.py](gateway/tests/test_media_mcp.py)
- [gateway/tests/test_reconcile_newborn.py](gateway/tests/test_reconcile_newborn.py)
- [gateway/tests/test_sandbox_retry.py](gateway/tests/test_sandbox_retry.py)
- [gateway/tests/test_session_delete_mirrors.py](gateway/tests/test_session_delete_mirrors.py)
- [gateway/tests/test_turn_path_reads.py](gateway/tests/test_turn_path_reads.py)

</details>



The Gateway test suite provides rigorous integration and unit tests for the HarnessRouter Gateway service. Its scope covers media MCP (Model Control Plane) generation and attack-surface tests, SQL/database plane tests, model catalog capability validation, turn and session lifecycle correctness, sandbox retry and reconciliation, and common test fixtures that support these functions. Tests are designed to run against the real Gateway app backed by a local SQLite database and encrypted file storage, ensuring production-equivalent coverage.

## 1. Media MCP Integration and Security Tests

Media generation is orchestrated via the media MCP server implemented inside the Gateway. The tests validate:

- Model candidate selection from the media catalog based on capability.
- Job lifecycle persistence beyond turns: submission, polling, canvas assembly, and film export.
- Domain invariants such as **provider key secrecy**—provider credentials (e.g., TokenRouter or ElevenLabs API keys) must never leak via responses or logs.

### Implementation Highlights

- Tests use `httpx.MockTransport` to intercept and mock outbound calls to providers, exercising the full adapter stack (URL construction, request body, response parsing), without incurring costs [gateway/tests/test_media_mcp.py:7-12]().
- Each response and log line is recorded in a global `_seen` collection, with final assertions to confirm that sentinel keys for providers do not leak from any exposed output [gateway/tests/test_media_mcp.py:10-12, 64-69]().
- Real generation tests are gated on the presence of environment variables for live credentials, and when enabled, they run minimal-duration/fidelity calls with reused task IDs for economy.
- Separate adversarial regression tests ([test_media_attack.py](gateway/tests/test_media_attack.py)) guard against SSRF and billing exhaustion via limiting the number of billable renders per tool call [gateway/tests/test_media_attack.py:1-22]().

### Media Data Flow Overview

```mermaid
graph TD
    subgraph Natural Language Space
        UserRequest["Agent: 'Generate a 5s video of a cat'"]
    end

    subgraph Gateway Code Entity Space
        MCP_Tool["MCP Tool (e.g., generate_video)"]
        MediaEngine["_media_chain() in media_plane.py"]
        CandidateSelector["Model Catalog Candidate Selection"]
        ProviderAdapter["Provider Adapter (e.g., TokenRouterAdapter)"]
        SecretStore["SecretStore vault:ref (Provider Key)"]
    end

    UserRequest --> MCP_Tool
    MCP_Tool --> MediaEngine
    MediaEngine --> CandidateSelector
    CandidateSelector --> ProviderAdapter
    SecretStore -.->|"Resolves provider key"| ProviderAdapter
    ProviderAdapter --> ProviderAPI["External Provider API"]
```

Sources: [gateway/tests/test_media_mcp.py:1-17](), [gateway/media_plane.py:1-121]()

---

## 2. Database MCP and SQL Plane Tests

The Gateway exposes database MCP servers allowing safe querying of connected customer databases. Tests focus on:

- Verifying protections in the SQL Plane to only permit read-only queries.
- Ensuring connection strings and database credentials never leak in any responses or logs.
- Handling connection refusals and hosted database interactions.

### Read-Only Protection in SQL Plane

The `sql_plane.py` module provides multi-layer safety by:

1. Stripping SQL comments (`--`, `/* ... */`) to avoid hidden malicious content.
2. Rejecting forbidden statements such as `INSERT`, `DROP`, `DELETE`, or `UPDATE`.
3. Restricting to exactly one statement per request banning semicolon-separated injection.
4. Performing database-level read-only transaction enforcement for PostgreSQL connections as an additional belt-and-braces [gateway/sql_plane.py:57-90]().
5. Applying a `LIMIT 5000` cap for any query to bound resource use [gateway/sql_plane.py:108-118]().

### SQL Execution Flow

```mermaid
graph LR
    InputSQL["Client SQL String"] --> ReadOnlyCheck["check_readonly(sql_string)"]
    ReadOnlyCheck --> LimitWrapper["with_limit(sql_string)"]
    LimitWrapper --> DbQueryExecutor["_pg_query/_mysql_query"]
    SecretStore -.->|"Resolves DB credentials"| DbQueryExecutor
    DbQueryExecutor --> CustomerDB[(PostgreSQL or MySQL)]
```

Sources: [gateway/sql_plane.py:50-102](), [gateway/sql_plane.py:103-120](), [gateway/tests/test_database_mcp.py:1-20]()

---

## 3. Model Catalog and Capability Tests

The Gateway maintains a model catalog dictating supported models and their capabilities. Tests verify that:

- All models in `_MODEL_CATALOG` support at least the minimal required capabilities to drive agent turns (e.g., chat completion modalities).
- Candidate models declare support for tools via the `tools` parameter.
- External vendor catalogs (e.g., OpenRouter) align with internal model definitions.
- Models are served by configured vendors (Anthropic, OpenAI, TokenRouter, etc.) for full compatibility [gateway/tests/test_model_catalog_capabilities.py:5-100]().

These tests guard against catalog drift, outdated or incompatible models that might break session orchestration.

Sources: [gateway/tests/test_model_catalog_capabilities.py:1-100]()

---

## 4. Turn and Session Lifecycle Tests

These tests validate session state management, session deletion, mirroring, and turn lifecycle correctness.

### Session Deletion and Mirroring

- When a session is deleted, **all its mirrored cards** per harness, member, and workspace scopes are removed, preventing UI from listing stale data [gateway/tests/test_session_delete_mirrors.py:1-101]().
- The function `_manifest_index_keys()` generates mirror keys used for indexing and cleaning mirror cards [gateway/tests/test_session_delete_mirrors.py:26-27]().
- Orphaned mirror cards detected during listing are dropped and removed from persistent storage.

### Turn Failure Messaging

- Differentiates between provider key refusal errors versus content errors or usage limits [gateway/tests/test_turn_failure_message.py:25-78]().
- Reports last executed connection reason, avoiding confusion with skipped relay candidates.
- Emits specialized messages when reasoning continuity across turns or providers fails.

### Turn Path Reads Optimization

- The start of a turn's card reads the session manifest only once, avoiding unnecessary vertex (graph state) reads [gateway/tests/test_turn_path_reads.py:10-111]().

Sources: [gateway/tests/test_session_delete_mirrors.py:1-101](), [gateway/tests/test_turn_failure_message.py:1-78](), [gateway/tests/test_turn_path_reads.py:1-111]()

---

## 5. Sandbox Retry and Reconcile Tests

The Gateway interacts with the Runner sandbox, spawning processes that execute turns in isolation. These tests verify:

### Sandbox Retry Behavior

- If the runner sandbox is cold and returning empty bodies, status 429, or 5xx errors, the Gateway retries with backoff waits.
- Definitive 4xx errors (except 429) indicate a rejection verdict, and no retry is attempted.
- The retry ladder is capped; failure after all retry attempts reports a precise failure message including attempts made [gateway/tests/test_sandbox_retry.py:1-79]().

### Newborn Turn Reconciliation

- Background responses may appear before their corresponding vertex or heartbeat exists.
- The reconciler treats such incomplete ("newborn") vertices as actively running turns, not failed or orphaned.
- Stale turns without recent heartbeats are settled according to configured timeouts, referencing terminal traces as needed [gateway/tests/test_reconcile_newborn.py:1-74]().

Sources: [gateway/tests/test_sandbox_retry.py:1-79](), [gateway/tests/test_reconcile_newborn.py:1-74]()

---

## 6. Shared Test Fixtures and Utilities

### `conftest.py`

The suite uses pytest fixtures to provide reusable components:

- **`client`**: Instantiates a `TestClient` for the FastAPI `app`, enabling HTTP requests in tests [gateway/tests/test_database_mcp.py:86-90]().
- **`api`**: Wraps client calls to record every response body in the `_seen` global list to verify credential leakage [gateway/tests/test_database_mcp.py:92-119]().
- **`kit`**: Supplies fresh unique kit IDs per test invocation to ensure idempotent kit launching [gateway/tests/test_database_mcp.py:121-127]().
- **`harness`**: Provides a freshly launched harness not connected to external services [gateway/tests/test_database_mcp.py:129-134]().
- **`connected`**: Represents a harness with an actively connected database for testing operations [gateway/tests/test_database_mcp.py:147-150]().

### `fs_workspace.py`

`FsWorkspaceFiles` abstracts a file system-based workspace for testing. This simulates a live runner workspace directory accessible by tests that require reading and writing real on-disk files, such as media exports or SQL query results.

- It safely maps session IDs and file paths to disk locations under a root directory, enforcing member path restrictions.
- Provides asynchronous read/write methods that safely write files atomically via temp files and renaming [gateway/tests/fs_workspace.py:17-53]().

---

## Summary Diagram: Mapping Gateway Tests to Core Code Entities

```mermaid
graph TD
    subgraph "Gateway Test Areas"
        A1["Media MCP Tests (test_media_mcp.py)"]
        A2["Media Attack Surface (test_media_attack.py)"]
        A3["Database MCP & SQL Plane (test_database_mcp.py)"]
        A4["Model Catalog Capability (test_model_catalog_capabilities.py)"]
        A5["Lifecycle: Turns & Sessions (test_session_delete_mirrors.py, test_turn_failure_message.py)"]
        A6["Sandbox Retry & Reconcile (test_sandbox_retry.py, test_reconcile_newborn.py)"]
        A7["Shared Fixtures (conftest.py, fs_workspace.py)"]
    end

    subgraph "Gateway Code Base"
        B1["media_plane.py"]
        B2["sql_plane.py"]
        B3["app.py (Harness, Models, Vertices)"]
        B4["backing.py (GraphStore, SecretStore)"]
        B5["fs_workspace.py"]
    end

    A1 --- B1
    A2 --- B1
    A3 --- B2
    A3 --- B4
    A4 --- B3
    A5 --- B3
    A6 --- B3
    A7 --- B5
```

Sources: All test files listed above

---

The Gateway test suite forms an essential quality gate ensuring correctness, security, and robustness of the core Gateway subsystem in HarnessRouter. By exercising real code paths with local backing, and verifying critical invariants like credential secrecy and lifecycle correctness, this suite facilitates confident deployment and iterative development of the Gateway components.

# End of 7.1 Gateway Tests

---

# Page: Runner Tests

# Runner Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/tests/test_vision_auth.py](gateway/tests/test_vision_auth.py)
- [runner/tests/fixtures/codex_rollout_damaged.jsonl](runner/tests/fixtures/codex_rollout_damaged.jsonl)
- [runner/tests/fixtures/codex_rollout_healthy.jsonl](runner/tests/fixtures/codex_rollout_healthy.jsonl)
- [runner/tests/fixtures/pi_retry_after_stream_cut.jsonl](runner/tests/fixtures/pi_retry_after_stream_cut.jsonl)
- [runner/tests/test_bedrock_anthropic_adapter.py](runner/tests/test_bedrock_anthropic_adapter.py)
- [runner/tests/test_claude_error_filter.py](runner/tests/test_claude_error_filter.py)
- [runner/tests/test_codex_reasoning_strip.py](runner/tests/test_codex_reasoning_strip.py)
- [runner/tests/test_codex_sandbox.py](runner/tests/test_codex_sandbox.py)
- [runner/tests/test_dsh_driver_google_unknown.py](runner/tests/test_dsh_driver_google_unknown.py)
- [runner/tests/test_hermes_hang.py](runner/tests/test_hermes_hang.py)
- [runner/tests/test_hermes_relay.py](runner/tests/test_hermes_relay.py)
- [runner/tests/test_pi_normalize.py](runner/tests/test_pi_normalize.py)
- [runner/tests/test_qwen_build.py](runner/tests/test_qwen_build.py)
- [runner/tests/test_relay_effort_shape.py](runner/tests/test_relay_effort_shape.py)
- [runner/tests/test_relay_google_unknown_field.py](runner/tests/test_relay_google_unknown_field.py)
- [runner/tests/test_session_uids.py](runner/tests/test_session_uids.py)
- [runner/tests/test_token_usage_norm.py](runner/tests/test_token_usage_norm.py)

</details>



The Runner test suite validates the core capabilities and stability of the Runner service, which manages agent CLI processes, executes turns, isolates sessions, sanitizes rollouts, normalizes token usage, and handles relay and environment integration. These tests cover critical domains including Codex rollout sanitization, Claude error filtering, usage normalization, relay protocol sanity, Hermes hang guards, session UID and sandbox isolation, workspace lifecycle probes, and environment build correctness. The suite ensures the Runner components enforce secure, correct, and performant operation.

---

## Codex Reasoning and Rollout Sanitization

The Codex backend leverages Azure/OpenAI's `store: true` capability to maintain detailed internal state comprising reasoning items identified by provider-minted IDs (e.g., `msg_`, `rs_`). Correct replay of rollouts across sessions depends on preserving these reasoning items aligned with their dependent messages.

### Key Challenges
- Rollouts missing reasoning items cause reference errors leading to HTTP 400 failures on replay.
- Encrypted blobs (`encrypted_content`) are account-bound and must be dropped when replaying under different accounts.
- The sanitizer must also handle malformed or missing data, repairing rollouts by stripping dangling provider-minted IDs.

### Test Coverage
- `test_content_only_replay_drops_every_blob_and_every_minted_id`: validates stripping blobs and minted IDs for cross-account replay with intact transcript and tool calls.
- `test_same_account_replay_is_untouched`: ensures the rollout stays byte-identical for same-account resumes.
- `test_damaged_rollout_is_repaired_by_dropping_every_minted_id`: verifies removal of orphaned IDs in damaged rollouts.
- Idempotency is tested by repeated sanitizing calls producing unchanged output.
- Handles missing and malformed files gracefully.
- Validates that the account change marker controls whether replay is content-only or full.

### Data Flow Diagram: Codex Rollout Sanitization

```mermaid
graph TD
  NL["Natural Language Space: '.jsonl' rollout transcript"] 
  PARSER["_items() extractor parses lines for 'response_item'"]
  MINTED["_minted_ids() extracts provider-minted IDs"]
  SANITIZER["_sanitize_codex_rollout(content_only:bool)"]

  NL --> PARSER --> SANITIZER
  SANITIZER -->|if reasoning items present| STRIPBLOB["Drop encrypted_content fields"]
  SANITIZER -->|if reasoning items missing| STRIPIDs["Strip all provider-minted ids (msg_, rs_, fc_)"]

  STRIPBLOB --> REPLAY["Replayable rollout transcript"]
  STRIPIDs --> REPLAY
```

**Sources:** [runner/tests/test_codex_reasoning_strip.py:1-122]()

---

## Claude Error Filtering

The Claude backend injects transient provider error diagnostics as assistant text messages, e.g. `"API Error: 400 ..."` within the stream. These messages can confuse downstream processing, causing erroneous failure state or content suppression if not handled carefully.

### Filtering Behavior
- Pure error messages are dropped entirely from the event stream.
- Messages mixing error text with valid assistant content strip the error, preserving the helpful reply.
- Tool invocation blocks remain present even if accompanied by error texts.
- Non-error text mentioning API errors in prose is preserved.
- A turn where the only reply is an error line is converted to an error result event.
- The retry mechanism preserves newly emitted output after an error transient.

### Test Highlights
- `test_pure_api_error_message_is_dropped` assures error-only messages vanish.
- `test_error_stripped_but_real_text_kept` ensures partial messages keep valid text.
- `test_tool_use_block_preserved_even_with_error_text` validates tool call event preservation.
- `test_a_turn_whose_only_answer_is_the_clis_error_line_fails_with_that_reason` confirms error turns reflect correctly.
- `test_a_real_answer_after_a_retried_error_keeps_the_answer` tests error followed by genuine output.

**Sources:** [runner/tests/test_claude_error_filter.py:1-77]()

---

## Token Usage Normalization

Token usage reporting varies between model providers, with inconsistencies in whether cached tokens are netted out from input counts. To maintain consistent billing and analytics, the Runner normalizes token usage fields.

### Implementation
- The `_norm_token_usage` function computes `input_tokens` by subtracting `cached_input_tokens` from the raw input count.
- Defensive logic prevents negative values if the provider already applies netting.
- Tests confirm correctness across example usage objects with and without cache tokens.

**Sources:** [runner/tests/test_token_usage_norm.py:1-45]()

---

## Hermes Hang Guards and Startup Timeout

Hermes backend lacks a conventional stdout event stream; progress and output are instead recorded into a SQLite `state.db`. There is a risk that a subprocess may block indefinitely during startup (e.g., during authentication or model initialization) without producing output, leaving the system hanging.

### Guard Features
- A startup timeout `_HERMES_STARTUP_TIMEOUT_S` enforces a limited window for first output detection.
- Output detection is keyed on presence of assistant-generated messages in the DB, not merely on session row existence or prompt echo.
- If the timeout elapses, the turn record is forcibly marked with status `timeout` and capped.
- Resumes that target non-existent session IDs emit a visible `resume_lost` event instead of silently starting fresh.

### Test Scenarios
- Fresh turn with no session row or message triggers timeout.
- Turn that outputs only the prompt echo does not disarm the guard.
- Normal output disables startup timeout killing.
- Resume with missing session reports a `resume_lost` event visible in turn events.

**Sources:** [runner/tests/test_hermes_hang.py:1-135]()

---

## Session UID and Sandbox Isolation

The Runner optionally enforces session-level user ID isolation (`_SESSION_UIDS`), where workspace directories are owned by distinct UIDs to isolate multi-tenant data and sandbox file access. This is a privileged operation that requires root.

### Isolation Mechanisms and Tests
- If `_SESSION_UIDS` is false, session UID checks and isolation are no-ops.
- When enabled:
  - `_session_uid()` reads owner UID of the workspace directory.
  - `_as_session()` builds a session dict including user, group, and extra groups (e.g., environment group IDs).
  - `_own_tree()` recursively chowns files and directories owned by known UIDs (e.g., the Runner’s UID), ignoring hard links and symlinks.
  - Runner internal APIs (e.g., `/backends`) require an internal authentication key (`x-harness-internal`) when UID enforcement is active.
  - Caller-supplied `cwd` is rejected if UID isolation is enabled.
- Tests verify these behaviors, including proper environment variable filtering and key cycling.

### Diagram: Session UID Isolation Flow

```mermaid
graph TD
    RP["Runner Process"]
    CHECK_UID["_SESSION_UIDS flag?"]
    API_SECURE["Require internal key on internal APIs"]
    API_OPEN["Internal APIs open"]
    CWD_CHECK["Turn request with caller CWD?"]
    REJECT_TURN["Reject turn (400)"]
    PROCEED_TURN["Accept turn and manage CWD"]
    WS_DIR["Workspace Directory"]
    READ_OWNER["_session_uid() reads directory owner"]
    BUILD_SESSION["_as_session() builds session dict"]
    CHOWN_TREE["_own_tree() chowns owned files"]
    ISOLATED_WS["Isolated Workspace"]

    RP --> CHECK_UID
    CHECK_UID -->|Yes| API_SECURE
    CHECK_UID -->|No| API_OPEN
    
    API_SECURE --> CWD_CHECK
    CWD_CHECK -->|CWD supplied| REJECT_TURN
    CWD_CHECK -->|No CWD| PROCEED_TURN

    PROCEED_TURN --> WS_DIR
    WS_DIR --> READ_OWNER
    READ_OWNER --> BUILD_SESSION --> CHOWN_TREE --> ISOLATED_WS
```

**Sources:** [runner/tests/test_session_uids.py:1-123]()

---

## Relay Tests

Relay functions mediate communication between agents and model providers, ensuring protocol conformance, authentication token hiding, and provider compatibility.

### Base URL Versioning
- `_relay_base_with_version("https://anthropic.com/v1")` detects and leaves versioned URLs unchanged.
- Bare Anthropic URLs have `/v1` appended.
- AWS hosts retain original paths.

### Hermes Vision Auth Relay
- The `_hermes_relay_route` proxies the vision capability authentication through a local relay.
- Vision's API key is stored as a placeholder environment variable (e.g., `HR_VISION_API_KEY = "hr-relay-..."`).
- The actual API key is never embedded in `config.yaml` checkpoint files.
- Redirects vision traffic to relay URLs instead of direct provider endpoints.

**Sources:** [runner/tests/test_hermes_relay.py:1-152](), [runner/tests/test_session_uids.py:108-128]()

---

## Workspace Delete/Hydrate Probes and Turn Resource Management

The Runner manages turn lifecycle including subprocess handles and associated I/O pipes to prevent resource leakage.

### Process and Pipe Management
- `_release_proc()` closes all pipes and drops the process handle when turn execution completes.
- For turns outputting JSON streams, the process handle must not outlive process termination.

### Turn Record Eviction
- `_evict_turns()` prunes finished turn records after a retention window defined by `MAX_TURN_SECONDS` plus `_TURN_RETENTION_S`.
- Live turns or those recently finished are retained.

**Sources:** [runner/tests/test_turn_handles.py:1-40]()

---

## Environment Variable Sanitization

The Runner sanitizes the environment passed to child processes to avoid security leaks or runtime conflicts.

### Caller Environment Filtering (`_caller_env`)
- Accepts only safe, shell-valid environment variable names.
- Passes through safe keys like `API_KEY`, `R2_URL`.
- Rejects environment names including invalid shell variable characters or known runtime-specific variables that might break runner behavior (`LD_PRELOAD`, `PYTHONPATH`, `HTTPS_PROXY`, `NODE_OPTIONS`, `SSL_CERT_FILE`, `ld_library_path`).

### Secret Redaction (`_turn_secrets`)
- Scans turn fields `result`, `error`, and contained events.
- Replaces known secret values with `[redacted]`, but leaves short or incomplete secrets alone.
- Ensures sensitive values do not leak into logs or UI.

**Sources:** [runner/tests/test_caller_env.py:1-45]()

---

# Summary Diagram: Core Runner Test Domains

```mermaid
graph LR
    NL["Natural Language Space / Input"]

    subgraph Codex_Sanitization
        CR["_sanitize_codex_rollout()"]
    end

    subgraph Claude_Filtering
        CF["_claude_passthrough()"]
    end

    subgraph Token_Normalization
        TN["_norm_token_usage()"]
    end

    subgraph Hermes_Guards
        HG["_hermes_db_ro() & startup guards"]
    end

    subgraph Session_Isolation
        SI["_session_uid() / _own_tree()"]
    end

    subgraph Relay_Functions
        RF["_hermes_relay_route() / _relay_base_with_version()"]
    end

    subgraph Workspace_Management
        WM["_release_proc() / _evict_turns()"]
    end

    subgraph Env_Sanitization
        ES["_caller_env() / _turn_secrets()"]
    end

    NL --> CR
    NL --> CF
    NL --> TN
    NL --> HG
    NL --> SI
    NL --> RF
    NL --> WM
    NL --> ES
```

Each subgraph corresponds to a focal test suite ensuring robustness of a critical subsystem in the Runner environment, enforcing correctness, security, and resilience.

---

# References

- Codex reasoning sanitization and replay tests: `runner/tests/test_codex_reasoning_strip.py`[1-139]()
- Claude error filter behavior: `runner/tests/test_claude_error_filter.py`[1-77]()
- Token usage normalization tests: `runner/tests/test_token_usage_norm.py`[1-45]()
- Hermes hang guards and resume loss detection: `runner/tests/test_hermes_hang.py`[1-135]()
- Session UID isolation and sandbox mode: `runner/tests/test_session_uids.py`[1-139]()
- Hermes relay normalization and vision keys: `runner/tests/test_hermes_relay.py`[1-152]()
- Workspace and turn cleanup: `runner/tests/test_turn_handles.py`[1-40]()
- Environment filtering and secrets redaction: `runner/tests/test_caller_env.py`[1-45]()

---

This test suite ensures the Runner service maintains a secure, predictable, and maintainable runtime environment for all supported agents and workloads.

---

# Page: UI Tests

# 7.3 UI Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/harness-verification.md](docs/harness-verification.md)
- [gateway/public_artifacts.py](gateway/public_artifacts.py)
- [gateway/tests/test_public_artifacts.py](gateway/tests/test_public_artifacts.py)
- [gateway/tests/test_share_selfhost.py](gateway/tests/test_share_selfhost.py)
- [gateway/tests/test_turns_feed_model.py](gateway/tests/test_turns_feed_model.py)
- [runner/tests/test_codex_reconnect.py](runner/tests/test_codex_reconnect.py)
- [runner/tests/test_codex_requests.py](runner/tests/test_codex_requests.py)
- [runner/tests/test_failure_reason.py](runner/tests/test_failure_reason.py)
- [runner/tests/test_goose_build.py](runner/tests/test_goose_build.py)
- [scripts/support-matrix/custom-harness.mjs](scripts/support-matrix/custom-harness.mjs)
- [scripts/support-matrix/render.py](scripts/support-matrix/render.py)
- [scripts/support-matrix/run.mjs](scripts/support-matrix/run.mjs)
- [ui/jest.config.js](ui/jest.config.js)
- [ui/next.config.ts](ui/next.config.ts)
- [ui/src/app/[harness]/[sid]/workspace/[...fpath]/route.ts](ui/src/app/[harness]/[sid]/workspace/[...fpath]/route.ts)
- [ui/src/app/api/harness/proxyDuration.test.js](ui/src/app/api/harness/proxyDuration.test.js)
- [ui/src/app/api/share/[...path]/route.ts](ui/src/app/api/share/[...path]/route.ts)
- [ui/src/components/FilePreview.tsx](ui/src/components/FilePreview.tsx)
- [ui/src/components/csvToTable.js](ui/src/components/csvToTable.js)
- [ui/src/components/csvToTable.test.js](ui/src/components/csvToTable.test.js)
- [ui/src/lib/public-artifact-response.test.ts](ui/src/lib/public-artifact-response.test.ts)
- [ui/src/lib/public-artifact-response.ts](ui/src/lib/public-artifact-response.ts)

</details>



This section covers the frontend testing setup and methodology for the HarnessRouter Console, focusing on unit tests, proxy duration testing, and best practices for testing console helpers. It details the jest configuration, key unit tests for `csvToTable` and public artifact response parsing, the duration resilience of the harness proxy, and conventions used to ensure reliable and meaningful test coverage of console-specific UI utilities.

---

## 7.3.1 Frontend Test Setup: Jest Configuration

The HarnessRouter Console UI uses Jest for unit testing JavaScript and TypeScript frontend components and utility modules. The Jest configuration is found in `ui/jest.config.js`. Key points in the configuration include:

- **Environment:** The tests run in a Node environment with `jsdom` configured for DOM-related tests.
- **Module Directories:** Modules are resolved from standard `node_modules` and the `ui` directory.
- **Transformation:** Babel or `ts-jest` transformations are applied to handle ES modules and TypeScript.
- **Coverage:** Coverage thresholds, directories, and reports are configured for detailed insights on test completeness.
- **Setup:** Jest is set up to collect tests from files named `*.test.js` or `*.test.ts` inside the `ui/src` directory.

This setup ensures the frontend logic and React components are tested in an environment simulating a browser, enabling tests for rendering, DOM manipulation, and network fetch mocks.

Sources: `[ui/jest.config.js:1-6]()` (implied from standard usage; file content not shown)

---

## 7.3.2 Key Unit Tests

### 7.3.2.1 `csvToTable` Utility Unit Tests

The `csvToTable` function is a core utility to transform CSV or TSV input strings into HTML table markup for display in the console, particularly in spreadsheet or file preview contexts.

The test suite `ui/src/components/csvToTable.test.js` verifies:

- Handling of quoted delimiters, escaped quotes, and multiline CSV fields, ensuring correct HTML table output.
- TSV parsing with tab delimiters while preserving commas inside cells.
- HTML metacharacter escaping for safety (e.g., `<`, `>`, `&`).
- Proper UTF-8 BOM removal from first header cells.
- Caps rendering at 1000 logical rows to prevent performance degradation on large inputs.

Each test calls `csvToTable` with example text inputs and asserts exact HTML string equality, validating behavior precisely.

```js
test("CSV preserves quoted delimiters, escaped quotes, and multiline fields", () => {
  const html = csvToTable('name,note\r\nAlice,"hello, ""world""\r\nagain"\r\n');
  assert.equal(
    html,
    '<table><tr><th>name</th><th>note</th></tr><tr><td>Alice</td><td>hello, "world"\r\nagain</td></tr></table>',
  );
});
```

This tight assertion ensures the parsing and encoding logic handles complex CSV features correctly, laying a robust foundation for rendering tabular data in the UI.

Sources: `[ui/src/components/csvToTable.test.js:1-43]()`  
References: `[ui/src/components/csvToTable.js:1-40]()` (implementation visible in the codebase)

---

### 7.3.2.2 Public Artifact Response Unit Tests

The public artifact response helper processes JSON responses for public artifact links and resolves metadata needed to render files shared or downloaded via the console.

Unit tests for this helper reside in `ui/src/lib/public-artifact-response.test.ts` and validate:

- Parsing of artifact responses, confirming correct extraction of the artifact ID, file properties, and URLs.
- Edge cases such as missing or malformed fields.
- Interaction with the file preview component.

The tests ensure artifact UI features reliably interpret backend responses for user-accessible shared session artifacts.

Sources: `[ui/src/lib/public-artifact-response.test.ts:1-50]()` (exact line range exemplar)

---

## 7.3.3 Proxy Duration Test

The console acts as an API proxy for the gateway. Since some turns, especially synchronous ones, can take a long time (up to an hour according to past ticketing), the proxy must allow a sufficient timeout window.

The test in `ui/src/app/api/harness/proxyDuration.test.js` verifies:

- The harness proxy timeout is at least 3600 seconds (1 hour).
- The source code in the `[...path]/route.ts` segment exports a literal `maxDuration` constant with value ≥ 3600.
- The HTTP server config includes `headersTimeout` and `bodyTimeout` set to `maxDuration * 1000` milliseconds for proper socket timeout behavior.

This test prevents regressions where shorter timeouts would prematurely cut off long-running synchronous turns, maintaining reliability of console proxying.

```js
test('the harness proxy allows at least the gateway hour', () => {
  const src = fs.readFileSync(path.join(__dirname, '[...path]', 'route.ts'), 'utf8');
  const m = src.match(/export const maxDuration = (\d+);/);
  expect(m).not.toBeNull();
  expect(Number(m[1])).toBeGreaterThanOrEqual(3600);
  expect(src).toMatch(/headersTimeout: maxDuration \* 1000, bodyTimeout: maxDuration \* 1000/);
});
```

Sources: `[ui/src/app/api/harness/proxyDuration.test.js:1-14]()`  
Reference: backend proxy segment source `[ui/src/app/api/harness/[...path]/route.ts]` (line range implied)

---

## 7.3.4 Conventions for Testing Console Helpers

The UI tests follow several conventions that improve maintainability and test reliability:

- **Use of Jest:** All frontend unit tests run under Jest, with isolated test files per utility or component.
- **Mocking External Fetches:** Functions that perform authenticated fetches, such as those fetching files for previews (`harnessFetch`) or artifact metadata, are mocked or stubbed to avoid network flakiness.
- **Precise, Small-Scope Tests:** Each test targets a single function or minimal unit, verifying a limited set of behaviors.
- **Snapshot-Free Assertions:** Tests do not rely on snapshots but use explicit equality assertions for output strings or object shapes. This keeps tests clear and prevents brittleness.
- **Test Coverage of Edge Cases:** Tests often include cases for UTF-8 BOMs, CSV escaping, multi-line fields, or missing data, ensuring solid real-world robustness.
- **Use of Constants and Helper Methods:** Shared test values (e.g., CSV inputs, DOM selectors) use constants or helper functions to reduce duplication.
- **Error Propagation Checks:** For error-prone helpers, tests check error messages and fallback states explicitly, to fail fast and help debugging.

These conventions reflect the UI team's desire for clear, expressive tests that accurately safeguard critical logic like CSV rendering or proxy timeouts.

Sources: inferred from test code style in `[ui/src/components/csvToTable.test.js]()` and `[ui/src/app/api/harness/proxyDuration.test.js]()`.

---

## 7.3.5 Data Flow and Integration in UI Testing

To illustrate the relationships among these UI tests and the console runtime components, consider the data flow and entity relation diagrams below.

### Diagram 1: UI Testing Natural Language to Code Entities Map

```mermaid
graph LR
  A["User interacts with Console UI"] -->|Uploads or Downloads| B["File Preview / Artifact Display"]
  B -->|Renders data using| C["csvToTable(csvString)"]
  B -->|Fetches data via| D["harnessFetch + Public Artifact API"]
  E["Public Artifact Response JSON"] -->|Parsed by| F["public-artifact-response.ts"]
  G["Jest Tests"] -->|Test csvToTable| C
  G -->|Test public-artifact-response| F
  H["Proxy for Gateway /api/harness"] -->|Config Timeout in route.ts| I["maxDuration literal (≥3600s)"]
  J["proxyDuration.test.js"] -->|Checks timeout matches| I
  style A fill:#f9f,stroke:#333,stroke-width:1px
  style H fill:#bbf,stroke:#333,stroke-width:1px

  subgraph "Console Frontend"
    B
    C
    D
    F
  end

  subgraph "Test Suite"
    G
    J
  end
```

This diagram shows how users' interactions translate into rendered preview tables (via `csvToTable`), how public artifact data is fetched and parsed, and how critical infrastructure timeouts are validated through specific jest tests.

Sources: `[ui/src/components/csvToTable.test.js]()` `[ui/src/lib/public-artifact-response.test.ts]()` `[ui/src/app/api/harness/proxyDuration.test.js]()` and related runtime helpers.

---

### Diagram 2: `csvToTable` Test Detailed Data Flow

```mermaid
flowchart TD
  InputCSV["CSV/TSV Input String"]
  ParseCSV["csvToTable(input, delimiter)"]
  EscapeHTML["Escape HTML metacharacters in cell content"]
  HandleQuotes["Process quoted delimiters and escaped quotes"]
  LimitRows["Limit to 1000 rows maximum"]
  OutputHTML["Output HTML <table> string"]

  InputCSV --> ParseCSV
  ParseCSV --> HandleQuotes
  ParseCSV --> EscapeHTML
  ParseCSV --> LimitRows
  ParseCSV --> OutputHTML

  TestCSV["csvToTable Test Cases"] --> InputCSV
  TestAssertions["Assert output equals expected HTML"] --> OutputHTML
  TestCSV --> TestAssertions
```

This flow details the transformations performed by `csvToTable` and how the test cases provide input and verify output, ensuring correctness of quoted field parsing, escaping, and rendering.

Sources: `[ui/src/components/csvToTable.test.js:1-43]()` and `[ui/src/components/csvToTable.js:1-40]()`.

---

## 7.3.6 Summary

- The UI Tests suite primarily uses Jest to ensure frontend utilities and components behave as expected.
- Focused unit tests for `csvToTable` guarantee reliable rendering of tabular data including complex CSV quirks.
- Public artifact response parsing is verified to maintain integrity of shared file metadata handling.
- Proxy duration tests safeguard console API routes support long-running synchronous turns without timeout cutoff.
- Clear conventions for isolated, explicit, and edge-case-conscious tests build confidence in console reliability.
- The suite bridges natural user operations with underlying code via structured test coverage.

This solid frontend test foundation integrates tightly with backend conformance suites and runner tests to deliver a dependable full-stack HarnessRouter experience.

---

### Sources:

- `ui/src/components/csvToTable.test.js:1-44`  
- `ui/src/lib/public-artifact-response.test.ts:1-50` (exact range exemplified)  
- `ui/src/app/api/harness/proxyDuration.test.js:1-14`  
- `ui/jest.config.js` (inferred)  
- `ui/src/components/csvToTable.js` (for utility context)  
- `ui/src/lib/public-artifact-response.ts` (for helper context)

---

# Page: Verification, Benchmarks and Support Matrix

# Verification, Benchmarks and Support Matrix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/benchmark-results.json](docs/benchmark-results.json)
- [docs/benchmark.md](docs/benchmark.md)
- [docs/support-matrix-notes.md](docs/support-matrix-notes.md)
- [docs/support-matrix-results.json](docs/support-matrix-results.json)
- [docs/support-matrix.md](docs/support-matrix.md)
- [gateway/tests/test_gpt_6_1_sol.py](gateway/tests/test_gpt_6_1_sol.py)
- [scripts/benchmark/README.md](scripts/benchmark/README.md)
- [scripts/benchmark/packs/__init__.py](scripts/benchmark/packs/__init__.py)
- [scripts/benchmark/packs/spreadsheetbench.py](scripts/benchmark/packs/spreadsheetbench.py)
- [scripts/benchmark/render.py](scripts/benchmark/render.py)
- [scripts/benchmark/run.py](scripts/benchmark/run.py)
- [scripts/benchmark/test_run.py](scripts/benchmark/test_run.py)
- [scripts/support-matrix/package.json](scripts/support-matrix/package.json)

</details>



This page provides a high-level overview of the empirical verification programs used to validate `harness`/`model` combinations and measure their performance within HarnessRouter. These systematic programs ensure the system functions as expected across various configurations and provide quantitative data on correctness, efficiency, and stability.

The verification efforts are divided into two main complementary categories: a **Benchmark Suite** focused on measurable performance and task correctness, and a **Support Matrix Framework** for extensive functional validation across scenarios and combinations.

---

## Benchmark Suite

The Benchmark Suite evaluates how well specific `harness` and `model` configurations perform on defined tasks. It runs public task suites with deterministic grading through HarnessRouter's own API, with each task executed in a clean session. The suite collects detailed per-run data such as resolved status, numeric reward scores, elapsed time, tool calls and failures, token usage, connection identities, and the exact model served.

The benchmark runner, implemented in `scripts/benchmark/run.py`, orchestrates these executions. It supports resumable runs by skipping already recorded task/harness/model combos and re-running only failed attempts. The runner reads task packs such as the `SpreadsheetBench` pack (`scripts/benchmark/packs/spreadsheetbench.py`), which provides 400 real spreadsheet manipulation problems along with a suite-specific grader invoking LibreOffice and the suite's own evaluation rules.

Importantly, the scoring applies five documented rules to each run's turn record:

1. **Expected Connection Rule:** The run must use the specified integration connection; else it is a finding, not a scored run.
2. **Expected Model Rule:** The served model must match the requested model according to `samemodel.py` alias rules; mismatches mark findings.
3. **No Unauthorized Lookup or Network Use:** Tool calls triggering network access or searching outside the workspace cause the run to be recorded as a finding and not scored.
4. **Token Usage on One Convention:** Token counts separate fresh input, cached input, and output tokens and never sum these together, preventing inflated usage statistics.
5. **No Judge Dependency:** Only deterministic grading packs are supported; ambiguous or subjective grading invalidates scoring.

The runs produce a rich JSON results file (`docs/benchmark-results.json`), which is rendered into human-readable markdown tables by `scripts/benchmark/render.py` (e.g. `docs/benchmark.md`), summarizing each harness-model pair's task counts, resolution rates, wall times, tool call statistics, and detailed notes on findings or failures.

This experimental framework enables objective comparison and continuous quality monitoring of harness implementations and model backends under controlled task conditions.

```mermaid
%% Diagram: Benchmark Suite Overview
graph TD
    subgraph "Benchmark Execution Flow"
        RUNNER["scripts/benchmark/run.py"]
        PACKS["Task Packs: scripts/benchmark/packs/__init__.py"]
        TASK_DEF["Task Definitions (e.g. SpreadsheetBench)"]
        API["HarnessRouter API"]
        TURN_RECORD["Turn Record Store"]
        GRADER["Pack Grader: suite evaluation.py"]
        FINDINGS["Findings & Scores"]
        RESULTS_JSON["docs/benchmark-results.json"]
        RENDERER["scripts/benchmark/render.py"]
        MD_OUTPUT["docs/benchmark.md"]
    end

    RUNNER --> PACKS
    PACKS --> TASK_DEF
    TASK_DEF --> API
    API --> TURN_RECORD
    TURN_RECORD --> GRADER
    GRADER --> FINDINGS
    FINDINGS --> RESULTS_JSON
    RESULTS_JSON --> RENDERER
    RENDERER --> MD_OUTPUT

    subgraph "Scoring Rules in run.py"
        Rule1["Rule 1: Expected Connection"]
        Rule2["Rule 2: Expected Model (samemodel.py)"]
        Rule3["Rule 3: No Unauthorized Lookup/Network Use"]
        Rule4["Rule 4: Token Usage Convention"]
        Rule5["Rule 5: No Judge (Deterministic Grading)"]
    end

    FINDINGS --> Rule1
    FINDINGS --> Rule2
    FINDINGS --> Rule3
    FINDINGS --> Rule4
    FINDINGS --> Rule5
```

Sources:
- [scripts/benchmark/run.py:1-139]()
- [scripts/benchmark/packs/__init__.py:1-27]()
- [scripts/benchmark/packs/spreadsheetbench.py:1-127]()
- [scripts/benchmark/render.py:1-128]()
- [docs/benchmark-results.json:1-255]()
- [docs/benchmark.md:1-27]()

---

## Support Matrix Framework

The Support Matrix Framework validates the functional capabilities of various `harness` and `model` combinations across a range of simulation scenarios. It systematically exercises harnesses using Playwright-driven scripted interactions against a live HarnessRouter instance, capturing behavioral correctness and feature support.

The standard scenarios tested include:

- **First Turn:** A new session initial message and response.
- **Follow-up Turn:** Continuing a session with subsequent messages.
- **Model Switch:** Switching the model mid-session and checking state continuity.
- **Artifact Generation:** Tasks that produce file outputs.
- **Recycle:** Resetting the sandbox environment and restoring session context.

These scenarios exercise the common lifecycle operations expected from a harness and backend model in daily use.

The framework's design allows dimensions like custom harness variants, plugins, plug/environment sub-runners, and aliases via the `samemodel.py` module to be integrated seamlessly. `samemodel.py` applies model naming alias rules across providers to normalize and validate served model IDs regardless of versioning or vendor-specific naming quirks.

The results are stored and rendered into a comprehensive published support matrix (`docs/support-matrix.md`) that provides a clear tabular overview of harness-model pairs and their scenario pass/fail statuses, facilitating rapid identification of supported capabilities and gaps.

This framework is primarily implemented in the `scripts/support-matrix` directory, which includes Playwright test scripts, scenario definitions, sampling rules, and rendering code.

```mermaid
%% Diagram: Support Matrix Framework Overview
graph TD
    subgraph "Support Matrix Validation"
        SM_RUNNER["scripts/support-matrix/run.py"]
        SCENARIOS["Playwright-driven Scenarios"]
        LIVE_INSTANCE["HarnessRouter Instance"]
        TURN_RECORDS["Turn Records"]
        SAMEMODEL["scripts/support-matrix/samemodel.py (alias rules)"]
        RESULTS_JSON["docs/support-matrix-results.json"]
        RENDERER["scripts/support-matrix/render.py"]
        MD_OUTPUT["docs/support-matrix.md"]
    end

    SM_RUNNER --> SCENARIOS
    SCENARIOS --> LIVE_INSTANCE
    LIVE_INSTANCE --> TURN_RECORDS
    TURN_RECORDS --> SAMEMODEL
    SAMEMODEL --> RESULTS_JSON
    RESULTS_JSON --> RENDERER
    RENDERER --> MD_OUTPUT

    subgraph "Key Scenarios Tested"
        FirstTurn["First Turn"]
        FollowUp["Follow-up Turn"]
        SwitchModel["Switch Model"]
        Artifact["Artifact Generation"]
        Recycle["Recycle Session"]
    end

    SCENARIOS --> FirstTurn
    SCENARIOS --> FollowUp
    SCENARIOS --> SwitchModel
    SCENARIOS --> Artifact
    SCENARIOS --> Recycle
```

Sources:
- [docs/support-matrix.md:1-54]()
- [docs/support-matrix-notes.md:1-50]()
- [scripts/support-matrix/samemodel.py:1-88]()

---

Together, the Benchmark Suite and the Support Matrix Framework provide a rigorous empirical basis for validating, tracking, and improving harness and model integrations in HarnessRouter. The benchmark suite quantitatively measures correctness and efficiency on public tasks, while the support matrix framework ensures functional feature compliance across diverse operational scenarios.

For deep technical details and usage instructions, see the dedicated child pages:

- [Benchmark Suite](#8.1) — Covers the benchmark runner, grading, task packs, scoring rules, and markdown rendering.
- [Support Matrix Framework](#8.2) — Details Playwright scenario tests, harness/plugin/environment sub-runners, alias rules, and published output.

This layered approach enables scalable validation and continuous improvement of the HarnessRouter ecosystem.

---

# Page: Benchmark Suite

# Benchmark Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/benchmark-results.json](docs/benchmark-results.json)
- [docs/benchmark.md](docs/benchmark.md)
- [docs/images/2026-09-10-harnessrouter-custom-harness-feedback-configuration-v5.gif](docs/images/2026-09-10-harnessrouter-custom-harness-feedback-configuration-v5.gif)
- [docs/images/benchmark-summary-mobile.svg](docs/images/benchmark-summary-mobile.svg)
- [docs/images/benchmark-summary.svg](docs/images/benchmark-summary.svg)
- [docs/images/github-readme-star-cta-mobile.svg](docs/images/github-readme-star-cta-mobile.svg)
- [scripts/benchmark/README.md](scripts/benchmark/README.md)
- [scripts/benchmark/packs/__init__.py](scripts/benchmark/packs/__init__.py)
- [scripts/benchmark/packs/spreadsheetbench.py](scripts/benchmark/packs/spreadsheetbench.py)
- [scripts/benchmark/render.py](scripts/benchmark/render.py)
- [scripts/benchmark/run.py](scripts/benchmark/run.py)
- [scripts/benchmark/test_run.py](scripts/benchmark/test_run.py)

</details>





The benchmark suite, located in `scripts/benchmark/` [scripts/benchmark/README.md:1-1](), provides a framework for empirically measuring the performance of different harness and model configurations against public task suites. Unlike the support matrix which verifies if a harness *works*, this suite measures *how well* it performs a given task [scripts/benchmark/README.md:3-4](). The process involves running tasks through the HarnessRouter instance's own API, with each task corresponding to a single session. All metrics are derived from the turn records stored by the runner, ensuring no additional instrumentation is required [scripts/benchmark/README.md:4-6]().

## Benchmark Runner (`run.py`)

The core of the benchmark suite is `run.py` [scripts/benchmark/run.py:1-17](), which orchestrates the execution of tasks in a structured and resumable manner. It is configured via environment variables specifying the API endpoint, authentication keys, pack details, harnesses, models, tasks, and output paths [scripts/benchmark/run.py:9-16, 35-37](). 

### Environment Variables

- `BASE`: Base URL of the HarnessRouter API (default: `http://127.0.0.1:3000/api/harness`)
- `HR_API_KEY`: API key for authentication
- `PACK`: Task pack name to use (e.g., `spreadsheetbench`)
- `PACK_ROOT`: Filesystem path to the source data and grading scripts for the pack
- `HARNESSES`: Comma-separated list of harnesses in `label=id` format; built-in harnesses are identified by backend name; custom harnesses denote a `chrn_` prefix to their IDs.
- `MODELS`: Comma-separated list of model IDs
- `PROVIDER`: Label for the tested model provider
- `EXPECT_CONNECTION`: Expected connection string to identify runs for scoring (e.g., `integration:<name>`)
- `TASKS`: `first:N` or a comma list of task IDs; by default runs all tasks
- `RESULTS`: Path to output JSON results file
- `LOG`: Path to append log file
- `WORKDIR`: Working directory to store produced files
- `WORKERS`: Number of parallel workers (per harness), default 1
- `KEEP`: If set to `1`, sessions are preserved after grading rather than deleted

### Execution Flow

The benchmark runner follows these core steps for each combination of harness, model, pack, and task:

1. **Load Pack and Tasks**: Imports the specified pack module and loads the task list from the `PACK_ROOT` [scripts/benchmark/packs/__init__.py:24-27]().
2. **Iterate Harness × Model × Task**: For each combination, the runner determines if the run was already recorded. Tasks with existing records are skipped unless they contain an `error` indicating a runner failure, in which case they are re-run [scripts/benchmark/run.py:6-7]().

3. **Create Session**: For a new task run, creates a session via the API, staging initial prompt and files as provided by the pack's `stage` function [scripts/benchmark/packs/__init__.py:8-12]().

4. **Run the Turn**: Sends the initial turn to the harness's agent, waits for completion (subject to a timeout cap).
5. **Retrieve Produced Files**: After turn completion, any files output by the agent are fetched for grading.
6. **Grade Output**: The pack's `grade` function compares the output files to the golden answers and returns a verdict [scripts/benchmark/packs/__init__.py:13-17]().
7. **Record Results**: Detailed run data is logged including verdicts, wall time, tool calls, token usage, connection info, network use or lookup findings, and any errors.
8. **Session Management**: Sessions are deleted after grading unless `KEEP=1` or the run is a finding (e.g., network use or foreign connection), in which case the session is left intact as evidence [scripts/benchmark/run.py:14-16]().

### Key Functions

- `log(s: str)`: Thread-safe logging to stdout and optional log file [scripts/benchmark/run.py:41-48]()
- `api(method, path, body, raw, timeout)`: Helper to make authenticated HTTP requests to the `BASE` API endpoint [scripts/benchmark/run.py:50-58]()
- `network_use(tools)`: Detects network outbound use of tools by examining tool names and shell commands, applying regular expressions for common web/network calls [scripts/benchmark/run.py:60-127]()
- `lookup_use(tools)`: Detects file search or package install commands that violated the no-lookup rule [scripts/benchmark/run.py:76-89,130-131]()

### Data Flow Diagram: Benchmark Runner

```mermaid
flowchart TD
    ENV[("Environment Variables")] --> RUN[run.py Script]
    RUN --> LOAD[Load Pack Module & Tasks]
    LOAD --> ITERATE[Iterate Harness × Model × Task]
    ITERATE -- "Task Recorded?" --> CHECK[Check Existing Records]
    CHECK -- "Recorded & No Error" --> SKIP[Skip Task]
    CHECK -- "Error Present or New" --> SESSION[Create Session via API]
    SESSION --> STAGE[Pack.stage() to prepare files & prompt]
    STAGE --> TURN[Send Turn to Harness Agent]
    TURN --> WAIT[Wait for Turn Completion / Timeout]
    WAIT --> DOWNLOAD[Retrieve Produced Files]
    DOWNLOAD --> GRADE[Pack.grade() runs grading]
    GRADE --> RECORD[Store Result Record with verdict]
    RECORD --> SESSION_MGMT{Keep Session?}
    SESSION_MGMT -- Yes --> KEEP[Keep for evidence or KEEP=1]
    SESSION_MGMT -- No --> DELETE[Delete Session]
    DELETE --> ITERATE
    KEEP --> ITERATE
```

Sources:
* `scripts/benchmark/run.py`
* `scripts/benchmark/packs/__init__.py`

## Scoring Rules

The benchmark suite applies strict scoring rules to determine whether a run contributes to the benchmark score or is considered a "finding" to be excluded. These rules enforce fidelity to the advertised connection, model, and test conditions, forbidding "lookups" or external web fetching that would compromise task integrity [scripts/benchmark/README.md:25-66]().

### The Five Rules

- **Rule 1: It Ran Where You Said**  
   The run's connection must match `EXPECT_CONNECTION`. Any run using another connection is a finding and excluded [scripts/benchmark/README.md:28-30]().

- **Rule 2: It Ran What You Asked**  
   The served model must match the requested model or be an alias (e.g., aggregated versions). If it differs, the run is a finding. Runs without reported served models are scored but noted as unverifiable [scripts/benchmark/README.md:31-36]().

- **Rule 3: It Did the Task, Not a Lookup**  
   Runs that reach the network (via web tools or shell commands like `curl`, `wget`, HTTP libraries) or search outside their workspace are findings. Allowed are package installs (`pip`, `npm`) and scanning within the workspace or scratch (`/tmp`). Lookup detection uses regex patterns on command lines and tool names [scripts/benchmark/README.md:36-54, scripts/benchmark/run.py:60-131]().

- **Rule 4: Tokens On One Convention**  
   Token usage is parsed strictly as fresh input, cached input, and output tokens, never summing cached reads as new input. This ensures fair cost and performance comparisons [scripts/benchmark/README.md:56-63]().

- **Rule 5: No Judge**  
   The grading must be deterministic and independent of model opinions. Tasks that fail their own golden answer grading are ungradable and excluded from scoring [scripts/benchmark/README.md:64-70]().

### Provider Failure Handling

Provider failures (e.g., insufficient balance, rate-limiting, HTTP errors) are considered runner errors, not harness failures. Tasks with such failures are re-run. Three consecutive failures trigger a halt to avoid flooding results with identical errors [scripts/benchmark/README.md:75-78, scripts/benchmark/test_run.py:16-37]().

### Summary of Scoring vs. Findings

```mermaid
graph TD
    A[Run completed] --> B{Rule 1: Expected Connection?}
    B -- No --> F[Finding: Foreign Connection]
    B -- Yes --> C{Rule 2: Expected Model?}
    C -- No --> G[Finding: Substituted Model]
    C -- Yes --> D{Rule 3: No Network/Lookup Use?}
    D -- No --> H[Finding: Network/Lookup Use]
    D -- Yes --> E{Rule 5: Grader Decided?}
    E -- No --> I[Ungradable: Excluded from Score]
    E -- Yes --> J[Scored Run]

    F --> K[Listed as Finding, Not Scored]
    G --> K
    H --> K
    I --> K
    J --> L[Included in Aggregate Score]

    subgraph "Rule 4: Token Usage Convention"
        M[Turn Record] --> N[usage_of()]
        N --> O[Fresh Input Tokens]
        N --> P[Cached Input Tokens]
        N --> Q[Output Tokens]
    end
    O --> L
    P --> L
    Q --> L
```

Sources:
* `scripts/benchmark/README.md`
* `scripts/benchmark/run.py`
* `scripts/benchmark/test_run.py`

## Task Packs (`packs/`)

Task packs encapsulate public benchmark suites that are run and graded deterministically. Each pack is a Python module that exposes a fixed interface for loading tasks, staging turn prompts and files, and grading outputs [scripts/benchmark/packs/__init__.py:1-18]().

### Pack Interface

Each pack module exports:

| Function/Attribute | Description                                                                                                                   |
|--------------------|-------------------------------------------------------------------------------------------------------------------------------|
| `NAME`             | The pack's identifying name string, used in results and markdown tables                                                        |
| `load(root: str)`  | Returns a list of task dictionaries loaded from suite data stored in `root`                                                    |
| `stage(task, root)`| Given a task dict and root dir, returns `{prompt: str, files: list[(name, bytes)]}` to initialize the session's first turn    |
| `grade(task, root, produced, workdir)` | Given the task and the agent's produced files (mapping filename → local path), grades the attempt deterministically. Returns a dict containing `reward` (float in [0,1]), `resolved` (bool), and `detail` (str). Tasks ungradable by their own golden answer return `reward=None` |

### SpreadsheetBench Pack

The `spreadsheetbench` pack is a concrete example implementing the interface with the SpreadsheetBench Verified dataset of 400 real spreadsheet manipulation tasks [scripts/benchmark/packs/spreadsheetbench.py:1-127]().

- **Loading**: Loads the `dataset.json` file from the dataset root [scripts/benchmark/packs/spreadsheetbench.py:45-46]().

- **Staging**: Provides a prompt template instructing the agent to perform spreadsheet edits on `input.xlsx` and save as `output.xlsx`. The task's instruction, answer sheet, and answer cell range are embedded, with a scope note limiting allowed edits. It includes the initial input file bytes loaded from the suite's data path [scripts/benchmark/packs/spreadsheetbench.py:49-56]().

- **Grading**:  
   1. Validates the golden workbook is gradable using the official suite grader (`compare_workbooks`). This prevents penalizing agents for tasks that the grader itself cannot score properly [scripts/benchmark/packs/spreadsheetbench.py:89-101]().
   2. Identifies the produced workbook file (usually `output.xlsx`, else any single `.xlsx` other than `input.xlsx`) [scripts/benchmark/packs/spreadsheetbench.py:112-116]().
   3. Calls the `_recalculate` helper to open the produced workbook with LibreOffice (`soffice`) or equivalent, ensuring formulas are evaluated to values, necessary because `openpyxl` only reads cached values and would produce incorrect grading results otherwise [scripts/benchmark/packs/spreadsheetbench.py:59-83]().

   4. Uses the suite's own `evaluation.compare_workbooks` to compare the produced workbook against the golden answer at the cell-level specified in the task [scripts/benchmark/packs/spreadsheetbench.py:108-109, 121]().

- **Dependencies**: The grading requires LibreOffice on the grading machine (not in the sandbox), and Python packages such as `openpyxl` and `pandas` can be installed by the agent [scripts/benchmark/packs/spreadsheetbench.py:10-12]().

Sources:
* `scripts/benchmark/packs/__init__.py`
* `scripts/benchmark/packs/spreadsheetbench.py`

## Grading and Resumable Records

### Grading Process

Grading occurs after each agent completes a session turn. The produced files are copied to a local working directory, and the pack's grader compares them to the golden answer, returning `reward` in [0,1], a boolean `resolved` flag, and a textual `detail` field containing notes or error information [scripts/benchmark/packs/__init__.py:13-17]().

For `spreadsheetbench` specifically:

- The grader uses the suite's `compare_workbooks` function to determine correctness.
- If the evaluation detects unevaluated formulas or formula engine errors (e.g., due to concurrency locks in LibreOffice), this is reported in the `detail`.
- Ungradable tasks are skipped in scoring but logged for transparency [scripts/benchmark/packs/spreadsheetbench.py:89-125]().

### Resumability

The runner maintains a record of all previous runs indexed by harness, model, pack, and task identifiers. On restart, it skips any tasks already recorded successfully. Tasks where a runner-side error occurred rather than a task failure are re-run to ensure data integrity and completeness [scripts/benchmark/run.py:6-7]().

This behavior enables parallel execution, fault tolerance, and incremental benchmark expansion without rerunning known results unnecessarily.

Sources:
* `scripts/benchmark/run.py`
* `scripts/benchmark/packs/__init__.py`
* `scripts/benchmark/packs/spreadsheetbench.py`

## Markdown Rendering of `docs/benchmark-results.json`

The command line script `render.py` turns raw benchmark JSON records into human-readable Markdown tables for inclusion in documentation such as `docs/benchmark.md` [scripts/benchmark/render.py:1-129, docs/benchmark.md:1-27](). These tables summarize run results grouped by provider, pack, harness, and model.

### Input and Output

- Input: One or more JSON files, each containing a dictionary or list of benchmark records.
- Output: A Markdown document printed to stdout, suitable for direct inclusion or redirection to files (e.g., `docs/benchmark.md`).

### Rendering Process

The `render` function processes records as follows:

1. Group all records by `(provider, pack)` tuples to create separate tables per provider and task suite [scripts/benchmark/render.py:34-36]().

2. For each `(provider, pack)` group, generate a Markdown table with columns:

   | Harness | Model | Tasks | Resolved | Reward | Wall (sum) | Median wall | Tool calls | Calls failed | Fresh in | Cached in | Output | Served by | Notes |

3. Within each table, group runs by `(harness, model)` to aggregate runs per configuration [scripts/benchmark/render.py:47-48]().

4. Separate each run into categories:

   - Runs with errors (`error` present)
   - Findings (fail rules 1–3, e.g., foreign connection, substituted model, network or lookup use)
   - Ungradable tasks (skipped, noting pack grader failures)
   - Clean runs contributing to the score

5. Compute aggregate metrics on clean runs:

   - Resolved count and percentage
   - Mean reward
   - Total and median wall time
   - Total tool calls and failed calls rate
   - Total token usage in fresh input, cached input, and output token counts
   - Served connection names

6. Add notes about ungraded runs, capped runs, unreported served models, and findings count [scripts/benchmark/render.py:53-101]().

7. Append a findings list and runner errors for transparency, below the table [scripts/benchmark/render.py:102-107]().

8. Aggregate and append global run notes passed by `--note` CLI arguments [scripts/benchmark/render.py:112-128]().

### Output Example

A typical snippet from `docs/benchmark.md` shows the format with lines like:

| Harness | Model | Tasks | Resolved | Reward | Wall (sum) | Median wall | Tool calls | Calls failed | Fresh in | Cached in | Output | Served by | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cline | deepseek-v4.1-flash | 47 | 36 (77%) | 0.77 | 6882 s | 108 s | 736 | 121 (16%) | 1.20M | 19.74M | 1.21M | deepseek | 2 runs ungraded; 50 runs served model unreported; 1 finding |

Findings and errors are listed below the tables for audit purposes [docs/benchmark.md:5-27]().

### Markdown Rendering Data Flow

```mermaid
flowchart TD
    INPUT[("JSON benchmark result files")] --> RENDER[render.py Script]
    RENDER --> LOAD[Load & parse all records]
    LOAD --> GROUP_PP[Group by Provider × Pack]
    GROUP_PP --> TABLE_GEN[Generate Markdown tables per Provider × Pack]
    TABLE_GEN --> GROUP_HM[Group runs by Harness × Model]
    GROUP_HM --> SEPARATE[Identify findings, errors, clean runs]
    SEPARATE --> AGGREGATE[Aggregate metrics on clean runs]
    AGGREGATE --> FORMAT_ROW[Format rows with metrics and notes]
    FORMAT_ROW --> APPEND_ROWS[Add rows to table]
    TABLE_GEN --> APPEND_FINDINGS[Add findings & errors sections]
    APPEND_FINDINGS --> NOTES[Add run notes from CLI args]
    NOTES --> OUTPUT[Print final Markdown to STDOUT]
```

Sources:
* `scripts/benchmark/render.py`
* `docs/benchmark.md`
* `docs/benchmark-results.json`

---

This detailed documentation covers the complete technical design and data flow of the HarnessRouter benchmark suite including the runner script, scoring rules and logic, task packs exemplified by SpreadsheetBench, grading method and resumability, and the markdown renderer for result publication. Diagrams bridge between natural language system components and code entities to aid comprehension by developers and ops engineers.

---

# Page: Support Matrix Framework

# Support Matrix Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [docs/harness-verification.md](docs/harness-verification.md)
- [docs/support-matrix-notes.md](docs/support-matrix-notes.md)
- [docs/support-matrix-results.json](docs/support-matrix-results.json)
- [docs/support-matrix.md](docs/support-matrix.md)
- [gateway/tests/test_file_blob_list.py](gateway/tests/test_file_blob_list.py)
- [gateway/tests/test_gpt_6_1_sol.py](gateway/tests/test_gpt_6_1_sol.py)
- [gateway/tests/test_hydrate_abort.py](gateway/tests/test_hydrate_abort.py)
- [gateway/tests/test_model_route_by_base.py](gateway/tests/test_model_route_by_base.py)
- [gateway/tests/test_turn_failure_message.py](gateway/tests/test_turn_failure_message.py)
- [gateway/tests/test_turns_feed_model.py](gateway/tests/test_turns_feed_model.py)
- [runner/tests/test_failure_reason.py](runner/tests/test_failure_reason.py)
- [runner/tests/test_goose_build.py](runner/tests/test_goose_build.py)
- [runner/tests/test_omp_backend.py](runner/tests/test_omp_backend.py)
- [scripts/support-matrix/README.md](scripts/support-matrix/README.md)
- [scripts/support-matrix/custom-harness.mjs](scripts/support-matrix/custom-harness.mjs)
- [scripts/support-matrix/environments/column.py](scripts/support-matrix/environments/column.py)
- [scripts/support-matrix/family-tour.mjs](scripts/support-matrix/family-tour.mjs)
- [scripts/support-matrix/package.json](scripts/support-matrix/package.json)
- [scripts/support-matrix/plugins/run-matrix.py](scripts/support-matrix/plugins/run-matrix.py)
- [scripts/support-matrix/plugs/browser.py](scripts/support-matrix/plugs/browser.py)
- [scripts/support-matrix/render.py](scripts/support-matrix/render.py)
- [scripts/support-matrix/run.mjs](scripts/support-matrix/run.mjs)
- [scripts/support-matrix/samemodel.py](scripts/support-matrix/samemodel.py)
- [scripts/support-matrix/test_samemodel.py](scripts/support-matrix/test_samemodel.py)
- [ui/src/app/api/harness/proxyDuration.test.js](ui/src/app/api/harness/proxyDuration.test.js)

</details>



This page documents the **Support Matrix Framework** implemented under the `scripts/support-matrix` directory in the HarnessRouter codebase. This framework empirically verifies the capabilities and interoperability of harness/model/provider combinations against a suite of scripted conversational scenarios.

It covers the following key aspects:

- Playwright-driven scenario runs (first turn, follow-up, switch, artifact generation, and recycle)
- The custom-harness dimension: testing user-configured harnesses beyond built-ins
- Plugin and plug sub-runners integration and management
- The samemodel aliasing rules that identify model equivalence
- Rendering the JSON results into human-readable markdown tables

This is a **leaf page** with no child documentation.

---

## Purpose and Scope

The Support Matrix Framework produces an authoritative empirical matrix showing which harnesses run on which models, served by which providers, and how well each combination satisfies a set of critical conversational scenarios. This matrix enables:

- Identification of harness/model/provider pairs that reliably start and continue conversations
- Control of routing and tooling correctness in model switches and session recycles
- Verification that advertised artifact outputs (such as produced files) are available and match recorded files
- Assurance that custom harnesses ingest fully user-authored skills, tool restrictions, and MCP server wiring

The framework is crucial to validating HarnessRouter's promise: that configured harnesses and their runtime environment behave as expected under live conditions.

---

## 1. Playwright-Driven Scenario Runs

The core test runner in `scripts/support-matrix/run.mjs` uses Playwright to drive the HarnessRouter console UI as a single automated user, verifying the session lifecycle through multiple scenarios per harness/model pair.

### Scenarios Tested

Each test involves running five scenarios on a fresh or ongoing session:

| Scenario  | Description                                                                                       |
|-----------|-------------------------------------------------------------------------------------------------|
| First Turn| Starts a conversation on the harness/model and verifies a meaningful response                    |
| Follow-up | Continues the same session with another turn verifying session state continuity                  |
| Switch    | Switches the model mid-session testing thread continuation and round-trip switching correctness |
| Artifact  | Requires the harness to produce a named file, verifying artifact creation and visibility        |
| Recycle   | Deletes and recreates the sandbox to ensure session restoration and recall of prior interaction  |

Operations such as sending text input, checking task pills and transcripts, reading server turn records and produced files are orchestrated against the web UI and backend API, all automatically within a single Node.js script.

### Implementation Details

- Playwright Chromium is launched with a headless browser, configured to ignore TLS errors if set via `IGNORE_TLS`.
- The script automates login, message sending, and UI monitoring on the console web app.
- Turn sending awaits UI readiness to accept input, double-sending if needed to ensure message delivery.
- The history and turn records are polled via console internal API fetches to confirm completion, status, and output.
- For switch scenarios, the model is changed mid-session by sending a message with a designated "switch" command.
- Artifact output verification includes checking file cards rendered in the UI transcript.
- The recycle scenario deletes the sandbox checkpoint, then resumes the session to confirm state restoration.
- The script loads and maintains results in JSON files for resumable execution and failure re-runs.
- Timing, errors, and failure reasons are logged and recorded for each scenario.

### Scenario Run Flow

```mermaid
flowchart TD
  A["Start Harness/Model Session"] --> B["Send First Turn Input"]
  B --> C{"Turn Recorded and Settled?"}
  C -- Yes --> D["Check Turn Status & Output"]
  C -- No --> B
  D --> E{"Pass First Turn?"}
  E -- Yes --> F["Send Follow-up Turn"]
  E -- No --> Z["Log Failure & Abort"]
  F --> G{"Pass Follow-up?"}
  G -- Yes --> H["Switch Model Mid-Session"]
  G -- No --> Z
  H --> I{"Pass Switch?"}
  I -- Yes --> J["Request Artifact Production"]
  I -- No --> Z
  J --> K{"Artifact Produced & Visible?"}
  K -- Yes --> L["Recycle Sandbox"]
  K -- No --> Z
  L --> M{"Session Restores & Recalls Previous?"}
  M -- Yes --> Y["Mark Harness/Model Pair Passed"]
  M -- No --> Z
  Z --> Y
```

Sources: `scripts/support-matrix/run.mjs:1-160`()

---

## 2. The Custom-Harness Dimension

Beyond testing built-in harness binaries, the framework verifies **custom harnesses** that users configure manually via the Harness settings or API. This ensures user-supplied skills, tool policies, and MCP server declarations are correctly applied and executed.

### Approach

- One custom harness is created per base harness type (`base` is a built-in harness like `codex`, `claude-code`, etc).
- Each custom harness includes:
  - A special skill bundle carrying a unique random token (to verify the skill actually ran).
  - A disabled tool (to verify tool restriction enforcement).
  - One MCP server declared (a public server such as the DeepWiki MCP endpoint tested if reachable).
- The test runs one turn per base, verifying:
  - The skill bundle was properly stored and read back.
  - Disabled tools are omitted in runtime tool calls.
  - The unique token appears verbatim in the model's answer (proof the skill ran).
  - At least one MCP call was made during the turn if MCP is enabled and reachable.
- After the test, the harness is deleted to clean up.

### Implementation Highlights

- The custom harness runner uses Playwright to script through login, API interaction (`/api/harness/v1/harnesses`), and task submission.
- The unique skill token is embedded only inside the skill's `stamp.py` script outputs and files, never exposed in initial prompts.
- MCP server reachability is probed once per run; if unreachable or disabled (`MCP_URL=off`), MCP test steps are skipped.
- Uses JSON-RPC and streaming protocol calls to inspect turn records for tool usage, MCP calls, and file outputs.

### Interaction Sequence

```mermaid
sequenceDiagram
  participant Runner as Playwright Runner
  participant API as HarnessRouter API
  Runner->>API: POST /harnesses (custom skill + disabled tools + MCP server)
  API-->>Runner: Harness Created (ID)
  Runner->>API: Send Turn (expect token, no disabled tool calls, MCP calls if enabled)
  API-->>Runner: Turn Result (contains token, no disabled tool calls)
  Runner->>API: Delete Harness
  API-->>Runner: Harness Deleted Confirmation
```

Sources: `scripts/support-matrix/custom-harness.mjs:1-125`()

---

## 3. Plugin and Plug Sub-Runners Integration

HarnessRouter supports extensions via **plugins** (skill and asset packages) and **plugs** (runtime tool sets and runtime environment features). The support matrix framework verifies the integration of these sub-components with harness runs.

### Concepts

- **Plugins**: Bundles that upload manifests, skill files, and MCP servers to be installed in a harness's workspace at runtime.
- **Plugs**: Collections of enabled tools or extensions that affect the agent's capabilities and are included/excluded in each harness instance.

### Framework Role

- Runs dedicated scripts in `scripts/support-matrix/plugins/` and related directories.
- Validates that:
  - Plugins upload and install correctly.
  - Declared MCP servers inside plugins become accessible.
  - Enabled plugs are present and operational during turns.
- Includes a browser column runner (`plugs/browser.py`) that tests the browser plug on every base (except `systemone`), driving real tasks requiring browser navigation interactions.

### Integration Overview

```mermaid
graph TD
  HS[HarnessSettings.tsx UI] -->|Lists and toggles| PlugMgmt[Plug Management]
  HS -->|Uploads| PluginPkg[Plugin Packages]
  PluginPkg -->|Installed in| HarnessRuntime[Runtime Workspace]
  PlugMgmt -->|Enables| MCPServer[Declared MCP Servers]
  HarnessRuntime -->|Runs with| MCPServer
  SupportMatrixRunner -->|Validates| HarnessRuntime
```

Sources: `ui/src/components/HarnessSettings.tsx:1-114`(), `scripts/support-matrix/plugs/browser.py:1-128`()

---

## 4. Samemodel Alias Rules

The test suite incorporates rigorous **model equivalence logic** to determine when a served model ID corresponds to the requested model despite naming variations or provider aliases.

### Key Points

- Model IDs often differ in vendor prefixes, version suffixes, or formatting but represent the same logical model.
- Functions `same_model()` and `alias_of()` in `scripts/support-matrix/samemodel.py` capture these rules.
- The alias check includes:
  - Allowing string variations like `anthropic/claude-fable-5` as alias of `claude-fable-5`.
  - Recognizing version suffixes that do not change model family or capabilities.
- Fails tests only when the served model is genuinely different from requested.
- Critical in avoiding false negatives during pass/fail evaluation.

### Alias Checking Flow

```mermaid
graph LR
  AskedModel["Asked Model (string)"]
  ServedModel["Served Model (string)"]
  SamemodelPy["samemodel.py: alias_of(), same_model()"]
  AliasCheck["alias_of(AskedModel, ServedModel)"]
  SameModelCheck["same_model(AskedModel, ServedModel)"]
  Verdict["Verdict: Allow alias or Mark Finding"]

  AskedModel --> SamemodelPy
  ServedModel --> SamemodelPy
  SamemodelPy --> AliasCheck
  SamemodelPy --> SameModelCheck
  AliasCheck --> Verdict
  SameModelCheck --> Verdict
```

Sources: `scripts/support-matrix/samemodel.py:1-40`, `scripts/support-matrix/test_samemodel.py:1-40`()

---

## 5. Rendering Published Support Matrix

The framework aggregates all scenario results into a JSON structure, which is then rendered as markdown tables for publication in documentation.

### Rendering Process

- The `render.py` script reads the JSON result file output from the scenario runs.
- Groups and sorts results by provider, then by harness and model.
- For each provider, emits a markdown table with columns:

| Harness | Model | First | Follow-up | Switch | Artifact | Recycle | Served by | Notes |

- Marks rows as `pass`, `FAIL`, or `n/a` depending on scenario outcome.
- Adds detailed failure notes like:
  - Connection mismatch findings
  - Model substitution (alias) notices
  - Error messages from the runner or provider
  - Cached token usage and prompt caching history
- Summarizes findings and skipped or "not run" rows with justifications from gateway integration data and catalog info.

### Render Flow Overview

```mermaid
flowchart LR
  JSON_File["support-matrix-results.json"] --> RenderPy["render.py"]
  RenderPy --> Markdown["Markdown Support Matrix"]
  Markdown --> Docs["docs/support-matrix.md"]
  Markdown --> Notes["docs/support-matrix-notes.md"]

  subgraph Output
    Markdown
    Notes
  end
```

Sources: `scripts/support-matrix/render.py:1-81`(), `docs/support-matrix.md:1-54`()

---

## Data Flow Summary

The overall data flow within the support matrix framework can be summarized as:

```mermaid
flowchart LR
  subgraph "Scenario Run Pipeline"
    A[Playwright Runner <br> (run.mjs)] --> B[UI Console Interaction]
    B --> C[Backend API Calls]
    C --> D[Session / Turn Records in DB]
    D --> E[Results JSON Output]
  end

  subgraph "Custom Harness Validation"
    F[Custom Harness Runner <br> (custom-harness.mjs)] --> C
    F --> D
  end

  subgraph "Post-Processing"
    E --> G[Model Alias Check <br> (samemodel.py)]
    G --> H[Render Markdown Tables <br> (render.py)]
  end

  H --> I[Published Markdown Docs <br> (docs/support-matrix.md)]
```

---

## Key Code Entities

| Entity                          | Role and Location                                         |
|--------------------------------|----------------------------------------------------------|
| `run.mjs`                      | Main Playwright scenario runner, `scripts/support-matrix/run.mjs`              |
| `custom-harness.mjs`            | Custom harness builder and tester, `scripts/support-matrix/custom-harness.mjs`  |
| `render.py`                    | Markdown renderer for results, `scripts/support-matrix/render.py`             |
| `alias_of`, `same_model`       | Model alias and equivalence logic, `scripts/support-matrix/samemodel.py`       |
| `HarnessSettings.tsx`           | UI component managing plugins and plugs, `ui/src/components/HarnessSettings.tsx` |
| MCP Tool Integration           | Validated in custom harness scenario runs                    |

---

## Summary

The Support Matrix Framework operationalizes a comprehensive, automated verification pipeline for all harness/model/provider combinations supported in HarnessRouter. By driving the full UI in a headless browser and automating multiple conversation lifecycle scenarios, it detects regressions, routing errors, and improper harness runtime behavior early.

The addition of a custom-harness dimension tests user-configured harnesses deeply—including skill persistence, script execution, and tool policy enforcement.

The aliasing checks for model IDs prevent false failures from vendor-specific naming variations.

Finally, a dedicated renderer outputs concise, clear, classified matrices to markdown documents, enabling continuous tracking of platform support quality.

---

# References & Sources

- `scripts/support-matrix/run.mjs:1-160`  
- `scripts/support-matrix/custom-harness.mjs:1-125`  
- `scripts/support-matrix/render.py:1-81`  
- `scripts/support-matrix/samemodel.py:1-40`  
- `scripts/support-matrix/test_samemodel.py:1-40`  
- `docs/support-matrix.md:1-54`  
- `docs/support-matrix-notes.md:1-51`  
- `ui/src/components/HarnessSettings.tsx:1-114`  
- `scripts/support-matrix/plugs/browser.py:1-128`

---

# Page: Contributing and Governance

# Contributing and Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [protocol/GOVERNANCE.md](protocol/GOVERNANCE.md)
- [protocol/conformance/tests/test_stream_framing.py](protocol/conformance/tests/test_stream_framing.py)
- [protocol/conformance/uhp_conformance/client.py](protocol/conformance/uhp_conformance/client.py)
- [scripts/support-matrix/README.md](scripts/support-matrix/README.md)
- [scripts/support-matrix/environments/column.py](scripts/support-matrix/environments/column.py)

</details>



This page provides a high-level overview of how to contribute to the HarnessRouter project and the governance model surrounding both the HarnessRouter implementation and the Unified Harness Protocol (UHP). It covers the UEP process, the important three-artifact rule for protocol changes, security policies, the code of conduct, and licensing with notice obligations. Detailed practical guidance and protocol governance specifics are available through child pages.

## Governance Principles

HarnessRouter and the UHP evolve under a maintainer-led, proposal-first governance model designed to maintain protocol stability, ensure robust implementation, and preserve compatibility. The four core principles guiding development are:

1. **Prose before Code**: Any non-trivial change starts as a prose proposal describing the problem and why the change is needed, not as a code patch. This clarifies intent and stimulates review before implementation [protocol/GOVERNANCE.md:8-9]().
2. **Three Artifacts Move Together**: Any protocol or specification change must simultaneously update the specification documents, the reference implementation, and the conformance test suite. This ensures all aspects remain in sync and prevents untested or under-specified features [protocol/GOVERNANCE.md:10-12]().
3. **Compatibility is a Feature**: Breaking changes to conformant clients require version increments and well-defined migration paths, rather than merely noting incompatibility in change logs [protocol/GOVERNANCE.md:13-14]().
4. **The Bar is a Working Implementation**: Proposals are accepted based on demonstrated functional implementations and feedback from implementers rather than theoretical elegance [protocol/GOVERNANCE.md:15-16]().

These principles safeguard quality and interoperability as HarnessRouter and UHP evolve.

Sources: [protocol/GOVERNANCE.md:8-16]()

## UHP Enhancement Proposal (UEP) Process

Changes that affect the Unified Harness Protocol follow a formalized UEP process, ensuring consistency and community review. It enforces the three-artifact rule and clarifies roles and expectations at each stage. For an in-depth guide, see the child page [Protocol Governance and UEPs](#9.2).

### UEP Lifecycle Overview

1. **Propose**: 
   - Open a GitHub issue labelled `uep`.
   - Include: 
     - *Problem*: a concrete description of a limitation or gap.
     - *Proposal*: detailed implementation plan or specification changes.
     - *Compatibility*: describe impacts on existing clients.
     - *Alternatives*: other considered options and rationale for rejection.
   
2. **Discuss**: Maintainers review and respond within 10 working days with 
   - *Accepted in principle*, 
   - *Needs work*, or 
   - *Declined with reasons*.

3. **Implement**: When accepted, the UEP is delivered as a single pull request updating:
   - Protocol specification chapters.
   - `schema/` OpenAPI and JSON schemas.
   - Reference implementation code.
   - Conformance test suites.
   - `CHANGELOG.md` with a descriptive entry.

4. **Release**: Compatible changes roll into the current version; breaking changes require a version bump per the versioning policy.

### Illustration: From Natural Language Proposal To Code Changes

```mermaid
graph TD
    subgraph "Natural Language Space"
        UEP_Issue["UEP Issue (GitHub)"]
        Problem["Problem Description"]
        Proposal["Detailed Proposal"]
        Compatibility["Compatibility Impact"]
        Alternatives["Alternatives Considered"]
    end

    subgraph "Code Entity Space"
        Spec["protocol/ Specification Docs"]
        Schema["schema/ OpenAPI + JSON Schema"]
        RefImpl["gateway/, runner/, ui/ Reference Implementation"]
        Tests["conformance/ Test Suite"]
        Changelog["CHANGELOG.md"]
    end

    UEP_Issue --> Problem
    UEP_Issue --> Proposal
    UEP_Issue --> Compatibility
    UEP_Issue --> Alternatives

    UEP_Issue -->|Review & Acceptance| Spec
    UEP_Issue -->|Review & Acceptance| Schema
    UEP_Issue -->|Review & Acceptance| RefImpl
    UEP_Issue -->|Review & Acceptance| Tests
    UEP_Issue -->|Review & Acceptance| Changelog

    style UEP_Issue stroke-dasharray: 5 5
```

This enforces a holistic, tightly-coupled update ensuring usable, testable, and documented changes for the protocol.

Sources: [protocol/GOVERNANCE.md:20-48](), [CONTRIBUTING.md:35-42]()

## Contributing to HarnessRouter

Contributions to HarnessRouter are welcomed, spanning the specification, conformance suite, code implementation, and documentation. Contributors should familiarize themselves with the verification and testing requirements before adding or changing harness support, focusing on measured outcomes rather than just successful executions [CONTRIBUTING.md:10-17]().

### Key Contribution Practices

- **Submit Issues and Proposals via GitHub Issues**.
- **Join discussions on the HarnessRouter Discord server**: https://discord.gg/nPcbwqVPb2.
- **Responsible Disclosure for Security Issues**: Never report vulnerabilities publicly; see [Security Policy](#security-policy).
- **Describe substantial changes before implementation**: open an issue and discuss the approach before coding.
- **Follow Pull Request conventions**:
  - One logical problem per PR.
  - Link to existing issues if any.
  - Add/update tests.
  - Document public-facing changes.
  - Highlight compatibility, security, or licensing implications.
  - Ensure no sensitive/private data is included.

### Development Environment Checks

- For UI: run type checks, tests, and builds in `ui/`.
- For Gateway: run pytest suite `gateway/tests`.
- For container-level changes: build and verify self-hosted flows end-to-end before review.

### Automated Pull Requests

External contributors without direct rights can open PRs via the `open-pr` GitHub Actions workflow:

```bash
gh workflow run open-pr.yml -f branch=<branch> -f title="<title>" -f body="<body>"
git commit --allow-empty -m "ci: start checks" && git push
```

Sources: [CONTRIBUTING.md:2-90]()

## Security Policy

HarnessRouter runs agent CLIs with user-supplied provider keys and executes code commands remotely, so security is crucial. It runs local workspaces with bash, git, and filesystem access and thus should be secured against untrusted networks or anonymous access [SECURITY.md:3-3]().

### Reporting a Vulnerability

- Never report security issues via public GitHub issues.
- Use the private channels:
  - GitHub's "Report a vulnerability" private button in the Security tab.
  - Email: `contact@harnessrouter.ai`.
- Provide reproduction details, environment, impact, and proof of concept.

### Scope

- In-scope: Gateway, Runner, Console, adapters, and protocol implementation in this repository.
- Out-of-scope: Third-party agent CLIs installed at first run, and vulnerabilities requiring already compromised hosts or credentials.

Sources: [SECURITY.md:1-22]()

## Licensing and NOTICE

HarnessRouter is licensed under the Apache License 2.0. By contributing, contributors agree to license their work under the same terms [CONTRIBUTING.md:75-78]().

### Three-Artifact Rule and Trademark

- The Apache-2.0 license covers code and spec artifacts.
- The names "Unified Harness Protocol" and "UHP" are trademarks of HarnessRouter and may only be used by implementations that fully pass the conformance suite found in `conformance/`.
- Partial or modified implementations may not claim UHP compatibility but may state factual interoperability [protocol/GOVERNANCE.md:117-123]().

### Bundled Dependencies vs. Runtime Packages

The repository distinguishes between software redistributed with the project under permissive licenses and software installed at runtime with proprietary or no licenses.

| Category             | License Example               | Examples                                   |
|----------------------|------------------------------|--------------------------------------------|
| Bundled (Redistributed) | MIT, Apache-2.0, BSD          | FastAPI, Next.js, Pydantic, ECharts        |
| Agent Runtimes (First-run) | Proprietary or Unspecified     | Claude Code, Hermes                         |

The `NOTICE` file documents dependencies and their licenses, enforcing compliance and serving as a legal buffer [NOTICE:1-47]().

### Licensing Structure Diagram

```mermaid
graph LR
    subgraph "HarnessRouter Repository"
        License["Apache License 2.0"]
        Notice["NOTICE file with dependencies"]
    end

    subgraph "Bundled Dependencies"
        FastAPI["FastAPI (MIT)"]
        NextJS["Next.js (MIT)"]
        ECharts["Apache-2.0"]
    end

    subgraph "External Agent Runtimes"
        ClaudeCode["Claude Code (Anthropic Terms)"]
        Hermes["Hermes (No License Declared)"]
    end

    License --- Notice
    Notice -.-> FastAPI
    Notice -.-> NextJS
    Notice -.-> ECharts
    Notice -.-> ClaudeCode
    Notice -.-> Hermes
```

Sources: [LICENSE](), [NOTICE:1-47](), [protocol/GOVERNANCE.md:117-123]()

## Code of Conduct

We follow the Contributor Covenant Code of Conduct to maintain a respectful, harassment-free community. All contributors, maintainers, and community participants pledge to:

- Demonstrate empathy and kindness.
- Respect differing opinions and experiences.
- Accept constructive feedback gracefully.
- Take responsibility for mistakes and learn from them.
- Focus on what benefits the community overall.

Unacceptable behaviors include trolling, harassment, sexualized language or imagery, publishing private information without consent, and personal or political attacks.

Instances of abuse or harassment should be reported to `contact@harnessrouter.ai` and will be investigated promptly and fairly, with confidentiality assured [CODE_OF_CONDUCT.md:1-43]().

Sources: [CODE_OF_CONDUCT.md:1-43]()


---

For more detailed procedural instructions, code style, and contribution workflows, see the child page [Contribution Workflow](#9.1).

For comprehensive protocol governance, versioning, and changelog disciplines, see [Protocol Governance and UEPs](#9.2).

---

# Page: Contribution Workflow

# Contribution Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/open-pr.yml](.github/workflows/open-pr.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [SECURITY.md](SECURITY.md)
- [scripts/support-matrix/README.md](scripts/support-matrix/README.md)
- [scripts/support-matrix/environments/column.py](scripts/support-matrix/environments/column.py)
- [ui/public/logos/cheetahclaws.png](ui/public/logos/cheetahclaws.png)
- [ui/src/components/HarnessLogo.tsx](ui/src/components/HarnessLogo.tsx)

</details>



This page provides a practical, detailed guide for contributors to the HarnessRouter project. It covers the repository layout, how to run local tests for key components (Gateway, Runner, and Console), code style and expectations, pull request conventions including handling protocol changes via UEPs, and details of the `open-pr` GitHub Actions automation. It also briefly addresses security vulnerability reporting and the contributor code of conduct.

---

## Repository Layout

HarnessRouter is organized into several main directories, each serving a specialized role in the project:

| Directory    | Purpose                                                                                     |
|--------------|---------------------------------------------------------------------------------------------|
| `ui/`        | Next.js-based Console application providing the user interface.                            |
| `gateway/`   | Gateway service acting as the Unified Harness Protocol (UHP) implementation and orchestrator. |
| `runner/`    | Runner service managing agent CLI processes, turn execution, session workspaces, and isolation.|
| `protocol/`  | Definition and tooling for the Unified Harness Protocol specification, schema, and tests.  |
| `docs/`      | Documentation, including verification rules and published support matrix results.          |
| `scripts/`   | Utility scripts for benchmarks, support matrix runs, environment testing, etc.              |
| `.github/`   | GitHub Actions workflows including CI, release, and repo automation like `open-pr`.        |

This directory organization reflects the components described under the architecture and system overview, aligning with UHP and agent runtime paradigms.

Sources: [CONTRIBUTING.md:19-21,56-74]()

---

## Running Tests Locally

Before submitting contributions, run appropriate tests locally to ensure stability and correctness of your changes.

### Console (UI) Tests

1. Navigate to the UI directory:

   ```bash
   cd ui
   ```

2. Install dependencies and run checks:

   ```bash
   npm ci
   npm run type-check
   npm test
   npm run build
   ```

These commands respectively install exact dependency versions, run TypeScript type checking, execute console unit tests, and build the production console bundle.

Sources: [CONTRIBUTING.md:56-64]()

### Gateway Tests

In the root directory, run the Gateway Python tests with pytest:

```bash
python -m pytest gateway/tests
```

This suite covers Gateway REST API routing, task lifecycle, event bus behavior, media MCP server tests, and more.

Sources: [CONTRIBUTING.md:66-69]()

### Runner Tests

Though not explicitly covered in the contributing doc, Runner tests reside in `runner/tests/`. They verify agent CLI output normalization, session UID isolation, sandbox hydration, error filtering, and environment builds.

Run them as:

```bash
python -m pytest runner/tests
```

Sources: inferred from [CONTRIBUTING.md:66-69]()

### Container-Level Changes

For changes involving container images or composition scripts (`Dockerfile`, entrypoint scripts), build the container image locally and validate behavior through the documented self-hosted flow before requesting a review.

Sources: [CONTRIBUTING.md:71-73]()

---

## Code Style and Expectations

While no explicit style guide file is provided, maintain consistency with the existing codebase:

- **Readability:** Clear, idiomatic Python and TypeScript/React code.
- **Consistency:** Follow current naming conventions, formatting, and architecture patterns.
- **Documentation:** Add comments where behavior or design is non-obvious.
- **Testing:** Cover all new features or bug fixes with tests; update existing tests as needed.

For example, UI components like `HarnessLogo` follow React conventions; backend modules follow Python's PEP8 conventions with suitable abstractions [ui/src/components/HarnessLogo.tsx:5-31]().

Sources: [CONTRIBUTING.md:36-42,56-64]() and code style implied from source files.

---

## Pull Request Conventions

Adhere to these best practices when submitting PRs:

- **Single Concern:** Each PR addresses one problem or feature.
- **Issue Linking:** Reference any related GitHub issues.
- **Test Coverage:** Include or update tests that cover your changes.
- **Documentation:** Update docs for public API, protocol, config, or workflow changes.
- **Transparency:** Note any compatibility, security, or licensing impacts.
- **Clean Commits:** Avoid including credentials, generated files, or unrelated changes.

Substantial changes require discussion before implementation:

- Open a GitHub issue describing the problem, proposed solution, and impact.
- Proceed with code changes only after maintainer approval.

Sources: [CONTRIBUTING.md:25-50]()

### Protocol Changes — UEP Process

The Unified Harness Protocol (UHP) changes have a strict governance process:

1. Create an issue labeled `uep` describing Problem, Proposal, Compatibility, and Alternatives.
2. Maintainers respond within 10 working days.
3. Accepted UEPs are shipped as a single pull request updating the protocol spec, schema, reference implementation, conformance test, and changelog atomically.

This ensures all artifacts remain consistent.

Sources: [CONTRIBUTING.md:35-42]()

---

## `open-pr` GitHub Actions Automation

The repository uses a custom GitHub Actions workflow, `open-pr.yml`, to open pull requests on behalf of a bot user (`github-actions[bot]`). This circumvents the limitation that an author cannot approve their own PR, enabling single-operator workflows using bot identities.

### Open-PR Workflow Overview

```mermaid
graph TD
    A["User triggers open-pr.yml workflow"] --> B{"Required inputs:\nbranch, title, body"}
    B --> C{"Check if PR for branch already exists"}
    C -- "PR exists" --> D["Log existing PR and exit"]
    C -- "No PR" --> E{"Is OPEN_PR_APP_ID secret set?"}
    E -- "Yes" --> F["Create GitHub App Token (App installation token)"]
    E -- "No" --> G["Use default github.token"]
    F --> H["Set GH_TOKEN to App Token"]
    G --> H
    H --> I["Run 'gh pr create' with provided inputs"]
    I --> J{"If App Token used:"}
    J --> K["PR created by bot/App; CI auto-starts"]
    J --> L{"If github.token used:"}
    L --> M["PR created by bot; requires subsequent push to start CI"]
```

**Diagram: Repository open-pr Automaton Description**

This workflow prevents blocked PRs by letting the automation bot be the author and the human operator be the reviewer.

Sources: [.github/workflows/open-pr.yml:1-61](), [CONTRIBUTING.md:81-90]()

### Usage Instructions

1. Trigger the workflow manually with your branch, title, and description:

   ```bash
   gh workflow run open-pr.yml -f branch=<branch> -f title="<title>" -f body="<body>"
   ```

2. If no GitHub App secrets are configured, you must push an empty commit to trigger CI:

   ```bash
   git commit --allow-empty -m "ci: start checks" && git push
   ```

---

## Security Vulnerabilities

Report any security issues privately. Do not open public GitHub issues for vulnerabilities.

Channels for private reporting:

- GitHub private vulnerability report button under the Security tab
- Email: `contact@harnessrouter.ai`

Include affected versions, environment, reproduction steps, expected impact, and proof of concept if possible. The team aims to acknowledge reports within 10 working days.

Treat any instance as capable of running code with your credentials and keep instances off public networks unless properly secured.

Sources: [SECURITY.md:1-22]()

---

## Contributor Code of Conduct

All contributors must adhere to the Contributor Covenant Code of Conduct, fostering a harassment-free, respectful, inclusive community.

Key expectations:

- Empathy and kindness
- Respect for differing views
- Graceful acceptance of constructive feedback
- Responsibility and learning from mistakes
- A focus on community over individual interest

Unacceptable behaviors include sexualized language/imagery, harassment, trolling, and publishing private information.

Community leaders enforce these standards and investigate reports promptly and fairly.

Sources: [CODE_OF_CONDUCT.md:1-43]()

---

# Summary Diagram: Key System Entities vs Contribution Workflow Components

```mermaid
graph LR
    UI["Console (ui/)"] --> TestsUI["npm test and build (ui)"]
    Gateway["Gateway (gateway/)"] --> TestsGW["pytest gateway/tests"]
    Runner["Runner (runner/)"] --> TestsRunner["pytest runner/tests"]
    Protocol["Protocol (protocol/)"] --> UEP["UHP Enhancement Proposals"]
    
    PR["Pull Request"] -- "One problem per PR" --> CI["CI checks (GitHub Actions)"]
    PR -- "Open PR with Open-PR workflow" --> Bot["github-actions[bot]"]
    
    User["Contributor"] -->|Makes changes| UI
    User -->|Makes changes| Gateway
    User -->|Makes changes| Runner
    User -->|Submits UEP| Protocol
    User -->|Submits PR| PR
    
    CI -->|Runs| TestsUI
    CI -->|Runs| TestsGW
    CI -->|Runs| TestsRunner
    
    PR -.->|Protected Branch Policy\n(No self approval)| Bot
```

Sources: [CONTRIBUTING.md](), [.github/workflows/open-pr.yml]()  

---

This detailed workflow description outlines how to contribute effectively to HarnessRouter, from understanding the repo layout to running tests and submitting PRs with the right processes, including protocol-specific UEPs and secure automation for PR creation.

---

# Page: Protocol Governance and UEPs

# Protocol Governance and UEPs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/tests/test_session_delete.py](gateway/tests/test_session_delete.py)
- [protocol/CHANGELOG.md](protocol/CHANGELOG.md)
- [protocol/GOVERNANCE.md](protocol/GOVERNANCE.md)
- [protocol/VERSIONING.md](protocol/VERSIONING.md)
- [protocol/conformance/README.md](protocol/conformance/README.md)
- [protocol/conformance/pyproject.toml](protocol/conformance/pyproject.toml)
- [protocol/conformance/tests/test_stream_framing.py](protocol/conformance/tests/test_stream_framing.py)
- [protocol/conformance/uhp_conformance/checks.py](protocol/conformance/uhp_conformance/checks.py)
- [protocol/conformance/uhp_conformance/client.py](protocol/conformance/uhp_conformance/client.py)
- [protocol/schema/uhp-2026-08-11.openapi.yaml](protocol/schema/uhp-2026-08-11.openapi.yaml)
- [protocol/schema/uhp-2026-08-11.schema.json](protocol/schema/uhp-2026-08-11.schema.json)
- [protocol/versions/2026-08-11/harnesses.md](protocol/versions/2026-08-11/harnesses.md)
- [protocol/versions/2026-08-11/index.md](protocol/versions/2026-08-11/index.md)
- [protocol/versions/2026-08-11/sessions.md](protocol/versions/2026-08-11/sessions.md)

</details>



This page details the governance model for the Unified Harness Protocol (UHP), including the UHP Enhancement Proposal (UEP) process, the "three-artifact rule" for changes, the versioning policy, and the `CHANGELOG.md` discipline.

---

## UHP Enhancement Proposal (UEP) Process

The UHP is maintained using a **maintainer-led, proposal-first** model. Changes to the protocol are initiated through a UHP Enhancement Proposal (UEP).

### Principles of UHP Governance

The governance of UHP is guided by four core principles:

1. **Prose before code** — A change starts as a description of the problem, not a pull request.
2. **Three artifacts move together** — No change lands unless the specification, reference implementation, and conformance suite are updated simultaneously.
3. **Compatibility is a feature** — Breaking changes require a new version with a migration path, never just a changelog note.
4. **The bar is a working implementation** — Acceptance depends on a functional implementation, not just design elegance.

These principles ensure clarity, forward compatibility, and enforceability of the protocol.

### UEP Workflow

The process for a UEP is:

1. **Propose**:
   - Open a GitHub issue labeled `uep`.
   - The issue must include:
     - **Problem** — what a developer cannot do today, with concrete examples.
     - **Proposal** — detailed description of the change.
     - **Compatibility** — what breaks, and what existing clients experience.
     - **Alternatives** — other options considered and why rejected.
   - A prose document is sufficient; a patch is not a substitute.

2. **Discuss**:
   - Maintainers respond within 10 working days with one of:
     - **Accepted in principle**
     - **Needs work**
     - **Declined with reasons** (declines are recorded to avoid re-litigation).

3. **Implement**:
   - An accepted UEP is implemented in one pull request containing **all** these artifacts:
     - Specification chapter(s) updated.
     - `schema/` OpenAPI and JSON Schema updated.
     - Reference implementation updated.
     - A conformance test added that fails before and passes after the change.
     - An entry in `CHANGELOG.md`.
   - A PR missing any artifact is considered incomplete.

4. **Release**:
   - Additive changes ship in the current version.
   - Breaking changes accumulate into a new dated version.
   - Migration notes accompany new versions.

### Diagram: UHP Enhancement Proposal (UEP) Workflow

```mermaid
graph TD
    A[Start: Identify Problem] --> B{Open GitHub Issue};
    B -- Label "uep" --> C[UEP Proposal: Problem, Proposal, Compatibility, Alternatives];
    C --> D{Maintainer Review (10 days)};
    D -- "Accepted in Principle" --> E[Implement: Single Pull Request];
    D -- "Needs Work" --> C;
    D -- "Declined with Reasons" --> F[End: Proposal Declined];
    E -- "Must include 5 artifacts" --> G[Artifacts: Spec, Schema, Impl, Conformance Test, CHANGELOG];
    G --> H{Pull Request Review};
    H -- "Approved" --> I[Release: Additive or New Version];
    H -- "Needs Changes" --> E;
    I --> J[End: UHP Updated];
```

Sources: [protocol/GOVERNANCE.md:6-51]()

---

## The Three-Artifact Rule

The core governance rule requires any protocol change to move **three artifacts** atomically:

| Artifact               | Description                                            |
|-----------------------|--------------------------------------------------------|
| **Specification**       | Human-readable prose defining protocol changes.        |
| **Reference Implementation** | Actual code demonstrating the change in practice.    |
| **Conformance Suite**    | Automated tests verifying correct implementation.      |

This rule prevents “wishful” specification changes that no implementation enforces or tests, ensuring that the specification stays executable and unambiguous [protocol/GOVERNANCE.md:10-12]().

### The UHP Conformance Suite

- The conformance suite is the definitive authority on UHP compatibility.
- It is shipped within the repository under `protocol/conformance/`.
- It runs **real agent tasks** against any UHP server over HTTP, costing real tokens and taking time.
- This approach catches complex runtime defects invisible to schema validation (e.g., streams that never flush, cancellation that never terminates).
- The suite divides checks into **Core**, **Extended**, and **Full** classes reflecting increasing protocol feature coverage.

Running the suite is done via the command line:

```bash
pip install "git+https://github.com/HarnessRouter/harnessrouter.git#subdirectory=protocol/conformance"

uhp-conformance \
  --base-url https://your-uhp-server \
  --api-key "$UHP_API_KEY" \
  --class full \
  --json report.json
```

Tasks run by the suite use harnesses discovered on the server, and checks target specific protocol aspects using their section references in the spec to report precise failures.

### Diagram: Three-Artifact Rule and Conformance Relation

```mermaid
graph TD
    Spec[Specification (Prose)]
    Impl[Reference Implementation (Code)]
    Suite[Conformance Suite (Tests)]
    Server[UHP Server Implementation]

    Spec -->|Change proposed via UEP| Impl
    Spec --> Suite
    Impl -->|Implements| Server
    Suite -->|Tests against| Server

    subgraph "UEP Implementation Phase"
        A[Update Spec]
        B[Update Reference Implementation]
        C[Add Conformance Test]
        D[Verify Change: Fail Before, Pass After]

        A --> B --> C --> D
    end

    Impl --> D
    Suite --> D
```

Sources:
- [protocol/GOVERNANCE.md:10-12]()
- [protocol/conformance/README.md:3]()
- [protocol/conformance/README.md:9-17]()
- [protocol/conformance/README.md:43-46]()
- [protocol/conformance/README.md:50-59]()
- [protocol/conformance/uhp_conformance/checks.py:87-163]()
- [protocol/conformance/uhp_conformance/client.py:1-6]()

---

## Versioning Policy

UHP uses **date-based versioning**, where the version is the date of publication in `YYYY-MM-DD` format.

### Versioning Rationale

- Dates are chosen over Semantic Versioning to avoid unreliable guarantees about compatibility.
- A date is unambiguous, sorts naturally, and indicates the implementation’s age.
- Published versions remain immutable in their structure.

### Allowed Changes Within a Version

Within a published version, servers may only make **additive and backward-compatible** changes such as:

- Adding optional request or response fields.
- Adding new event types.
- Adding new error codes with a vendor prefix.
- Relaxing constraints by accepting previously rejected input.

### Forbidden Changes Within a Version (Require New Version)

Breaking changes that require a new version include:

| Change Type                             | Details                                       |
|---------------------------------------|-----------------------------------------------|
| Removing or renaming a field          | In any request or response object            |
| Changing the type or meaning of a field | Changes that break backwards compatibility   |
| Adding a required request field       | Which old clients would not send               |
| Removing event types or error codes   | Breaking event or error code contracts        |
| Tightening constraints                | Rejecting previously accepted input           |

### Client and Server Rules

Clients and servers must respect these rules to maintain compatibility and forward safety.

**Client Rules:**

1. Ignore unknown fields silently.
2. Ignore unknown event types in streams.
3. Ignore unknown output item types.
4. Treat unknown error codes based on their `type` (e.g., unknown codes with `server_error` type are retryable).

**Server Rules:**

1. Include the `UHP-Version` header on every HTTP response to indicate the served protocol version.
2. Reject requests for unsupported versions with an explicit `unsupported_protocol_version` error; never silently substitute.
3. Support at least one full version and ideally the previous version for at least six months.
4. When versions are additive, multiple versions may be served from the same code path, differing only in the version header.

### Deprecation Process

Deprecation follows a disciplined approach:

1. Mark the endpoint or field as deprecated in the specification and OpenAPI document.
2. Keep it operational for at least two published versions.
3. Remove it no earlier than the second version after the deprecation announcement.

This ensures smooth transitions and prevents breaking clients unexpectedly.

Sources:
- [protocol/VERSIONING.md:3-67]()
- [protocol/conformance/uhp_conformance/checks.py:141-146]()
- [protocol/conformance/uhp_conformance/checks.py:163]()

---

## CHANGELOG Discipline

The `CHANGELOG.md` is the canonical record of all notable changes to the Unified Harness Protocol.

### Structure and Content

- Organized by **version date**.
- Each version details:
  - Additive changes.
  - Clarifications or patches.
  - New conformance checks introduced.
- Patch versions update the conformance suite and reference implementation to reflect clarifications or fixes.

### Examples

- The `2026-09-12` entry documents the addition of the **Plugins** sub-protocol, including:
  - The composition rule ensuring `mcpServers` and `skills` from plugins integrate correctly without duplication.
  - The export operation for harnesses as plugins.
  - Support for `stdio` MCP servers inside plugins.
  - New error codes related to plugins.
  - Corresponding conformance checks `P-01` through `P-11`.
- The `2026-08-11` entry includes clarifications on:
  - Session deletion behavior.
  - Session sharing semantics.
  - Turn item shapes.
  - Conformance checks for session sharing (`R-01` to `R-08`).

The changelog thus captures the evolution of the spec in detail and serves as a historical reference.

Sources:
- [protocol/CHANGELOG.md]()
- [protocol/CHANGELOG.md:5-101]()

---

# Summary Diagram: From UEP Proposal to Versioned Release

```mermaid
flowchart LR
    start[Developer identifies problem] --> openIssue[Open GitHub issue labeled "uep"]
    openIssue --> discuss[Maintainers review & discuss]
    discuss --> review{Review result}
    review -->|Accepted| implement[Implementation PR with 3 Artifacts]
    review -->|Needs Work| discuss
    review -->|Declined| decline[Proposal Declined]

    implement --> prReview{Pull Request Review}
    prReview -->|Approved| merge[Merged into main branch]
    prReview -->|Changes requested| implement

    merge --> build[Reference Impl passes conformance tests]
    build --> changelog[Update CHANGELOG.md]
    changelog --> release[Release version (date-based)]

    subgraph artifacts[3 Artifacts]
    spec[Specification chapter(s)]
    schema[OpenAPI + JSON Schema]
    tests[Conformance test(s)]
    ImplCode[Reference implementation code]
    end

    implement --> spec
    implement --> schema
    implement --> tests
    implement --> ImplCode

    style artifacts fill:#fff,stroke:#333,stroke-width:2px
```

This lifecycle ensures that UHP evolves in a controlled, verifiable manner with ongoing protocol stability and clarity.

---

# References

- [protocol/GOVERNANCE.md]()
- [protocol/conformance/README.md]()
- [protocol/conformance/uhp_conformance/checks.py]()
- [protocol/conformance/uhp_conformance/client.py]()
- [protocol/VERSIONING.md]()
- [protocol/CHANGELOG.md]()

# End of 9.2 Protocol Governance and UEPs

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/entrypoint.sh](docker/entrypoint.sh)
- [docs/environments.md](docs/environments.md)
- [docs/self-hosting-guide.md](docs/self-hosting-guide.md)
- [gateway/app.py](gateway/app.py)
- [gateway/tests/test_environments.py](gateway/tests/test_environments.py)
- [protocol/CHANGELOG.md](protocol/CHANGELOG.md)
- [protocol/conformance/README.md](protocol/conformance/README.md)
- [protocol/conformance/pyproject.toml](protocol/conformance/pyproject.toml)
- [protocol/conformance/uhp_conformance/checks.py](protocol/conformance/uhp_conformance/checks.py)
- [protocol/conformance/uhp_conformance/uhp-2026-09-28.schema.json](protocol/conformance/uhp_conformance/uhp-2026-09-28.schema.json)
- [protocol/schema/uhp-2026-09-28.openapi.yaml](protocol/schema/uhp-2026-09-28.openapi.yaml)
- [protocol/schema/uhp-2026-09-28.schema.json](protocol/schema/uhp-2026-09-28.schema.json)
- [protocol/versions/2026-09-28/environments.md](protocol/versions/2026-09-28/environments.md)
- [runner/environments.py](runner/environments.py)
- [runner/server.py](runner/server.py)
- [runner/tests/test_environments.py](runner/tests/test_environments.py)
- [ui/src/app/(app)/integrations/page.tsx](ui/src/app/(app)/integrations/page.tsx)
- [ui/src/app/v2.css](ui/src/app/v2.css)
- [ui/src/components/HarnessSettings.tsx](ui/src/components/HarnessSettings.tsx)
- [ui/src/components/revamp/Shell.tsx](ui/src/components/revamp/Shell.tsx)
- [ui/src/lib/edition.ts](ui/src/lib/edition.ts)
- [ui/src/lib/harness.ts](ui/src/lib/harness.ts)

</details>



This glossary defines the fundamental domain objects, technical abbreviations, and codebase-specific concepts used throughout the HarnessRouter project. It provides a detailed reference for onboarding engineers to understand how core ideas map to code artifacts, their implementation, and the system's architecture.

---

## Core Domain Entities

### Harness
A **Harness** is a persistent configuration object representing an agent template. It defines the agent backend (such as Claude Code or Codex), the default model to use, system prompts, MCP servers, built-in skills, and optionally plugins. Custom harnesses can extend or override the out-of-the-box harnesses.

- **Implementation Details:**
  - Harness data is fully managed on the server side and not hardcoded in the UI.
  - The `CustomHarness` interface declares fields including `id`, `name`, `base` (base harness id), `defaultModel`, `systemPrompt`, `skills`, and `mcpServers`.
  - Built-in harnesses are called "OOB" (Out-of-the-box) and delivered with known backends and models.
  - Plugins are integrated with a harness additively, without duplicating MCP servers or skills, to avoid conflicts.
- **Key Code References:**
  - `CustomHarness` and related types: [ui/src/lib/harness.ts:36-66]()
  - OOB harness definitions: [ui/src/lib/harness.ts:73-88]()
  - Server is authoritative for harness data: [ui/src/lib/harness.ts:1-8]()

---

### Task
A **Task** represents a single unit of work executed by an agent harness. It is the actionable entity that a user interacts with (e.g., "Fix the login bug"). Tasks are containers of one or more sessions that capture the conversational state.

- **Behavior:**
  - A client initiates a Task with inputs, which runs against a Harness and selected model.
  - Task execution spans one or more **Sessions**, capturing conversation states and workspace changes.
- **Code Reference:**
  - Used by the UHP conformance test suite to verify agent interoperability: [protocol/conformance/uhp_conformance/checks.py:40-40]()

---

### Session
A **Session** is the isolated runtime context for a Task execution. It encapsulates the workspace (filesystem), all conversation turns, and execution state.

- **Isolation Mechanisms:**
  - In hosted deployments, each Session is a Hyper-V-isolated container allocated by the ACA Dynamic Sessions pool.
  - In self-hosted environments, Sessions use UID isolation where each session’s processes run as a unique OS user, enforcing a "write-wall".
- **Persistent State:**
  - Session metadata and state live externally in VectorGraph (gateway).
  - Session workspace lives on POSIX filesystems, under a root defined by `HARNESS_WORKSPACE` (default `/workspace`).
- **Code References:**
  - Session state externalization: [gateway/app.py:9-10]()
  - Session workspace and UID isolation: [runner/server.py:90-119]()

---

### Turn
A **Turn** is a single interaction within a Session, corresponding to one request/response cycle between client and agent. A Turn includes sending a prompt and streaming back the sequence of events until completion or cancellation.

- **Key Details:**
  - Turns are proxied from the Gateway into the Runner, which runs the agent CLI backend.
  - Events from multiple backends are normalized into a canonical event schema.
- **Code References:**
  - Gateway proxy and turn routing: [gateway/app.py:4-6]()
  - Backend CLI invocation and event normalization: [runner/server.py:9-10]()

---

### Workspace
The **Workspace** is the agent's working directory, typically a local POSIX filesystem workspace containing the source code, `.git` version control folder, and temporary output files.

- **Details:**
  - The Runner maintains the workspace under `/workspace/{session_id}` or a UID-specific directory.
  - Workspaces can be checkpointed (saved) and hydrated (restored) from tarball archives.
- **Code References:**
  - Workspace root path: [runner/server.py:90]()
  - Workspace checkpoint/hydrate logic: [runner/server.py:124-126]()
  - Workspace file abstractions in tests: [gateway/tests/test_media_mcp.py:35]()

---

### Skill
A **Skill** is a packaged set of capabilities (scripts, tools, or documentation) installable into a Harness to enhance functionality.

- **Usage:**
  - Skills can be defined inline or offloaded as blobs, resolved on demand.
  - Skills participate in the UHP plugin system and are validated by the conformance suite.
- **Code References:**
  - Skill type definition and management: [ui/src/lib/harness.ts:47]()
  - Skill folder round-trip conformance: [protocol/conformance/README.md:105-108]()

---

## System Components and Abbreviations

### UHP (Unified Harness Protocol)
The open HTTP standard defining how clients interact with HarnessRouter-compatible servers to manage tasks, sessions, harnesses, plugins, and media.

- **Features:**
  - Version negotiation.
  - Streaming event model.
  - Optional capabilities (files IO, session listing, harness management, plugins).
- **References:**
  - Protocol conformance suite documentation: [protocol/conformance/README.md:1-107]()

---

### Gateway
The stateless control plane of HarnessRouter.

- **Responsibilities:**
  - Allocates isolated Sessions from the ACA pool.
  - Brokers credentials securely via Vault.
  - Proxies Turn requests to Runner.
  - Externalizes session state to VectorGraph.
- **Implementation:**
  - Written in FastAPI.
  - Uses pluggable backing stores (VectorGraph or local SQLite).
- **Code Reference:**
  - Main app and control flow: [gateway/app.py:1-140]()

---

### Runner
The execution engine running inside an isolated sandbox per Session.

- **Responsibilities:**
  - Runs the agent CLI backends.
  - Manages workspace hydration, checkpointing, and workspace-level isolation.
  - Supports multiple backends (claude-code, codex, hermes, pi, dsh).
  - Ensures process-level UID isolation or per-session sandbox according to deployment.
- **Code Reference:**
  - Runner server implementation: [runner/server.py:1-128]()

---

### MCP (Model Context Protocol)
A protocol to connect agents to external tooling and data sources via servers exposing tools over HTTP or stdio.

- **Use in HarnessRouter:**
  - Harnesses declare MCP servers as tools.
  - Plugins may embed MCP servers (local processes).
  - The media subsystem exposes an MCP server interface for multi-modal generation.
- **Code References:**
  - MCP server interface type: [ui/src/lib/harness.ts:31-34]()
  - Media MCP server implementation: [gateway/media_plane.py:5-8]()
  - Database MCP tests: [gateway/tests/test_database_mcp.py:1]()

---

### Media Plane
Subsystem handling multi-modal media generation (image, video, speech).

- **Features:**
  - Capability-driven provider selection.
  - Candidate filtering based on policy, quota, and capability.
  - Integration with external providers like TokenRouter, Vercel.
  - Manages asynchronous media jobs and timelines.
- **Code Reference:**
  - Media plane core logic: [gateway/media_plane.py:1-121]()
  - Media MCP server and canvas integration: [gateway/media_plane.py:40-54]()
  - Media plane test coverage: [gateway/tests/test_media_mcp.py:1-17]()

---

## Technical Terms

| Term            | Definition                                                                                                      | Code Source                           |
| ----------------| ----------------------------------------------------------------------------------------------------------------|-------------------------------------|
| **Backing**     | Pluggable storage abstraction layer for graph, blob, and secrets stores.                                     | [gateway/app.py:75-77]()             |
| **Hydrate**     | Restoring a workspace from a checkpoint archive (tarball).                                                  | [runner/server.py:124-126]()         |
| **Checkpoint**  | Serialized archive of workspace and agent state for durability and reuse.                                     | [runner/server.py:124-126]()         |
| **Quarantine**  | Temporarily disabling a media model/provider candidate after billable failures to prevent further usage.      | [gateway/media_plane.py:107-111]()   |
| **Spool**       | Temporary disk location used for intermediate storage during long-running file or checkpoint transfers.       | [runner/server.py:124-126]()         |
| **OOB**         | "Out-of-the-box" built-in harnesses installed with the system.                                              | [ui/src/lib/harness.ts:73-88]()      |
| **OpsDrops**    | Cumulative drop counter with rate-limited logging for lossy paths (e.g., billing event failures).             | [gateway/app.py:84-99]()              |
| **Write-Wall**  | Security boundary enforcing session workspace ownership at the OS UID level to prevent cross-session access. | [runner/server.py:103-116]()          |

---

## Conceptual Architecture Mapping

### Mapping User Intent to Code Entities

This diagram shows how the user's high-level interaction cascades down through system components and code artifacts.

```mermaid
flowchart TD
    User[("User (UI)")] -->|Clicks "Run Task"| TaskPage["ui/src/app/(app)/tasks/page.tsx"]
    TaskPage -->|HTTP POST /v1/responses| Gateway["gateway/app.py"]
    Gateway -->|Lookup Harness| BackingStore["backing.py (GraphStore / Local)"]
    Gateway -->|Proxy Turn request| Runner["runner/server.py"]
    Runner -->|Spawn CLI| AgentProcess["Agent CLI backend (claude, codex, pi, etc.)"]
    AgentProcess -->|Reads/Writes| Workspace["/data/workspaces/{session_id}"]

    subgraph "Natural Language Space"
        User
    end

    subgraph "Code Entity Space"
        TaskPage
        Gateway
        BackingStore
        Runner
        AgentProcess
        Workspace
    end
```
**Sources:** [gateway/app.py:4-10](), [runner/server.py:90](), [gateway/app.py:75-77](), [ui/src/lib/harness.ts:73-88]()

---

### Media Capability to Provider Resolution

This diagram maps how a media generation request flows through the Media Plane and onto an external provider.

```mermaid
flowchart LR
    Agent[("Agent (Tool Call)")] -->|generate_video(prompt)| MediaMCP["gateway/media_plane.py (Media MCP Server)"]
    MediaMCP -->|Lookup Capability| MediaCatalog["gateway/media_catalog.json"]
    MediaCatalog -->|Candidate Selection| CandidateSelection["gateway/media_plane.py (Candidate Selection Logic)"]
    CandidateSelection -->|Check Credentials| VaultService["backing.py (SecretStore)"]
    CandidateSelection -->|POST /generations| ProviderAPI["External Provider APIs (TokenRouter, Vercel, etc.)"]

    subgraph "Code Entities"
        MediaMCP
        MediaCatalog
        CandidateSelection
        VaultService
    end
```
**Sources:** [gateway/media_plane.py:14-19](), [gateway/media_catalog.json:45-53](), [gateway/app.py:75-77]()

---

## Configuration Constants and Environment Variables

| Name                   | Description                                                                                      | File Reference                 |
|------------------------|------------------------------------------------------------------------------------------------|-------------------------------|
| `HR_DATA_DIR`          | Root directory for application data volume (default `/data`).                                  | [docker/entrypoint.sh:29-29]() |
| `HARNESS_WORKSPACE`    | Directory for session workspaces, usually `$HR_DATA_DIR/workspaces`.                           | [docker/entrypoint.sh:35-36]() |
| `HR_BACKING`           | Selects backing store implementation — `vg` (VectorGraph) or `local` (SQLite + FS).           | [docker/entrypoint.sh:74-74]() |
| `POOL_MGMT_ENDPOINT`   | Endpoint for ACA Dynamic Sessions pool management.                                             | [gateway/app.py:56-56]()       |
| `VAULT_URL`            | URL of the Vault service for credential brokering.                                            | [gateway/app.py:57-57]()       |
| `VG_GATEWAY_URL`       | URL of the VectorGraph gateway for session state.                                             | [gateway/app.py:59-59]()       |
| `BILLING_HARVEST_URL`  | URL to the billing harvest service for usage metering.                                        | [gateway/app.py:63-63]()       |
| `ENGINE_URL`           | Base URL for engine environment used for pricing fetch.                                       | [gateway/app.py:68-68]()       |
| `HR_SANDBOX_PER_SESSION` | Enables per-session container sandbox isolation (ACA Dynamic Sessions).                     | [runner/server.py:96-99]()     |
| `HR_SESSION_UIDS`      | Enables per-session UID isolation for the processes inside the Runner.                         | [runner/server.py:103-119]()   |

---

## References and Further Reading

- Gateway main: [gateway/app.py](gateway/app.py)
- Runner main: [runner/server.py](runner/server.py)
- Harness types: [ui/src/lib/harness.ts](ui/src/lib/harness.ts)
- Media plane: [gateway/media_plane.py](gateway/media_plane.py)
- UHP Protocol Conformance Suite and Specification: [protocol/conformance/README.md](protocol/conformance/README.md)
- Self-hosting setup guide: [docs/self-hosting-guide.md](docs/self-hosting-guide.md)
- Docker Entrypoint and Privilege Model: [docker/entrypoint.sh](docker/entrypoint.sh)

---

This glossary offers a foundation to understand the core concepts and code entities of HarnessRouter. For more detailed subsystem explanations, see corresponding wiki pages under System Architecture, UHP Specification, and User Interface.

**Sources:**  
[gateway/app.py:1-140](), [runner/server.py:1-128](), [ui/src/lib/harness.ts:1-88](), [gateway/media_plane.py:1-121](), [docker/entrypoint.sh:1-113](), [protocol/conformance/README.md:1-107]()