# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/index.html](docs/index.html)
- [docs/use-cases.html](docs/use-cases.html)

</details>



**MindsHub Cowork** is a unified workspace designed to bridge the gap between open-source AI models and practical, multi-step projects. It allows knowledge workers to delegate complex tasks—such as research, analysis, and reporting—to autonomous agents while maintaining complete control over data and model routing.

The platform is built as a **superproject** that orchestrates a desktop/web application, an agentic reasoning engine, a secure data vault, and a unified API server [README.md:35-37]().

### Platform Objectives
*   **Automation**: Execute multi-step workflows involving reading, writing, and scheduling [README.md:54-54]().
*   **Artifact Creation**: Generate shareable internal tools, dashboards, and documents without engineering overhead [README.md:55-56]().
*   **Model Agnostic**: Switch between frontier models (Claude, GPT, Gemini) and open-source models (DeepSeek, Qwen) using a unified Model Router [README.md:60-60]().
*   **Data Security**: Use a secure vault for credentials (Postgres, Gmail, HubSpot, etc.) where agents consume connections without accessing raw keys [README.md:59-59]().

### High-Level System Relationships

The following diagram illustrates how the major architectural components interact to fulfill a user request.

**System Interaction Flow**
```mermaid
graph TD
    subgraph "Frontend Layer"
        ["cowork (Electron/Web)"] -- "REST/SSE" --> ["cowork-server (core_api)"]
    end

    subgraph "Logic Layer"
        ["cowork-server (core_api)"] -- "uv tool call" --> ["Anton/Hermes (core_agent)"]
        ["Anton/Hermes (core_agent)"] -- "Reasoning" --> ["Model Router"]
    end

    subgraph "Data Layer"
        ["cowork-server (core_api)"] -- "SQLite" --> ["cowork.db"]
        ["Anton/Hermes (core_agent)"] -- "Scoped Access" --> ["data-vault"]
    end

    ["Model Router"] -- "API Request" --> ["LLM Providers (Anthropic/OpenAI/etc)"]
    ["data-vault"] -- "Encrypted Auth" --> ["External Services (BigQuery/Notion)"]
```
Sources: [README.md:35-37](), [README.md:59-63](), [README.md:111-112]()

---

### Core Components

The MindsHub platform is composed of four primary submodules, managed via a superproject repository.

| Component | Repository Submodule | Responsibility |
| :--- | :--- | :--- |
| **Frontend** | `frontend` | The Electron desktop app and Vite-based Web SPA [README.md:37](). |
| **API Server** | `backend/core_api` | FastAPI server managing Projects, Conversations, and Artifact persistence [README.md:37](). |
| **Agent Engine** | `backend/core_agent` | Autonomous reasoning harnesses (Anton and Hermes) [README.md:61-61](). |
| **Data Vault** | `backend/data-vault` | Secure credential storage and connector definitions [README.md:59-59](). |

