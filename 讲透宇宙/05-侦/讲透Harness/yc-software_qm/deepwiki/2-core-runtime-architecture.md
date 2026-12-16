<!-- source: DeepWiki mcp.deepwiki.com · repo yc-software/qm · page 2 Core Runtime Architecture · fetched 2026-11-13 -->

# Core Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/deps.ts](src/api/deps.ts)
- [src/api/routes/admin.ts](src/api/routes/admin.ts)
- [src/index.ts](src/index.ts)
- [src/wiring.ts](src/wiring.ts)

</details>



The QM core is a headless, TypeScript-based runtime that serves as the central nervous system for the agent platform. It manages the agent loop, session persistence, security enforcement, and the execution of tools within isolated sandboxes. The core is designed to be substrate-agnostic, interfacing with various LLM harnesses and persistence backends through a unified wiring layer.

### System Overview

The architecture separates the high-level agent reasoning (Harnesses) from the execution environment (Sandbox) and the durable state (Persistence). The entry point initializes configuration and starts the Fastify API server via the application builder [src/index.ts:12-25]().

#### Core Component Relationship
```mermaid
flowchart TD
    subgraph "External Surfaces"
        Slack["SlackPlugin"]
        WebUI["WebUI"]
    end

    subgraph CORE["Headless Core"]
        Wiring["buildApp(config)"]
        Orch["Orchestrator"]
        Session["SessionStore"]
        API["FastifyServer"]
    end

    subgraph "Substrate Layer"
        Harness["HarnessAdapter"]
        Store["DurableMap"]
        SBX["SandboxBackend"]
    end

    Slack -- "HTTP" --> API
    WebUI -- "HTTP" --> API
    API --> Session
    Session --> Orch
    Orch -- "Reasoning" --> Harness
    Orch -- "Execution" --> SBX
    Orch -- "State" --> Store
    Wiring -- "Injects" --> Orch
```
Sources: [src/index.ts:12-32](), [src/wiring.ts:1-50]()

---

### Key Subsystems

#### 2.1. Application Bootstrap & Configuration
The core initializes by loading configuration, running database schema migrations, initializing sandbox resources, and starting the Fastify server container [src/index.ts:12-38](). The dependency container is constructed in `src/wiring.ts`, assembling all service stores, token managers, and adapters into a unified `ServerDeps` context [src/api/deps.ts:71-178]().
* For details, see [Application Bootstrap & Configuration](#2.1)
* Sources: [src/index.ts:12-38](), [src/wiring.ts:1-40](), [src/api/deps.ts:71-178]()

#### 2.2. Agent Orchestrator & Turn Lifecycle
The orchestrator manages individual turns—handling user inputs, harness interactions, security screening, and tool dispatches. It coordinates between session state and execution substrates.
* For details, see [Agent Orchestrator & Turn Lifecycle](#2.2)
* Sources: [src/wiring.ts:1-50]()

##### 2.2.1. Agent Tools & Tool Context
The tool primitives layer provides the execution primitives (read, write, publish, memory, and surface tools) available to agents inside their sandboxes, complete with capping and approval hooks.
* For details, see [Agent Tools & Tool Context](#2.2.1)
* Sources: [src/wiring.ts:1-50]()

#### 2.3. Harness Adapters (Pi, Claude, Codex, OpenCode)
QM decouples reasoning engines via the harness abstraction. Concrete adapters bridge the core orchestrator to external LLM providers and reasoning loops, managing context compaction and replay.
* For details, see [Harness Adapters (Pi, Claude, Codex, OpenCode)](#2.3)
* Sources: [src/wiring.ts:1-50]()

##### 2.3.1. Model Registry, Overlays & Verification
Manages model catalogs, custom providers, model overlays, and admin model verification routines [src/api/routes/admin.ts:71-81]().
* For details, see [Model Registry, Overlays & Verification](#2.3.1)
* Sources: [src/api/routes/admin.ts:71-81]()

#### 2.4. Session & Run Management
Tracks interactions across sessions and asynchronous run processes. It handles turn streaming, run signals, tape projection, search indexing, and worker reapers.
* For details, see [Session & Run Management](#2.4)
* Sources: [src/index.ts:31-38]()

#### 2.5. Persistence Layer
State is managed through the `DurableMap` abstraction and Postgres backing pools, supporting advisory locks, leader leases, blob transfers, and post-deploy smoke checks [src/wiring.ts:70-79]().
* For details, see [Persistence Layer](#2.5)
* Sources: [src/wiring.ts:70-79]()

---

### Code Entity Mapping

This diagram maps high-level runtime concepts to the specific TypeScript classes and interfaces that implement them, bridging natural language spaces to concrete code entities.

#### Entity Space Mapping
```mermaid
flowchart LR
    subgraph "Logic Entities"
        Turn["TurnLifecycle"]
        Config["Configuration"]
        Auth["AccessControl"]
    end

    subgraph "Code Entities"
        OrchClass["ServerDeps"]
        ConfigInt["QmConfig"]
        AclStore["AclStore"]
        WiringFunc["buildApp"]
    end

    Turn -- "Managed by" --> OrchClass
    Config -- "Typed by" --> ConfigInt
    Auth -- "Persisted via" --> AclStore
    ConfigInt -- "Processed by" --> WiringFunc
```
Sources: [src/api/deps.ts:71-100](), [src/wiring.ts:1-65]()

### Runtime Environment Variables
The core relies on configuration parameters and secrets injected via environment variables during bootstrap.

| Variable | Purpose |
| :--- | :--- |
| `PORT` | HTTP server listening port [src/index.ts:34-38]() |
| `DATABASE_URL` | Postgres connection string for durable state [src/index.ts:15]() |
| `BACKGROUND_WORK_ENABLED` | Enables background worker loops and schedulers [src/index.ts:67-71]() |
| `DEPLOY_PROVIDER` | Selected deployment provider (docker, fly, aws, porter) [src/index.ts:58-65]() |

Sources: [src/index.ts:12-71](), [src/wiring.ts:1-40]()

---