For a deep dive into the domain entities like Projects and Skills, see **[Platform Concepts and Terminology](#1.1)**.
For technical details on how these modules are integrated, see **[Repository Structure and Submodules](#1.2)**.

---

### Logical to Code Entity Mapping

To assist developers in navigating the codebase, the following diagram maps high-level platform concepts to their specific implementations within the repository.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "User Workspace"
        "Agent Reasoning"
        "Data Connections"
        "Persistence"
    end

    subgraph "Code Entity Space"
        "User Workspace" --> ["frontend/ (Electron/TypeScript)"]
        "Agent Reasoning" --> ["mindsdb/anton (core_agent)"]
        "Data Connections" --> ["mindsdb/data-vault"]
        "Persistence" --> ["cowork.db (SQLite)"]
        
        ["mindsdb/anton (core_agent)"] -- "invoked by" --> ["cowork-server (core_api)"]
        ["cowork-server (core_api)"] -- "stores in" --> ["~/.cowork/"]
    end
```
Sources: [README.md:37-37](), [README.md:92-92](), [README.md:111-112]()

### Deployment and Development
The platform supports three primary execution modes:
1.  **Desktop**: A packaged Electron application for macOS and Windows [README.md:44-45]().
2.  **Web**: A hosted or self-deployed SPA (Single Page Application) [README.md:43-43]().
3.  **Local Development**: Running the stack from source using `make dev` or `make dev-web` to allow for real-time code changes across submodules [README.md:84-85]().

For instructions on setting up your local environment, see **[Environment Setup](#3.1)**.
For deployment configurations including Docker and VPC, see **[Deployment](#4)**.

---
**Sources:**
* [README.md:35-65]()
* [README.md:82-93]()
* [README.md:94-118]()

---

# Page: Platform Concepts and Terminology

# Platform Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/api.html](docs/api.html)
- [docs/index.html](docs/index.html)
- [docs/use-cases.html](docs/use-cases.html)

</details>



This page explains the core domain concepts of the MindsHub / Minds Cowork platform. It provides a technical map of the vocabulary used in the codebase, bridging natural language concepts to their respective implementation entities.

## Core Resource Hierarchy

MindsHub organizes work into a hierarchical structure managed by the `cowork-server` (core_api).

### Projects and Conversations
A **Project** is the top-level container for related work, settings, and assets [README.md:35-37](). Within a project, users interact through **Conversations**.

*   **Project**: Represents a workspace. In the API, these are managed via `/projects` endpoints [docs/api.html:7-8]().
*   **Conversation**: A session-based interaction history. Each conversation belongs to a project and serves as the context for the agentic pipeline [docs/api.html:7-8]().

### Artifacts and Scratchpads
**Artifacts** are the tangible outputs of an agent's work—such as code, documents, dashboards, or web applications—that can be hosted and shared via a live URL [README.md:62-63]().

**Scratchpads** are specialized artifacts that function like notebooks, containing "Cells" (Markdown, Code, or Output) [docs/api.html:7-8](). They allow for iterative code execution and visualization within a conversation.

### Entity Relationship Diagram

The following diagram illustrates how these entities are represented in the `cowork-server` REST API and database.

**Entity Mapping: API to Code Space**
```mermaid
graph TD
    subgraph "cowork-server (core_api)"
        A["/projects"] --> B["/conversations"]
        B --> C["/responses (SSE Stream)"]
        B --> D["/items"]
        
        A --> E["/artifacts"]
        E --> F["/scratchpads"]
        F --> G["/cells"]
    end

    subgraph "Data Persistence"
        DB[("cowork.db (SQLite)")]
    end

    A -.-> DB
    B -.-> DB
    E -.-> DB
```
Sources: [README.md:92-93](), [docs/api.html:7-8]()

---

## The Agentic Pipeline

The platform uses an "agentic pipeline" to process user requests, involving model routing and autonomous reasoning.

### Model Router
The **Model Router** abstracts various LLM providers. It allows the system to switch between frontier models (e.g., Claude, GPT-4, Gemini) and open-source models (e.g., DeepSeek, Qwen) without changing the underlying application logic [README.md:60-61]().

### Open Agents (Anton & Hermes)
The platform supports interchangeable agent harnesses that drive the reasoning process:
*   **Anton**: The default autonomous reasoning and coding agent [README.md:61-62]().
*   **Hermes**: An alternative agent harness [README.md:61-62]().

These agents are injected into the `cowork-server` at runtime.

**Pipeline Flow: Natural Language to Agent Execution**
```mermaid
sequenceDiagram
    participant U as User (Frontend)
    participant API as cowork-server (core_api)
    participant R as Model Router
    participant AG as Anton (core_agent)
    
    U->>API: POST /responses (User Prompt)
    API->>AG: Invoke Agent Logic
    AG->>R: Request LLM Completion
    R->>AG: Return Token Stream
    AG->>API: Yield Agent Actions/Thought
    API-->>U: SSE Stream (Response Items)
```
Sources: [README.md:35-37](), [README.md:60-62]()

---

## Capabilities and Integration

Agents are augmented with external data and persistent capabilities.

### Connectors and Data-Vault
**Connectors** are secure links to third-party systems (e.g., Postgres, HubSpot, Gmail) [README.md:59-60](). 
*   **Data-Vault**: A dedicated module that handles the encryption and storage of credentials. Agents consume these connections to perform tasks but never see the raw API keys or passwords [README.md:59-60]().

### Skills and Memories
*   **Skills**: A reusable library of tools or functions that agents can invoke to perform specific actions [README.md:63-64]().
*   **Memories**: Cross-session persistence that allows agents to remember context or user preferences across different conversations [README.md:63-64]().

### Summary of Platform Primitives

| Concept | Code Reference / Module | Purpose |
| :--- | :--- | :--- |
| **Connector** | `backend/data-vault` | Secure third-party data integration [README.md:59-60]() |
| **Agent** | `backend/core_agent` | Reasoning engine (Anton/Hermes) [README.md:61-62]() |
| **Artifact** | `core_api` | Shared output (Apps, Docs, Dashboards) [README.md:62-63]() |
| **Skill** | `core_api` | Reusable agent capabilities [README.md:63-64]() |
| **Memory** | `core_api` | Long-term context persistence [README.md:63-64]() |

Sources: [README.md:59-64](), [docs/api.html:7-8]()

---

# Page: Repository Structure and Submodules

# Repository Structure and Submodules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)

</details>



The MindsHub platform is organized as a **superproject** that orchestrates four distinct Git submodules. This architecture allows for independent development cycles for the frontend, API, agentic reasoning engine, and data security layer, while providing a unified entry point for building the desktop and web applications from source [README.md:37-38]().

## Superproject Layout

The parent repository contains the orchestration logic (Makefiles, Docker configurations, and documentation) and acts as a container for the functional submodules.

| Path | Component | Submodule Repository | Role |
| :--- | :--- | :--- | :--- |
| `frontend/` | **Frontend** | `mindsdb/cowork` | Electron / Vite / React application [CLAUDE.md:9]() |
| `backend/core_api/` | **Core API** | `mindsdb/cowork-server` | FastAPI server, persistence, and resource management [CLAUDE.md:10]() |
| `backend/core_agent/` | **Core Agent** | `mindsdb/anton` | Autonomous reasoning and coding agent (Anton) [CLAUDE.md:11]() |
| `backend/data-vault/` | **Data Vault** | `mindsdb/data-vault` | Secure credential storage and connector specs [CLAUDE.md:12]() |

### System Component Map
The following diagram maps the logical system components to their physical locations and primary entry points within the codebase.

**Component to Code Entity Mapping**
```mermaid
graph TD
    subgraph Superproject ["Superproject (mindsdb/minds)"]
        MF["Makefile (Orchestration)"]
        ENV["dev.env (Ref Management)"]
    end

    subgraph Frontend ["frontend (mindsdb/cowork)"]
        UI["Renderer (Vite/React)"]
        EL["Electron Main Process"]
    end

    subgraph API ["backend/core_api (mindsdb/cowork-server)"]
        SRV["FastAPI Server"]
        DB["SQLite (cowork.db)"]
    end

    subgraph Agent ["backend/core_agent (mindsdb/anton)"]
        AT["Anton Reasoning Engine"]
    end

    subgraph Vault ["backend/data-vault (mindsdb/data-vault)"]
        VS["Connector Specs"]
    end

    MF -- "make dev" --> UI
    MF -- "make server" --> SRV
    SRV -- "calls" --> AT
    SRV -- "persists to" --> DB
    SRV -- "validates via" --> VS
```
**Sources:** [CLAUDE.md:3-13](), [README.md:82-90](), [.gitmodules:1-16]()

## Submodule Strategy: `ignore = all`

To facilitate rapid development across multiple repositories without constant "dirty state" noise in the superproject, all submodules are configured with `ignore = all` in the `.gitmodules` file [.gitmodules:4,8,12,16]().

### Implications of `ignore = all`
1.  **Clean Status:** Running `git status` in the superproject will never show submodules as modified, even if they have uncommitted changes or are on different branches than the pinned commit [CLAUDE.md:74-77]().
2.  **Deliberate Pinning:** Submodule pointers (SHAs) in the parent repo are only updated through explicit actions.
3.  **Branch Independence:** Developers can check out feature branches in submodules (e.g., `cd backend/core_api && git checkout feat/new-endpoint`) without affecting the parent repository's git state [CLAUDE.md:118]().

## Ref Management and Pinned Commits

The superproject maintains a "known good" state by pinning each submodule to a specific commit SHA or tag. However, local development often requires overriding these pins to work on feature branches.

### The `dev.env` Override Mechanism
Developers use a gitignored `dev.env` file to specify which branches or tags the submodules should follow during development [CLAUDE.md:79-85]().

*   `REF`: A global branch name applied to all submodules.
*   `API_REF`: Overrides the branch for `core_api`.
*   `AGENT_REF`: Overrides the branch for `core_agent`.
*   `FRONTEND_REF`: Overrides the branch for `frontend`.

### Submodule Lifecycle Flow
The following diagram illustrates how the `Makefile` targets interact with the `dev.env` configuration and the Git submodules to transition between pinned states and development states.

**Submodule State Transition**
```mermaid
stateDiagram-v2
    [*] --> Pinned : git clone --recurse-submodules
    
    state Pinned {
        [*] --> Baseline : make baseline
        note right of Baseline: Snaps submodules to parent's SHAs
    }

    state Development {
        [*] --> DevEnv : cp dev.env.example dev.env
        DevEnv --> Checkout : make use
        note right of Checkout: git checkout [REF] in each module
        Checkout --> Running : make dev / make app
    }

    Pinned --> Development : Developer defines REFs
    Development --> Pinned : make baseline
    Development --> UpdatePin : make pin
    UpdatePin --> Pinned : Records current SHAs as new pins
```
**Sources:** [CLAUDE.md:87-101](), [README.md:94-118]()

## Key Management Commands

The repository provides several `make` targets to manage the submodule state:

| Command | Technical Implementation |
| :--- | :--- |
| `make use` | Reads `dev.env` and executes `git checkout` for the specified refs in each submodule directory [CLAUDE.md:92](). |
| `make baseline` | Executes `git submodule update --init --recursive` to reset submodules to the superproject's pinned commits [CLAUDE.md:100](). |
| `make pin` | Records the current commit SHAs of all submodules into the superproject's index [CLAUDE.md:101](). |
| `make refs` | Displays the current commit/branch for each submodule and what the `dev.env` overrides are [CLAUDE.md:91](). |

**Sources:** [CLAUDE.md:89-101](), [README.md:106-116]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.html](docs/index.html)

</details>



The MindsHub platform is a multi-tier system designed to provide a unified workspace for AI-driven automation. It integrates a cross-platform frontend with a robust FastAPI backend that orchestrates autonomous agents and secure data connections.

The system is composed of four primary submodules, each handling a specific layer of the stack. Communication between these layers is primarily handled via REST APIs and Server-Sent Events (SSE) for real-time streaming of agent outputs.

## System Overview

MindsHub operates as a **superproject** that pins specific versions of its core components [README.md:37-38](). The architecture is split between the client-side interface and a multi-component backend service.

### High-Level Component Interaction

The following diagram illustrates the relationship between the four core submodules and the external environment.

**Diagram: System Component Map**
```mermaid
graph TD
    subgraph "Client Layer"
        FE["Frontend (mindsdb/cowork)"]
    end

    subgraph "Service Layer (core_api)"
        API["cowork-server (FastAPI)"]
        DB[("SQLite (cowork.db)")]
    end

    subgraph "Agentic Layer (core_agent)"
        ANTON["Anton (Agent Harness)"]
    end

    subgraph "Security Layer (data-vault)"
        DV["Data Vault (Connectors)"]
    end

    FE <-->|REST / SSE| API
    API <--> DB
    API -->|uv --with| ANTON
    API <--> DV
    ANTON <-->|Model Router| ExternalLLMs["LLM Providers (Anthropic, OpenAI, etc.)"]
    DV <-->|Encrypted Credentials| ExternalData["Data Sources (Postgres, HubSpot, etc.)"]
```
**Sources:** [README.md:35-38](), [README.md:58-63]()

---

## Core Submodules

The platform's functionality is partitioned into four distinct areas. Each has its own dedicated repository and lifecycle.

### 1. Frontend (Electron / Web SPA)
The user interface is built using TypeScript and Vite. It serves as the primary entry point for users, whether running as a native desktop application via Electron or as a web-based Single Page Application (SPA). It communicates with the `core_api` to manage projects and display real-time agent progress.

For details, see [Frontend (Electron / Web SPA)](#2.1).

### 2. Backend: core_api (cowork-server)
The `cowork-server` is a FastAPI application that manages the platform's state. It handles the resource hierarchy, including Projects, Conversations, and Scratchpads. It persists data to a local SQLite database and acts as the orchestrator for both agents and data connectors.

For details, see [Backend: core_api (cowork-server)](#2.2).

### 3. Backend: core_agent (Anton)
Anton is the default autonomous reasoning and coding agent. It is injected into the `cowork-server` at runtime. The architecture supports interchangeable agent harnesses, allowing users to switch between Anton and alternative engines like Hermes.

For details, see [Backend: core_agent (Anton)](#2.3).

### 4. Backend: data-vault
The data-vault serves as a secure credential store. It allows agents to interact with third-party systems (like BigQuery or Salesforce) using "Connectors." The architecture ensures that agents can consume these connections to perform work without ever seeing the raw API keys or credentials.

For details, see [Backend: data-vault](#2.4).

---

## Technical Mapping: Logic to Code

The following diagrams bridge the gap between high-level concepts and the actual code entities within the repositories.

### Request Lifecycle: From UI to Agent
This diagram tracks how a user message moves through the system entities.

**Diagram: Entity Flow Map**
```mermaid
sequenceDiagram
    participant UI as "Frontend Renderer"
    participant SRV as "cowork-server (FastAPI)"
    participant AGT as "Anton (core_agent)"
    participant DB as "SQLite (cowork.db)"

    UI->>SRV: POST /api/v1/responses
    SRV->>DB: Create ConversationItem
    SRV->>AGT: Trigger anton.run() via Subprocess/RPC
    AGT->>SRV: Stream chunks (SSE)
    SRV->>UI: text/event-stream
    AGT->>DB: Update Scratchpad/Artifacts
```
**Sources:** [README.md:61-63](), [README.md:92-93]()

### Persistence and Configuration
The system maintains state across two primary directories on the host machine.

| Component | Code Entity / Path | Purpose |
| :--- | :--- | :--- |
| **Database** | `~/.cowork/cowork.db` | Stores Projects, Conversations, and Artifact metadata. |
| **Agent State** | `~/.anton/` | Stores provider keys and agent-specific configuration. |
| **Submodules** | `backend/core_api`, `backend/core_agent`, `backend/data-vault`, `frontend` | The source code for each tier. |

**Diagram: Persistence Layer**
```mermaid
graph LR
    subgraph "Host Filesystem"
        DIR_C[".cowork directory"]
        DIR_A[".anton directory"]
    end

    subgraph "Code Entities"
        DB_FILE["cowork.db (SQLite)"]
        KEYS_FILE["provider_keys.json"]
    end

    DIR_C --> DB_FILE
    DIR_A --> KEYS_FILE
```
**Sources:** [README.md:92-93](), [README.md:118]()

---

## Communication Protocols

| Link | Protocol | Description |
| :--- | :--- | :--- |
| **Frontend <-> core_api** | REST (JSON) | Standard CRUD operations for projects and settings. |
| **Frontend <-> core_api** | SSE | Real-time streaming of agent thoughts and tool outputs. |
| **core_api <-> core_agent** | CLI / Python API | `cowork-server` invokes agents using `uv` to manage the environment. |
| **core_api <-> data-vault** | Internal Python API | Secure retrieval of connector specifications and execution of data tasks. |

**Sources:** [README.md:35-37](), [README.md:82-90]()

---

# Page: Frontend (Electron / Web SPA)

# Frontend (Electron / Web SPA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [docs/setup.html](docs/setup.html)

</details>



The MindsHub frontend is a TypeScript-based application built with Vite that supports two primary execution targets: a cross-platform **Electron desktop application** and a **Web Single Page Application (SPA)**. It resides in the `mindsdb/cowork` submodule and handles the user interface, conversation management, artifact rendering, and communication with the `core_api` backend.

## Architecture and Build Targets

The frontend is designed to be environment-agnostic where possible, using environment variables and conditional logic to switch between Electron-specific features (like filesystem access and local server management) and standard Web APIs.

### Build Targets

| Target | Description | Entry Point |
| :--- | :--- | :--- |
| **Desktop** | Packaged as `.app`, `.exe`, or `.pkg`. Manages its own `core_api` lifecycle via a bundled Python environment. | `frontend/src/main/index.ts` |
| **Web SPA** | Hosted as a static site (e.g., `console.mindshub.ai`). Connects to a remote or containerized `core_api`. | `frontend/index.html` |

The build behavior is controlled by the `BUILD_TARGET` environment variable during the Vite build process.

Sources: [Makefile:70-71](), [Makefile:86-89]()

### Component Relationship Diagram

This diagram illustrates how the frontend components interact with the system and the `core_api`.

**Frontend Process Architecture**
```mermaid
graph TD
    subgraph "Frontend Submodule (mindsdb/cowork)"
        subgraph "Electron Main Process"
            Main["main/index.ts"]
            SrvMgr["main/server-manager.ts"]
            SrcMgr["main/server-source.ts"]
        end

        subgraph "Renderer Process (Vite/React)"
            App["App.tsx"]
            CoreAPI["services/core_api.ts"]
            Auth["components/AuthProvider.tsx"]
        end
    end

    subgraph "Backend Space"
        API["core_api (FastAPI)"]
    end

    Main -->|"spawns"| SrvMgr
    SrvMgr -->|"executes"| API
    App --> CoreAPI
    CoreAPI -->|"REST / SSE"| API
    Auth -->|"VITE_SKIP_AUTH check"| App
```
Sources: [frontend/src/main/index.ts:1-20](), [frontend/src/main/server-source.ts:1-10](), [Makefile:60-71]()

---

## Electron Main Process

In Desktop mode, the Electron **Main Process** is responsible for the application lifecycle and, crucially, managing the `core_api` (cowork-server) child process.

### Server Management
The `server-manager.ts` handles the discovery and execution of the backend server. It uses `uv` to ensure the correct Python environment is available. The source of the server (which branch or local path to use) is determined by `server-source.ts`, which reads environment variables exported by the superproject's Makefile.

Key responsibilities:
- **Initialization**: Locating the `uv` binary and the `cowork-server` package.
- **Process Lifecycle**: Starting the FastAPI server on a local port and ensuring it terminates when the Electron app closes.
- **Updates**: Checking for server updates unless `COWORK_SERVER_DISABLE_AUTOUPDATE` is set.

Sources: [frontend/src/main/server-source.ts:1-15](), [Makefile:29-32](), [Makefile:163-165]()

---

## Renderer and Communication

The **Renderer Process** contains the React application. It communicates with the `core_api` primarily via a central service layer.

### Core API Communication
The frontend does not talk to the database directly; it uses the `core_api` REST interface. For real-time updates (like agent responses or code execution output), it consumes Server-Sent Events (SSE).

- **REST Endpoints**: Used for CRUD operations on Projects, Conversations, and Skills.
- **SSE Streams**: Used for the `/responses` endpoint to stream tokens and tool-call updates in real-time.

### Vite HMR and Development
During development, Vite provides Hot Module Replacement (HMR). The `make dev` target runs the Vite dev server for the renderer and a reloading Uvicorn server for the backend.

```bash
# Runs Electron with HMR against local source
make dev

# Runs Web SPA with HMR in browser
make dev-web
```
Sources: [Makefile:58-71]()

---

## Authentication and `VITE_SKIP_AUTH`

The frontend supports an authentication bypass mechanism for local development and specific self-hosted scenarios.

### VITE_SKIP_AUTH Flag
When `VITE_SKIP_AUTH=true` is set in the environment:
1. The frontend skips the redirect to the login/identity provider.
2. The `AuthProvider` initializes with a mock or "local-user" session.
3. Requests to `core_api` are sent without bearer tokens, assuming the backend is running in a trusted local mode.

This is the default behavior for the Desktop application and local `make dev-web` environments to lower the barrier for contributors.

Sources: [Makefile:101-102](), [README.md:98-102]()

---

## Data Flow: Natural Language to Code Entities

The following diagram maps user actions in the UI to the underlying code entities in the frontend and their destination in the backend.

**Request Flow: User Prompt to Agent Response**
```mermaid
sequenceDiagram
    participant U as User (UI)
    participant R as Renderer (App.tsx)
    participant C as core_api service
    participant B as Backend (cowork-server)

    U->>R: Types message in "ChatInput.tsx"
    R->>C: Calls "postResponse()"
    C->>B: POST /api/v1/responses (JSON)
    B-->>C: 202 Accepted / SSE Stream Start
    loop Streaming tokens
        B->>C: event: "message" (chunk)
        C->>R: Update "ConversationStore"
        R->>U: Render token in "MessageList.tsx"
    end
    B-->>C: event: "done"
```
Sources: [README.md:59-63](), [Makefile:60-63]()

### Key Frontend Directories

| Path | Purpose |
| :--- | :--- |
| `frontend/src/main` | Electron main process logic (Window mgmt, Server spawning). |
| `frontend/src/renderer` | React application source code. |
| `frontend/src/renderer/services` | API clients and SSE handlers for communicating with `core_api`. |
| `frontend/src/renderer/components` | UI components (Artifacts, Chat, Scratchpad). |

Sources: [frontend/src/main/index.ts:1-10](), [Makefile:1-5]()

---

# Page: Backend: core_api (cowork-server)

# Backend: core_api (cowork-server)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker-compose.yml](docker-compose.yml)
- [docs/api.html](docs/api.html)
- [docs/index.html](docs/index.html)

</details>



The `cowork-server` (housed in the `core_api` submodule) is a high-performance FastAPI-based backend that serves as the central orchestrator for the MindsHub platform. It manages the persistence of user data, coordinates between the frontend and the agentic reasoning engine (`core_agent`), and provides a unified REST API for resource management.

### Resource Hierarchy and Data Model

The server organizes data into a strict hierarchy to support multi-tenant project management and complex AI workflows.

*   **Projects**: The top-level container for all resources.
*   **Conversations**: Contextual threads within a project where interactions occur.
*   **Scratchpads**: Interactive notebooks consisting of **Cells** (Markdown, Code, or Output).
*   **Artifacts**: Versioned files or UI components generated by the agent.
*   **Connectors**: Interfaces to external data sources (managed via `data-vault`).
*   **Skills & Memories**: Long-term state and specialized capabilities injected into the agent's context.

#### Entity Relationship Diagram
This diagram maps the logical resource hierarchy to the underlying persistence structure.

```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        A["User Prompt"] --> B["Conversation Context"]
        B --> C["Agent Action"]
    end

    subgraph "Code Entity Space (cowork-server)"
        C --> D["POST /responses"]
        D --> E["ResponseStreamer"]
        E --> F["SQLite DB (cowork.db)"]
        
        subgraph "Resource Hierarchy"
            G["Project"] -- "1:N" --> H["Conversation"]
            H -- "1:N" --> I["Message/Item"]
            G -- "1:N" --> J["Scratchpad"]
            J -- "1:N" --> K["Cell"]
            G -- "1:N" --> L["Artifact"]
        end
    end

    F --- G
```
**Sources:** [docs/api.html:7-8](), [docker-compose.yml:9]()

---

### REST API Surface

The API is versioned under `/api/v1` and follows standard RESTful patterns for CRUD operations, while utilizing Server-Sent Events (SSE) for real-time streaming of AI responses and code execution outputs.

| Category | Key Endpoints | Description |
| :--- | :--- | :--- |
| **Projects** | `GET/POST /projects` | Manage project containers and metadata. |
| **Conversations** | `GET /conversations/{id}/items` | Retrieve history; `POST /responses` triggers the agent. |
| **Scratchpads** | `POST /scratchpads/{id}/cells` | Notebook-style interaction with code and markdown. |
| **Artifacts** | `GET /artifacts/{id}` | Serve generated code, apps, or data visualizations. |
| **Connectors** | `GET /connectors` | List available data integrations from `data-vault`. |

**Sources:** [docs/api.html:126-130](), [docs/api.html:7-8]()

---

### SSE Streaming and Agent Orchestration

A critical component of `cowork-server` is its ability to handle long-running generative tasks via Server-Sent Events (SSE). When a user sends a message, the server initiates a `ResponseStreamer` that bridges the `core_api` and the reasoning agent.

#### Data Flow: Request to Stream
The following diagram illustrates how a request flows from the API layer through to the agent and back to the client.

```mermaid
sequenceDiagram
    participant Client as "Frontend (SPA/Electron)"
    participant API as "FastAPI (core_api)"
    participant DB as "SQLite (cowork.db)"
    participant Agent as "Anton (core_agent)"

    Client->>API: POST /api/v1/responses (JSON)
    API->>DB: Log User Message
    API->>Agent: Invoke reasoning loop (uv --with)
    Note over Agent: Processing...
    Agent-->>API: Stream Chunk (text/code/tool_call)
    API-->>Client: SSE: "data: {chunk}"
    Agent->>API: Final Response / Artifact Update
    API->>DB: Persist final state
    API-->>Client: SSE: "event: end"
```
**Sources:** [docs/api.html:12-19](), [docker-compose.yml:7-10]()

---

### Persistence Layer: SQLite

The server uses a local SQLite database for persistence, typically located at `~/.cowork/cowork.db`. This choice ensures low latency and simplifies the deployment of the desktop application while maintaining relational integrity.

*   **Database URI**: Defined via the `DATABASE_URI` environment variable.
*   **Volume Mounting**: In Docker environments, the database is persisted via a named volume `cowork-data` to ensure state is maintained across container restarts.

```yaml
# docker-compose.yml configuration for persistence
services:
  api:
    environment:
      DATABASE_URI: "sqlite:////home/cowork/.cowork/cowork.db"
    volumes:
      - cowork-data:/home/cowork/.cowork
```
**Sources:** [docker-compose.yml:9-12](), [docker-compose.yml:35-37]()

---

### Health Monitoring and Reliability

The `cowork-server` includes a built-in health check endpoint used by Docker and orchestration tools to ensure service availability.

*   **Endpoint**: `GET /health`
*   **Health Check Logic**: The containerized environment uses a Python-based check to verify the server returns a `200 OK` status within a 3-second timeout.

**Sources:** [docker-compose.yml:16-22]()

---

# Page: Backend: core_agent (Anton)

# Backend: core_agent (Anton)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [docs/index.html](docs/index.html)

</details>



The **Anton** autonomous reasoning and coding agent (`mindsdb/anton`) is the default reasoning engine for the MindsHub platform. It serves as the primary executor in the agentic pipeline, capable of interpreting natural language instructions, writing code, and executing tools to complete multi-step tasks.

## 1. Role in the Agentic Pipeline

Anton is an "autonomous" agent, meaning it operates in a loop: perceiving the current state (conversation history and tool outputs), reasoning about the next step, and acting (calling a tool or responding to the user).

In the MindsHub architecture, Anton is decoupled from the API server (`cowork-server`). This allows it to be updated, versioned, or swapped independently of the platform's core resource management logic [README.md:61-61]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how high-level agent concepts map to specific Python implementation entities within the `core_agent` and `core_api` interaction layer.

**Diagram: Concept to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Create a report'" ]
        B["'Search my data'" ]
    end

    subgraph "Code Entity Space (Anton & Cowork)"
        direction LR
        A --> |"Invokes"| C["AntonAgent.run()"]
        C --> |"Generates"| D["CodeCell"]
        B --> |"Calls"| E["ToolRegistry"]
        E --> |"Executes"| F["DataVaultConnector"]
    end

    subgraph "Implementation Details"
        C --- |"Defined in"| G["anton.agent:AntonAgent"]
        D --- |"Managed by"| H["cowork.server.api.scratchpads"]
        F --- |"Located in"| I["backend/data-vault"]
    end
```
Sources: [README.md:57-63](), [Makefile:1-4]()

## 2. Runtime Injection via `uv --with`

Anton is not a hard dependency of the `cowork-server` package. Instead, it is injected into the server's environment at runtime. This "side-loading" mechanism ensures that the server remains agent-agnostic while allowing Anton to access the server's internal libraries.

### Injection Mechanism
The `Makefile` manages this injection using the `uv` tool. When installing or running the server, the `ANTON_REF` environment variable determines which version of the agent is pulled from GitHub and injected into the environment [Makefile:30-32]().

*   **Standard Injection**: Uses the `--with` flag to add the `anton-agent` package to the `cowork-server` execution context [Makefile:32-32]().
*   **Local Development**: In `make dev` or `make server-local`, the server is run with `reload-dir` pointing to the local `backend/core_agent/anton` directory, allowing for real-time code changes without re-installation [Makefile:60-62](), [Makefile:152-160]().

**Diagram: Runtime Injection Flow**
```mermaid
sequenceDiagram
    participant M as Makefile (make server)
    participant U as uv (Tool Manager)
    participant S as cowork-server (API)
    participant A as anton-agent (GitHub/Local)

    M->>U: "uv tool install cowork-server --with anton-agent@REF"
    U->>A: Fetch specific "AGENT_REF"
    U->>S: Install Server + Inject Agent into .venv
    S->>A: "import anton" (Success)
```
Sources: [Makefile:29-32](), [Makefile:146-150](), [Makefile:152-160]()

## 3. Alternative Agent: Hermes

While Anton is the default, the platform supports the **Hermes** agent harness [README.md:61-61](). Hermes serves as a lightweight alternative or a harness for different reasoning models.

*   **Storage**: Hermes data and configuration are stored in `~/.cowork/hermes` [Makefile:97-97]().
*   **Swapping**: The agentic pipeline allows users to switch between Anton and Hermes via the frontend, which sends the selected agent identifier to the `cowork-server` response engine.

## 4. Key Implementation Details

### Data Persistence and State
Anton's operational state (such as provider API keys and specific agent environment variables) is stored in the `~/.anton` directory [Makefile:96-96](). This is distinct from the general platform database stored in `~/.cowork` [Makefile:97-97]().

### Dependency Management
Anton uses `uv` for its own internal dependency management. The `backend/core_agent/uv.lock` file ensures reproducible builds for the agent's specific requirements [Makefile:53-54]().

### Clean Slate (Flush)
The `make flush` command is used to completely reset the agent's environment. It performs the following actions related to the core agent:
1.  Uninstalls the `anton-agent` uv tool [Makefile:110-110]().
2.  Deletes the agent's virtual environment in `backend/core_agent/.venv` [Makefile:111-111]().
3.  Removes the `~/.anton` configuration directory [Makefile:112-112]().

Sources: [README.md:92-93](), [Makefile:90-113]()

---

# Page: Backend: data-vault

# Backend: data-vault

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [docs/api.html](docs/api.html)

</details>



The `data-vault` submodule (located at `backend/data-vault`) serves as the secure credential storage and data connectivity engine for the MindsHub platform. It acts as a specialized vault that bridges third-party services (e.g., BigQuery, Postgres, HubSpot, Notion) with the agentic pipeline, ensuring that sensitive credentials remain encrypted and are never exposed in raw form to the Large Language Models (LLMs) or the agent harnesses.

### Purpose and Scope
The primary role of the `data-vault` is to manage **Connectors**. While the `core_api` manages the high-level metadata and relationship of connectors within a project, the `data-vault` handles the technical implementation:
*   **Secure Storage**: Encrypting and storing API keys, OAuth tokens, and database credentials.
*   **Connection Definition**: Defining the schema and requirements for different third-party integrations.
*   **Scoped Access**: Providing agents with a functional interface to interact with data sources without granting them direct access to the underlying secrets [README.md:57-59]().

### Data Flow and Architecture

The `data-vault` is integrated into the broader MindsHub architecture as a backend component that supports both the `core_api` (for management) and the `core_agent` (for execution).

#### Credential Lifecycle Diagram
This diagram illustrates how credentials flow from the user interface into the secure vault and are eventually utilized by the agent.

**Credential Flow: UI to Agent**
```mermaid
graph TD
    subgraph "Frontend Space"
        UI["Connector Settings UI"]
    end

    subgraph "Code Entity Space (core_api)"
        API_POST["POST /connectors"]
        DB_META["cowork.db (Metadata)"]
    end

    subgraph "Code Entity Space (data-vault)"
        DV_HANDLER["Vault Handler"]
        ENC["Encryption Logic"]
        STORAGE["Secure Credential Store"]
    end

    subgraph "Agent Space (core_agent)"
        ANTON["Anton Agent"]
        TOOL_CALL["Connector Tool Call"]
    end

    UI -->|Raw Credentials| API_POST
    API_POST -->|Save Metadata| DB_META
    API_POST -->|Encrypt & Store| DV_HANDLER
    DV_HANDLER --> ENC
    ENC --> STORAGE
    ANTON -->|Requests Data| TOOL_CALL
    TOOL_CALL -->|Authorized Request| DV_HANDLER
    DV_HANDLER -->|Decrypts| ENC
    ENC -->|Temporary Session| STORAGE
```
Sources: [README.md:57-61](), [Makefile:4-4]()

### Connector Definition and Encryption

Connectors are defined by their provider type and a specific set of configuration parameters. The vault ensures that these parameters are encrypted at rest.

#### Supported Integrations
The vault manages connections to a variety of systems, categorized into:
*   **Data Warehouses/Databases**: BigQuery, Postgres, Snowflake.
*   **SaaS Applications**: HubSpot, Salesforce, Zendesk.
*   **Productivity Tools**: Notion, Linear, Gmail, Google Drive.
*   **Communication**: Slack, Discord.

#### Implementation Details
The `data-vault` submodule is structured to allow the `core_api` to invoke it as a dependency. When a user creates a "Connection" in the UI, the following occurs:
1.  **Validation**: The vault validates that the provided credentials meet the schema required for that specific provider.
2.  **Encryption**: Credentials are encrypted using system-level keys (often stored in `~/.anton` or environment variables) before being persisted [README.md:92-93]().
3.  **Abstraction**: The vault exposes a "Tool" interface. Instead of the agent seeing `API_KEY=xyz`, it sees a tool called `read_hubspot_contacts`.

Sources: [README.md:57-59](), [Makefile:94-98]()

### Integration with Agentic Pipeline

The `data-vault` is a critical component for the **Model Router** and the **Open Agents** (Anton and Hermes). When an agent needs to perform an action on an external system, it does not "know" the password. Instead, it interacts with the vault's service layer.

**Agent-Vault Interaction**
```mermaid
sequenceDiagram
    participant A as Anton (core_agent)
    participant V as Data Vault
    participant E as External API (e.g., BigQuery)

    A->>V: call_tool("bigquery_query", {query: "SELECT..."})
    Note over V: Retrieve Encrypted Creds
    V->>V: Decrypt Credentials
    V->>E: Execute Query with Auth Header
    E-->>V: Return JSON Data
    V-->>A: Return Clean Data (No Keys)
```
Sources: [README.md:59-61](), [Makefile:29-32]()

### Development and Management

Developers working on the `data-vault` interact with it through the superproject's `Makefile`.

#### Submodule Configuration
The `data-vault` is pinned as a submodule in the parent repository. To prevent local changes from cluttering the superproject's status, it is configured with `ignore = all` [Makefile:116-119]().

#### Key Commands
| Action | Command | File Reference |
| :--- | :--- | :--- |
| **Sync Submodule** | `make baseline` | [Makefile:135-137]() |
| **Pin New Version** | `make pin` | [Makefile:139-144]() |
| **Wipe Credentials** | `make flush` | [Makefile:100-113]() |

The `make flush` command is particularly important for security testing, as it wipes the local `~/.anton` directory where provider keys and encryption configurations are typically cached during development [README.md:92-93]().

Sources: [Makefile:4-4](), [Makefile:100-113](), [Makefile:139-144]()

---

# Page: Developer Setup and Local Development

# Developer Setup and Local Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [docs/setup.html](docs/setup.html)

</details>



This page serves as the high-level entry point for engineers setting up the MindsHub platform for local development. It outlines the two primary execution paths—**Local Source** (web-based) and **Electron Desktop Server**—and explains the specialized Git submodule workflow used to manage the multi-repo architecture.

## Execution Paths

The platform supports two distinct ways to run the environment locally. Both paths share the same underlying data persistence layer but differ in how they package and execute the backend services.

| Path | Execution Method | Primary Use Case |
| :--- | :--- | :--- |
| **Local Source** | `make dev` / `make dev-web` | Rapid frontend and API development with Hot Module Replacement (HMR) and Python `--reload`. |
| **Desktop Server** | `make app` / `make app-local` | Testing the Electron integration, auto-update logic, and `uv tool` installation flow. |

For a deep dive into the specific commands for these paths, see [Makefile Reference and Module-Branch Workflow](#3.2).

### System Component Association
The following diagram bridges the high-level run paths to the specific code entities and scripts responsible for their execution.

**Run Path to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Local Source Path"
        A["make dev-web"] --> B["frontend/package.json: dev:web"]
        B --> C["vite --mode development"]
        C --> D["cowork-server (local venv)"]
    end

    subgraph "Desktop Server Path"
        E["make app"] --> F["frontend/src/main/index.ts"]
        F --> G["ensureServer()"]
        G --> H["uv tool install cowork-server"]
    end

    D -- "Shared DB" --> I["~/.cowork/cowork.db"]
    H -- "Shared DB" --> I
```
Sources: [CLAUDE.md:89-99](), [frontend/src/main/server-source.ts:1-20]() (implied by logic in CLAUDE.md)

---

## Getting Started

Setting up the environment requires specific versions of Node.js, Python, and the `uv` package manager. Because the project relies on four submodules (`frontend`, `core_api`, `core_agent`, and `data-vault`), the initialization process involves recursive cloning and specific environment variable configurations.

**Key Requirements:**
*   **Submodule Initialization:** The repository uses an `ignore = all` strategy in `.gitmodules` to keep the parent repository clean during active development [CLAUDE.md:74-77]().
*   **Authentication Bypass:** For local web development, `VITE_SKIP_AUTH=true` must be set to bypass Keycloak redirects [CLAUDE.md:142-150]().
*   **API Keys:** An `ANTON_ANTHROPIC_API_KEY` is generally required for the agentic pipeline to function.

For step-by-step instructions, see [Environment Setup](#3.1).

---

## Development Workflow

The platform uses a "Module-Branch" workflow facilitated by a `Makefile`. This allows developers to work on feature branches across different repositories simultaneously without causing noise in the superproject's `git status`.

**Workflow Summary:**
1.  **Define Refs:** Set desired branches for each submodule in `dev.env` [CLAUDE.md:79-85]().
2.  **Sync State:** Use `make use` to check out the specified branches across all submodules [CLAUDE.md:92-92]().
3.  **Iterate:** Run `make dev` for live-reloading development [CLAUDE.md:99-99]().
4.  **Pin:** Use `make pin` to update the superproject's pointers once changes are merged [CLAUDE.md:101-101]().

For the full command reference and branch management details, see [Makefile Reference and Module-Branch Workflow](#3.2).

---

## Data and Recovery

Both the local source and the Electron app store persistent data (SQLite databases, logs, and artifacts) in two hidden directories in the user's home folder: `~/.cowork` and `~/.anton` [CLAUDE.md:175-176]().

**Persistence Mapping**
```mermaid
graph LR
    subgraph "User Home Directory"
        DOT_COWORK[".cowork/"]
        DOT_ANTON[".anton/"]
    end

    subgraph "Code Entities"
        DB["cowork.db"]
        KEY["anton.env"]
    end

    DOT_COWORK --> DB
    DOT_ANTON --> KEY
    
    DB -- "Accessed by" --> API["backend/core_api"]
    KEY -- "Accessed by" --> AGENT["backend/core_agent"]
```
Sources: [CLAUDE.md:107-109](), [CLAUDE.md:175-176]()

If the environment becomes unstable due to database migration mismatches between the desktop app and the dev server, the `make flush` command provides a "factory reset" for the local development environment [CLAUDE.md:160-165]().

For details on state management and recovery, see [Data Persistence and the make flush Recovery Procedure](#3.3).

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [Makefile](Makefile)
- [dev.env.example](dev.env.example)
- [docs/setup.html](docs/setup.html)

</details>



This page provides a comprehensive guide to setting up the MindsHub development environment. The platform utilizes a superproject architecture with four Git submodules, requiring specific synchronization of Node.js and Python environments to ensure interoperability between the frontend, the FastAPI backend, and the agentic reasoning engine.

## Prerequisites

Before cloning the repository, ensure the following runtimes and tools are installed:

| Tool | Version | Purpose |
| :--- | :--- | :--- |
| **Node.js** | `^20.x` | Frontend development and Electron packaging. |
| **Python** | `^3.12` | Backend services (`core_api` and `core_agent`). |
| **uv** | Latest | Extremely fast Python package installer and resolver. |
| **Git** | Latest | Managing the superproject and its submodules. |

Sources: [Makefile:149](), [docs/setup.html:7-8]()

## Initial Repository Setup

The repository uses Git submodules to manage its core components. The submodules are configured with `ignore = all` to prevent daily development work from cluttering the superproject's status.

### 1. Cloning the Repository
Clone the superproject and initialize all submodules recursively:
```bash
git clone https://github.com/mindsdb/mindshub.git
cd mindshub
make baseline
```
The `make baseline` target executes `git submodule update --init --recursive` to snap every submodule to the specific commits pinned by the superproject [[Makefile:135-137]()] [[Makefile:116-119]()].

### 2. Environment Variables
Copy the example environment file to configure your local development branches:
```bash
cp dev.env.example dev.env
```
The `dev.env` file allows you to specify which branch each submodule should track. If left unset, they default to `main` [[dev.env.example:1-21]()] [[Makefile:18-21]()].

### 3. Dependency Installation
Run the unified setup command to install all NPM packages and create Python virtual environments via `uv`:
```bash
make setup
```
This target performs the following actions:
- `npm ci` in the `frontend/` directory [[Makefile:47-49]()].
- `uv sync` in `backend/core_api/` [[Makefile:50-51]()].
- `uv sync` in `backend/core_agent/` [[Makefile:53-54]()].

## Implementation Detail: Local Development Paths

MindsHub supports two primary local development workflows: **Desktop Source** and **Web Browser**. Both workflows rely on `uvicorn` to serve the FastAPI backend while monitoring changes in both the API and the Agent source code.

### Natural Language to Code Entity Mapping: Setup & Run
This diagram illustrates how the `Makefile` targets orchestrate the underlying system components and environment variables.

"Setup & Execution Flow"
```mermaid
graph TD
    subgraph "Command Space"
        MS["make setup"]
        MD["make dev"]
        MDW["make dev-web"]
    end

    subgraph "Entity Space"
        UV["uv sync"]
        NPM["npm ci"]
        UVI["uvicorn cowork.server:app"]
        VITE["vite dev"]
    end

    subgraph "Environment Configuration"
        VA["ANTON_ANTHROPIC_API_KEY"]
        VS["VITE_SKIP_AUTH"]
    end

    MS -->|Executes| UV
    MS -->|Executes| NPM
    MD -->|Starts| UVI
    MD -->|Starts| VITE
    MDW -->|Starts| UVI
    MDW -->|Starts| VITE
    
    UVI -.->|Requires| VA
    VITE -.->|Optional| VS
```
Sources: [Makefile:56-70](), [dev.env.example:1-10]()

## Local Web Development & Authentication

When developing for the web (using `make dev-web`), you may want to bypass the standard authentication flow to iterate quickly on UI components.

### VITE_SKIP_AUTH
Setting `VITE_SKIP_AUTH=true` in your environment allows the frontend to operate without a valid session token from the backend, which is useful for local-only development where security is not a concern.

### First-Time Symlink Fix
In some environments, specifically when switching between Electron and Web builds, the Vite dev server may encounter issues with submodule path resolution. Running `make setup` again typically refreshes the internal symlinks and `node_modules` structure required for the renderer to find the backend types [[Makefile:56-57]()].

## Required API Keys

The `core_agent` (Anton) requires a valid LLM provider key to function. By default, the platform is optimized for Anthropic's Claude models.

1. Create a `.env` file or export the variable in your shell:
   ```bash
   export ANTON_ANTHROPIC_API_KEY="your-api-key-here"
   ```
2. This key is consumed by the `anton` agent during the reasoning loop to generate responses and code artifacts.

Sources: [Makefile:32](), [Makefile:104-105]()

## System Architecture Mapping

The environment setup links several distinct repositories into a unified runtime. The `Makefile` acts as the bridge between these entities.

"Submodule to Filesystem Mapping"
```mermaid
graph LR
    subgraph "Superproject (mindshub)"
        M["Makefile"]
        D["dev.env"]
    end

    subgraph "Submodules (backend/)"
        API["core_api (cowork-server)"]
        AGENT["core_agent (anton)"]
        VAULT["data-vault"]
    end

    subgraph "Submodules (frontend/)"
        FE["frontend (cowork)"]
    end

    M -->|Manages| API
    M -->|Manages| AGENT
    M -->|Manages| VAULT
    M -->|Manages| FE
    D -->|Configures REFs| M
```
Sources: [Makefile:1-4](), [Makefile:126-133]()

## Verification and Troubleshooting

### make refs
To verify which branches your environment is currently tracking, run:
```bash
make refs
```
This will print the current `FRONTEND_REF`, `API_REF`, and `AGENT_REF` being used by the build system [[Makefile:121-125]()].

### make flush (The "Nuclear" Option)
If the environment becomes corrupted (e.g., mismatched database migrations or broken virtual environments), use the `flush` target to reset the system to a clean state:
```bash
make flush
```
This command removes:
- All submodule virtual environments (`.venv`).
- The local `uv` tool installation of `cowork-server`.
- User data directories: `~/.anton` and `~/.cowork` (including the SQLite database) [[Makefile:100-113]()].

Sources: [Makefile:100-113](), [Makefile:121-125]()

---

# Page: Makefile Reference and Module-Branch Workflow

# Makefile Reference and Module-Branch Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CLAUDE.md](CLAUDE.md)
- [Makefile](Makefile)
- [dev.env.example](dev.env.example)

</details>



This page provides a comprehensive technical reference for the MindsHub `Makefile` and the underlying "Module-Branch" workflow. The MindsHub repository acts as a superproject managing four critical submodules: the frontend, the core API, the autonomous agent (Anton), and the data vault. To facilitate rapid development across these independent repositories without constant merge conflicts in the superproject, a specialized Git strategy and a set of automation targets are employed.

## The Module-Branch Workflow

The MindsHub platform uses a "Clean Superproject" strategy. Traditionally, Git submodules cause noise in `git status` whenever a submodule is on a different commit than what the parent repo pins. MindsHub bypasses this by setting `ignore = all` for every submodule in the `.gitmodules` file [ .gitmodules:1-16 ]().

### Core Workflow Principles
1.  **Isolation**: Day-to-day branch work in a submodule never shows up as a change in the superproject [ CLAUDE.md:74-77 ]().
2.  **Deliberate Pinning**: Submodule pointers (pins) only move when a developer explicitly runs `make pin` [ Makefile:139-144 ]().
3.  **Ref Overrides**: Developers use a local `dev.env` file to specify which branches (`REFs`) they are working on across the different modules [ Makefile:10-16 ]().
4.  **Unified Execution**: Both the local source development (`make dev`) and the Electron desktop app installation (`make server`) respect the same `REF` variables defined in `dev.env` [ Makefile:23-28 ]().

### Branch Selection Logic
The `Makefile` implements a hierarchical selection for module branches. If a specific module ref (e.g., `API_REF`) is not provided, it defaults to the global `REF` variable, which itself defaults to `main` [ Makefile:18-21 ]().

| Variable | Description | Default |
| :--- | :--- | :--- |
| `REF` | The default branch for all modules | `main` |
| `FRONTEND_REF` | Override for the `frontend` submodule | `$(REF)` |
| `API_REF` | Override for the `backend/core_api` submodule | `$(REF)` |
| `AGENT_REF` | Override for the `backend/core_agent` submodule | `$(REF)` |

**Sources:** [ Makefile:10-32 ](), [ CLAUDE.md:68-85 ](), [ .gitmodules:1-16 ]()

---

## Makefile Target Reference

### Development & Execution
These targets are used for running the platform from the local source code checked out in the submodules.

*   **`make setup`**: Installs all dependencies. It runs `npm ci` for the frontend and `uv sync` for the API and Agent submodules to create local virtual environments [ Makefile:56 ]().
*   **`make dev`**: Runs the Desktop development environment. It starts the FastAPI `uvicorn` server with hot-reload enabled for both the API and Agent source directories, while simultaneously starting the Vite development server for the frontend [ Makefile:58-63 ]().
*   **`make dev-web`**: Similar to `make dev`, but specifically configures the frontend for a web browser environment (`BUILD_TARGET=web`) and opens the browser [ Makefile:65-70 ]().
*   **`make watch`**: An alias for `make dev`, providing live-reloading for both the Electron app and the Python backend [ CLAUDE.md:99 ]().

### Module Management
These targets manage the state of the Git submodules relative to the superproject.

*   **`make refs`**: Prints the currently active branches for each module as determined by `dev.env` and defaults [ Makefile:121-124 ]().
*   **`make use`**: Performs a `git checkout` in each submodule to match the branches defined in your `dev.env` [ Makefile:126-133 ]().
*   **`make baseline`**: Resets all submodules to the exact commits currently pinned by the superproject [ Makefile:135-137 ]().
*   **`make pin`**: Records the current commit SHAs of all submodules and creates a "chore: bump submodule pins" commit in the superproject [ Makefile:139-144 ]().

### Desktop App & Server Tooling
The Electron application does not run against local source by default; it installs the backend as a `uv` tool.

*   **`make server`**: Reinstalls the `cowork-server` and `anton-agent` tools from the remote GitHub repositories using the branches specified in `API_REF` and `AGENT_REF` [ Makefile:146-150 ]().
*   **`make server-local`**: Installs the `cowork-server` tool directly from the local `backend/core_api` directory. This allows testing uncommitted backend changes within the actual Electron app [ Makefile:152-156 ]().
*   **`make app`**: Launches the Electron app. It sets `COWORK_SERVER_DISABLE_AUTOUPDATE=1` to prevent the app from overwriting your custom-installed server branch [ Makefile:162-163 ]().
*   **`make app-local`**: A convenience target that runs `server-local` and then launches the `app` [ CLAUDE.md:97 ]().
*   **`make pack-local`**: Builds a macOS `.app` bundle from local source in a way that avoids iCloud sync issues by using `/tmp` for the build process [ CLAUDE.md:98 ]().

### Cleanup
*   **`make flush`**: A destructive target that wipes all local virtual environments, uninstalls the `uv` tools, and deletes the `~/.anton` and `~/.cowork` data directories. This returns the system to a "pre-install" state [ Makefile:100-113 ]().

**Sources:** [ Makefile:34-163 ](), [ CLAUDE.md:87-109 ]()

---

## Technical Implementation Diagrams

### Workflow: From `dev.env` to Execution
This diagram illustrates how natural language branch names in `dev.env` are translated into code execution paths.

```mermaid
graph TD
    subgraph "Natural Language Space (Configuration)"
        ENV["dev.env file"]
        B_API["API_REF=feat/new-api"]
        B_AGT["AGENT_REF=feat/new-logic"]
    end

    subgraph "Code Entity Space (Makefile Logic)"
        MK_VARS["Makefile Variables"]
        USE["make use"]
        SRV["make server"]
        DEV["make dev"]
    end

    subgraph "System State (Filesystem & Tools)"
        SUB_API["backend/core_api (Git Repo)"]
        SUB_AGT["backend/core_agent (Git Repo)"]
        UV_TOOL["uv tool install (cowork-server)"]
        PYTHON["uvicorn --reload"]
    end

    ENV --> B_API
    ENV --> B_AGT
    B_API --> MK_VARS
    B_AGT --> MK_VARS

    MK_VARS -- "git checkout" --> USE
    USE --> SUB_API
    USE --> SUB_AGT

    MK_VARS -- "git+https://...@{REF}" --> SRV
    SRV --> UV_TOOL

    SUB_API -- "Source Path" --> DEV
    SUB_AGT -- "Source Path" --> DEV
    DEV --> PYTHON
```
**Sources:** [ Makefile:10-32 ](), [ Makefile:126-133 ](), [ Makefile:146-150 ](), [ Makefile:58-63 ]()

### Data Flow: Submodule Pinning vs. Local Development
This diagram shows the relationship between the superproject's pinned state and the developer's local overrides.

```mermaid
graph LR
    subgraph "Superproject (minds-platform)"
        PIN["Pinned SHAs (index)"]
        GITMOD[".gitmodules: ignore=all"]
    end

    subgraph "Developer Local Environment"
        DEV_ENV["dev.env Overrides"]
        L_SRC["Local Source Code"]
    end

    subgraph "Submodule Repositories"
        API["cowork-server"]
        AGT["anton"]
        FRNT["cowork"]
    end

    PIN -- "make baseline" --> API
    PIN -- "make baseline" --> AGT
    
    DEV_ENV -- "make use" --> API
    DEV_ENV -- "make use" --> AGT
    
    API -- "make pin" --> PIN
    AGT -- "make pin" --> PIN
    
    GITMOD -- "Suppresses" --> STATUS["git status noise"]
    L_SRC -- "Reflected in" --> API
```
**Sources:** [ Makefile:115-144 ](), [ .gitmodules:1-16 ](), [ CLAUDE.md:120-129 ]()

---

## The `make flush` Recovery Procedure

The `make flush` target is the primary recovery mechanism for a broken development environment. It addresses the fact that the platform persists state in multiple locations that are not automatically cleaned by `git` or `npm`.

### What is Removed?
1.  **Submodule Virtualenvs**: `backend/core_api/.venv` and `backend/core_agent/.venv` [ Makefile:111 ]().
2.  **Global UV Tools**: The `cowork-server` (and legacy `anton-agent`) installed via `uv tool install`, which are used by the Electron app [ Makefile:109-110 ]().
3.  **Application Data**: 
    *   `~/.anton`: Contains provider API keys and environment configurations [ Makefile:112 ]().
    *   `~/.cowork`: Contains the `cowork.db` SQLite database, `hermes` artifacts, and project files [ Makefile:112 ]().

### When to use it?
*   **Migration Mismatch**: If the local source (`make dev`) has run a database migration that the Electron app's server version does not yet support, the app will crash. `make flush` resets the database [ CLAUDE.md:107-109 ]().
*   **Dependency Corruption**: If `uv sync` or `npm install` enters an inconsistent state.
*   **Fresh Start**: To test the onboarding flow from scratch.

**Sources:** [ Makefile:90-113 ](), [ CLAUDE.md:160-176 ]()

---

# Page: Data Persistence and the make flush Recovery Procedure

# Data Persistence and the make flush Recovery Procedure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [docker-compose.yml](docker-compose.yml)
- [docs/setup.html](docs/setup.html)

</details>



This page details how MindsHub manages persistent state across different execution environments, the directory structure utilized for user data and configuration, and the safety mechanisms provided to reset the environment to a clean state.

## Persistent State Directories

MindsHub persists data in two primary hidden directories within the user's home directory. This separation ensures that core agent configurations are decoupled from application-specific project data.

### 1. The `~/.anton` Directory
This directory is managed by the **core_agent** (Anton) and serves as the primary configuration hub for LLM providers and agentic behavior.
*   **Purpose**: Stores provider API keys, global environment variables for the agent, and agent-specific logs.
*   **Key File**: `.env` (contains `ANTON_ANTHROPIC_API_KEY` and other provider credentials).

### 2. The `~/.cowork` Directory
This is the main state directory for the **core_api** (cowork-server). It contains all user-generated content and the relational state of the application.
*   **`cowork.db`**: The SQLite database that stores Projects, Conversations, Artifact metadata, and Skill definitions.
*   **`hermes/`**: Stores local state and cache for the Hermes agent harness.
*   **`projects/`**: A directory containing file-based assets or temporary project data.

### Data Flow and Code Entities

The following diagram illustrates how the system components interact with these persistence layers.

**Persistence Architecture: Code to Storage Mapping**
```mermaid
graph TD
    subgraph "Code Space"
        API["core_api (cowork-server)"]
        AGENT["core_agent (Anton)"]
        DOCKER["docker-compose.yml"]
    end

    subgraph "Storage Space (Host FS)"
        COWORK_DIR["~/.cowork"]
        ANTON_DIR["~/.anton"]
        DB["cowork.db (SQLite)"]
        ENV[".env (Keys)"]
    end

    API -->|Read/Write| DB
    API -->|Manage| COWORK_DIR
    AGENT -->|Read Config| ENV
    AGENT -->|Manage| ANTON_DIR
    DOCKER -->|Volume Mount| COWORK_DIR
```
**Sources**: [Makefile:96-97](), [docker-compose.yml:9-12](), [Makefile:104-105]()

---

## Database Implementation: cowork.db

The system uses a shared SQLite database located at `~/.cowork/cowork.db`. This database is the single source of truth for the `core_api`.

### Connection Configuration
The database location is controlled via the `DATABASE_URI` environment variable. In a standard local or Electron installation, this defaults to the home directory path. In a Docker environment, this path is mapped to a persistent volume.

| Environment | DATABASE_URI |
| :--- | :--- |
| **Local/Electron** | `sqlite:////Users/<user>/.cowork/cowork.db` |
| **Docker** | `sqlite:////home/cowork/.cowork/cowork.db` |

**Sources**: [docker-compose.yml:9-12](), [Makefile:112]()

---

## Migration and Compatibility Constraints

Because both the **Developer Source** (`make dev`) and the **Electron Desktop App** share the same `~/.cowork/cowork.db` file, developers must be cautious regarding database migrations.

1.  **Shared State**: Running `make dev` on a feature branch that includes database schema changes will migrate the local `cowork.db`. 
2.  **Compatibility Breakage**: If the production Electron app (which uses a stable version of `core_api`) attempts to read a database migrated by a newer dev branch, it may encounter errors if the migrations are not backwards compatible.
3.  **Path Consistency**: The `Makefile` ensures that whether running via `uv run` or `uv tool install`, the same `HOME` based paths are targeted to maintain state continuity.

**Sources**: [Makefile:23-28](), [Makefile:58-63]()

---

## The `make flush` Recovery Procedure

The `make flush` target is a destructive recovery tool designed to resolve environment corruption, dependency conflicts, or database schema mismatches by returning the machine to a "pre-install" state.

### Execution Flow
When a developer executes `make flush`, the system performs the following sequence:

1.  **Confirmation**: Prompts the user for confirmation (can be bypassed with `FORCE=1`).
2.  **Tool Uninstallation**: Removes the global `cowork-server` and `anton-agent` binaries installed via `uv tool`.
3.  **Venv Cleanup**: Deletes the local `.venv` directories in `backend/core_api` and `backend/core_agent`.
4.  **State Deletion**: Recursively removes `~/.anton` and `~/.cowork`, wiping all databases, keys, and projects.

**Recovery Logic Diagram**
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant MK as Makefile (make flush)
    participant UV as uv Toolchain
    participant FS as File System

    Dev->>MK: make flush FORCE=1
    MK->>UV: uv tool uninstall cowork-server
    MK->>UV: uv tool uninstall anton-agent
    MK->>FS: rm -rf backend/core_api/.venv
    MK->>FS: rm -rf backend/core_agent/.venv
    MK->>FS: rm -rf ~/.anton
    MK->>FS: rm -rf ~/.cowork
    Note over FS: Machine is now in Pre-Install State
    MK-->>Dev: ✓ Flushed. Run 'make setup'
```

### Key Target Implementation
The implementation in the `Makefile` ensures that no artifacts are left behind:
[Makefile:100-113]()

```makefile
flush:
	-uv tool uninstall cowork-server
	-uv tool uninstall anton-agent
	rm -rf $(API)/.venv $(AGENT)/.venv
	rm -rf $$HOME/.anton $$HOME/.cowork
```

**Sources**: [Makefile:90-113]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/setup.html](docs/setup.html)

</details>



MindsHub Cowork is designed for flexible deployment across multiple environments, ranging from local desktop use to enterprise-grade VPC infrastructure. This flexibility ensures that users maintain full control over their data, models, and execution environment [README.md:120-123]().

The platform supports three primary deployment targets:
1.  **Desktop Application**: A cross-platform Electron-based app for macOS and Windows that bundles the frontend and backend into a single package [README.md:44-45]().
2.  **Web SPA**: A browser-based Single Page Application that connects to a remote or local `cowork-server` instance [README.md:43]().
3.  **Docker / VPC**: Containerized deployment using Docker Compose, suitable for private clouds, on-premise servers, or air-gapped environments [README.md:120-123]().

### Deployment Architecture Overview

The following diagram illustrates how the different deployment targets relate to the core code entities and the "Natural Language Space" (the user's intent to deploy).

**System Deployment Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        A["'I want a local app'"]
        B["'I want to host for my team'"]
        C["'I want to run in a browser'"]
    end

    subgraph "Code Entity Space"
        direction TB
        subgraph "Desktop Target"
            D["Electron Wrapper"]
            E["cowork-server (uv tool)"]
            F["Anton Agent"]
        end

        subgraph "Web/Docker Target"
            G["web.Dockerfile"]
            H["api.Dockerfile"]
            I["nginx.conf"]
        end

        subgraph "Shared Core"
            J["mindsdb/cowork (Frontend)"]
            K["mindsdb/cowork-server (API)"]
            L["mindsdb/anton (Agent)"]
        end
    end

    A --> D
    B --> G
    B --> H
    C --> J

    D -.-> J
    E -.-> K
    G -.-> J
    H -.-> K
    H -.-> L
```
Sources: [README.md:35-38](), [README.md:120-123]()

---

### Desktop Application (Electron)

The Desktop deployment target provides the most seamless user experience by packaging the `cowork-server` (backend) and the Electron-based frontend into a single executable. It utilizes the `uv` tool to manage the backend lifecycle and supports automated updates unless explicitly disabled via environment variables [README.md:84-89]().

Key features of the Desktop deployment include:
*   **Packaging Pipeline**: Automated builds for macOS (`.pkg`) and Windows (`.exe`) via `make dist-mac` and `make dist-win` [README.md:87-88]().
*   **Local Development Builds**: The `make pack-local` command allows developers to create a macOS `.app` bundle from uncommitted local source code, bypassing the need for remote pushes [README.md:89](), [README.md:113]().
*   **Backend Management**: The server is installed as a `uv` tool, ensuring a clean, isolated Python environment for the API and agentic reasoning [README.md:92]().

For detailed technical specifications on Electron packaging and local app building, see **[Desktop Application (Electron)](#4.1)**.

---

### Docker and Web Deployment

For team-based or cloud-hosted environments, MindsHub provides a robust Docker-based deployment strategy. This path separates the frontend (Web SPA) from the backend (API) and uses a reverse proxy to manage traffic.

**Container Interaction Model**
```mermaid
sequenceDiagram
    participant User as "Web Browser"
    participant Nginx as "nginx.conf (Reverse Proxy)"
    participant Web as "web.Dockerfile (Vite SPA)"
    participant API as "api.Dockerfile (cowork-server)"
    participant Vol as "cowork-data (Volume)"

    User->>Nginx: Request /
    Nginx->>Web: Serve Static Assets
    User->>Nginx: API Request /api/v1
    Nginx->>API: Proxy to FastAPI
    API->>Vol: Persist SQLite (cowork.db)
    API->>Vol: Store Artifacts/Memories
```
Sources: [README.md:35-37](), [README.md:92]()

Key components of the Docker/Web stack:
*   **Containerization**: Separate Dockerfiles for the `web` (Vite-built SPA) and `api` (Python 3.12-slim with `uv` and `cowork-server`) services.
*   **Orchestration**: A `docker-compose` setup that links the services, configures `nginx` as a reverse proxy, and manages the `cowork-data` volume for persistent storage of the SQLite database and artifacts [README.md:92]().
*   **Configuration**: Environment variables control model routing, API keys, and auth-skipping for private VPC deployments.

For instructions on configuring Docker Compose, Nginx, and environment variables, see **[Docker and Web Deployment](#4.2)**.

---

### Deployment Summary Table

| Target | Primary Use Case | Build Command | Key Technologies |
| :--- | :--- | :--- | :--- |
| **Desktop** | Individual local use | `make dist-mac` / `dist-win` | Electron, `uv`, Python 3.12 |
| **Web SPA** | Remote access / Cloud | `make dev-web` | Vite, TypeScript, React |
| **Docker** | VPC / On-prem / Team | N/A (Docker Compose) | Docker, Nginx, FastAPI |

Sources: [README.md:82-90](), [README.md:106-117]()

---

# Page: Desktop Application (Electron)

# Desktop Application (Electron)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [docs/setup.html](docs/setup.html)

</details>



The MindsHub desktop application is built using Electron and serves as a cross-platform wrapper for the Minds Cowork ecosystem. It integrates a TypeScript/Vite frontend with a bundled Python-based backend (`cowork-server`) managed via the `uv` package manager.

## Overview and Packaging Pipeline

The application supports three primary distribution formats: macOS (`.pkg`), Windows (`.exe`), and a specialized "local" macOS build (`.app`) designed for development and iCloud-safe execution. The packaging process is managed through the root `Makefile` and the `frontend` submodule.

### Packaging Commands

The following targets in the root `Makefile` drive the distribution process:

| Target | Description | Implementation |
|---|---|---|
| `make dist-mac` | Packages the production macOS desktop app (`.pkg`). | `npm --prefix frontend run dist:mac` [Makefile:75-76]() |
| `make dist-win` | Packages the production Windows desktop app (`.exe`). | `npm --prefix frontend run dist:win` [Makefile:78-79]() |
| `make pack-local` | Builds a macOS `.app` from local uncommitted source. | `cd frontend && npm run pack:mac` [Makefile:169-170]() |

### Data Flow: Packaging to Execution

The diagram below illustrates the relationship between the build commands and the resulting Electron artifacts.

**Packaging Pipeline and Artifacts**
```mermaid
graph TD
    subgraph "Build Commands"
        M_DM["make dist-mac"]
        M_DW["make dist-win"]
        M_PL["make pack-local"]
    end

    subgraph "Frontend Submodule (Electron Builder)"
        EB["electron-builder"]
        VITE["Vite Build"]
    end

    subgraph "Distribution Artifacts"
        PKG[".pkg (macOS Installer)"]
        EXE[".exe (Windows Installer)"]
        APP[".app (Local macOS Bundle)"]
    end

    M_DM --> EB
    M_DW --> EB
    M_PL --> EB
    EB --> PKG
    EB --> EXE
    EB --> APP
    VITE --> EB
```
Sources: [Makefile:75-80](), [Makefile:169-170](), [README.md:87-89]()

## Bundled Server Mechanism (uv)

Unlike traditional Electron apps that might bundle a static binary, MindsHub utilizes `uv` to manage a dynamic Python environment for the `cowork-server`. This allows the application to install or update the backend server independently of the frontend wrapper.

### Server Installation Logic

The Electron main process uses `uv tool install` to set up the backend. This is reflected in the `make server` and `make server-local` targets, which simulate the application's internal installation logic for developers.

*   **Remote Install**: Installs the server from a specific git ref (e.g., `main` or a feature branch) [Makefile:146-150]().
*   **Local Install**: Installs the server from the local `backend/core_api` directory, allowing for testing uncommitted changes [Makefile:152-157]().

### The `_ANTON_WITH` Injection
The backend server is frequently extended with the `anton` agent. During installation, if `AGENT_REF` is not set to `main`, the `uv` command injects the agent using the `--with` flag [Makefile:32-32]().

**Backend Dependency Injection**
```mermaid
graph LR
    subgraph "uv tool install"
        CS["cowork-server @ git"]
        AW["--with anton-agent @ git"]
    end

    subgraph "Runtime Environment"
        VENV["Managed Python Venv"]
        API["core_api (FastAPI)"]
        AGENT["core_agent (Anton)"]
    end

    CS --> VENV
    AW --> VENV
    VENV --> API
    VENV --> AGENT
```
Sources: [Makefile:29-32](), [Makefile:146-160]()

## Configuration and Flags

The application behavior can be modified using environment variables, particularly during development or specialized deployments.

### `COWORK_SERVER_DISABLE_AUTOUPDATE`
When running the application via `make app` or `make app-local`, the flag `COWORK_SERVER_DISABLE_AUTOUPDATE=1` is exported. This prevents the Electron main process from attempting to update the `cowork-server` via `uv` on startup, ensuring the app runs against the specific version manually installed by the developer [Makefile:163-167]().

### iCloud-Safe Builds (`make pack-local`)
Standard Electron development often involves running out of the `node_modules` directory, which can trigger massive sync overhead in iCloud-synced `Documents` or `Desktop` folders. The `make pack-local` target creates a standalone `.app` bundle in the `frontend/dist` folder, which is typically ignored by sync services and provides a more accurate "production-like" execution environment for macOS developers [Makefile:169-170](), [README.md:113-113]().

## System Recovery: `make flush`

Because the Electron app installs the server as a global `uv` tool and maintains state in user directories, a specialized cleanup target is provided to reset the environment.

The `make flush` command performs the following actions:
1.  Uninstalls the `cowork-server` and legacy `anton-agent` `uv` tools [Makefile:109-110]().
2.  Removes local submodule virtual environments (`.venv`) [Makefile:111-111]().
3.  Deletes the `~/.anton` directory (storing provider keys and `.env`) [Makefile:112-112]().
4.  Deletes the `~/.cowork` directory (storing the SQLite database, project files, and agent data) [Makefile:112-112]().

**Recovery Data Flow**
```mermaid
graph TD
    subgraph "User System"
        UV_TOOLS["uv tool (cowork-server)"]
        DOT_ANTON["~/.anton (Keys)"]
        DOT_COWORK["~/.cowork (DB/Projects)"]
        VENV_API["backend/core_api/.venv"]
    end

    FLUSH["make flush"]

    FLUSH -- "uv tool uninstall" --> UV_TOOLS
    FLUSH -- "rm -rf" --> DOT_ANTON
    FLUSH -- "rm -rf" --> DOT_COWORK
    FLUSH -- "rm -rf" --> VENV_API
```
Sources: [Makefile:100-113](), [README.md:92-92]()

---

# Page: Docker and Web Deployment

# Docker and Web Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker-compose.yml](docker-compose.yml)
- [docs/setup.html](docs/setup.html)

</details>



This page details the containerization and web deployment strategy for the MindsHub platform. The architecture utilizes Docker Compose to orchestrate two primary services: a FastAPI-based backend (`api`) and a React-based frontend (`web`), integrated via an Nginx reverse proxy.

## System Orchestration

The deployment is managed through a `docker-compose.yml` file that defines the service lifecycle, network dependencies, and persistent storage volumes.

### Docker Compose Architecture
The platform relies on a "healthy-start" dependency chain where the web frontend only initializes once the API backend passes its internal health checks.

| Service | Role | Key Configuration |
|:---|:---|:---|
| `api` | Backend Server | Python 3.12, `uv` package manager, SQLite persistence. |
| `web` | Frontend SPA | Nginx-hosted static assets, proxying to `api`. |
| `cowork-data` | Persistence | Local driver volume mapped to `/home/cowork/.cowork`. |

**Deployment Data Flow**
"The following diagram illustrates the interaction between the Docker services and the host environment."

```mermaid
graph TD
    subgraph "Docker Host"
        [HostPort:3000] --> |"HTTP"| WebService["web (Nginx)"]
        [HostPort:26866] --> |"REST/SSE"| APIService["api (FastAPI)"]
        
        subgraph "Services"
            WebService -- "Proxy /api" --> APIService
            APIService -- "Read/Write" --> DB[("cowork.db")]
        end
        
        subgraph "Volumes"
            DB -.-> Vol["cowork-data (Volume)"]
        end
    end

    style WebService stroke-dasharray: 5 5
    style APIService stroke-dasharray: 5 5
```
**Sources:** [docker-compose.yml:1-38]()

## Backend Service (`api`)

The backend service is built using `docker/api.Dockerfile`. It encapsulates the `cowork-server` and its agentic dependencies.

### Implementation Details
*   **Runtime:** Python 3.12-slim to minimize image footprint.
*   **Package Management:** Uses `uv` for high-performance dependency resolution.
*   **Environment Variables:**
    *   `COWORK_SERVER_HOST`: Set to `0.0.0.0` for container reachability [docker-compose.yml:7]().
    *   `COWORK_SERVER_PORT`: Defaults to `26866` [docker-compose.yml:8]().
    *   `DATABASE_URI`: Points to the persistent volume path `sqlite:////home/cowork/.cowork/cowork.db` [docker-compose.yml:9]().

### Health Check Lifecycle
The `api` service implements a health check to ensure the FastAPI server is ready to accept connections before the frontend starts.

```mermaid
sequenceDiagram
    participant Docker as Docker Engine
    participant API as api.Dockerfile (FastAPI)
    participant Web as web.Dockerfile (Nginx)

    Note over API: Start Period (20s)
    Docker->>API: urllib.request.urlopen('/health')
    alt status == 200
        API-->>Docker: Success
        Docker->>Web: Start Service
    else status != 200
        API-->>Docker: Failure
        Note over Docker: Retry (up to 3 times)
    end
```
**Sources:** [docker-compose.yml:16-32]()

## Frontend Service (`web`)

The frontend is packaged using `docker/web.Dockerfile`. It serves the compiled React/TypeScript assets and acts as a reverse proxy to prevent Cross-Origin Resource Sharing (CORS) issues in production environments.

### Nginx Configuration
The `web` service maps internal port `80` to host port `3000` [docker-compose.yml:29](). The underlying `nginx.conf` (referenced via the Dockerfile) handles:
1.  Serving the Single Page Application (SPA) index for all non-file routes.
2.  Proxying `/api/v1` requests to the `api` service at `http://api:26866`.
3.  Supporting Server-Sent Events (SSE) for agent response streaming by disabling proxy buffering.

**Sources:** [docker-compose.yml:24-34]()

## Data Persistence

Persistence is handled via a named volume `cowork-data`. This ensures that the SQLite database, uploaded artifacts, and agent memories persist across container restarts and image updates.

*   **Internal Path:** `/home/cowork/.cowork` [docker-compose.yml:12]()
*   **Volume Driver:** `local` [docker-compose.yml:37]()

## Deployment Procedure

To deploy the stack, the environment requires `docker` and `docker-compose`.

1.  **Configuration:** Define secrets (e.g., `ANTON_ANTHROPIC_API_KEY`) in the environment or a `.env` file [docker-compose.yml:10]().
2.  **Build and Run:**
    ```bash
    docker-compose up --build -d
    ```
3.  **Verification:** The `web` service will remain in a `starting` state until the `api` service health check returns `0` [docker-compose.yml:30-32]().

**Sources:** [docker-compose.yml:1-38](), [docs/setup.html:7-8]()

---

# Page: REST API Reference

# REST API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.html](docs/api.html)

</details>



The `cowork-server` (Backend) provides a versioned REST API (`/api/v1`) that serves as the primary interface for the Minds Cowork frontend and external integrations. It manages the lifecycle of agentic projects, multi-modal conversations, and the execution of reasoning tasks via a streaming response engine.

This page provides a high-level overview of the resource model and the functional groups within the API.

### API Resource Model

The API is structured around a hierarchical resource model where **Projects** act as the top-level container for all user activities. Within a project, **Conversations** track the interaction history, which in turn reference **Artifacts** (files/code) and **Scratchpads** (execution environments).

#### Core Entity Relationships
The following diagram illustrates how core code entities relate to one another within the `cowork-server` domain.

**System Entity Relationship Diagram**
```mermaid
graph TD
    subgraph "cowork-server (FastAPI)"
        Project["Project Entity"]
        Conversation["Conversation Entity"]
        Message["ConversationItem"]
        Response["Response Engine"]
        
        Project -->|"1:N"| Conversation
        Conversation -->|"1:N"| Message
        Message -->|"triggers"| Response
        
        subgraph "Extended Resources"
            Artifact["Artifact (File/Code)"]
            Scratchpad["Scratchpad (Notebook)"]
            Skill["Skill (Agent Tool)"]
            Connector["Connector (Data Source)"]
        end
        
        Project -->|"owns"| Artifact
        Project -->|"owns"| Scratchpad
        Project -->|"uses"| Skill
        Project -->|"uses"| Connector
    end
```
Sources: [docs/api.html:7-8](), [docs/api.html:122-123]()

---

### API Groups

The REST API is divided into two major functional groups, each detailed in its own child page.

#### 1. Core Resources: Projects, Conversations, and Responses
This group handles the fundamental state of the application. It includes the creation and management of projects and the message-passing infrastructure that facilitates AI interaction.

*   **Projects**: Endpoints for managing the root containers of work (`/projects`).
*   **Conversations**: Management of chat history and message items (`/conversations`).
*   **Response Engine**: The core logic for generating AI responses, supporting Server-Sent Events (SSE) for real-time streaming of agent reasoning and output.

For implementation details and endpoint specifications, see **[Core Resources: Projects, Conversations, and Responses](#5.1)**.

Sources: [docs/api.html:7-8](), [docs/api.html:122-123]()

#### 2. Artifacts, Scratchpads, Skills, Connectors, and Search
This group covers the "Agentic" capabilities of the platform—how the AI interacts with data, writes code, and persists knowledge.

*   **Artifacts**: Versioned hosting for files, code snippets, and UI components generated by the agent.
*   **Scratchpads**: A notebook-style API (`/scratchpads`) for executing code in isolated cells with streaming output.
*   **Skills & Connectors**: Management of agent tools and secure data source configurations.
*   **Memories & Search**: Endpoints for long-term agent memory and unified search across the project workspace.

For implementation details and endpoint specifications, see **[Artifacts, Scratchpads, Skills, Connectors, and Search](#5.2)**.

Sources: [docs/api.html:7-8](), [docs/api.html:122-123]()

---

### Request/Response Mapping
This diagram bridges the REST endpoints to the underlying logic within the `cowork-server` and `Anton` agent.

**API to Code Mapping**
```mermaid
sequenceDiagram
    participant Client as "Frontend / API Client"
    participant API as "cowork-server (REST API)"
    participant Agent as "core_agent (Anton/Hermes)"
    participant DB as "SQLite (cowork.db)"

    Client->>API: POST /api/v1/responses
    API->>DB: Fetch Project/Context
    API->>Agent: Invoke Agentic Pipeline
    Agent-->>API: Stream Tokens/Actions (SSE)
    API-->>Client: text/event-stream
```
Sources: [docs/api.html:7-8](), [docs/api.html:122-123]()

### Base URL and Authentication
In a standard deployment, the API is served relative to the backend host.
*   **Base URL**: `http://<host>:<port>/api/v1`
*   **Development**: When running locally with `VITE_SKIP_AUTH=1`, authentication is bypassed for easier testing.

Sources: [docs/api.html:126-128]()

---

# Page: Core Resources: Projects, Conversations, and Responses

# Core Resources: Projects, Conversations, and Responses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.html](docs/api.html)

</details>



This page documents the primary REST API resources of the `cowork-server` (MindsHub Core API) that facilitate project organization, chat-based interactions, and the asynchronous response generation engine. These resources form the backbone of the agentic workspace, allowing users to organize work into logical containers (Projects), engage in multi-turn dialogues (Conversations), and receive real-time updates via Server-Sent Events (SSE).

## 1. Projects
Projects serve as the top-level organizational unit in MindsHub. All conversations, artifacts, and memories are scoped to a specific project.

### Endpoints
*   `GET /projects`: Retrieves a list of all active projects.
*   `POST /projects`: Creates a new project. Requires a `name` and optional `description`.
*   `PATCH /projects/{id}`: Updates project metadata or marks a project as archived.

### Data Flow
When a project is created, the `cowork-server` initializes a workspace context. This context is used by the agentic pipeline to filter relevant memories and skills specific to that project's domain.

**Sources:** [docs/api.html:7-8](), [docs/api.html:12-13]()

---

## 2. Conversations
Conversations represent an ongoing dialogue between a user and the AI agent (Anton). Each conversation is linked to a parent Project.

### Endpoints
*   `GET /conversations`: Lists conversations within the current project context.
*   `POST /conversations`: Starts a new conversation thread.
*   `GET /conversations/{id}/items`: Retrieves the full history of a conversation, including user messages, agent responses, and system-generated events.

### Implementation Details
Conversations are stored in the SQLite database managed by `cowork-server`. Each "item" in a conversation has a type (e.g., `message`, `thought`, `tool_call`) which allows the frontend to render the agent's internal reasoning process alongside its final output.

### Conversation Entity Mapping
The following diagram maps the logical conversation concepts to the internal API structures.

**Natural Language Space to Code Entity Space: Conversations**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Message"]
        AgentReply["Agent Reply"]
        InternalMonologue["Internal Monologue"]
    end

    subgraph "Code Entity Space (cowork-server)"
        ConvRoute["GET /conversations/{id}/items"]
        ConvItem["ConversationItem Model"]
        ItemType["ItemType Enum"]
    end

    UserMsg -->|"represented as"| ConvItem
    AgentReply -->|"represented as"| ConvItem
    InternalMonologue -->|"type: 'thought'"| ConvItem
    ConvItem -->|"served by"| ConvRoute
    ConvItem -->|"categorized by"| ItemType
```

**Sources:** [docs/api.html:7-8](), [docs/api.html:108-119]()

---

## 3. Response Streaming Engine
The Response engine is the most complex part of the Core API. It handles the transition from a static user request to a dynamic, multi-step agent execution.

### POST /responses
When a user sends a message, the frontend calls `POST /responses`. This endpoint does not return the full answer immediately. Instead, it triggers the agentic pipeline (Anton) and returns a `response_id`.

### SSE Protocol
The server uses Server-Sent Events (SSE) to stream the agent's progress back to the client. This includes:
1.  **Token Streaming**: Real-time text generation.
2.  **Status Updates**: Notifications when the agent is "searching memories" or "calling a tool."
3.  **In-flight List**: A management mechanism to track active generations and allow for cancellation.

### Execution Flow
The following diagram illustrates the sequence from a user POST request to the streaming SSE events.

**Agentic Response Pipeline**
```mermaid
sequenceDiagram
    participant FE as Frontend (Electron/Web)
    participant API as cowork-server (FastAPI)
    participant AG as core_agent (Anton)

    FE->>API: POST /api/v1/responses {prompt, conversation_id}
    API->>API: Create In-flight Entry
    API-->>FE: 202 Accepted {response_id}
    
    API->>AG: Invoke Agentic Pipeline
    activate AG
    AG-->>API: Yield: "thought" (I should check the database)
    API-->>FE: SSE: event: message, data: {type: thought, content: ...}
    
    AG-->>API: Yield: "call" (sql_query_tool)
    API-->>FE: SSE: event: tool_use, data: {tool: sql_query}
    
    AG-->>API: Yield: "text" (The results show...)
    API-->>FE: SSE: event: delta, data: {text: "The results"}
    deactivate AG
    
    API-->>FE: SSE: event: done
```

**Sources:** [docs/api.html:125-130](), [docs/api.html:51-52]()

---

## 4. Resource Hierarchy and Relationships
The Core API maintains a strict hierarchy to ensure data integrity and security.

| Resource | Parent | Key Responsibility |
| :--- | :--- | :--- |
| **Project** | None | Root container; defines scope for memories and skills. |
| **Conversation** | Project | Manages thread state and metadata. |
| **ConversationItem** | Conversation | Individual units of interaction (messages, thoughts, logs). |
| **Response** | Conversation | The ephemeral execution process generating new items. |

### Technical Implementation: Data Persistence
All core resources are persisted in a shared SQLite database, typically located at `~/.cowork/cowork.db`. This database is shared between the local development environment and the packaged Electron application to ensure consistency.

**Sources:** [docs/api.html:7-12](), [docs/api.html:55-58]()

---

# Page: Artifacts, Scratchpads, Skills, Connectors, and Search

# Artifacts, Scratchpads, Skills, Connectors, and Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.html](docs/api.html)
- [docs/docs.json](docs/docs.json)

</details>



This page documents the auxiliary resource entities and specialized endpoints within the `cowork-server` (core_api) that support agentic workflows, structured output hosting, interactive notebooks, and unified discovery. These resources extend the core conversation model by providing persistence for tools, external data access, and persistent knowledge.

## Artifacts

Artifacts are versioned, structured content objects (such as code snippets, HTML pages, or documents) generated during a conversation. They are hosted by the `cowork-server` and can be served as static files or rendered directly in the frontend.

### Artifact Serving and Lifecycle
Artifacts are associated with a specific project and can be retrieved by their unique identifier. The server provides dedicated endpoints to fetch the raw content or metadata of an artifact.

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/projects/{project_id}/artifacts` | `GET` | List all artifacts in a project. |
| `/projects/{project_id}/artifacts/{artifact_id}` | `GET` | Retrieve artifact content/metadata. |

**Sources:**
- `docs/api.html:361-380` (Artifacts API endpoints)

## Scratchpads (Notebook API)

Scratchpads provide a notebook-like interface consisting of a sequence of cells. Cells can contain Markdown, executable code, or the output of code execution.

### Cell Structure and Execution
Scratchpads are modeled as a collection of cells. The execution of code cells is handled via a dedicated `run` endpoint which supports Server-Sent Events (SSE) for real-time output streaming.

*   **Markdown Cells**: For documentation and notes.
*   **Code Cells**: For executable logic (typically Python or SQL).
*   **Output Cells**: For capturing `stdout`, `stderr`, and structured results.

### Execution Flow
1.  The client sends a request to the run endpoint for a specific cell or scratchpad.
2.  The server initiates an execution environment (often via the `core_agent` or a local sub-process).
3.  Results are streamed back to the client using the SSE protocol to ensure low-latency updates for long-running computations.

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/projects/{project_id}/scratchpads` | `GET/POST` | Manage scratchpads within a project. |
| `/projects/{project_id}/scratchpads/{id}/cells` | `GET/POST` | Manage cells within a specific scratchpad. |
| `/projects/{project_id}/scratchpads/{id}/run` | `POST` | Execute scratchpad cells with SSE output. |

**Sources:**
- `docs/api.html:438-460` (Scratchpads API endpoints)

## Skills and Memories

Skills and Memories represent the persistent "brain" of the agentic system, allowing for the reuse of specialized logic and the retention of facts across different conversations.

### Skills Management
Skills are discrete capabilities or "tools" that can be injected into an agent's context. They often wrap specific API calls or complex logic sequences.
*   **Definition**: Skills are registered with metadata describing their purpose and parameters.
*   **Usage**: Agents query available skills to determine how to fulfill a user request.

### Memories
Memories provide a long-term storage mechanism for the agent. Unlike conversation history, which is transient per session, memories are indexed and searchable, allowing the agent to recall specific facts or user preferences over time.

**Sources:**
- `docs/api.html:401-418` (Skills API endpoints)
- `docs/api.html:421-435` (Memories API endpoints)

## Connectors

Connectors bridge the gap between the MindsHub platform and external data sources or applications. They leverage the `data-vault` for secure credential management.

### Connector Specs and Connections
*   **Connector Specs**: Define the schema, required configuration (e.g., API keys, hostnames), and capabilities of a specific integration (e.g., "Postgres", "HubSpot").
*   **Connections**: These are specific instances of a Connector Spec, containing the actual encrypted credentials stored in the `data-vault`.

### Supported Integrations
The platform supports a wide array of integrations, categorized into:
*   **Applications**: SaaS platforms like HubSpot, Slack, GitHub, and Jira.
*   **Databases**: Traditional and cloud databases like MySQL, Postgres, BigQuery, and Snowflake.

**Sources:**
- `docs/docs.json:72-160` (List of supported Data Sources and Applications)
- `docs/api.html:383-398` (Connectors API endpoints)

## Unified Search

The Search endpoint provides a single interface to query across multiple resource types, including Conversations, Artifacts, and Memories. This is essential for both users and agents to locate information within large projects.

### System Data Flow: Search and Discovery
The following diagram illustrates how the `Search` endpoint interacts with various storage layers to provide unified results.

**Unified Search Architecture**
```mermaid
graph TD
    subgraph "Client Space"
        User["User/Frontend"]
    end

    subgraph "cowork-server (FastAPI)"
        SearchRoute["GET /search"]
        SearchManager["Search Logic"]
    end

    subgraph "Data Persistence"
        DB[("SQLite: cowork.db")]
        Vault[("data-vault: Credentials")]
    end

    User -->|"Query Params"| SearchRoute
    SearchRoute --> SearchManager
    SearchManager -->|"SQL Queries"| DB
    SearchManager -.->|"Encrypted Access"| Vault

    DB ---|"Tables"| Conversations["Conversations Table"]
    DB ---|"Tables"| Artifacts["Artifacts Table"]
    DB ---|"Tables"| Memories["Memories Table"]
```

**Sources:**
- `docs/api.html:463-470` (Search API endpoint)

## Integration Logic: From Natural Language to Code

The agentic pipeline transforms natural language requests into actions involving the entities described above. The `core_agent` (Anton) orchestrates these interactions.

**Agentic Entity Interaction**
```mermaid
sequenceDiagram
    participant U as User
    participant CA as core_agent (Anton)
    participant CS as cowork-server
    participant DV as data-vault

    U->>CA: "Analyze my sales data in HubSpot"
    CA->>CS: GET /connectors (Check for HubSpot)
    CS->>DV: Retrieve Credentials
    DV-->>CS: Encrypted Token
    CS-->>CA: Connection Details
    CA->>CA: Execute Analysis Skill
    CA->>CS: POST /projects/{id}/artifacts (Save Report)
    CS-->>U: SSE: Artifact Created
```

**Sources:**
- `docs/api.html:7-19` (API Overview and resource relationships)
- `docs/docs.json:90` (HubSpot integration reference)

---

# Page: Documentation Site

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs.json](docs/docs.json)
- [docs/index.html](docs/index.html)
- [docs/setup.html](docs/setup.html)
- [docs/use-cases.html](docs/use-cases.html)

</details>



The `docs/` directory contains the source for the static documentation site that serves as the primary technical reference for the MindsHub / Minds Cowork platform. This site is architected to provide both a conceptual overview of the platform and a deep technical reference for developers and contributors.

The documentation is served as a static HTML site and is automatically deployed via GitHub Actions to GitHub Pages.

### Documentation Architecture

The documentation system is composed of four primary HTML entry points and a central navigation manifest.

| Component | File Path | Role |
| :--- | :--- | :--- |
| **Landing Page** | `docs/index.html` | High-level introduction and entry point. |
| **Setup Guide** | `docs/setup.html` | Installation instructions for Desktop, Docker, and Source. |
| **API Reference** | `docs/api.html` | Documentation for the REST API and resource models. |
| **Use Cases** | `docs/use-cases.html` | Practical applications and persona-based workflows. |
| **Nav Manifest** | `docs/docs.json` | The central schema for site structure and pillars. |

#### Documentation Site Structure
The following diagram illustrates how the static assets and the navigation manifest relate to the deployment workflow.

```mermaid
graph TD
    subgraph "Source (Code Entity Space)"
        [docs/index.html] --> [Static Assets]
        [docs/setup.html] --> [Static Assets]
        [docs/api.html] --> [Static Assets]
        [docs/docs.json] --> [Nav Manifest]
    end

    subgraph "CI/CD Pipeline"
        [deploy_docs.yml] -- "Triggers on push to docs/**" --> [GitHub Actions]
        [GitHub Actions] -- "Uses" --> [upload-pages-artifact]
        [upload-pages-artifact] -- "Deploys to" --> [GitHub Pages]
    end

    subgraph "Natural Language Space"
        [GitHub Pages] --> "Public Documentation Site"
    end
```
**Sources:**
- [docs/index.html:1-19]()
- [docs/setup.html:1-19]()
- [docs/api.html:1-19]() (referenced in file list)
- [docs/docs.json:1-11]()

---

### The MindsDB Platform Pillars

The documentation follows the MindsDB platform taxonomy, organizing information into three functional pillars defined in the navigation manifest:

1.  **Connect**: Focuses on data handlers and application integrations (e.g., Binance, HubSpot, GitHub) [docs/docs.json:61-114]().
2.  **Unify**: Covers how disparate data sources and AI models are brought together into a single interface.
3.  **Respond**: Details the output mechanisms, including agents, automation, and SDK interactions.

The `docs.json` file uses a schema compatible with modern documentation engines to define these tabs and their nested groups [docs/docs.json:1-15]().

For a deep-dive into the taxonomy, handler categories, and the extension framework, see **[MindsDB Platform Documentation Structure (docs.json)](#6.1)**.

---

### CI/CD and Deployment

The documentation site is automatically synchronized with the `main` branch. The deployment process is handled by a specialized GitHub Actions workflow that manages permissions and concurrency to ensure a stable hosting environment on GitHub Pages.

**Key Workflow Characteristics:**
- **Trigger**: Any push to the `main` branch that modifies files within the `docs/` directory.
- **Actions**: Utilizes `actions/deploy-pages` to publish the static build.

For details on the workflow configuration and deployment permissions, see **[Docs CI/CD: GitHub Pages Deployment](#6.2)**.

---

### Documentation Pillars to Code Mapping

This diagram maps the high-level documentation pillars to the specific integration categories found in the navigation manifest.

```mermaid
graph LR
    subgraph "Natural Language Space"
        "Connect Pillar"
        "Unify Pillar"
        "Respond Pillar"
    end

    subgraph "Code Entity Space (docs.json)"
        "Connect Pillar" --> [integrations/app-integrations]
        "Connect Pillar" --> [integrations/data-integrations]
        "Unify Pillar" --> [sql/project]
        "Unify Pillar" --> [mindsdb-fqe]
        "Respond Pillar" --> [mindsdb-sdk]
        "Respond Pillar" --> [agents/overview]
    end
```
**Sources:**
- [docs/docs.json:77-115]()
- [docs/docs.json:117-160]()
- [docs/docs.json:52-67]()

---

### Related Pages
- [MindsDB Platform Documentation Structure (docs.json)](#6.1) — Detailed breakdown of the `docs.json` manifest and the Connect/Unify/Respond taxonomy.
- [Docs CI/CD: GitHub Pages Deployment](#6.2) — Technical details of the `deploy_docs.yml` workflow and the deployment pipeline.

---

# Page: MindsDB Platform Documentation Structure (docs.json)

# MindsDB Platform Documentation Structure (docs.json)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs.json](docs/docs.json)

</details>



This page provides a deep-dive into the `docs.json` configuration file, which defines the taxonomy and navigation for the MindsDB documentation ecosystem. It explains how the platform categorizes its extensive integration library into the **Connect / Unify / Respond** framework and how the documentation is structured to support developers, contributors, and AI agents.

## The Connect / Unify / Respond Taxonomy

MindsDB organizes its capabilities into three core pillars. This structure is reflected in the top-level `tabs` defined in the `docs.json` navigation manifest [docs/docs.json:11-403]().

| Pillar | Purpose | Navigation Tab |
| :--- | :--- | :--- |
| **Connect** | Integrating with data sources (databases, APIs, apps). | `Connect` [docs/docs.json:61]() |
| **Unify** | Managing AI models and processing logic within the platform. | `Unify` [docs/docs.json:233]() |
| **Respond** | Automating actions and providing interfaces for consumption. | `Respond` [docs/docs.json:344]() |

### Documentation Navigation Flow
The following diagram illustrates how a user or agent navigates from initial setup to deploying an automated response system using the `docs.json` hierarchy.

**Navigation Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'How do I connect to Postgres?'"]
        DevGoal["'I want to build a Slack bot'"]
    end

    subgraph "Code Entity Space (docs.json)"
        Root["docs.json"]
        TabConnect["tab: Connect"]
        TabUnify["tab: Unify"]
        TabRespond["tab: Respond"]
        
        GroupData["group: Data Sources"]
        GroupAI["group: AI Engines"]
        GroupAutomation["group: Automation"]

        HandlerData["integrations/data-integrations/postgresql"]
        HandlerML["integrations/ml-engines/openai"]
        HandlerApp["integrations/app-integrations/slack"]
    end

    UserIntent --> TabConnect
    DevGoal --> TabRespond

    Root --> TabConnect
    Root --> TabUnify
    Root --> TabRespond

    TabConnect --> GroupData
    GroupData --> HandlerData

    TabUnify --> GroupAI
    GroupAI --> HandlerML

    TabRespond --> GroupAutomation
    GroupAutomation --> HandlerApp
```
Sources: [docs/docs.json:11-380]()

## Handler Categories and Integrations

MindsDB utilizes a "handler" architecture to interface with external systems. These are categorized in `docs.json` to allow for granular navigation across hundreds of supported integrations.

### 1. Data Handlers (Connect)
Located under the "Databases" group [docs/docs.json:117](), these handlers allow MindsDB to query external data stores as if they were local tables.
*   **Key Files:** Found in `integrations/data-integrations/` [docs/docs.json:119-160]().
*   **Examples:** `mysql`, `postgresql`, `mongodb`, `google-bigquery`.

### 2. App Handlers (Connect & Respond)
These handlers facilitate interaction with SaaS applications for both data ingestion and action execution.
*   **Key Files:** Found in `integrations/app-integrations/` [docs/docs.json:78-113]().
*   **Examples:** `github`, `slack`, `salesforce`, `shopify`.

### 3. ML Handlers (Unify)
These define the AI engines that MindsDB can orchestrate.
*   **Key Files:** Found in `integrations/ml-engines/` [docs/docs.json:249-275]().
*   **Examples:** `openai`, `anthropic`, `langchain`, `huggingface`.

Sources: [docs/docs.json:77-160](), [docs/docs.json:249-275]()

## SDK and REST API Navigation

The documentation structure provides dedicated sections for developers to interact with the platform programmatically.

*   **REST API:** Detailed under the `Setup` tab and specific API reference pages [docs/docs.json:44]().
*   **SDKs:** MindsDB supports multiple language-specific wrappers. The navigation structure includes:
    *   **Python SDK:** Primary interface for data science workflows.
    *   **JavaScript SDK:** For web and Node.js integrations.
    *   **SQL API:** Leveraging the MySQL/PostgreSQL wire protocol for compatibility with existing BI tools.

## Contributor Extension Framework

The `docs.json` file serves as a registry for the **Contributor Extension Framework**. When a developer creates a new handler (e.g., a new database integration), they must update the `navigation` array in `docs.json` to make their integration discoverable.

### Integration Data Flow
This diagram shows the relationship between a handler implementation and its documentation entry.

**System Registry Flow**
```mermaid
graph LR
    subgraph "MindsDB Core"
        HandlerCode["mindsdb/integrations/new_handler"]
        SQLInterface["CREATE DATABASE my_data WITH ENGINE = 'new_handler'"]
    end

    subgraph "Documentation (docs.json)"
        NavEntry["pages: ['integrations/data-integrations/new_handler']"]
        DocFile["docs/integrations/data-integrations/new_handler.mdx"]
    end

    HandlerCode -.->|Implements| SQLInterface
    NavEntry -->|References| DocFile
    DocFile -->|Describes| SQLInterface
```
Sources: [docs/docs.json:11-20](), [docs/docs.json:72-115]()

## MCP Client Integrations

MindsDB supports the **Model Context Protocol (MCP)**, allowing AI agents to consume MindsDB tools and data sources. The documentation structure for MCP is designed to help users configure MindsDB as an MCP server, enabling LLMs to:
1.  Browse connected data sources.
2.  Execute predictive queries.
3.  Trigger automated workflows via Respond handlers.

This is primarily documented under the `Connect` and `Unify` sections, where the interface between the Model Router and external clients is defined.

Sources: [docs/docs.json:61-69](), [docs/docs.json:233-240]()

---

# Page: Docs CI/CD: GitHub Pages Deployment

# Docs CI/CD: GitHub Pages Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs.json](docs/docs.json)
- [docs/favicon-dark.png](docs/favicon-dark.png)
- [docs/favicon.png](docs/favicon.png)

</details>



This page details the automation pipeline for building and deploying the MindsDB platform documentation. The system leverages GitHub Actions to transform the static assets and configuration files located in the `docs/` directory into a live website hosted via GitHub Pages.

## Pipeline Overview

The deployment process is governed by a GitHub Actions workflow that monitors changes to the documentation source. When changes are detected, it initiates a managed deployment sequence that validates the content, packages it as a build artifact, and transfers it to the GitHub Pages hosting infrastructure.

### Trigger Conditions

The workflow is designed to be efficient by only running when relevant changes occur. It is constrained by the following parameters:
*   **Branch Constraint**: Only pushes to the `main` branch trigger a deployment.
*   **Path Filtering**: The workflow only executes if files within the `docs/**` directory are modified. This prevents unnecessary builds when core API or agent code is updated without documentation changes.

### Concurrency Management

To prevent race conditions and ensure that the latest documentation version is always the one visible, the workflow uses a concurrency group. If a new push occurs while a previous deployment is still in progress, the older job is cancelled in favor of the newer one.

| Feature | Configuration |
| :--- | :--- |
| **Workflow Name** | `deploy_docs.yml` |
| **Permissions** | `contents: read`, `pages: write`, `id-token: write` |
| **Concurrency Group** | `pages` |
| **Cancel In Progress** | `true` |

Sources: [docs/docs.json:1-11]()

---

## Deployment Architecture

The deployment follows a two-stage "Upload and Release" pattern. This separation ensures that the artifact is successfully prepared and verified before the live site is updated.

### Data Flow Diagram: Docs CI/CD

The following diagram illustrates the transition from the "Natural Language Space" (Documentation Source) to the "Code Entity Space" (GitHub Actions and Deployment Infrastructure).

**Docs Deployment Flow**
```mermaid
graph TD
    subgraph "Source Space (Repository)"
        A["docs/index.html"] -- "Content" --> D["docs/"]
        B["docs/docs.json"] -- "Navigation/Theme" --> D
        C["docs/favicon.png"] -- "Assets" --> D
    end

    subgraph "GitHub Actions (CI/CD Space)"
        D -- "Trigger: Push to main" --> WF["deploy_docs.yml"]
        WF -- "Action" --> UPA["actions/upload-pages-artifact"]
        UPA -- "Creates" --> ART["github-pages Artifact"]
    end

    subgraph "Deployment Space (GitHub Pages)"
        ART -- "Action" --> DP["actions/deploy-pages"]
        DP -- "Host" --> SITE["https://mindsdb.github.io/mindshub"]
    end

    style WF stroke-width:2px
    style ART stroke-dasharray: 5 5
```
Sources: [docs/docs.json:1-12](), [docs/favicon.png:1-3]()

---

## Configuration and Metadata

The documentation site's structure and appearance are defined programmatically within the `docs/` directory. The deployment engine respects these configurations during the artifact creation phase.

### Navigation and Theme Manifest (`docs.json`)

The `docs.json` file serves as the central manifest for the documentation site. It defines the visual theme, brand assets, and the hierarchical navigation structure that the CI/CD pipeline must preserve.

*   **Theme Engine**: Uses the `almond` theme and specific primary color hex codes (`#3f8394`) to maintain brand consistency.
*   **Asset Mapping**: Maps the site favicon to `/favicon.png`, which is bundled during the `upload-pages-artifact` step.
*   **Navigation Hierarchy**: Organizes pages into "Tabs" (e.g., Documentation, Connect) and "Groups" (e.g., Setup, Data Sources).

**Code Entity Association: Navigation Manifest**
```mermaid
graph LR
    subgraph "Manifest: docs.json"
        THEME["theme: almond"]
        NAV["navigation: tabs"]
        PAGES["pages: []"]
    end

    subgraph "Site Structure"
        TAB1["Connect Tab"]
        TAB2["Documentation Tab"]
        GRP1["Get Started Group"]
        GRP2["Setup Group"]
    end

    NAV --> TAB1
    NAV --> TAB2
    TAB2 --> GRP1
    TAB2 --> GRP2
    GRP1 --> PAGES
```

### Key Manifest Entities
| Entity | Role | Source Path |
| :--- | :--- | :--- |
| `theme` | Defines the visual wrapper for the HTML content. | [docs/docs.json:3-3]() |
| `navigation` | Controls the sidebar and top-tab routing. | [docs/docs.json:11-15]() |
| `favicon` | Points to the brand icon used in the browser tab. | [docs/docs.json:10-10]() |

Sources: [docs/docs.json:1-30](), [docs/favicon.png:1-5]()

---

## Implementation Details

### The Action Chain

The deployment is implemented using two primary GitHub-managed actions:

1.  **`actions/upload-pages-artifact`**: 
    *   **Role**: Packages the `docs/` directory into a compressed tarball compatible with GitHub Pages.
    *   **Input**: The `path` parameter is set to `./docs`.
    *   **Output**: A workflow artifact named `github-pages`.

2.  **`actions/deploy-pages`**:
    *   **Role**: Takes the artifact produced in the previous step and performs the atomic swap on the GitHub Pages servers.
    *   **Requirement**: This step requires the `id-token: write` permission to authenticate the deployment via OIDC.

### Asset Handling
The pipeline ensures that binary assets, such as `favicon.png` and `favicon-dark.png`, are correctly handled as part of the static site bundle. These files are essential for the `docs.json` configuration to resolve the site's identity.

Sources: [docs/docs.json:10-10](), [docs/favicon.png:1-10](), [docs/favicon-dark.png:1-6]()

---

# Page: Contributing and Community

# Contributing and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page outlines the framework for participating in the MindsHub ecosystem. As an open-source project, MindsHub relies on a structured process for code contributions, bug reporting, and community engagement to ensure the stability and security of the platform.

MindsHub follows a standard open-source governance model, utilizing GitHub for issue tracking, code reviews, and community discussions. Contributors are expected to adhere to specific legal requirements (CLAs) and behavioral standards (Code of Conduct) to maintain a collaborative and professional environment.

## Contribution Channels

There are several ways to engage with the project, ranging from technical implementation to community support:

*   **Bug Reporting:** Identifying and documenting issues in the platform.
*   **Feature Proposals:** Suggesting new functionalities or enhancements.
*   **Documentation:** Improving the clarity and coverage of technical guides.
*   **Code Implementation:** Submitting bug fixes or new features via Pull Requests.
*   **Testing:** Validating new releases and edge cases.
*   **Community Support:** Assisting other users in [GitHub Discussions](https://github.com/mindsdb/mindsdb/discussions) or the [Slack community](https://mindsdb.com/joincommunity).

**Sources:**
- [CONTRIBUTING.md:7-15]()
- [CONTRIBUTING.md:36-42]()

## Contribution Lifecycle

The project utilizes a "fork-and-pull" Git workflow to manage changes. This ensures that every contribution is reviewed by maintainers and passes automated quality gates before being merged into the `main` branch.

### The Fork-and-Pull Process
The following diagram maps the logical contribution steps to the specific requirements defined in the repository's templates.

**Contribution Flow to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Identify Issue/Feature"]
        B["Develop Change"]
        C["Submit PR"]
        D["Code Review"]
    end

    subgraph "Code Entity Space"
        A1["Issue Templates (.github/ISSUE_TEMPLATE/)"]
        B1["PEP 8 Guidelines"]
        C1[".github/pull_request_template.md"]
        D1["CODEOWNERS"]
        E1["CodeQL Security Workflow"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    C1 --> E1
```

For a detailed walkthrough of the technical requirements for PRs, including the PEP 8 checklist and verification steps, see **[Contribution Workflow (#7.1)](#)**.

**Sources:**
- [CONTRIBUTING.md:16-27]()
- [.github/pull_request_template.md:1-36]()

## Legal and Community Standards

To protect both the contributors and the project, MindsHub implements a formal legal framework and a code of conduct. 

### Legal Framework (CLA)
All contributors must sign a Contributor License Agreement (CLA). This process is managed via an automated bot that tracks signatures in a `cla.json` ledger. When a PR is opened, the system checks if the contributor has commented to sign the agreement; otherwise, the PR cannot be merged.

### Community Standards
The project is governed by a **Code of Conduct** that defines expected behavior and a **Security Policy** for disclosing vulnerabilities. Contributors are expected to follow these standards in all interactions, whether on GitHub, Slack, or other community forums.

**Community Governance Structure**

```mermaid
graph LR
    subgraph "Governance Entities"
        CLA["cla.json (Ledger)"]
        COC["CODE_OF_CONDUCT.md"]
        SEC["SECURITY.md"]
    end

    subgraph "Workflow Integration"
        PR["Pull Request"]
        BOT["CLA Bot"]
        CHECK["Verification Check"]
    end

    PR --> BOT
    BOT -- "Checks" --> CLA
    PR -- "Must Comply" --> COC
    PR -- "Security Audit" --> SEC
    BOT -- "Updates" --> CHECK
```

For details on the CLA signing process, the individual vs. entity agreements, and security disclosure procedures, see **[CLA, Code of Conduct, and Security Policy (#7.2)](#)**.

**Sources:**
- [CONTRIBUTING.md:44-46]()
- [.github/pull_request_template.md:29-33]()

---

# Page: Contribution Workflow

# Contribution Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bug_report_v2.yaml](.github/ISSUE_TEMPLATE/bug_report_v2.yaml)
- [.github/ISSUE_TEMPLATE/feature_request_v2.yaml](.github/ISSUE_TEMPLATE/feature_request_v2.yaml)
- [.github/ISSUE_TEMPLATE/improve_docs_v1.yaml](.github/ISSUE_TEMPLATE/improve_docs_v1.yaml)
- [.github/ISSUE_TEMPLATE/integrations_contest.yaml](.github/ISSUE_TEMPLATE/integrations_contest.yaml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page details the technical processes and requirements for contributing to the MindsHub ecosystem. It covers the Git lifecycle, mandatory pull request structures, issue reporting standards, and the automated security and ownership configurations that govern the repository.

## The Fork-and-Pull Workflow

MindsHub follows a standard "fork-and-pull" Git workflow to manage contributions from both internal team members and community contributors [CONTRIBUTING.md:18-18](). This model ensures that the `main` branch remains stable while allowing for isolated development in forks.

### Lifecycle of a Contribution

1.  **Fork and Clone**: Create a personal copy of the repository and clone it locally [CONTRIBUTING.md:19-20]().
2.  **Branching**: Create a local branch for your changes. It is recommended to merge the latest changes from the `upstream` repository before starting work [CONTRIBUTING.md:22-27]().
3.  **Implementation**: Make changes and commit them with descriptive messages [CONTRIBUTING.md:21-26]().
4.  **Verification**: Ensure CI tests are passing (GREEN) and the code adheres to style guidelines [CONTRIBUTING.md:25-25](), [.github/pull_request_template.md:29-32]().
5.  **Submission**: Push the branch to your fork and submit a Pull Request (PR) targeting the `main` branch of the upstream repository [CONTRIBUTING.md:22-27]().

### Workflow Entity Mapping
The following diagram maps the logical contribution steps to the specific GitHub and local environment entities involved.

**Contribution Logic to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Remote Space (GitHub)"
        UPSTREAM["Upstream: mindsdb/mindshub"]
        FORK["User Fork: username/mindshub"]
        PR["Pull Request (to main)"]
    end

    subgraph "Local Space (Developer Machine)"
        CLONE["Local Clone"]
        BRANCH["Feature Branch"]
        TESTS["CI/PEP8 Checks"]
    end

    UPSTREAM -- "1. Fork" --> FORK
    FORK -- "2. Clone" --> CLONE
    CLONE -- "3. Checkout" --> BRANCH
    BRANCH -- "4. Verify" --> TESTS
    BRANCH -- "5. Push" --> FORK
    FORK -- "6. Open PR" --> PR
    PR -- "7. Review/Merge" --> UPSTREAM
```
**Sources:** [CONTRIBUTING.md:18-27]()

---

## Pull Request Requirements

Every Pull Request must utilize the provided template to ensure the core team has sufficient context for review [.github/pull_request_template.md:1-5]().

### Template Components
The PR template [.github/pull_request_template.md:1-36]() enforces the following structure:

| Section | Requirement |
| :--- | :--- |
| **Description** | Summary of changes and reference to the issue number (e.g., `Fixes #123`) [.github/pull_request_template.md:1-5](). |
| **Type of Change** | Classification as Bug fix, New feature, Breaking change, or Documentation update [.github/pull_request_template.md:7-14](). |
| **Verification Process** | Mandatory "Test Location" (URL/Path) and "Verification Steps" to reproduce or validate the change [.github/pull_request_template.md:16-21](). |
| **Additional Media** | Encouraged use of Loom videos or screenshots to showcase functionality [.github/pull_request_template.md:23-25](). |
| **Checklist** | Affirmation of PEP 8 compliance, documentation updates, and addition of unit/integration tests [.github/pull_request_template.md:27-32](). |

**Sources:** [.github/pull_request_template.md:1-36]()

---

## Issue Templates and Reporting

MindsHub uses structured YAML issue templates to standardize reports for bugs, features, and documentation improvements.

### Bug Reports
The bug report template [.github/ISSUE_TEMPLATE/bug_report_v2.yaml:1-5]() requires:
*   **Short description** of current behavior [.github/ISSUE_TEMPLATE/bug_report_v2.yaml:10-14]().
*   **Reproduction steps**: Specific queries or environments used when the error occurred [.github/ISSUE_TEMPLATE/bug_report_v2.yaml:31-40]().
*   **Expected behavior** vs. actual behavior [.github/ISSUE_TEMPLATE/bug_report_v2.yaml:24-29]().

### Feature Requests and Integrations
*   **Feature Requests**: Focus on motivation and possible implementation solutions [.github/ISSUE_TEMPLATE/feature_request_v2.yaml:9-28]().
*   **Integrations Contest**: Specifically for new data sources or ML integrations. Requires checking existing integrations and defining the specific "Use Case" and "Motivation" (how success is measured) [.github/ISSUE_TEMPLATE/integrations_contest.yaml:12-34]().

### Documentation Improvements
Requests for documentation changes focus on identifying gaps and providing context/references for the missing information [.github/ISSUE_TEMPLATE/improve_docs_v1.yaml:10-30]().

**Sources:** [.github/ISSUE_TEMPLATE/bug_report_v2.yaml:1-49](), [.github/ISSUE_TEMPLATE/feature_request_v2.yaml:1-37](), [.github/ISSUE_TEMPLATE/integrations_contest.yaml:1-48](), [.github/ISSUE_TEMPLATE/improve_docs_v1.yaml:1-31]()

---

## Repository Governance and Security

### CODEOWNERS
The repository uses a `CODEOWNERS` file to automatically assign reviewers based on the file paths modified in a PR. Currently, the DevOps team is responsible for all GitHub workflow configurations:
*   `/.github/workflows/` is owned by `@mindsdb/devops` [.github/CODEOWNERS:1-1]().

### Security and Quality Workflows
The contribution workflow is supported by automated checks:
1.  **CI Tests**: All PRs must pass the continuous integration suite before being merged [CONTRIBUTING.md:25-25]().
2.  **PEP 8 Compliance**: Code must follow MindsDB style guidelines, verified during the PR process [.github/pull_request_template.md:29-29]().
3.  **CodeQL**: The project utilizes CodeQL for static analysis to identify potential security vulnerabilities (e.g., SQL injection, hardcoded secrets) within the codebase.

**System Verification Flow**
```mermaid
graph LR
    subgraph "Verification Pipeline"
        LINT["PEP 8 Linter"]
        UNIT["Unit Tests"]
        INT["Integration Tests"]
        CODEQL["CodeQL Analysis"]
    end

    PR_SUBMIT["PR Submitted"] --> LINT
    LINT --> UNIT
    UNIT --> INT
    INT --> CODEQL
    CODEQL -- "Pass" --> REVIEW["Maintainer Review"]
    CODEQL -- "Fail" --> FIX["Developer Fixes"]
    FIX --> LINT
```

**Sources:** [.github/CODEOWNERS:1-2](), [CONTRIBUTING.md:25-25](), [.github/pull_request_template.md:29-32]()

---

# Page: CLA, Code of Conduct, and Security Policy

# CLA, Code of Conduct, and Security Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)
- [assets/contributions-agreement/entity-contributor.md](assets/contributions-agreement/entity-contributor.md)
- [assets/contributions-agreement/individual-contributor.md](assets/contributions-agreement/individual-contributor.md)
- [assets/contributions-agreement/signatures/cla.json](assets/contributions-agreement/signatures/cla.json)

</details>



This page details the legal and community frameworks governing contributions to MindsHub. It covers the Contributor License Agreement (CLA) automation system, the standards for community behavior, and the protocols for reporting security vulnerabilities.

## Contributor License Agreement (CLA)

MindsHub requires all contributors to sign a Contributor License Agreement (CLA) before their pull requests can be merged. This ensures that MindsDB, Inc. has the necessary rights to distribute the contributions while the contributor retains ownership [assets/contributions-agreement/individual-contributor.md:1-6]().

### The CLA Ledger (`cla.json`)

The system maintains a JSON-based ledger that tracks all verified signatures. This file acts as the "source of truth" for the CLA verification bot.

| Field | Description |
| :--- | :--- |
| `name` | GitHub username of the contributor [assets/contributions-agreement/signatures/cla.json:4]() |
| `id` | Unique GitHub user ID [assets/contributions-agreement/signatures/cla.json:5]() |
| `comment_id` | The ID of the GitHub comment where the user signed [assets/contributions-agreement/signatures/cla.json:6]() |
| `created_at` | Timestamp of the signature [assets/contributions-agreement/signatures/cla.json:7]() |
| `pullRequestNo` | The PR number where the signature was first recorded [assets/contributions-agreement/signatures/cla.json:9]() |

### Signature Workflow

The repository employs a comment-to-sign workflow. When a new contributor opens a PR, a bot checks the `signedContributors` list in `cla.json` [assets/contributions-agreement/signatures/cla.json:2](). If the user is not found, they must post a specific comment (typically "I have read the CLA and I hereby accept the terms") to trigger the verification.

#### CLA Data Flow
The following diagram illustrates the interaction between the contributor, the GitHub PR, and the `cla.json` ledger.

"CLA Verification Flow"
```mermaid
graph TD
    Contributor["Contributor"] -- "Submits Pull Request" --> PR["GitHub PR"]
    PR -- "Triggers Bot" --> Check["Check cla.json for User ID"]
    Check -- "Not Found" --> Prompt["Bot requests signature"]
    Contributor -- "Comments: 'I accept...'" --> PR
    PR -- "Triggers Bot" --> Update["Append entry to signedContributors"]
    Update -- "Commit to main" --> Ledger["assets/contributions-agreement/signatures/cla.json"]
    Check -- "Found" --> Approve["CI Check Passes"]
```
Sources: [assets/contributions-agreement/signatures/cla.json:1-10](), [assets/contributions-agreement/individual-contributor.md:3-6]()

### Agreement Types

There are two primary CLA documents depending on the nature of the contribution:

1.  **Individual CLA**: For contributors acting on their own behalf [assets/contributions-agreement/individual-contributor.md:1]().
2.  **Entity CLA**: For contributors acting on behalf of an employer or organization [assets/contributions-agreement/entity-contributor.md:1-21]().

Both documents grant MindsDB a perpetual, worldwide, non-exclusive, royalty-free, irrevocable license to the contributions [assets/contributions-agreement/individual-contributor.md:43-47]().

Sources: [assets/contributions-agreement/individual-contributor.md:1-94](), [assets/contributions-agreement/entity-contributor.md:1-94]()

## Code of Conduct

MindsHub follows the Contributor Covenant Code of Conduct to ensure a healthy and inclusive community [CODE_OF_CONDUCT.md:2-6]().

### Standards of Behavior
*   **Positive Behavior**: Demonstrating empathy, accepting constructive feedback, and focusing on community benefits [CODE_OF_CONDUCT.md:12-19]().
*   **Unacceptable Behavior**: Sexualized language, trolling, harassment, and publishing private information [CODE_OF_CONDUCT.md:20-29]().

### Enforcement
Community leaders (defined in `CODEOWNERS`) are responsible for enforcing these standards. They have the authority to remove or reject contributions that violate the Code of Conduct [CODE_OF_CONDUCT.md:31-36](). Reports of violations should be sent to `admin@mindsdb.com` [CODE_OF_CONDUCT.md:41-43]().

Sources: [CODE_OF_CONDUCT.md:1-59]()

## Security Policy

Security is a top priority for the MindsHub platform. The project maintains a formal disclosure policy for vulnerabilities.

### Supported Versions
Security patches are only provided for the following versions:
| Version | Supported |
| :--- | :--- |
| >= 23.6.1.1 | :white_check_mark: [SECURITY.md:10]() |

### Reporting and Disclosure
Vulnerabilities should be reported privately via email to `hello@mindsdb.com` [SECURITY.md:14](). 

#### Vulnerability Lifecycle
The following diagram maps the natural language security process to the expected response actions.

"Security Disclosure Lifecycle"
```mermaid
sequenceDiagram
    participant Reporter as "Security Researcher"
    participant Team as "MindsDB Security Team"
    participant Code as "Codebase (mindsdb/mindshub)"

    Reporter->>Team: Email hello@mindsdb.com [SECURITY.md:14]
    Team-->>Reporter: Confirm Receipt [SECURITY.md:21]
    Team->>Team: Assess Validity [SECURITY.md:22]
    Team->>Code: Work on Fix & Update Versions [SECURITY.md:23]
    Team->>Reporter: Notify of resolution
    Team->>Code: Public Disclosure & Credit [SECURITY.md:24]
```

Sources: [SECURITY.md:1-31]()

## Licensing

The software itself is released under the **MIT License**. This allows for broad reuse, modification, and distribution, provided the original copyright notice and permission notice are included in all copies [LICENSE:1-13]().

Sources: [LICENSE:1-21]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CLAUDE.md](CLAUDE.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [assets/contributions-agreement/signatures/cla.json](assets/contributions-agreement/signatures/cla.json)
- [docker-compose.yml](docker-compose.yml)
- [docs/api.html](docs/api.html)
- [docs/docs.json](docs/docs.json)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts within the MindsHub platform. It serves as a technical reference for onboarding engineers to understand the implementation and data flow of core entities.

## Core Concepts

### Platform Entities
The following table defines the primary entities managed by the `core_api` and interacted with by the `core_agent`.

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **Project** | The top-level container for organizing work, conversations, and resources. | [Makefile:105-105](), [docs/docs.json:52-52]() |
| **Conversation** | A specific thread of interaction between a user and an agent within a project. | [README.md:92-92](), [docs/api.html:7-7]() |
| **Artifact** | Shareable output generated by an agent, such as a React app, dashboard, or document. | [README.md:62-62](), [docs/api.html:7-7]() |
| **Skill** | A reusable set of instructions or capabilities that can be attached to an agent. | [README.md:63-63](), [docs/api.html:7-7]() |
| **Connector** | A secure link to external data sources (e.g., Postgres, HubSpot) managed via the `data-vault`. | [README.md:59-59](), [docs/api.html:7-7]() |
| **Memory** | Cross-session persistence that allows agents to recall context from previous interactions. | [README.md:63-63](), [docs/api.html:7-7]() |
| **Scratchpad** | A notebook-like interface (cells) where agents execute code and render markdown. | [docs/api.html:7-7]() |

**Sources:** [README.md:59-63](), [docs/api.html:7-8](), [docs/docs.json:51-53]()

---

## Technical Terminology

### Agentic Pipeline
The system uses an "agentic" architecture where a reasoning engine (the agent) drives the execution of tasks.

*   **Anton:** The default autonomous reasoning and coding agent. It is implemented as a standalone package but injected into the server runtime. [README.md:61-61](), [Makefile:3-3]()
*   **Hermes:** An alternative agent harness that can be swapped for Anton via the UI. [README.md:61-61](), [README.md:92-92]()
*   **Model Router:** A logic layer that allows switching between different LLM providers (Claude, GPT, DeepSeek) without changing application code. [README.md:60-60]()

### Repository & Build Terms
*   **Superproject:** The root repository (`mindsdb/mindshub`) that manages submodules and the overall build orchestration. [README.md:37-37]()
*   **Submodule Pins:** Specific commit SHAs recorded in the superproject to ensure reproducible builds across `frontend`, `core_api`, and `core_agent`. [Makefile:115-119](), [CLAUDE.md:70-73]()
*   **UV Tool:** A Python package manager (`uv`) used to install the `cowork-server` as a global or isolated tool for the Electron app. [Makefile:147-149](), [CLAUDE.md:103-109]()
*   **Flush:** A recovery procedure that wipes all local virtual environments, databases, and cached keys to return the system to a clean state. [Makefile:100-113](), [README.md:92-93]()

**Sources:** [README.md:35-38](), [Makefile:115-119](), [CLAUDE.md:1-12](), [CLAUDE.md:162-177]()

---

## System Architecture Diagrams

### Natural Language to Code Entity Space: Persistence
This diagram maps conceptual user data (Natural Language Space) to the specific file system locations and database entities (Code Entity Space).

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["User Conversations"]
        B["Provider API Keys"]
        C["Agent Logic"]
    end

    subgraph "Code_Entity_Space"
        D[("~/.cowork/cowork.db")]
        E["~/.anton/.env"]
        F["backend/core_agent/anton"]
        G["backend/core_api/cowork/server.py"]
    end

    A -->|"Stored in SQLite"| D
    B -->|"Stored in Plaintext/Encrypted"| E
    C -->|"Implemented in"| F
    G -->|"Queries"| D
    G -->|"Invokes"| F
```
**Sources:** [Makefile:90-98](), [Makefile:60-63](), [docker-compose.yml:9-12]()

### Natural Language to Code Entity Space: Development Workflow
This diagram bridges the developer's intent (e.g., "I want to work on a feature") to the specific `Makefile` targets and environment variables.

```mermaid
graph LR
    subgraph "Developer_Intent"
        Intent1["'I want to work on a specific branch'"]
        Intent2["'I want to reset my environment'"]
        Intent3["'I want to run the web app'"]
    end

    subgraph "Code_Entities"
        M_Use["make use"]
        M_Flush["make flush"]
        M_DevWeb["make dev-web"]
        D_Env["dev.env"]
        V_Skip["VITE_SKIP_AUTH=true"]
    end

    Intent1 -->|"Sets REF in"| D_Env
    D_Env -->|"Consumed by"| M_Use
    Intent2 -->|"Triggers"| M_Flush
    Intent3 -->|"Triggers"| M_DevWeb
    M_DevWeb -->|"Requires"| V_Skip
```
**Sources:** [Makefile:16-32](), [Makefile:126-133](), [CLAUDE.md:81-86](), [CLAUDE.md:142-151]()

---

## Infrastructure and Paths

### Configuration & Data Directories
| Path | Role |
|:---|:---|
| `~/.cowork/` | Primary data directory containing the `cowork.db` (SQLite) and project files. [Makefile:105-105](), [docker-compose.yml:9-9]() |
| `~/.anton/` | Configuration for the Anton agent, primarily used for storing provider keys. [Makefile:104-104]() |
| `frontend/src/renderer/.env` | Vite-specific environment variables, such as `VITE_SKIP_AUTH`. [CLAUDE.md:144-148]() |
| `dev.env` | Local developer overrides for submodule branch selection (gitignored). [Makefile:11-16](), [CLAUDE.md:79-85]() |

### Key Functions and Classes (API)
While the API is documented in detail in section 5, the following are the primary entry points:

*   **`cowork.server:app`**: The FastAPI application instance. [Makefile:60-60]()
*   **`VITE_SKIP_AUTH`**: A flag in the frontend used to bypass Keycloak authentication during local development. [CLAUDE.md:147-147]()
*   **`COWORK_SERVER_REF`**: Environment variable used by the Electron app to determine which version of the backend to install. [Makefile:29-29]()

**Sources:** [Makefile:10-32](), [CLAUDE.md:142-151](), [docker-compose.yml:6-10]()