# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- frontend/package.json

</details>



This page introduces NovelForge — what it is, the problems it addresses, its four core design principles, key terminology, and how its major subsystems fit together. For detailed coverage of any specific system, follow the links to the relevant child pages.

---

## What is NovelForge?

NovelForge is an AI-assisted authoring environment built for **long-form novel writing** (multi-hundred-thousand-word scale). It addresses three persistent problems in that domain:

| Problem | Description |
|---|---|
| **Consistency drift** | AI-generated content contradicts earlier world-building or character details as context grows |
| **Uncontrolled output** | Generic LLM output is structurally unpredictable and hard to integrate into a writing pipeline |
| **Context overload** | Assembling the right background material for each generation call is tedious and error-prone |

NovelForge solves these with four interlocking design principles described below.

Sources: [README.md:27-30]()

---

## Four Core Principles

```mermaid
graph TD
    P1["Modular Cards"] --> C1["Card / CardType\n(backend/app/db/)"]
    P2["Schema-First Output"] --> C2["json_schema field on CardType\nModelDrivenForm component\nInstruction-stream generation"]
    P3["Context Injection @DSL"] --> C3["@reference syntax in Prompt templates\nassembleContext API endpoint"]
    P4["Knowledge Graph"] --> C4["KnowledgeGraphProvider\nRelationItem / RecentEventSummary\nSQLite or Neo4j backend"]

    P1 & P2 & P3 & P4 --> NF["NovelForge"]
```

*Figure 1 — Four core principles and the code entities that implement them.*

### 1 — Modular Cards

All project content is stored as **Cards**. Each card belongs to a **Card Type** (e.g. "Character", "Chapter Outline", "Volume Blueprint"). Cards are hierarchical (parent/child), orderable, and carry both structured data (governed by a JSON schema) and free-form text. This is the universal unit of authoring.

See [Cards and Card Types](#2.1) for the full data model.

### 2 — Schema-First Output

Every Card Type carries a `json_schema` that describes the expected shape of its content. When the AI generates or fills a card, the output is validated field-by-field against this schema. Generation uses an **instruction-stream** protocol — the LLM emits a sequence of atomic JSON patch instructions rather than one monolithic response, enabling real-time incremental rendering and mid-generation correction.

See [Schema System](#2.3) and [Instruction Stream Generation](#4.3).

### 3 — Context Injection (@DSL)

Prompt templates use a `@`-prefixed DSL to declaratively pull project data into the AI prompt at generation time. References can target cards by title, by type, by relative position, or by filtered subsets. This eliminates manual copy-paste of context and keeps prompts reusable across projects.

See [Context Injection](#2.4) for the full DSL syntax.

### 4 — Knowledge Graph

Character relationships, story events, and entity facts accumulated while writing chapters are stored in a relation graph. At generation time, this graph is queried and the relevant subgraph is injected into the context automatically, maintaining cross-chapter consistency.

See [Relation Graph](#5.1) and [Context Assembly](#5.2).

Sources: [README.md:27-95]()

---

## Key Terminology

| Term | Definition |
|---|---|
| **Card** | A single content unit with typed, schema-validated fields and optional free-text body |
| **Card Type** | A named template defining the schema (`json_schema`) and default AI parameters (`ai_params`) for cards of that kind |
| **Project** | Top-level container grouping all cards for one novel; the special `__free__` project holds unstructured idea cards |
| **Schema** | A JSON Schema document attached to a Card Type (or overridden per card instance) that drives both form generation and AI output validation |
| **@DSL** | The `@reference` syntax used inside prompt templates to inject project data at runtime |
| **Workflow** | A code-style script (Python-flavored DSL with special markers) executed in response to system events such as `card.saved`, `project.created`, or `generate.finished` |
| **Workflow Run** | A single execution instance of a Workflow, tracked with node-level progress and stored in `WorkflowRun` |
| **Inspiration Assistant** | A persistent, tool-calling chat agent available in the right panel of the editor |
| **Knowledge Graph** | The directed relation graph storing `RelationItem` records (character relationships, events) — backed by SQLite or Neo4j |
| **Instruction Stream** | The structured generation protocol where the LLM outputs atomic JSON patch instructions validated against the target schema |
| **Ideas Workbench** | A separate window (`__free__` project) for capturing unstructured idea cards outside any novel project |

Sources: [README.md:533-546](), [README.md:674-696]()

---

## Repository Structure

```
NovelForge/
├── backend/
│   ├── main.py              ← FastAPI application entry point (uvicorn)
│   └── app/
│       ├── api/             ← Route handlers (cards, projects, ai, workflows, …)
│       ├── db/              ← SQLModel ORM models (Card, CardType, Project, …)
│       ├── schemas/         ← Pydantic request/response schemas
│       └── services/        ← Business logic (AI generation, context assembly, …)
└── frontend/
    └── src/
        ├── main/            ← Electron main process
        ├── preload/         ← Electron preload / IPC bridge
        └── renderer/
            └── src/
                ├── components/  ← Vue 3 UI components
                ├── services/    ← HTTP client, AI API wrappers
                ├── stores/      ← Pinia state (useCardStore, useAssistantStore, …)
                └── views/       ← Top-level page views (Editor, Dashboard, …)
```

Sources: [README.md:676-696]()

---

## System Architecture

```mermaid
graph TD
    subgraph "Electron Shell"
        EP["main/index.ts\n(Electron main process)"]
        PR["preload/index.ts\n(IPC bridge / keytar)"]
    end

    subgraph "Vue 3 Renderer"
        APP["App.vue\n(root orchestrator)"]
        STORES["Pinia Stores\nuseCardStore  useAssistantStore"]
        COMPONENTS["Components\nEditor  AssistantPanel  WorkflowCanvas  ..."]
        HTTP["HttpClient\n(axios wrapper)"]
    end

    subgraph "FastAPI Backend  (uvicorn)"
        ROUTER["APIRouter\n/api/cards  /api/projects\n/ai/generate  /api/workflows  ..."]
        SERVICES["Services\nAI generation  context assembly\nworkflow engine  relation graph"]
        MODELS["SQLModel ORM\nCard  CardType  Project\nWorkflow  WorkflowRun  LLMConfig"]
    end

    subgraph "Data Layer"
        SQLITE["novelforge.db\n(SQLite — core data)"]
        GRAPH["Relation Graph\nSQLite  or  Neo4j"]
    end

    EP --> PR
    PR --> APP
    APP --> STORES
    STORES --> HTTP
    HTTP -- "HTTP / SSE" --> ROUTER
    ROUTER --> SERVICES
    SERVICES --> MODELS
    MODELS --> SQLITE
    SERVICES --> GRAPH
```

*Figure 2 — Two-tier deployment: Electron/Vue 3 frontend communicates with a FastAPI backend over HTTP and Server-Sent Events (SSE).*

Sources: [README.md:333-336](), [frontend/package.json:32-62]()

---

## Data and Generation Flow

```mermaid
sequenceDiagram
    participant "Author (UI)" as UI
    participant "Vue Component" as VC
    participant "HttpClient (axios)" as HC
    participant "FastAPI /ai/generate" as API
    participant "LLM Provider" as LLM
    participant "Card (SQLite)" as DB

    UI ->> VC: "Open AI generation dialog"
    VC ->> HC: "POST /ai/generate (card_id, prompt, schema)"
    HC ->> API: "HTTP request"
    API ->> API: "Assemble @DSL context\nLoad json_schema\nBuild output model"
    API ->> LLM: "Stream instruction-flow prompt"
    LLM -->> API: "JSON instruction stream"
    API -->> HC: "SSE: instruction packets"
    HC -->> VC: "InstructionExecutor applies patches"
    VC -->> UI: "Real-time field updates"
    UI ->> HC: "POST /api/cards/{id} (confirm)"
    HC ->> API: "Save card"
    API ->> DB: "Persist content + set ai_modified=true"
    API -->> API: "Emit generate.finished event → trigger Workflows"
```

*Figure 3 — End-to-end flow from author action through instruction-stream generation to card persistence.*

Sources: [README.md:74-88](), [README.md:127-130]()

---

## Technology Stack

| Layer | Technologies |
|---|---|
| Electron shell | `electron` 35, `electron-vite`, `keytar` (secure key storage) |
| Frontend framework | `Vue 3`, `TypeScript`, `Pinia`, `Element Plus` |
| Chapter editor | `CodeMirror 6` (`@codemirror/lang-markdown`) |
| Workflow canvas | `@vue-flow/core` |
| HTTP client | `axios` |
| Backend framework | `FastAPI`, `Uvicorn` |
| ORM / validation | `SQLModel` (Pydantic + SQLAlchemy) |
| Core database | `SQLite` (`novelforge.db`) |
| Relation graph | `SQLite` (default) or `Neo4j` (optional) |

Sources: [README.md:333-336](), [frontend/package.json:32-86]()

---

## Navigating the Wiki

| Topic | Page |
|---|---|
| Two-tier architecture detail | [System Architecture](#1.1) |
| Installation and running | [Getting Started](#1.2) |
| Cards, Card Types, state machine | [Cards and Card Types](#2.1) |
| Projects, templates, events | [Projects](#2.2) |
| JSON schema and dynamic forms | [Schema System](#2.3) |
| @DSL reference syntax | [Context Injection](#2.4) |
| All backend API endpoints | [Backend](#3) |
| AI generation pathways | [AI System](#4) |
| Knowledge graph and context assembly | [Knowledge Graph and Context](#5) |
| Frontend component hierarchy | [Frontend](#6) |
| Workflow engine and studio | [Workflow System](#7) |

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- backend/app/api/router.py
- backend/app/bootstrap/card_types.py
- backend/app/core/__init__.py
- backend/app/core/config.py
- backend/app/core/startup.py
- backend/app/db/models.py
- backend/app/schemas/wizard.py
- backend/app/services/kg_provider.py
- backend/main.py
- frontend/package.json

</details>



## Purpose and Scope

This page describes NovelForge's two-tier architecture: the **Electron/Vue 3 frontend** and the **FastAPI backend**. It covers what each tier is responsible for, the libraries anchoring each side, and how the tiers communicate via HTTP and SSE.

- For the individual database models, see [Data Models (3.1)](#3.1).
- For individual API endpoint documentation, see [Cards API (3.2)](#3.2), [Projects API (3.3)](#3.3), etc.
- For the frontend component hierarchy and state management, see [Frontend (6)](#6).

---

## High-Level Overview

NovelForge uses a two-tier client/server architecture. The **backend** is a Python FastAPI service that owns all persistent state, AI orchestration, and business logic. The **frontend** is an Electron-wrapped Vue 3 SPA that communicates with the backend exclusively over HTTP and SSE.

**Two-Tier Architecture — Code Entity Map**

```mermaid
graph LR
    subgraph "Frontend (Electron + Vue 3)"
        ElectronMain["Electron main process"]
        VueRenderer["Vue 3 renderer (Pinia, Element Plus)"]
        AxiosClient["HttpClient / axios"]
    end

    subgraph "Backend (FastAPI + Uvicorn :8000)"
        FastAPIApp["FastAPI app (backend/main.py)"]
        APIRouter["api_router (app/api/router.py)"]
        ServicesLayer["app/services/"]
        SQLiteDB["novelforge.db (SQLModel + SQLite)"]
        KGLayer["KnowledgeGraphProvider (app/services/kg_provider.py)"]
    end

    ElectronMain -->|"IPC / keytar"| VueRenderer
    VueRenderer --> AxiosClient
    AxiosClient -->|"HTTP REST /api/*"| FastAPIApp
    AxiosClient -->|"SSE /api/ai/generate/stream"| FastAPIApp
    FastAPIApp --> APIRouter
    APIRouter --> ServicesLayer
    ServicesLayer --> SQLiteDB
    ServicesLayer --> KGLayer
    KGLayer -->|"SQLModelKGProvider (default)"| SQLiteDB
    KGLayer -->|"Neo4jKGProvider (optional)"| Neo4jDB["Neo4j"]
```

Sources: [backend/main.py](), [backend/app/api/router.py](), [backend/app/services/kg_provider.py](), [frontend/package.json]()

---

## Backend

The backend lives in `backend/`. Its entry point is [backend/main.py](), served by Uvicorn on port `8000`.

### Entry Point and Middleware

[backend/main.py:51-76]() creates the FastAPI application instance, registers middleware, and mounts `api_router` under the `/api` prefix.

The middleware stack, in registration order (outermost first):

| Middleware | Class | Purpose |
|---|---|---|
| Workflow header | `WorkflowHeaderMiddleware` | Injects `X-Workflows-Started` header when an API call triggers a background workflow run |
| CORS | `CORSMiddleware` (Starlette) | Permits cross-origin requests; origins configured via `CORS_ORIGINS` env var |

The `CORSMiddleware` is configured to expose `X-Workflows-Started` so the frontend can detect side-effect workflow runs. The application lifecycle (`startup` / `shutdown`) is wired through FastAPI's `lifespan` async context manager at [backend/main.py:32-49]().

### Startup Sequence

`startup()` in [backend/app/core/startup.py:97-123]() executes the following steps in order on every process start:

**Backend Startup Flow**

```mermaid
flowchart TD
    UV["uvicorn starts main:app"] --> LF["lifespan() context (main.py:32)"]
    LF --> ST["startup() (app/core/startup.py:97)"]
    ST --> D1["init_database()\nSQLModel.metadata.create_all(engine)"]
    D1 --> D2["init_application_data()\ndiscover_and_run_initializers(session)"]
    D2 --> D3["Bootstrap initializers run in order:\ncreate_default_card_types, seed prompts,\nseed knowledge, seed workflows"]
    D3 --> D4["register_event_handlers()\ndiscover_event_handlers()"]
    D4 --> D5["register_workflow_nodes()\ndiscover_workflow_nodes()"]
    D5 --> D6["cleanup_zombie_runs()\nmark status=running WorkflowRuns as failed"]
    D6 --> D7["cleanup_expired_runs()\nremove stale WorkflowRun records"]
    D7 --> READY["Backend ready"]
```

Sources: [backend/app/core/startup.py](), [backend/main.py:32-49]()

### API Router Structure

All routes share the `/api` prefix (configurable via `API_PREFIX`). Sub-routers are registered in [backend/app/api/router.py:14-29]():

| Path Prefix | Router Variable | Tag | Feature Area |
|---|---|---|---|
| `/api/projects` | `projects.router` | `projects` | Project CRUD, template selection |
| `/api/llm-configs` | `llm_configs.router` | `llm-configs` | LLM provider configuration |
| `/api/ai` | `ai.router` | `ai` | Content generation, streaming |
| `/api/ai` | `assistant_ep.router` | `assistant` | Inspiration assistant chat |
| *(root)* | `workflow_agent_ep.router` | `workflow-agent` | Workflow code agent |
| `/api/prompts` | `prompts.router` | `prompts` | Prompt template management |
| `/api` *(no sub-prefix)* | `cards.router` | `cards` | Card and card-type CRUD |
| `/api/context` | `context_ep.router` | `context` | Context assembly |
| `/api/memory` | `memory_ep.router` | `memory` | Dynamic entity info |
| `/api/relation-graph` | `relation_graph_ep.router` | `relation-graph` | Knowledge graph operations |
| `/api/foreshadow` | `foreshadow_ep.router` | `foreshadow` | Foreshadowing item tracking |
| `/api/knowledge` | `knowledge_ep.router` | `knowledge` | Knowledge base entries |
| *(root)* | `workflows_ep.router` | `workflows` | Workflow CRUD and execution |

Sources: [backend/app/api/router.py:1-30](), [backend/main.py:76]()

### Database Layer

The primary data store is a **SQLite** file named `novelforge.db`. All table definitions use **SQLModel** (Pydantic + SQLAlchemy) in [backend/app/db/models.py](). Key model classes:

| Model Class | Table | Description |
|---|---|---|
| `Project` | `project` | Top-level container for cards |
| `Card` | `card` | Content card with self-referential parent/child tree |
| `CardType` | `cardtype` | Type definitions with `json_schema` and `ai_params` |
| `LLMConfig` | `llmconfig` | LLM provider configuration with usage tracking |
| `Prompt` | `prompt` | Editable prompt templates |
| `Workflow` | `workflow` | Workflow definitions (code-based DSL) |
| `WorkflowRun` | `workflowrun` | Execution records with status and state |
| `NodeExecutionState` | `nodeexecutionstate` | Per-node execution state for resume/recovery |
| `KGRelation` | `kgrelation` | Relation graph edges (SQLite KG backend) |
| `Knowledge` | `knowledge` | Knowledge base text entries |
| `ForeshadowItem` | `foreshadowitem` | Foreshadowing tracking |

The database URL is resolved by `DatabaseSettings.get_database_url()` at [backend/app/core/config.py:29-52](). In packaged builds the file sits next to the executable; in development it sits in `backend/`. The path can be overridden via `NOVELFORGE_DB_PATH`.

### Knowledge Graph Layer

Graph data is accessed through the `KnowledgeGraphProvider` Protocol at [backend/app/services/kg_provider.py:171-223](). Two implementations are available, selected at runtime by `KNOWLEDGE_GRAPH_PROVIDER`:

| Implementation Class | Storage Backend | Selected When |
|---|---|---|
| `SQLModelKGProvider` | `KGRelation` rows in `novelforge.db` | `KNOWLEDGE_GRAPH_PROVIDER=sqlmodel` (default) |
| `Neo4jKGProvider` | External Neo4j instance | `KNOWLEDGE_GRAPH_PROVIDER=neo4j` |

Both classes implement the same protocol methods (`upsert_relation`, `query_subgraph`, `list_relations`, `delete_project_graph`, etc.), making the storage backend transparent to the rest of the services layer.

Sources: [backend/app/services/kg_provider.py:171-238](), [backend/app/core/config.py:55-65]()

### Key Backend Libraries

| Library | Role |
|---|---|
| **FastAPI** | HTTP framework, request routing, automatic OpenAPI spec |
| **Uvicorn** | ASGI server |
| **SQLModel** | ORM: merges Pydantic models with SQLAlchemy table definitions |
| **pydantic-settings** | Environment-variable-based configuration (`Settings` hierarchy) |
| **LangChain** | AI agent orchestration (Inspiration Assistant tool calls) |
| **Loguru** | Structured logging throughout services |
| **Neo4j** *(optional)* | Graph database driver used by `Neo4jKGProvider` |

---

## Frontend

The frontend lives in `frontend/`. In Electron mode it is a desktop application; in web mode it is a browser SPA. The build pipeline is **electron-vite** (Electron target) or plain **Vite** (web target).

### Process Structure

**Frontend Layer Map — Code Entity View**

```mermaid
graph TD
    subgraph "Electron shell (frontend/src/main/)"
        Main["Electron main process\nwindow management, ipcMain handlers,\nkeytar for API key storage,\nelectron-updater"]
    end

    subgraph "Preload (frontend/src/preload/)"
        Preload["@electron-toolkit/preload\nExposes window.electron API"]
    end

    subgraph "Renderer (frontend/src/renderer/src/)"
        AppVue["App.vue (root orchestrator)"]
        Views["views/\nDashboard, Editor, IdeasHome,\nCodeWorkflowEditor"]
        Components["components/\nVue component tree"]
        Stores["stores/ (Pinia)\nuseCardStore, useAssistantStore, ..."]
        Services["services/\nHttpClient (axios wrapper)\nAI API functions"]
    end

    Main -->|"IPC bridge"| Preload
    Preload -->|"window.electron"| AppVue
    AppVue --> Views
    Views --> Components
    Components --> Stores
    Stores --> Services
    Services -->|"HTTP /api/*\nSSE streams"| BackendAPI["FastAPI backend\n:8000"]
```

**Electron main process** responsibilities:
- Creates and manages the main `BrowserWindow` and the Ideas Home window.
- Handles `ipcMain` events for secure API key storage via **keytar** (OS credential store).
- Manages auto-update lifecycle via `electron-updater`.

**Vue 3 renderer process** responsibilities:
- All UI rendering and interaction.
- Communicates with the backend only through the `services/` HTTP layer.
- Never connects to the database or filesystem directly.

### Web Mode

Running `npm run dev:web` (or building with `npm run build:web`) sets `VITE_APP_PLATFORM=web`, which activates a shim layer that replaces `window.electron` IPC with browser-compatible equivalents. In this mode API keys are stored in `localStorage` rather than the OS keychain.

### Key Frontend Libraries

| Library | Version | Role |
|---|---|---|
| **Electron** | 35 | Desktop shell, window management, IPC |
| **Vue 3** | 3.5 | Reactive component framework |
| **TypeScript** | 5.8 | Static typing across the renderer |
| **Pinia** | 3 | Global state management (stores) |
| **Element Plus** | 2.10 | UI component library |
| **axios** | 1.10 | HTTP client (`HttpClient` wrapper in `services/`) |
| **CodeMirror 6** | 6 | Chapter prose editor (`CodeMirrorEditor` component) |
| **@vue-flow/core** | 1.46 | Workflow canvas (node/edge diagram editor) |
| **keytar** | 7.9 | OS keychain for LLM API key storage |
| **electron-vite** | 3.1 | Unified Electron + Vite build pipeline |

Sources: [frontend/package.json]()

---

## Inter-Tier Communication

All communication between the renderer and the backend uses **HTTP** to `http://localhost:8000`. There are no WebSocket connections; streaming uses **Server-Sent Events (SSE)**.

### Communication Patterns

| Pattern | Transport | Used For |
|---|---|---|
| Standard request/response | HTTP GET / POST / PUT / DELETE | CRUD operations, config, context assembly |
| Streaming response | HTTP POST → SSE | AI text generation (`/api/ai/generate/stream`) |
| Streaming response | HTTP POST → SSE | Inspiration assistant chat |
| Workflow run polling | SSE or periodic HTTP | Workflow run status updates (`useCardStore`) |
| Side-effect notification | `X-Workflows-Started` response header | Frontend notified a workflow was triggered as a by-product of a save or generate call |

### CORS and Origin Policy

The `CORSMiddleware` in [backend/main.py:65-73]() allows all origins by default (`CORS_ORIGINS=*`). For production or multi-user web deployments, set `CORS_ORIGINS` to a comma-separated list of permitted origins. The `X-Workflows-Started` header is explicitly included in `expose_headers` so the frontend's axios interceptors can read it.

Sources: [backend/main.py:61-76]()

---

## Configuration Reference

All backend configuration is managed by the `Settings` class at [backend/app/core/config.py:186-212](), which composes these `pydantic-settings` sub-objects:

| Class | Key Environment Variables | Purpose |
|---|---|---|
| `AppSettings` | `APP_NAME`, `API_PREFIX`, `CORS_ORIGINS`, `DEBUG` | Application metadata, routing, CORS |
| `DatabaseSettings` | `NOVELFORGE_DB_PATH`, `DB_ECHO` | SQLite file location; optional SQL echo |
| `KnowledgeGraphSettings` | `KNOWLEDGE_GRAPH_PROVIDER` | `sqlmodel` (default) or `neo4j` |
| `Neo4jSettings` | `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD` | Neo4j connection (if KG provider = neo4j) |
| `BootstrapSettings` | `BOOTSTRAP_OVERWRITE` | Whether built-in resources (prompts, card types, workflows) are overwritten at startup |
| `AISettings` | `MAX_TOOL_CALL_RETRIES` | Max retries for LLM tool call failures |
| `WorkflowSettings` | `WORKFLOW_RETENTION_PERSISTENT_DAYS` | Days to retain persistent workflow run history |

All values are read from `backend/.env` (or the executable's directory in a packaged build). Copy `backend/.env.example` to `backend/.env` to get started.

Sources: [backend/app/core/config.py]()

---

## Directory Layout

```
NovelForge/
├── backend/
│   ├── main.py                     # FastAPI app entry point; middleware; lifespan
│   ├── novelforge.db               # SQLite data file (runtime, git-ignored)
│   └── app/
│       ├── api/
│       │   ├── router.py           # api_router — all sub-routers registered here
│       │   └── endpoints/          # One module per feature area
│       ├── core/
│       │   ├── config.py           # Settings / pydantic-settings hierarchy
│       │   ├── startup.py          # startup() / shutdown() lifecycle functions
│       │   ├── events.py           # Event bus: emit_event / on_event
│       │   └── middleware/         # WorkflowHeaderMiddleware
│       ├── db/
│       │   ├── models.py           # SQLModel table definitions
│       │   └── session.py          # SQLAlchemy engine + session factory
│       ├── services/
│       │   ├── kg_provider.py      # KnowledgeGraphProvider protocol + implementations
│       │   └── workflow/           # Workflow engine, node registry, cleanup
│       ├── schemas/                # Pydantic request/response models
│       └── bootstrap/              # @initializer startup data seeders
└── frontend/
    └── src/
        ├── main/                   # Electron main process (window, IPC, keytar)
        ├── preload/                # Electron preload / window.electron bridge
        └── renderer/src/
            ├── components/         # Vue component tree
            ├── services/           # HttpClient (axios), AI API functions
            ├── stores/             # Pinia stores (useCardStore, useAssistantStore, …)
            └── views/              # Top-level page views
```

Sources: [README.md:676-696](), [backend/main.py](), [frontend/package.json]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- backend/.env.example
- backend/app/bootstrap/card_types.py
- backend/app/core/__init__.py
- backend/app/core/startup.py
- backend/app/schemas/relation_extract.py
- backend/main.py
- frontend/package.json

</details>



This page covers the prerequisites, environment configuration, and commands needed to run NovelForge from source, as well as how to build packaged distributions. It does not cover the architectural design of either tier — for that, see [System Architecture](#1.1).

---

## Prerequisites

| Component | Requirement | Notes |
|-----------|-------------|-------|
| Python | 3.11 | Conda environment recommended |
| Node.js | LTS (18+) | Required for the frontend |
| SQLite | Bundled with Python | Default storage for both core data and the relation graph |
| Neo4j Desktop | 5.16+ (optional) | Only needed if switching `KNOWLEDGE_GRAPH_PROVIDER` to `neo4j` |

---

## Repository Layout

```
NovelForge/
├── backend/
│   ├── main.py               ← FastAPI entry point + uvicorn launcher
│   ├── requirements.txt
│   ├── .env.example          ← copy to .env before first run
│   └── app/
│       ├── api/              ← route definitions
│       ├── db/               ← SQLModel models and session
│       ├── schemas/          ← Pydantic schemas
│       ├── services/         ← business logic
│       ├── bootstrap/        ← startup data initializers
│       └── core/             ← config, events, startup orchestration
└── frontend/
    ├── package.json
    └── src/
        ├── main/             ← Electron main process
        ├── preload/          ← Electron preload scripts
        └── renderer/         ← Vue 3 application
```

Sources: [README.md:676-696](), [backend/main.py:1-97]()

---

## Backend Setup

### Install Dependencies

```bash
git clone https://github.com/RhythmicWave/NovelForge.git
cd NovelForge/backend

conda create -n NovelForge python=3.11
conda activate NovelForge

pip install -r requirements.txt
```

### Configure the Environment

Copy the example file and edit it:

```bash
cp .env.example .env
```

The full set of recognized variables is listed below.

Sources: [README.md:353-371](), [backend/.env.example:1-27]()

---

## Environment Variable Reference

| Variable | Default | Description |
|----------|---------|-------------|
| `KNOWLEDGE_GRAPH_PROVIDER` | `sqlite` | Storage backend for the relation graph. Set to `neo4j` to use Neo4j Desktop instead. |
| `NOVELFORGE_DB_PATH` | `backend/novelforge.db` | Override the SQLite database file path. |
| `NEO4J_URI` | `neo4j://127.0.0.1:7687` | Neo4j connection URI (only used when `KNOWLEDGE_GRAPH_PROVIDER=neo4j`). |
| `NEO4J_USER` | `neo4j` | Neo4j username. |
| `NEO4J_PASSWORD` | `12345678` | Neo4j password. |
| `ASSISTANT_USE_LANGCHAIN` | `1` | Set to `1` to use the LangChain tool-agent for the Inspiration Assistant. |
| `MAX_TOOL_CALL_RETRIES` | `5` | Maximum retries when an LLM tool call fails. |
| `BOOTSTRAP_OVERWRITE` | `true` | Whether to overwrite built-in resources (prompts, knowledge base, workflows) on startup. Set to `false` if you have manually edited any built-in resource. |
| `WORKFLOW_RETENTION_PERSISTENT_DAYS` | `7` | How many days to retain persistent workflow run records. |

> **Upgrade tip:** If you have not edited built-in resources directly, keep `BOOTSTRAP_OVERWRITE=true` so each restart pulls in the latest built-in defaults. If you have customized built-in resources, duplicate them first (rename the copy), then set `BOOTSTRAP_OVERWRITE=false` to prevent your edits from being overwritten.

Sources: [backend/.env.example:1-27](), [README.md:387-401]()

---

## Running the Backend

```bash
# from NovelForge/backend/
python main.py
```

This launches uvicorn on `http://0.0.0.0:8000` with `reload=True`. The backend is also accessible at `http://localhost:8000/docs` (Swagger UI) and `/redoc`.

**Startup sequence diagram**

```mermaid
flowchart TD
    A["python main.py"] --> B["_load_env_from_nearby()\nmain.py:4-19"]
    B --> C["FastAPI(lifespan=lifespan)\nmain.py:52-59"]
    C --> MW1["WorkflowHeaderMiddleware\nmain.py:63"]
    C --> MW2["CORSMiddleware\nmain.py:65-73"]
    C --> R["api_router included\nmain.py:76"]
    C --> U["uvicorn.run(host=0.0.0.0 port=8000 reload=True)\nmain.py:91-96"]
    U --> L["lifespan(app)\nmain.py:32-47"]
    L --> S["startup()\napp/core/startup.py:97"]
    S --> S1["init_database()"]
    S --> S2["init_application_data()\nruns @initializer functions"]
    S --> S3["register_event_handlers()"]
    S --> S4["register_workflow_nodes()"]
    S --> S5["cleanup_zombie_runs()"]
    L --> C2["cleanup_expired_runs()\nmain.py:43-45"]
```

Sources: [backend/main.py:1-97](), [backend/app/core/startup.py:97-123]()

The `startup()` function in [backend/app/core/startup.py:97-123]() orchestrates five phases:

| Phase | Function | What it does |
|-------|----------|--------------|
| 1 | `init_database()` | Runs `SQLModel.metadata.create_all(engine)` to create missing tables |
| 2 | `init_application_data()` | Discovers and runs all `@initializer`-decorated functions (card types, prompts, workflows, etc.) |
| 3 | `register_event_handlers()` | Imports `app.services` modules so `@on_event` decorators register |
| 4 | `register_workflow_nodes()` | Discovers and registers `@register_node`-decorated workflow node classes |
| 5 | `cleanup_zombie_runs()` | Marks any `WorkflowRun` still in `running` state as `failed` (handles prior crash) |

After `startup()` returns, `lifespan` calls `cleanup_expired_runs()` to purge stale workflow run records according to `WORKFLOW_RETENTION_PERSISTENT_DAYS`.

Sources: [backend/app/core/startup.py:1-134](), [backend/main.py:32-47]()

---

## Frontend Setup

```bash
cd NovelForge/frontend
npm install
```

The `postinstall` hook in [frontend/package.json:24]() automatically runs `electron-builder install-app-deps` to compile native modules (including `keytar`) for the current Electron version.

---

## Running the Frontend

**Frontend run modes diagram**

```mermaid
flowchart LR
    subgraph "Dev modes"
        D1["npm run dev\nelectron-vite dev"]
        D2["npm run dev:web\nvite dev -c vite.config.web.ts\nVITE_APP_PLATFORM=web"]
    end
    subgraph "Production build"
        B1["npm run build\nelectron-vite build"]
        B2["npm run build:web\nvite build -c vite.config.web.ts"]
    end
    subgraph "Packaged distributions"
        P1["npm run build:win\nelectron-builder --win"]
        P2["npm run build:mac\nelectron-builder --mac"]
        P3["npm run build:linux\nelectron-builder --linux"]
        P4["npm run build:unpack\nelectron-builder --dir"]
    end
    B1 --> P1
    B1 --> P2
    B1 --> P3
    B1 --> P4
```

### Electron Dev Mode

```bash
npm run dev
```

Starts `electron-vite dev`, which launches both the Vite dev server for the renderer process and the Electron shell simultaneously. Hot module replacement is active. The app connects to the backend at `http://localhost:8000` by default.

### Web Dev Mode

```bash
npm run dev:web
```

Sets `VITE_APP_PLATFORM=web` and starts Vite against `vite.config.web.ts`. This renders the application in a standard browser, with Electron APIs shimed by a mock layer (see [Application Shell](#6.1)). Useful for UI development without an Electron environment.

### Frontend npm Script Summary

| Script | Invokes | Purpose |
|--------|---------|---------|
| `dev` | `electron-vite dev` | Electron + Vue hot-reload dev |
| `dev:web` | `vite dev -c vite.config.web.ts` | Browser-only dev with web-mock layer |
| `build` | `typecheck` then `electron-vite build` | Full Electron production build |
| `build:web` | `vite build -c vite.config.web.ts` then `postbuild-copy-backend.cjs` | Web-only production build |
| `build:win` | `build` then `electron-builder --win` | Windows `.exe` installer |
| `build:mac` | `build` then `electron-builder --mac` | macOS `.dmg` |
| `build:linux` | `build` then `electron-builder --linux` | Linux package |
| `build:unpack` | `build` then `electron-builder --dir` | Unpacked directory (no installer) |
| `preview:web` | `vite preview -c vite.config.web.ts` | Preview web production build locally |
| `gen:types` | `openapi-typescript` from `http://127.0.0.1:8000/openapi.json` | Regenerate TypeScript types from live backend |

Sources: [frontend/package.json:9-31]()

---

## Using a Packaged Distribution

If you are using a pre-built release rather than running from source:

1. Download and extract the release archive (`.zip` or `.7z`) from the Releases page.
2. Edit `backend/.env` to set your database path and (if applicable) Neo4j credentials.
3. Run `backend/NovelForgeBackend.exe` to start the backend.
4. Run `NovelForge.exe` to launch the frontend.

The primary data file is `backend/novelforge.db`. To migrate between versions, copy this file to the corresponding location in the new release.

Sources: [README.md:404-416]()

---

## First-Run Configuration

After the application is running, the first action required before any AI features are usable is to configure at least one LLM provider via **Settings → LLM Configuration**. This creates an `LLMConfig` record in the database which is referenced by card types and AI generation endpoints. For details on the LLM configuration system, see [LLM Configuration](#4.1).

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- backend/app/api/router.py
- backend/app/core/config.py
- backend/app/db/models.py
- backend/app/schemas/wizard.py
- backend/app/services/kg_provider.py
- frontend/package.json

</details>



This page explains the foundational abstractions that underpin every feature in NovelForge: **Cards**, **Card Types**, **Projects**, the **Schema-first design**, and the **@DSL context injection** system. Understanding these four pillars is a prerequisite for working with any other part of the codebase.

For detailed API documentation of each concept, see [Cards and Card Types](#2.1), [Projects](#2.2), [Schema System](#2.3), and [Context Injection](#2.4). For information about how the backend persists these models, see [Data Models](#3.1).

---

## The Four Pillars

NovelForge is organized around four interlocking design principles:

| Pillar | Purpose | Key Code Entity |
|---|---|---|
| Cards | Modular, hierarchical content units | `Card` (SQLModel) |
| Card Types | Reusable templates governing schema and AI behavior | `CardType` (SQLModel) |
| Schema-first output | JSON Schema drives both UI forms and AI output validation | `json_schema` field on `CardType` / `Card` |
| @DSL context injection | Reference project data by title, type, or position inside prompt templates | Prompt `template` strings; context resolver service |

---

## Cards

A **Card** is the atomic content unit in NovelForge. Everything a user writes—a character profile, a chapter outline, a scene description—is a Card. Cards are stored in the `Card` table and defined by the `Card` SQLModel class.

**Core fields on `Card`:**

[backend/app/db/models.py:89-131]()

| Field | Type | Description |
|---|---|---|
| `id` | `int` | Primary key |
| `title` | `str` | Display name; used by the @DSL to reference this card by title |
| `content` | `Any` (JSON) | The card's actual data, structured according to the effective schema |
| `card_type_id` | `int` (FK) | Points to the governing `CardType` |
| `project_id` | `int` (FK) | Owning `Project` |
| `parent_id` | `int` (FK, self-ref) | Enables parent/child tree structure |
| `display_order` | `int` | Sibling ordering within the same parent |
| `json_schema` | `dict` (JSON) | Per-instance schema override; `null` means inherit from `CardType` |
| `ai_params` | `dict` (JSON) | Per-instance AI parameters override; `null` means inherit from `CardType` |
| `ai_context_template` | `str` | Per-instance context injection template |
| `ai_modified` | `bool` | Whether AI has written to this card |
| `needs_confirmation` | `bool` | Whether the user still needs to accept AI changes |
| `last_modified_by` | `str` | `'user'`, `'ai'`, or `None` |

### Card Hierarchy

Cards form a tree structure via the `parent_id` self-referential foreign key. Children are cascade-deleted when their parent is deleted.

**Card Tree Structure:**

```mermaid
graph TD
    P["Project"]
    C1["Card: 故事大纲\n(Story Outline)"]
    C2["Card: 分卷大纲 Vol.1\n(Volume Outline 1)"]
    C3["Card: 分卷大纲 Vol.2\n(Volume Outline 2)"]
    C4["Card: 阶段大纲 1\n(Stage Outline 1)"]
    C5["Card: 章节大纲 1\n(Chapter Outline 1)"]
    C6["Card: 章节正文 1\n(Chapter Text 1)"]

    P --> C1
    C1 --> C2
    C1 --> C3
    C2 --> C4
    C4 --> C5
    C5 --> C6
```

Sources: [backend/app/db/models.py:89-131]()

### AI Modification State Machine

When the AI writes to a card, the card transitions through a set of boolean flags that track whether user confirmation is still needed. This is used to gate workflow triggers (e.g., a `card.saved` workflow only fires once the user has confirmed).

**AI Modification States:**

```mermaid
stateDiagram-v2
    [*] --> "Unmodified": "Card created"
    "Unmodified" --> "AI Modified\n(needs_confirmation=true)": "AI writes content"
    "AI Modified\n(needs_confirmation=true)" --> "Confirmed\n(needs_confirmation=false)": "User saves/confirms"
    "AI Modified\n(needs_confirmation=true)" --> "Rejected": "User discards AI output"
    "Confirmed\n(needs_confirmation=false)" --> "AI Modified\n(needs_confirmation=true)": "AI re-writes"
    "Rejected" --> "Unmodified": "Card restored"
```

The three fields involved are `ai_modified`, `needs_confirmation`, and `last_modified_by` on the `Card` model.

Sources: [backend/app/db/models.py:129-131]()

---

## Card Types

A **Card Type** defines the *template* for a class of cards. It stores the default JSON schema, default AI parameters, and behavioral flags. Individual `Card` instances inherit these defaults unless they supply their own overrides.

**Core fields on `CardType`:**

[backend/app/db/models.py:68-86]()

| Field | Type | Description |
|---|---|---|
| `name` | `str` | Display name (e.g., `"角色"`, `"章节"`) |
| `model_name` | `str` | Legacy alias used for backward compatibility |
| `json_schema` | `dict` (JSON) | Default JSON Schema for all cards of this type |
| `ai_params` | `dict` (JSON) | Default AI parameters (model, prompt, temperature, etc.) |
| `is_singleton` | `bool` | If `true`, only one card of this type may exist per project |
| `built_in` | `bool` | System-defined types that ship with the application |
| `is_ai_enabled` | `bool` | Whether AI generation is available for this type |
| `editor_component` | `str` | Optional custom Vue component (e.g., `'NovelEditor'`) |
| `default_ai_context_template` | `str` | Type-level default context injection template |
| `ui_layout` | `dict` (JSON) | Optional layout hint for `SectionedForm` on the frontend |

### Schema and AI Parameter Inheritance

Both `json_schema` and `ai_params` follow a two-level inheritance model. The `CardType` sets the default, and each `Card` instance may override it with its own value. A `null` instance value means "use the type default."

**Schema and ai_params resolution:**

```mermaid
flowchart LR
    CT["CardType\n.json_schema\n.ai_params"]
    CI["Card instance\n.json_schema (nullable)\n.ai_params (nullable)"]
    EFF["Effective schema/params\nused for generation & form rendering"]

    CT -->|"fallback if instance is null"| EFF
    CI -->|"takes precedence if not null"| EFF
```

Sources: [backend/app/db/models.py:68-131]()

---

## Projects

A **Project** is the top-level container for all cards that belong to a single novel. It is represented by the `Project` SQLModel.

[backend/app/db/models.py:9-15]()

| Field | Type | Description |
|---|---|---|
| `id` | `int` | Primary key |
| `name` | `str` | Unique project name |
| `description` | `str` | Optional description |
| `cards` | `List[Card]` | All cards belonging to this project (cascade delete) |

### The `__free__` Project

A special project named `__free__` acts as the container for unstructured "idea cards" created in the **Ideas Workbench** (灵感工作台). These cards are not constrained by a project structure and can later be moved or copied into a real project.

### Project Lifecycle

When a project is created, it can optionally trigger an `onprojectcreate` workflow that auto-populates a card tree (e.g., the built-in Snowflake Writing Method workflow). When a project is deleted, the cascade delete removes all associated cards, and the knowledge graph data for that project is also cleaned up.

For the full project API, see [Projects API](#3.3) and [Projects](#2.2).

Sources: [backend/app/db/models.py:9-15]()

---

## Schema-First Design

NovelForge follows a **schema-first** principle: a JSON Schema is attached to each Card Type (and optionally overridden per card instance). This schema drives three things simultaneously:

1. **Dynamic form generation** — the frontend renders form fields from the schema using `ModelDrivenForm`.
2. **AI output validation** — the schema is compiled into a Pydantic output model at generation time, so the LLM must conform to the declared structure.
3. **Schema Studio** — users can interactively edit a card's schema in the UI and optionally push changes back to the parent Card Type.

**How the schema flows through the system:**

```mermaid
flowchart TD
    CT["CardType.json_schema\n(type-level default)"]
    CI["Card.json_schema\n(instance override, nullable)"]
    EFF["Effective Schema\n(resolved at generation / render time)"]
    MDF["ModelDrivenForm\n(Vue frontend)"]
    LLM["LLM output model\n(Pydantic, constructed at runtime)"]
    SS["Schema Studio\n(interactive editor)"]

    CT --> EFF
    CI -->|"overrides if set"| EFF
    EFF --> MDF
    EFF --> LLM
    SS -->|"edits Card.json_schema"| CI
    SS -->|"apply to type"| CT
```

The schema stored in `json_schema` follows standard JSON Schema conventions and supports `$ref` to `$defs` for reusable embedded sub-schemas. Supported field types include strings, numbers, booleans, arrays, tuples, and special `relation` embed types.

For deeper details, see [Schema System](#2.3).

Sources: [backend/app/db/models.py:68-131](), [README.md:496-523]()

---

## @DSL Context Injection

The **@DSL** is a mini-language embedded inside prompt `template` strings (stored in the `Prompt` model). It lets prompt authors reference live project data—any card or group of cards—at the moment the prompt is rendered, without hardcoding content.

[backend/app/db/models.py:58-65]()

### Reference Forms

| Syntax | What it resolves to |
|---|---|
| `@卡片标题` | Card with that exact title |
| `@self` | The card currently being processed |
| `@parent` | The parent of `@self` |
| `@type:角色卡` | All cards of type `"角色卡"` in the project |
| `@KB{name=知识库名称}` | Contents of a named `Knowledge` record (knowledge base injection) |
| `@卡片标题.content.字段名` | A specific field from a card's content |

### Filters

Filters narrow down which cards are selected when referencing by type or relative position:

| Filter | Behavior |
|---|---|
| `[previous]` | The immediately preceding sibling card |
| `[previous:global:n]` | The `n` most recent cards of the same type in global tree pre-order |
| `[sibling]` | All siblings at the same level |
| `[index=expr]` | Card at a computed index (e.g., `$self.content.volume_number - 1`) |
| `[filter:condition]` | Field-level condition (e.g., `content.level > 5`, `content.name in $self.content.entity_list`) |

### Example

To inject the three most recent chapter cards (title + full text) into a continuation prompt:

```
@type:章节正文[previous:global:3].content
```

**How @DSL resolves at runtime:**

```mermaid
flowchart LR
    PT["Prompt.template\n(raw string with @refs)"]
    PR["Context resolver\n(backend service)"]
    DB["Card / CardType\n(SQLite via SQLModel)"]
    KB["Knowledge\n(SQLite via SQLModel)"]
    RP["Rendered prompt\n(injected context)"]
    LLM["LLM API call"]

    PT --> PR
    PR -->|"query cards by title/type/position"| DB
    PR -->|"@KB{name=...} lookup"| KB
    PR --> RP
    RP --> LLM
```

For the full specification including all filter syntax and field-level selectors, see [Context Injection](#2.4).

Sources: [README.md:532-549](), [backend/app/db/models.py:58-65](), [backend/app/db/models.py:147-153]()

---

## How the Four Pillars Relate

The diagram below shows how a typical AI generation request draws on all four pillars:

```mermaid
flowchart TD
    USER["User: generate card content"]
    PROJ["Project\n(scopes the card tree)"]
    CARD["Card\n(target instance)"]
    CT["CardType\n(provides json_schema, ai_params)"]
    DSL["@DSL resolver\n(assembles context from cards + Knowledge)"]
    SCHEMA["Effective JSON Schema\n(validates LLM output)"]
    LLM["LLM (via LLMConfig)"]
    RESULT["Structured output\nwritten back to Card.content"]

    USER --> CARD
    CARD --> PROJ
    CARD --> CT
    CT -->|"json_schema"| SCHEMA
    CT -->|"ai_params"| LLM
    CARD -->|"ai_context_template / prompt_name"| DSL
    PROJ -->|"card tree data"| DSL
    DSL -->|"rendered system + user prompt"| LLM
    SCHEMA -->|"output model"| LLM
    LLM --> RESULT
    RESULT -->|"sets ai_modified=true\nneeds_confirmation=true"| CARD
```

Sources: [backend/app/db/models.py:9-131](), [README.md:70-95]()

---

# Page: Cards and Card Types

# Cards and Card Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- backend/app/api/endpoints/cards.py
- backend/app/api/router.py
- backend/app/core/config.py
- backend/app/db/models.py
- backend/app/schemas/card.py
- backend/app/schemas/wizard.py
- backend/app/services/card_export_service.py
- backend/app/services/kg_provider.py
- frontend/src/renderer/src/api/cards.ts
- frontend/src/renderer/src/components/cards/CardExportDialog.vue
- frontend/src/renderer/src/components/editors/TagsEditor.vue
- frontend/src/renderer/src/composables/useSidebarResizer.ts
- frontend/src/renderer/src/stores/useCardStore.ts

</details>



This page documents the `Card` and `CardType` data models, their fields, the parent/child tree structure, the `display_order` mechanism, the AI modification state machine (`ai_modified`, `needs_confirmation`, `last_modified_by`), and how `json_schema` and `ai_params` are inherited from type to instance. For the API endpoints that operate on cards and card types, see [Cards API](#3.2). For the schema editing UI and how schemas drive dynamic forms, see [Schema System](#2.3). For how cards belong to a project container, see [Projects](#2.2).

---

## Overview

A **Card** is the fundamental content unit in NovelForge. Every piece of project content — characters, scenes, chapters, synopses, outlines — is stored as a Card. Cards are grouped and constrained by a **CardType**, which defines the schema that governs the card's content, the AI parameters used when generating content for it, and whether AI is enabled at all.

The two models are defined in [backend/app/db/models.py:68-131]().

---

## CardType

`CardType` is a template record that defines the shape and behaviour of a category of cards.

### Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `id` | `int` (PK) | auto | Primary key |
| `name` | `str` | — | Display name; used for lookup and @DSL references |
| `model_name` | `Optional[str]` | `None` | Legacy compatibility alias; falls back to `name` when absent |
| `description` | `Optional[str]` | `None` | Human-readable description |
| `json_schema` | `Optional[dict]` | `None` | JSON Schema controlling the card's structured content fields |
| `ai_params` | `Optional[dict]` | `None` | Type-level default AI generation parameters (model ID, prompt, sampling) |
| `editor_component` | `Optional[str]` | `None` | Optional custom Vue component name, e.g. `'NovelEditor'` |
| `is_ai_enabled` | `bool` | `True` | Whether AI generation is available for cards of this type |
| `is_singleton` | `bool` | `False` | If `True`, at most one card of this type may exist per project |
| `built_in` | `bool` | `False` | System-provided types; cannot be deleted via the API |
| `default_ai_context_template` | `Optional[str]` | `None` | Default `@DSL` context injection template for all cards of this type |
| `ui_layout` | `Optional[dict]` | `None` | Optional UI layout hint for `SectionedForm` rendering in the frontend |

Sources: [backend/app/db/models.py:68-86](), [backend/app/schemas/card.py:8-22]()

### Built-in Types vs User-Created Types

The `built_in` flag marks types that ship with NovelForge. The delete endpoint enforces this:

```
if getattr(db_card_type, 'built_in', False):
    raise HTTPException(status_code=400, detail="系统内置卡片类型不可删除")
```

Built-in types can be read and updated (schema, ai_params), but not deleted. User-created types carry `built_in=False` and have no such restriction.

Sources: [backend/app/api/endpoints/cards.py:84-94]()

### Singleton Types

When `is_singleton=True`, the `CardService` enforces that only one card of that type exists within a given project. Attempting to create a second singleton card raises a `BusinessException`. A common use case is a project-level "Synopsis" card.

Sources: [backend/app/db/models.py:80]()

---

## Card

`Card` is a content instance of a `CardType`.

### Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `id` | `int` (PK) | auto | Primary key |
| `title` | `str` | — | Display title |
| `model_name` | `Optional[str]` | `None` | Instance-level model name override |
| `content` | `Any` (JSON) | `{}` | Structured content; shape is governed by effective `json_schema` |
| `created_at` | `datetime` | now | Creation timestamp |
| `json_schema` | `Optional[dict]` | `None` | Instance schema override; `None` means follow the type's schema |
| `ai_params` | `Optional[dict]` | `None` | Instance AI params override; `None` means follow the type's params |
| `parent_id` | `Optional[int]` | `None` | FK to `card.id` for tree structure; `None` = root card |
| `display_order` | `int` | `0` | Sort key within the same parent |
| `project_id` | `int` | — | FK to `project.id` |
| `card_type_id` | `int` | — | FK to `cardtype.id` |
| `ai_context_template` | `Optional[str]` | `None` | Per-card context injection template; overrides the type-level default |
| `ai_modified` | `bool` | `False` | Whether the card was last modified by AI |
| `needs_confirmation` | `bool` | `False` | Whether the user needs to confirm AI-applied changes |
| `last_modified_by` | `Optional[str]` | `None` | `'user'` \| `'ai'` \| `None` |

Sources: [backend/app/db/models.py:89-131](), [backend/app/schemas/card.py:49-89]()

---

## Hierarchical Tree Structure

Cards form an arbitrary-depth tree via the self-referential `parent_id` / `parent` / `children` relationship on the `Card` model.

**Tree structure diagram**

```mermaid
erDiagram
    Card {
        int id PK
        string title
        int parent_id FK
        int display_order
        int project_id FK
        int card_type_id FK
    }
    Card ||--o{ Card : "parent_id -> id (children)"
```

- A card with `parent_id = None` is a root-level card within its project.
- The SQLAlchemy cascade is set to `"all, delete, delete-orphan"` with `single_parent=True`, so deleting a parent recursively deletes all descendants.
- `display_order` is an integer that controls the position of a card relative to its siblings (cards sharing the same `parent_id`). A dedicated batch endpoint (`POST /cards/batch-reorder`) accepts a list of `{card_id, display_order, parent_id}` objects, updating all positions in a single transaction.

Sources: [backend/app/db/models.py:102-125](), [backend/app/api/endpoints/cards.py:250-292]()

The frontend reconstructs the flat list returned by the API into a tree using `buildCardTree` in [frontend/src/renderer/src/stores/useCardStore.ts:22-47](). Root-level sorting by `display_order` is applied recursively at every level.

---

## Schema and AI Params Inheritance

Both `json_schema` and `ai_params` follow the same two-level inheritance pattern: the `CardType` holds type-level defaults; a `Card` instance may hold an override or be `None` to follow its type.

**Schema/AI params inheritance diagram**

```mermaid
flowchart TD
    CardTypeRecord["CardType\n(json_schema, ai_params)"]
    CardInstance["Card\n(json_schema=None → follows type\nai_params=None → follows type)"]
    EffectiveSchema["effective_schema\n(compose_schema_with_card_types)"]
    EffectiveParams["effective_params\n(merge_effective_ai_params)"]

    CardTypeRecord -->|"inherited when card.json_schema is None"| CardInstance
    CardInstance --> EffectiveSchema
    CardInstance --> EffectiveParams
    CardTypeRecord --> EffectiveSchema
    CardTypeRecord --> EffectiveParams
```

The API responses for both schema and AI params include three fields:

| Response Field | Meaning |
|---|---|
| `json_schema` | The card instance's own override (`None` if following type) |
| `effective_schema` | The resolved schema actually in use (type's or instance's) |
| `follow_type` | `True` when `json_schema` is `None` (instance defers to type) |

Same structure applies for `ai_params` / `effective_params` / `follow_type`.

Setting a card's `json_schema` to `null` via `PUT /cards/{card_id}/schema` reverts the instance to following its type. Conversely, `POST /cards/{card_id}/schema/apply-to-type` copies the instance's schema back to the type, updating all cards of that type that haven't overridden their own schema.

Sources: [backend/app/api/endpoints/cards.py:326-403](), [backend/app/db/models.py:75-100]()

---

## AI Modification State Machine

When an AI generation pipeline writes changes to a card it sets `ai_modified=True`, `needs_confirmation=True`, and `last_modified_by='ai'`. The user must then explicitly save (confirm) the card to transition through to the next state.

**AI modification state machine**

```mermaid
stateDiagram-v2
    [*] --> Clean : "Card created by user\n(last_modified_by=None)"
    Clean --> AIModified : "AI writes card\n(ai_modified=True, needs_confirmation=True,\nlast_modified_by='ai')"
    AIModified --> Confirmed : "User saves card\n(needs_confirmation cleared to False)"
    Confirmed --> Clean : "ai_modified=False,\nlast_modified_by='user'"
    Clean --> UserEdited : "User saves card\n(last_modified_by='user')"
    UserEdited --> Clean : "(stays as user-owned)"
    Confirmed --> WorkflowTriggered : "card.saved event emitted"
    UserEdited --> WorkflowTriggered : "card.saved event emitted"
```

The full transition logic lives in the `update_card` endpoint at [backend/app/api/endpoints/cards.py:192-247]():

1. **Scenario 1 — User confirms AI changes**: `was_needs_confirmation=True` and the update clears it to `False`. The handler sets `last_modified_by='user'` and `ai_modified=False`, then emits `card.saved`.
2. **Scenario 2 — Normal user save**: `was_needs_confirmation=False`. The handler sets `last_modified_by='user'` and emits `card.saved`.

The three tracking fields and their semantics:

| Field | Type | Values | Meaning |
|---|---|---|---|
| `ai_modified` | `bool` | `True` / `False` | Card content was last written by AI |
| `needs_confirmation` | `bool` | `True` / `False` | Card is pending user review of AI changes |
| `last_modified_by` | `Optional[str]` | `'ai'` / `'user'` / `None` | Identity of the last writer |

The frontend reads `needs_confirmation` from `CardRead` to visually flag cards requiring review, and sends `{ needs_confirmation: false }` in the `CardUpdate` payload when the user accepts changes.

Sources: [backend/app/db/models.py:128-131](), [backend/app/schemas/card.py:74-89](), [backend/app/api/endpoints/cards.py:192-247]()

---

## Relationship Between Card and CardType

**Entity and code symbol diagram**

```mermaid
classDiagram
    class CardType {
        +int id
        +str name
        +Optional~str~ model_name
        +Optional~dict~ json_schema
        +Optional~dict~ ai_params
        +bool is_singleton
        +bool built_in
        +bool is_ai_enabled
        +Optional~str~ default_ai_context_template
        +Optional~dict~ ui_layout
    }

    class Card {
        +int id
        +str title
        +Any content
        +Optional~int~ parent_id
        +int display_order
        +Optional~dict~ json_schema
        +Optional~dict~ ai_params
        +bool ai_modified
        +bool needs_confirmation
        +Optional~str~ last_modified_by
        +Optional~str~ ai_context_template
    }

    class CardTypeService {
        +create()
        +get_all()
        +get_by_id()
        +update()
        +delete()
    }

    class CardService {
        +create()
        +get_by_id()
        +get_all_for_project()
        +update()
        +delete()
        +copy_card()
        +move_card()
    }

    CardType "1" --> "0..*" Card : "card_type_id"
    Card "0..1" --> "0..*" Card : "parent_id (tree)"
    CardTypeService ..> CardType : "manages"
    CardService ..> Card : "manages"
```

Sources: [backend/app/db/models.py:68-131](), [backend/app/api/endpoints/cards.py:1-403]()

---

## API Endpoints Summary

The card and card type endpoints are registered without a prefix in the router at [backend/app/api/router.py:22]() and served under `/api`.

| Method | Path | Description |
|---|---|---|
| `POST` | `/card-types` | Create a card type |
| `GET` | `/card-types` | List all card types |
| `GET` | `/card-types/{id}` | Get a single card type |
| `PUT` | `/card-types/{id}` | Update a card type |
| `DELETE` | `/card-types/{id}` | Delete a non-built-in card type |
| `GET` | `/card-types/{id}/schema` | Get type-level JSON schema |
| `PUT` | `/card-types/{id}/schema` | Update type-level JSON schema |
| `GET` | `/card-types/{id}/ai-params` | Get type-level AI params |
| `PUT` | `/card-types/{id}/ai-params` | Update type-level AI params |
| `POST` | `/projects/{project_id}/cards` | Create a card (triggers `card.saved`) |
| `GET` | `/projects/{project_id}/cards` | List all cards for a project |
| `POST` | `/projects/{project_id}/cards/export` | Export cards as TXT / MD / JSON |
| `GET` | `/cards/{id}` | Get a single card |
| `PUT` | `/cards/{id}` | Update a card (triggers `card.saved`) |
| `DELETE` | `/cards/{id}` | Delete a card (recursive) |
| `POST` | `/cards/batch-reorder` | Batch update `display_order` and `parent_id` |
| `POST` | `/cards/{id}/copy` | Copy card to a project |
| `POST` | `/cards/{id}/move` | Move card to a project |
| `GET` | `/cards/{id}/schema` | Get effective schema for a card |
| `PUT` | `/cards/{id}/schema` | Set (or clear) instance schema override |
| `POST` | `/cards/{id}/schema/apply-to-type` | Push instance schema back to the type |
| `GET` | `/cards/{id}/ai-params` | Get effective AI params for a card |
| `PUT` | `/cards/{id}/ai-params` | Set (or clear) instance AI params override |
| `POST` | `/cards/{id}/ai-params/apply-to-type` | Push instance AI params back to the type |

Sources: [backend/app/api/endpoints/cards.py:43-403]()

---

## Frontend State: `useCardStore`

On the frontend, the `useCardStore` Pinia store ([frontend/src/renderer/src/stores/useCardStore.ts:50-291]()) maintains the authoritative flat list `cards` and a derived `cardTree` computed property.

- `fetchCards(projectId)` — fetches all cards for the current project.
- `addCard(cardData, options)` — creates a card; `silent` mode inserts directly into local state without a full re-fetch.
- `modifyCard(cardId, cardData)` — calls `updateCardRaw` and reads the `X-Workflows-Started` response header; if workflow run IDs are present, subscribes to their SSE completion events and refreshes affected cards.
- `removeCard(cardId)` — deletes a card and triggers a full re-fetch.
- `cardTree` — a computed tree built by `buildCardTree`, sorted by `display_order` at each level.

The TypeScript API layer wraps all HTTP calls and re-exports the generated OpenAPI types (`CardRead`, `CardTypeRead`, `CardCreate`, `CardUpdate`) from [frontend/src/renderer/src/api/cards.ts:1-105]().

Sources: [frontend/src/renderer/src/stores/useCardStore.ts:50-291](), [frontend/src/renderer/src/api/cards.ts:1-45]()

---

# Page: Projects

# Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/router.py
- backend/app/core/config.py
- backend/app/db/models.py
- backend/app/schemas/project.py
- backend/app/schemas/wizard.py
- backend/app/services/kg_provider.py
- backend/app/services/project_service.py
- frontend/src/renderer/src/components/ProjectCreateDialog.vue

</details>



This page describes the `Project` entity: its data model, the reserved `__free__` project, the full creation and deletion lifecycle (including template selection and knowledge-graph cleanup), and the `project.created` event that connects project initialization to the workflow system.

For the API endpoints that expose project CRUD operations to clients, see [3.3](#3.3). For the workflow system that `project.created` triggers, see [7](#7). For the cards that live inside a project, see [2.1](#2.1).

---

## Data Model

The `Project` SQLModel is defined in [backend/app/db/models.py:9-15]().

| Field | Type | Constraints | Notes |
|---|---|---|---|
| `id` | `int` | Primary key, auto | Surrogate key |
| `name` | `str` | Unique, indexed | Human-readable identifier; must be unique across all projects |
| `description` | `str` | Optional | Free-text description |
| `cards` | `List[Card]` | Relationship | All cards belonging to this project; cascade `all, delete-orphan` |

The cascade rule on `cards` means that deleting a `Project` row automatically deletes every child `Card` row via SQLAlchemy. Knowledge-graph data requires a separate cleanup step (see [Deletion](#deletion) below).

The Pydantic/SQLModel schemas used for request/response validation are defined in [backend/app/schemas/project.py]():

| Schema | Inherits | Extra Fields | Use |
|---|---|---|---|
| `ProjectBase` | `SQLModel` | `name`, `description` | Shared base |
| `ProjectCreate` | `ProjectBase` | `template: Optional[str]` | POST body for creation |
| `ProjectRead` | `ProjectBase` | `id: int` | Response body |
| `ProjectUpdate` | `SQLModel` | `name?`, `description?` | PATCH body |

`template` in `ProjectCreate` is an opaque string identifier that routes the new project through a matching initialization workflow (e.g., `"snowflake"`). A value of `None` means a blank project with no initialization workflow.

Sources: [backend/app/db/models.py:9-15](), [backend/app/schemas/project.py]()

---

## The `__free__` Project

**Project structure — reserved project**

```mermaid
graph TD
    A["Normal Projects\n(user-created)"]
    B["__free__ Project\n(system-reserved)"]
    C["Cards\n(type: any)"]
    D["Idea Cards\n(unstructured)"]

    A -->|"owns"| C
    B -->|"owns"| D
    B -->|"name == FREE_PROJECT_NAME"| E["Cannot be deleted"]
```

The constant `FREE_PROJECT_NAME = "__free__"` ([backend/app/services/project_service.py:11]()) names a special system-reserved project. It stores unstructured idea cards that are not tied to any formal novel project.

`get_or_create_free_project(session)` ([backend/app/services/project_service.py:14-22]()) fetches this project by name or creates it on first access. Its description is hardcoded as `"系统保留项目：存放自由卡片"`.

The deletion guard in `delete_project()` ([backend/app/services/project_service.py:98-99]()) explicitly refuses to delete any project whose `name` equals `FREE_PROJECT_NAME`, returning `False` instead.

Sources: [backend/app/services/project_service.py:11-22](), [backend/app/services/project_service.py:93-110]()

---

## Project Lifecycle

**Project lifecycle — service-layer flow**

```mermaid
sequenceDiagram
    participant "Client" as client
    participant "projects router\n(/projects)" as router
    participant "project_service.py" as svc
    participant "SQLite (Project table)" as db
    participant "emit_event()" as events
    participant "WorkflowEngine" as wf
    participant "KGProvider\n(delete_project_graph)" as kg

    client->>router: "POST /projects"
    router->>svc: "create_project(session, ProjectCreate)"
    svc->>db: "INSERT Project"
    svc->>events: "emit_event('project.created', {project_id, template})"
    events->>wf: "trigger matching workflows"
    wf-->>svc: "triggered_run_ids"
    svc-->>router: "(Project, triggered_run_ids)"
    router-->>client: "ProjectRead + run IDs"

    client->>router: "DELETE /projects/{id}"
    router->>svc: "delete_project(session, project_id)"
    svc->>db: "DELETE Project (cascades to Card rows)"
    svc->>kg: "delete_project_graph(project_id)"
    kg-->>svc: "OK"
    svc-->>router: "True"
    router-->>client: "204 No Content"
```

Sources: [backend/app/services/project_service.py]()

### Creation

`create_project(session, project_in)` in [backend/app/services/project_service.py:42-77]() performs the following steps:

1. **Duplicate-name check** — queries for an existing `Project` row with the same `name`; raises `ValueError` if found.
2. **Persist** — `Project.model_validate(project_in)` creates the ORM object; `session.add` + `session.commit` writes it.
3. **Fire `project.created`** — calls `emit_event("project.created", event_data)` where `event_data` contains `session`, `project_id`, and the `template` string from `ProjectCreate`.
4. **Collect run IDs** — the event system populates `event_data["triggered_run_ids"]` with any `WorkflowRun` IDs that were started.
5. **Refresh** — `session.refresh(db_project)` reloads the project including any cards created by the initialization workflow.
6. Returns `(Project, List[int])` — the project object and the list of triggered run IDs.

### Update

`update_project(session, project_id, project_in)` in [backend/app/services/project_service.py:80-90]() applies only the fields present in `ProjectUpdate` (`exclude_unset=True`), so partial updates are safe.

### Deletion

`delete_project(session, project_id)` in [backend/app/services/project_service.py:93-110]():

1. **Guard** — returns `False` for `__free__` or a non-existent project.
2. **Database delete** — `session.delete(project)` + `session.commit()`. SQLAlchemy cascade handles all child `Card` rows.
3. **Knowledge-graph cleanup** — calls `get_provider().delete_project_graph(project_id)`. Errors here are silently suppressed to prevent blocking the main flow.

Sources: [backend/app/services/project_service.py]()

---

## Template Selection and `project.created`

**Template flow — from UI to workflow**

```mermaid
flowchart LR
    A["ProjectCreateDialog.vue\n(selectedTemplate ref)"]
    B["getProjectTemplates()\n(api/workflows)"]
    C["POST /projects\n{name, description, template}"]
    D["create_project()\nproject_service.py"]
    E["emit_event('project.created',\n{project_id, template})"]
    F["WorkflowEngine\n(trigger matching workflow)"]
    G["WorkflowRun\n(initialization tasks)"]

    A -->|"loads"| B
    A -->|"emits 'create' with payload"| C
    C --> D
    D --> E
    E --> F
    F --> G
```

When a user opens `ProjectCreateDialog.vue` ([frontend/src/renderer/src/components/ProjectCreateDialog.vue]()) to create a new project:

1. `loadProjectTemplates()` calls `getProjectTemplates()` to retrieve available templates from the backend. Templates are workflows that have `is_template = true`; each exposes a `template` string identifier and a `workflow_name` display label.
2. The dropdown renders one option per template plus a "空白项目" (blank project) option whose value is `null`.
3. On confirm, `selectedTemplate.value` is attached to the creation payload as `template`.

On the backend, `create_project()` passes this `template` value through `emit_event("project.created", ...)`. Any active workflow that declares a `project.created` trigger matching the template identifier is started by the workflow engine. This is the mechanism that seeds a new project with an initial set of cards (e.g., the Snowflake method wizard).

If `template` is `None`, the event is still emitted but no workflow with a template-specific trigger will match, so the project is created blank.

Sources: [backend/app/services/project_service.py:57-69](), [backend/app/schemas/project.py:12-14](), [frontend/src/renderer/src/components/ProjectCreateDialog.vue]()

---

## Knowledge-Graph Cleanup on Deletion

Every project has an associated subgraph in the knowledge graph (relation data keyed by `project_id`). When a project is deleted, the relation records must be removed separately from the SQLite project table.

`delete_project_graph(project_id)` is a method on the `KnowledgeGraphProvider` protocol ([backend/app/services/kg_provider.py:223]()). Two concrete implementations exist:

| Provider | Implementation | Cleanup mechanism |
|---|---|---|
| `SQLModelKGProvider` | [backend/app/services/kg_provider.py:514]() | Deletes all `KGRelation` rows where `project_id` matches |
| `Neo4jKGProvider` | [backend/app/services/kg_provider.py:225]() | Runs Cypher `DELETE` on all `Entity` nodes and `RELATES_TO` edges in the `proj:{project_id}` group |

The active provider is resolved at runtime by `get_provider()` (controlled by the `KNOWLEDGE_GRAPH_PROVIDER` environment variable, default `"sqlmodel"`). See [backend/app/core/config.py:55-65]() for the `KnowledgeGraphSettings` class.

Sources: [backend/app/services/project_service.py:103-108](), [backend/app/services/kg_provider.py:171-223](), [backend/app/core/config.py:55-65]()

---

## Service and API Registration

All project service functions are thin wrappers around database operations and are consumed by the projects API router.

```mermaid
graph LR
    subgraph "backend/app/api"
        R["router.py\napi_router"]
        PE["endpoints/projects.py\nprojects.router"]
    end
    subgraph "backend/app/services"
        PS["project_service.py\ncreate_project()\nget_project()\nget_projects()\nupdate_project()\ndelete_project()\nget_or_create_free_project()"]
    end
    subgraph "backend/app/db"
        M["models.py\nProject"]
        S["session.py\nengine"]
    end

    R -->|"prefix=/projects"| PE
    PE --> PS
    PS --> M
    PS --> S
```

The router is registered in [backend/app/api/router.py:15]():

```
api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
```

Sources: [backend/app/api/router.py:15](), [backend/app/services/project_service.py]()

---

# Page: Schema System

# Schema System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/endpoints/cards.py
- backend/app/schemas/card.py
- backend/app/services/card_export_service.py
- frontend/.gitignore
- frontend/src/renderer/src/App.vue
- frontend/src/renderer/src/api/cards.ts
- frontend/src/renderer/src/components/Versions.vue
- frontend/src/renderer/src/components/cards/CardExportDialog.vue
- frontend/src/renderer/src/components/common/Header.vue
- frontend/src/renderer/src/components/dynamic-form/ModelDrivenForm.vue
- frontend/src/renderer/src/components/dynamic-form/fields/ArrayField.vue
- frontend/src/renderer/src/components/dynamic-form/fields/BooleanField.vue
- frontend/src/renderer/src/components/dynamic-form/fields/NumberField.vue
- frontend/src/renderer/src/components/dynamic-form/fields/TupleField.vue
- frontend/src/renderer/src/components/shared/SchemaStudio.vue
- frontend/src/renderer/src/composables/useSidebarResizer.ts
- frontend/src/renderer/src/services/updateService.ts

</details>



This page covers the schema-first design that underlies NovelForge's structured card content: how JSON schemas are defined, inherited, resolved, and used to drive both UI form generation and AI output constraints. For information about the card and card type data models themselves (fields, lifecycle, AI tracking state machine), see [Cards and Card Types](#2.1). For how schemas are used during AI content generation specifically, see [Content Generation Endpoints](#4.2) and [Instruction Stream Generation](#4.3).

---

## Overview

Every card type in NovelForge carries a `json_schema` field—a standard JSON Schema object that describes the structure of that type's content. This schema serves three roles simultaneously:

1. **Form generation** — The frontend renders a fully dynamic editing form from the schema, with no hard-coded field definitions.
2. **AI output constraint** — The backend constructs a Pydantic model from the schema at generation time, forcing AI-produced content into the declared shape.
3. **Instance override** — Individual card instances may carry their own `json_schema`, overriding the type-level definition without touching other cards of the same type.

---

## Schema Inheritance and the Effective Schema

The system implements a two-level schema hierarchy. A card always has one active schema—called the **effective schema**—resolved as follows:

```
if card.json_schema is not None:
    effective = card.json_schema          # instance override
else:
    effective = card.card_type.json_schema  # follow type (default)
```

When a card's `json_schema` is `None`, the API response includes `"follow_type": true`. This is the default state for all new cards.

The effective schema is further processed before use:

- `compose_schema_with_card_types(db, schema)` — resolves `$ref` / `$defs` entries by substituting in the `json_schema` of referenced card types. This allows schemas to embed the structure of other card types inline.
- `localize_schema_titles(schema)` — rewrites `title` fields within the schema for localization.

Both are imported from `app.services.schema_service` ([backend/app/api/endpoints/cards.py:9]()).

**Schema resolution diagram**

```mermaid
flowchart TD
    CT["CardType.json_schema"]
    CI["Card.json_schema\n(instance override)"]
    isNull{"Card.json_schema\nis None?"}
    ES["effective schema"]
    compose["compose_schema_with_card_types()"]
    localize["localize_schema_titles()"]
    FES["Final schema returned to client\n(effective_schema field)"]

    CI --> isNull
    isNull -->|"yes (follow_type=true)"| CT
    isNull -->|"no"| ES
    CT --> ES
    ES --> compose
    compose --> localize
    localize --> FES
```

Sources: [backend/app/api/endpoints/cards.py:326-348](), [backend/app/schemas/card.py:49-89]()

---

## Schema Data Fields

Both `CardType` and `Card` database models expose `json_schema` and `ai_params` as optional JSON columns. The Pydantic API schemas reflect this:

| Field | Location | Type | Meaning |
|---|---|---|---|
| `json_schema` | `CardTypeBase` | `Optional[Dict[str, Any]]` | Type-level schema definition |
| `json_schema` | `CardBase` | `Optional[Dict[str, Any]]` | Instance override; `None` = follow type |
| `ai_params` | `CardTypeBase` | `Optional[Dict[str, Any]]` | Type-level AI generation parameters |
| `ai_params` | `CardBase` | `Optional[Dict[str, Any]]` | Instance override for AI params |
| `follow_type` | API response only | `bool` | Computed: `True` when instance `json_schema` is `None` |
| `effective_schema` | Card schema endpoint | `Dict` | Resolved and composed schema for use |

Sources: [backend/app/schemas/card.py:8-89]()

---

## Backend API Endpoints

Schema management is handled by a dedicated set of endpoints, separate from the general card CRUD.

### Card Type Schema Endpoints

| Method | Route | Description |
|---|---|---|
| `GET` | `/card-types/{id}/schema` | Returns the raw `json_schema` for a card type. |
| `PUT` | `/card-types/{id}/schema` | Replaces the card type's `json_schema`. |

Both endpoints pass the schema through `localize_schema_titles` before returning it.

### Card Instance Schema Endpoints

| Method | Route | Description |
|---|---|---|
| `GET` | `/cards/{id}/schema` | Returns `json_schema` (raw instance), `effective_schema` (composed), and `follow_type` flag. |
| `PUT` | `/cards/{id}/schema` | Sets or clears the instance schema. Passing `null` restores `follow_type=true`. |
| `POST` | `/cards/{id}/schema/apply-to-type` | Copies the card's effective schema onto its card type, affecting all cards of that type. |

**Schema endpoint data flow**

```mermaid
sequenceDiagram
    participant FE as "Frontend (SchemaStudio.vue)"
    participant API as "cards.py router"
    participant SS as "schema_service"
    participant DB as "SQLite (Card / CardType)"

    FE->>API: "GET /cards/{id}/schema"
    API->>DB: "db.get(Card, card_id)"
    DB-->>API: "Card row"
    API->>SS: "compose_schema_with_card_types(db, effective)"
    SS-->>API: "composed schema"
    API-->>FE: "{json_schema, effective_schema, follow_type}"

    FE->>API: "PUT /cards/{id}/schema  {json_schema: null}"
    API->>DB: "card.json_schema = None; commit"
    API-->>FE: "{json_schema: null, follow_type: true, effective_schema: <type schema>}"

    FE->>API: "POST /cards/{id}/schema/apply-to-type"
    API->>DB: "card_type.json_schema = effective; commit"
    API-->>FE: "{json_schema: <type schema>}"
```

Sources: [backend/app/api/endpoints/cards.py:96-365]()

---

## Frontend: Dynamic Form Generation

The frontend never hard-codes form fields. Instead, `ModelDrivenForm.vue` walks the `properties` object of a JSON schema and routes each field to the appropriate Vue component.

**`ModelDrivenForm` component**

Located at [frontend/src/renderer/src/components/dynamic-form/ModelDrivenForm.vue](), it accepts:

| Prop | Type | Description |
|---|---|---|
| `schema` | `JSONSchema` | The resolved schema whose `properties` are rendered. |
| `modelValue` | `Record<string, any>` | The current card content object (v-model). |
| `displayNameMap` | `Record<string, string>` | Optional label overrides keyed by property name. |
| `readonlyFields` | `string[]` | Properties rendered as read-only. |
| `includeFields` / `excludeFields` | `string[]` | Whitelist or blacklist of property names to display. |
| `ownerId` | `number \| null` | Passed down for context-aware sub-fields. |

**Field type routing in `getFieldComponent()`**

```mermaid
flowchart TD
    schema["propSchema (JSONSchema)"]
    resolve["resolveActualSchema()\n(resolves anyOf / $ref)"]
    enum{"has .enum?"}
    tuple{"type=array +\nprefixItems or anyOf?"}
    typeSwitch{"schema.type"}

    schema --> resolve
    resolve --> enum
    enum -->|"yes"| EnumField["EnumField.vue"]
    enum -->|"no"| tuple
    tuple -->|"yes"| TupleField["TupleField.vue"]
    tuple -->|"no"| typeSwitch
    typeSwitch -->|"string"| StringField["StringField.vue"]
    typeSwitch -->|"number / integer"| NumberField["NumberField.vue"]
    typeSwitch -->|"boolean"| BooleanField["BooleanField.vue"]
    typeSwitch -->|"object"| ObjectField["ObjectField.vue"]
    typeSwitch -->|"array"| ArrayField["ArrayField.vue"]
    typeSwitch -->|"unknown"| FallbackField["FallbackField.vue"]
```

Sources: [frontend/src/renderer/src/components/dynamic-form/ModelDrivenForm.vue:76-105]()

### Array and Tuple Fields

`ArrayField.vue` handles arrays recursively. For each item it determines whether the item schema is a primitive, a tuple, or a complex object, then renders `StringField`/`NumberField`/`BooleanField`, `TupleField`, or a nested `ModelDrivenForm` respectively ([frontend/src/renderer/src/components/dynamic-form/fields/ArrayField.vue:97-134]()).

`TupleField.vue` renders fixed-position arrays using `prefixItems` or `anyOf` entries from the schema. Each position maps independently to a primitive field component ([frontend/src/renderer/src/components/dynamic-form/fields/TupleField.vue:38-59]()).

`NumberField.vue` reads `schema.type === 'integer'` to decide whether to enforce integer step and zero decimal precision ([frontend/src/renderer/src/components/dynamic-form/fields/NumberField.vue:30-46]()).

### Schema Loading at Startup

`schemaService.loadSchemas()` is called once in `App.vue`'s `onMounted` hook ([frontend/src/renderer/src/App.vue:69]()). This populates a client-side schema cache that field components query via `schemaService` when resolving `$ref` references locally.

---

## Schema Studio

`SchemaStudio.vue` ([frontend/src/renderer/src/components/shared/SchemaStudio.vue]()) is a dialog-based editor providing a visual interface for building and previewing schemas. It operates in two modes:

| Mode | `targetId` | Schema Source | Save Actions |
|---|---|---|---|
| `'type'` | Card type ID | `getCardTypeSchema()` | Save to type (`updateCardTypeSchema`) |
| `'card'` | Card instance ID | `getCardSchema()` (uses `effective_schema`) | Save for card only, Apply to type, or Restore follow-type |

**Internal structure of SchemaStudio**

```mermaid
flowchart LR
    subgraph "SchemaStudio.vue"
        OPB["OutputModelBuilder.vue\n(builderFields ref)"]
        BSU["builderToSchema()\n(outputModelSchemaUtils)"]
        BSU2["schemaToBuilder()\n(outputModelSchemaUtils)"]
        SO["schemaObject computed"]
        MDF["ModelDrivenForm.vue\n(live preview)"]
        TXT["Schema JSON textarea\n(read-only)"]
        ORIG["originalSchema ref\n(preserves dynamic_info etc.)"]
    end

    OPB -->|"builderFields"| BSU
    BSU --> SO
    ORIG -->|"merge complex fields"| SO
    SO --> MDF
    SO --> TXT

    getCardTypeSchema["getCardTypeSchema()"] -->|"load"| BSU2
    getCardSchema["getCardSchema()"] -->|"load"| BSU2
    BSU2 --> OPB
    BSU2 --> ORIG
```

**Save actions and their API calls**

| Button | Mode | API call | Effect |
|---|---|---|---|
| Save to type | `type` | `updateCardTypeSchema(targetId, schema)` | Persists to `CardType.json_schema` |
| Save for card only | `card` | `updateCardSchema(targetId, schema)` | Sets `Card.json_schema` |
| Apply to type | `card` | `applyCardSchemaToType(targetId)` | Backend copies card's effective schema to its type |
| Restore follow type | `card` | `updateCardSchema(targetId, null)` | Clears `Card.json_schema` → `follow_type=true` |

The `originalSchema` ref is kept to protect fields with complex nested structures (currently `dynamic_info`) from being flattened when the builder round-trips them. When `schemaObject` is computed, any field present in `originalSchema.properties` that also exists in the builder output is replaced with the original definition before saving ([frontend/src/renderer/src/components/shared/SchemaStudio.vue:77-86]()).

`Ctrl+S` / `Cmd+S` triggers save via a `keydown` listener registered in the dialog ([frontend/src/renderer/src/components/shared/SchemaStudio.vue:173-179]()).

Sources: [frontend/src/renderer/src/components/shared/SchemaStudio.vue:1-187]()

---

## Schema in the AI Pipeline

When a card AI generation request is made, the backend fetches the card's effective schema and constructs a Pydantic model from it. The LLM is instructed to emit output conforming to that model. This ensures AI-generated content always matches the field structure expected by `ModelDrivenForm`.

The instruction-stream generation path (see [Instruction Stream Generation](#4.3)) relies on the schema to validate each atomic JSON instruction the model emits before it is applied to the card content. Invalid instructions trigger an auto-correction loop guided by the schema.

Field-level `$defs` references—embedded by `SchemaStudio` when a relation field targets another card type—are resolved by `compose_schema_with_card_types` before the schema is handed to the AI layer, so the model receives a fully inlined schema with no unresolved references.

Sources: [backend/app/api/endpoints/cards.py:9](), [backend/app/api/endpoints/cards.py:326-334]()

---

# Page: Context Injection

# Context Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- frontend/package.json
- frontend/src/renderer/src/components/panels/ContextPanel.vue
- frontend/src/renderer/src/components/setting/PromptWorkshop.vue

</details>



This page documents the two injection mechanisms NovelForge uses to enrich AI generation prompts with project data: the **@DSL** for referencing cards in context templates, and the **@KB** syntax for referencing knowledge base entries in prompt templates.

> For the chapter-specific context system that assembles knowledge-graph facts and participant relations at writing time, see [Context Assembly](#5.2). For how prompt templates are stored and the Prompt Workshop UI, see [Prompt Workshop and Settings](#6.6). For how the generation endpoint consumes resolved context, see [Content Generation Endpoints](#4.2).

---

## Overview

| Mechanism | Syntax prefix | Authored in | Resolved at |
|-----------|--------------|-------------|-------------|
| Card reference DSL | `@` | Per-card / per-card-type context template (`ContextDrawer`) | Backend, generation time |
| Knowledge base injection | `@KB{...}` | Prompt template body (`PromptWorkshop`) | Backend, generation time |

Both mechanisms are **inert strings** stored in template fields. The backend parses and replaces them when a generation request arrives, before the final prompt is sent to the LLM.

---

## @DSL — Card Reference Syntax

The @DSL is written in the **context template** field of a card's AI parameters. It lets the template author pull in any card from the project by title, type, or structural position.

### Reference Types

| Syntax | Resolves to |
|--------|------------|
| `@self` | The card currently being generated |
| `@parent` | The direct parent card of `@self` |
| `@<Title>` | The card whose `title` matches exactly |
| `@type:<TypeName>` | All cards whose card type name is `<TypeName>` |

### Field Selection

Append a dot-path to select a single field from the card's `content` JSON object instead of the whole card:

```
@<expr>.content.<field_name>
```

| Example | Returns |
|---------|---------|
| `@核心蓝图` | Full content object of the card titled "核心蓝图" |
| `@核心蓝图.content.synopsis` | Only the `synopsis` field |
| `@self.content.chapter_title` | The `chapter_title` of the card being generated |

---

## Filters

Filters are appended in square brackets to narrow the resolved card set or select by relative position.

### Filter Reference Table

| Filter | Description |
|--------|-------------|
| `[previous]` | The immediately preceding sibling (same parent, DFS order) |
| `[previous:global:n]` | The `n` most recent cards of the same type in global preorder (full tree DFS) |
| `[sibling]` | All sibling cards sharing the same parent |
| `[index=<expr>]` | Card at position `<expr>`; expression may reference `$self` |
| `[filter:<condition>]` | Cards satisfying the condition expression |

### Index Expressions

The `index` filter evaluates arithmetic expressions against `$self` fields:

```
@type:分卷大纲[index=$self.content.volume_number - 1]
```

This selects the 分卷大纲 card at the position one before the current card's `volume_number`.

### Condition Filters

The `filter` predicate supports comparisons and membership tests:

| Operator | Example |
|----------|---------|
| `>`, `<`, `>=`, `<=`, `==` | `[filter:content.level > 5]` |
| `in` | `[filter:content.name in $self.content.entity_list]` |

**Full examples:**

| Expression | Meaning |
|-----------|---------|
| `@type:角色[filter:content.level > 5]` | All 角色 cards where `level > 5` |
| `@type:章节正文[filter:content.name in $self.content.entity_list]` | 章节正文 cards whose name appears in the current card's `entity_list` |
| `@type:章节正文[previous:global:3]` | The 3 most recently written chapters before the current one (preorder) |

---

## Expression Anatomy

**Diagram: Anatomy of a @DSL expression mapped to its semantic components**

```mermaid
flowchart LR
    EXPR["@type:章节正文[previous:global:3].content.chapter_text"]

    EXPR --> REF["Reference token\n@type:章节正文"]
    EXPR --> FILT["Filter token\n[previous:global:3]"]
    EXPR --> FIELD["Field path\n.content.chapter_text"]

    REF --> R1["Scope: all cards\nof type 章节正文"]
    FILT --> F1["Narrow: 3 most recent\nin tree preorder before @self"]
    FIELD --> FLD1["Project: only the\nchapter_text field value"]
```

Sources: [README.md:536-549]()

---

## Resolution Flow

At generation time the backend receives the context template string, finds all `@`-expressions, queries the database for matching cards, and substitutes each expression with the resolved text before sending the assembled prompt to the LLM.

**Diagram: @DSL resolution pipeline — from ContextDrawer template to LLM prompt**

```mermaid
sequenceDiagram
    participant CD as "ContextDrawer\n(GenericCardEditor.vue)"
    participant GEN as "POST /ai/generate\nor /ai/generate/stream"
    participant DSLR as "DSL Resolver\n(backend service)"
    participant DB as "Card table\n(SQLite, SQLModel)"
    participant LLM as "LLM Provider\n(ChatModel factory)"

    CD->>GEN: "context_template string\n(contains @-expressions)"
    GEN->>DSLR: "parse all @ tokens"
    DSLR->>DB: "query by title / card_type / parent_id / order"
    DB-->>DSLR: "Card records (content JSON)"
    DSLR-->>GEN: "resolved text blocks\nsubstituted for each token"
    GEN->>LLM: "system prompt + resolved context + JSON schema"
    LLM-->>GEN: "completion / instruction stream"
```

Sources: [README.md:532-549]()

---

## Knowledge Base Injection — @KB Syntax

The `@KB` syntax is used **inside prompt templates** managed in the Prompt Workshop. It embeds a live knowledge base entry at generation time, keeping the prompt template stable while the knowledge base content can be updated independently.

### Syntax

```
@KB{ name=<知识库名称> }
@KB{ id=<integer_id> }
```

Both forms are supported. The `name` form is human-readable and matches the `name` field of a `Knowledge` record. The `id` form is stable across renames.

### Authoring in PromptWorkshop

The `PromptWorkshop` component ([frontend/src/renderer/src/components/setting/PromptWorkshop.vue:49-62]()) provides a structured editing mode with a **Knowledge** section. Selecting entries from the dropdown populates `selectedKnowledgeIds` and `knowledgeMode`. The `composeTemplate()` function ([frontend/src/renderer/src/components/setting/PromptWorkshop.vue:127-152]()) produces the `@KB{...}` tokens and writes them into the `Prompt.template` field.

The generated output looks like:

```
- knowledge:
    - @KB{ name=文风约束 }
    - @KB{ name=世界设定基础 }
```

### @KB Resolution Flow

**Diagram: @KB injection — PromptWorkshop.vue through to LLM**

```mermaid
flowchart TD
    PW["PromptWorkshop.vue\nstructured edit mode"]
    PW -->|"composeTemplate()\nwrites @KB tokens"| PT["Prompt.template field\n(Prompt record, SQLite)"]

    PT -->|"loaded by prompt_name"| GEN["POST /ai/generate\n(backend endpoint)"]

    GEN -->|"scan for @KB tokens"| KBR["Knowledge record lookup\nby .name or .id"]
    KBR -->|"substitute token\nwith Knowledge.content"| RP["Resolved system prompt"]
    RP --> LLM["LLM Provider"]
```

Sources: [frontend/src/renderer/src/components/setting/PromptWorkshop.vue:138-149](), [frontend/src/renderer/src/components/setting/PromptWorkshop.vue:56-57]()

---

## Where Context Templates Are Authored

| Location | UI component | Scope | Supports |
|----------|-------------|-------|----------|
| Card-level AI params | `ContextDrawer` (inside `GenericCardEditor`) | Single card instance | Full @DSL |
| Card-type AI params | Card Type settings panel | All cards of that type (default) | Full @DSL |
| Prompt template body | `PromptWorkshop` | System prompt sent with generation | `@KB{...}` only |

Instance-level context templates override the card-type default. Both levels are resolved by the same backend DSL resolver. For details on how AI params are edited, see [Card Editor and Dynamic Forms](#6.5).

---

## Complete Syntax Reference

| Expression | Example | Notes |
|-----------|---------|-------|
| `@self` | `@self` | Current generation target |
| `@parent` | `@parent` | Parent card |
| `@<Title>` | `@核心蓝图` | Exact title match, single card |
| `@type:<TypeName>` | `@type:角色卡` | All cards of that type |
| `@<expr>[previous]` | `@type:章节大纲[previous]` | Immediately preceding sibling |
| `@<expr>[previous:global:n]` | `@type:章节正文[previous:global:3]` | n most recent in preorder |
| `@<expr>[sibling]` | `@type:阶段大纲[sibling]` | All cards sharing the same parent |
| `@<expr>[index=<expr>]` | `@type:分卷大纲[index=$self.content.volume_number - 1]` | Positional, `$self` available |
| `@<expr>[filter:<cond>]` | `@type:角色[filter:content.level > 5]` | Conditional, operators `>` `<` `==` `in` |
| `@<expr>.content.<field>` | `@核心蓝图.content.synopsis` | Field-level selection |
| `@KB{ name=<name> }` | `@KB{ name=文风约束 }` | Prompt Workshop — by `Knowledge.name` |
| `@KB{ id=<id> }` | `@KB{ id=3 }` | Prompt Workshop — by `Knowledge.id` |

Sources: [README.md:532-549](), [frontend/src/renderer/src/components/setting/PromptWorkshop.vue:138-149]()

---

# Page: Backend

# Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/router.py
- backend/app/bootstrap/card_types.py
- backend/app/core/__init__.py
- backend/app/core/config.py
- backend/app/core/startup.py
- backend/app/db/models.py
- backend/app/schemas/wizard.py
- backend/app/services/kg_provider.py
- backend/main.py

</details>



This page covers the FastAPI backend application for NovelForge: its entry point, startup lifecycle, middleware stack, configuration system, and the top-level API router structure. For details on individual endpoint groups, see:
- Data models: [Data Models](#3.1)
- Cards and card-type endpoints: [Cards API](#3.2)
- Project endpoints: [Projects API](#3.3)
- Relation graph endpoints: [Relation Graph API](#3.4)
- AI generation endpoints: [AI System](#4)
- Workflow system: [Workflow System](#7)

---

## Entry Point

The backend starts from [backend/main.py]() and is run via `uvicorn`:

```
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

`main.py` is responsible for:
1. Loading environment variables from `.env` files before any imports.
2. Creating the `FastAPI` application instance.
3. Registering middleware.
4. Mounting the API router under the configured prefix.

The `.env` lookup order is: the executable's directory (if frozen/packaged), the `backend/` source directory, then the working directory. See [backend/main.py:4-19]().

---

## Startup Lifecycle

The application uses FastAPI's `lifespan` context manager ([backend/main.py:32-49]()) to coordinate startup and shutdown. The `startup()` function in `app.core.startup` drives five sequential phases:

**Startup sequence — `startup()` in [backend/app/core/startup.py:97-123]()**

```mermaid
flowchart TD
    A["uvicorn starts main:app"] --> B["lifespan() entered"]
    B --> C["startup()"]
    C --> D["init_database()\nSQLModel.metadata.create_all(engine)"]
    D --> E["init_application_data()\ndiscover_and_run_initializers(session)"]
    E --> F["register_event_handlers()\ndiscover_event_handlers()"]
    F --> G["register_workflow_nodes()\ndiscover_workflow_nodes()"]
    G --> H["cleanup_zombie_runs()\nmark running→failed"]
    H --> I["cleanup_expired_runs(session)\nin lifespan body"]
    I --> J["yield — app serves requests"]
    J --> K["shutdown()"]
```

Sources: [backend/main.py:32-49](), [backend/app/core/startup.py:97-134]()

### Phase Details

| Phase | Function | Effect |
|---|---|---|
| 1 | `init_database()` | Calls `SQLModel.metadata.create_all(engine)` to create any missing tables |
| 2 | `init_application_data()` | Runs all `@initializer`-decorated functions (e.g., `create_default_card_types`) in `order` sequence |
| 3 | `register_event_handlers()` | Imports `app.services` and calls `discover_event_handlers()` to register `@on_event` handlers |
| 4 | `register_workflow_nodes()` | Calls `discover_workflow_nodes()` to register `@register_node`-decorated workflow node classes |
| 5 | `cleanup_zombie_runs()` | Queries `WorkflowRun` records with `status="running"` and flips them to `"failed"` |
| 6 | `cleanup_expired_runs()` | Called in the `lifespan` body; purges runs that exceed their retention policy |

Sources: [backend/app/core/startup.py:15-95](), [backend/main.py:37-46]()

---

## Bootstrap Initializers

Application data is seeded by functions decorated with `@initializer(name=..., order=...)` from `app.bootstrap.registry`. They are discovered and executed in ascending `order` during `init_application_data()`.

The most significant built-in initializer is `create_default_card_types` (order 20) in [backend/app/bootstrap/card_types.py:138-372](), which:
- Creates all built-in `CardType` records (e.g., `章节正文`, `角色卡`, `世界观设定`).
- Derives `json_schema` from Pydantic response models via `model_json_schema()`.
- Sets default `ai_params` (prompt name, temperature, token limits).
- Applies Chinese-language title localization to schema field metadata.

---

## Configuration System

All runtime settings are grouped into typed `pydantic_settings.BaseSettings` subclasses, assembled into a single `Settings` object.

**Configuration class hierarchy — [backend/app/core/config.py]()**

```mermaid
classDiagram
    class Settings {
        +database: DatabaseSettings
        +kg: KnowledgeGraphSettings
        +neo4j: Neo4jSettings
        +ai: AISettings
        +bootstrap: BootstrapSettings
        +workflow: WorkflowSettings
        +app: AppSettings
    }
    class DatabaseSettings {
        +db_path: Optional[str]
        +echo: bool
        +get_database_url() str
    }
    class KnowledgeGraphSettings {
        +provider: str
    }
    class Neo4jSettings {
        +uri: str
        +user: str
        +password: str
        +get_uri() str
        +get_user() str
        +get_password() str
    }
    class AISettings {
        +max_tool_call_retries: int
    }
    class BootstrapSettings {
        +overwrite: bool
        +should_overwrite: bool
    }
    class WorkflowSettings {
        +retention_persistent_days: int
    }
    class AppSettings {
        +app_name: str
        +app_version: str
        +debug: bool
        +api_prefix: str
        +cors_origins: str
        +get_cors_origins_list() list
    }
    Settings --> DatabaseSettings
    Settings --> KnowledgeGraphSettings
    Settings --> Neo4jSettings
    Settings --> AISettings
    Settings --> BootstrapSettings
    Settings --> WorkflowSettings
    Settings --> AppSettings
```

The global singleton `settings = Settings()` is imported throughout the codebase from `app.core.config` (re-exported by `app.core`).

Key environment variables:

| Env Var | Settings Field | Default | Purpose |
|---|---|---|---|
| `NOVELFORGE_DB_PATH` | `database.db_path` | Auto-resolved | Override SQLite file path |
| `DB_ECHO` | `database.echo` | `False` | Log SQL statements |
| `KNOWLEDGE_GRAPH_PROVIDER` | `kg.provider` | `"sqlmodel"` | `"sqlmodel"` or `"neo4j"` |
| `NEO4J_URI` | `neo4j.uri` | `neo4j://127.0.0.1:7687` | Neo4j connection URI |
| `BOOTSTRAP_OVERWRITE` | `bootstrap.overwrite` | `True` | Re-seed built-in data on startup |
| `API_PREFIX` | `app.api_prefix` | `"/api"` | URL prefix for all API routes |
| `CORS_ORIGINS` | `app.cors_origins` | `"*"` | Comma-separated allowed origins |
| `MAX_TOOL_CALL_RETRIES` | `ai.max_tool_call_retries` | `3` | LLM tool-call retry limit |
| `WORKFLOW_RETENTION_PERSISTENT_DAYS` | `workflow.retention_persistent_days` | `30` | Days to keep persistent workflow runs |

Sources: [backend/app/core/config.py:14-212]()

---

## Middleware Stack

Two middleware layers are registered in [backend/main.py:62-73](), applied in reverse registration order (innermost first at request time):

```mermaid
flowchart LR
    Client --> CORS["CORSMiddleware\nallow_origins from settings\nexpose_headers: X-Workflows-Started"]
    CORS --> WH["WorkflowHeaderMiddleware\napp.core.middleware.workflow\nInjects X-Workflows-Started header"]
    WH --> Router["api_router\nprefix: /api"]
```

1. **`WorkflowHeaderMiddleware`** — Injects the `X-Workflows-Started` response header listing workflow run IDs triggered during a request. Registered before `CORSMiddleware` so that the header is visible to CORS processing.
2. **`CORSMiddleware`** — Standard FastAPI/Starlette middleware; origins derived from `settings.app.get_cors_origins_list()`. Exposes `X-Workflows-Started` to browser clients.

Sources: [backend/main.py:61-76]()

---

## API Router

All routes are mounted on a single `api_router` (`APIRouter`) in [backend/app/api/router.py]() and included in the app at `settings.app.api_prefix` (default `/api`).

**Sub-router registration — [backend/app/api/router.py]()**

```mermaid
flowchart TD
    App["FastAPI app\nprefix: /api"] --> R["api_router\nAPIRouter"]
    R --> P["projects.router\n/api/projects\ntag: projects"]
    R --> L["llm_configs.router\n/api/llm-configs\ntag: llm-configs"]
    R --> AI["ai.router\n/api/ai\ntag: ai"]
    R --> AS["assistant_ep.router\n/api/ai\ntag: assistant"]
    R --> WA["workflow_agent_ep.router\n(no prefix)\ntag: workflow-agent"]
    R --> PR["prompts.router\n/api/prompts\ntag: prompts"]
    R --> CA["cards.router\n/api (no prefix)\ntag: cards"]
    R --> CO["context_ep.router\n/api/context\ntag: context"]
    R --> ME["memory_ep.router\n/api/memory\ntag: memory"]
    R --> RG["relation_graph_ep.router\n/api/relation-graph\ntag: relation-graph"]
    R --> FO["foreshadow_ep.router\n/api/foreshadow\ntag: foreshadow"]
    R --> KN["knowledge_ep.router\n/api/knowledge\ntag: knowledge"]
    R --> WF["workflows_ep.router\n(no prefix)\ntag: workflows"]
```

Sources: [backend/app/api/router.py:1-29]()

### Sub-router Summary

| Router module | URL prefix | Tag | Primary responsibility |
|---|---|---|---|
| `endpoints.projects` | `/api/projects` | `projects` | Project CRUD and template selection |
| `endpoints.llm_configs` | `/api/llm-configs` | `llm-configs` | LLM provider configuration |
| `endpoints.ai` | `/api/ai` | `ai` | Content generation, streaming |
| `endpoints.assistant` | `/api/ai` | `assistant` | Inspiration assistant chat |
| `endpoints.workflow_agent` | `/api` (none) | `workflow-agent` | Workflow code generation from NL |
| `endpoints.prompts` | `/api/prompts` | `prompts` | Prompt template CRUD |
| `endpoints.cards` | `/api` (none) | `cards` | Card and card-type CRUD |
| `endpoints.context` | `/api/context` | `context` | Context assembly for AI |
| `endpoints.memory` | `/api/memory` | `memory` | Memory / dynamic info endpoints |
| `endpoints.relation_graph` | `/api/relation-graph` | `relation-graph` | Knowledge graph upsert/query |
| `endpoints.foreshadow` | `/api/foreshadow` | `foreshadow` | Foreshadow item management |
| `endpoints.knowledge` | `/api/knowledge` | `knowledge` | Knowledge base CRUD |
| `endpoints.workflows` | `/api` (none) | `workflows` | Workflow and run management |

The interactive OpenAPI docs are available at `/docs` and `/redoc` when the server is running.

---

## Database

The backend uses **SQLite** (default) via **SQLModel** (a SQLAlchemy + Pydantic integration). The database file is placed next to the executable when packaged, or in `backend/novelforge.db` during development. The path can be overridden with `NOVELFORGE_DB_PATH`.

The `KNOWLEDGE_GRAPH_PROVIDER` setting selects between two `KnowledgeGraphProvider` implementations:

| Value | Class | Storage |
|---|---|---|
| `"sqlmodel"` (default) | `SQLModelKGProvider` | `KGRelation` table in the SQLite database |
| `"neo4j"` | `Neo4jKGProvider` | External Neo4j instance via `NEO4J_URI` |

Both implementations satisfy the `KnowledgeGraphProvider` `Protocol` defined in [backend/app/services/kg_provider.py:171-223]().

For the full list of database models (`Project`, `Card`, `CardType`, `Workflow`, `WorkflowRun`, `NodeExecutionState`, `KGRelation`, etc.), see [Data Models](#3.1).

Sources: [backend/app/core/config.py:14-52](), [backend/app/services/kg_provider.py:171-237](), [backend/app/db/models.py:1-323]()

---

# Page: Data Models

# Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/.env.example
- backend/app/api/router.py
- backend/app/core/config.py
- backend/app/db/models.py
- backend/app/schemas/relation_extract.py
- backend/app/schemas/wizard.py
- backend/app/services/kg_provider.py

</details>



This page documents all SQLModel database table definitions used by the NovelForge backend. All models are defined in [backend/app/db/models.py:1-323](). The database is SQLite by default; see [backend/app/core/config.py:14-52]() for path resolution.

This page covers the structure of the persisted data. For the API endpoints that read and write these tables, see the Cards API ([3.2](#3.2)), Projects API ([3.3](#3.3)), Relation Graph API ([3.4](#3.4)), AI System ([4](#4)), and Workflow System ([7](#7)).

---

## Entity Relationship Overview

**Entity relationships across all tables**

```mermaid
erDiagram
    Project ||--o{ Card : "cards"
    CardType ||--o{ Card : "cards"
    Card ||--o{ Card : "parent/children"
    Workflow ||--o{ WorkflowRun : "runs"
    WorkflowRun ||--o{ NodeExecutionState : "node_states"
    Project ||--o{ ForeshadowItem : "project_id"
    Project ||--o{ KGRelation : "project_id"

    Project {
        int id PK
        str name
        str description
    }
    CardType {
        int id PK
        str name
        str model_name
        json json_schema
        json ai_params
        bool is_singleton
        bool built_in
    }
    Card {
        int id PK
        str title
        json content
        int parent_id FK
        int project_id FK
        int card_type_id FK
        int display_order
        bool ai_modified
        bool needs_confirmation
        str last_modified_by
    }
    Workflow {
        int id PK
        str name
        str definition_code
        bool is_built_in
        bool is_active
        json triggers_cache
    }
    WorkflowRun {
        int id PK
        int workflow_id FK
        str status
        json scope_json
        json state_json
    }
    NodeExecutionState {
        int id PK
        int run_id FK
        str node_id
        str status
        json outputs_json
        json checkpoint_json
    }
    ForeshadowItem {
        int id PK
        int project_id FK
        int chapter_id
        str title
        str type
        str status
    }
    KGRelation {
        int id PK
        int project_id FK
        str source
        str target
        str kind_en
        str kind_cn
        str fact
        json stance
    }
    LLMConfig {
        int id PK
        str provider
        str model_name
        int token_limit
        int call_limit
        int used_tokens_input
        int used_tokens_output
    }
    Prompt {
        int id PK
        str name
        str template
        int version
        bool built_in
    }
    Knowledge {
        int id PK
        str name
        str content
        bool built_in
    }
```

Sources: [backend/app/db/models.py:1-323]()

---

## Model Inventory

The following table lists every model class, its database table name (inferred by SQLModel), and its primary role in the system.

| Class | Table | Role |
|---|---|---|
| `Project` | `project` | Top-level container grouping cards and workflows |
| `CardType` | `cardtype` | Template defining schema, AI params, and UI behavior for cards |
| `Card` | `card` | Individual data node within a project, typed by `CardType` |
| `LLMConfig` | `llmconfig` | Configured LLM provider instance with quota tracking |
| `Prompt` | `prompt` | Named prompt template, optionally built-in |
| `Workflow` | `workflow` | Code-based workflow definition with trigger cache |
| `WorkflowRun` | `workflowrun` | Single execution instance of a workflow |
| `NodeExecutionState` | `nodeexecutionstate` | Per-node execution record within a run |
| `ForeshadowItem` | `foreshadowitem` | Tracked foreshadowing element within a project |
| `Knowledge` | `knowledge` | Named knowledge base entry for context injection |
| `KGRelation` | `kgrelation` | Directed relation edge in the knowledge graph |

Sources: [backend/app/db/models.py:9-323]()

---

## `Project`

[backend/app/db/models.py:9-15]()

The root container. Every `Card` belongs to exactly one `Project`. A special project named `__free__` is used for unstructured idea cards (see [2.2](#2.2)).

| Field | Type | Notes |
|---|---|---|
| `id` | `int` | Primary key, auto-assigned |
| `name` | `str` | Unique, indexed |
| `description` | `str \| None` | Optional freetext |

**Relationships**
- `cards` → `List[Card]` (cascade delete-orphan)

---

## `CardType`

[backend/app/db/models.py:68-86]()

Defines the structure and default behavior for a category of cards. Two layers of configuration exist: type-level defaults and per-card instance overrides (see [2.1](#2.1) and [2.3](#2.3)).

| Field | Type | Notes |
|---|---|---|
| `id` | `int` | Primary key |
| `name` | `str` | Indexed display name |
| `model_name` | `str \| None` | Legacy alias for the type (e.g., `CharacterCard`) |
| `description` | `str \| None` | Human-readable description |
| `json_schema` | `dict \| None` | JSON Schema constraining card content; stored as JSON |
| `ai_params` | `dict \| None` | Default AI generation parameters (model ID, prompt, sampling); stored as JSON |
| `editor_component` | `str \| None` | Frontend component override, e.g., `'NovelEditor'` |
| `is_ai_enabled` | `bool` | Whether AI generation is available for this type |
| `is_singleton` | `bool` | If `True`, only one card of this type may exist per project |
| `built_in` | `bool` | Marks system-provided types that ship with the application |
| `default_ai_context_template` | `str \| None` | Type-level default context injection template |
| `ui_layout` | `dict \| None` | Optional UI layout hint for `SectionedForm`; stored as JSON |

**Relationships**
- `cards` → `List[Card]`

---

## `Card`

[backend/app/db/models.py:89-131]()

The primary data entity. Cards form a tree via `parent_id` / `children` and are ordered within a parent via `display_order`. Schema and AI parameters can be inherited from `CardType` or overridden at the instance level.

| Field | Type | Notes |
|---|---|---|
| `id` | `int` | Primary key |
| `title` | `str` | Display name |
| `model_name` | `str \| None` | Instance-level model name; falls back to `card_type.model_name` |
| `content` | `Any` | The card's data payload; stored as JSON |
| `created_at` | `datetime` | Set on creation |
| `json_schema` | `dict \| None` | Instance-level schema override; `None` means inherit from `CardType` |
| `ai_params` | `dict \| None` | Instance-level AI param override; `None` means inherit from `CardType` |
| `parent_id` | `int \| None` | Foreign key to `card.id` for self-referential hierarchy |
| `project_id` | `int` | Foreign key to `project.id` |
| `card_type_id` | `int` | Foreign key to `cardtype.id` |
| `display_order` | `int` | Ordering position among siblings; default `0` |
| `ai_context_template` | `str \| None` | Per-card context injection template; overrides type default |
| `ai_modified` | `bool` | `True` when the card has been modified by the AI |
| `needs_confirmation` | `bool` | `True` when the AI modification requires user acknowledgment |
| `last_modified_by` | `str \| None` | `'user'`, `'ai'`, or `None` |

**Relationships**
- `parent` → `Card` (optional, self-referential)
- `children` → `List[Card]` (cascade delete-orphan)
- `project` → `Project`
- `card_type` → `CardType`

### AI Modification State Machine

The three fields `ai_modified`, `needs_confirmation`, and `last_modified_by` together form a simple state machine tracking how a card was last changed.

**Card AI modification states**

```mermaid
stateDiagram-v2
    [*] --> "Clean": "card created"
    "Clean" --> "AI_Modified": "ai writes content\n(ai_modified=true, last_modified_by='ai')"
    "AI_Modified" --> "Needs_Confirmation": "workflow triggers confirmation\n(needs_confirmation=true)"
    "Needs_Confirmation" --> "Clean": "user confirms\n(needs_confirmation=false)"
    "AI_Modified" --> "Clean": "user edits\n(last_modified_by='user')"
    "Clean" --> "Clean": "user edits\n(ai_modified=false)"
```

Sources: [backend/app/db/models.py:128-131]()

---

## `LLMConfig`

[backend/app/db/models.py:18-55]()

Stores a configured LLM provider. Quota fields use `-1` to mean unlimited. Usage counters are incremented on each call. For UI management, see [4.1](#4.1).

| Field | Type | Default | Notes |
|---|---|---|---|
| `id` | `int` | — | Primary key |
| `provider` | `str` | — | Provider identifier, indexed |
| `display_name` | `str \| None` | — | Optional friendly name |
| `model_name` | `str` | — | Model identifier string |
| `api_base` | `str \| None` | — | Base URL override |
| `api_key` | `str` | — | API key |
| `base_url` | `str \| None` | — | Alternate base URL field |
| `token_limit` | `int` | `-1` | Max total tokens; `-1` = unlimited |
| `call_limit` | `int` | `-1` | Max total calls; `-1` = unlimited |
| `used_tokens_input` | `int` | `0` | Cumulative input token count |
| `used_tokens_output` | `int` | `0` | Cumulative output token count |
| `used_calls` | `int` | `0` | Cumulative call count |
| `rpm_limit` | `int` | `-1` | Rate limit placeholder (not enforced) |
| `tpm_limit` | `int` | `-1` | Rate limit placeholder (not enforced) |

---

## `Prompt`

[backend/app/db/models.py:58-65]()

Stores named prompt templates used throughout the AI system. Built-in prompts ship with the application and may be updated on startup (controlled by `BOOTSTRAP_OVERWRITE`). For the Prompt Workshop UI, see [6.6](#6.6).

| Field | Type | Notes |
|---|---|---|
| `id` | `int` | Primary key |
| `name` | `str` | Unique, indexed |
| `description` | `str \| None` | Optional |
| `template` | `str` | The prompt template text |
| `version` | `int` | Version counter; default `1` |
| `built_in` | `bool` | `True` for system-provided prompts |

---

## `Workflow` and `WorkflowRun`

[backend/app/db/models.py:156-236]()

Full workflow system documentation is in [7](#7). This section covers only the field definitions.

### `Workflow`

| Field | Type | Notes |
|---|---|---|
| `id` | `int` | Primary key |
| `name` | `str` | Indexed |
| `description` | `str \| None` | — |
| `dsl_version` | `int` | Always `2` (code-based DSL) |
| `is_built_in` | `bool` | System-provided workflow |
| `is_active` | `bool` | Whether the workflow participates in event dispatch |
| `definition_code` | `str` | The workflow Python code |
| `is_template` | `bool` | Marks project initialization templates |
| `template_category` | `str \| None` | Template grouping label |
| `keep_run_history` | `bool` | `True` = persist runs long-term; `False` = auto-clean after frontend reads |
| `triggers_cache` | `List[dict] \| None` | Extracted trigger metadata (see below); stored as JSON |
| `created_at` | `datetime` | — |
| `updated_at` | `datetime` | — |

The `triggers_cache` field is a JSON array of objects with keys `trigger_on`, `card_type_name`, and `filter_json`. It is populated automatically from the workflow code at startup to avoid repeated parsing.

### `WorkflowRun`

| Field | Type | Notes |
|---|---|---|
| `id` | `int` | Primary key |
| `workflow_id` | `int` | FK → `workflow.id` |
| `definition_version` | `int` | Snapshot of DSL version at run time |
| `status` | `str` | `queued \| running \| succeeded \| failed \| cancelled \| paused \| timeout` |
| `scope_json` | `dict \| None` | Context variables passed into the run |
| `params_json` | `dict \| None` | Additional parameters |
| `idempotency_key` | `str \| None` | Indexed; prevents duplicate runs |
| `state_json` | `dict \| None` | Runtime variable and node output state |
| `error_json` | `dict \| None` | Error details on failure |
| `max_execution_time` | `int \| None` | Timeout in seconds; `None` = unlimited |
| `created_at` | `datetime` | — |
| `started_at` | `datetime \| None` | — |
| `finished_at` | `datetime \| None` | — |
| `summary_json` | `dict \| None` | Final run summary |

**Relationships**
- `workflow` → `Workflow`
- `node_states` → `List[NodeExecutionState]` (cascade delete-orphan)

### `NodeExecutionState`

[backend/app/db/models.py:239-301]()

Tracks per-node execution within a run. Has a unique constraint on `(run_id, node_id)`.

| Field | Type | Notes |
|---|---|---|
| `id` | `int` | Primary key |
| `run_id` | `int` | FK → `workflowrun.id` |
| `node_id` | `str` | Node identifier from the DSL |
| `node_type` | `str` | Node type label |
| `status` | `str` | `idle \| pending \| running \| success \| error \| skipped` |
| `start_time` | `datetime \| None` | — |
| `end_time` | `datetime \| None` | — |
| `progress` | `int` | `0`–`100` |
| `outputs_json` | `dict \| None` | Node output data; used for resume after pause |
| `error_message` | `str \| None` | Human-readable error |
| `checkpoint_json` | `dict \| None` | Lightweight checkpoint for resume (max ~10 KB) |
| `created_at` | `datetime` | — |
| `updated_at` | `datetime` | — |

The `checkpoint_json` structure is documented inline in the model:

```
{
  "percent": 50.0,
  "message": "Processed 30/60",
  "data": { "last_item_id": "item_30", "current_batch": 3 },
  "timestamp": "2026-02-04T10:30:00"
}
```

Sources: [backend/app/db/models.py:278-298]()

---

## `ForeshadowItem`

[backend/app/db/models.py:135-143]()

Tracks narrative foreshadowing elements. Each item is scoped to a project and optionally linked to a chapter card.

| Field | Type | Notes |
|---|---|---|
| `id` | `int` | Primary key |
| `project_id` | `int` | FK → `project.id` |
| `chapter_id` | `int \| None` | Optional card ID of the introducing chapter |
| `title` | `str` | Name of the foreshadowed element |
| `type` | `str` | `goal \| item \| person \| other`; indexed |
| `note` | `str \| None` | Free-text note |
| `status` | `str` | `open \| resolved`; indexed |
| `created_at` | `datetime` | — |
| `resolved_at` | `datetime \| None` | Set when status transitions to `resolved` |

---

## `Knowledge`

[backend/app/db/models.py:148-153]()

Free-form knowledge base entries. Built-in entries are seeded at startup. Entries can be injected into AI prompts using the `@knowledge` DSL syntax (see [2.4](#2.4)).

| Field | Type | Notes |
|---|---|---|
| `id` | `int` | Primary key |
| `name` | `str` | Unique, indexed |
| `description` | `str \| None` | — |
| `content` | `str` | The knowledge text body |
| `built_in` | `bool` | `True` for system-provided entries |

---

## `KGRelation`

[backend/app/db/models.py:303-323]()

Stores directed relation edges for the knowledge graph. The table is scoped per project. A unique constraint enforces `(project_id, source, target, kind_en)`. For the knowledge graph provider abstraction (`SQLModelKGProvider` / `Neo4jKGProvider`) and relation API, see [3.4](#3.4) and [5.1](#5.1).

| Field | Type | Notes |
|---|---|---|
| `id` | `int` | Primary key |
| `project_id` | `int` | Scopes the edge to a project; indexed |
| `source` | `str` | Source entity name; indexed |
| `target` | `str` | Target entity name; indexed |
| `kind_en` | `str` | Relation type in English (e.g., `ally`, `enemy`); indexed |
| `kind_cn` | `str` | Relation type in Chinese; default `'其他'` |
| `fact` | `str \| None` | Freetext fact summary |
| `a_to_b_addressing` | `str \| None` | How source addresses target (e.g., "师兄") |
| `b_to_a_addressing` | `str \| None` | How target addresses source |
| `recent_dialogues` | `List[str]` | Recent dialogue fragments between the two entities; stored as JSON |
| `recent_event_summaries` | `List[dict]` | Recent event summaries (see `RecentEventSummary` schema); stored as JSON |
| `stance` | `dict \| None` | Stored as `{"value": "<stance>"}` where stance is `友好 \| 中立 \| 敌意`; stored as JSON |
| `created_at` | `datetime` | — |
| `updated_at` | `datetime` | — |

Composite indexes are defined on `(project_id, source)` and `(project_id, target)` for efficient subgraph queries.

The valid `kind_en` values and their Chinese equivalents are defined in `EN_TO_CN_KIND` / `CN_TO_EN_KIND` in [backend/app/schemas/relation_extract.py:23-50]().

---

## Schema / AI Param Inheritance

`CardType` and `Card` both have `json_schema` and `ai_params` fields. The resolution priority is:

**Schema and AI param resolution**

```mermaid
flowchart LR
    CardInstance["Card\n(json_schema, ai_params)"]
    CardTypeNode["CardType\n(json_schema, ai_params)"]
    EffectiveSchema["Effective\njson_schema"]
    EffectiveAIParams["Effective\nai_params"]

    CardInstance -- "not None?" --> EffectiveSchema
    CardInstance -- "not None?" --> EffectiveAIParams
    CardTypeNode -- "fallback" --> EffectiveSchema
    CardTypeNode -- "fallback" --> EffectiveAIParams
```

Similarly, `ai_context_template` on `Card` overrides `default_ai_context_template` on `CardType`.

Sources: [backend/app/db/models.py:68-131]()

---

## Built-in vs. User-created Records

Several models have a `built_in: bool` field. Records with `built_in=True` are seeded by the application at startup and may be overwritten on restart when `BOOTSTRAP_OVERWRITE=true` (see [backend/app/.env.example:21]()).

| Model | `built_in` field | Behavior |
|---|---|---|
| `CardType` | ✅ | Core types (Chapter, Character, etc.) ship with the app |
| `Prompt` | ✅ | System prompts are re-seeded on startup if `BOOTSTRAP_OVERWRITE=true` |
| `Knowledge` | ✅ | Built-in knowledge entries are re-seeded similarly |
| `Workflow` | `is_built_in` | Built-in workflows are registered at startup |

Sources: [backend/app/db/models.py:64-65,79-81,152-153,161](), [backend/app/core/config.py:99-110]()

---

# Page: Cards API

# Cards API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/endpoints/cards.py
- backend/app/schemas/card.py
- backend/app/services/card_export_service.py
- backend/app/services/card_service.py
- docImgs/README/image-19.png
- frontend/src/renderer/src/api/cards.ts
- frontend/src/renderer/src/components/cards/CardExportDialog.vue
- frontend/src/renderer/src/composables/useSidebarResizer.ts
- frontend/src/renderer/src/stores/useProjectListStore.ts

</details>



This page documents all HTTP endpoints for managing **Cards** and **Card Types** in the NovelForge backend. It covers CRUD operations, schema and AI parameter management, batch reordering, copy/move, export, and the AI modification state machine that governs the `needs_confirmation` workflow.

For background on what Cards and Card Types are conceptually, see [Cards and Card Types](#2.1). For the underlying database models (`Card`, `CardType`), see [Data Models](#3.1). For how the AI generation system sets `ai_modified` and `needs_confirmation`, see [Content Generation Endpoints](#4.2).

---

## Source Files

| File | Role |
|---|---|
| `backend/app/api/endpoints/cards.py` | FastAPI router — all endpoint handlers |
| `backend/app/schemas/card.py` | Pydantic request/response schemas |
| `backend/app/services/card_service.py` | `CardService`, `CardTypeService` — business logic |
| `backend/app/services/card_export_service.py` | `CardExportService` — export serialization |
| `frontend/src/renderer/src/api/cards.ts` | Axios-based frontend API client |

---

## Endpoint Map

**Title: Cards API Router — All Registered Routes**

```mermaid
graph LR
    router["router (APIRouter)"]

    router --> ct1["POST /card-types"]
    router --> ct2["GET /card-types"]
    router --> ct3["GET /card-types/{id}"]
    router --> ct4["PUT /card-types/{id}"]
    router --> ct5["DELETE /card-types/{id}"]
    router --> ct6["GET /card-types/{id}/schema"]
    router --> ct7["PUT /card-types/{id}/schema"]
    router --> ct8["GET /card-types/{id}/ai-params"]
    router --> ct9["PUT /card-types/{id}/ai-params"]

    router --> c1["POST /projects/{project_id}/cards"]
    router --> c2["GET /projects/{project_id}/cards"]
    router --> c3["POST /projects/{project_id}/cards/export"]
    router --> c4["GET /cards/{card_id}"]
    router --> c5["PUT /cards/{card_id}"]
    router --> c6["DELETE /cards/{card_id}"]
    router --> c7["POST /cards/batch-reorder"]
    router --> c8["POST /cards/{card_id}/copy"]
    router --> c9["POST /cards/{card_id}/move"]
    router --> c10["GET /cards/{card_id}/schema"]
    router --> c11["PUT /cards/{card_id}/schema"]
    router --> c12["POST /cards/{card_id}/schema/apply-to-type"]
    router --> c13["GET /cards/{card_id}/ai-params"]
    router --> c14["PUT /cards/{card_id}/ai-params"]
    router --> c15["POST /cards/{card_id}/ai-params/apply-to-type"]
```

Sources: [backend/app/api/endpoints/cards.py:1-404]()

---

## Card Type Endpoints

`CardTypeService` ([backend/app/services/card_service.py:445-480]()) handles all CardType persistence.

### CRUD

| Method | Path | Handler | Description |
|---|---|---|---|
| `POST` | `/card-types` | `create_card_type` | Create a new card type |
| `GET` | `/card-types` | `get_all_card_types` | List all card types |
| `GET` | `/card-types/{id}` | `get_card_type` | Fetch a single card type |
| `PUT` | `/card-types/{id}` | `update_card_type` | Update a card type |
| `DELETE` | `/card-types/{id}` | `delete_card_type` | Delete a card type (built-in rejected with 400) |

All responses go through `localize_schema_titles` to translate internal schema title keys before returning.

Built-in card types have `built_in = True` and cannot be deleted. The delete handler checks `getattr(db_card_type, 'built_in', False)` and raises HTTP 400 if set. See [backend/app/api/endpoints/cards.py:84-94]().

**Request / Response Schemas**

| Schema | Fields |
|---|---|
| `CardTypeCreate` | `name`, `model_name`, `description`, `json_schema`, `ai_params`, `editor_component`, `is_ai_enabled`, `is_singleton`, `default_ai_context_template`, `ui_layout` |
| `CardTypeUpdate` | All of the above, all optional |
| `CardTypeRead` | Above + `id: int`, `built_in: bool` |

Sources: [backend/app/schemas/card.py:8-44](), [backend/app/api/endpoints/cards.py:46-94]()

---

### CardType Schema Management

| Method | Path | Description |
|---|---|---|
| `GET` | `/card-types/{id}/schema` | Returns `{ json_schema }` with localized titles |
| `PUT` | `/card-types/{id}/schema` | Overwrites `ct.json_schema` from `payload["json_schema"]` |

See [backend/app/api/endpoints/cards.py:98-116]().

### CardType AI Params Management

| Method | Path | Description |
|---|---|---|
| `GET` | `/card-types/{id}/ai-params` | Returns `{ ai_params }` stored on the type |
| `PUT` | `/card-types/{id}/ai-params` | Overwrites `ct.ai_params` from `payload["ai_params"]` |

See [backend/app/api/endpoints/cards.py:120-136]().

---

## Card Endpoints

`CardService` ([backend/app/services/card_service.py:113-443]()) handles all Card persistence and business rules.

### CRUD

| Method | Path | Handler | Description |
|---|---|---|---|
| `POST` | `/projects/{project_id}/cards` | `create_card_for_project` | Create card; emits `card.saved` event |
| `GET` | `/projects/{project_id}/cards` | `get_all_cards_for_project` | List all cards in a project |
| `GET` | `/cards/{card_id}` | `get_card` | Fetch a single card |
| `PUT` | `/cards/{card_id}` | `update_card` | Update card; runs AI state machine; emits `card.saved` |
| `DELETE` | `/cards/{card_id}` | `delete_card` | Delete card (cascade via DB relationship) |

**Request / Response Schemas**

| Schema | Key Fields |
|---|---|
| `CardCreate` | `title`, `card_type_id`, `content`, `parent_id`, `json_schema`, `ai_params` |
| `CardUpdate` | All optional; also includes `display_order`, `ai_context_template`, `needs_confirmation` |
| `CardRead` | Above + `id`, `project_id`, `created_at`, `display_order`, `card_type: CardTypeRead`, `ai_context_template`, `ai_modified`, `needs_confirmation`, `last_modified_by` |

Sources: [backend/app/schemas/card.py:49-89]()

**Creation side-effects** ([backend/app/api/endpoints/cards.py:140-162]()):
- `CardService.create` auto-resolves title conflicts within the same type by appending `(n)` suffixes.
- Singleton card types enforce one card per project (except in the `__free__` project).
- `ai_context_template` is inherited from `card_type.default_ai_context_template` if not explicitly set; forced to `null` in `__free__` project.
- `emit_event("card.saved", {...})` fires after creation to trigger any registered workflows.

---

### Card Schema Management

| Method | Path | Description |
|---|---|---|
| `GET` | `/cards/{card_id}/schema` | Returns instance schema, computed effective schema, and `follow_type` flag |
| `PUT` | `/cards/{card_id}/schema` | Sets instance-level schema override; `null` payload resets to follow type |
| `POST` | `/cards/{card_id}/schema/apply-to-type` | Promotes the card's effective schema up to its `CardType.json_schema` |

The `GET` response shape:

```json
{
  "json_schema": <instance override or null>,
  "effective_schema": <composed schema with cross-references resolved>,
  "follow_type": <true if instance has no override>
}
```

`compose_schema_with_card_types` (imported from `app.services.schema_service`) resolves any cross-type `$ref` references in the effective schema before returning.

Sources: [backend/app/api/endpoints/cards.py:324-365]()

---

### Card AI Params Management

| Method | Path | Description |
|---|---|---|
| `GET` | `/cards/{card_id}/ai-params` | Returns instance params, merged effective params, and `follow_type` flag |
| `PUT` | `/cards/{card_id}/ai-params` | Sets instance-level override; `null` resets to follow type |
| `POST` | `/cards/{card_id}/ai-params/apply-to-type` | Promotes effective params up to `CardType.ai_params` |

`merge_effective_ai_params` (from `app.services.card_params_service`) performs the merge of instance params over type-level params.

Response shape mirrors the schema endpoints:
```json
{
  "ai_params": <instance override or null>,
  "effective_params": <merged params>,
  "follow_type": <true if instance has no override>
}
```

Sources: [backend/app/api/endpoints/cards.py:367-403]()

---

## AI Modification State Machine

When the AI generates or modifies a card, it sets `ai_modified = True` and `needs_confirmation = True` on the card. The `PUT /cards/{card_id}` handler enforces a small state machine that transitions these flags when the user saves the card.

**Title: AI Modification State Machine in `update_card`**

```mermaid
stateDiagram-v2
    [*] --> "Unmodified": "card created by user"
    "Unmodified" --> "AI_Modified": "AI sets ai_modified=True needs_confirmation=True"
    "AI_Modified" --> "Confirmed": "user saves card (needs_confirmation: False in CardUpdate)"
    "Confirmed" --> "Unmodified": "last_modified_by=user ai_modified=False"
    "Unmodified" --> "User_Saved": "user saves without AI pending"
    "User_Saved" --> "Unmodified": "last_modified_by=user"
```

The handler logic in detail ([backend/app/api/endpoints/cards.py:192-247]()):

1. **Read pre-update state**: `was_needs_confirmation` is captured from the old card before calling `service.update`.
2. **Detect confirmation**: `is_now_confirmed = was_needs_confirmation and not db_card.needs_confirmation` — true when user cleared the flag.
3. **Scenario 1 — User confirms AI edit**: Sets `last_modified_by = "user"`, `ai_modified = False`. Triggers `card.saved` event.
4. **Scenario 2 — Normal user edit**: Sets `last_modified_by = "user"` without changing `ai_modified`.
5. **Always**: `emit_event("card.saved", {...})` fires so workflows listening on this event are triggered.

**Title: card.saved Event Payload and Handler Flow**

```mermaid
sequenceDiagram
    participant "Frontend" as fe
    participant "PUT /cards/{id}" as ep
    participant "CardService.update" as svc
    participant "emit_event(card.saved)" as ev
    participant "WorkflowEngine" as wf

    fe->>ep: "PUT /cards/{id} with CardUpdate"
    ep->>svc: "service.update(card_id, card)"
    svc-->>ep: "updated Card"
    ep->>ep: "run AI state machine"
    ep->>ev: "emit_event('card.saved', {session, card, is_created, old_content, card_type})"
    ev->>wf: "trigger matching workflow runs"
    wf-->>ev: "triggered_run_ids"
    ep-->>fe: "CardRead response"
```

Sources: [backend/app/api/endpoints/cards.py:192-247](), [backend/app/schemas/card.py:66-89]()

---

## Batch Reorder

`POST /cards/batch-reorder`

Accepts a `CardBatchReorderRequest` containing a list of `CardOrderItem` entries:

```
CardBatchReorderRequest
  updates: List[CardOrderItem]
    card_id: int
    display_order: int
    parent_id: Optional[int]
```

Each item updates both `display_order` and `parent_id` atomically in a single transaction. This is the primary mechanism the frontend uses after drag-and-drop operations in the card tree.

Returns:
```json
{ "success": true, "updated_count": 12, "message": "..." }
```

Sources: [backend/app/api/endpoints/cards.py:250-292](), [backend/app/schemas/card.py:99-108]()

---

## Copy and Move

| Method | Path | Handler | Schema |
|---|---|---|---|
| `POST` | `/cards/{card_id}/copy` | `copy_card_endpoint` | `CardCopyOrMoveRequest` |
| `POST` | `/cards/{card_id}/move` | `move_card_endpoint` | `CardCopyOrMoveRequest` |

**`CardCopyOrMoveRequest`** ([backend/app/schemas/card.py:94-97]()):
```
target_project_id: int
parent_id: Optional[int]
```

Both operations are implemented in `CardService` and handle the full subtree (parent + all descendants), not just the single card.

**Copy behavior** (`CardService.copy_card`, [backend/app/services/card_service.py:409-442]()):
- Collects the entire subtree using `_collect_subtree` (breadth-first).
- Clones each node with `_shallow_clone`, remapping parent IDs via `old_to_new_id`.
- Calls `_generate_non_conflicting_title` for each cloned card to avoid title collisions.
- Validates singleton constraints in the target project.

**Move behavior** (`CardService.move_card`, [backend/app/services/card_service.py:369-407]()):
- Collects the subtree and updates `project_id` on all nodes.
- Re-roots the moved card under the specified `parent_id`.
- Guards against circular parenting (moving into a descendant).
- Validates singleton constraints for cross-project moves.

---

## Export

`POST /projects/{project_id}/cards/export`

Uses `CardExportService` ([backend/app/services/card_export_service.py:23-299]()). Request body is `CardExportRequest`:

| Field | Type | Values | Notes |
|---|---|---|---|
| `scope` | `CardExportScope` | `"all"`, `"single"`, `"type"` | Required |
| `card_id` | `int \| null` | — | Required when `scope="single"` |
| `card_type_id` | `int \| null` | — | Required when `scope="type"` |
| `format` | `CardExportFormat` | `"txt"`, `"md"`, `"json"` | Required |

The response is a file download with `Content-Disposition: attachment; filename*=UTF-8''<encoded-name>`.

**Title: CardExportService — Scope Filtering and Format Routing**

```mermaid
flowchart TD
    A["POST /projects/{id}/cards/export"] --> B["CardExportService.export()"]
    B --> C["_load_cards()"]
    C --> D{"scope"}
    D -- "all" --> E["select all cards in project"]
    D -- "single" --> F["select Card where id=card_id"]
    D -- "type" --> G["select Cards where card_type_id=X"]
    E --> H["_sort_cards() depth-first by display_order"]
    F --> H
    G --> H
    H --> I{"format"}
    I -- "json" --> J["_build_json()"]
    I -- "md" --> K["_build_markdown()"]
    I -- "txt" --> L["_build_text()"]
    J --> M["CardExportPayload(filename, media_type, content)"]
    K --> M
    L --> M
    M --> N["Response(content, media_type, Content-Disposition header)"]
```

Cards are sorted by a depth-first traversal of the parent/child tree, ordered within each level by `(display_order, created_at, id)`. See `_sort_cards` at [backend/app/services/card_export_service.py:88-122]().

**Filename pattern**: `{project_name}-cards-{scope_segment}-{YYYYMMDD-HHMMSS}.{ext}`

For `scope="single"`, the segment becomes `single-{card_id}`. For `scope="type"`, it becomes `type-{type_name}`.

Sources: [backend/app/services/card_export_service.py:1-299](), [backend/app/api/endpoints/cards.py:170-182](), [frontend/src/renderer/src/components/cards/CardExportDialog.vue:1-190]()

---

## Frontend API Client

All card API calls from the frontend go through functions in `frontend/src/renderer/src/api/cards.ts`. The types are code-generated from the OpenAPI spec via `components['schemas']['...']`.

| Function | Backend route |
|---|---|
| `getCardTypes()` | `GET /card-types` |
| `createCardType(data)` | `POST /card-types` |
| `updateCardType(id, data)` | `PUT /card-types/{id}` |
| `deleteCardType(id)` | `DELETE /card-types/{id}` |
| `getCardsForProject(projectId)` | `GET /projects/{id}/cards` |
| `createCard(projectId, data)` | `POST /projects/{id}/cards` |
| `updateCard(id, data)` | `PUT /cards/{id}` |
| `updateCardRaw(id, data)` | `PUT /cards/{id}` (raw `AxiosResponse` to read `X-Workflows-Started` header) |
| `batchReorderCards(data)` | `POST /cards/batch-reorder` |
| `deleteCard(id)` | `DELETE /cards/{id}` |
| `copyCard(id, params)` | `POST /cards/{id}/copy` |
| `moveCard(id, params)` | `POST /cards/{id}/move` |
| `getCardAIParams(cardId)` | `GET /cards/{id}/ai-params` |
| `exportCardsForProject(projectId, data)` | `POST /projects/{id}/cards/export` |

`updateCardRaw` bypasses the standard response unwrapping so the caller can inspect response headers directly — specifically `X-Workflows-Started`, which is populated by backend middleware when workflows are triggered as a side-effect of the save.

Sources: [frontend/src/renderer/src/api/cards.ts:1-105]()

---

# Page: Projects API

# Projects API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/schemas/project.py
- backend/app/services/project_service.py
- frontend/src/renderer/src/components/ProjectCreateDialog.vue

</details>



This page documents the backend service layer and API for managing **Projects**: creating, reading, updating, deleting projects, and the template-driven initialization workflow that fires on project creation. For the Project data model and field definitions, see [Data Models](#3.1). For how the `project.created` event hooks into the Workflow Engine, see [Workflow System](#7). For the frontend UI that calls these endpoints, see [App Root and Navigation](#6.2).

---

## Schemas

Projects are described by four SQLModel schemas defined in [backend/app/schemas/project.py]().

| Schema | Fields | Purpose |
|---|---|---|
| `ProjectBase` | `name: str`, `description: Optional[str]` | Shared base fields |
| `ProjectCreate` | inherits `ProjectBase`, `template: Optional[str]` | Request body for creation; `template` selects an init workflow |
| `ProjectRead` | inherits `ProjectBase`, `id: int` | Response body for read operations |
| `ProjectUpdate` | `name: Optional[str]`, `description: Optional[str]` | Partial update body; all fields optional |

The `template` field in `ProjectCreate` carries a string identifier (e.g., `"snowflake"`) that maps to a registered workflow. A `None` value means a blank project with no initialization workflow.

Sources: [backend/app/schemas/project.py:1-22]()

---

## Service Layer

All business logic lives in [backend/app/services/project_service.py](). The router delegates to these functions.

### `get_projects`

[backend/app/services/project_service.py:25-27]()

Returns all projects ordered by `id` descending (most-recently created first).

### `get_project`

[backend/app/services/project_service.py:30-35]()

Returns a single `Project` by primary key, or `None` if not found.

### `get_or_create_free_project`

[backend/app/services/project_service.py:14-22]()

Looks up or creates the reserved project with `name == "__free__"`. This project is the container for unstructured idea cards. It is system-managed and cannot be deleted (see `delete_project` below).

### `create_project`

[backend/app/services/project_service.py:42-77]()

1. Checks for a duplicate name; raises `ValueError` if one exists.
2. Persists the new `Project` row.
3. Emits the `project.created` event via `emit_event` with the session, `project_id`, and `template` identifier.
4. Any workflow runs triggered by the event are captured in `triggered_run_ids`.
5. Refreshes the project record (to load any cards created by init workflows) and returns `(project, triggered_run_ids)`.

The event emission is wrapped in a `try/except` so that a workflow failure never blocks the project creation response.

### `update_project`

[backend/app/services/project_service.py:80-90]()

Applies a partial update from a `ProjectUpdate` schema using `model_dump(exclude_unset=True)`, so only explicitly provided fields are changed.

### `delete_project`

[backend/app/services/project_service.py:93-110]()

1. Returns `False` if the project does not exist.
2. Returns `False` (blocked) if the project name is `"__free__"`.
3. Deletes the `Project` row (cascading to its cards via the ORM relationship).
4. Calls `kg.delete_project_graph(project_id)` on the active `KnowledgeGraphProvider` to remove all entity nodes and relation edges for the project from the graph database. Failures here are swallowed to avoid blocking the response.

Sources: [backend/app/services/project_service.py:1-110]()

---

## Endpoint Map

The diagram below maps HTTP methods to service functions and the schemas they consume/produce.

**Project API — Endpoint to Service Mapping**

```mermaid
flowchart LR
  subgraph "HTTP Routes (/projects)"
    GET_ALL["GET /projects"]
    GET_ONE["GET /projects/{id}"]
    POST["POST /projects"]
    PATCH["PATCH /projects/{id}"]
    DELETE["DELETE /projects/{id}"]
    GET_TPL["GET /projects/templates"]
  end

  subgraph "project_service.py"
    get_projects["get_projects()"]
    get_project["get_project()"]
    create_project["create_project()"]
    update_project["update_project()"]
    delete_project["delete_project()"]
  end

  subgraph "Schemas"
    ProjectRead["ProjectRead"]
    ProjectCreate["ProjectCreate"]
    ProjectUpdate["ProjectUpdate"]
  end

  GET_ALL --> get_projects --> ProjectRead
  GET_ONE --> get_project --> ProjectRead
  POST --> create_project
  ProjectCreate --> create_project
  create_project --> ProjectRead
  PATCH --> update_project
  ProjectUpdate --> update_project
  update_project --> ProjectRead
  DELETE --> delete_project
  GET_TPL --> workflows_router["workflow router\n(getProjectTemplates)"]
```

Sources: [backend/app/services/project_service.py:25-110](), [backend/app/schemas/project.py:1-22](), [frontend/src/renderer/src/components/ProjectCreateDialog.vue:34-34]()

---

## Project Templates

Templates are not stored in the `projects` table. Instead, they are **workflows** that have a `template` identifier field set. The frontend fetches available templates via `getProjectTemplates()` (from `@renderer/api/workflows`), which returns objects with the shape:

| Field | Type | Description |
|---|---|---|
| `workflow_id` | `number` | Primary key of the backing `Workflow` record |
| `workflow_name` | `string` | Human-readable display name |
| `template` | `string \| null` | Template identifier used in `ProjectCreate.template` |
| `description` | `string?` | Optional description shown in the selector |

The `ProjectCreateDialog` component loads this list on dialog open (create mode only) and pre-selects the first available template. The user can also choose `null` (blank project).

Sources: [frontend/src/renderer/src/components/ProjectCreateDialog.vue:40-84]()

---

## Project Creation Lifecycle

**Project creation flow with template-driven initialization**

```mermaid
sequenceDiagram
  participant "Client" as client
  participant "POST /projects" as route
  participant "create_project()" as svc
  participant "emit_event()" as events
  participant "WorkflowEngine" as engine
  participant "KnowledgeGraphProvider" as kg

  client->>route: POST /projects {name, description, template}
  route->>svc: create_project(session, ProjectCreate)
  svc->>svc: "check duplicate name"
  svc->>svc: "INSERT Project row"
  svc->>events: "emit_event('project.created', {session, project_id, template})"
  events->>engine: "find workflows listening to project.created"
  engine->>engine: "filter by template identifier"
  engine-->>events: "triggered_run_ids[]"
  events-->>svc: "event_data['triggered_run_ids']"
  svc->>svc: "session.refresh(project)"
  svc-->>route: "(Project, triggered_run_ids)"
  route-->>client: "{project: ProjectRead, triggered_run_ids: [...]}"
```

Key points:
- The `template` string in the request body is forwarded verbatim into `event_data` so the workflow engine can filter which workflow to run.
- `triggered_run_ids` are included in the response so the frontend can poll or subscribe to those runs.
- If `template` is `None`, no matching initialization workflow is found and `triggered_run_ids` is empty.

Sources: [backend/app/services/project_service.py:42-77]()

---

## Project Deletion Lifecycle

**Project deletion flow with knowledge-graph cleanup**

```mermaid
sequenceDiagram
  participant "Client" as client
  participant "DELETE /projects/{id}" as route
  participant "delete_project()" as svc
  participant "SQLite (Project row)" as db
  participant "get_provider()" as kgfactory
  participant "KnowledgeGraphProvider" as kg

  client->>route: DELETE /projects/42
  route->>svc: delete_project(session, 42)
  svc->>db: "lookup Project(id=42)"
  db-->>svc: "Project | None"
  svc->>svc: "guard: name == __free__? → return False"
  svc->>db: "session.delete(project); commit()"
  svc->>kgfactory: "get_provider()"
  kgfactory-->>svc: "KnowledgeGraphProvider instance"
  svc->>kg: "delete_project_graph(42)"
  kg-->>svc: "ok (errors swallowed)"
  svc-->>route: "True"
  route-->>client: "204 No Content"
```

Sources: [backend/app/services/project_service.py:93-110]()

---

## Special Constraints

| Constraint | Enforcement point | Behaviour |
|---|---|---|
| Unique project name | `create_project()` | Raises `ValueError`; HTTP layer should map this to a `409 Conflict` |
| `__free__` project cannot be deleted | `delete_project()` | Returns `False`; HTTP layer returns an error response |
| `__free__` project is auto-created | `get_or_create_free_project()` | Called at startup or first access; idempotent |
| Workflow failure does not block creation | `create_project()` try/except | Exception is silently swallowed; project record is committed regardless |
| Graph cleanup failure does not block deletion | `delete_project()` try/except | Exception is silently swallowed; SQL row is already committed before graph call |

Sources: [backend/app/services/project_service.py:14-22](), [backend/app/services/project_service.py:42-77](), [backend/app/services/project_service.py:93-110]()

---

# Page: Relation Graph API

# Relation Graph API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/.env.example
- backend/app/api/endpoints/relation_graph.py
- backend/app/schemas/relation_extract.py
- backend/app/schemas/relation_graph.py
- backend/app/services/relation_graph_service.py

</details>



This page documents the HTTP API layer for the relation graph subsystem: its endpoints, request/response schemas, service logic, and the `KnowledgeGraphProvider` storage abstraction. It covers everything from a raw HTTP call to the point data is persisted.

For the frontend UI that drives these endpoints and the conceptual data model (relation kinds, stances, and event summaries), see [Relation Graph](#5.1). For how assembled relation data is used to inject context into AI generation, see [Context Assembly](#5.2).

---

## Architecture Overview

The relation graph API is a three-layer stack. The FastAPI router delegates to `RelationGraphService`, which resolves kind metadata and delegates all storage operations to a `KnowledgeGraphProvider` instance.

**Layered Architecture**

```mermaid
flowchart TD
    Client["HTTP Client"]
    Router["router\n(relation_graph.py)"]
    Service["RelationGraphService\n(relation_graph_service.py)"]
    Provider["KnowledgeGraphProvider\n(kg_provider.py)"]
    SQLite["SQLite backend"]
    Neo4j["Neo4j backend"]

    Client --> Router
    Router --> Service
    Service --> Provider
    Provider --> SQLite
    Provider --> Neo4j
```

Sources: [backend/app/api/endpoints/relation_graph.py:1-118](), [backend/app/services/relation_graph_service.py:1-40]()

**Provider selection** is controlled by the `KNOWLEDGE_GRAPH_PROVIDER` environment variable. Setting it to `sqlite` (the default) uses the embedded SQLite store; setting it to `neo4j` switches to Neo4j with credentials from `NEO4J_URI`, `NEO4J_USER`, and `NEO4J_PASSWORD`.

Sources: [backend/.env.example:8-13]()

---

## Core Types

### `RelationKind`

Defined in [backend/app/schemas/relation_extract.py:9-18]() as a `Literal` type with ~20 Chinese-language values grouped by domain:

| Domain | Values |
|---|---|
| Character ↔ Character | `同盟` `队友` `同门` `敌对` `亲属` `师徒` `对手` `伙伴` `上级` `下属` `指导` |
| Character ↔ Organization | `隶属` `成员` `领导` `创立` |
| Organization ↔ Scene | `控制` `位于` |
| General / Fallback | `影响` `克制` `关于` `其他` |

Each `RelationKind` has a corresponding English key. The bidirectional mapping is maintained in `CN_TO_EN_KIND` and `EN_TO_CN_KIND` dictionaries [backend/app/schemas/relation_extract.py:23-50](). The English key (`kind_en`) is used as the storage and identity key; the Chinese value (`kind_cn`) is used for display.

### `RelationStance`

Defined as `Literal['友好', '中立', '敌意']` (friendly, neutral, hostile) [backend/app/schemas/relation_extract.py:19-20]().

### Relation Identity Key

A relation is uniquely identified by the composite `(source, target, kind_en)` triple, represented by `RelationGraphKey` [backend/app/schemas/relation_graph.py:19-22](). All upsert, delete, and batch operations address records by this key.

---

## Schema Reference

**Request and Response Schema Map**

```mermaid
classDiagram
    class RelationGraphKey {
        +str source
        +str target
        +str kind_en
    }
    class RelationGraphInput {
        +str source
        +str target
        +str kind_en
        +RelationKind kind_cn
        +str fact
        +str a_to_b_addressing
        +str b_to_a_addressing
        +List~str~ recent_dialogues
        +List~RelationGraphEvent~ recent_event_summaries
        +RelationStance stance
    }
    class RelationGraphRecord {
        +str source
        +str target
        +str kind_en
        +RelationKind kind_cn
        +str fact
        +str a_to_b_addressing
        +str b_to_a_addressing
        +List~str~ recent_dialogues
        +List~RelationGraphEvent~ recent_event_summaries
        +RelationStance stance
        +str updated_at
    }
    class RelationGraphEvent {
        +str summary
        +int volume_number
        +int chapter_number
    }
    class RelationGraphWriteResponse {
        +int affected
    }

    RelationGraphInput --> RelationGraphEvent
    RelationGraphRecord --> RelationGraphEvent
```

Sources: [backend/app/schemas/relation_graph.py:12-52]()

`RelationGraphInput` is the inbound write schema. It is deliberately permissive: either `kind_en` **or** `kind_cn` must be provided; `RelationGraphService._resolve_kind_en` [backend/app/services/relation_graph_service.py:49-59]() normalizes whichever is given. `RelationGraphRecord` is the read schema, always returned fully populated.

---

## Endpoints

All endpoints are registered under the `/relation-graph` path prefix in the main application router.

**Endpoint Map**

```mermaid
flowchart LR
    subgraph "GET"
        meta["GET /meta\n→ RelationGraphMetaResponse"]
    end
    subgraph "POST - Single Record"
        list["POST /list\n→ RelationGraphListResponse"]
        upsert["POST /upsert\n→ RelationGraphRecord"]
        delete["POST /delete\n→ RelationGraphWriteResponse"]
    end
    subgraph "POST - Batch"
        bdel["POST /batch/delete\n→ RelationGraphWriteResponse"]
        bkind["POST /batch/update-kind\n→ RelationGraphWriteResponse"]
        bstance["POST /batch/update-stance\n→ RelationGraphWriteResponse"]
        bevents["POST /batch/append-events\n→ RelationGraphWriteResponse"]
        bcreate["POST /batch/create\n→ RelationGraphWriteResponse"]
    end
    subgraph "POST - Import/Export"
        export["POST /export\n→ RelationGraphExportResponse"]
        imp["POST /import\n→ RelationGraphImportResponse"]
    end
```

Sources: [backend/app/api/endpoints/relation_graph.py:35-117]()

### Metadata

| Method | Path | Handler | Description |
|---|---|---|---|
| GET | `/meta` | `get_meta` | Returns all valid `RelationKind` values (with `kind_cn`/`kind_en` pairs) and all `RelationStance` values. |

Response type: `RelationGraphMetaResponse` containing a list of `RelationGraphKindOption` objects and the stance list.

### List (Paginated Query)

| Method | Path | Handler | Request | Response |
|---|---|---|---|---|
| POST | `/list` | `list_relations` | `RelationGraphListRequest` | `RelationGraphListResponse` |

`RelationGraphListRequest` supports the following filters:

| Field | Type | Description |
|---|---|---|
| `project_id` | `int` | Required. Scopes results to a project. |
| `keyword` | `str` | Optional free-text search. |
| `kinds` | `List[RelationKind]` | Filter by relation types. |
| `stances` | `List[RelationStance]` | Filter by stance. |
| `offset` | `int` | Pagination offset. Default `0`. |
| `limit` | `int` | Page size. Default `50`. |

### Single-Record Write Operations

| Method | Path | Handler | Request | Behavior |
|---|---|---|---|---|
| POST | `/upsert` | `upsert_relation` | `RelationGraphUpsertRequest` | Insert or update by `(source, target, kind_en)`. Returns the full `RelationGraphRecord`. |
| POST | `/delete` | `delete_relation` | `RelationGraphDeleteRequest` | Delete the record identified by `RelationGraphKey`. Returns `affected` count. |

`RelationGraphUpsertRequest` wraps a single `RelationGraphInput` alongside `project_id`.

`RelationGraphDeleteRequest` wraps a single `RelationGraphKey` alongside `project_id`.

### Batch Operations

All batch endpoints accept a list of `RelationGraphKey` objects to address existing records and return `RelationGraphWriteResponse` with the count of affected rows.

| Path | Handler | Request | Additional Fields |
|---|---|---|---|
| `/batch/delete` | `batch_delete` | `RelationGraphBatchDeleteRequest` | — |
| `/batch/update-kind` | `batch_update_kind` | `RelationGraphBatchUpdateKindRequest` | `new_kind_en`, `new_kind_cn` (at least one required) |
| `/batch/update-stance` | `batch_update_stance` | `RelationGraphBatchUpdateStanceRequest` | `stance` (new `RelationStance` value) |
| `/batch/append-events` | `batch_append_events` | `RelationGraphBatchAppendEventsRequest` | `events: List[RelationGraphEvent]`, `max_size: int` (default 20) |
| `/batch/create` | `batch_create` | `RelationGraphBatchCreateRequest` | `relations: List[RelationGraphInput]` (conflicts are overwritten) |

`/batch/append-events` appends new `RelationGraphEvent` objects to the `recent_event_summaries` list on each matched record, up to `max_size` entries.

Sources: [backend/app/api/endpoints/relation_graph.py:64-101](), [backend/app/services/relation_graph_service.py:124-172]()

---

## Import and Export

### Export

| Path | Handler | Request | Response |
|---|---|---|---|
| POST `/export` | `export_relations` | `RelationGraphExportRequest` | `RelationGraphExportResponse` |

`RelationGraphExportRequest` fields:

| Field | Type | Default | Description |
|---|---|---|---|
| `project_id` | `int` | — | Required. |
| `format` | `"json"` \| `"csv"` | `"json"` | Output format. |
| `keys` | `List[RelationGraphKey]` | `[]` | If non-empty, only these records are exported. Empty means export all. |

`RelationGraphExportResponse` contains `filename`, `mime_type`, and `content` (the serialized data as a string). The filename is stamped with the current date and time, e.g. `relation-graph-42-20240301-153045.json`.

**CSV column order:** `source`, `target`, `kind_en`, `kind_cn`, `fact`, `a_to_b_addressing`, `b_to_a_addressing`, `stance`, `recent_dialogues`, `recent_event_summaries`. The two list fields are JSON-encoded strings within the CSV cell.

Sources: [backend/app/services/relation_graph_service.py:188-247]()

### Import

| Path | Handler | Request | Response |
|---|---|---|---|
| POST `/import` | `import_relations` | `RelationGraphImportRequest` | `RelationGraphImportResponse` |

`RelationGraphImportRequest` fields:

| Field | Type | Default | Description |
|---|---|---|---|
| `project_id` | `int` | — | Required. |
| `format` | `"json"` \| `"csv"` | `"json"` | Input format. |
| `content` | `str` | — | Raw file content as string. |

JSON import accepts either a bare list or an object with a `relations` key containing a list.

The import operation takes a snapshot of all existing `(source, target, kind_en)` keys before processing [backend/app/services/relation_graph_service.py:174-186](), then calls `upsert_relation` for each row. Records already in the snapshot are counted as `updated`; new keys are counted as `created`. Per-row errors are collected into `errors` and counted as `failed` without aborting the rest of the import.

`RelationGraphImportResponse` fields:

| Field | Type | Description |
|---|---|---|
| `created` | `int` | New records inserted. |
| `updated` | `int` | Existing records overwritten. |
| `failed` | `int` | Rows that could not be processed. |
| `errors` | `List[str]` | Error messages keyed to row numbers. |

Sources: [backend/app/services/relation_graph_service.py:249-319]()

---

## `KnowledgeGraphProvider` Abstraction

`RelationGraphService` does not call the database directly. It holds a reference to a `KnowledgeGraphProvider` instance obtained from `get_provider()` [backend/app/services/relation_graph_service.py:32-38](). The provider exposes a uniform interface that both the SQLite and Neo4j backends implement.

**Provider Interface and Implementations**

```mermaid
flowchart TD
    factory["get_provider()\nkg_provider.py"]
    base["KnowledgeGraphProvider\n(abstract interface)"]
    sqlite["SQLiteKnowledgeGraphProvider"]
    neo4j["Neo4jKnowledgeGraphProvider"]
    env["KNOWLEDGE_GRAPH_PROVIDER env var"]

    env --> factory
    factory --> sqlite
    factory --> neo4j
    sqlite -->|implements| base
    neo4j -->|implements| base
    base -->|used by| RelationGraphService["RelationGraphService"]
```

Sources: [backend/app/services/relation_graph_service.py:32-38](), [backend/.env.example:8-13]()

The methods the provider must implement correspond directly to the service operations:

| Provider Method | Called By |
|---|---|
| `list_relations(project_id, keyword, kinds, stances, offset, limit)` | `RelationGraphService.list_relations` |
| `upsert_relation(project_id, payload)` | `RelationGraphService.upsert_relation`, `batch_create_relations`, `import_relations` |
| `delete_relation(project_id, source, target, kind_en)` | `RelationGraphService.delete_relation` |
| `batch_delete_relations(project_id, keys)` | `RelationGraphService.batch_delete_relations` |
| `batch_update_kind(project_id, keys, new_kind_en, new_kind_cn)` | `RelationGraphService.batch_update_kind` |
| `batch_update_stance(project_id, keys, stance)` | `RelationGraphService.batch_update_stance` |
| `batch_append_events(project_id, keys, events, max_size)` | `RelationGraphService.batch_append_events` |

Sources: [backend/app/services/relation_graph_service.py:103-172]()

---

## `RelationGraphService` Kind Resolution

Before any data reaches the provider, `RelationGraphService` normalizes the kind fields using internal helpers.

**Kind Resolution Flow**

```mermaid
flowchart TD
    input["RelationGraphInput\n(kind_en? kind_cn? kind?)"]
    resolve_en["_resolve_kind_en()\nPrefers kind_en → looks up CN_TO_EN_KIND\n→ checks EN_TO_CN_KIND passthrough\n→ raises ValueError if invalid"]
    resolve_cn["_resolve_kind_cn()\nPrefers kind_cn/kind → falls back\nto EN_TO_CN_KIND lookup"]
    payload["provider payload dict\n{kind_en: str, kind_cn: str, ...}"]

    input --> resolve_en
    resolve_en --> resolve_cn
    resolve_cn --> payload
```

Sources: [backend/app/services/relation_graph_service.py:49-82]()

This means callers may submit a relation using either the English key (`kind_en`) or the Chinese label (`kind_cn` / `kind`), and the service guarantees that both fields are always present and consistent in the data written to the provider.

---

## Error Handling

All endpoint handlers catch `ValueError` from the service layer and re-raise it as HTTP `400 Bad Request` with the exception message as the detail string. This pattern is uniform across every endpoint [backend/app/api/endpoints/relation_graph.py:44-117]().

Common `ValueError` triggers:
- Neither `kind_en` nor a valid `kind_cn` is provided in a write request.
- `new_kind_en` and `new_kind_cn` are both empty in a batch kind update.
- JSON import content is not a list or contains malformed JSON in list fields.

---

# Page: AI System

# AI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/endpoints/ai.py
- backend/app/services/ai/core/llm_service.py
- backend/app/services/ai/generation/continuation_context_service.py

</details>



This page provides an overview of the AI subsystem: how LLMs are configured and instantiated, the `ChatModel` factory pattern, quota tracking, and the three main generation pathways exposed via the `/ai` API router.

Detailed coverage of each concern is split across child pages:
- For LLM provider configuration, see [LLM Configuration](#4.1)
- For the `/ai/generate` and `/ai/generate/continuation` endpoints, see [Content Generation Endpoints](#4.2)
- For the instruction-stream generation flow, see [Instruction Stream Generation](#4.3)
- For the assistant chat interface, see [Inspiration Assistant](#4.4) and [Assistant Tools](#4.5)
- For workflow code generation, see [Workflow Agent](#4.6)

---

## Subsystem Layout

All AI backend code lives under `backend/app/services/ai/` and is exposed through the FastAPI router at `backend/app/api/endpoints/ai.py`.

**Module map:**

| Module | Path | Role |
|---|---|---|
| API router | `backend/app/api/endpoints/ai.py` | HTTP endpoints, request validation, SSE responses |
| LLM service | `backend/app/services/ai/core/llm_service.py` | Orchestrates structured and streaming generation |
| ChatModel factory | `backend/app/services/ai/core/chat_model_factory.py` | Instantiates LangChain `ChatModel` from config |
| Quota manager | `backend/app/services/ai/core/quota_manager.py` | Pre-checks and records token/call usage |
| Token utilities | `backend/app/services/ai/core/token_utils.py` | `calc_input_tokens`, `estimate_tokens` |
| Instruction generator | `backend/app/services/ai/generation/instruction_generator.py` | Emits atomic JSON instruction stream |
| Instruction validator | `backend/app/services/ai/generation/instruction_validator.py` | Validates and applies each instruction |
| Prompt builder | `backend/app/services/ai/generation/prompt_builder.py` | Assembles system prompt for instruction-stream mode |
| Structured runtime | `backend/app/services/ai/generation/structured_runtime.py` | `generate_structured_via_instruction_flow_model` |
| Continuation context | `backend/app/services/ai/generation/continuation_context_service.py` | Enriches continuation requests with facts subgraph |

**Module dependency diagram:**

```mermaid
graph TD
    router["ai.py\n(APIRouter)"]
    llm_svc["llm_service.py"]
    factory["chat_model_factory.py\nbuild_chat_model()"]
    quota["quota_manager.py\nprecheck_quota() / record_usage()"]
    tokens["token_utils.py\ncalc_input_tokens() / estimate_tokens()"]
    instr_gen["instruction_generator.py\ngenerate_instruction_stream()"]
    instr_val["instruction_validator.py\nvalidate_instruction() / apply_instruction()"]
    prompt_bld["prompt_builder.py\nbuild_instruction_system_prompt()"]
    struct_rt["structured_runtime.py\ngenerate_structured_via_instruction_flow_model()"]
    cont_ctx["continuation_context_service.py\nenrich_continuation_context_info()"]

    router --> llm_svc
    router --> instr_gen
    router --> prompt_bld
    router --> cont_ctx

    llm_svc --> factory
    llm_svc --> quota
    llm_svc --> tokens
    llm_svc --> struct_rt

    instr_gen --> instr_val
    instr_gen --> factory
    instr_gen --> quota

    struct_rt --> factory
    struct_rt --> quota
```

Sources: [backend/app/api/endpoints/ai.py:1-32](), [backend/app/services/ai/core/llm_service.py:1-22]()

---

## Three Generation Pathways

The router exposes three distinct generation routes, each targeting a different use case.

**Generation pathway overview:**

```mermaid
flowchart LR
    subgraph "POST /ai/generate"
        G1["GeneralAIRequest"] --> G2["compose_full_schema()"]
        G2 --> G3["build_model_from_json_schema()"]
        G3 --> G4["llm_service.generate_structured()"]
        G4 --> G5["ApiResponse (JSON)"]
    end

    subgraph "POST /ai/generate/continuation"
        C1["ContinuationRequest"] --> C2["enrich_continuation_context_info()"]
        C2 --> C3["llm_service.generate_continuation_streaming()"]
        C3 --> C4["StreamingResponse (SSE)\nor ApiResponse"]
    end

    subgraph "POST /ai/generate/stream"
        S1["InstructionGenerateRequest"] --> S2["compose_full_schema()"]
        S2 --> S3["build_instruction_system_prompt()"]
        S3 --> S4["generate_instruction_stream()"]
        S4 --> S5["StreamingResponse (SSE)\natomic JSON instructions"]
    end
```

Sources: [backend/app/api/endpoints/ai.py:135-358]()

### `/ai/generate` — Structured Generation

Used for card content generation. The endpoint:

1. Assembles a full JSON schema via `compose_full_schema` (merges card-type `$defs` with the submitted schema).
2. Optionally strips fields marked `x-ai-exclude` with `filter_schema_for_ai`.
3. Builds a dynamic Pydantic model using `build_model_from_json_schema`.
4. Loads and knowledge-injects the named prompt via `prompt_service.inject_knowledge`.
5. Calls `llm_service.generate_structured` with the composed system prompt and dynamic output type.
6. On success, emits `generate.finished` to trigger downstream workflows.

Key request fields from `GeneralAIRequest`: `input`, `llm_config_id`, `prompt_name`, `response_model_schema`, `exclude_ai_fields`, `max_tokens`, `temperature`, `timeout`.

Sources: [backend/app/api/endpoints/ai.py:135-210]()

### `/ai/generate/continuation` — Streaming Chapter Continuation

Used by the Chapter Editor for streaming prose generation. The endpoint:

1. Loads the system prompt by `prompt_name` and injects the knowledge base.
2. Calls `enrich_continuation_context_info` to auto-assemble a facts subgraph from the relation graph and merge it into `context_info`.
3. For streaming mode (`request.stream == True`): performs a quota pre-check with `llm_config_service.can_consume`, then streams tokens via `llm_service.generate_continuation_streaming` wrapped in an SSE `StreamingResponse`.
4. For non-streaming mode: collects all chunks and returns a single `ContinuationResponse`.
5. Emits `generate.finished` after streaming completes.

Sources: [backend/app/api/endpoints/ai.py:212-280](), [backend/app/services/ai/generation/continuation_context_service.py:45-80]()

### `/ai/generate/stream` — Instruction Stream Generation

Used for real-time card editing in the frontend's `InstructionExecutor`. The endpoint emits a stream of atomic JSON instructions rather than a single structured object. The endpoint:

1. Runs `compose_full_schema` on the submitted schema.
2. Loads and knowledge-injects the optional `prompt_template`.
3. Calls `build_instruction_system_prompt` to produce a system prompt that embeds both the card prompt and the instruction protocol specification.
4. Calls `generate_instruction_stream`, which yields SSE events of the form `data: {json}\n\n`.

See [Instruction Stream Generation](#4.3) for the full validation and auto-correction loop.

Sources: [backend/app/api/endpoints/ai.py:290-358]()

---

## ChatModel Factory Pattern

All three pathways ultimately construct a LangChain `ChatModel` instance through the single function `build_chat_model` in `backend/app/services/ai/core/chat_model_factory.py`. This function reads an `LLMConfig` record by its ID, selects the correct LangChain provider class, and instantiates it with the resolved API key, base URL, model name, and runtime parameters (`temperature`, `max_tokens`, `timeout`).

This indirection means that callers never reference a provider directly; swapping a config record changes the model used throughout all pathways.

**Invocation signatures (from `llm_service.py`):**

```
build_chat_model(
    session=session,
    llm_config_id=...,
    temperature=...,
    max_tokens=...,
    timeout=...,
)
```

For structured generation, the result is wrapped: `model.with_structured_output(output_type)`.  
For streaming generation, it is invoked as: `model.astream(messages)`.

Sources: [backend/app/services/ai/core/llm_service.py:124-132](), [backend/app/services/ai/core/llm_service.py:264-270]()

---

## Quota and Usage Tracking

Every LLM call goes through a two-phase accounting mechanism:

| Phase | Function | When |
|---|---|---|
| Pre-check | `precheck_quota(session, llm_config_id, input_tokens, need_calls)` | Before any LLM call |
| Record | `record_usage(session, llm_config_id, in_tokens, out_tokens, calls, aborted)` | After completion or on cancellation |

Token counts are estimated before the call with `calc_input_tokens(system_prompt, user_prompt)`, and output tokens are estimated after with `estimate_tokens(text)`.

If `precheck_quota` returns `(False, reason)`, the request raises a `ValueError` that the endpoint converts to an HTTP 400 response before any network call is made.

On `asyncio.CancelledError` (client disconnect during streaming), usage is still recorded with `aborted=True` to track partial consumption.

See [LLM Configuration](#4.1) for the `LLMConfig` fields that define token and call limits, and how usage resets are managed.

Sources: [backend/app/services/ai/core/llm_service.py:111-119](), [backend/app/services/ai/core/llm_service.py:145-162](), [backend/app/services/ai/core/llm_service.py:253-261](), [backend/app/services/ai/core/llm_service.py:305-314]()

---

## Event Integration

After every successful generation, the AI endpoints emit the `generate.finished` event via `emit_event` from `app.core`. This event carries:

- `session` — the current database session
- `card` — the `Card` instance being generated for (or `None` for continuations)
- `project_id` — the project the generation belongs to

Registered workflow listeners on `generate.finished` are thereby triggered automatically. See the [Workflow System](#7) for how event-driven workflows are registered and executed.

Sources: [backend/app/api/endpoints/ai.py:192-209](), [backend/app/api/endpoints/ai.py:253-258]()

---

## Data Flow Summary

**Structured generation call trace:**

```mermaid
sequenceDiagram
    participant FE as "Frontend"
    participant EP as "ai.py endpoint"
    participant PS as "prompt_service"
    participant LS as "llm_service.py"
    participant QM as "quota_manager.py"
    participant CF as "chat_model_factory.py"
    participant LLM as "LangChain ChatModel"

    FE->>EP: "POST /ai/generate (GeneralAIRequest)"
    EP->>PS: "get_prompt_by_name() + inject_knowledge()"
    EP->>LS: "generate_structured()"
    LS->>QM: "precheck_quota()"
    LS->>CF: "build_chat_model()"
    CF-->>LS: "ChatModel instance"
    LS->>LLM: "model.with_structured_output().ainvoke()"
    LLM-->>LS: "Pydantic model instance"
    LS->>QM: "record_usage()"
    LS-->>EP: "structured result"
    EP-->>FE: "ApiResponse(data=result)"
```

Sources: [backend/app/api/endpoints/ai.py:135-210](), [backend/app/services/ai/core/llm_service.py:96-191]()

---

# Page: LLM Configuration

# LLM Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/endpoints/llm_configs.py
- backend/app/schemas/llm_config.py
- backend/app/services/ai/assistant/assistant_service.py
- backend/app/services/ai/core/chat_model_factory.py
- backend/app/services/ai/workflow_agent/agent_service.py
- backend/app/services/llm_config_service.py
- frontend/src/renderer/src/api/setting.ts
- frontend/src/renderer/src/components/setting/AssistantSettings.vue
- frontend/src/renderer/src/components/setting/LLMConfigForm.vue
- frontend/src/renderer/src/components/setting/LLMConfigManager.vue
- frontend/src/renderer/src/composables/useAgentPreferences.ts

</details>



This page covers how NovelForge configures and manages LLM providers: the data model, backend service layer, REST API endpoints, quota and usage tracking, and the frontend components used to manage configurations. For how a configured LLM is actually invoked during content generation, see [Content Generation Endpoints](#4.2). For how it is used by the Inspiration Assistant, see [Inspiration Assistant](#4.4).

---

## Overview

Each LLM that NovelForge can call is represented by an `LLMConfig` database record. A single instance of NovelForge can hold multiple configs (e.g. different models, different providers, or different quota budgets for the same model). Any AI feature that calls an LLM accepts a `llm_config_id` parameter to select which config to use.

```mermaid
flowchart LR
    subgraph "Frontend"
        LLMConfigManager["LLMConfigManager.vue"]
        LLMConfigForm["LLMConfigForm.vue"]
    end
    subgraph "Backend API (router: /llm-configs)"
        llm_configs_py["llm_configs.py\n(APIRouter)"]
    end
    subgraph "Service Layer"
        llm_config_service["llm_config_service.py"]
    end
    subgraph "Database"
        LLMConfig_model["LLMConfig\n(SQLModel)"]
    end
    subgraph "AI Execution"
        chat_model_factory["chat_model_factory.py\nbuild_chat_model()"]
    end

    LLMConfigManager --> LLMConfigForm
    LLMConfigManager --> llm_configs_py
    LLMConfigForm --> llm_configs_py
    llm_configs_py --> llm_config_service
    llm_config_service --> LLMConfig_model
    chat_model_factory --> LLMConfig_model
```

Sources: [backend/app/api/endpoints/llm_configs.py:1-162](), [backend/app/services/llm_config_service.py:1-114](), [backend/app/services/ai/core/chat_model_factory.py:1-99](), [frontend/src/renderer/src/components/setting/LLMConfigManager.vue:1-202]()

---

## Data Model

The `LLMConfig` SQLModel class (referenced in [Data Models](#3.1)) is defined via the schema classes in `backend/app/schemas/llm_config.py`.

### `LLMConfigBase` Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `provider` | `str` | required | Provider identifier (see [Supported Providers](#providers)) |
| `display_name` | `str \| None` | `None` | Human-readable label; defaults to `model_name` if omitted |
| `model_name` | `str` | required | Model identifier passed to the provider API |
| `api_base` | `str \| None` | `None` | Custom base URL; only used by `openai_compatible` |
| `api_key` | `str \| None` | `None` | API key stored in the backend database |
| `token_limit` | `int \| None` | `-1` | Cumulative token budget (`-1` = unlimited) |
| `call_limit` | `int \| None` | `-1` | Maximum number of API calls (`-1` = unlimited) |
| `rpm_limit` | `int \| None` | `-1` | Rate limit in requests per minute (stored, not yet enforced at runtime) |
| `tpm_limit` | `int \| None` | `-1` | Rate limit in tokens per minute (stored, not yet enforced at runtime) |
| `used_tokens_input` | `int \| None` | `0` | Running total of estimated input tokens consumed |
| `used_tokens_output` | `int \| None` | `0` | Running total of estimated output tokens consumed |
| `used_calls` | `int \| None` | `0` | Running total of API calls made |

Sources: [backend/app/schemas/llm_config.py:1-47]()

### Schema Classes

| Class | Purpose |
|---|---|
| `LLMConfigBase` | Shared field definitions |
| `LLMConfigCreate` | Payload for `POST /llm-configs/`; inherits all base fields |
| `LLMConfigRead` | Response model; adds `id: int` |
| `LLMConfigUpdate` | Payload for `PUT /llm-configs/{id}`; all fields optional |
| `LLMConnectionTest` | Payload for `POST /llm-configs/test`; provider, model_name, optional api_base, api_key |
| `LLMGetModelsRequest` | Payload for `POST /llm-configs/get-models`; provider, optional api_base, api_key |

Sources: [backend/app/schemas/llm_config.py:1-47]()

---

## Supported Providers

The `provider` field determines which LangChain class is instantiated in `build_chat_model()`.

```mermaid
flowchart LR
    subgraph "provider value"
        OAC["\"openai_compatible\""]
        OA["\"openai\""]
        AN["\"anthropic\""]
        GO["\"google\""]
    end
    subgraph "LangChain class"
        CQ["ChatQwen\n(langchain_qwq)"]
        CO["ChatOpenAI\n(langchain_openai)"]
        CA["ChatAnthropic\n(langchain_anthropic)"]
        CG["ChatGoogleGenerativeAI\n(langchain_google_genai)"]
    end
    OAC --> CQ
    OA --> CO
    AN --> CA
    GO --> CG
```

Notes:
- `openai_compatible` uses `ChatQwen` rather than `ChatOpenAI` because it provides better support for reasoning/thinking modes on non-OpenAI-native endpoints. The `api_base` field must be set to point at the target endpoint.
- `openai` targets the official OpenAI endpoint and does not accept a custom `api_base`.
- `anthropic` supports an optional `thinking_enabled` parameter which sets `{"type": "enabled", "budget_tokens": 2048}`.
- `google` maps `max_tokens` to `max_output_tokens` internally, and maps `thinking_enabled` to `include_thoughts`.

Sources: [backend/app/services/ai/core/chat_model_factory.py:28-98](), [backend/app/api/endpoints/llm_configs.py:92-144]()

---

## ChatModel Factory

`build_chat_model()` in `backend/app/services/ai/core/chat_model_factory.py` is the single entry point for constructing a LangChain model instance from a stored config ID.

```
build_chat_model(session, llm_config_id, *, temperature, max_tokens, timeout, thinking_enabled)
```

Key behaviors:
- Loads `LLMConfig` via `llm_config_service.get_llm_config()`.
- Raises `ValueError` if the config does not exist or has no `api_key`.
- Normalizes `max_tokens = -1` to `None` before passing to the LangChain constructor, so callers can use `-1` as the conventional "no limit" sentinel.
- `thinking_enabled` is provider-specific: it sets `extra_body` for `openai_compatible`, a `thinking` dict for `anthropic`, and `include_thoughts` for `google`.

Sources: [backend/app/services/ai/core/chat_model_factory.py:18-98]()

---

## Backend Service Layer

`backend/app/services/llm_config_service.py` contains all database operations for `LLMConfig` records, including the quota and usage subsystem.

### CRUD Functions

| Function | Signature | Notes |
|---|---|---|
| `create_llm_config` | `(session, config_in: LLMConfigCreate) → LLMConfig` | Validates input via `model_validate` |
| `get_llm_configs` | `(session) → list[LLMConfig]` | Returns all records |
| `get_llm_config` | `(session, config_id) → LLMConfig \| None` | Single record by PK |
| `update_llm_config` | `(session, config_id, config_in: LLMConfigUpdate) → LLMConfig \| None` | Partial update via `exclude_unset` |
| `delete_llm_config` | `(session, config_id) → bool` | Returns `False` if not found |
| `copy_llm_config` | `(session, config_id) → LLMConfig \| None` | Deep copy; usage counters reset to 0; display name gets ` (副本)` suffix |

Sources: [backend/app/services/llm_config_service.py:6-43](), [backend/app/services/llm_config_service.py:86-113]()

### Quota and Usage Tracking

```mermaid
sequenceDiagram
    participant "AI Endpoint" as AE
    participant "can_consume()" as CC
    participant "LLMConfig (DB)" as DB
    participant "accumulate_usage()" as AU

    AE->>CC: check token_limit, call_limit
    CC->>DB: read used_tokens_input, used_tokens_output, used_calls
    CC-->>AE: (allowed: bool, reason: str)
    AE->>AE: invoke LLM
    AE->>AU: add_input_tokens, add_output_tokens, add_calls
    AU->>DB: increment counters and commit
```

- `can_consume(session, config_id, need_input_tokens, need_output_tokens, need_calls)` — checks whether the proposed consumption would exceed `token_limit` (sum of input + output) or `call_limit`. Returns `(True, "OK")` or `(False, reason)`. A limit of `-1` is treated as unlimited.
- `accumulate_usage(session, config_id, add_input_tokens, add_output_tokens, add_calls, aborted)` — increments the three counters unconditionally (aborted calls still count).
- `reset_usage(session, config_id)` — zeros all three counters and commits.

Token counting is an approximation: Chinese characters count as 1 token each, English words as 1, digits as 1, and non-whitespace symbols as 1. This is noted as a rough estimate in the UI tooltip.

Sources: [backend/app/services/llm_config_service.py:46-83](), [frontend/src/renderer/src/components/setting/LLMConfigManager.vue:22-38]()

---

## REST API Endpoints

All endpoints are mounted under `/llm-configs` in the main FastAPI application.

| Method | Path | Handler | Description |
|---|---|---|---|
| `POST` | `/llm-configs/` | `create_llm_config_endpoint` | Create a new config; `display_name` defaults to `model_name` if blank |
| `GET` | `/llm-configs/` | `get_llm_configs_endpoint` | List all configs |
| `PUT` | `/llm-configs/{config_id}` | `update_llm_config_endpoint` | Partial update |
| `DELETE` | `/llm-configs/{config_id}` | `delete_llm_config_endpoint` | Delete |
| `POST` | `/llm-configs/get-models` | `get_models_endpoint` | Fetch available model list from provider API |
| `POST` | `/llm-configs/test` | `test_llm_connection_endpoint` | Validate credentials by sending a minimal `ainvoke("ping")` |
| `POST` | `/llm-configs/{config_id}/reset-usage` | `reset_llm_usage` | Zero out usage counters |
| `POST` | `/llm-configs/{config_id}/copy` | `copy_llm_config_endpoint` | Duplicate a config |

### `GET /llm-configs/get-models`

For `openai_compatible` and `openai` providers, calls `{api_base}/models` with a Bearer token and extracts `data[].id`. For `google`, calls the Generative Language API `/v1beta/models` endpoint. Returns `HTTP 400` on failure. The result list is used by `LLMConfigForm` to populate the model name autocomplete.

### `POST /llm-configs/test`

Constructs a temporary LangChain model instance from the supplied `LLMConnectionTest` payload (never persisted) and calls `ainvoke("ping")`. Returns `200 Connection successful` or `HTTP 400` with the error message.

Sources: [backend/app/api/endpoints/llm_configs.py:13-162]()

---

## Frontend API Client

`frontend/src/renderer/src/api/setting.ts` exposes typed wrappers around all backend endpoints. All functions use the shared `request` axios client and return unwrapped response payloads.

| Function | Endpoint |
|---|---|
| `listLLMConfigs()` | `GET /llm-configs/` |
| `createLLMConfig(body)` | `POST /llm-configs/` |
| `updateLLMConfig(id, body)` | `PUT /llm-configs/{id}` |
| `deleteLLMConfig(id)` | `DELETE /llm-configs/{id}` |
| `testLLMConnection(body)` | `POST /llm-configs/test` |
| `getLLMModels(body)` | `POST /llm-configs/get-models` |
| `resetLLMUsage(id)` | `POST /llm-configs/{id}/reset-usage` |
| `copyLLMConfig(id)` | `POST /llm-configs/{id}/copy` |

The TypeScript types `LLMConfigRead`, `LLMConfigCreate`, `LLMConfigUpdate`, and `LLMConnectionTest` are generated from the OpenAPI schema and imported from `@renderer/types/generated`.

Sources: [frontend/src/renderer/src/api/setting.ts:29-69]()

---

## Frontend Components

### `LLMConfigManager.vue`

Displays all stored LLM configs in an `el-table`. Accessible from the Settings dialog (see [Prompt Workshop and Settings](#6.6)).

**Table columns:**

| Column | Field |
|---|---|
| Display Name | `display_name` |
| Provider | `provider` |
| Model Name | `model_name` |
| API Base | `api_base` (shown only for `openai_compatible`) |
| Token Limit | `token_limit` |
| Call Limit | `call_limit` |
| Used (input/output/calls) | `used_tokens_input` / `used_tokens_output` / `used_calls` |

Usage numbers ≥ 10,000 are formatted as `X.XXX 万`; ≥ 1,000,000 as `X.XXX 百万`. This formatting is handled by the `formatNumber()` function [frontend/src/renderer/src/components/setting/LLMConfigManager.vue:87-106]().

**Row actions:**

| Button | Action |
|---|---|
| Edit | Opens `LLMConfigForm` in edit mode |
| Copy | Calls `copyLLMConfig(id)`, reloads the list |
| Delete | Confirms via `ElMessageBox`, calls `deleteLLMConfig(id)` |
| Reset | Confirms via `ElMessageBox`, calls `resetLLMUsage(id)` |

The component exposes a `refresh` function via `defineExpose` so a parent component can trigger a reload programmatically.

Sources: [frontend/src/renderer/src/components/setting/LLMConfigManager.vue:1-202]()

### `LLMConfigForm.vue`

A form for creating or editing a single `LLMConfig`. Rendered inside an `el-dialog` launched by `LLMConfigManager`.

```mermaid
flowchart TD
    providerSelect["\"Provider\" el-select\n(openai_compatible, openai, google, anthropic)"]
    displayName["\"Display Name\" el-input"]
    apiBase["\"API Base\" el-input\n(disabled unless openai_compatible)"]
    apiKey["\"API Key\" el-input\n(type=password)"]
    modelName["\"Model Name\" el-autocomplete\n+ Fetch button"]
    tokenLimit["\"Token Limit\" el-input-number\n(-1 = unlimited)"]
    callLimit["\"Call Limit\" el-input-number\n(-1 = unlimited)"]
    actions["Save / Cancel / Test Connection"]

    providerSelect --> apiBase
    apiKey --> modelName
    modelName --> actions
```

**Fetch model list:** Clicking the Fetch button calls `getLLMModels()` with the current `provider`, `api_base`, and `api_key`. The returned list is stored in `fetchedModels` and wired into the `el-autocomplete` via `querySearch()`.

**Connection test:** The "Test Connection" button calls `testLLMConnection()` with the current form values. A success or error message is shown via `ElMessage`.

**Watcher:** When `provider` changes away from `openai_compatible`, `api_base` is automatically cleared.

Sources: [frontend/src/renderer/src/components/setting/LLMConfigForm.vue:1-220]()

---

# Page: Content Generation Endpoints

# Content Generation Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/endpoints/ai.py
- backend/app/services/ai/core/llm_service.py
- backend/app/services/ai/generation/continuation_context_service.py
- backend/run_backend.py
- frontend/src/renderer/src/api/ai.ts
- frontend/src/renderer/src/api/request.ts

</details>



This page documents the three primary AI content generation endpoints exposed by the NovelForge backend, all registered under the `/api/ai` router prefix. The endpoints covered are `POST /ai/generate`, `POST /ai/generate/continuation`, and `POST /ai/generate/stream`. Auxiliary endpoints on the same router (config-options, schema inspection, prompt rendering) are also described.

For details on the instruction-stream execution model and the frontend `InstructionExecutor`, see [4.3](#4.3). For LLM provider configuration and quota management, see [4.1](#4.1). For how context is assembled from the knowledge graph before a continuation request, see [5.2](#5.2).

---

## Router Registration

All endpoints in this page are defined in [backend/app/api/endpoints/ai.py]() and mounted on a single `APIRouter`. The FastAPI application registers this router at startup under the `/api/ai` prefix.

**Endpoint map**

| Method | Path | Function | Purpose |
|--------|------|----------|---------|
| `POST` | `/ai/generate` | `generate_ai_content` | Schema-driven structured generation |
| `POST` | `/ai/generate/continuation` | `generate_continuation` | Chapter prose continuation (stream or batch) |
| `POST` | `/ai/generate/stream` | `generate_with_instruction_stream` | Instruction-flow streaming for card editing |
| `GET` | `/ai/schemas` | `get_all_schemas` | Aggregate JSON schemas of built-in output models |
| `GET` | `/ai/content-models` | `get_content_models` | List names of built-in output models |
| `GET` | `/ai/config-options` | `get_ai_config_options` | LLM configs + prompts available for generation |
| `GET` | `/ai/prompts/render` | `render_prompt_with_knowledge` | Render a named prompt template with knowledge injection |

Sources: [backend/app/api/endpoints/ai.py:33-358]()

---

## Shared Concepts

Before describing each endpoint individually, several cross-cutting mechanisms apply to all generation paths.

### Prompt Loading and Knowledge Injection

Every endpoint resolves a named prompt via `prompt_service.get_prompt_by_name(session, name)` then calls `prompt_service.inject_knowledge(session, template)` to substitute `@`-DSL references and knowledge-base fragments into the raw template string before it is sent to the LLM. See [2.4](#2.4) for the `@`-DSL syntax.

### Schema Assembly

For the structured and stream endpoints, the caller supplies a `response_model_schema` (a JSON Schema dict). This is passed through `compose_full_schema(session, schema)` in `app.services.schema_service`, which resolves any `$ref` entries pointing to card-type-level `$defs`. The `/ai/generate` endpoint also optionally strips fields annotated with `x-ai-exclude` by calling `filter_schema_for_ai(composed)` when `exclude_ai_fields` is `True`.

### Quota Check

Every path that calls the LLM performs a quota precheck via `precheck_quota` (in `app.services.ai.core.quota_manager`). For streaming continuation, the precheck happens before the stream generator is returned to the client, so the error surfaces as a normal HTTP 400 rather than a mid-stream failure. Usage is recorded afterward by `record_usage`.

### `generate.finished` Event

All three generation endpoints emit the internal `generate.finished` event on successful completion using `emit_event("generate.finished", {...})`. This is the trigger used by the Workflow system to run `OnGenerateFinish` workflow hooks. See [7](#7) for workflow event handling.

Sources: [backend/app/api/endpoints/ai.py:135-210](), [backend/app/services/ai/core/llm_service.py:1-94]()

---

## `POST /ai/generate` — Structured Card Generation

**Function:** `generate_ai_content`

This endpoint is the general-purpose structured-output path. The frontend uses it when generating content for a card field (e.g., filling in a character sheet from a user prompt). The caller must supply a `response_model_schema` because the output shape is determined at request time, not statically.

### Request Schema — `GeneralAIRequest`

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `input` | `dict` | Yes | Must contain `input_text`; optionally `card_id` and `project_id` for event context |
| `llm_config_id` | `int` | Yes | ID of the `LLMConfig` record to use |
| `prompt_name` | `str` | Yes | Name of the prompt template to load |
| `response_model_schema` | `dict` | Yes | JSON Schema defining the expected output shape |
| `exclude_ai_fields` | `bool` | No | When `True`, strips `x-ai-exclude` fields from the schema |
| `deps` | `str` | No | Dependency string passed through to `llm_service` |
| `max_tokens` | `int` | No | Override token limit |
| `temperature` | `float` | No | Override temperature |
| `timeout` | `float` | No | Override timeout in seconds |

### Processing Flow

**Diagram: `generate_ai_content` call graph**

```mermaid
flowchart TD
    A["POST /ai/generate\n(generate_ai_content)"] --> B["validate required fields\ninput / llm_config_id / prompt_name\nresponse_model_schema"]
    B --> C["compose_full_schema(session, schema)\nresolves $refs from CardType $defs"]
    C --> D{"exclude_ai_fields?"}
    D -- "Yes" --> E["filter_schema_for_ai(composed)\nremoves x-ai-exclude fields"]
    D -- "No" --> F["use composed schema as-is"]
    E --> G["build_model_from_json_schema\n'DynamicResponseModel'"]
    F --> G
    G --> H["prompt_service.get_prompt_by_name\n(session, prompt_name)"]
    H --> I["prompt_service.inject_knowledge\n(session, template)"]
    I --> J["build system_prompt\n= template + JSON schema block"]
    J --> K["llm_service.generate_structured\n(structured output via LangChain)"]
    K --> L["emit_event('generate.finished', ...)"]
    L --> M["ApiResponse(data=result)"]
```

Sources: [backend/app/api/endpoints/ai.py:135-210]()

The system prompt sent to the LLM is composed as:

```
{rendered_prompt_template}

```json
{json_schema}
```
```

The LLM is then called with `llm_service.generate_structured`, which internally uses LangChain's `with_structured_output` to coerce the response into an instance of the dynamically built `DynamicResponseModel`. Up to `max_retries` (default 3) attempts are made with exponential backoff.

The `card_id` and `project_id` are extracted from the `input` dict post-generation solely to populate the `generate.finished` event payload. They are not used in prompt construction.

Sources: [backend/app/api/endpoints/ai.py:135-210](), [backend/app/services/ai/core/llm_service.py:96-191]()

---

## `POST /ai/generate/continuation` — Prose Continuation

**Function:** `generate_continuation`

This endpoint generates chapter-level prose. It supports both streaming (SSE) and non-streaming (JSON) response modes, controlled by the `stream` field in the request body.

### Request Schema — `ContinuationRequest`

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `prompt_name` | `str` | Yes | Name of the writing-style system prompt |
| `llm_config_id` | `int` | Yes | LLM config to use |
| `stream` | `bool` | No (default `False`) | Return SSE stream instead of JSON |
| `previous_content` | `str` | No | Existing chapter text to continue from |
| `context_info` | `str` | No | Pre-assembled context (characters, plot, etc.) |
| `participants` | `List[str]` | No | Character names — triggers auto facts-subgraph injection |
| `project_id` | `int` | No | Used for facts-subgraph assembly and event payload |
| `volume_number` | `int` | No | Used for facts-subgraph scoping |
| `chapter_number` | `int` | No | Used for facts-subgraph scoping |
| `temperature` | `float` | No | LLM temperature |
| `max_tokens` | `int` | No | Max output tokens |
| `timeout` | `float` | No | Timeout in seconds |
| `append_continuous_novel_directive` | `bool` | No | Appends a "continue writing" instruction to the user message |

### Context Enrichment

Before the LLM is invoked, `enrich_continuation_context_info(session, request)` is called. This function (in `continuation_context_service.py`) calls `assemble_context` with the participant list and chapter scope. The resulting `facts_subgraph` string is merged into `request.context_info` under a `【事实子图】` section header. If `participants` is empty or `project_id` is absent, this step is skipped.

### User Prompt Construction

`generate_continuation_streaming` in `llm_service.py` assembles the user-side message from up to four parts, in order:

1. `context_info` — prefixed with `【参考上下文】` if not already structured
2. `previous_content` — prefixed with `【已有章节内容】`
3. Word-count annotation (if `existing_word_count` is present)
4. A continuation directive (`【指令】`) when `append_continuous_novel_directive` is `True`

### Streaming vs. Non-Streaming

**Diagram: `generate_continuation` branching**

```mermaid
flowchart TD
    A["POST /ai/generate/continuation\n(generate_continuation)"] --> B["get_prompt_by_name + inject_knowledge"]
    B --> C["enrich_continuation_context_info\n(auto-assemble facts subgraph)"]
    C --> D{"request.stream?"}
    D -- "True" --> E["can_consume quota precheck\n(llm_config_service)"]
    E --> F["_stream_and_trigger async generator\ncalls llm_service.generate_continuation_streaming"]
    F --> G["wrap_sse_stream\nSSE: data: {content:...}"]
    G --> H["StreamingResponse\nmedia_type=text/event-stream"]
    H --> Z["emit_event('generate.finished') after last chunk"]
    D -- "False" --> I["llm_service.generate_continuation_streaming\ncollect all chunks"]
    I --> J["ApiResponse(data=ContinuationResponse(content=...))"]
    J --> Z
```

Sources: [backend/app/api/endpoints/ai.py:212-280](), [backend/app/services/ai/core/llm_service.py:194-331](), [backend/app/services/ai/generation/continuation_context_service.py:45-80]()

In streaming mode, the response body is an SSE stream. Each event has the shape:

```
data: {"content": "<text chunk>"}

```

The frontend's `generateContinuationStreaming` function in `frontend/src/renderer/src/api/ai.ts` reads the `content` field from each SSE payload.

Sources: [frontend/src/renderer/src/api/ai.ts:48-78]()

---

## `POST /ai/generate/stream` — Instruction-Flow Streaming

**Function:** `generate_with_instruction_stream`

This endpoint powers real-time card editing. Rather than returning a single structured object, it emits a stream of atomic JSON "instruction" events that the frontend's `InstructionExecutor` applies to the card UI incrementally. For full details on the instruction format and executor, see [4.3](#4.3).

### Request Schema — `InstructionGenerateRequest`

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `llm_config_id` | `int` | Yes | LLM config to use |
| `user_prompt` | `str` | Yes | User's editing instruction |
| `response_model_schema` | `dict` | Yes | Target card schema |
| `prompt_template` | `str` | No | Name of card-task prompt to prepend |
| `current_data` | `dict` | No | Current field values of the card |
| `conversation_context` | `list` | No | Prior conversation turns |
| `context_info` | `str` | No | External context string |
| `temperature` | `float` | No | Default `0.7` |
| `max_tokens` | `int` | No | Max output tokens |
| `timeout` | `float` | No | Default `150` seconds |

### Processing Flow

**Diagram: `generate_with_instruction_stream` pipeline**

```mermaid
flowchart TD
    A["POST /ai/generate/stream\n(generate_with_instruction_stream)"] --> B["compose_full_schema\n(session, request.response_model_schema)"]
    B --> C{"request.prompt_template\nprovided?"}
    C -- "Yes" --> D["get_prompt_by_name\n+ inject_knowledge\n=> card_prompt_content"]
    C -- "No" --> E["card_prompt_content = None"]
    D --> F["build_instruction_system_prompt\n(session, schema, card_prompt)"]
    E --> F
    F --> G["generate_instruction_stream\n(session, llm_config_id, user_prompt,\nsystem_prompt, schema, current_data,\nconversation_context, context_info)"]
    G --> H["SSE loop:\nyield 'data: json_event\\n\\n'\nfor each instruction event"]
    H --> I["StreamingResponse\nmedia_type=text/event-stream\nCache-Control: no-cache"]
```

Sources: [backend/app/api/endpoints/ai.py:290-358]()

The SSE events produced are typed instruction objects (e.g., `set_field`, `append_to_array`). Each event is serialized as:

```
data: {"type": "set_field", "field": "name", "value": "..."}

```

Error events use `{"type": "error", "text": "..."}`.

The response uses three headers to prevent buffering:

| Header | Value |
|--------|-------|
| `Cache-Control` | `no-cache` |
| `Connection` | `keep-alive` |
| `X-Accel-Buffering` | `no` |

Sources: [backend/app/api/endpoints/ai.py:350-358]()

---

## Auxiliary Endpoints

### `GET /ai/config-options`

Returns a combined payload used by the frontend generation dialogs.

```json
{
  "llm_configs": [{"id": 1, "display_name": "GPT-4o"}],
  "prompts": [{"id": 1, "name": "角色生成", "description": "...", "built_in": true}],
  "response_models": ["CharacterCard", "WorldSetting", "..."],
  "available_tasks": []
}
```

Sources: [backend/app/api/endpoints/ai.py:105-122]()

### `GET /ai/schemas`

Aggregates JSON schemas for all entries in `RESPONSE_MODEL_MAP` (from `app.schemas.response_registry`). Applies a post-processing fix to normalize the `CharacterCard.dynamic_info` property. Also injects schemas for `DynamicInfoItem`, `DynamicInfo`, and `UpdateDynamicInfo` so the frontend can resolve `$ref` entries.

Sources: [backend/app/api/endpoints/ai.py:39-97]()

### `GET /ai/prompts/render`

Accepts a `name` query parameter, loads the prompt template, runs `inject_knowledge`, and returns the rendered string. Useful for previewing a prompt before generation.

Sources: [backend/app/api/endpoints/ai.py:124-133]()

---

## End-to-End Generation Flow

The following diagram shows how the three endpoints relate to the core service layer and what happens after generation completes.

**Diagram: AI generation — endpoint to service mapping**

```mermaid
flowchart LR
    subgraph "API Layer\n(ai.py)"
        EP1["generate_ai_content\nPOST /ai/generate"]
        EP2["generate_continuation\nPOST /ai/generate/continuation"]
        EP3["generate_with_instruction_stream\nPOST /ai/generate/stream"]
    end

    subgraph "Service Layer"
        LS["llm_service.generate_structured\n(llm_service.py)"]
        LC["llm_service.generate_continuation_streaming\n(llm_service.py)"]
        GI["generate_instruction_stream\n(instruction_generator.py)"]
        CCS["enrich_continuation_context_info\n(continuation_context_service.py)"]
        PS["prompt_service.inject_knowledge"]
        SC["compose_full_schema\n(schema_service.py)"]
    end

    subgraph "Quota + Model"
        QM["precheck_quota / record_usage\n(quota_manager.py)"]
        CM["build_chat_model\n(chat_model_factory.py)"]
    end

    subgraph "Events"
        EV["emit_event('generate.finished')\n(app.core)"]
        WF["Workflow Engine\n(OnGenerateFinish hooks)"]
    end

    EP1 --> SC
    EP1 --> PS
    EP1 --> LS
    EP1 --> EV

    EP2 --> PS
    EP2 --> CCS
    EP2 --> LC
    EP2 --> EV

    EP3 --> SC
    EP3 --> PS
    EP3 --> GI

    LS --> QM
    LS --> CM
    LC --> QM
    LC --> CM
    GI --> CM

    EV --> WF
```

Sources: [backend/app/api/endpoints/ai.py:135-358](), [backend/app/services/ai/core/llm_service.py:1-332](), [backend/app/services/ai/generation/continuation_context_service.py:45-80]()

---

## Frontend Client Bindings

The frontend calls these endpoints through `aiHttpClient` (a `HttpClient` instance with a 300-second timeout, defined in `request.ts`) or through a direct SSE connection created by `createSSEStreamingRequest`.

| Frontend Function | Endpoint | Transport |
|-------------------|----------|-----------|
| `generateAIContent` | `POST /ai/generate` | JSON (axios) |
| `generateContinuation` | `POST /ai/generate/continuation` | JSON (axios) |
| `generateContinuationStreaming` | `POST /ai/generate/continuation` | SSE (`createSSEStreamingRequest`) |
| `getAIConfigOptions` | `GET /ai/config-options` | JSON (axios) |
| `renderPromptWithKnowledge` | `GET /ai/prompts/render` | JSON (axios) |

When `prompt_name` equals `'灵感对话'`, `generateContinuationStreaming` redirects the request to `/ai/assistant/chat` instead (see [4.4](#4.4)).

Sources: [frontend/src/renderer/src/api/ai.ts:1-78](), [frontend/src/renderer/src/api/request.ts:167-171]()

---

# Page: Instruction Stream Generation

# Instruction Stream Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/services/ai/core/react_text_agent.py
- backend/app/services/ai/generation/instruction_generator.py
- backend/app/services/ai/generation/structured_runtime.py
- frontend/src/renderer/src/components/cards/GenericCardEditor.vue
- frontend/src/renderer/src/components/panels/OutlinePanel.vue

</details>



This page covers the instruction-flow generation subsystem: the protocol by which the LLM emits a stream of atomic JSON instructions, how each instruction is parsed and validated in real time, the auto-correction retry loop, and how the frontend `InstructionExecutor` applies those instructions to update the card form live. For the broader AI system overview and quota management see [AI System](#4). For the standard (non-streaming) structured generation endpoints see [Content Generation Endpoints](#4.2). For the Card Editor UI that hosts this flow see [Card Editor and Dynamic Forms](#6.5).

---

## Overview

Standard structured generation requires the LLM to produce a complete JSON object in one shot. For complex, multi-field card schemas this is fragile: truncation, hallucination, or a single malformed field invalidates the entire response.

The instruction-stream approach instead asks the LLM to emit a sequence of small, atomic `set` and `append` operations—one per field—each of which is individually parsed, validated against the target schema, and applied to an accumulator. A `done` instruction terminates the sequence. Failed instructions are collected and fed back to the LLM as a correction request.

The backend core is `generate_instruction_stream` in [backend/app/services/ai/generation/instruction_generator.py](), and the frontend consumer is `InstructionExecutor` referenced in [frontend/src/renderer/src/components/cards/GenericCardEditor.vue:139]().

---

## Instruction Format

Each instruction is a JSON object with at minimum an `op` key. The LLM is prompted to emit one instruction per line (or as a self-contained JSON object).

| `op`     | Required fields | Effect |
|----------|-----------------|--------|
| `set`    | `path`, `value` | Set the field at the JSON-Pointer path to `value` |
| `append` | `path`, `value` | Append `value` to the array at the JSON-Pointer path |
| `done`   | _(none)_        | Signal that generation is complete; triggers final validation |

Paths follow JSON Pointer notation (e.g., `/title`, `/characters/0/name`).

```json
{"op": "set",    "path": "/title",      "value": "The Dragon's Keep"}
{"op": "append", "path": "/characters", "value": {"name": "Arya", "role": "protagonist"}}
{"op": "done"}
```

Sources: [backend/app/services/ai/generation/instruction_generator.py:295-305](), [frontend/src/renderer/src/components/cards/GenericCardEditor.vue:815-826]()

---

## Backend Architecture

**End-to-End Instruction Stream Flow**

```mermaid
sequenceDiagram
    participant GCE as "GenericCardEditor.vue"
    participant API as "generateWithInstructionStream (api/generation)"
    participant GIS as "generate_instruction_stream"
    participant SP as "build_instruction_system_prompt"
    participant LLM as "ChatModel.astream"
    participant IV as "validate_instruction"
    participant AI as "apply_instruction"
    participant FE as "InstructionExecutor"

    GCE->>API: "POST /ai/generate/instruction-stream"
    API->>GIS: "stream events (SSE)"
    GIS->>SP: "build system prompt with schema"
    SP-->>GIS: "system_prompt"
    GIS->>LLM: "astream(messages)"
    loop "per chunk"
        LLM-->>GIS: "text chunk"
        GIS->>GIS: "brace-count parser (try_parse_instruction)"
        GIS->>IV: "validate_instruction(instr, schema)"
        IV-->>GIS: "ok / ValueError"
        GIS->>AI: "apply_instruction(collected_data, instr)"
        GIS-->>API: "yield {type:instruction, instruction:...}"
    end
    GIS-->>API: "yield {type:done, final_data:...}"
    API-->>GCE: "onInstruction / onDone callbacks"
    GCE->>FE: "execute(instruction)"
    FE-->>GCE: "updated localData"
```

Sources: [backend/app/services/ai/generation/instruction_generator.py:46-100](), [backend/app/services/ai/generation/structured_runtime.py:52-76](), [frontend/src/renderer/src/components/cards/GenericCardEditor.vue:726-809]()

### System Prompt Construction

`generate_instruction_stream` calls `build_instruction_system_prompt` (from `app.services.ai.generation.prompt_builder`) to construct the system message. The prompt embeds the target JSON Schema and instructs the LLM to emit one instruction per field, completing with `{"op":"done"}`.

For the first turn, `build_user_task_prompt` constructs the initial human message combining `user_prompt`, `context_info`, and any `current_data`. For subsequent turns (continuation or retry), the existing conversation is replayed from `conversation_context`.

Sources: [backend/app/services/ai/generation/instruction_generator.py:113-141](), [backend/app/services/ai/generation/structured_runtime.py:52-56]()

### Streaming Parser

Because LLM output arrives in arbitrary-size chunks, the parser cannot rely on line boundaries for JSON objects. Instead it uses a character-level brace counter:

- `json_buffer` — accumulates characters belonging to the current JSON object.
- `brace_depth` — increments on `{`, decrements on `}`, while respecting string boundaries.
- `in_string` / `escape_next` — track whether the current character is inside a JSON string, so `{` and `}` inside string values do not affect depth.
- When `brace_depth` returns to `0`, a complete JSON object has been accumulated; `try_parse_instruction` is called on it.

`try_parse_instruction` filters for dicts containing an `op` key and performs a light cleanup pass (removing trailing commas) before returning `None` on failure.

Lines that contain no JSON object at `brace_depth == 0` are emitted as `{"type": "thinking", "text": ...}` events, representing the LLM's natural-language reasoning.

Sources: [backend/app/services/ai/generation/instruction_generator.py:184-291](), [backend/app/services/ai/generation/instruction_generator.py:673-747]()

---

## Auto-Validation and Correction Loop

Each successfully-parsed instruction is passed through `validate_instruction(instruction, schema)` and `apply_instruction(collected_data, instruction)` before being yielded. Failed instructions are appended to `failed_instructions` rather than immediately aborting the stream.

When the `done` instruction is received, a two-stage final check runs:

1. **Instruction error check** — are there any entries in `failed_instructions`?
2. **Pydantic completeness check** — does `DynamicModel(**collected_data)` validate?

If either check fails, the `done` is intercepted (not forwarded to the client), a structured `fix_prompt` is built that lists the exact errors and the current partial data, and the loop continues to the next attempt.

**Auto-Correction Retry State Machine**

```mermaid
stateDiagram-v2
    direction LR
    [*] --> "Generating"
    "Generating" --> "ParseInstruction": "text chunk"
    "ParseInstruction" --> "ValidateApply": "valid JSON with op"
    "ParseInstruction" --> "AccumulateErrors": "JSON parse fail"
    "ValidateApply" --> "Generating": "op != done"
    "ValidateApply" --> "FinalValidation": "op == done"
    "AccumulateErrors" --> "Generating": "failed_instructions < 5"
    "AccumulateErrors" --> "BreakStream": "failed_instructions >= 5"
    "FinalValidation" --> "YieldDone": "DynamicModel passes AND no failed_instructions"
    "FinalValidation" --> "BuildFixPrompt": "validation errors OR failed_instructions"
    "BuildFixPrompt" --> "Generating": "attempt < max_retry"
    "BuildFixPrompt" --> "YieldError": "attempt >= max_retry"
    "BreakStream" --> "BuildFixPrompt": "append feedback to messages"
    "YieldDone" --> [*]
    "YieldError" --> [*]
```

Sources: [backend/app/services/ai/generation/instruction_generator.py:152-170](), [backend/app/services/ai/generation/instruction_generator.py:305-370](), [backend/app/services/ai/generation/instruction_generator.py:449-510]()

### Retry Mechanics

| Parameter | Default | Effect |
|-----------|---------|--------|
| `max_retry` | `3` | Maximum generation attempts before emitting a terminal error event |
| Backoff | `min(2 ** attempt, 5)` seconds | Exponential backoff between retries (1 s, 2 s, 4 s …) |

On each retry, the LLM's previous output is appended to `messages` as an `AIMessage`, followed by a `HumanMessage` containing the fix prompt. This preserves full conversation history so the model understands what it already produced.

The fix prompt includes:
- The list of failed instructions and their error messages.
- The current `collected_data` as formatted JSON so the LLM knows which fields succeeded.
- An explicit instruction to output only corrective `set`/`append` instructions followed by `{"op":"done"}`.

Sources: [backend/app/services/ai/generation/instruction_generator.py:447-510](), [backend/app/services/ai/generation/instruction_generator.py:338-352]()

### Quota Tracking

Each attempt calls `precheck_quota` before streaming and `record_usage` in the `finally` block. Token counts use `estimate_tokens` for input (applied to the full message list) and the accumulated output text for output. The `track_stats` parameter (default `True`) can disable this for internal callers such as the structured runtime.

Sources: [backend/app/services/ai/generation/instruction_generator.py:158-171](), [backend/app/services/ai/generation/instruction_generator.py:650-662]()

---

## Event Stream Protocol

`generate_instruction_stream` is an `AsyncIterator[Dict[str, Any]]`. The frontend receives these events over SSE.

| Event `type` | Additional fields | When emitted |
|---|---|---|
| `thinking` | `text: str` | LLM output line with no JSON instruction |
| `instruction` | `instruction: dict` | Successfully validated and applied instruction |
| `warning` | `text: str` | Non-fatal validation failure or parse warning |
| `error` | `text: str` | Fatal error (quota exceeded, model failure, max retries reached) |
| `done` | `success: bool`, `message: str`, `final_data: dict` (optional) | Stream complete; `final_data` contains the Pydantic-validated result |

`final_data` is the output of `validated_model.model_dump(mode='json')`, which ensures default values injected by the schema are included.

Sources: [backend/app/services/ai/generation/instruction_generator.py:90-94](), [backend/app/services/ai/generation/instruction_generator.py:296-363]()

---

## Frontend Integration

**Frontend Component Relationships**

```mermaid
flowchart TD
    GCE["GenericCardEditor.vue"]
    IPD["InitialPromptDialog.vue"]
    GP["GenerationPanel.vue"]
    IE["InstructionExecutor (services/instructionExecutor)"]
    API["generateWithInstructionStream (api/generation)"]
    AC["AbortController"]

    GCE -->|"handleGenerateClick()"| IPD
    IPD -->|"emit confirm (userPrompt, useExistingContent)"| GCE
    GCE -->|"handleStartGeneration()"| IE
    GCE -->|"performGeneration()"| API
    API -->|"onInstruction callback"| GCE
    GCE -->|"execute(instruction)"| IE
    IE -->|"getData()"| GCE
    GCE -->|"localData / innerData updated"| GCE
    API -->|"onDone callback (finalData)"| GCE
    GCE -->|"finishGeneration()"| GP
    GCE -->|"abort()"| AC
    AC -->|"signal"| API
```

Sources: [frontend/src/renderer/src/components/cards/GenericCardEditor.vue:635-917]()

### `InstructionExecutor`

`InstructionExecutor` (imported from `@renderer/services/instructionExecutor`) is instantiated in `handleStartGeneration` with the initial data snapshot. It maintains an internal mutable data object. Its two primary methods are:

- `execute(instruction: Instruction)` — applies a `set` or `append` instruction to the internal data using the `path` field (JSON Pointer).
- `getData()` — returns the current accumulated data object.

After each `onInstruction` callback, `getData()` is cloned and written back to `localData.value` or `innerData.value` (depending on whether a `wrapperName` is present), causing the `ModelDrivenForm` to re-render with the partial data in real time.

Sources: [frontend/src/renderer/src/components/cards/GenericCardEditor.vue:745-765](), [frontend/src/renderer/src/components/cards/GenericCardEditor.vue:139]()

### Conversation Continuation

`conversationHistory` (`ref<ConversationMessage[]>`) stores the full conversation. When `handleContinueGeneration(userMessage)` is called (from the `GenerationPanel` "continue" action), the user message is appended to `conversationHistory` and `performGeneration` is re-invoked with `useExistingContent: true`. The current `InstructionExecutor` data is passed as `current_data`, so the backend resumes from the existing partial state.

Sources: [frontend/src/renderer/src/components/cards/GenericCardEditor.vue:855-893]()

### Abort Handling

Each call to `performGeneration` creates a new `AbortController`. Its `signal` is passed to `generateWithInstructionStream`. Closing the `GenerationPanel`, pausing, or stopping calls `currentAbortController.value.abort()`. The backend SSE connection is severed via the `asyncio.CancelledError` path, which still triggers the `finally` block for usage recording.

Sources: [frontend/src/renderer/src/components/cards/GenericCardEditor.vue:831-851](), [backend/app/services/ai/generation/instruction_generator.py:640-662]()

---

## Structured Runtime (Backend-Only Use)

`structured_runtime.py` wraps `generate_instruction_stream` for callers that need synchronous structured output (e.g., workflow nodes) rather than an SSE stream.

**Structured Runtime Call Graph**

```mermaid
flowchart TD
    Caller["Workflow node / internal caller"]
    GSVIFM["generate_structured_via_instruction_flow_model"]
    RIFWS["_run_instruction_flow_with_schema"]
    BISP["build_instruction_system_prompt"]
    GIS["generate_instruction_stream"]
    PV["output_type.model_validate(data)"]

    Caller -->|"output_type: Type[BaseModel]"| GSVIFM
    GSVIFM -->|"schema = output_type.model_json_schema()"| RIFWS
    GSVIFM --> BISP
    BISP -->|"system_prompt"| RIFWS
    RIFWS -->|"async for event"| GIS
    GIS -->|"done event: final_data"| RIFWS
    RIFWS -->|"data dict"| GSVIFM
    GSVIFM --> PV
    PV -->|"BaseModel instance"| Caller
```

`generate_structured_via_instruction_flow_model` accepts a `Type[BaseModel]` (`output_type`) rather than a raw schema dict, derives the schema from it via `model_json_schema`, runs the instruction flow, and then validates the resulting dict back into the Pydantic model. The `return_logs` flag optionally returns a `{"result": ..., "logs": [...]}` dict instead of the model directly.

`_run_instruction_flow_with_schema` is the lower-level entry point accepting a raw schema dict, used when the schema is not known as a Python type at call time (e.g., user-defined card schemas).

The `fail_soft` parameter causes both functions to return partial data using `model_construct` instead of raising on `ValidationError`, which is used in workflow contexts where partial output is preferable to a hard failure.

Sources: [backend/app/services/ai/generation/structured_runtime.py:23-116](), [backend/app/services/ai/generation/structured_runtime.py:119-209]()

---

# Page: Inspiration Assistant

# Inspiration Assistant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/endpoints/assistant.py
- backend/app/schemas/ai.py
- backend/app/services/ai/assistant/assistant_service.py
- backend/app/services/ai/core/chat_model_factory.py
- backend/app/services/ai/workflow_agent/agent_service.py
- frontend/src/renderer/src/components/assistants/AssistantPanel.vue
- frontend/src/renderer/src/components/setting/AssistantSettings.vue
- frontend/src/renderer/src/composables/useAgentPreferences.ts
- frontend/src/renderer/src/stores/useAssistantStore.ts
- frontend/src/renderer/src/views/IdeasHome.vue

</details>



This page documents the Inspiration Assistant end to end: the `AssistantPanel` Vue component, session management, streaming chat, injected card references, and the two operational modes (standard LangChain tool agent and React text protocol mode).

For the tools the assistant can invoke (`search_cards`, `create_card`, etc.) and the `AssistantDeps` injection pattern, see [Assistant Tools](#4.5). For LLM configuration and the `ChatModel` factory, see [LLM Configuration](#4.1). For the shared agent core functions (`stream_agent_with_tools`, `stream_chat_with_react_protocol`), see [Workflow Agent](#4.6), which shares the same core.

---

## Overview

The Inspiration Assistant is an interactive AI chat panel embedded in the Editor view. Users can ask questions about their project, request card creation or edits, and inject card content as context references—all through natural language. On the backend it runs as a streaming tool-calling agent; the frontend applies SSE events in real time.

| Layer | Key entity | Role |
|---|---|---|
| Frontend component | `AssistantPanel.vue` | Root panel: composer, message list, session UI |
| Pinia store | `useAssistantStore` | Cross-component state: injected refs, project tree, per-project history |
| Backend route | `POST /assistant/chat` | Accepts `AssistantChatRequest`, returns `text/event-stream` |
| Backend service | `generate_assistant_chat_streaming` | Selects standard or React agent mode |
| Schema | `AssistantChatRequest` | Pydantic model for all request fields |

---

## Component Architecture

**Figure: AssistantPanel component dependency graph**

```mermaid
graph TD
    AP["AssistantPanel.vue"] --> AML["AgentMessageList.vue"]
    AP --> AC["AgentComposer.vue"]
    AP --> useAssistantStore["useAssistantStore (Pinia)"]
    AP --> useAssistantSessionHistory["useAssistantSessionHistory"]
    AP --> useAssistantInjectionSelector["useAssistantInjectionSelector"]
    AP --> useAssistantRequestBuilder["useAssistantRequestBuilder"]
    AP --> useAssistantPreferences["useAssistantPreferences"]
    AP --> useMessageListScroll["useMessageListScroll"]
    AP --> useEnterToSend["useEnterToSend"]
    AP --> applyChunk["applyAssistantStreamChunk()"]
    AP --> genStream["generateContinuationStreaming() [api/ai]"]
    useAssistantStore --> LS["localStorage"]
    genStream --> chat["POST /assistant/chat"]
    chat --> svc["generate_assistant_chat_streaming()"]
```

Sources: [frontend/src/renderer/src/components/assistants/AssistantPanel.vue:218-240]()

---

## Frontend: AssistantPanel

### Props

| Prop | Type | Description |
|---|---|---|
| `resolvedContext` | `string` | Pre-rendered project context (shown in "Preview" popover) |
| `llmConfigId` | `number \| null` | Default LLM; user can override per-panel |
| `promptName` | `string \| null` | System prompt name (defaults to `'灵感对话'`) |
| `temperature` | `number \| null` | Sampling temperature |
| `max_tokens` | `number \| null` | Max output tokens |
| `timeout` | `number \| null` | Timeout in seconds |
| `effectiveSchema` | `any` | Active card schema, forwarded to request builder |
| `generationPromptName` | `string \| null` | Prompt name for rendering an injected card context via `renderPromptWithKnowledge` |
| `currentCardTitle` | `string \| null` | Displayed as a tag in the panel header |
| `currentCardContent` | `any` | Active card's content, forwarded to request builder |

Sources: [frontend/src/renderer/src/components/assistants/AssistantPanel.vue:238-239]()

### Emits

| Event | Payload | Description |
|---|---|---|
| `finalize` | `string` | Exports the last assistant message to the parent |
| `refresh-context` | — | Asks the parent to regenerate `resolvedContext` |
| `reset-selection` | — | Clears card selection in the parent |
| `jump-to-card` | `{ projectId, cardId }` | Navigates the editor to a specific card |

Sources: [frontend/src/renderer/src/components/assistants/AssistantPanel.vue:239]()

---

## Streaming Chat Flow

Sending a message calls `handleSend()`, which appends a user message to `messages`, then calls `startStreaming(targetIdx)`.

**Figure: Message send and streaming lifecycle**

```mermaid
sequenceDiagram
    participant User
    participant AP["AssistantPanel.vue"]
    participant genStream["generateContinuationStreaming()"]
    participant Backend["POST /assistant/chat (SSE)"]
    participant applyChunk["applyAssistantStreamChunk()"]

    User ->> AP: "keydown / send button"
    AP ->> AP: "handleSend(): push user msg"
    AP ->> AP: "startStreaming(targetIdx)"
    AP ->> genStream: "buildAssistantChatRequest() + thinking_enabled"
    genStream ->> Backend: "AssistantChatRequest (stream=true)"
    Backend -->> genStream: "SSE event chunks"
    genStream -->> AP: "chunk callback(chunk)"
    AP ->> applyChunk: "messages, targetIdx, chunk, reasoningBucketsOpen"
    applyChunk -->> AP: "mutates messages[targetIdx]"
    AP ->> AP: "saveCurrentSession() on done"
```

Sources: [frontend/src/renderer/src/components/assistants/AssistantPanel.vue:375-423]()

The `streamCtl` object returned by `generateContinuationStreaming` exposes a `cancel()` method. The send button switches to a stop button (`VideoPause` icon) while `isStreaming` is `true`. Pressing it calls `handleCancel()`, which invokes `streamCtl.cancel()` and clears any `toolsInProgress` markers.

### Tool Execution Feedback

When the stream finishes, `handleToolsExecuted(targetIdx, tools)` is called with every `tool_end` event's result. If any tool in `['create_card', 'modify_card_field', 'batch_create_cards', 'replace_field_text']` was executed, or if any result contains a `card_id`, `cardStore.fetchCards(projectId)` is triggered to refresh the card tree in the editor.

Sources: [frontend/src/renderer/src/components/assistants/AssistantPanel.vue:553-597]()

### Thinking Mode

A toggle switch (`useThinkingMode`) sends `thinking_enabled: true` in the request. The setting is persisted per project in `localStorage` under `nf:assistant:thinking:{projectId}`.

Reasoning content from the stream is placed in collapsible buckets tracked by `reasoningBucketsOpen` (`Record<string, boolean>`). Buckets are collapsed by default.

Sources: [frontend/src/renderer/src/components/assistants/AssistantPanel.vue:299-317]()

### LLM Override

Each project persists its last-selected model in `localStorage` at `nf:assistant:model:{projectId}`. On mount, the component restores this selection or falls back to the first available LLM config.

Sources: [frontend/src/renderer/src/components/assistants/AssistantPanel.vue:293-313, 529-550]()

### Regeneration Actions

| Action | Handler | Behaviour |
|---|---|---|
| Regenerate at index | `handleRegenerateAt(index)` | Slices `messages` to `index`, resets that message via `resetAssistantMessageForRegenerate`, re-streams |
| Copy message | `handleCopyAssistantAt(index)` | Writes `messages[index].content` to clipboard |
| Finalize | `handleFinalize()` | Emits last assistant content via `finalize` event |

Sources: [frontend/src/renderer/src/components/assistants/AssistantPanel.vue:461-518]()

---

## Session Management

`useAssistantSessionHistory` manages named sessions. Each session is an `AssistantChatSession`:

| Field | Type | Notes |
|---|---|---|
| `id` | `string` | `"session_{timestamp}_{random}"` |
| `projectId` | `number` | Scoped to a project |
| `title` | `string` | Defaults to `'新对话'` |
| `createdAt` | `number` | Unix ms |
| `updatedAt` | `number` | Unix ms |
| `messages` | `AssistantPanelMessage[]` | Full message history |

Sessions are persisted in `localStorage` and scoped per project. The history drawer (right-side `el-drawer`, 320 px) lists all sessions, allowing switching and deletion.

`saveCurrentSession()` is called on stream completion and debounced at 300 ms on every message content change. `createNewSession()` resets `currentSession` and clears `messages`.

Sources: [frontend/src/renderer/src/components/assistants/AssistantPanel.vue:258-288, 600-614]()

---

## Card Reference Injection

Users can inject card content from any project into the assistant's context. This is managed by the `useAssistantInjectionSelector` composable and `useAssistantStore.injectedRefs`.

**Figure: Card reference injection flow**

```mermaid
flowchart TD
    addBtn["\"添加引用\" button"] --> openSel["openInjectSelector()"]
    openSel --> dialog["el-dialog with el-tree (selectorVisible=true)"]
    dialog --> proj["el-select: selectorSourcePid"]
    proj --> loadCards["assistantStore.loadCardsForProject(pid)"]
    loadCards --> tree["el-tree (selectorTreeData)"]
    tree --> check["onTreeCheck(): selectorSelectedIds"]
    check --> confirm["confirmAddInjectedRefs()"]
    confirm --> store["assistantStore.addInjectedRefs(pid, pname, ids)"]
    store --> refs["injectedRefs: InjectRef[]"]
    refs --> builder["useAssistantRequestBuilder"]
    builder --> ctx["AssistantChatRequest.context_info"]
```

Sources: [frontend/src/renderer/src/components/assistants/AssistantPanel.vue:155-168, 341-358](), [frontend/src/renderer/src/stores/useAssistantStore.ts:81-103]()

Each `InjectRef` carries a `source` field (`'auto'` or `'manual'`). Manual refs are never downgraded. The store's `addAutoRef()` clears all existing auto refs before adding a new one, while `addInjectedRefDirect()` enforces the `manual > auto` precedence rule.

The chip strip in the composer toolbar displays up to `MAX_VISIBLE_REFS = 5` tags. An overflow button labeled `...({count})` opens a popover listing all refs.

Sources: [frontend/src/renderer/src/stores/useAssistantStore.ts:105-136](), [frontend/src/renderer/src/components/assistants/AssistantPanel.vue:304-309]()

---

## State Management: useAssistantStore

Defined in `frontend/src/renderer/src/stores/useAssistantStore.ts`, this Pinia store is the shared state hub for everything the assistant needs across components.

| State | Type | Description |
|---|---|---|
| `projects` | `ProjectRead[]` | All projects (for injection selector) |
| `cardsByProject` | `Record<number, CardRead[]>` | Cards per project (`shallowRef` for performance) |
| `injectedRefs` | `InjectRef[]` | Active injected card references |
| `activeCardContext` | `CardContextInfo \| null` | Currently open card metadata |
| `cardRegistry` | `Map<number, CardContextInfo>` | All recently accessed cards (up to 10 shown) |
| `projectCardTypes` | `string[]` | Available type names for current project |
| `projectStructure` | `ProjectStructureContext \| null` | Cached project tree + stats |
| `recentOperations` | `UserOperation[]` | Last 3 create/edit/delete/move operations |

### Project Structure Context

`buildProjectStructure()` assembles a `ProjectStructureContext` from the current card list. The `buildCardTreeText()` function recursively produces indented text like:

```
[Character] Alice {id:42 | 更新:05/10 ⭐当前}
│  ├─ [Note] Background {id:43 | 更新:05/09}
[Chapter] Chapter 1 {id:50 | 更新:05/11}
```

This tree is embedded into `context_info` so the LLM has a full picture of the project. The structure is cached in `localStorage` at `nf:{env}:assistant:structure:{projectId}`. Cache validity is checked by comparing `version` (equal to `cards.length`) against the live count.

Sources: [frontend/src/renderer/src/stores/useAssistantStore.ts:273-376]()

### Per-Project History

Conversation history is persisted in `localStorage` at `nf:{env}:assistant:history:{projectId}`. The `ENV_PREFIX` is `'development'` in dev and `'production'` in production to prevent key collisions when running both targets.

Sources: [frontend/src/renderer/src/stores/useAssistantStore.ts:44-52, 144-169]()

---

## Backend: API Endpoint

The assistant endpoint is `POST /assistant/chat` registered in `backend/app/api/endpoints/assistant.py`.

**Request model: `AssistantChatRequest`** (defined in `backend/app/schemas/ai.py`)

| Field | Type | Default | Description |
|---|---|---|---|
| `context_info` | `str` | required | Full project context (tree, history, card refs) |
| `user_prompt` | `str` | `""` | User's current input |
| `project_id` | `int` | required | Scopes all tool calls |
| `llm_config_id` | `int` | required | LLM to use |
| `prompt_name` | `str` | `"灵感对话"` | System prompt name loaded from DB |
| `temperature` | `float \| None` | `None` | Sampling temperature |
| `max_tokens` | `int \| None` | `None` | Max output tokens |
| `timeout` | `float \| None` | `None` | Request timeout (seconds) |
| `stream` | `bool` | `True` | Always `True` in practice |
| `thinking_enabled` | `bool \| None` | `None` | Enable model-side reasoning output |
| `context_summarization_enabled` | `bool \| None` | `None` | Enable sliding context summarization |
| `context_summarization_threshold` | `int \| None` | `None` | Token threshold for summary trigger |
| `react_mode_enabled` | `bool \| None` | `None` | Switch to React text protocol mode |

Sources: [backend/app/schemas/ai.py:30-51]()

System prompt loading logic: In React mode, the endpoint first looks for `{prompt_name}-React` in the database; if not found it falls back to `{prompt_name}`. In standard mode it always loads `{prompt_name}` directly.

Sources: [backend/app/api/endpoints/assistant.py:36-56]()

---

## Backend: Assistant Service

**Figure: Backend mode selection and agent dispatch**

```mermaid
flowchart TD
    entry["generate_assistant_chat_streaming()"] --> check{"react_mode_enabled?"}
    check -- "True" --> react["stream_chat_with_react()"]
    check -- "False" --> standard["stream_chat_with_tools()"]
    react --> reactcore["stream_chat_with_react_protocol() [core/react_text_agent.py]"]
    standard --> toolcore["stream_agent_with_tools() [core/tool_agent_stream.py]"]
    reactcore --> TOOL_REGISTRY["ASSISTANT_TOOL_REGISTRY"]
    reactcore --> TOOL_DESCS["ASSISTANT_TOOL_DESCRIPTIONS"]
    toolcore --> TOOLS["ASSISTANT_TOOLS (LangChain StructuredTool list)"]
    TOOL_REGISTRY --> deps["AssistantDeps(session, project_id)"]
    TOOLS --> deps
    deps --> set_assistant_deps["set_assistant_deps() [ContextVar]"]
```

Sources: [backend/app/services/ai/assistant/assistant_service.py:1-131]()

### Standard Mode (`stream_chat_with_tools`)

Uses LangChain's native function-calling via `stream_agent_with_tools`. The user message passed to the core agent is:

```
{context_info}

User: {user_prompt}
```

Defaults applied when request fields are absent:

| Parameter | Default |
|---|---|
| `temperature` | `0.6` |
| `max_tokens` | `16384` |
| `timeout` | `90` s |
| `max_tokens_before_summary` | `8192` tokens |

Sources: [backend/app/services/ai/assistant/assistant_service.py:57-95]()

### React Mode (`stream_chat_with_react`)

Passes `ASSISTANT_TOOL_REGISTRY` and `ASSISTANT_TOOL_DESCRIPTIONS` to `stream_chat_with_react_protocol`. The LLM emits tool calls as `<Action>{...}</Action>` tags in its text stream; the protocol layer parses and dispatches them. The loop is capped at `MAX_REACT_STEPS = 100`.

Sources: [backend/app/services/ai/assistant/assistant_service.py:31-54]()

### AssistantDeps

Both modes instantiate `AssistantDeps(session=session, project_id=request.project_id)` and inject it via `set_assistant_deps` (a `ContextVar` setter). This makes the database session and project scope available to all tool implementations without threading parameters through each function call.

Sources: [backend/app/services/ai/assistant/assistant_service.py:19-26, 36-37, 77-78]()

---

## Operational Mode Comparison

| Aspect | Standard (LangChain) | React Text Protocol |
|---|---|---|
| Tool dispatch | LangChain native function-calling | `<Action>{...}</Action>` XML tag parsing |
| Model compatibility | Requires function-calling support | Any chat-completion model |
| Core function | `stream_agent_with_tools` | `stream_chat_with_react_protocol` |
| Tool registry input | `ASSISTANT_TOOLS` (StructuredTool list) | `ASSISTANT_TOOL_REGISTRY` + `ASSISTANT_TOOL_DESCRIPTIONS` |
| Iteration cap | LangChain agent default | `MAX_REACT_STEPS = 100` |
| System prompt variant | `{prompt_name}` | `{prompt_name}-React` |
| Context summarization | Supported (`enable_summarization` flag) | Supported |

Sources: [backend/app/services/ai/assistant/assistant_service.py:57-131](), [backend/app/api/endpoints/assistant.py:36-56]()

---

## SSE Event Protocol

Both agent modes emit a stream of JSON objects. `applyAssistantStreamChunk` (in `useAssistantStreamMessageOps.ts`) processes each chunk and mutates `messages[targetIdx]`.

| Event `type` | Key `data` fields | Frontend action |
|---|---|---|
| `text` | `content: string` | Appended to `messages[targetIdx].content` |
| `reasoning` / `thinking` | `content: string` | Placed in a collapsible reasoning bucket |
| `tool_start` | `tool_name: string` | Sets `messages[targetIdx].toolsInProgress` |
| `tool_end` | `tool_name`, `result` | Calls `handleToolsExecuted()`; clears progress marker |
| `error` | `error: string` | Displays `ElMessage.error`; sets `isStreaming = false` |

Sources: [frontend/src/renderer/src/components/assistants/AssistantPanel.vue:388-422]()

---

## Settings: useAssistantPreferences

`useAssistantPreferences` is a re-export alias for `useAgentPreferences` defined in `frontend/src/renderer/src/composables/useAgentPreferences.ts`. It is a module-level singleton (refs are initialized once via an `ensureInitialized()` guard).

| Preference | `localStorage` key | Default |
|---|---|---|
| `contextSummaryEnabled` | `nf:agent:ctx_summary_enabled` | `false` |
| `contextSummaryThreshold` | `nf:agent:ctx_summary_threshold` | `4000` |
| `reactModeEnabled` | `nf:agent:react_mode_enabled` | `true` |
| `agentTemperature` | `nf:agent:temperature` | `0.6` |
| `agentMaxTokens` | `nf:agent:max_tokens` | `-1` (unlimited) |
| `agentTimeout` | `nf:agent:timeout` | `90` |

Legacy keys `nf:assistant:*` are read on first load and written in parallel with the primary keys on every change.

`AssistantSettings.vue` surfaces these as form controls in the Settings dialog. The component exposes temperature, max tokens, timeout, and the React mode toggle. The `max_tokens = -1` sentinel is normalized to `None` (not sent) by the `build_chat_model` factory on the backend.

Sources: [frontend/src/renderer/src/composables/useAgentPreferences.ts:1-204](), [frontend/src/renderer/src/components/setting/AssistantSettings.vue:1-142](), [backend/app/services/ai/core/chat_model_factory.py:43-44]()

---

# Page: Assistant Tools

# Assistant Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/services/ai/assistant/tools.py

</details>



This page documents the nine tools available to the AI assistant in NovelForge, their signatures, behaviors, and the shared infrastructure that connects them to the active session and project. For background on how the assistant session is managed and how these tools are invoked by the LLM agent, see the Inspiration Assistant page ([4.4](#4.4)). For the instruction validation mechanism used by the write tools, see the Instruction Stream Generation page ([4.3](#4.3)).

All tools reside in [backend/app/services/ai/assistant/tools.py]().

---

## Dependency Injection via `ContextVar`

Because LangChain tool functions are plain module-level callables, they have no natural way to receive per-request state (database session, project ID). NovelForge solves this with a Python `ContextVar`.

**`AssistantDeps`** [backend/app/services/ai/assistant/tools.py:26-33]() is a lightweight container holding the two pieces of per-request state every tool needs:

| Field | Type | Purpose |
|---|---|---|
| `session` | SQLAlchemy session | Database access |
| `project_id` | `int` | Scope all queries to the correct project |

**`_assistant_deps_var`** [backend/app/services/ai/assistant/tools.py:35-37]() is the `ContextVar` that stores the current `AssistantDeps`. Before the agent loop executes, the caller invokes `set_assistant_deps(deps)` [backend/app/services/ai/assistant/tools.py:40-43](), which binds the deps to the current async context. Every tool then calls the private `_get_deps()` [backend/app/services/ai/assistant/tools.py:46-54]() to retrieve them; if they are unset, a `RuntimeError` is raised immediately.

**Dependency flow diagram:**

```mermaid
flowchart TD
    A["AssistantPanel (Vue)"]
    B["/ai/assistant endpoint"]
    C["set_assistant_deps(deps)"]
    D["_assistant_deps_var: ContextVar[AssistantDeps]"]
    E["@tool function calls _get_deps()"]
    F["AssistantDeps.session"]
    G["AssistantDeps.project_id"]

    A -->|"HTTP POST"| B
    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
```

Sources: [backend/app/services/ai/assistant/tools.py:26-54]()

---

## Tool Registry

All tools are decorated with `@tool` from `langchain_core.tools` and collected into three module-level exports [backend/app/services/ai/assistant/tools.py:914-935]():

| Export | Type | Purpose |
|---|---|---|
| `ASSISTANT_TOOLS` | `list` | Ordered list of all tool callables, passed to the LangChain agent |
| `ASSISTANT_TOOL_REGISTRY` | `dict[str, tool]` | Name → tool mapping, used by the React-mode dispatcher |
| `ASSISTANT_TOOL_DESCRIPTIONS` | `dict[str, dict]` | Name → `{description, args}`, used to build system prompts |

**Tool registration diagram:**

```mermaid
flowchart LR
    subgraph "tools.py exports"
        T1["search_cards"]
        T2["create_card"]
        T3["update_card"]
        T4["modify_card_field"]
        T5["delete_card"]
        T6["move_card"]
        T7["replace_field_text"]
        T8["get_card_type_schema"]
        T9["get_card_content"]
    end

    T1 & T2 & T3 & T4 & T5 & T6 & T7 & T8 & T9 --> LIST["ASSISTANT_TOOLS (list)"]
    LIST --> REG["ASSISTANT_TOOL_REGISTRY (dict)"]
    LIST --> DESC["ASSISTANT_TOOL_DESCRIPTIONS (dict)"]
```

Sources: [backend/app/services/ai/assistant/tools.py:914-935]()

---

## Tool Reference

| Tool | Category | Destructive | Requires Confirmation |
|---|---|---|---|
| `search_cards` | Read | No | No |
| `get_card_content` | Read | No | No |
| `get_card_type_schema` | Read | No | No |
| `create_card` | Write | No | No (flags `needs_confirmation`) |
| `update_card` | Write | No | No (flags `needs_confirmation`) |
| `modify_card_field` | Write | No | No (flags `needs_confirmation`) |
| `replace_field_text` | Write | No | No |
| `delete_card` | Destructive | Yes | Optional (`skip_confirmation`) |
| `move_card` | Destructive | Yes | Optional (`skip_confirmation`) |

---

## Read Tools

### `search_cards`

[backend/app/services/ai/assistant/tools.py:102-151]()

Queries the database for cards in the current project. Both filter parameters are optional; providing neither returns the most recent `limit` cards.

**Parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `card_type` | `str \| None` | `None` | Filter by `CardType.name` |
| `title_keyword` | `str \| None` | `None` | Case-insensitive `ILIKE` match on `Card.title` |
| `limit` | `int` | `10` | Maximum results to return |

**Returns:** `{success, cards: [{id, title, type}], count}`

### `get_card_content`

[backend/app/services/ai/assistant/tools.py:482-538]()

Retrieves the full structured content of a single card by ID. Also returns parent card information if the card is nested.

**Parameters:**

| Parameter | Type | Description |
|---|---|---|
| `card_id` | `int` | Target card ID |

**Returns:** `{success, card_id, title, card_type, parent_id, parent_title?, parent_type?, content, created_at}`

### `get_card_type_schema`

[backend/app/services/ai/assistant/tools.py:431-479]()

Delegates to `get_card_type_schema_payload` from `app.services.ai.card_type_schema`. The assistant uses this when it needs to understand the structure of a card type before writing instructions. Unlike the internal `_get_card_type_schema` helper, this tool does **not** require a schema to be present (`require_schema=False`).

**Parameters:**

| Parameter | Type | Description |
|---|---|---|
| `card_type_name` | `str` | Name of the card type |

**Returns:** `{success, card_type, schema, description}`

---

## Write Tools and the Instruction Protocol

`create_card`, `update_card`, and `modify_card_field` all write card content using the same **instruction array** protocol from the instruction stream system (see [4.3](#4.3)). Each instruction is a dict with three keys:

| Key | Values | Description |
|---|---|---|
| `op` | `"set"`, `"append"` | Operation type |
| `path` | JSON Pointer string (e.g. `"/name"`) | Target field |
| `value` | Any | Value to set or append |

All three tools mark the card with `ai_modified = True`, `needs_confirmation = True`, and `last_modified_by = "ai"` after writing, placing it into the AI-modification confirmation state machine described in [2.1](#2.1).

**Instruction execution flow:**

```mermaid
flowchart TD
    A["@tool create_card / update_card / modify_card_field"]
    B["_get_card_type_schema(session, card_type_name)"]
    C["InstructionExecutor(schema, initial_data)"]
    D["executor.execute_batch(instructions)"]
    E{"result[success]?"}
    F["card.content = result[data]"]
    G["card.ai_modified = True\ncard.needs_confirmation = True\ncard.last_modified_by = 'ai'"]
    H["session.commit()"]
    I["Return success response\n(applied count)"]
    J["Return partial response\n(missing_fields list)"]

    A --> B
    B --> C
    C --> D
    D --> E
    E -->|"Yes"| F
    E -->|"No"| F
    F --> G
    G --> H
    H --> I
    H --> J
    E -->|"Yes"| I
    E -->|"No"| J
```

Sources: [backend/app/services/ai/assistant/tools.py:183-254](), [backend/app/services/ai/assistant/tools.py:257-335]()

### `create_card`

[backend/app/services/ai/assistant/tools.py:154-254]()

Creates a new `Card` row, then populates it using `InstructionExecutor`. The internal helper `_create_empty_card` [backend/app/services/ai/assistant/tools.py:75-91]() inserts the card with `content={}` and calls `session.flush()` to obtain the ID before instructions are applied.

**Parameters:**

| Parameter | Type | Description |
|---|---|---|
| `card_type` | `str` | Name of the target `CardType` |
| `title` | `str` | Card title |
| `instructions` | `List[Dict]` | Instruction array |
| `parent_card_id` | `int \| None` | Optional parent card |

**Returns:** `{success, card_id, card_title, card_type, message, applied, needs_confirmation}`. On partial success (missing required fields): additionally includes `missing_fields`, `current_data`, `failed`, `failed_instructions`.

> **Agent guidance embedded in docstring:** For complex cards, the LLM is instructed to create a skeleton with only core fields, then call `update_card` to fill the rest. This reduces instruction failure rates.

### `update_card`

[backend/app/services/ai/assistant/tools.py:338-389]()

Updates an existing card. Internally delegates to `_update_card_impl` [backend/app/services/ai/assistant/tools.py:257-335](), which loads the card's existing `content` as `initial_data` for the `InstructionExecutor`, preserving fields not touched by the current instruction set.

**Parameters:**

| Parameter | Type | Description |
|---|---|---|
| `card_id` | `int` | Target card ID |
| `instructions` | `List[Dict]` | Instruction array |

**Returns:** Same shape as `create_card`.

### `modify_card_field`

[backend/app/services/ai/assistant/tools.py:392-428]()

Convenience wrapper around `_update_card_impl`. Accepts a single field path (without a leading `/`) and a new value, constructs a single `{"op": "set", "path": ..., "value": ...}` instruction, and calls `_update_card_impl`. Intended for the common case of changing one field without building a full instruction array.

**Parameters:**

| Parameter | Type | Description |
|---|---|---|
| `card_id` | `int` | Target card ID |
| `field_path` | `str` | Field path without leading slash (e.g. `"name"`) |
| `new_value` | `Any` | New value |

### `replace_field_text`

[backend/app/services/ai/assistant/tools.py:541-641]()

Performs a targeted substring replacement inside a text field. Delegates to `CardService.replace_field_text` with `fuzzy_match=True`. The fuzzy mode allows the LLM to specify long text fragments as `"<first 10 chars>...<last 10 chars>"` rather than quoting the entire string verbatim.

**Parameters:**

| Parameter | Type | Description |
|---|---|---|
| `card_id` | `int` | Target card ID |
| `field_path` | `str` | Dot-notation field path (e.g. `"content"`) |
| `old_value` | `str` | Text to replace (exact or fuzzy pattern) |
| `new_value` | `str` | Replacement text |

**Returns:** `{success, card_title, replaced_count, message}`. On failure, the tool enriches the error with a context-specific suggestion (e.g. "call `get_card_content` first and copy the exact text").

Unlike `update_card`, `replace_field_text` does not go through `InstructionExecutor`; `CardService` handles the commit directly.

---

## Destructive Tools and the Confirmation Flow

`delete_card` and `move_card` can cause irreversible structural changes. Both implement a two-stage confirmation pattern via the `skip_confirmation` parameter.

**Confirmation flow:**

```mermaid
sequenceDiagram
    participant "LLM Agent" as LLM
    participant "delete_card / move_card" as Tool
    participant "ConfirmationRequest schema" as CR
    participant "User" as User

    LLM ->> Tool: "skip_confirmation=False"
    Tool ->> CR: "Build ConfirmationRequest"
    CR -->> LLM: "status=confirmation_required, message, data"
    LLM ->> User: "Show confirmation message"
    User ->> LLM: "Confirm"
    LLM ->> Tool: "skip_confirmation=True"
    Tool -->> LLM: "success=True, CardOperationResult"
```

The `ConfirmationRequest` and `CardOperationResult` data classes come from `app.schemas.tool_result` [backend/app/services/ai/assistant/tools.py:16-22]().

### `delete_card`

[backend/app/services/ai/assistant/tools.py:644-763]()

Deletes a card and all its direct children (one level only). Before executing, it counts child cards to include in the warning message.

**Parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `card_id` | `int` | — | Card to delete |
| `skip_confirmation` | `bool` | `False` | Skip the confirmation request stage |

**Confirmation-required response shape:** `{status: "confirmation_required", message, warning?, data: {card_id, card_title, card_type, child_count}}`

**Success response shape:** `{success: true, status: "success", message, card_id, card_title, data: {deleted_children}}`

### `move_card`

[backend/app/services/ai/assistant/tools.py:766-911]()

Changes a card's `parent_id`. Validates that the target parent exists in the same project and prevents circular references (cannot move a card under itself). Setting `new_parent_id=None` promotes the card to root level.

**Parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `card_id` | `int` | — | Card to move |
| `new_parent_id` | `int \| None` | `None` | New parent card ID, or `None` for root |
| `skip_confirmation` | `bool` | `False` | Skip the confirmation request stage |

**Confirmation-required response shape:** `{status: "confirmation_required", message, data: {card_id, card_title, from_parent, to_parent}}`

**Success response shape:** `{success: true, status: "success", message, card_id, card_title, data: {from_parent, to_parent}}`

---

## Internal Helpers

These functions are not exposed as tools; they are shared utilities called by the public tools.

| Helper | Signature | Purpose |
|---|---|---|
| `_get_deps()` | `() -> AssistantDeps` | Retrieve deps from `ContextVar`; raises `RuntimeError` if unset |
| `_get_card_type_schema()` | `(session, card_type_name) -> dict` | Fetch and validate a card type's JSON schema; raises `ValueError` on missing type or schema |
| `_create_empty_card()` | `(session, card_type_name, title, parent_card_id, project_id) -> Card` | Insert a `Card` with empty `content` and flush to get an ID |
| `_get_card_by_id()` | `(session, card_id, project_id) -> Card \| None` | Fetch a card, returning `None` if it does not belong to the project |
| `_update_card_impl()` | `(card_id, instructions) -> dict` | Shared implementation used by both `update_card` and `modify_card_field` |

Sources: [backend/app/services/ai/assistant/tools.py:46-99](), [backend/app/services/ai/assistant/tools.py:257-335]()

---

## Data Flow Summary

```mermaid
flowchart TD
    subgraph "Read Path"
        SR["search_cards"]
        GCC["get_card_content"]
        GCS["get_card_type_schema"]
        SR & GCC & GCS -->|"SELECT queries"| DB[("Card / CardType DB tables")]
    end

    subgraph "Write Path"
        CC["create_card"]
        UC["update_card"]
        MCF["modify_card_field"]
        RFT["replace_field_text"]
        IMPL["_update_card_impl()"]
        EXEC["InstructionExecutor.execute_batch()"]
        CS["CardService.replace_field_text()"]

        CC -->|"_create_empty_card + instructions"| EXEC
        UC --> IMPL
        MCF -->|"single instruction"| IMPL
        IMPL --> EXEC
        RFT --> CS
        EXEC -->|"card.content = result[data]"| DB
        CS -->|"commit"| DB
    end

    subgraph "Destructive Path"
        DC["delete_card"]
        MC["move_card"]
        CFR["ConfirmationRequest (tool_result schema)"]
        DC & MC -->|"skip_confirmation=False"| CFR
        DC & MC -->|"skip_confirmation=True"| DB
    end
```

Sources: [backend/app/services/ai/assistant/tools.py:102-151](), [backend/app/services/ai/assistant/tools.py:154-254](), [backend/app/services/ai/assistant/tools.py:257-389](), [backend/app/services/ai/assistant/tools.py:541-641](), [backend/app/services/ai/assistant/tools.py:644-911]()

---

# Page: Workflow Agent

# Workflow Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/endpoints/assistant.py
- backend/app/schemas/ai.py
- backend/app/services/ai/assistant/assistant_service.py
- backend/app/services/ai/core/chat_model_factory.py
- backend/app/services/ai/workflow_agent/agent_service.py
- frontend/src/renderer/src/components/setting/AssistantSettings.vue
- frontend/src/renderer/src/composables/useAgentPreferences.ts

</details>



This page covers the backend Workflow Agent: how it constructs its system prompt, how it executes tool-augmented chat to generate and modify workflow Python code, and its retry mechanism for failed patches. For the visual Workflow Studio frontend (the canvas and node library), see [7.1](#7.1). For the Inspiration Assistant, which shares the same underlying streaming infrastructure, see [4.4](#4.4).

---

## Purpose

The Workflow Agent is a specialized LLM agent that lets users describe workflow logic in natural language and have the agent produce or patch the corresponding Python workflow code. It is distinct from the general Inspiration Assistant in that it operates on a specific `workflow_id`, has a dedicated tool set (`wf_*` tools), and injects a live snapshot of all registered workflow node types into its system prompt.

---

## High-Level Architecture

**Diagram: Workflow Agent Request Flow**

```mermaid
flowchart TD
    FE["WorkflowStudio\n(Frontend)"]
    API["POST /workflow-agent/chat\n(FastAPI endpoint)"]
    SVC["generate_workflow_agent_chat_streaming\nagent_service.py"]
    PROMPT["get_workflow_agent_system_prompt()"]
    NODES["get_all_node_metadata()\nworkflow service"]
    APPEND["_append_node_briefs_to_prompt()"]
    HISTORY["history_messages\n(conversation context)"]
    UPROMPT["_build_user_prompt()"]
    MODE{"react_mode_enabled?"}
    TOOL["stream_agent_with_tools()\ntool_agent_stream.py"]
    REACT["stream_chat_with_react_protocol()\nreact_text_agent.py"]
    RETRY["Patch Validation\nRetry Loop"]
    TOOLS["WORKFLOW_AGENT_TOOLS\ntools.py"]
    SSE["SSE Event Stream"]

    FE -->|"WorkflowAgentChatRequest"| API
    API --> SVC
    SVC --> PROMPT
    PROMPT --> NODES
    NODES --> APPEND
    APPEND -->|"base_prompt + node_map"| SVC
    SVC --> UPROMPT
    SVC --> MODE
    MODE -->|"False"| TOOL
    MODE -->|"True"| REACT
    TOOL --- TOOLS
    REACT --- TOOLS
    TOOL --> RETRY
    REACT --> RETRY
    HISTORY --> TOOL
    HISTORY --> REACT
    RETRY --> SSE
    SSE --> FE
```

Sources: [backend/app/services/ai/workflow_agent/agent_service.py:1-285]()

---

## System Prompt Construction

The system prompt is assembled in two steps.

### Step 1 — Load from Database

`get_workflow_agent_system_prompt()` queries the `Prompt` table by name using `prompt_service.get_prompt_by_name()`.

| Mode | Prompt Name |
|---|---|
| Standard (tool mode) | `工作流智能体` |
| React text protocol | `工作流智能体-React` |

If `react_mode_enabled` is `True` and the React-specific prompt is not found, the function falls back to the standard prompt name. If neither exists, a `RuntimeError` is raised with instructions to run bootstrap or create the prompt manually.

### Step 2 — Append Node Brief Table

`_append_node_briefs_to_prompt()` calls `get_all_node_metadata()` from the workflow service and appends a structured node summary to the end of the system prompt. Each registered node type produces one line:

```
- {node_type} | {label} | {category} | {description}
```

This injection means the LLM already knows the full node inventory at the start of every conversation, and only needs to call `wf_get_node_metadata` when it requires field-level detail on a specific node.

**Diagram: System Prompt Assembly**

```mermaid
flowchart LR
    DB[("Prompt DB\n(name='工作流智能体')")]
    NM["get_all_node_metadata()"]
    BASE["base_prompt\n(raw template string)"]
    BRIEF["node_map\n(sorted by category+type)"]
    FINAL["final system prompt\nbase_prompt + node_map section"]

    DB -->|"prompt.template.strip()"| BASE
    NM -->|"NodeMetadata items"| BRIEF
    BASE --> FINAL
    BRIEF --> FINAL
```

Sources: [backend/app/services/ai/workflow_agent/agent_service.py:29-60](), [backend/app/services/ai/workflow_agent/agent_service.py:65-100]()

---

## Request Schema

The agent receives a `WorkflowAgentChatRequest` (defined in `app/schemas/workflow_agent`). `_build_user_prompt()` serializes it into a structured text block sent as the user turn.

| Field | Type | Description |
|---|---|---|
| `workflow_id` | `int` | Target workflow to generate/modify |
| `mode` | enum | Workflow operation mode |
| `conversation_id` | `str \| None` | Conversation tracking ID |
| `user_prompt` | `str` | Natural language instruction from user |
| `pending_code` | `str \| None` | Unapplied patch candidate; agent is instructed to prefer modifying this over re-reading the DB |
| `history_messages` | `list` | Previous conversation turns |
| `llm_config_id` | `int` | Which LLM config to use |
| `temperature` | `float \| None` | Default: `0.4` |
| `max_tokens` | `int \| None` | Default: `16384` |
| `timeout` | `float \| None` | Default: `90` |
| `thinking_enabled` | `bool \| None` | Enable extended reasoning on supported models |
| `react_mode_enabled` | `bool \| None` | Switch to React text protocol mode |

The `pending_code` field is particularly important: if present, the user prompt is extended with a block reminding the agent to prioritize modifying the pending patch rather than re-reading current code from the database.

Sources: [backend/app/services/ai/workflow_agent/agent_service.py:103-121]()

---

## Execution Modes

`stream_workflow_agent_chat()` selects one of two backend execution paths based on `react_mode_enabled`.

**Diagram: Dual-Mode Execution**

```mermaid
flowchart TD
    REQ["WorkflowAgentChatRequest"]
    CHECK{"react_mode_enabled"}
    TMODE["_run_tool_mode_once()\nstream_agent_with_tools()"]
    RMODE["_run_react_mode_once()\nstream_chat_with_react_protocol()"]
    DEPS["WorkflowAgentDeps\n(session, workflow_id)"]
    TDEPS["set_workflow_agent_deps"]
    TOOLS["WORKFLOW_AGENT_TOOLS\n(LangChain StructuredTool list)"]
    TREG["WORKFLOW_AGENT_TOOL_REGISTRY\n(name → callable dict)"]
    TDESC["WORKFLOW_AGENT_TOOL_DESCRIPTIONS\n(text descriptions for React prompt)"]

    REQ --> CHECK
    CHECK -->|"False"| TMODE
    CHECK -->|"True"| RMODE
    TMODE --> DEPS
    RMODE --> DEPS
    DEPS --> TDEPS
    TMODE --> TOOLS
    RMODE --> TREG
    RMODE --> TDESC
```

### Standard Tool Mode

Delegates to `stream_agent_with_tools()` from `app.services.ai.core.tool_agent_stream`. The agent uses LangChain's native function/tool calling. The `WorkflowAgentDeps` context object is injected via `set_workflow_agent_deps` so tools can access the session and `workflow_id`.

Key call parameters:
- `temperature`: `0.4` (default; lower than the assistant's `0.6` to produce more deterministic code)
- `enable_summarization`: always `False` (conversation history is managed externally)

### React Text Protocol Mode

Delegates to `stream_chat_with_react_protocol()` from `app.services.ai.core.react_text_agent`. In this mode, the LLM outputs tool-call instructions as inline XML tags (`<Action>{...}</Action>`), which the runtime parses and dispatches. This mode supports models that do not natively support function calling. Maximum steps: `100`.

Sources: [backend/app/services/ai/workflow_agent/agent_service.py:144-201]()

---

## Patch Validation and Retry Logic

After each run, `stream_workflow_agent_chat()` inspects `tool_end` events to detect whether a patch tool was called and whether it succeeded.

**Diagram: Retry State Machine**

```mermaid
stateDiagram-v2
    [*] --> RunOnce: "start attempt"
    RunOnce --> CheckPatch: "tool_end event received"
    CheckPatch --> PatchOK: "is_valid=True or success=True"
    CheckPatch --> PatchFailed: "is_valid=False or error present"
    PatchOK --> Done: "break"
    RunOnce --> NoPatch: "no wf_apply_patch or wf_replace_code called"
    NoPatch --> Done: "break (no retry needed)"
    PatchFailed --> CheckRetries: "attempt < MAX_VALIDATE_RETRIES?"
    CheckRetries --> RunOnce: "yes → rebuild prompt with error hint"
    CheckRetries --> Done: "no → log warning, break"
    Done --> [*]
```

The monitored tools are `wf_apply_patch` and `wf_replace_code`. The result dict from these tools is checked in priority order:

1. `validation.is_valid` (boolean field in a nested `validation` dict)
2. `success` (top-level boolean)
3. `error` (top-level string; presence means failure)

If a retry is triggered, the new user prompt is:

> "上一次补丁未通过校验，请继续修复并再次调用工具生成可通过校验的补丁。\n失败原因：{validation_errors}"

> **Note:** `WORKFLOW_AGENT_MAX_VALIDATE_RETRIES = 0`, meaning automatic retries are currently disabled. The retry scaffold is in place for future use.

Sources: [backend/app/services/ai/workflow_agent/agent_service.py:200-263]()

---

## Tool Set

The Workflow Agent's tools are defined in `backend/app/services/ai/workflow_agent/tools.py` and are separate from the Inspiration Assistant's tools. They are registered in three parallel structures:

| Symbol | Type | Used by |
|---|---|---|
| `WORKFLOW_AGENT_TOOLS` | `list[StructuredTool]` | Standard tool mode |
| `WORKFLOW_AGENT_TOOL_REGISTRY` | `dict[str, callable]` | React text protocol mode |
| `WORKFLOW_AGENT_TOOL_DESCRIPTIONS` | `str` | React system prompt injection |

Known tools referenced in agent logic:

| Tool Name | Purpose |
|---|---|
| `wf_apply_patch` | Apply a diff/patch to the workflow's Python code |
| `wf_replace_code` | Replace the full workflow code |
| `wf_get_node_metadata` | Fetch field-level detail for a specific node type |

Context is made available to tools through `WorkflowAgentDeps`, a dataclass holding `session` and `workflow_id`, injected via the `set_workflow_agent_deps` context variable setter before each run.

Sources: [backend/app/services/ai/workflow_agent/agent_service.py:14-21](), [backend/app/services/ai/workflow_agent/agent_service.py:130-198]()

---

## Top-Level Streaming Entry Point

`generate_workflow_agent_chat_streaming()` is the outermost function, called by the API endpoint. It wraps `stream_workflow_agent_chat()` and serializes each event dict to a JSON string.

Error handling:
- `asyncio.CancelledError` is silently caught and the generator returns cleanly.
- All other exceptions emit a `{"type": "error", "data": {"error": "..."}}` event and then return (the error is not re-raised, unlike the assistant service).

Sources: [backend/app/services/ai/workflow_agent/agent_service.py:265-284]()

---

## Frontend Configuration

Agent preferences are persisted to `localStorage` by the `useAgentPreferences` composable (`frontend/src/renderer/src/composables/useAgentPreferences.ts`). The Workflow Agent and Inspiration Assistant share these settings.

| Preference | Storage Key | Default |
|---|---|---|
| React mode enabled | `nf:agent:react_mode_enabled` | `true` |
| Temperature | `nf:agent:temperature` | `0.6` |
| Max tokens | `nf:agent:max_tokens` | `-1` (unlimited) |
| Timeout (seconds) | `nf:agent:timeout` | `90` |
| Context summary enabled | `nf:agent:ctx_summary_enabled` | `false` |
| Context summary threshold | `nf:agent:ctx_summary_threshold` | `4000` |

Legacy keys (`nf:assistant:*`) are read as fallback and written in parallel for backward compatibility.

The `AssistantSettings.vue` component exposes these settings in the Settings dialog under "Agent 设置". Note that `reactModeEnabled` defaults to `true` for the Workflow Agent, whereas the Inspiration Assistant also reads from this shared setting.

A value of `-1` for `agentMaxTokens` is treated as "no limit" — the `build_chat_model()` factory in `chat_model_factory.py` normalizes `-1` to `None` before constructing the LangChain model instance.

Sources: [frontend/src/renderer/src/composables/useAgentPreferences.ts:1-204](), [frontend/src/renderer/src/components/setting/AssistantSettings.vue:1-142](), [backend/app/services/ai/core/chat_model_factory.py:42-44]()

---

# Page: Knowledge Graph and Context

# Knowledge Graph and Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/.env.example
- backend/app/api/endpoints/relation_graph.py
- backend/app/schemas/relation_extract.py
- backend/app/schemas/relation_graph.py
- backend/app/services/relation_graph_service.py

</details>



This section covers how NovelForge tracks named entities and their relationships across a project, and how that accumulated knowledge is surfaced as context during AI generation tasks. The two subsystems involved are the **Relation Graph** (storing and querying entity relationships) and **Context Assembly** (selecting and formatting relationship data for injection into AI prompts).

- For the detailed Relation Graph data model, API, and frontend panel, see [Relation Graph](#5.1).
- For how context is assembled and injected into AI generation requests, see [Context Assembly](#5.2).
- For the `@DSL` syntax that injects card data into prompts, see [Context Injection](#2.4).

---

## Purpose

Long-form fiction accumulates complex networks of relationships between characters, organizations, and locations. NovelForge addresses this in two ways:

1. **Relation Graph** – A persistent, structured store of entity-to-entity relationships, populated automatically during chapter editing (via LLM extraction) or manually via the UI. Each relationship records a type, a stance, addressing terms, and recent event evidence.
2. **Context Assembly** – At generation time, relevant relationships (a "facts subgraph") are queried and formatted as text, then injected alongside the user's prompt so the LLM is aware of the current state of entity relationships.

---

## System Overview

**Diagram: Knowledge Graph subsystem — code-level components**

```mermaid
flowchart TD
    ChapterEditor["ChapterEditor\n(CodeMirrorEditor.vue)"]
    RelationExtract["Relation Extraction\n(LLM structured output\nRelationExtraction schema)"]
    RelationGraphAPI["Relation Graph API\nbackend/app/api/endpoints/relation_graph.py"]
    RelationGraphService["RelationGraphService\nbackend/app/services/relation_graph_service.py"]
    KGProvider["KnowledgeGraphProvider\nbackend/app/services/kg_provider.py"]
    SQLiteBackend["SQLite backend\n(get_provider() → sqlite)"]
    Neo4jBackend["Neo4j backend\n(get_provider() → neo4j)"]
    ContextAssembly["Context Assembly API\n/ai/context/assemble"]
    AIGenerate["AI Generation\n/ai/generate, /ai/generate/continuation"]
    RelationGraphPanel["RelationGraphPanel.vue\n(manual edit / import / export)"]

    ChapterEditor -->|"extract relations on save"| RelationExtract
    RelationExtract -->|"POST /relation-graph/batch/create"| RelationGraphAPI
    RelationGraphPanel -->|"CRUD, batch ops, import/export"| RelationGraphAPI
    RelationGraphAPI --> RelationGraphService
    RelationGraphService --> KGProvider
    KGProvider --> SQLiteBackend
    KGProvider --> Neo4jBackend
    ContextAssembly -->|"queries facts subgraph"| KGProvider
    ContextAssembly -->|"returns formatted context"| AIGenerate
```

Sources: [backend/app/api/endpoints/relation_graph.py:1-118](), [backend/app/services/relation_graph_service.py:1-40](), [backend/.env.example:1-27]()

---

## Provider Abstraction

The backend decouples relation storage from the storage engine via the `KnowledgeGraphProvider` interface in `backend/app/services/kg_provider.py`. The active provider is selected at startup from the `KNOWLEDGE_GRAPH_PROVIDER` environment variable.

| Value | Backend | Notes |
|---|---|---|
| `sqlite` | SQLite via SQLModel | Default; uses the same DB file as the rest of the app |
| `neo4j` | Neo4j graph database | Requires `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD` |

The factory function `get_provider()` returns the appropriate implementation. `RelationGraphService` accepts an optional `graph_provider` argument; if omitted, it calls `get_provider()` automatically ([backend/app/services/relation_graph_service.py:36-38]()).

---

## Relation Data Model

**Diagram: Core relation schemas and their fields**

```mermaid
erDiagram
    RelationItem {
        string a "Entity A name"
        string b "Entity B name"
        RelationKind kind "Relation type (Chinese literal)"
        string description "Free-text description"
        string a_to_b_addressing "How A addresses B"
        string b_to_a_addressing "How B addresses A"
        list recent_dialogues "Recent dialogue snippets"
        list recent_event_summaries "RecentEventSummary list"
        RelationStance stance "友好 / 中立 / 敌意"
    }
    RecentEventSummary {
        string summary "One-sentence event summary"
        int volume_number "Volume (optional)"
        int chapter_number "Chapter (optional)"
    }
    RelationItem ||--o{ RecentEventSummary : "recent_event_summaries"
    RelationGraphRecord {
        string source
        string target
        string kind_en "English key"
        RelationKind kind_cn "Chinese label"
        string fact "Fact description"
        string a_to_b_addressing
        string b_to_a_addressing
        list recent_dialogues
        list recent_event_summaries
        RelationStance stance
        string updated_at
    }
```

Sources: [backend/app/schemas/relation_extract.py:53-75](), [backend/app/schemas/relation_graph.py:40-52]()

### Relation Kinds

`RelationKind` is a string literal type defined in [backend/app/schemas/relation_extract.py:9-18](). All kinds are stored and exposed via a bilingual mapping (`CN_TO_EN_KIND` / `EN_TO_CN_KIND`).

| Category | Chinese Labels | English Keys |
|---|---|---|
| Character–Character | 同盟, 队友, 同门, 敌对, 亲属, 师徒, 对手, 伙伴, 上级, 下属, 指导 | ally, team, fellow, enemy, family, mentor, rival, partner, superior, subordinate, guide |
| Character–Organization | 隶属, 成员, 领导, 创立 | member_of, member, lead, found |
| Organization–Location | 控制, 位于 | control, locate_in |
| General | 影响, 克制, 关于, 其他 | influence, counter, about, other |

Sources: [backend/app/schemas/relation_extract.py:23-50]()

### Relation Stances

`RelationStance` is one of three values: `友好` (friendly), `中立` (neutral), `敌意` (hostile). Stances can be set per relation and used as a filter in queries.

Sources: [backend/app/schemas/relation_extract.py:19-20]()

---

## Relation Graph Service Layer

`RelationGraphService` ([backend/app/services/relation_graph_service.py:35-319]()) is the single service class that mediates between API endpoints and the storage provider. It handles:

- **Kind resolution** – `_resolve_kind_en` and `_resolve_kind_cn` translate between Chinese and English kind labels, accepting either form as input.
- **Provider normalization** – `_to_provider_relation` converts `RelationGraphInput` into a flat dict the provider can store.
- **Record hydration** – `_to_record` maps provider dict rows back to typed `RelationGraphRecord` Pydantic objects.
- **Import/Export** – JSON and CSV formats are both supported; import tracks created-vs-updated counts per row.

**Diagram: RelationGraphService operation flow**

```mermaid
sequenceDiagram
    participant API as "relation_graph.py\n(FastAPI router)"
    participant SVC as "RelationGraphService"
    participant KGP as "KnowledgeGraphProvider"
    participant DB as "SQLite / Neo4j"

    API->>SVC: "upsert_relation(req)"
    SVC->>SVC: "_resolve_kind_en(relation)"
    SVC->>SVC: "_to_provider_relation(relation)"
    SVC->>KGP: "upsert_relation(project_id, payload)"
    KGP->>DB: "INSERT OR REPLACE ..."
    DB-->>KGP: "row dict"
    KGP-->>SVC: "row dict"
    SVC->>SVC: "_to_record(row)"
    SVC-->>API: "RelationGraphRecord"
```

Sources: [backend/app/services/relation_graph_service.py:49-118]()

---

## API Endpoints

All endpoints are mounted under a shared router in [backend/app/api/endpoints/relation_graph.py:1-118]().

| Method | Path | Schema In | Schema Out | Notes |
|---|---|---|---|---|
| GET | `/meta` | — | `RelationGraphMetaResponse` | All kind options and stance values |
| POST | `/list` | `RelationGraphListRequest` | `RelationGraphListResponse` | Paginated; filters by keyword, kinds, stances |
| POST | `/upsert` | `RelationGraphUpsertRequest` | `RelationGraphRecord` | Create or update single relation |
| POST | `/delete` | `RelationGraphDeleteRequest` | `RelationGraphWriteResponse` | Delete by (source, target, kind_en) |
| POST | `/batch/delete` | `RelationGraphBatchDeleteRequest` | `RelationGraphWriteResponse` | Delete multiple relations |
| POST | `/batch/update-kind` | `RelationGraphBatchUpdateKindRequest` | `RelationGraphWriteResponse` | Re-categorize selected relations |
| POST | `/batch/update-stance` | `RelationGraphBatchUpdateStanceRequest` | `RelationGraphWriteResponse` | Update stance on selected relations |
| POST | `/batch/append-events` | `RelationGraphBatchAppendEventsRequest` | `RelationGraphWriteResponse` | Append `RecentEventSummary` items |
| POST | `/batch/create` | `RelationGraphBatchCreateRequest` | `RelationGraphWriteResponse` | Bulk upsert |
| POST | `/export` | `RelationGraphExportRequest` | `RelationGraphExportResponse` | JSON or CSV download |
| POST | `/import` | `RelationGraphImportRequest` | `RelationGraphImportResponse` | JSON or CSV upload |

A relation is uniquely identified by the triple `(source, target, kind_en)`, represented by `RelationGraphKey`.

Sources: [backend/app/api/endpoints/relation_graph.py:35-117](), [backend/app/schemas/relation_graph.py:19-22]()

---

## How Relations Enter the Graph

Relations can be created via two paths:

1. **Automatic extraction** — The Chapter Editor ([`CodeMirrorEditor.vue`]) calls the backend after a chapter is saved. The LLM uses the `RelationExtraction` schema ([backend/app/schemas/relation_extract.py:74-75]()) to produce a structured list of `RelationItem` objects. The frontend then calls `POST /relation-graph/batch/create` to persist them.

2. **Manual entry** — The `RelationGraphPanel` frontend component provides a table UI for creating, editing, deleting, and reclassifying relations, as well as import/export.

---

## Relation to Context Assembly

Once relations are stored, the Context Assembly subsystem (see [Context Assembly](#5.2)) constructs a "facts subgraph" for a set of named participants (e.g., the characters in a scene). The assembled facts text is then appended to the AI prompt body before invoking the LLM, providing the model with a structured summary of who the entities are and how they relate to each other at the current point in the story.

```mermaid
flowchart LR
    Participants["Selected participants\n(character names)"]
    ContextPanel["ContextPanel.vue\n(UI: select participants,\nvolume/chapter filter)"]
    AssembleAPI["POST /ai/context/assemble\n(assembleContext backend)"]
    KGProvider["KnowledgeGraphProvider\n(facts subgraph query)"]
    FormattedFacts["Formatted facts text\n(injected into prompt)"]
    AIEndpoint["POST /ai/generate/continuation"]

    ContextPanel -->|"participant list"| AssembleAPI
    AssembleAPI -->|"query relations among participants"| KGProvider
    KGProvider -->|"RelationGraphRecord list"| AssembleAPI
    AssembleAPI -->|"formatted context string"| FormattedFacts
    FormattedFacts --> AIEndpoint
```

Sources: [backend/app/services/relation_graph_service.py:103-113]()

---

## Configuration Reference

The relevant environment variables are set in [backend/.env.example:1-27]():

| Variable | Default | Description |
|---|---|---|
| `KNOWLEDGE_GRAPH_PROVIDER` | `sqlite` | Storage backend: `sqlite` or `neo4j` |
| `NEO4J_URI` | `neo4j://127.0.0.1:7687` | Neo4j connection URI (neo4j only) |
| `NEO4J_USER` | `neo4j` | Neo4j username (neo4j only) |
| `NEO4J_PASSWORD` | — | Neo4j password (neo4j only) |

---

# Page: Relation Graph

# Relation Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/endpoints/relation_graph.py
- backend/app/schemas/relation_graph.py
- backend/app/services/relation_graph_service.py
- frontend/src/renderer/src/api/relationGraph.ts
- frontend/src/renderer/src/components/panels/RelationGraphPanel.vue

</details>



This page covers the relation graph subsystem: the data schemas that model entity relationships, the backend service and API endpoints that persist and query them, and the `RelationGraphPanel` frontend component through which users manage the graph. For how the assembled relation data is consumed by the AI context pipeline, see [Context Assembly](#5.2). For the API endpoint reference under section 3.4, see [Relation Graph API](#3.4).

---

## Overview

The relation graph stores directed, typed relationships between named entities (e.g. characters, factions, locations) within a project. Each relation is identified by a composite key of `(source, target, kind_en)` and carries metadata including a stance indicator, a free-text fact description, addressing terms, and lists of recent dialogues and event summaries.

The system is organized in three layers:

1. **Schemas** — Pydantic models in `backend/app/schemas/relation_graph.py` define all request and response shapes.
2. **Service** — `RelationGraphService` in `backend/app/services/relation_graph_service.py` translates API requests into calls on a pluggable `KnowledgeGraphProvider`.
3. **API** — A FastAPI router in `backend/app/api/endpoints/relation_graph.py` exposes all operations under the `/relation-graph` prefix.

The frontend communicates through a typed API client at `frontend/src/renderer/src/api/relationGraph.ts`, and all user interactions are handled by `RelationGraphPanel.vue`.

---

## Data Model

### Core Schemas

The following Pydantic models define the relation graph data contract.

**Diagram: Relation Graph Schema Hierarchy**

```mermaid
classDiagram
    class RelationGraphEvent {
        +str summary
        +Optional[int] volume_number
        +Optional[int] chapter_number
    }

    class RelationGraphKey {
        +str source
        +str target
        +str kind_en
    }

    class RelationGraphInput {
        +str source
        +str target
        +Optional[str] kind_en
        +Optional[RelationKind] kind_cn
        +Optional[RelationKind] kind
        +Optional[str] fact
        +Optional[str] description
        +Optional[str] a_to_b_addressing
        +Optional[str] b_to_a_addressing
        +List[str] recent_dialogues
        +List[RelationGraphEvent] recent_event_summaries
        +Optional[RelationStance] stance
    }

    class RelationGraphRecord {
        +str source
        +str target
        +str kind_en
        +RelationKind kind_cn
        +RelationKind kind
        +str fact
        +Optional[str] a_to_b_addressing
        +Optional[str] b_to_a_addressing
        +List[str] recent_dialogues
        +List[RelationGraphEvent] recent_event_summaries
        +Optional[RelationStance] stance
        +Optional[str] updated_at
    }

    RelationGraphInput --> RelationGraphEvent : "recent_event_summaries"
    RelationGraphRecord --> RelationGraphEvent : "recent_event_summaries"
    RelationGraphKey --o RelationGraphRecord : "identifies"
```

Sources: [backend/app/schemas/relation_graph.py:1-146]()

---

### Field Reference

| Field | Type | Description |
|---|---|---|
| `source` | `str` | Origin entity name (entity A) |
| `target` | `str` | Destination entity name (entity B) |
| `kind_en` | `str` | Canonical English key for the relation type |
| `kind_cn` | `RelationKind` | Localized relation type (bilingual enum) |
| `fact` | `str` | Free-text statement describing the relationship |
| `stance` | `RelationStance` | Sentiment: one of the values in `RELATION_STANCES` |
| `a_to_b_addressing` | `str` | How entity A addresses entity B |
| `b_to_a_addressing` | `str` | How entity B addresses entity A |
| `recent_dialogues` | `List[str]` | Short dialogue excerpts as evidence |
| `recent_event_summaries` | `List[RelationGraphEvent]` | Structured event summaries (with optional volume/chapter) |
| `updated_at` | `str` | ISO timestamp set by the storage provider |

The composite **primary key** is `(source, target, kind_en)`. All upsert and delete operations use `RelationGraphKey` to identify a record.

Sources: [backend/app/schemas/relation_graph.py:19-52]()

---

### RelationKind and RelationStance

`RelationKind` and `RelationStance` are defined in `backend/app/schemas/relation_extract.py` (imported as `from app.schemas.relation_extract import RelationKind, RelationStance`). The service exposes available values through the `/relation-graph/meta` endpoint, which returns a `RelationGraphMetaResponse` containing:

- `kinds` — list of `RelationGraphKindOption` (each with `kind_cn` and `kind_en` fields)
- `stances` — list of `RelationStance` strings

The service uses two lookup dictionaries, `CN_TO_EN_KIND` and `EN_TO_CN_KIND`, to translate between the bilingual kind representations. When an input carries `kind_cn` but no `kind_en`, `_resolve_kind_en` performs the lookup automatically.

Sources: [backend/app/services/relation_graph_service.py:40-66]()

---

## Backend Architecture

### KnowledgeGraphProvider

`RelationGraphService` does not interact with a database directly. It delegates all storage operations to a `KnowledgeGraphProvider` abstraction, obtained via `get_provider()` from `app.services.kg_provider`. The system ships with at least two concrete implementations: a SQLite-backed provider and a Neo4j-backed provider. The active provider is selected at startup based on configuration.

**Diagram: Backend Layer Interactions**

```mermaid
flowchart TD
    Router["relation_graph.py\n(APIRouter)"]
    Service["RelationGraphService\n(relation_graph_service.py)"]
    Provider["KnowledgeGraphProvider\n(kg_provider.py)"]
    SQLite["SQLiteProvider"]
    Neo4j["Neo4jProvider"]

    Router -->|"injects Session"| Service
    Service -->|"get_provider()"| Provider
    Provider -->|"impl"| SQLite
    Provider -->|"impl"| Neo4j
```

Sources: [backend/app/services/relation_graph_service.py:35-39](), [backend/app/api/endpoints/relation_graph.py:31-33]()

---

### RelationGraphService

`RelationGraphService` is instantiated per-request in `_service(session)`. Its responsibilities:

- **Kind resolution** — `_resolve_kind_en` and `_resolve_kind_cn` normalize inputs that may provide kind in either language.
- **Payload construction** — `_to_provider_relation` converts a `RelationGraphInput` into a plain dict ready for the provider.
- **Record mapping** — `_to_record` converts a raw dict returned by the provider back into a typed `RelationGraphRecord`.
- **Import parsing** — `_parse_import_rows` reads either JSON or CSV content into a list of `RelationGraphInput` objects, with `_normalize_import_row` handling column aliasing (`a`/`b` → `source`/`target`, `kind`→`kind_cn`).
- **Export** — `export_relations` fetches all rows (up to 200,000), optionally filters by a key set, and serializes to JSON or CSV.

Sources: [backend/app/services/relation_graph_service.py:35-319]()

---

### API Endpoints

All endpoints are registered under the `/relation-graph` prefix. Every write endpoint accepts a `project_id` to scope the operation.

| Method | Path | Request Schema | Response Schema | Description |
|---|---|---|---|---|
| `GET` | `/meta` | — | `RelationGraphMetaResponse` | Returns all valid kind and stance values |
| `POST` | `/list` | `RelationGraphListRequest` | `RelationGraphListResponse` | Paginated, filtered query |
| `POST` | `/upsert` | `RelationGraphUpsertRequest` | `RelationGraphRecord` | Create or update a single relation |
| `POST` | `/delete` | `RelationGraphDeleteRequest` | `RelationGraphWriteResponse` | Delete a single relation by key |
| `POST` | `/batch/delete` | `RelationGraphBatchDeleteRequest` | `RelationGraphWriteResponse` | Delete multiple relations by key list |
| `POST` | `/batch/update-kind` | `RelationGraphBatchUpdateKindRequest` | `RelationGraphWriteResponse` | Change `kind_en`/`kind_cn` on multiple relations |
| `POST` | `/batch/update-stance` | `RelationGraphBatchUpdateStanceRequest` | `RelationGraphWriteResponse` | Change `stance` on multiple relations |
| `POST` | `/batch/append-events` | `RelationGraphBatchAppendEventsRequest` | `RelationGraphWriteResponse` | Append event summaries to multiple relations (capped at `max_size`) |
| `POST` | `/batch/create` | `RelationGraphBatchCreateRequest` | `RelationGraphWriteResponse` | Upsert a list of relations in one call |
| `POST` | `/export` | `RelationGraphExportRequest` | `RelationGraphExportResponse` | Serialize relations to JSON or CSV string |
| `POST` | `/import` | `RelationGraphImportRequest` | `RelationGraphImportResponse` | Parse JSON or CSV content and upsert relations |

All endpoints return HTTP 400 with an error `detail` string on `ValueError`.

Sources: [backend/app/api/endpoints/relation_graph.py:35-117]()

---

### List Filtering

`RelationGraphListRequest` supports:

| Parameter | Type | Behavior |
|---|---|---|
| `project_id` | `int` | Required scope |
| `keyword` | `str` (optional) | Matches against entity names, relation text, or fact |
| `kinds` | `List[RelationKind]` | Filter to specific relation types |
| `stances` | `List[RelationStance]` | Filter to specific stances |
| `offset` / `limit` | `int` | Pagination (default limit: 50) |

Sources: [backend/app/schemas/relation_graph.py:55-67]()

---

## Frontend

### API Client

`frontend/src/renderer/src/api/relationGraph.ts` exports one typed function per backend endpoint. All types are derived from the auto-generated OpenAPI schema at `@renderer/types/generated`. The convenience type aliases `RelationGraphKind` and `RelationGraphStance` are extracted as non-nullable union types from `RelationGraphInput`.

**Diagram: Frontend API Function to Backend Route Mapping**

```mermaid
flowchart LR
    getRelationGraphMeta["getRelationGraphMeta()"]
    listRelationGraph["listRelationGraph()"]
    upsertRelationGraph["upsertRelationGraph()"]
    deleteRelationGraph["deleteRelationGraph()"]
    batchDeleteRelationGraph["batchDeleteRelationGraph()"]
    batchUpdateKindRelationGraph["batchUpdateKindRelationGraph()"]
    batchUpdateStanceRelationGraph["batchUpdateStanceRelationGraph()"]
    batchAppendEventsRelationGraph["batchAppendEventsRelationGraph()"]
    batchCreateRelationGraph["batchCreateRelationGraph()"]
    exportRelationGraph["exportRelationGraph()"]
    importRelationGraph["importRelationGraph()"]

    getRelationGraphMeta --> r1["GET /relation-graph/meta"]
    listRelationGraph --> r2["POST /relation-graph/list"]
    upsertRelationGraph --> r3["POST /relation-graph/upsert"]
    deleteRelationGraph --> r4["POST /relation-graph/delete"]
    batchDeleteRelationGraph --> r5["POST /relation-graph/batch/delete"]
    batchUpdateKindRelationGraph --> r6["POST /relation-graph/batch/update-kind"]
    batchUpdateStanceRelationGraph --> r7["POST /relation-graph/batch/update-stance"]
    batchAppendEventsRelationGraph --> r8["POST /relation-graph/batch/append-events"]
    batchCreateRelationGraph --> r9["POST /relation-graph/batch/create"]
    exportRelationGraph --> r10["POST /relation-graph/export"]
    importRelationGraph --> r11["POST /relation-graph/import"]
```

Sources: [frontend/src/renderer/src/api/relationGraph.ts:1-74]()

---

### RelationGraphPanel

`RelationGraphPanel.vue` is the single-page management interface for the relation graph. It is a self-contained panel component that receives an optional `refreshSeq` prop; when the prop changes, the panel triggers a reload automatically.

**Diagram: RelationGraphPanel State and User Flows**

```mermaid
flowchart TD
    Mount["onMounted()"]
    LoadMeta["loadMeta()\ngetRelationGraphMeta()"]
    Reload["reload()\nlistRelationGraph()"]
    Table["el-table\nrows, total"]
    Filters["filters\n(keyword, kind, stance)"]

    Mount --> LoadMeta
    Mount --> Reload
    Filters -->|"query / reset"| Reload
    Reload --> Table

    Table -->|"Edit row"| EditDialog["editVisible\nForm Dialog\nupsertRelationGraph()"]
    Table -->|"Delete row"| removeOne["deleteRelationGraph()"]
    Table -->|"Select rows"| selectedKeys["selectedKeys\ncomputed from selectedRows"]

    selectedKeys -->|"Batch delete"| batchDeleteRelationGraph
    selectedKeys -->|"Batch kind"| batchKindDialog["batchKindVisible\nbatchUpdateKindRelationGraph()"]
    selectedKeys -->|"Batch stance"| batchStanceDialog["batchStanceVisible\nbatchUpdateStanceRelationGraph()"]
    selectedKeys -->|"Batch events"| batchEventsDialog["batchEventsVisible\nbatchAppendEventsRelationGraph()"]
    selectedKeys -->|"Export JSON/CSV"| exportRelationGraph

    ActionBar["Actions Bar"] -->|"Import"| importDialog["importVisible\nJSON or CSV text\nimportRelationGraph()"]
    ActionBar -->|"Batch create"| batchCreateDialog["batchCreateVisible\nbatchCreateRelationGraph()"]
    ActionBar -->|"New relation"| EditDialog
```

Sources: [frontend/src/renderer/src/components/panels/RelationGraphPanel.vue:1-512]()

---

### Create / Edit Form

The single-record dialog (controlled by `editVisible`) presents these fields:

| Form Field | Bound to | Notes |
|---|---|---|
| Entity A | `form.source` | Free text |
| Relation type | `form.kind_cn` | Dropdown from `kindOptions` |
| Entity B | `form.target` | Free text |
| Stance | `form.stance` | Dropdown from `stanceOptions` |
| Fact | `form.fact` | Textarea |
| A称呼B | `form.a_to_b_addressing` | How A addresses B |
| B称呼A | `form.b_to_a_addressing` | How B addresses A |
| Recent dialogues | `form.dialoguesText` | One entry per line, split by `parseLines` |
| Recent events | `form.eventsText` | One summary per line, each wrapped in `{ summary }` |

On submit, `submitEdit` calls `upsertRelationGraph`. If editing a record whose key fields changed, it additionally calls `deleteRelationGraph` on the old key to clean up the previous entry.

Sources: [frontend/src/renderer/src/components/panels/RelationGraphPanel.vue:54-82](), [frontend/src/renderer/src/components/panels/RelationGraphPanel.vue:292-327]()

---

### Batch Operations

All batch operations require one or more rows to be selected in the table. Selected keys are computed reactively as `selectedKeys` (a `computed` value mapping `selectedRows` to `RelationGraphKey[]`).

| Operation | Dialog Trigger | API Call |
|---|---|---|
| Batch delete | Confirmation dialog only | `batchDeleteRelationGraph` |
| Change relation type | `batchKindVisible` dialog | `batchUpdateKindRelationGraph` |
| Change stance | `batchStanceVisible` dialog | `batchUpdateStanceRelationGraph` |
| Append events | `batchEventsVisible` textarea dialog | `batchAppendEventsRelationGraph` with `max_size: 20` |
| Export JSON | Immediate download | `exportRelationGraph` with `format: 'json'` |
| Export CSV | Immediate download | `exportRelationGraph` with `format: 'csv'` |

Sources: [frontend/src/renderer/src/components/panels/RelationGraphPanel.vue:195-213](), [frontend/src/renderer/src/components/panels/RelationGraphPanel.vue:339-448]()

---

## Import and Export

### Export

`export_relations` in `RelationGraphService` fetches all rows for a project (hard limit 200,000) and optionally narrows them to a set of keys. It produces either:

- **JSON** — Pretty-printed array using `json.dumps(..., ensure_ascii=False, indent=2)`. Filename: `relation-graph-{project_id}-{timestamp}.json`.
- **CSV** — `csv.DictWriter` with fixed column order: `source, target, kind_en, kind_cn, fact, a_to_b_addressing, b_to_a_addressing, stance, recent_dialogues, recent_event_summaries`. List fields are JSON-serialized inline.

The response carries `filename`, `mime_type`, and `content` as a string. The frontend's `saveDownload` helper creates a blob URL and triggers a browser download.

Sources: [backend/app/services/relation_graph_service.py:188-247](), [frontend/src/renderer/src/components/panels/RelationGraphPanel.vue:429-437]()

---

### Import

`import_relations` reads content of format `json` or `csv`:

- **JSON** — Accepts a bare array or an object with a `relations` array.
- **CSV** — Parsed with `csv.DictReader`; supports both `source`/`target` and `a`/`b` column names, and both `kind_cn` and `kind` for the type column.

The service snapshots existing keys before processing (`_snapshot_keys`), then upserts each row. The `RelationGraphImportResponse` reports `created`, `updated`, `failed`, and per-row `errors`.

The frontend `batchCreate` dialog also accepts quick CSV lines in `source,target,kind_cn,stance` format, parsed by `parseBatchCreateInput` locally before calling `batchCreateRelationGraph`.

Sources: [backend/app/services/relation_graph_service.py:249-319](), [frontend/src/renderer/src/components/panels/RelationGraphPanel.vue:401-427]()

---

# Page: Context Assembly

# Context Assembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/services/ai/core/llm_service.py
- backend/app/services/ai/generation/continuation_context_service.py
- backend/app/services/context_service.py
- backend/app/services/memory_service.py
- frontend/src/renderer/src/components/panels/ContextPanel.vue
- frontend/src/renderer/src/components/setting/PromptWorkshop.vue

</details>



This page covers how NovelForge assembles narrative context for AI generation tasks: the `ContextPanel` frontend UI, the `assembleContext` backend API, the `assemble_context` service function, and the automatic enrichment of continuation requests with facts from the knowledge graph.

For the underlying relation graph data (how relations are stored, queried, and maintained), see the [Relation Graph](#5.1) page. For how the assembled context is consumed during chapter generation, see [Content Generation Endpoints](#4.2).

---

## Overview

Context assembly is the process of converting the raw knowledge graph for a project into a focused, token-budgeted block of structured facts about a specific set of participants (characters, organizations, etc.) that is injected into AI generation prompts.

**Context assembly pipeline diagram**

```mermaid
flowchart TD
    UI["ContextPanel.vue\n(participant selection)"]
    API["POST /ai/assemble-context\nassembleContext()"]
    SVC["assemble_context()\ncontext_service.py"]
    KG["KnowledgeGraphProvider\nquery_subgraph()"]
    FS["FactsStructured\nschema/context.py"]
    AC["AssembledContext\nfacts_subgraph + facts_structured"]
    CONT["enrich_continuation_context_info()\ncontinuation_context_service.py"]
    LLM["generate_continuation_streaming()\nllm_service.py"]

    UI -->|"assembleContext(params)"| API
    API --> SVC
    SVC -->|"get_provider().query_subgraph()"| KG
    KG -->|"relation_summaries, fact_summaries"| SVC
    SVC -->|"FactsStructured.model_dump()"| FS
    FS --> AC
    AC -->|"context-updated event"| UI
    AC -->|"facts_subgraph"| CONT
    CONT -->|"merged context_info"| LLM
```

Sources: [frontend/src/renderer/src/components/panels/ContextPanel.vue:1-191](), [backend/app/services/context_service.py:1-120](), [backend/app/services/ai/generation/continuation_context_service.py:1-81]()

---

## ContextPanel UI

`ContextPanel.vue` is a sidebar panel displayed in the chapter editing workspace. It is the primary user-facing control for context assembly.

### Props and Emits

| Prop | Type | Purpose |
|---|---|---|
| `projectId` | `number` | Project scope for card/participant lookup |
| `participants` | `string[]` | Currently selected participant names |
| `volumeNumber` | `number \| null` | Volume filter for event summaries |
| `stageNumber` | `number \| null` | Stage filter (passed through) |
| `chapterNumber` | `number \| null` | Chapter filter for event summaries |
| `draftTail` | `string` | Tail of the current chapter draft, sent as `current_draft_tail` |
| `prefetched` | `AssembleContextResponse \| null` | Pre-loaded context result, displayed without fetching |

| Emit | Payload | Trigger |
|---|---|---|
| `update:participants` | `string[]` | On participant selection change |
| `update:volumeNumber` | `number \| null` | On volume filter change |
| `context-updated` | `AssembleContextResponse` | After a successful `assemble()` call |

### Participant Selection

On mount and on `projectId` change, the panel calls `getCardsForProject()` to build a grouped option list for the multi-select input. Cards are sorted into groups using `detectTypeGroupByCard()`:

[frontend/src/renderer/src/components/panels/ContextPanel.vue:105-129]()

Detection priority:
1. `card.content.entity_type` field (`character`, `scene`, `organization`, `item`, `concept`)
2. Chinese card type name substring match
3. Legacy `model_name` field on card or card type

Groups are: 角色 (character), 场景 (scene), 组织 (organization), 物品 (item), 概念 (concept), 其他 (other).

### Assembling Context

When the user clicks **刷新上下文**, `assemble()` is called:

[frontend/src/renderer/src/components/panels/ContextPanel.vue:171-191]()

The request payload sent to the backend:

```
{
  project_id,
  volume_number,
  chapter_number,
  participants: string[],
  current_draft_tail: string
}
```

### Displaying Results

The panel renders the `AssembleContextResponse` in two modes:

- **Structured** (`assembled.facts_structured` is present): renders `fact_summaries` as a bullet list and `relation_summaries` as a rich relation view with stance tags, addressing terms, dialogue samples, and recent event summaries (with volume/chapter badges).
- **Raw** (`facts_subgraph` only): renders the text in a `<pre>` block.

[frontend/src/renderer/src/components/panels/ContextPanel.vue:18-59]()

Sources: [frontend/src/renderer/src/components/panels/ContextPanel.vue:1-226]()

---

## Backend: `assemble_context`

The core backend function is `assemble_context` in `context_service.py`.

**`assemble_context` internals diagram**

```mermaid
flowchart TD
    PARAMS["ContextAssembleParams\nproject_id, participants,\nvolume_number, chapter_number"]
    PROV["get_provider()\nKnowledgeGraphProvider"]
    QSG["query_subgraph(\nproject_id, participants,\nradius=2, top_k=est_top_k\n)"]
    RAW["raw_relation_items\nfrom relation_summaries"]
    FILTER["filtered_relation_items\nboth a AND b in participant_set"]
    LINES["facts_text\n关键事实: lines"]
    FS["FactsStructured\nfact_summaries + relation_summaries"]
    TRUNC["truncate_text(facts_text, 5000)"]
    OUT["AssembledContext\nfacts_subgraph, facts_structured, budget_stats"]

    PARAMS --> PROV
    PROV --> QSG
    QSG --> RAW
    RAW --> FILTER
    FILTER -->|"filtered items exist"| LINES
    FILTER -->|"no filtered items"| FS
    RAW -->|"fact_summaries fallback"| LINES
    LINES --> TRUNC
    FILTER --> FS
    TRUNC --> OUT
    FS --> OUT
```

### Input: `ContextAssembleParams`

Defined as a dataclass in [backend/app/services/context_service.py:17-25]():

| Field | Type | Notes |
|---|---|---|
| `project_id` | `Optional[int]` | Scopes the graph query |
| `volume_number` | `Optional[int]` | Passed through (not currently used to filter the graph query directly) |
| `chapter_number` | `Optional[int]` | Same as above |
| `participants` | `Optional[List[str]]` | The entity names to center the subgraph on |
| `current_draft_tail` | `Optional[str]` | Tail text of the draft (reserved for future use) |
| `recent_chapters_window` | `Optional[int]` | Window size for recent chapters (reserved) |
| `chapter_id` | `Optional[int]` | Specific chapter ID (reserved) |

### Subgraph Query

[backend/app/services/context_service.py:57-68]()

- `radius=2` — walks up to 2 hops from any participant node
- `edge_type_whitelist=None` — all relation types are eligible (HAS_ALIAS excluded at provider level)
- `top_k = max(5, min(100, 5000 // 100))` — estimated result limit scaled from token budget

### Participant Filtering

After the subgraph query, `filtered_relation_items` retains only relations where **both** `a` and `b` appear in `participant_set`:

[backend/app/services/context_service.py:69-73]()

This prevents information about tangentially-related entities from leaking into the context.

### Facts Text Construction

If `filtered_relation_items` is non-empty, the facts text is built as:

```
关键事实：
- EntityA PREDICATE_EN EntityB
- ...
```

where the English predicate is looked up from `CN_TO_EN_KIND` in `app/schemas/relation_extract.py`.

If no filtered items exist but the subgraph has `fact_summaries`, those are used as a fallback.

The text is truncated to 5000 characters via `truncate_text()` before being stored in `AssembledContext.facts_subgraph`.

### Output: `AssembledContext`

[backend/app/services/context_service.py:28-38]()

| Field | Type | Contents |
|---|---|---|
| `facts_subgraph` | `str` | Plain-text facts block, token-budgeted |
| `budget_stats` | `dict` | Currently always `{}` (reserved) |
| `facts_structured` | `Optional[dict]` | `FactsStructured.model_dump()` or fallback dict |

`to_system_prompt_block()` formats `facts_subgraph` as a `[事実子図]` block for injection into system prompts.

### `FactsStructured` Schema

The structured output mirrors what `ContextPanel.vue` renders:

| Field | Type | Source |
|---|---|---|
| `fact_summaries` | `List[str]` | From `sub_struct["fact_summaries"]` |
| `relation_summaries` | `List[dict]` | From `filtered_relation_items`, each with: `a`, `b`, `kind`, `description`, `a_to_b_addressing`, `b_to_a_addressing`, `recent_dialogues`, `recent_event_summaries`, `stance` |

[backend/app/services/context_service.py:86-110]()

Sources: [backend/app/services/context_service.py:1-120]()

---

## Continuation Context Enrichment

When the chapter editor triggers a continuation generation (see [Content Generation Endpoints](#4.2)), the backend automatically enriches the `ContinuationRequest` with assembled context before passing it to the LLM.

**Enrichment flow diagram**

```mermaid
sequenceDiagram
    participant CE as "Chapter Editor\n(frontend)"
    participant API as "POST /ai/generate/continuation"
    participant ENRICH as "enrich_continuation_context_info()\ncontinuation_context_service.py"
    participant SVC as "assemble_context()\ncontext_service.py"
    participant LLM as "generate_continuation_streaming()\nllm_service.py"

    CE->>API: "ContinuationRequest\n(project_id, participants, context_info)"
    API->>ENRICH: "session, request"
    ENRICH->>SVC: "ContextAssembleParams\n(project_id, participants, volume_number, chapter_number)"
    SVC-->>ENRICH: "AssembledContext\n(facts_subgraph)"
    ENRICH->>ENRICH: "_merge_facts_into_context(context_info, facts_subgraph)"
    ENRICH-->>API: "merged context_info string"
    API->>LLM: "request with enriched context_info"
    LLM-->>CE: "streaming text"
```

### `enrich_continuation_context_info`

[backend/app/services/ai/generation/continuation_context_service.py:45-80]()

**Short-circuit conditions** — skipped if:
- `request.project_id` is absent
- `request.participants` is empty after normalization

**Merge strategy** (`_merge_facts_into_context`):

[backend/app/services/ai/generation/continuation_context_service.py:29-42]()

| Scenario | Result |
|---|---|
| `facts_subgraph` is empty | `context_info` returned unchanged |
| `context_info` is empty | `【事实子图】\n{facts}` returned as-is |
| `context_info` already has `【事实子图】` section | Section is **replaced** using `_FACTS_SECTION_PATTERN` regex |
| `context_info` has no `【事实子图】` section | Facts block is **appended** after two newlines |

This ensures idempotency: if the same request is re-issued, the existing facts block is replaced rather than duplicated.

### `ContinuationRequest` Fields Used

| Field | Usage |
|---|---|
| `project_id` | Passed to `ContextAssembleParams` |
| `participants` | Normalized and passed to `ContextAssembleParams` |
| `volume_number` | Passed to `ContextAssembleParams` |
| `chapter_number` | Passed to `ContextAssembleParams` |
| `context_info` | Merged with facts subgraph |

Sources: [backend/app/services/ai/generation/continuation_context_service.py:1-81]()

---

## Context in the LLM Prompt

After enrichment, `generate_continuation_streaming` in `llm_service.py` assembles the final user prompt from the `context_info` string:

[backend/app/services/ai/core/llm_service.py:213-251]()

The assembled user prompt is constructed in this order:

1. **`context_info`** block — if already contains known structural markers (`【引用上下文】`, `【上文】`, `【需要润色`, `【需要扩写`), it is used verbatim; otherwise it is wrapped as `【参考上下文】\n{context_info}`.
2. **`previous_content`** block — if non-empty, added as `【已有章节内容】\n{previous_content}` with optional word count.
3. **Instruction** — a fixed directive to continue writing or start a new chapter, controlled by `append_continuous_novel_directive`.

The `facts_subgraph` text ends up embedded in `context_info`, so it reaches the LLM inside the `【参考上下文】` or `【引用上下文】` section.

Sources: [backend/app/services/ai/core/llm_service.py:211-251]()

---

## Data Flow Summary

```mermaid
flowchart LR
    subgraph "Frontend"
        CP["ContextPanel.vue\nparticipant selector"]
        CE["Chapter Editor\nContinuationRequest"]
    end

    subgraph "Backend API"
        ACR["assembleContext route\nPOST /ai/assemble-context"]
        CONTAPI["continuation route\nPOST /ai/generate/continuation"]
    end

    subgraph "Services"
        CTX["assemble_context()\ncontext_service.py"]
        ENRICH["enrich_continuation_context_info()\ncontinuation_context_service.py"]
        GEN["generate_continuation_streaming()\nllm_service.py"]
    end

    subgraph "Storage"
        KGP["KnowledgeGraphProvider\nquery_subgraph()"]
    end

    CP -->|"manual refresh"| ACR
    ACR --> CTX
    CTX -->|"radius=2 subgraph"| KGP
    KGP -->|"relation_summaries"| CTX
    CTX -->|"AssembledContext"| ACR
    ACR -->|"AssembleContextResponse"| CP

    CE -->|"ContinuationRequest"| CONTAPI
    CONTAPI --> ENRICH
    ENRICH --> CTX
    CTX -->|"facts_subgraph"| ENRICH
    ENRICH -->|"merged context_info"| GEN
    GEN -->|"SSE stream"| CE
```

Sources: [frontend/src/renderer/src/components/panels/ContextPanel.vue:64-191](), [backend/app/services/context_service.py:48-120](), [backend/app/services/ai/generation/continuation_context_service.py:45-80](), [backend/app/services/ai/core/llm_service.py:194-332]()

---

# Page: Frontend

# Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/.gitignore
- frontend/electron.vite.config.ts
- frontend/src/main/index.ts
- frontend/src/renderer/index.html
- frontend/src/renderer/src/App.vue
- frontend/src/renderer/src/components/Versions.vue
- frontend/src/renderer/src/components/common/Header.vue
- frontend/src/renderer/src/components/shared/SchemaStudio.vue
- frontend/src/renderer/src/env.d.ts
- frontend/src/renderer/src/main.ts
- frontend/src/renderer/src/services/updateService.ts
- frontend/src/renderer/src/web-mock.ts
- frontend/vite.config.web.ts

</details>



This page covers the top-level architecture of the NovelForge frontend: the two deployment targets (Electron app and browser web app), the Vite build pipelines that serve them, the application bootstrap sequence, the web-mock compatibility shim, and the high-level component hierarchy rooted at `App.vue`.

Detailed documentation for individual subsystems is in the child pages:
- Electron shell, IPC, and window management → [Application Shell](#6.1)
- Root view routing and global initialization → [App Root and Navigation](#6.2)
- The main editing workspace → [Editor View](#6.3)
- Chapter writing and AI continuation → [Chapter Editor](#6.4)
- Card editor, dynamic forms, and AI generation → [Card Editor and Dynamic Forms](#6.5)
- Prompt Workshop and Settings → [Prompt Workshop and Settings](#6.6)
- Pinia stores and the HTTP client → [State Management and API Client](#6.7)

---

## Deployment Targets

NovelForge ships as two distinct build artifacts from the same renderer source tree.

| Target | Entry Config | Output Dir | How it Runs |
|--------|-------------|-----------|-------------|
| **Electron** | `electron.vite.config.ts` | `out/` | `electron-vite` bundles main + preload + renderer; runs as a native desktop app |
| **Web** | `vite.config.web.ts` | `dist-web/` | Standard Vite SPA; served by any static host or local dev server |

The renderer source (`frontend/src/renderer/src/`) is shared by both targets. The only runtime divergence is controlled by `web-mock.ts`, which is described below.

Sources: [frontend/electron.vite.config.ts:1-41](), [frontend/vite.config.web.ts:1-59]()

---

## Build Pipeline

**Electron build** (`electron-vite`)

`electron.vite.config.ts` defines three sub-configs consumed by `electron-vite`:

- `main` – compiles `frontend/src/main/index.ts` (Node.js main process); deps are externalized via `externalizeDepsPlugin`.
- `preload` – compiles the preload script; also externalized.
- `renderer` – compiles the Vue SPA with `@vitejs/plugin-vue`; path alias `@renderer` and `@` both resolve to `src/renderer/src`.

**Web build** (`vite.config.web.ts`)

- Root is set to `src/renderer` so `index.html` is the entry point.
- A custom `html-transform` plugin rewrites the Content Security Policy meta tag to relax `connect-src` (allows any host for LAN/server deployment).
- Dev server runs on port 5173 and proxies `/api` and `/imgs` paths to `http://127.0.0.1:8000`.
- The `VITE_APP_VERSION` constant is injected at build time from `package.json`.

**Diagram: Build Pipeline**

```mermaid
flowchart TD
    src["frontend/src/renderer/src (shared)"]
    
    subgraph "Electron Build (electron-vite)"
        emain["main: src/main/index.ts"]
        epreload["preload/index.ts"]
        erenderer["renderer (Vue SPA)"]
        eout["out/ (native app)"]
        emain --> eout
        epreload --> eout
        erenderer --> eout
    end

    subgraph "Web Build (vite.config.web.ts)"
        wrenderer["renderer (Vue SPA)"]
        wout["dist-web/ (static files)"]
        wrenderer --> wout
    end

    src --> erenderer
    src --> wrenderer
```

Sources: [frontend/electron.vite.config.ts:1-41](), [frontend/vite.config.web.ts:1-59]()

---

## Application Bootstrap

**Entry point:** `frontend/src/renderer/index.html` mounts the SPA at `<div id="app">` and loads `src/main.ts`.

`frontend/src/renderer/src/main.ts` performs the bootstrap sequence:

1. `setupWebMock()` – installs the Electron API shim if `window.electron` is absent (see below).
2. `createApp(App)` – creates the Vue 3 application.
3. `createPinia()` + `app.use(pinia)` – installs Pinia state management.
4. `app.use(ElementPlus)` – registers Element Plus globally.
5. `useAppStore().initTheme()` – applies the persisted light/dark theme **before** mount to prevent flash.
6. `usePerCardAISettingsStore().loadFromLocal()` – hydrates per-card AI overrides from `localStorage`.
7. `app.mount('#app')` – mounts the root component.

**Diagram: Bootstrap Sequence**

```mermaid
sequenceDiagram
    participant html as "index.html"
    participant main as "main.ts"
    participant mock as "setupWebMock()"
    participant pinia as "createPinia()"
    participant ep as "ElementPlus"
    participant appstore as "useAppStore"
    participant dom as "#app (DOM)"

    html->>main: "load module"
    main->>mock: "setupWebMock()"
    main->>pinia: "createPinia()"
    main->>ep: "app.use(ElementPlus)"
    main->>appstore: "initTheme()"
    main->>dom: "app.mount('#app')"
```

Sources: [frontend/src/renderer/src/main.ts:1-29](), [frontend/src/renderer/index.html:1-21]()

---

## Web Mock Layer

When the app runs in a plain browser (web build, no Electron), `window.electron` and `window.api` are not defined. `web-mock.ts` fills these gaps so the same renderer code runs in both environments without `if (window.electron)` guards scattered throughout the codebase.

`setupWebMock()` is called as the very first statement in `main.ts`. It checks for each API surface and installs a stub only if it is missing:

| Stub object | Properties installed | Behavior |
|-------------|---------------------|---------|
| `window.electron` | `process`, `webUtils`, `webFrame`, `ipcRenderer` | All IPC calls (`invoke`, `on`, `once`, `send`, etc.) log to console and return `undefined` / no-ops |
| `window.api` | `setApiKey`, `getApiKey`, `openIdeasHome` | `setApiKey`/`getApiKey` return `{ success: true, apiKey: undefined }`; `openIdeasHome` opens `/#/ideas-home` in a new browser tab |

The real `window.api` surface is provided by the Electron preload script in desktop mode. The mock ensures web-mode users can still open the Ideas workbench (via `window.open`) and will receive graceful no-ops for secure key storage (which falls back to in-app storage).

Sources: [frontend/src/renderer/src/web-mock.ts:1-88]()

---

## Component Hierarchy

`App.vue` is the single root component. It controls which top-level view is rendered based on `useAppStore().currentView` and the URL hash.

**Diagram: Component Hierarchy (App.vue)**

```mermaid
flowchart TD
    AppVue["App.vue"]

    AppVue --> Header["Header.vue (v-if not ideas-home)"]
    AppVue --> Dashboard["Dashboard.vue (view=dashboard)"]
    AppVue --> Editor["Editor.vue (view=editor)"]
    AppVue --> IdeasHome["IdeasHome.vue (view=ideas, async)"]
    AppVue --> CodeWorkflowEditor["CodeWorkflowEditor.vue (view=workflows, async)"]
    AppVue --> SettingsDialog["SettingsDialog.vue (v-model settingsDialogVisible)"]
    AppVue --> WorkflowStatusBar["WorkflowStatusBar.vue (async, always mounted)"]

    Header --> ThemeToggle["theme toggle (useAppStore.toggleTheme)"]
    Header --> IdeasBtn["Ideas button (window.api.openIdeasHome)"]
    Header --> WorkflowBtn["Workflow button (#/workflows)"]
    Header --> SettingsBtn["Settings button (useAppStore.openSettings)"]
```

`IdeasHome` and `CodeWorkflowEditor` are loaded with `defineAsyncComponent`, meaning they are code-split and fetched only when first needed.

`WorkflowStatusBar` is always present in the DOM regardless of the current view, so workflow progress indicators persist during view transitions.

Sources: [frontend/src/renderer/src/App.vue:1-133](), [frontend/src/renderer/src/components/common/Header.vue:1-96]()

---

## View Routing

NovelForge does not use Vue Router. Navigation is handled by two mechanisms:

1. **`useAppStore.currentView`** — a Pinia state string (`'dashboard'` | `'editor'` | `'ideas'` | `'workflows'`) that controls `v-if`/`v-else-if` branches in `App.vue`.
2. **URL hash** — `App.vue` registers a `hashchange` listener (`syncViewFromHash`) on mount. Hashes `#/ideas-home`, `#/workflows`, and `#/code-workflows` each call the appropriate `appStore.goTo*()` action.

This means deep-linking works in both Electron (which opens specific hashes via `win.loadFile(..., { hash })`) and the web build.

| Hash | View Activated | Side Effect |
|------|---------------|------------|
| `#/ideas-home` | `ideas` | `projectStore.loadFreeProject()` |
| `#/workflows` | `workflows` | — |
| `#/code-workflows` | `workflows` | — |
| *(none / other)* | `dashboard` | — |

Sources: [frontend/src/renderer/src/App.vue:52-64](), [frontend/src/main/index.ts:58-79]()

---

## Global Initialization in App.vue

`onMounted` in `App.vue` performs four global actions after the DOM is ready:

1. `appStore.initTheme()` — re-applies theme (already called pre-mount in `main.ts`; this is a redundant safety call).
2. `schemaService.loadSchemas()` — fetches all card type schemas from the backend so `ModelDrivenForm` has them available immediately.
3. `syncViewFromHash()` — applies the current URL hash to the view state on initial load.
4. `workflowStore.setupWorkflowListener()` — installs a response-header interceptor that watches for `X-Workflows-Started` to surface workflow run notifications.

A separate call to `updateStore.autoCheck()` performs a background GitHub release check if the user has auto-update enabled; failures are swallowed silently.

Sources: [frontend/src/renderer/src/App.vue:67-90]()

---

## Key Dependencies

| Package | Role |
|---------|------|
| `electron` | Desktop shell, IPC, window management |
| `electron-vite` | Unified build tool for main/preload/renderer |
| `vue` 3 | Reactive UI framework |
| `pinia` | State management |
| `element-plus` | UI component library |
| `@vitejs/plugin-vue` | Vue SFC compilation in Vite |
| `keytar` | Secure OS keychain storage for API keys (Electron main process only) |
| `axios` | HTTP client used by `HttpClient` wrapper (see [State Management and API Client](#6.7)) |

Sources: [frontend/src/renderer/src/main.ts:1-29](), [frontend/src/main/index.ts:1-6](), [frontend/electron.vite.config.ts:1-41]()

---

# Page: Application Shell

# Application Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/electron.vite.config.ts
- frontend/src/main/index.ts
- frontend/src/renderer/index.html
- frontend/src/renderer/src/env.d.ts
- frontend/src/renderer/src/main.ts
- frontend/src/renderer/src/web-mock.ts
- frontend/vite.config.web.ts

</details>



This page covers the outermost layer of the NovelForge frontend: the Electron main process, IPC communication for secure credential storage, window lifecycle management, the two Vite build configurations (Electron and web), and the web-mock shim that lets the renderer run in a plain browser without Electron. For the Vue application that loads inside the renderer window, see [App Root and Navigation](#6.2). For Pinia stores and the HTTP client that the renderer uses after boot, see [State Management and API Client](#6.7).

---

## Overview

NovelForge ships in two modes:

| Mode | Entry point | Electron present? |
|------|-------------|-------------------|
| **Desktop (Electron)** | `electron-vite` builds `main`, `preload`, and `renderer` | Yes |
| **Web / server** | `vite.config.web.ts` builds only `renderer` | No – replaced by web-mock shim |

In both modes the renderer runs an identical Vue 3 application. The difference is whether real Electron APIs (`ipcRenderer`, `webFrame`, `webUtils`) and the `window.api` bridge are available.

---

## Electron Main Process

**File:** [frontend/src/main/index.ts]()

### Application Lifecycle

The main process follows the standard Electron lifecycle:

**Application startup / window management diagram**

```mermaid
sequenceDiagram
    participant "electron app" as A
    participant "createWindow()" as CW
    participant "BrowserWindow (main)" as MW
    participant "session.defaultSession" as S

    A->>CW: "app.whenReady() fires"
    CW->>MW: "new BrowserWindow(...)"
    MW-->>CW: "window handle"
    CW->>MW: "loadURL (dev) or loadFile (prod)"
    CW->>S: "onHeadersReceived → inject CSP header"
    MW-->>A: "ready-to-show → mainWindow.show()"
```

Sources: [frontend/src/main/index.ts:11-56]()

### Main Window (`createWindow`)

`createWindow` [frontend/src/main/index.ts:11-56]() instantiates the primary `BrowserWindow` with:

- **`webPreferences.preload`** – points to the compiled preload script at `../preload/index.js`
- **`sandbox: false`** – required for the preload script to use Node.js APIs
- **`autoHideMenuBar: true`** – hides the native menu bar on Windows/Linux
- **Development**: loads from `ELECTRON_RENDERER_URL` (Vite dev server with HMR)
- **Production**: loads `../renderer/index.html` from the compiled bundle

After the window is created, `session.defaultSession.webRequest.onHeadersReceived` [frontend/src/main/index.ts:43-55]() injects a strict Content Security Policy header that allows connections only to `http://127.0.0.1:8000` (the local FastAPI backend) and `https://api.github.com`.

### Ideas Home Window (`openIdeasHome`)

`openIdeasHome` [frontend/src/main/index.ts:58-79]() opens a secondary `BrowserWindow` dedicated to the Ideas workspace. Key behaviors:

- Uses a `Map<string, BrowserWindow>` named `studioWindows` [frontend/src/main/index.ts:9]() keyed by `"ideas-home"` to prevent duplicate windows. If a window with that key already exists and is not destroyed, it is focused instead of re-created.
- Loads the same renderer bundle but with the URL hash `#/ideas-home`, which the Vue router uses to navigate to the `IdeasHome` view.
- Cleans up the `studioWindows` entry on the `closed` event.

### IPC Handlers

The main process registers three IPC handlers via `ipcMain.handle` after `app.whenReady()`:

**IPC handler table**

| Channel | Handler | Description |
|---------|---------|-------------|
| `secure:set-api-key` | [frontend/src/main/index.ts:99-107]() | Calls `keytar.setPassword(KEYTAR_SERVICE_NAME, id, apiKey)` to persist an API key in the OS keychain |
| `secure:get-api-key` | [frontend/src/main/index.ts:109-117]() | Calls `keytar.getPassword(KEYTAR_SERVICE_NAME, id)` to retrieve an API key |
| `ideas:open-home` | [frontend/src/main/index.ts:119]() | Calls `openIdeasHome()` and returns `{ success: true }` |

The keychain service name is the constant `KEYTAR_SERVICE_NAME = 'NovelForge-LLM'` [frontend/src/main/index.ts:7](). Keys are stored under the LLM config record's numeric `id` (cast to string) as the account name.

**IPC flow diagram**

```mermaid
flowchart LR
    subgraph "Renderer Process"
        R["window.api.setApiKey(id, key)\nwindow.api.getApiKey(id)\nwindow.api.openIdeasHome()"]
    end
    subgraph "Preload Script"
        P["contextBridge exposes window.api"]
    end
    subgraph "Main Process (index.ts)"
        H1["ipcMain.handle('secure:set-api-key')\n→ keytar.setPassword()"]
        H2["ipcMain.handle('secure:get-api-key')\n→ keytar.getPassword()"]
        H3["ipcMain.handle('ideas:open-home')\n→ openIdeasHome()"]
    end
    subgraph "OS Keychain"
        K["keytar / system credential store\nservice: 'NovelForge-LLM'"]
    end

    R --> P
    P -->|"ipcRenderer.invoke"| H1
    P -->|"ipcRenderer.invoke"| H2
    P -->|"ipcRenderer.invoke"| H3
    H1 --> K
    H2 --> K
```

Sources: [frontend/src/main/index.ts:96-119]()

### macOS and Multi-Window Behavior

- `app.on('activate')` [frontend/src/main/index.ts:123-127]() re-creates the main window when the dock icon is clicked on macOS and no windows are open.
- `app.on('window-all-closed')` [frontend/src/main/index.ts:133-137]() calls `app.quit()` on all platforms except macOS (standard macOS convention).

---

## Build Configuration

NovelForge maintains two separate Vite build configurations for the two deployment modes.

**Build target comparison diagram**

```mermaid
flowchart TD
    subgraph "electron-vite (electron.vite.config.ts)"
        EM["main\n(Node.js / Electron main)"]
        EP["preload\n(contextBridge script)"]
        ER["renderer\n(Vue 3 SPA)"]
    end
    subgraph "vite (vite.config.web.ts)"
        WR["renderer only\n(Vue 3 SPA → dist-web/)"]
    end
    EM --> |"externalizeDepsPlugin"| ENPM["node_modules kept external"]
    EP --> |"externalizeDepsPlugin"| ENPM
    ER --> |"alias @renderer → src/renderer/src"| EALIAS["path aliases"]
    WR --> |"alias @renderer → src/renderer/src"| WALIAS["path aliases"]
    WR --> |"proxy /api → 127.0.0.1:8000"| PROXY["dev-server proxy"]
```

### Electron Build (`electron.vite.config.ts`)

[frontend/electron.vite.config.ts]()

- **`main`** and **`preload`** blocks use `externalizeDepsPlugin()` so Node.js/Electron native modules (including `keytar`) are not bundled.
- **`renderer`** block configures the `@renderer` / `@` path alias pointing to `src/renderer/src`, and a custom `configureServer` middleware that injects the CSP header during Vite's dev server.
- `VITE_APP_VERSION` is injected at build time from `package.json`.

Sources: [frontend/electron.vite.config.ts:1-41]()

### Web Build (`vite.config.web.ts`)

[frontend/vite.config.web.ts]()

- Output directory: `../../dist-web` (relative to the config file).
- The `html-transform` plugin [frontend/vite.config.web.ts:25-41]() rewrites the `<meta http-equiv="Content-Security-Policy">` tag in `index.html` to use `connect-src *` (permissive for LAN / server deployments).
- Dev server proxy [frontend/vite.config.web.ts:43-55]() forwards `/api` and `/imgs` requests to `http://127.0.0.1:8000`, mirroring what the Electron CSP allows in production.

Sources: [frontend/vite.config.web.ts:1-59]()

---

## Web Mock Layer

**File:** [frontend/src/renderer/src/web-mock.ts]()

When the renderer runs in a browser (web mode), `window.electron` and `window.api` do not exist. The `setupWebMock` function patches them onto `window` before any Vue component renders.

### How It Is Activated

`setupWebMock()` is the very first call in `main.ts` [frontend/src/renderer/src/main.ts:3-4](), before Vue, Pinia, or ElementPlus are initialized. It checks `window.electron` and `window.api` before patching, so the real Electron objects are never overwritten when running inside Electron.

### Mocked Surfaces

| Surface | Property | Web mock behavior |
|---------|----------|-------------------|
| `window.electron.process` | `platform`, `env`, `versions` | Returns `"web"` strings |
| `window.electron.webUtils` | `getPathForFile(file)` | Returns `URL.createObjectURL(file)` |
| `window.electron.webFrame` | `setZoomLevel`, `setZoomFactor`, `insertCSS` | No-ops with console logs |
| `window.electron.ipcRenderer` | `invoke`, `on`, `once`, `send`, etc. | Logs to console; `invoke` returns `undefined` |
| `window.api` | `setApiKey(id)` | Returns `{ success: true }` |
| `window.api` | `getApiKey(id)` | Returns `{ success: true, apiKey: undefined }` |
| `window.api` | `openIdeasHome()` | Opens `/#/ideas-home` in a new browser tab |

The practical effect: in web mode, API keys typed into the LLM configuration form cannot be persisted to an OS keychain. They must be stored elsewhere (e.g., in the database or entered each session). See [LLM Configuration](#4.1) for details on how API keys flow through the configuration form.

Sources: [frontend/src/renderer/src/web-mock.ts:1-88]()

---

## Renderer Entry Point

**File:** [frontend/src/renderer/src/main.ts]()

After `setupWebMock()`, the entry point:

1. Creates the Vue application (`createApp(App)`)
2. Creates and registers the Pinia store
3. Registers ElementPlus globally
4. Calls `useAppStore().initTheme()` to apply the stored theme **before** mounting, preventing a flash of wrong theme
5. Calls `usePerCardAISettingsStore().loadFromLocal()` to restore per-card AI settings from `localStorage`
6. Mounts the app to `#app` in `index.html`

Sources: [frontend/src/renderer/src/main.ts:1-29](), [frontend/src/renderer/index.html:1-21]()

---

## Component / Process Relationships

```mermaid
flowchart TD
    subgraph "OS"
        KC["OS Keychain\n(keytar service: 'NovelForge-LLM')"]
    end
    subgraph "Electron Main Process (src/main/index.ts)"
        MW["createWindow()\n→ BrowserWindow (main)"]
        IW["openIdeasHome()\n→ BrowserWindow (ideas-home)\n studioWindows Map"]
        IPC1["ipcMain.handle('secure:set-api-key')"]
        IPC2["ipcMain.handle('secure:get-api-key')"]
        IPC3["ipcMain.handle('ideas:open-home')"]
    end
    subgraph "Preload Script (src/preload/index.js)"
        CB["contextBridge\n→ window.api"]
    end
    subgraph "Renderer (src/renderer/src/main.ts)"
        WM["setupWebMock()\n(no-op if window.api exists)"]
        VA["createApp(App)\n+ Pinia + ElementPlus"]
    end
    subgraph "Vue Application"
        AS["useAppStore\n.initTheme()"]
        PS["usePerCardAISettingsStore\n.loadFromLocal()"]
    end

    IPC1 --> KC
    IPC2 --> KC
    CB --> IPC1
    CB --> IPC2
    CB --> IPC3
    IPC3 --> IW
    MW --> CB
    WM --> VA
    VA --> AS
    VA --> PS
```

Sources: [frontend/src/main/index.ts:1-141](), [frontend/src/renderer/src/main.ts:1-29](), [frontend/src/renderer/src/web-mock.ts:1-88]()

---

# Page: App Root and Navigation

# App Root and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/.gitignore
- frontend/src/renderer/src/App.vue
- frontend/src/renderer/src/components/Versions.vue
- frontend/src/renderer/src/components/common/Header.vue
- frontend/src/renderer/src/components/common/SettingsDialog.vue
- frontend/src/renderer/src/components/shared/SchemaStudio.vue
- frontend/src/renderer/src/services/updateService.ts

</details>



This page documents `App.vue` as the top-level rendering orchestrator for the NovelForge frontend: how it switches between the four main views, how URL hash routing works, what global initializations it performs on startup, and how the `Header` component exposes global actions. For the Electron shell and IPC layer that hosts this Vue application, see [Application Shell](#6.1). For individual view internals, see [Editor View](#6.3), [Card Editor and Dynamic Forms](#6.5), [Workflow Studio](#7.1), and [Prompt Workshop and Settings](#6.6).

---

## Component Roles

| File | Component | Role |
|---|---|---|
| `frontend/src/renderer/src/App.vue` | `App` | Root orchestrator; owns view switching and global lifecycle |
| `frontend/src/renderer/src/components/common/Header.vue` | `Header` | Global action bar; navigation, theme toggle, settings, Ideas/Workflow shortcuts |
| `frontend/src/renderer/src/components/common/SettingsDialog.vue` | `SettingsDialog` | Application-wide settings modal; tabbed layout |

---

## View Model

`App.vue` renders exactly one main view at a time, controlled by the `currentView` reactive string held in `useAppStore`. Four views are registered:

| `currentView` value | Component | Load strategy | Guard |
|---|---|---|---|
| `"dashboard"` | `Dashboard` | Eager | None |
| `"editor"` | `Editor` | Eager | Also requires `currentProject` to be non-null |
| `"ideas"` | `IdeasHome` | `defineAsyncComponent` (lazy) | None |
| `"workflows"` | `CodeWorkflowEditor` | `defineAsyncComponent` (lazy) | None |

`IdeasHome` and `CodeWorkflowEditor` are lazy-loaded to avoid bundling their code into the initial chunk. `WorkflowStatusBar` is also lazy-loaded and rendered outside the main content area as a persistent overlay.

Sources: [frontend/src/renderer/src/App.vue:1-134]()

---

## App Layout Structure

**Diagram: App.vue template structure**

```mermaid
graph TD
  AppLayout["div.app-layout"]
  Header["Header (v-if !isNoHeader)"]
  MainContent["main.main-content"]
  Dashboard["Dashboard\n(currentView === 'dashboard')"]
  Editor["Editor\n(currentView === 'editor' && currentProject)"]
  IdeasHome["IdeasHome\n(currentView === 'ideas')"]
  CodeWorkflowEditor["CodeWorkflowEditor\n(currentView === 'workflows')"]
  SettingsDialog["SettingsDialog (global modal)"]
  WorkflowStatusBar["WorkflowStatusBar (global overlay)"]

  AppLayout --> Header
  AppLayout --> MainContent
  AppLayout --> SettingsDialog
  AppLayout --> WorkflowStatusBar
  MainContent --> Dashboard
  MainContent --> Editor
  MainContent --> IdeasHome
  MainContent --> CodeWorkflowEditor
```

Sources: [frontend/src/renderer/src/App.vue:97-116]()

---

## Hash-Based Navigation

`App.vue` implements a lightweight URL-hash router. On `onMounted`, it calls `syncViewFromHash()` and registers a `hashchange` listener. The listener is removed in `onBeforeUnmount`.

**Diagram: Hash routing logic in syncViewFromHash**

```mermaid
flowchart TD
  A["window.location.hash"] --> B{starts with?}
  B -->|"#/ideas-home"| C["appStore.goToIdeas()\nprojectStore.loadFreeProject()"]
  B -->|"#/workflows"| D["appStore.goToWorkflows()"]
  B -->|"#/code-workflows"| E["appStore.goToWorkflows()"]
  B -->|"(other)"| F["no-op"]
```

The `isNoHeader` computed property suppresses the `Header` component when the hash is `#/ideas-home` [frontend/src/renderer/src/App.vue:47-50](). This is needed because the Ideas Home view runs in a separate Electron window (see [Application Shell](#6.1)) and must not show the main navigation bar.

Navigation methods exposed by `useAppStore`:

| Method | Sets `currentView` to |
|---|---|
| `goToDashboard()` | `"dashboard"` |
| `goToEditor()` | `"editor"` |
| `goToIdeas()` | `"ideas"` |
| `goToWorkflows()` | `"workflows"` |

Sources: [frontend/src/renderer/src/App.vue:52-64](), [frontend/src/renderer/src/App.vue:47-50]()

---

## Startup Initialization Sequence

On `onMounted`, `App.vue` runs a fixed sequence of global initializations:

```
1. appStore.initTheme()           — apply saved dark/light theme to <html>
2. schemaService.loadSchemas()    — pre-fetch all card type schemas into cache
3. syncViewFromHash()             — align view state with current URL hash
4. window.addEventListener(...)   — register hashchange listener
5. workflowStore.setupWorkflowListener()  — monitor X-Workflows-Started headers via SSE/polling
6. updateStore.autoCheck()        — silently check GitHub for a newer release (if enabled)
```

The workflow listener cleanup function returned by `setupWorkflowListener()` is stored and called in `onBeforeUnmount`.

**Diagram: onMounted initialization flow**

```mermaid
sequenceDiagram
  participant App as "App.vue onMounted"
  participant appStore as "useAppStore"
  participant schemaService as "schemaService"
  participant workflowStore as "useWorkflowStore"
  participant updateStore as "useUpdateStore"

  App->>appStore: "initTheme()"
  App->>schemaService: "loadSchemas()"
  App->>App: "syncViewFromHash()"
  App->>App: "addEventListener('hashchange', syncViewFromHash)"
  App->>workflowStore: "setupWorkflowListener()"
  workflowStore-->>App: "cleanupFn"
  App->>updateStore: "autoCheck() [if autoCheckEnabled]"
```

Sources: [frontend/src/renderer/src/App.vue:67-90]()

---

## Project Selection and Back Navigation

`App.vue` handles the handshake between the `Dashboard` and `Editor` views through two event handlers:

- **`handleProjectSelected(project)`** — called when the user selects a project on the Dashboard. Calls `projectStore.setCurrentProject(project)` then `appStore.goToEditor()`. [frontend/src/renderer/src/App.vue:29-32]()
- **`handleBackToDashboard()`** — called when the user navigates back. Calls `projectStore.reset()` then `appStore.goToDashboard()`. [frontend/src/renderer/src/App.vue:34-37]()

These are passed to child views as event handlers, keeping navigation logic centralized in the root.

---

## Header Component

`Header` is a fixed 60 px bar rendered at the top of the layout for all views except Ideas Home.

**Diagram: Header actions and their targets**

```mermaid
flowchart LR
  Logo["Logo click\n(handleLogoClick)"] -->|"currentView !== 'dashboard'"| GD["appStore.goToDashboard()"]
  Ideas["灵感 button\n(openIdeasWorkbench)"] --> IPC["window.api.openIdeasHome()\n(Electron IPC)"]
  Workflow["工作流 button\n(openWorkflowManager)"] --> GW["appStore.goToWorkflows()\nwindow.location.hash = '#/workflows'"]
  Theme["Theme toggle\n(toggleTheme)"] --> TH["appStore.toggleTheme()"]
  Settings["Settings button\n(openSettingsDialog)"] --> OS["appStore.openSettings()"]
```

Key behaviors:

- The **logo** is only clickable (cursor and hover opacity) when `currentView !== 'dashboard'` — this is controlled by the `isLogoClickable` computed and the `.clickable` CSS class. [frontend/src/renderer/src/components/common/Header.vue:34-35]()
- The **灵感** (Ideas) button calls `window.api?.openIdeasHome?.()`, an Electron IPC bridge that opens a second window. In web mode this call is a no-op (the method does not exist on `window.api`). [frontend/src/renderer/src/components/common/Header.vue:38-40]()
- The **settings button** shows a warning dot badge (`el-badge`) when `updateStore.hasUpdate` is true. [frontend/src/renderer/src/components/common/Header.vue:58-60]()
- Setting the hash to `#/workflows` in `openWorkflowManager` is intentional: it causes `syncViewFromHash` in `App.vue` to fire again via `hashchange` if needed, but the direct store call guarantees immediate response. [frontend/src/renderer/src/components/common/Header.vue:23-26]()

Sources: [frontend/src/renderer/src/components/common/Header.vue:1-96]()

---

## Settings Dialog

`SettingsDialog` is mounted once at the app root level and toggled via `settingsDialogVisible` from `useAppStore`. It contains a left-tab layout with the following panes:

| Tab name | Component | Content |
|---|---|---|
| `"llm"` | `LLMConfigManager` | AI provider configuration |
| `"knowledge"` | `KnowledgeManager` | Knowledge base management |
| `"prompts"` | `PromptWorkshop` | Prompt template editing |
| `"card-types"` | `CardTypeManager` | Card type definitions |
| `"assistant"` | `AssistantSettings` | Agent/assistant settings |
| `"about"` | `Versions` | Version info, update check |

The initial tab can be pre-selected by setting `useAppStore().settingsInitialTab` before opening the dialog. [frontend/src/renderer/src/components/common/SettingsDialog.vue:19]()

The `LLMConfigManager` child exposes a `refresh()` method. `SettingsDialog` calls it whenever the LLM tab becomes active or the dialog opens, ensuring the list is always fresh. [frontend/src/renderer/src/components/common/SettingsDialog.vue:29-37]()

The "About" tab label wraps its text in an `el-badge` dot that mirrors `updateStore.hasUpdate`, matching the badge shown on the settings button in the header. [frontend/src/renderer/src/components/common/SettingsDialog.vue:67-72]()

Sources: [frontend/src/renderer/src/components/common/SettingsDialog.vue:1-84]()

---

## Store Dependencies

**Diagram: App.vue and Header.vue store interactions**

```mermaid
graph LR
  AppVue["App.vue"]
  HeaderVue["Header.vue"]

  useAppStore["useAppStore\n(currentView, settingsDialogVisible,\nisDarkMode, initTheme, toggleTheme,\ngoTo*, openSettings, closeSettings,\nsettingsInitialTab)"]
  useProjectStore["useProjectStore\n(currentProject, setCurrentProject,\nreset, loadFreeProject)"]
  useUpdateStore["useUpdateStore\n(autoCheckEnabled, autoCheck,\nhasUpdate)"]
  useWorkflowStore["useWorkflowStore\n(setupWorkflowListener)"]

  AppVue --> useAppStore
  AppVue --> useProjectStore
  AppVue --> useUpdateStore
  AppVue --> useWorkflowStore
  HeaderVue --> useAppStore
  HeaderVue --> useProjectStore
  HeaderVue --> useUpdateStore
```

Sources: [frontend/src/renderer/src/App.vue:8-26](), [frontend/src/renderer/src/components/common/Header.vue:5-13]()

---

# Page: Editor View

# Editor View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- frontend/src/renderer/src/components/editors/TagsEditor.vue
- frontend/src/renderer/src/stores/useCardStore.ts
- frontend/src/renderer/src/types/generated.d.ts
- frontend/src/renderer/src/views/Editor.vue

</details>



This page documents the main `Editor.vue` workspace: its three-column layout, the card-type sidebar, hierarchical card tree, drag-and-drop mechanics, multi-select, context menus, batch operations, and how the main panel integrates card editing, the relation graph, and assistant panels. For information about the card editing form itself, see [Card Editor and Dynamic Forms](#6.5). For the chapter writing surface, see [Chapter Editor](#6.4). For the assistant panel embedded in this view, see [Inspiration Assistant](#4.4).

---

## Layout Overview

The editor is a three-column flex layout defined in `Editor.vue`. All three columns are resizable via drag handles powered by the `useSidebarResizer` composable.

**Layout: Editor.vue three-column structure**

```mermaid
graph LR
  subgraph "el-aside (left)"
    A["types-pane\n(card type list)"]
    B["inner-resizer\n(vertical drag handle)"]
    C["cards-pane\n(card tree)"]
  end
  subgraph "el-main (center)"
    D["el-tabs\n- CardMarket\n- CardEditorHost\n- RelationGraphPanel"]
  end
  subgraph "el-aside (right)"
    E["AssistantPanel\n(non-chapter card)"]
    F["el-tabs (chapter card)\n- AssistantPanel\n- ContextPanel\n- ChapterToolsPanel\n- OutlinePanel"]
  end
  A --> B --> C
  C -->|"card selection"| D
  D -->|"activeCard"| E
  D -->|"isChapterContent"| F
```

Sources: [frontend/src/renderer/src/views/Editor.vue:2-195]()

---

## Left Sidebar

The left sidebar is split vertically into two panes separated by an `inner-resizer` drag handle ([frontend/src/renderer/src/views/Editor.vue:503-522]()).

- **Upper pane** (`types-pane`): lists all card types from `cardStore.cardTypes`. Each type item is `draggable="true"`.
- **Lower pane** (`cards-pane`): shows the project card tree plus toolbar actions.

### Card Type Pane

The upper pane height starts at `180px` and is adjustable between `120px` and `400px` via `startResizingInner`. Card type items support two drag interactions:

| Drag action | Handler | Result |
|---|---|---|
| Type → cards-pane blank area | `onCardsPaneDrop` | Creates a root-level card with that type |
| Type → tree node | `onExternalDropToNode` | Creates a child card under the target node |
| Card instance → types-pane | `onTypesPaneDrop` | Promotes the card's schema to a new card type via `createCardType` |

Sources: [frontend/src/renderer/src/views/Editor.vue:524-577]()

### Card Tree Pane

The lower pane renders the `el-tree` component over `groupedTree`, a computed view of `cardTree` from `useCardStore`.

**Toolbar buttons in the cards-pane:**

| Button | Condition | Action |
|---|---|---|
| 新建卡片 | always | Opens `isCreateCardDialogVisible` dialog |
| 导入卡片 | `!isFreeProject` | Opens `importDialog` |
| 导出卡片 | always | Opens `CardExportDialog` |
| 删除选中 (N) | `selectedCardIds.length > 0` | Calls `batchDeleteCards()` |

Sources: [frontend/src/renderer/src/views/Editor.vue:26-37]()

---

## Virtual Grouping

When a parent node has more than 2 children of the same card type, `buildGroupedNodes` inserts a virtual group node into the displayed tree. This grouping is purely frontend-local — the backend data is unaffected.

**Virtual grouping logic: `buildGroupedNodes`**

```mermaid
flowchart TD
    A["Input: nodes[]"] --> B{"node.__isGroup?"}
    B -- yes --> C["Recurse into children only"]
    B -- no --> D["Count children by card_type.name"]
    D --> E{"any type count > 2?"}
    E -- no --> F["Keep children flat"]
    E -- yes --> G["Create virtual group node\nid: 'group:{parentId}:{typeName}'\n__isGroup: true"]
    G --> H["Types with count <= 2 remain flat"]
    G --> I["Recurse into group children"]
    F --> J["Output grouped tree"]
    H --> J
    I --> J
```

Group nodes have the shape:
```
{ id: "group:{parentId}:{typeName}", title: typeName, __isGroup: true, __groupType: typeName, __parentCardId: parentId, children: [...] }
```

The computed property `groupedTree` applies `buildGroupedNodes` over `cardTree.value`.

Sources: [frontend/src/renderer/src/views/Editor.vue:411-468]()

---

## Card Selection

The tree supports single-click, Ctrl-click (jump select), and Shift-click (range select).

**Selection model:**

| Reactive ref | Type | Purpose |
|---|---|---|
| `selectedCardIds` | `number[]` | Currently multi-selected card IDs |
| `lastSelectedCardId` | `number \| null` | Anchor for Shift-range selection |
| `activeCardId` (in store) | `number \| null` | Card currently open in the editor |

**Click dispatch in `handleCardClick`:**

```mermaid
flowchart TD
    Click["handleCardClick(event, data)"] --> GroupCheck{"data.__isGroup?"}
    GroupCheck -- yes --> Delegate["handleNodeClick(data)\n(expand/collapse only)"]
    GroupCheck -- no --> CtrlCheck{"event.ctrlKey or metaKey?"}
    CtrlCheck -- yes --> ToggleId["Toggle cardId in selectedCardIds"]
    CtrlCheck -- no --> ShiftCheck{"event.shiftKey\n&& lastSelectedCardId?"}
    ShiftCheck -- yes --> RangeSelect["Flatten groupedTree,\nslice min..max index,\nassign to selectedCardIds"]
    ShiftCheck -- no --> Plain["Clear selectedCardIds,\ncall handleNodeClick"]
    Plain --> SetActive["cardStore.setActiveCard(data.id)\nactiveTab = editor\nassistantStore.addAutoRef(...)"]
```

Sources: [frontend/src/renderer/src/views/Editor.vue:808-889]()

---

## Drag-and-Drop

The tree uses two parallel drag systems:

1. **`el-tree` native drag**: handles reordering and reparenting within the project's card tree, governed by `handleAllowDrag`, `handleAllowDrop`, and `handleNodeDrop`.
2. **HTML5 drag events**: handled by `onCardsPaneDrop`, `onTypesPaneDrop`, and `onExternalDropToNode` for external sources (type list, cross-project free cards).

**Data transfer keys used:**

| Key | Set by | Consumed by |
|---|---|---|
| `application/x-card-type-id` | `onTypeDragStart` | `onCardsPaneDrop`, `onExternalDropToNode` |
| `application/x-free-card-id` | IdeasHome view | `onCardsPaneDrop`, `onExternalDropToNode` |

### `handleNodeDrop` Logic

```mermaid
flowchart TD
    Drop["handleNodeDrop(draggingNode, dropNode, dropType)"] --> GroupInner{"dropNode.__isGroup\n&& dropType == inner?"}
    GroupInner -- yes --> MoveRoot["modifyCard: parent_id=null\nbatchReorder not needed"]
    GroupInner -- no --> InnerCheck{"dropType == inner?"}
    InnerCheck -- yes --> MoveChild["modifyCard: parent_id=targetCard.id"]
    InnerCheck -- no --> ReorderSiblings["Build new sibling order\n(insert before or after target)\nbatchReorderCards({ updates })"]
    MoveRoot --> Refresh["fetchCards + recordOperation\nupdateProjectStructureContext"]
    MoveChild --> Refresh
    ReorderSiblings --> Refresh
```

`batchReorderCards` is called via a dynamic import from `@renderer/api/cards` and sends `{ card_id, display_order, parent_id }` tuples for all affected siblings.

Sources: [frontend/src/renderer/src/views/Editor.vue:579-804]()

---

## Context Menus

Each tree node renders an `el-dropdown` with `trigger="contextmenu"`. Commands are dispatched through `handleContextCommand(cmd, data)`.

**Per-node context menu commands:**

| Command | Applies to | Behavior |
|---|---|---|
| `create-child` | card node | Opens create dialog with `parent_id = data.id` |
| `rename` | card node | Opens inline rename dialog |
| `edit-structure` | card node | Opens `SchemaStudio` for the card |
| `add-as-reference` | card node | Adds card to assistant injected references |
| `delete` | card node (single selection) | Calls `cardStore.removeCard` |
| `batch-delete` | card node (multi-selection) | Calls `batchDeleteCards()` |
| `create-child-in-group` | group node | Creates child under the group's `__parentCardId` |
| `delete-group` | group node | Deletes all cards in the group |

A blank-area context menu (triggered by `onSidebarContextMenu`) is implemented via a manually positioned `el-dropdown` with `trigger="manual"`, providing a "New Card" option.

Sources: [frontend/src/renderer/src/views/Editor.vue:55-101]()

---

## Center Panel (Main Tabs)

The main content area has three tabs:

| Tab name | Component | Purpose |
|---|---|---|
| 卡片库 | `CardMarket` | Browse all cards in the project |
| 编辑器 | `CardEditorHost` | Edit the currently selected card |
| 关系图管理 | `RelationGraphPanel` | Manage entity relation graph |

`CardEditorHost` receives `activeCard` and `prefetchedContext`. When no card is selected, a placeholder `el-empty` is shown. The `relationGraphRefreshSeq` counter is incremented to trigger `RelationGraphPanel` refreshes.

Sources: [frontend/src/renderer/src/views/Editor.vue:108-123]()

---

## Right Panel (Assistant Sidebar)

The right panel adapts based on whether the active card is a chapter-content card (`isChapterContent` computed).

**Right panel structure: code entities**

```mermaid
flowchart TD
    RightSidebar["el-aside.assistant-sidebar"] --> IsChapter{"isChapterContent?"}
    IsChapter -- no --> SingleAssistant["AssistantPanel\n(props: resolvedContext,\nllmConfigId, promptName,\ntemperature, maxTokens,\neffectiveSchema)"]
    IsChapter -- yes --> Tabs["el-tabs (activeRightTab)"]
    Tabs --> Tab1["tab: assistant\nAssistantPanel"]
    Tabs --> Tab2["tab: context\nContextPanel\n(props: projectId, prefetched,\nvolumeNumber, chapterNumber,\nparticipants)"]
    Tabs --> Tab3["tab: extract\nChapterToolsPanel"]
    Tabs --> Tab4["tab: outline\nOutlinePanel\n(props: activeCard,\nvolumeNumber, chapterNumber)"]
```

`AssistantPanel` events handled by `Editor.vue`:

| Event | Handler |
|---|---|
| `@refresh-context` | `refreshAssistantContext()` |
| `@reset-selection` | `resetAssistantSelection()` |
| `@finalize` | `assistantFinalize()` |
| `@jump-to-card` | `handleJumpToCard()` |

`ContextPanel` emits `@update:participants` and `@context-updated`, which feed assembled context back into `prefetchedContext` for use by `CardEditorHost`.

Sources: [frontend/src/renderer/src/views/Editor.vue:126-194]()

---

## Batch Card Operations

### Batch Delete

`batchDeleteCards()` filters out descendant cards that would be cascade-deleted by the backend anyway, then calls `cardStore.removeCard(cardId)` only for top-level cards in the selection. Confirms via `ElMessageBox.confirm` before proceeding.

```mermaid
flowchart TD
    BD["batchDeleteCards()"] --> Confirm["ElMessageBox.confirm"]
    Confirm --> Filter["isDescendantOfSelected(cardId)\nfor each selected id"]
    Filter --> TopLevel["cardsToDelete = only top-level selected cards"]
    TopLevel --> Loop["for each top-level card:\ncardStore.removeCard(cardId)"]
    Loop --> Record["assistantStore.recordOperation\nfor ALL selected cards"]
    Record --> Clear["selectedCardIds = []"]
```

Sources: [frontend/src/renderer/src/views/Editor.vue:897-986]()

---

## Import Cards Dialog

The `importDialog` state manages importing cards from another project into the current project. Uses `copyCard(id, { target_project_id, parent_id })` for each selected card.

**Filter controls available:**
- Source project selector
- Title search input
- Card type multi-select filter
- Target parent node selector (`el-tree-select` over `cardTree`)

Sources: [frontend/src/renderer/src/views/Editor.vue:232-268](), [frontend/src/renderer/src/views/Editor.vue:348-394]()

---

## Card Creation Dialog

`isCreateCardDialogVisible` controls a modal form with fields:

| Field | Component | Binds to |
|---|---|---|
| Title | `el-input` | `newCardForm.title` |
| Card type | `el-select` | `newCardForm.card_type_id` |
| Parent card (optional) | `el-tree-select` | `newCardForm.parent_id` |

On confirm, `handleCreateCard()` calls `cardStore.addCard(newCardForm)`.

Sources: [frontend/src/renderer/src/views/Editor.vue:197-230]()

---

## State and Store Integration

**Component-to-store wiring:**

```mermaid
flowchart LR
    Editor["Editor.vue"] -->|"storeToRefs"| CS["useCardStore\n- cardTree\n- activeCard\n- cards\n- cardTypes"]
    Editor -->|"storeToRefs"| ES["useEditorStore\n- expandedKeys"]
    Editor -->|"storeToRefs"| PS["useProjectStore\n- currentProject"]
    Editor -->|"direct"| AS["useAssistantStore\n- addAutoRef\n- recordOperation\n- updateActiveCard\n- updateProjectStructureContext"]
```

**Watchers in `Editor.vue`:**

| Watched value | Effect |
|---|---|
| `activeCard` | Calls `assistantStore.addAutoRef`, `updateActiveCard`, `updateProjectStructureContext` |
| `projectStore.currentProject` | Loads operation history, updates card type list, rebuilds structure context |
| `cards.length` | Auto-triggers `updateProjectStructureContext` on card count change |

Sources: [frontend/src/renderer/src/views/Editor.vue:989-1030](), [frontend/src/renderer/src/stores/useCardStore.ts:50-292]()

---

## `useCardStore` — Tree Construction

The card tree powering `groupedTree` is built by `buildCardTree` inside `useCardStore`. It converts the flat `cards` array into a nested `CardNode[]` hierarchy sorted by `display_order` at each level.

Sources: [frontend/src/renderer/src/stores/useCardStore.ts:22-47]()

---

## Icon Mapping

Card type icons are resolved by `getIconByCardType(typeName)`, which maps card type names to Element Plus icons (e.g., `User`, `Notebook`, `Document`, `Connection`). Group nodes use `data.__groupType` as the lookup key.

Sources: [frontend/src/renderer/src/views/Editor.vue:288-299](), [frontend/src/renderer/src/views/Editor.vue:64-65]()

---

# Page: Chapter Editor

# Chapter Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue

</details>



This page documents the `CodeMirrorEditor` component, which is the primary writing surface for chapter-type cards. It covers the CodeMirror editor setup, the toolbar controls, three AI generation modes (continuation, polish, expand), the inline highlight system, the context-menu quick-edit flow, and the post-save dynamic information and relation extraction pipelines.

For the broader editor workspace that hosts this component alongside the card tree and assistant panel, see [Editor View](#6.3). For the AI streaming infrastructure that this component consumes, see [Content Generation Endpoints](#4.2). For the relation graph that receives extracted relations, see [Relation Graph](#5.1).

---

## Component Overview

The chapter editor is implemented as a single Vue 3 component at [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue]().

It is instantiated when a chapter-type card is selected in the editor view. It receives the card data, optional chapter metadata, prefetched context, and context parameters as props, and exposes `handleSave` and `restoreContent` for the parent to call directly.

**Props**

| Prop | Type | Purpose |
|---|---|---|
| `card` | `CardRead` | The card being edited |
| `chapter` | `any` | Optional chapter-level data override (volume/chapter numbers, entity list) |
| `prefetched` | `any \| null` | Pre-assembled context (facts subgraph) from the context assembly system |
| `contextParams` | `object` | Scope overrides: `project_id`, `volume_number`, `chapter_number`, `participants`, `extra_context_fn` |

**Emits**

| Event | Payload | Purpose |
|---|---|---|
| `update:chapter` | chapter object | Propagates content changes upward when in chapter mode |
| `save` | — | Delegates save to parent in chapter mode |
| `switch-tab` | tab string | Requests the parent to switch the active tab |
| `update:dirty` | boolean | Notifies the parent when unsaved changes exist |

**Exposed methods**

| Method | Purpose |
|---|---|
| `handleSave(newTitle?)` | Persists card content; triggers auto-extraction if configured |
| `restoreContent(versionContent)` | Loads a historical version into the editor without marking it dirty |

Sources: [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:279-285](), [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:1796-1799]()

---

## Editor Initialization

The CodeMirror 6 editor is created inside `initEditor()`, called from `onMounted`.

**Editor State Structure**

```mermaid
flowchart TD
    initEditor["initEditor()"] --> createState["EditorState.create()"]
    createState --> extensions["Extensions"]
    extensions --> history_ext["history()"]
    extensions --> keymap_ext["keymap (custom + default + history)"]
    extensions --> lineWrapping["EditorView.lineWrapping"]
    extensions --> highlightField["highlightField (StateField)"]
    extensions --> themeExt["EditorView.theme (height:100%)"]
    extensions --> txFilter["StateField transactionFilter\n(guard pendingAiEdit)"]
    extensions --> domHandlers["EditorView.domEventHandlers\n(mousedown → clearHighlight)"]
    extensions --> updateListener["EditorView.updateListener\n(wordCount, dirty, localCard sync)"]
```

Sources: [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:664-774]()

**Key keymap bindings**

| Key | Action |
|---|---|
| `Enter` | `insertNewline` (explicit, prevents browser default) |
| `Ctrl/Cmd+S` | `handleSave()` |

The editor height is locked to `100%` of its container. Scrolling is handled by `.cm-scroller` with `overflow-y: auto`, so the editor never expands beyond its flex-allocated space.

Sources: [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:673-690](), [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:700-706]()

---

## Toolbar Controls

The toolbar is divided into two labeled groups separated by a divider.

**Edit group**

| Control | Reactive ref | Options |
|---|---|---|
| Font size dropdown | `fontSize` | 14, 16, 18, 20 px |
| Line height dropdown | `lineHeight` | 1.4, 1.6, 1.8, 2.0 |

These are applied via CSS `v-bind` directly inside the scoped style block: `font-size: v-bind(fontSizePx)` and `line-height: v-bind(lineHeightStr)`.

**AI group**

| Control | Function | Notes |
|---|---|---|
| 续写 (Continue) | `executeAIContinuation()` | Appends to end of document |
| 润色 (Polish) | `executePolish()` → `executeAIEdit()` | Replaces selection; prompt selectable |
| 扩写 (Expand) | `executeExpand()` → `executeAIEdit()` | Replaces selection; prompt selectable |
| 中断 (Interrupt) | `interruptStream()` | Cancels active `streamHandle` |
| `AIPerCardParams` | — | Per-card model/prompt configuration widget |

Each split button (润色, 扩写) has a dropdown to select which named prompt to use (`currentPolishPrompt`, `currentExpandPrompt`). Available prompts are loaded from `getAIConfigOptions()` at mount time via `loadPrompts()`.

Sources: [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:3-108](), [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:778-807]()

---

## AI Generation Modes

All three AI modes ultimately call `executeAIGeneration()`, which drives the streaming generation and manages the editor state.

### Generation Flow

```mermaid
flowchart TD
    A["executeAIContinuation()"] -->|"append mode"| G
    B["executePolish()\nexecuteExpand()"] --> C["executeAIEdit(promptName, userReq?, selectionInput?)"]
    CM["handleContextMenuPolish()\nhandleContextMenuExpand()"] --> C
    C -->|"replace mode"| G
    G["executeAIGeneration(requestData, replaceMode, taskName, from?, to?)"]
    G --> H["generateContinuationStreaming()\nfrom api/ai"]
    H -->|"onChunk"| I{"replaceMode?"}
    I -->|"false (续写)"| J["appendAtEnd(delta)\nupdateHighlight()"]
    I -->|"true (润色/扩写)"| K["insert after originalTo\nupdatePendingAiEdit.previewTo\nsetCompareHighlight()"]
    H -->|"onDone"| L["aiLoading=false\nstreamHandle=null\npendingAiEdit.generating=false"]
    H -->|"onError"| M["remove preview text\nclearHighlight()"]
```

Sources: [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:961-1033](), [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:1045-1051](), [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:1145-1247](), [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:1285-1407]()

### Context Assembly for Continuation

Before firing the request, `executeAIContinuation` and `executeAIEdit` resolve the card's `ai_context_template` using `resolveTemplate()` from `@renderer/services/contextResolver`. The resolved text is prepended to `context_info` as `【引用上下文】`.

For polish/expand, `context_info` additionally includes:
- `【上文】` — up to 1000 characters before the selection
- `【需要{promptName}的内容】` — the selected text
- `【下文】` — up to 500 characters after the selection
- `【用户要求】` — optional user-supplied instruction from the context menu

`applyContinuationScope()` stamps `project_id`, `volume_number`, and `chapter_number` onto the request, resolved from `contextParams`, `localCard.content`, or `projectStore.currentProject`.

Sources: [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:961-1033](), [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:1192-1246](), [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:1413-1433]()

### Participant Extraction

Three helper functions derive the participant list from `localCard.content.entity_list`:

| Function | Output | Usage |
|---|---|---|
| `extractParticipantsForCurrentChapter()` | `string[]` (up to 6) | Continuation requests |
| `extractCharacterParticipantsForCurrentChapter()` | `string[]` (up to 6, characters only) | — |
| `extractParticipantsWithTypeForCurrentChapter()` | `{ name, type }[]` (up to 10) | Dynamic info extraction, relation extraction |

Sources: [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:1435-1502]()

---

## Highlight System

The highlight system is built on CodeMirror 6's `StateEffect` and `StateField` APIs.

### Highlight State Machine

```mermaid
stateDiagram-v2
    [*] --> None : "editor init"
    None --> SingleHighlight : "setHighlight(from, to)\nsetHighlightEffect {mode:'single'}"
    SingleHighlight --> CompareHighlight : "setCompareHighlight()\nsetHighlightEffect {mode:'compare'}"
    CompareHighlight --> CompareHighlight : "updateHighlight() during streaming"
    SingleHighlight --> SingleHighlight : "updateHighlight() during continuation"
    SingleHighlight --> None : "clearHighlight() or mousedown"
    CompareHighlight --> None : "acceptPendingAiEdit()\nrejectPendingAiEdit()"
    None --> None : "clearHighlight()"
```

Sources: [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:298-335](), [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:539-593]()

**CSS classes applied by decorations**

| StateEffect payload mode | Decoration class | Visual meaning |
|---|---|---|
| `'single'` | `cm-ai-highlight` | Animated gradient — newly generated text |
| `'compare'` original range | `cm-ai-original-highlight` | Greyed-out — original text before replacement |
| `'compare'` preview range | `cm-ai-preview-highlight` | Blue-tinted — AI proposed replacement |

Clicking anywhere in the editor while no `pendingAiEdit` is active triggers `clearHighlight()`.

Sources: [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:2055-2113]()

---

## Pending AI Edit (Replace/Review Flow)

When `executeAIGeneration` runs in replace mode (`replaceMode = true`), it does not immediately overwrite the selected text. Instead it inserts the AI output *after* the original selection, displays a comparison highlight, and blocks user edits via the `StateField transactionFilter` until the user resolves the review bar.

**`pendingAiEdit` shape**

```typescript
{
  originalFrom: number   // start of original selection
  originalTo:   number   // end of original selection
  originalText: string   // captured text
  previewFrom:  number   // start of AI-generated preview
  previewTo:    number   // end of AI-generated preview (grows during stream)
  generating:   boolean  // true while stream is active
}
```

**Resolution actions**

| Button | Function | Behaviour |
|---|---|---|
| 接受并替换 | `acceptPendingAiEdit()` | Replaces `originalFrom..previewTo` with preview text; clears highlight |
| 拒绝并还原 | `rejectPendingAiEdit()` | Deletes preview range; restores cursor to `originalTo`; cancels stream if still running |

`runWithPendingPreviewMutation()` temporarily sets `allowPendingPreviewDocMutation = true` to bypass the transaction guard when the component itself needs to mutate the document.

Sources: [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:510-537](), [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:1249-1283](), [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:706-715]()

---

## Context Menu (Right-Click Quick Edit)

Right-clicking on selected text intercepts the browser's default context menu and displays a floating custom popup rendered via `<Teleport to="body">`.

### Context Menu Flow

```mermaid
sequenceDiagram
    participant U as "User"
    participant CM as "handleEditorContextMenu()"
    participant Menu as "contextMenu reactive"
    participant AI as "executeAIEdit()"

    U->>CM: "right-click with selection"
    CM->>CM: "getSelectedText() → selection"
    CM->>Menu: "visible=true, expanded=false\nsetHighlight(selection.from, to)"
    U->>Menu: "click 快速编辑"
    Menu->>Menu: "expandContextMenu()\nexpanded=true"
    U->>Menu: "type requirement, click 润色/扩写"
    Menu->>AI: "handleContextMenuPolish()\nor handleContextMenuExpand()"
    AI->>AI: "closeContextMenu()\nexecuteAIEdit(prompt, requirement, selectedText)"
```

Sources: [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:1053-1143](), [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:139-190]()

The menu closes on `Escape` key (`handleKeyDown`), click outside the popup (`handleClickOutside`), or after an action is dispatched.

---

## Save and Auto-Extraction Pipeline

`handleSave()` performs a full card update via `cardStore.modifyCard()` with `needs_confirmation: false` to clear any pending AI modification state. After a successful save, it checks two `localStorage` flags to decide whether to automatically trigger downstream extraction:

| Flag key | Enables |
|---|---|
| `nf:chapter:auto_extract_dynamic_on_save` | Dynamic info extraction |
| `nf:chapter:auto_extract_relations_on_save` | Relation extraction |

These only trigger for cards whose `card_type.name` is `'章节正文'`.

```mermaid
flowchart TD
    save["handleSave()"] --> update["cardStore.modifyCard()\nneeds_confirmation=false"]
    update --> resetDirty["originalContent = getText()\nisDirty = false"]
    resetDirty --> check{"typeName === '章节正文'\nAND auto flags set?"}
    check -->|"No"| done["done"]
    check -->|"Yes"| llmId["resolveLlmConfigId()"]
    llmId -->|"found"| dynCheck{"needDynamic?"}
    dynCheck -->|"Yes"| extractDynamic["extractDynamicInfoWithLlm(llmConfigId)"]
    dynCheck -->|"No"| relCheck{"needRelations?"}
    extractDynamic --> relCheck
    relCheck -->|"Yes"| extractRelations["extractRelationsWithLlm(llmConfigId)"]
    relCheck -->|"No"| done
    extractRelations --> done
    llmId -->|"not found"| warn["ElMessage.warning"]
```

Sources: [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:853-906](), [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:480-498]()

---

## Dynamic Information Extraction

Dynamic information extraction parses chapter text to update character cards with new state (inventory, relationships, status, etc.).

**Functions involved**

| Function | API call | Mode |
|---|---|---|
| `extractDynamicInfoWithLlm(llmConfigId)` | `extractDynamicInfoOnly()` | Always extracts; if `previewBeforeUpdate`, opens dialog; otherwise calls `updateDynamicInfoOnly()` directly |
| `confirmApplyUpdates()` | `updateDynamicInfoOnly()` | Applies the reviewed `UpdateDynamicInfoOutput` and refreshes cards |
| `removePreviewItem(roleName, catKey, index)` | — | Removes an entry from `previewData` before confirmation |

The preview dialog (`previewDialogVisible`) displays extracted info per role per category in tables with delete buttons.

The `editorStore.setTriggerExtractDynamicInfo()` callback allows the sibling panel (ChapterToolsPanel) to invoke extraction without directly coupling to this component.

Sources: [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:1506-1605](), [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:192-214]()

---

## Relation Extraction

Relation extraction parses the chapter text for entity relationships and ingests them into the knowledge graph.

**Functions involved**

| Function | API call | Notes |
|---|---|---|
| `handleIngestRelations()` | `extractRelationsOnly()` | Called manually; merges `formatFactsFromContext(props.prefetched)` into the text before calling |
| `extractRelationsWithLlm(llmConfigId)` | `extractRelationsOnly()` | Called from auto-extract or via `nf:extract-relations` custom event |
| `confirmIngestRelationsFromPreview()` | `ingestRelationsFromPreview()` | Writes confirmed relations to the knowledge graph |

The preview dialog (`relationsPreviewVisible`) renders a table of `RelationItem` entries with `a`, `kind`, `b`, addressing information, recent dialogues, and event summaries.

Sources: [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:1607-1702](), [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:216-255]()

---

## External Event Integration

The component registers two `window` custom event listeners at mount time that allow the sibling ChapterToolsPanel to trigger extraction:

| Event name | Handler | Purpose |
|---|---|---|
| `nf:extract-dynamic-info` | `handleExtractDynamicInfoEvent()` | Triggers `extractDynamicInfoWithLlm()` |
| `nf:extract-relations` | `handleExtractRelationsEvent()` | Triggers `extractRelationsWithLlm()` |

Both listeners are removed in `onUnmounted`.

The component also registers callbacks with `useEditorStore`:

| Store setter | Callback purpose |
|---|---|
| `editorStore.setTriggerExtractDynamicInfo()` | Exposes dynamic extraction to right-panel |
| `editorStore.setApplyChapterReplacements()` | Allows replacing text ranges by search-and-replace pairs (used by assistant tools) |

Sources: [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:1506-1526](), [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:1704-1720](), [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:1738-1761]()

---

## State and Store Dependencies

```mermaid
flowchart LR
    CME["CodeMirrorEditor.vue"]

    CME -->|"modifyCard()"| cardStore["useCardStore"]
    CME -->|"currentProject.id"| projectStore["useProjectStore"]
    CME -->|"getByCardId()\nsetForCard()"| perCardStore["usePerCardAISettingsStore"]
    CME -->|"setTriggerExtractDynamicInfo()\nsetApplyChapterReplacements()\nsetCurrentContextInfo()"| editorStore["useEditorStore"]

    CME -->|"generateContinuationStreaming()"| aiApi["api/ai"]
    CME -->|"extractDynamicInfoOnly()\nupdateDynamicInfoOnly()\nextractRelationsOnly()\ningestRelationsFromPreview()"| memApi["api/memory"]
    CME -->|"getCardAIParams()\nupdateCardAIParams()"| settingApi["api/setting"]
    CME -->|"getAIConfigOptions()"| aiConfigApi["api/ai (getAIConfigOptions)"]
    CME -->|"resolveTemplate()"| ctxResolver["services/contextResolver"]
```

Sources: [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:259-274]()

---

## External Content Sync

A `watch` on `props.card.content` detects external modifications (e.g., from the Inspiration Assistant updating the card via API) and synchronises the CodeMirror document without triggering the dirty state:

```
props.card.content changes
  → compare newText vs currentText AND vs originalContent
  → if both differ: setText(newText), originalContent = newText, isDirty = false
```

This prevents the editor from marking itself dirty after an external write, while still reflecting the latest content.

Sources: [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:398-437]()

---

## Per-Card AI Parameter Resolution

The component uses `usePerCardAISettingsStore` together with a backend call to `getCardAIParams()` to resolve which LLM configuration and prompt to use for generation. Resolution order:

1. Backend effective params (`effective_params` from `getCardAIParams`) — these reflect type-level defaults possibly overridden at the instance level.
2. Local store (`perCardStore.getByCardId()`).
3. Preset map in `getPresetForType()` keyed by card type name.

Helper functions used at call time:

| Function | Returns |
|---|---|
| `resolveLlmConfigId()` | `number \| undefined` — LLM config to use |
| `resolvePromptName()` | `string \| undefined` — prompt name for continuation |
| `resolveSampling()` | `{ temperature, max_tokens, timeout }` |

Sources: [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:352-396](), [frontend/src/renderer/src/components/editors/CodeMirrorEditor.vue:908-921]()

---

# Page: Card Editor and Dynamic Forms

# Card Editor and Dynamic Forms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/renderer/src/components/cards/GenericCardEditor.vue
- frontend/src/renderer/src/components/dynamic-form/ModelDrivenForm.vue
- frontend/src/renderer/src/components/dynamic-form/fields/ArrayField.vue
- frontend/src/renderer/src/components/dynamic-form/fields/BooleanField.vue
- frontend/src/renderer/src/components/dynamic-form/fields/NumberField.vue
- frontend/src/renderer/src/components/dynamic-form/fields/TupleField.vue
- frontend/src/renderer/src/components/panels/OutlinePanel.vue

</details>



This page covers the card editing layer of the NovelForge frontend: the `GenericCardEditor` shell component, the schema-driven `ModelDrivenForm` and its field components, the AI generation pipeline that populates form fields via instruction streaming, the per-card AI parameter system, and the context template drawer.

For the chapter-specific text editing surface (CodeMirror, AI continuation, polish), see [Chapter Editor](#6.4). For how JSON schemas are defined and managed, including Schema Studio, see [Schema System](#2.3). For the instruction stream generation backend, see [Instruction Stream Generation](#4.3).

---

## Component Overview

`GenericCardEditor` acts as the universal editing shell for any card type. It conditionally renders either a **custom content editor** (e.g., `CodeMirrorEditor` for chapter cards) or a **schema-driven form editor** for all other card types.

**Component Role Map**

| Component | File | Role |
|-----------|------|------|
| `GenericCardEditor` | `components/cards/GenericCardEditor.vue` | Top-level editor shell; orchestrates all sub-components |
| `ModelDrivenForm` | `components/dynamic-form/ModelDrivenForm.vue` | Renders form fields from a JSON Schema |
| `SectionedForm` | `components/dynamic-form/SectionedForm.vue` | Wraps `ModelDrivenForm` with tabbed or grouped sections |
| `ArrayField` | `components/dynamic-form/fields/ArrayField.vue` | Renders `array`-type schema fields |
| `TupleField` | `components/dynamic-form/fields/TupleField.vue` | Renders fixed-length `array` with `prefixItems` |
| `NumberField` | `components/dynamic-form/fields/NumberField.vue` | Renders `number`/`integer` schema fields |
| `BooleanField` | `components/dynamic-form/fields/BooleanField.vue` | Renders `boolean` schema fields |
| `StringField` | `components/dynamic-form/fields/StringField.vue` | Renders `string` schema fields |
| `EnumField` | `components/dynamic-form/fields/EnumField.vue` | Renders `enum`-constrained fields |
| `ObjectField` | `components/dynamic-form/fields/ObjectField.vue` | Renders nested object fields |
| `FallbackField` | `components/dynamic-form/fields/FallbackField.vue` | Fallback for unsupported field types |
| `EditorHeader` | `components/common/EditorHeader.vue` | Top bar: title, save, generate, version, context buttons |
| `ContextDrawer` | `components/common/ContextDrawer.vue` | Slide-out panel for editing `ai_context_template` |
| `AIPerCardParams` | `components/common/AIPerCardParams.vue` | Inline per-card AI parameter configurator |
| `InitialPromptDialog` | `components/generation/InitialPromptDialog.vue` | Dialog to collect user prompt before generation |
| `GenerationPanel` | `components/generation/GenerationPanel.vue` | Floating panel showing real-time instruction execution |
| `InstructionExecutor` | `services/instructionExecutor.ts` | Applies streaming instructions to local form data |
| `CardVersionsDialog` | `components/common/CardVersionsDialog.vue` | Browses and restores saved versions |
| `SchemaStudio` | `components/shared/SchemaStudio.vue` | Per-card schema editor (opened via "Structure" button) |

Sources: [frontend/src/renderer/src/components/cards/GenericCardEditor.vue:1-106]()

---

## GenericCardEditor Shell

**GenericCardEditor structural layout**

```mermaid
graph TD
  GCE["GenericCardEditor"]
  EH["EditorHeader\n(title, save, generate, context, versions)"]
  CCE["Custom Content Editor\n(CodeMirrorEditor / MarkdownTextEditor)"]
  FE["Form Editor\n(default path)"]
  TB["Toolbar: AIPerCardParams + SchemaStudio button"]
  MDF["ModelDrivenForm / SectionedForm"]
  CD["ContextDrawer"]
  CRSD["CardReferenceSelectorDialog"]
  CVD["CardVersionsDialog"]
  SS["SchemaStudio"]
  IPD["InitialPromptDialog"]
  GP["GenerationPanel"]

  GCE --> EH
  GCE --> CCE
  GCE --> FE
  FE --> TB
  FE --> MDF
  GCE --> CD
  GCE --> CRSD
  GCE --> CVD
  GCE --> SS
  GCE --> IPD
  GCE --> GP
```

Sources: [frontend/src/renderer/src/components/cards/GenericCardEditor.vue:1-106]()

### Editor Mode Selection

`GenericCardEditor` inspects `card.card_type.editor_component` to decide which editing surface to use. If the card type specifies a known component name (e.g., `"CodeMirrorEditor"`, `"MarkdownTextEditor"`), that component is loaded asynchronously. Otherwise, the default form editor is rendered.

[frontend/src/renderer/src/components/cards/GenericCardEditor.vue:173-190]()

```
contentEditorMap = {
  CodeMirrorEditor: async import of CodeMirrorEditor.vue,
  MarkdownTextEditor: async import of MarkdownTextEditor.vue,
}
activeContentEditor = computed from card_type.editor_component
```

If `activeContentEditor` is non-null, the custom editor is rendered; otherwise the form path runs.

### State Management

Key reactive state in `GenericCardEditor`:

| Ref | Purpose |
|-----|---------|
| `localData` | Working copy of `card.content` (form data) |
| `originalData` | Snapshot of last-saved content for dirty detection |
| `titleProxy` | Synced with `card.title`; also writes back to `localData.title` |
| `localAiContextTemplate` | Working copy of `card.ai_context_template` |
| `schema` | Effective JSON Schema loaded from backend |
| `wrapperName` | Key name if schema has a single wrapping object property |
| `innerSchema` / `innerData` | Unwrapped schema/data when `wrapperName` is set |
| `sections` | Section config for `SectionedForm` layout |
| `editingParams` | Per-card AI parameters (model, prompt, temp, tokens) |

`isDirty` is a computed that compares `localData`, `titleProxy`, and `localAiContextTemplate` against their originals. For custom content editors, it delegates to `contentEditorDirty`.

Sources: [frontend/src/renderer/src/components/cards/GenericCardEditor.vue:220-294]()

---

## Schema Loading and Wrapper Detection

`loadSchemaForCard` is called whenever the active card changes. It:

1. Calls `getCardSchema(card.id)` to retrieve `effective_schema` from the backend (per-card override takes priority over card-type default).
2. Falls back to `schemaService.getSchema(typeName)` if the backend returns nothing.
3. Detects a **wrapper schema**: if the top-level schema has exactly one property and that property is an object or `$ref`, the editor "unwraps" it — the form binds to `innerData` (the nested object), not `localData` (the outer wrapper).
4. Computes `sections` via `mergeSections()` and `autoGroup()` from `uiLayoutService`, using `x-ui` metadata from the schema.

**Schema resolution flow**

```mermaid
flowchart TD
  A["loadSchemaForCard(card)"]
  B["getCardSchema(card.id)\nbackend API"]
  C{"effective_schema\nreturned?"}
  D["schema = effective_schema"]
  E["schemaService.getSchema(typeName)\nfallback"]
  F{"Single object\nproperty?"}
  G["Set wrapperName,\nresolve innerSchema via $ref"]
  H["No wrapper;\nuse schema directly"]
  I["Compute sections via\nmergeSections + autoGroup"]

  A --> B --> C
  C -->|yes| D
  C -->|no| E --> D
  D --> F
  F -->|yes| G --> I
  F -->|no| H --> I
```

Sources: [frontend/src/renderer/src/components/cards/GenericCardEditor.vue:415-466]()

---

## Dynamic Form System

### ModelDrivenForm

`ModelDrivenForm` iterates over a JSON Schema's `properties`, resolves each property's effective schema (handling `$ref`, `anyOf`, optional wrappers), and selects the appropriate field component.

**Field component selection logic in `getFieldComponent`:**

```mermaid
flowchart TD
  PS["propSchema"]
  RA["resolveActualSchema(propSchema)\nvia schemaFieldParser"]
  E{"has enum?"}
  EnumF["EnumField"]
  TA{"type == array\n+ prefixItems or anyOf?"}
  TF["TupleField"]
  SW{"type switch"}
  StrF["StringField"]
  NumF["NumberField"]
  BoolF["BooleanField"]
  ObjF["ObjectField"]
  ArrF["ArrayField"]
  FallF["FallbackField"]

  PS --> RA --> E
  E -->|yes| EnumF
  E -->|no| TA
  TA -->|yes| TF
  TA -->|no| SW
  SW -->|string| StrF
  SW -->|number / integer| NumF
  SW -->|boolean| BoolF
  SW -->|object| ObjF
  SW -->|array| ArrF
  SW -->|other| FallF
```

`visibleProperties` supports `includeFields` and `excludeFields` props for partial rendering, and `readonlyFields` for locking specific fields.

Sources: [frontend/src/renderer/src/components/dynamic-form/ModelDrivenForm.vue:58-119]()

### ArrayField

`ArrayField` renders schema fields of type `array`. Each item is rendered using one of three strategies based on the resolved item schema:

| Item type | Rendered as |
|-----------|-------------|
| `string`, `number`, `integer`, `boolean` | Corresponding simple field component |
| `array` with `prefixItems` or `anyOf` | `TupleField` |
| `object` or complex | Nested `ModelDrivenForm` |

Users can add items (via `addItem`) or remove them (via `removeItem`). `addItem` constructs a type-appropriate default value — `""` for strings, `0` for numbers, `false` for booleans, `{}` for objects.

Sources: [frontend/src/renderer/src/components/dynamic-form/fields/ArrayField.vue:60-196]()

### TupleField

`TupleField` handles fixed-position arrays defined with `prefixItems` (JSON Schema draft 2020-12) or `anyOf`. Each position has its own sub-schema, and each is rendered inline as a separate field component. Supported element types: `string`, `number`, `integer`, `boolean`. All positions are laid out horizontally.

Sources: [frontend/src/renderer/src/components/dynamic-form/fields/TupleField.vue:38-65]()

### NumberField

`NumberField` wraps `el-input-number`. When the schema type is `integer`, it enforces `step=1`, `precision=0`, and floors the value on change to prevent fractional input.

Sources: [frontend/src/renderer/src/components/dynamic-form/fields/NumberField.vue:1-47]()

### BooleanField

`BooleanField` renders an `el-switch`. It defaults to `false` when `modelValue` is `undefined`. The switch emits `update:modelValue` on toggle.

Sources: [frontend/src/renderer/src/components/dynamic-form/fields/BooleanField.vue:1-41]()

---

## AI Generation Workflow

Card content generation follows a multi-step pipeline initiated from the editor.

**Generation pipeline (code entities)**

```mermaid
sequenceDiagram
  participant U as "User"
  participant GCE as "GenericCardEditor"
  participant IPD as "InitialPromptDialog"
  participant IE as "InstructionExecutor"
  participant GP as "GenerationPanel"
  participant API as "generateWithInstructionStream()"

  U->>GCE: "Click Generate (handleGenerateClick)"
  GCE->>IPD: "showInitialPromptDialog = true"
  U->>IPD: "Enter prompt; confirm"
  IPD->>GCE: "handleStartGeneration(userPrompt, useExistingContent)"
  GCE->>GCE: "getCardSchema(card.id)"
  GCE->>GCE: "resolveTemplate(localAiContextTemplate)"
  GCE->>IE: "new InstructionExecutor(initialData)"
  GCE->>GP: "showGenerationPanel = true; reset()"
  GCE->>API: "performGeneration(...)"
  API-->>GCE: "onThinking(text)"
  GCE->>GP: "addMessage('thinking', text)"
  API-->>GCE: "onInstruction(instruction)"
  GCE->>IE: "execute(instruction)"
  IE-->>GCE: "getData()"
  GCE->>GCE: "localData / innerData updated"
  GCE->>GP: "addMessage('action', ...); incrementCompletedFields()"
  API-->>GCE: "onDone(success, message, finalData)"
  GCE->>GCE: "mergeWith finalData into localData"
  GCE->>GP: "finishGeneration(true)"
```

Sources: [frontend/src/renderer/src/components/cards/GenericCardEditor.vue:635-810]()

### Generation Steps in Detail

1. **`handleGenerateClick`** — Sets `showInitialPromptDialog = true`.
2. **`handleStartGeneration(userPrompt, useExistingContent)`** — Fetches `effective_schema` via `getCardSchema`, resolves the context template via `resolveTemplate`, creates an `InstructionExecutor` seeded with either the current form data or `{}`, then calls `performGeneration`.
3. **`performGeneration`** — Creates an `AbortController`, calls `generateWithInstructionStream` with the schema, context, and per-card AI params. Handles callbacks:
   - `onThinking` → `GenerationPanel.addMessage('thinking', ...)`
   - `onInstruction` → `InstructionExecutor.execute(instruction)`, then writes updated data back to `localData`/`innerData`
   - `onWarning` / `onError` → surface in `GenerationPanel`
   - `onDone` → merges `finalData` using lodash `mergeWith` (arrays are overwritten, not merged)

### Conversation Continuation

After initial generation, the user can send a follow-up message via `GenerationPanel`. `handleContinueGeneration(userMessage)` pushes the message to `conversationHistory` and calls `performGeneration` again with `useExistingContent = true`. The `conversationHistory` array is passed as `conversation_context` in the API request.

`handleRestartGeneration` resets `conversationHistory` and `InstructionExecutor`, then shows `InitialPromptDialog` again.

Sources: [frontend/src/renderer/src/components/cards/GenericCardEditor.vue:856-917]()

### Abort / Stop

`handlePauseGeneration` and `handleStopGeneration` both call `currentAbortController.abort()`. The API call catches `AbortError` and exits silently.

---

## Per-Card AI Parameters

Each card can override the AI parameters inherited from its card type. The `AIPerCardParams` component displays the active configuration inline in the editor toolbar.

**Parameter sources (priority order):**

```mermaid
flowchart LR
  Backend["getCardAIParams(card.id)\neffective_params from backend"]
  Preset["getPresetForType(typeName)\nhard-coded defaults map"]
  Store["usePerCardAISettingsStore\nlocal Pinia state"]
  LLM["First available LLMConfig\nas fallback llm_config_id"]

  Backend -->|"highest priority"| Store
  Preset --> Store
  LLM --> Store
```

On card load, `GenericCardEditor` calls `getCardAIParams(card.id)` and loads `effective_params` into `editingParams`. If no backend params exist, it falls back to the `getPresetForType` map, then assigns the first available LLM config ID.

**Per-card AI parameter fields:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `llm_config_id` | number | Which LLM configuration to use |
| `prompt_name` | string | Named prompt template from the backend |
| `temperature` | number | Sampling temperature |
| `max_tokens` | number | Token limit |
| `timeout` | number | Request timeout in seconds |

`applyAndSavePerCardParams` calls `updateCardAIParams(card.id, params)` to persist overrides. `restoreParamsFollowType` passes `null` as the params body, reverting to type-level defaults. `applyParamsToType` saves card params then calls `applyCardAIParamsToType(card.id)` to propagate them up to the card type.

Sources: [frontend/src/renderer/src/components/cards/GenericCardEditor.vue:329-413]()

---

## Context Drawer

The `ContextDrawer` provides editing access to `ai_context_template` — the text that is resolved and injected into AI generation prompts via the `@DSL` system. For details on the DSL syntax itself, see [Context Injection](#2.4).

The drawer can be opened by:
- Clicking the context button in `EditorHeader`
- Pressing `Alt+K` (or `Meta+K` on macOS)

Typing `@` inside the drawer's textarea auto-triggers `CardReferenceSelectorDialog`, which lets the user pick a card to insert as an `@reference`. The insertion position is tracked via `atIndexForInsertion`. The "open selector" button in the drawer also triggers the dialog without requiring `@` input.

`applyContextTemplateAndSave` is emitted from `ContextDrawer` on confirm — it updates `localAiContextTemplate` and immediately calls `handleSave`.

Sources: [frontend/src/renderer/src/components/cards/GenericCardEditor.vue:511-548]()

---

## Save Flow

`handleSave` has two code paths:

**Custom content editor path** (e.g., `CodeMirrorEditor`):
1. Delegates to `contentEditorRef.handleSave(titleProxy)`.
2. If `localAiContextTemplate` changed, sends a separate `modifyCard` call with only `ai_context_template`.
3. Calls `addVersion` to snapshot the result.

**Default form editor path**:
1. Builds `CardUpdate` with `title`, `content: localData`, `ai_context_template`, and `needs_confirmation: false` (clears the AI modification flag to allow workflow triggers).
2. Calls `cardStore.modifyCard(card.id, payload)`.
3. Calls `addVersion` to snapshot.
4. Updates `originalData` and `originalAiContextTemplate` to reset dirty state.

Sources: [frontend/src/renderer/src/components/cards/GenericCardEditor.vue:550-622]()

---

## Versioning

`CardVersionsDialog` is mounted with the current project ID and card ID. It displays a history of versions saved via `addVersion` (from `versionService`). On restore, `handleRestoreVersion` writes the version's `content` back into `localData`/`innerData` (or calls `contentEditorRef.restoreContent` for custom editors), then calls `handleSave` to persist.

Sources: [frontend/src/renderer/src/components/cards/GenericCardEditor.vue:955-991]()

---

## Title Synchronization

The card title is kept in sync between three locations via watchers:

```mermaid
flowchart LR
  CT["card.title prop"]
  TP["titleProxy ref"]
  LDT["localData.title field"]

  CT -->|"watch: reset on card change"| TP
  TP -->|"watch: write to localData.title"| LDT
  LDT -->|"watch: read back to titleProxy"| TP
```

This bidirectional sync ensures that editing the title in the `EditorHeader` input updates the form field, and editing the `title` field inside the form updates the header.

Sources: [frontend/src/renderer/src/components/cards/GenericCardEditor.vue:249-280]()

---

# Page: Prompt Workshop and Settings

# Prompt Workshop and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/endpoints/llm_configs.py
- backend/app/schemas/llm_config.py
- backend/app/services/llm_config_service.py
- frontend/src/renderer/src/api/setting.ts
- frontend/src/renderer/src/components/common/SettingsDialog.vue
- frontend/src/renderer/src/components/panels/ContextPanel.vue
- frontend/src/renderer/src/components/setting/LLMConfigForm.vue
- frontend/src/renderer/src/components/setting/LLMConfigManager.vue
- frontend/src/renderer/src/components/setting/PromptWorkshop.vue

</details>



This page documents the **Settings dialog** and its sub-panels: the **Prompt Workshop** (prompt template management), and the **LLM Configuration Manager** (AI provider setup). It covers the frontend component structure, the API layer, and the backend service behavior.

> For how prompts are *used* during AI generation, see [Content Generation Endpoints](#4.2).
> For the `@DSL` context injection syntax used inside prompt templates, see [Context Injection](#2.4).
> For knowledge base data management, see [Relation Graph API](#3.4).

---

## Settings Dialog Structure

The entry point for all application settings is `SettingsDialog.vue`, a full-width `el-dialog` rendered at the application root level. It uses a left-tabbed layout (`el-tabs tab-position="left"`) to host six distinct panels.

**Settings Dialog — Tab Map**

```mermaid
flowchart LR
    SD["SettingsDialog.vue"]
    SD --> T1["LLM 配置\n(LLMConfigManager.vue)"]
    SD --> T2["知识库\n(KnowledgeManager.vue)"]
    SD --> T3["提示词工坊\n(PromptWorkshop.vue)"]
    SD --> T4["卡片类型\n(CardTypeManager.vue)"]
    SD --> T5["Agent 设置\n(AssistantSettings.vue)"]
    SD --> T6["关于\n(Versions.vue)"]
```

Sources: [frontend/src/renderer/src/components/common/SettingsDialog.vue:1-85]()

The initial active tab is set from `useAppStore().settingsInitialTab`, so other parts of the application can open the dialog to a specific tab programmatically. When the dialog opens or the user switches to the `llm` tab, `LLMConfigManager`'s `refresh()` method is called via a `ref` to keep the list up to date.

---

## LLM Configuration

### LLMConfigManager

`LLMConfigManager.vue` renders a table of all saved LLM configurations. Each row corresponds to one `LLMConfigRead` record returned from `GET /llm-configs/`.

**Column definitions:**

| Column | Field | Notes |
|---|---|---|
| Display Name | `display_name` | Falls back to `model_name` if empty |
| Provider | `provider` | `openai_compatible`, `openai`, `google`, `anthropic` |
| Model Name | `model_name` | The model identifier string |
| API Base | `api_base` | Only shown for `openai_compatible`; others show "(default)" |
| Token Limit | `token_limit` | `-1` means unlimited |
| Call Limit | `call_limit` | `-1` means unlimited |
| Used (in/out/calls) | `used_tokens_input` / `used_tokens_output` / `used_calls` | Formatted by `formatNumber()` |

**Row actions:**

| Button | Function | API call |
|---|---|---|
| 编辑 (Edit) | Opens `LLMConfigForm` dialog pre-filled | `PUT /llm-configs/{id}` on save |
| 复制 (Copy) | Duplicates config; usage stats reset to zero | `POST /llm-configs/{id}/copy` |
| 删除 (Delete) | Confirms, then removes | `DELETE /llm-configs/{id}` |
| 重置 (Reset) | Confirms, then zeroes usage counters | `POST /llm-configs/{id}/reset-usage` |

The `formatNumber` helper in `LLMConfigManager.vue` formats large token counts using Chinese scale units: values ≥ 10,000 are shown as `X.XXX 万` and values ≥ 1,000,000 as `X.XXX 百万`.

Sources: [frontend/src/renderer/src/components/setting/LLMConfigManager.vue:1-201]()

---

### LLMConfigForm

`LLMConfigForm.vue` is a self-contained form used for both creating and editing an `LLMConfig`. It is mounted inside an `el-dialog` triggered by `LLMConfigManager`.

**Form fields:**

| Field | Type | Constraint |
|---|---|---|
| `provider` | `el-select` | Required; one of `openai_compatible`, `openai`, `google`, `anthropic` |
| `display_name` | Text input | Optional; backend defaults to `model_name` if blank |
| `api_base` | Text input | Enabled only when `provider === 'openai_compatible'`; cleared on provider change |
| `api_key` | Password input | Required; stored in the backend database directly |
| `model_name` | `el-autocomplete` | Required; can be populated from the "获取" (Fetch) button |
| `token_limit` | `el-input-number` | Required; `-1` = unlimited |
| `call_limit` | `el-input-number` | Required; `-1` = unlimited |

**Model list fetching**

The "获取" button calls `getLLMModels()` (→ `POST /llm-configs/get-models`). For `openai` and `openai_compatible` providers, the backend queries `{api_base}/models` with the provided key. For `google`, it queries the Google Generative Language API's model list endpoint. Results populate the `el-autocomplete` suggestions.

**Connection test**

The "测试连接" button calls `testLLMConnection()` (→ `POST /llm-configs/test`). The backend instantiates a temporary LangChain `ChatModel` for the specified provider and invokes it with the string `"ping"` to verify reachability.

**LLMConfigForm — Data Flow**

```mermaid
sequenceDiagram
    participant U as "User"
    participant F as "LLMConfigForm.vue"
    participant A as "setting.ts"
    participant B as "llm_configs.py"
    participant S as "llm_config_service.py"

    U->>F: "Click 获取 (fetch models)"
    F->>A: "getLLMModels({provider, api_base, api_key})"
    A->>B: "POST /llm-configs/get-models"
    B-->>F: "string[] model ids"

    U->>F: "Click 测试连接 (test)"
    F->>A: "testLLMConnection({provider, model_name, api_base, api_key})"
    A->>B: "POST /llm-configs/test"
    B->>B: "Instantiate ChatModel, ainvoke('ping')"
    B-->>F: "200 OK or 400 error"

    U->>F: "Click 保存 (save)"
    F->>A: "createLLMConfig / updateLLMConfig"
    A->>B: "POST / PUT /llm-configs/"
    B->>S: "create_llm_config / update_llm_config"
    S-->>F: "LLMConfigRead"
```

Sources: [frontend/src/renderer/src/components/setting/LLMConfigForm.vue:1-220](), [backend/app/api/endpoints/llm_configs.py:1-162](), [frontend/src/renderer/src/api/setting.ts:41-69]()

---

### Backend LLM Config Service

The service layer in `llm_config_service.py` provides the following functions consumed by the router:

| Function | Description |
|---|---|
| `create_llm_config` | Validates `LLMConfigCreate` and inserts a new `LLMConfig` row |
| `get_llm_configs` | Returns all `LLMConfig` rows |
| `update_llm_config` | Applies `model_dump(exclude_unset=True)` patch to the existing record |
| `delete_llm_config` | Deletes by primary key |
| `can_consume` | Checks whether a config has remaining token and call budget |
| `accumulate_usage` | Increments `used_tokens_input`, `used_tokens_output`, `used_calls` after a generation |
| `reset_usage` | Zeroes all three usage counters |
| `copy_llm_config` | Clones all fields except usage stats (reset to `0`); appends `(副本)` to the display name |

`can_consume` and `accumulate_usage` are called by the generation pipeline (see [Content Generation Endpoints](#4.2)), not by the settings UI directly.

Sources: [backend/app/services/llm_config_service.py:1-114]()

---

### LLMConfig Data Schema

Defined in `backend/app/schemas/llm_config.py`:

```
LLMConfigBase
  provider: str
  display_name: Optional[str]
  model_name: str
  api_base: Optional[str]
  api_key: Optional[str]
  token_limit: int = -1        # -1 = unlimited
  call_limit: int = -1
  rpm_limit: int = -1
  tpm_limit: int = -1
  used_tokens_input: int = 0
  used_tokens_output: int = 0
  used_calls: int = 0

LLMConfigCreate(LLMConfigBase)   # no extra fields
LLMConfigRead(LLMConfigBase)     # adds: id: int
LLMConfigUpdate(SQLModel)        # all fields Optional for partial update
LLMConnectionTest(SQLModel)      # provider, model_name, api_base, api_key
LLMGetModelsRequest(SQLModel)    # provider, api_base, api_key
```

Sources: [backend/app/schemas/llm_config.py:1-47]()

---

## Prompt Workshop

`PromptWorkshop.vue` manages the library of reusable prompt templates. Prompts are used as system prompts for card generation AI calls. The workshop lists all prompts and provides an editor supporting both raw template syntax and a guided **structured editing mode**.

### Prompt Data Model

Each prompt record (from `GET /prompts`) has the shape defined inline in `setting.ts`:

```typescript
interface Prompt {
  id: number
  name: string
  description: string
  template: string
  built_in?: boolean
}
```

Built-in prompts (`built_in: true`) cannot be deleted; the Delete button is rendered as disabled for those rows.

Sources: [frontend/src/renderer/src/api/setting.ts:72-76](), [frontend/src/renderer/src/components/setting/PromptWorkshop.vue:94-100]()

---

### Editing Modes

The editor drawer (`el-drawer`) exposes a toggle switch `useStructured` that switches between two modes.

**Prompt Workshop — Editing Mode Decision**

```mermaid
flowchart TD
    Open["Open editor drawer"] --> Check{"useStructured?"}
    Check -- "false" --> Raw["Raw template textarea\n(${variable} placeholders)"]
    Check -- "true" --> Structured["Structured sections:\nRole / Skills / Goals / Knowledge / OutputFormat"]
    Structured --> Compose["composeTemplate() → preview"]
    Compose --> Save["On save: payload.template = composeTemplate(structured)"]
    Raw --> SaveRaw["On save: payload.template = currentPrompt.template"]
```

Sources: [frontend/src/renderer/src/components/setting/PromptWorkshop.vue:249-274]()

#### Raw Template Mode

The prompt `template` field is edited as a plain textarea. Placeholders use the `${variable_name}` syntax. For example, `${text_content}` is substituted at generation time by the caller.

#### Structured Editing Mode

The structured editor presents five labeled sections. When saved, `composeTemplate()` assembles them into a single string:

```
- Role: <role>
- Skills: <skills>
- Goals:
    - <goal line 1>
    - <goal line 2>

- knowledge:
    - @KB{ name=WorldBuilding }

- OutputFormat: <outputFormat>
```

The `composeTemplate` function is defined at [frontend/src/renderer/src/components/setting/PromptWorkshop.vue:127-152]().

On opening an existing prompt for edit, `tryParseStructured()` attempts to parse the stored template string back into the structured fields using regex patterns. If parsing fails it silently falls back to the raw mode defaults.

Sources: [frontend/src/renderer/src/components/setting/PromptWorkshop.vue:221-247]()

---

### Knowledge Base Injection Syntax

The **Knowledge** section in structured mode allows selecting knowledge base entries from the database. Each selected entry is encoded as an `@KB` placeholder inserted into the template. Two reference modes are supported:

| Mode | Syntax | Example |
|---|---|---|
| By ID | `@KB{ id=<integer> }` | `@KB{ id=3 }  # WorldBuilding` |
| By Name | `@KB{ name=<string> }` | `@KB{ name=WorldBuilding }` |

At generation time, the backend resolves these placeholders and injects the actual knowledge base content. The mode selector (`knowledgeMode`) controls which syntax is emitted.

The `parseKnowledgeBlock()` function in `PromptWorkshop.vue` reverses this process when loading an existing template: it extracts `@KB{...}` tokens and re-selects the matching entries in the dropdown.

Sources: [frontend/src/renderer/src/components/setting/PromptWorkshop.vue:138-152](), [frontend/src/renderer/src/components/setting/PromptWorkshop.vue:186-219]()

---

### Prompt Workshop — Component and API Map

```mermaid
flowchart LR
    subgraph Frontend["frontend/setting/"]
        PW["PromptWorkshop.vue"]
        PW -- "listPrompts()" --> API1["GET /prompts"]
        PW -- "createPrompt()" --> API2["POST /prompts"]
        PW -- "updatePrompt()" --> API3["PUT /prompts/{id}"]
        PW -- "deletePrompt()" --> API4["DELETE /prompts/{id}"]
        PW -- "listKnowledge()" --> API5["GET /knowledge"]
    end
    subgraph APILayer["frontend/api/setting.ts"]
        API1
        API2
        API3
        API4
        API5
    end
```

Sources: [frontend/src/renderer/src/api/setting.ts:71-76](), [frontend/src/renderer/src/components/setting/PromptWorkshop.vue:154-164]()

---

## API Client Reference

All settings-related API calls are collected in `frontend/src/renderer/src/api/setting.ts`. The file is organized into four groups:

| Group | Functions | Base Path |
|---|---|---|
| Knowledge | `listKnowledge`, `createKnowledge`, `updateKnowledge`, `deleteKnowledge` | `/knowledge` |
| LLM Config | `listLLMConfigs`, `createLLMConfig`, `updateLLMConfig`, `deleteLLMConfig`, `testLLMConnection`, `getLLMModels`, `resetLLMUsage`, `copyLLMConfig` | `/llm-configs/` |
| Prompts | `listPrompts`, `createPrompt`, `updatePrompt`, `deletePrompt` | `/prompts` |
| Card Types | `listCardTypes`, `createCardType`, `updateCardType`, `deleteCardType` | `/card-types` |
| Schemas | `getCardTypeSchema`, `updateCardTypeSchema`, `getCardSchema`, `updateCardSchema`, `applyCardSchemaToType` | `/card-types/{id}/schema`, `/cards/{id}/schema` |
| AI Params | `getCardTypeAIParams`, `updateCardTypeAIParams`, `getCardAIParams`, `updateCardAIParams`, `applyCardAIParamsToType` | `/card-types/{id}/ai-params`, `/cards/{id}/ai-params` |

The schema and AI param functions are consumed primarily by the card editor (see [Card Editor and Dynamic Forms](#6.5)).

Sources: [frontend/src/renderer/src/api/setting.ts:1-99]()

---

## Backend LLM Config Endpoints

All routes are mounted under `/llm-configs/` in the main FastAPI router.

| Method | Path | Handler | Description |
|---|---|---|---|
| `POST` | `/llm-configs/` | `create_llm_config_endpoint` | Create; auto-sets `display_name` to `model_name` if blank |
| `GET` | `/llm-configs/` | `get_llm_configs_endpoint` | List all configs |
| `PUT` | `/llm-configs/{config_id}` | `update_llm_config_endpoint` | Partial update |
| `DELETE` | `/llm-configs/{config_id}` | `delete_llm_config_endpoint` | Delete by ID |
| `POST` | `/llm-configs/get-models` | `get_models_endpoint` | Fetch available model IDs from provider |
| `POST` | `/llm-configs/test` | `test_llm_connection_endpoint` | Ping LLM with temporary client |
| `POST` | `/llm-configs/{config_id}/reset-usage` | `reset_llm_usage` | Zero usage counters |
| `POST` | `/llm-configs/{config_id}/copy` | `copy_llm_config_endpoint` | Clone config with zeroed stats |

The connection test endpoint at `POST /llm-configs/test` constructs a provider-specific LangChain model instance (e.g. `ChatQwen` for `openai_compatible`, `ChatOpenAI`, `ChatAnthropic`, `ChatGoogleGenerativeAI`) and calls `await model.ainvoke("ping")`. Failure raises HTTP 400.

Sources: [backend/app/api/endpoints/llm_configs.py:1-162]()

---

# Page: State Management and API Client

# State Management and API Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- backend/run_backend.py
- frontend/src/renderer/src/api/ai.ts
- frontend/src/renderer/src/api/request.ts
- frontend/src/renderer/src/components/assistants/AssistantPanel.vue
- frontend/src/renderer/src/components/editors/TagsEditor.vue
- frontend/src/renderer/src/stores/useAssistantStore.ts
- frontend/src/renderer/src/stores/useCardStore.ts
- frontend/src/renderer/src/views/IdeasHome.vue

</details>



This page covers the frontend's Pinia stores and API communication layer: how application state is structured, how HTTP requests are made, and how the frontend reacts to backend events such as workflow completions. For the assistant's chat UI, see [4.4](#4.4). For the workflow system itself, see [7](#7).

---

## Overview

The frontend uses two complementary layers to connect the Vue UI to the FastAPI backend:

- **API Layer** (`api/request.ts`, `api/ai.ts`) — Axios-based HTTP client with loading state management, unified error handling, and SSE streaming helpers.
- **State Layer** (`stores/useCardStore.ts`, `stores/useAssistantStore.ts`) — Pinia stores that own reactive application state and orchestrate API calls, SSE subscriptions, and localStorage persistence.

**Stores in scope:**

| Store | File | Responsibility |
|---|---|---|
| `useCardStore` | `stores/useCardStore.ts` | Cards, card types, active card, workflow run monitoring |
| `useAssistantStore` | `stores/useAssistantStore.ts` | Assistant session history, injected card refs, project structure context |
| `useProjectStore` | `stores/useProjectStore.ts` | Current project selection (referenced by both stores above) |

---

## HTTP Client (`request.ts`)

[frontend/src/renderer/src/api/request.ts:1-171]()

Two `HttpClient` instances are exported:

| Export | Timeout | Purpose |
|---|---|---|
| `default` (imported as `http`) | 120 s | General CRUD requests |
| `aiHttpClient` | 300 s | Long-running AI generation requests |

### Base URL Resolution

**Diagram: BASE_URL and API_BASE_URL derivation**

```mermaid
flowchart TD
    A["import.meta.env.VITE_APP_PLATFORM"] --> B{"platform === 'web'?"}
    B -->|yes| C{"import.meta.env.DEV?"}
    C -->|yes| D["BASE_URL = '' (Vite proxy: /api -> :8000)"]
    C -->|no| E{"VITE_BACKEND_URL set?"}
    E -->|yes| F["BASE_URL = VITE_BACKEND_URL"]
    E -->|no| G["BASE_URL = window.location.hostname:8000"]
    B -->|no| H{"VITE_BACKEND_URL set?"}
    H -->|yes| I["BASE_URL = VITE_BACKEND_URL"]
    H -->|no| J["BASE_URL = 'http://127.0.0.1:8000'"]
    D --> K["API_BASE_URL = /api"]
    F --> L["API_BASE_URL = BASE_URL/api"]
    G --> L
    I --> L
    J --> L
```

Sources: [frontend/src/renderer/src/api/request.ts:9-34]()

### Loading State Management

`HttpClient` tracks concurrent requests with a `loadingCount` counter. When the count goes from 0 → 1, `ElLoading.service` is called to show a global overlay. When it goes back to 0, the overlay is closed. Individual requests opt out by passing `showLoading: false` in the config options.

[frontend/src/renderer/src/api/request.ts:43-134]()

### Response Interceptor

The response interceptor handles three formats:

1. **Wrapped format** (`{ status: 'success' | 'error', data, message }`) — returns `res.data` on success, rejects and shows `ElMessage.error` on error.
2. **Raw response** (`rawResponse: true` in config) — returns the full Axios response object. Used by `modifyCard` to read response headers.
3. **Unrecognized format** — returned as-is.

**Workflow event dispatch:** After every response, the interceptor reads the `X-Workflows-Started` response header. If present, it parses a comma-separated list of run IDs and dispatches a `workflow-started` `CustomEvent` on `window`.

[frontend/src/renderer/src/api/request.ts:72-133]()

### Public Methods

All four methods prepend a `prefix` (default `'/api'`) to the URL before sending:

```
get<T>(url, params?, prefix?, options?)
post<T>(url, data?, prefix?, options?)
put<T>(url, data?, prefix?, options?)
delete<T>(url, params?, prefix?, options?)
```

Options supported: `showLoading`, `signal` (AbortSignal), `rawResponse`.

---

## AI API Functions (`api/ai.ts`)

[frontend/src/renderer/src/api/ai.ts:1-123]()

All functions in this module use `aiHttpClient` (300 s timeout). The module also re-exports generated backend types like `GeneralAIRequest`, `ContinuationRequest`, and `AssistantChatRequest`.

**Diagram: AI API functions and backend routes**

```mermaid
flowchart LR
    subgraph "api/ai.ts"
        F1["renderPromptWithKnowledge(name)"]
        F2["assembleContext(body)"]
        F3["generateAIContent(params)"]
        F4["getAIConfigOptions()"]
        F5["generateContinuation(params)"]
        F6["generateContinuationStreaming(params,onData,onClose,onError)"]
        F7["generateAssistantChatStreaming(params,onData,onClose,onError)"]
        F8["foreshadowSuggest / listForeshadow / registerForeshadow / resolveForeshadow / deleteForeshadow"]
    end
    subgraph "Backend Routes"
        R1["GET /api/ai/prompts/render"]
        R2["POST /api/context/assemble"]
        R3["POST /api/ai/generate"]
        R4["GET /api/ai/config-options"]
        R5["POST /api/ai/generate/continuation"]
        R6["SSE /api/ai/generate/continuation or /api/ai/assistant/chat"]
        R7["SSE /api/ai/assistant/chat"]
        R8["POST /api/foreshadow/*"]
    end
    F1 --> R1
    F2 --> R2
    F3 --> R3
    F4 --> R4
    F5 --> R5
    F6 --> R6
    F7 --> R7
    F8 --> R8
```

Sources: [frontend/src/renderer/src/api/ai.ts:25-123]()

### Streaming Requests

`generateContinuationStreaming` routes to one of two endpoints based on `params.prompt_name`:

- `'灵感对话'` → `API_BASE_URL/ai/assistant/chat` (inspiration assistant)
- anything else → `API_BASE_URL/ai/generate/continuation` (chapter continuation)

Both paths use `createSSEStreamingRequest` (from `api/streaming.ts`), which manages the SSE connection lifecycle. The internal `createStreamingRequest` wrapper filters SSE payloads: only `payload.content` strings of non-zero length are forwarded to `onData`.

[frontend/src/renderer/src/api/ai.ts:48-78]()

### Foreshadow Management

Five functions manage foreshadow items (`ForeshadowItem`): `foreshadowSuggest`, `listForeshadow`, `registerForeshadow`, `resolveForeshadow`, `deleteForeshadow`. These are used by the chapter editor to track and resolve narrative foreshadowing. See [6.4](#6.4) for the chapter editor UI context.

[frontend/src/renderer/src/api/ai.ts:81-111]()

---

## `useCardStore`

[frontend/src/renderer/src/stores/useCardStore.ts:1-292]()

The central store for all card and card-type data. It is used by nearly every component in the editor.

### State and Getters

| Symbol | Type | Description |
|---|---|---|
| `cards` | `ref<CardRead[]>` | Flat list of all cards in the current project |
| `cardTypes` | `ref<CardTypeRead[]>` | All available card types |
| `availableModels` | `ref<string[]>` | Content model names from backend |
| `activeCardId` | `ref<number \| null>` | Currently selected card ID |
| `isLoading` | `ref<boolean>` | Set to `true` during `fetchCards` |
| `cardTree` | `computed` | Hierarchical tree built from flat `cards` via `buildCardTree` |
| `activeCard` | `computed` | The `CardRead` object for `activeCardId`, or `null` |

`buildCardTree` constructs a parent-child tree from the flat list using a `Map`, then sorts each level by `display_order`.

[frontend/src/renderer/src/stores/useCardStore.ts:22-47]()

### `modifyCard` and Workflow Monitoring

`modifyCard` is the most complex action. It uses `updateCardRaw` to get the raw Axios response so it can read the `X-Workflows-Started` header. After a save that triggers one or more workflows, it subscribes to SSE events for each workflow run.

**Diagram: modifyCard SSE and polling flow**

```mermaid
sequenceDiagram
    participant "Component" as comp
    participant "useCardStore.modifyCard" as store
    participant "Backend /api/cards/{id}" as backend
    participant "Backend SSE /api/workflows/runs/{id}/events" as sse
    comp->>store: "modifyCard(cardId, data)"
    store->>backend: "PUT (rawResponse: true)"
    backend-->>store: "response + X-Workflows-Started header"
    store->>store: "parse run IDs from header"
    loop "for each runId"
        store->>sse: "new EventSource(...)"
        sse-->>store: "run_completed event { affected_card_ids }"
        alt "affected_card_ids present"
            store->>backend: "GET /api/cards/{cid} for each affected id"
            store->>store: "merge into cards.value"
        else "no affected ids"
            store->>backend: "fetchCards(projectId)"
        end
        store->>sse: "es.close()"
    end
    note over store: "SSE error fallback: pollUntilDone(runId, 30s)"
```

Sources: [frontend/src/renderer/src/stores/useCardStore.ts:139-239]()

The fallback `pollUntilDone` function polls `GET /api/workflows/runs/{runId}` every 1 second for up to 30 seconds, triggering a `fetchCards` refresh once the status is `succeeded`, `failed`, or `cancelled`.

[frontend/src/renderer/src/stores/useCardStore.ts:166-180]()

### `addCard` Silent Mode

`addCard` accepts an optional `{ silent: boolean }` option. In silent mode, the new card is inserted directly into `cards.value` without triggering a full `fetchCards` round trip, preventing visible loading flicker during batch operations.

[frontend/src/renderer/src/stores/useCardStore.ts:119-136]()

---

## `useAssistantStore`

[frontend/src/renderer/src/stores/useAssistantStore.ts:1-507]()

This store manages all state for the Inspiration Assistant panel: injected card references, cross-project project/card lists, conversation history, and project structure context. See [4.4](#4.4) for the assistant panel UI and [4.5](#4.5) for the tool definitions.

### Key Types

```
InjectRef        { projectId, projectName, cardId, cardTitle, content, source: 'auto'|'manual' }
AssistantMessage { role: 'user'|'assistant', content, ts? }
CardContextInfo  { card_id, title, card_type, parent_id, project_id, first_seen, last_seen, access_count }
UserOperation    { timestamp, type: 'create'|'edit'|'delete'|'move', cardId, cardTitle, cardType, detail? }
ProjectStructureContext { project_id, project_name, total_cards, stats, tree_text, available_card_types, last_updated, version }
```

[frontend/src/renderer/src/stores/useAssistantStore.ts:6-41]()

### State

| Symbol | Type | Description |
|---|---|---|
| `projects` | `ref<ProjectRead[]>` | All projects, used by the injection selector dialog |
| `cardsByProject` | `shallowRef<Record<number, CardRead[]>>` | Cards per project, loaded on demand |
| `injectedRefs` | `shallowRef<InjectRef[]>` | Card references injected into the next assistant message |
| `activeCardContext` | `ref<CardContextInfo \| null>` | Currently focused card |
| `cardRegistry` | `ref<Map<number, CardContextInfo>>` | Access history for all viewed cards |
| `projectStructure` | `ref<ProjectStructureContext \| null>` | Cached project tree text and stats |
| `recentOperations` | `ref<UserOperation[]>` | Last 3 user actions (create/edit/delete/move) |

`cardsByProject` and `injectedRefs` use `shallowRef` to avoid deep reactive wrapping of potentially large card content payloads.

[frontend/src/renderer/src/stores/useAssistantStore.ts:54-68]()

### Injected References (`injectedRefs`)

The `source` field on `InjectRef` (`'auto'` or `'manual'`) controls merge precedence:

- A `manual` ref can never be downgraded to `auto` — `addInjectedRefDirect` preserves the `manual` source.
- `addAutoRef` clears all current `auto` refs before adding the new one (single auto ref at a time).
- `addInjectedRefs(pid, pname, ids)` looks up cards in `cardsByProject[pid]` and adds them as `manual`.

[frontend/src/renderer/src/stores/useAssistantStore.ts:81-142]()

**Diagram: injectedRefs source precedence**

```mermaid
flowchart TD
    A["addInjectedRefDirect(ref, source)"] --> B{"ref already exists?"}
    B -->|no| C["push ref with source"]
    B -->|yes| D{"existing.source === 'manual' AND new source === 'auto'?"}
    D -->|yes| E["keep 'manual', update display fields only"]
    D -->|no| F["overwrite with new source"]

    G["addAutoRef(ref)"] --> H["clearAutoRefs()"]
    H --> A
```

Sources: [frontend/src/renderer/src/stores/useAssistantStore.ts:105-136]()

### Conversation History Persistence

History is persisted per-project in `localStorage` under keys of the form:

```
nf:{ENV}:assistant:history:{projectId}
```

where `{ENV}` is `'development'` or `'production'` (from `import.meta.env.MODE`). This prevents dev and production builds from sharing stale history.

Key methods: `getHistory(projectId)`, `setHistory(projectId, history)`, `appendHistory(projectId, msg)`, `clearHistory(projectId)`.

[frontend/src/renderer/src/stores/useAssistantStore.ts:44-52](), [frontend/src/renderer/src/stores/useAssistantStore.ts:144-169]()

### Project Structure Context

`buildProjectStructure` takes the full flat `CardRead[]` list and produces a `ProjectStructureContext` with:
- Per-type card count statistics (`stats: Record<string, number>`)
- A recursive ASCII tree via `buildCardTreeText` (marks the current card with `⭐当前`)
- The current card count used as a cache `version`

`updateProjectStructure` checks the cached `version` against `cards.length` before rebuilding. If unchanged, it reuses the cached tree (with the current card marker updated). Cache keys use the prefix `nf:{ENV}:assistant:structure:{projectId}`.

[frontend/src/renderer/src/stores/useAssistantStore.ts:244-383]()

### Operation History

`recordOperation` keeps the last 3 `UserOperation` entries in memory and persists them to `localStorage` (`nf:{ENV}:assistant:operations:{projectId}`). `formatRecentOperations()` renders them as a numbered human-readable list for injection into assistant prompts.

[frontend/src/renderer/src/stores/useAssistantStore.ts:416-486]()

---

## Store and API Interaction Map

**Diagram: stores, API modules, and backend routes**

```mermaid
flowchart LR
    subgraph "Pinia Stores"
        CS["useCardStore"]
        AS["useAssistantStore"]
        PS["useProjectStore"]
    end

    subgraph "API Modules"
        REQ["api/request.ts (HttpClient / aiHttpClient)"]
        AAPI["api/ai.ts"]
        CAPI["api/cards.ts"]
        PAPI["api/projects.ts"]
    end

    subgraph "Backend"
        CARDS["GET/PUT/POST/DELETE /api/cards/*"]
        WF["SSE /api/workflows/runs/{id}/events"]
        AI["POST /api/ai/generate/*"]
        ASSIST["SSE /api/ai/assistant/chat"]
        FORE["POST /api/foreshadow/*"]
        CTX["POST /api/context/assemble"]
    end

    CS --> CAPI --> REQ --> CARDS
    CS -->|"SSE via EventSource"| WF
    AS --> PAPI --> REQ
    AS --> CAPI
    AAPI --> REQ --> AI
    AAPI -->|"createSSEStreamingRequest"| ASSIST
    AAPI --> FORE
    AAPI --> CTX
    PS --> PAPI
```

Sources: [frontend/src/renderer/src/stores/useCardStore.ts:1-292](), [frontend/src/renderer/src/stores/useAssistantStore.ts:1-507](), [frontend/src/renderer/src/api/request.ts:1-171](), [frontend/src/renderer/src/api/ai.ts:1-123]()

---

## LocalStorage Key Reference

| Prefix Pattern | Content | Set by |
|---|---|---|
| `nf:{ENV}:assistant:history:{projectId}` | `AssistantMessage[]` | `useAssistantStore` |
| `nf:{ENV}:assistant:structure:{projectId}` | `ProjectStructureContext` | `useAssistantStore` |
| `nf:{ENV}:assistant:operations:{projectId}` | `UserOperation[]` (last 3) | `useAssistantStore` |
| `nf:assistant:model:{projectId}` | Selected LLM ID (number string) | `AssistantPanel.vue` |
| `nf:assistant:thinking:{projectId}` | Thinking mode enabled (`'true'`/`'false'`) | `AssistantPanel.vue` |

Sources: [frontend/src/renderer/src/stores/useAssistantStore.ts:44-52](), [frontend/src/renderer/src/components/assistants/AssistantPanel.vue:297-317]()

---

# Page: Workflow System

# Workflow System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/endpoints/workflows.py
- backend/app/api/router.py
- backend/app/bootstrap/card_types.py
- backend/app/core/__init__.py
- backend/app/core/config.py
- backend/app/core/startup.py
- backend/app/db/models.py
- backend/app/schemas/wizard.py
- backend/app/services/kg_provider.py
- backend/main.py
- frontend/src/renderer/src/api/workflows.ts

</details>



This page documents the NovelForge workflow system: the data models, event-driven trigger mechanism, node registration, execution engine, and cleanup procedures. It covers the backend runtime only. For the visual editor UI, see [Workflow Studio](#7.1). For how the AI generation pipeline fires the `generate.finished` event that can trigger workflows, see [Content Generation Endpoints](#4.2).

---

## Overview

The workflow system lets users define automation pipelines that run in response to application events (e.g., a card being saved, a project being created, or AI generation finishing). Workflows are expressed as code using a marker-comment DSL, parsed at runtime into an execution plan, and streamed back to the client over SSE.

```mermaid
flowchart TD
    A["Application Event\n(card.saved / project.created / generate.finished)"] --> B["Event Bus\nemit_event()"]
    B --> C["Trigger Matcher\ntriggers_cache on Workflow"]
    C --> D["WorkflowEngine / RunManager"]
    D --> E["WorkflowParser\nmarker_parser.py"]
    E --> F["AsyncExecutor\nasync_executor.py"]
    F --> G["NodeRegistry\nregistered @register_node handlers"]
    F --> H["StateManager\nstate_manager.py"]
    H --> I["WorkflowRun / NodeExecutionState\n(SQLite DB)"]
    F --> J["SSE Stream\n/workflows/{id}/execute-stream"]
```

Sources: [backend/app/core/startup.py:1-134](), [backend/app/api/endpoints/workflows.py:449-652](), [backend/app/db/models.py:157-301]()

---

## Data Models

Three tables represent the workflow system's persistent state.

### `Workflow`

Stores the workflow definition and metadata.

| Field | Type | Description |
|---|---|---|
| `id` | int | Primary key |
| `name` | str | Display name (indexed) |
| `description` | str? | Optional description |
| `dsl_version` | int | Always `2` for code-style workflows |
| `is_built_in` | bool | Whether this is a built-in workflow |
| `is_active` | bool | Whether this workflow is enabled |
| `definition_code` | str | The workflow source code (marker-comment DSL) |
| `is_template` | bool | Whether it can be used as a project template |
| `template_category` | str? | Template grouping label |
| `keep_run_history` | bool | `True` = persist runs for 30 days; `False` = short-term only |
| `triggers_cache` | JSON? | Cached trigger config extracted from `definition_code` |
| `created_at` / `updated_at` | datetime | Timestamps |

`triggers_cache` is the key field for event routing. It holds a list of trigger descriptors like:

```json
[
  {
    "event": "project.created",
    "match": { "template": "snowflake" }
  }
]
```

This cache is rebuilt by `sync_triggers_cache` every time `definition_code` changes, avoiding the need to re-parse all workflows on every event.

Sources: [backend/app/db/models.py:157-206]()

### `WorkflowRun`

One record per execution attempt.

| Field | Type | Description |
|---|---|---|
| `id` | int | Primary key |
| `workflow_id` | int | FK → `Workflow` |
| `status` | str | `queued` \| `running` \| `succeeded` \| `failed` \| `cancelled` \| `paused` \| `timeout` |
| `scope_json` | JSON? | Contextual scope (e.g., project ID, card ID) passed at trigger time |
| `params_json` | JSON? | Additional runtime parameters |
| `idempotency_key` | str? | Prevents duplicate runs within a time window |
| `state_json` | JSON? | Runtime variable state (used for pause/resume) |
| `error_json` | JSON? | Error details on failure |
| `max_execution_time` | int? | Timeout in seconds; `None` = unlimited |
| `created_at` / `started_at` / `finished_at` | datetime? | Lifecycle timestamps |
| `summary_json` | JSON? | Post-execution summary |

Sources: [backend/app/db/models.py:209-236]()

### `NodeExecutionState`

One record per node per run, enabling fine-grained progress tracking and checkpoint-based resume.

| Field | Type | Description |
|---|---|---|
| `run_id` | int | FK → `WorkflowRun` |
| `node_id` | str | Node identifier from the DSL |
| `node_type` | str | Registered node type string |
| `status` | str | `idle` \| `pending` \| `running` \| `success` \| `error` \| `skipped` |
| `progress` | int | 0–100 integer |
| `outputs_json` | JSON? | Captured node outputs (used for resume) |
| `error_message` | str? | Node-level error text |
| `checkpoint_json` | JSON? | Lightweight position metadata for resume (`percent`, `message`, `data`) |

A unique constraint on `(run_id, node_id)` ensures one state record per node per run.

Sources: [backend/app/db/models.py:239-301]()

### Model Relationships

```mermaid
erDiagram
    Workflow {
        int id PK
        str name
        str definition_code
        bool is_active
        json triggers_cache
        bool keep_run_history
    }
    WorkflowRun {
        int id PK
        int workflow_id FK
        str status
        json scope_json
        str idempotency_key
        json state_json
    }
    NodeExecutionState {
        int id PK
        int run_id FK
        str node_id
        str node_type
        str status
        int progress
        json outputs_json
        json checkpoint_json
    }
    Workflow ||--o{ WorkflowRun : "runs"
    WorkflowRun ||--o{ NodeExecutionState : "node_states"
```

Sources: [backend/app/db/models.py:157-301]()

---

## Startup Lifecycle

The `startup()` function in `backend/app/core/startup.py` runs in the FastAPI `lifespan` context and performs workflow-related initialization in a fixed sequence.

**Startup sequence for the workflow system:**

```mermaid
sequenceDiagram
    participant L as "lifespan() main.py"
    participant S as "startup() startup.py"
    participant EH as "register_event_handlers()"
    participant WN as "register_workflow_nodes()"
    participant ZR as "cleanup_zombie_runs()"
    participant CL as "cleanup_expired_runs() cleanup.py"

    L->>S: startup()
    S->>EH: discover_event_handlers()
    Note over EH: imports app.services.*\nregisters @on_event handlers
    S->>WN: discover_workflow_nodes()
    Note over WN: scans for @register_node decorators\npopulates NodeRegistry
    S->>ZR: cleanup_zombie_runs()
    Note over ZR: sets status=failed for\nall status=running runs
    L->>CL: cleanup_expired_runs(session)
    Note over CL: deletes old runs\nper WorkflowSettings.retention_persistent_days
```

Sources: [backend/app/core/startup.py:40-123](), [backend/main.py:30-49]()

### Zombie Run Cleanup

`cleanup_zombie_runs()` queries all `WorkflowRun` records with `status == "running"` and marks them as `"failed"` with an error message of `"服务器重启，运行中断"`. This handles the case where the server crashed mid-execution.

`cleanup_expired_runs()` (from `app.services.workflow.cleanup`) separately purges old run records according to the retention policy configured in `WorkflowSettings.retention_persistent_days` (default: 30 days, set via env var `WORKFLOW_RETENTION_PERSISTENT_DAYS`).

Sources: [backend/app/core/startup.py:64-94](), [backend/main.py:37-46](), [backend/app/core/config.py:173-184]()

---

## Event System and Triggers

Workflows are triggered by application events emitted via `emit_event()`. The trigger matching logic reads `triggers_cache` from the `Workflow` table to find which workflows should respond to a given event.

### Supported Trigger Events

| Event Name | Fired When |
|---|---|
| `card.saved` / `onsave` | A card is created or updated |
| `project.created` | A project is newly created |
| `generate.finished` | AI content generation completes |

### Trigger Cache Synchronization

`sync_triggers_cache` (from `app.services.workflow.trigger_extractor`) is called whenever a workflow is created or its `definition_code` is updated. It parses the DSL code to extract trigger declarations and writes the structured result back to `Workflow.triggers_cache`. This means the cache is always derived from and consistent with the code — the code is the single source of truth.

```mermaid
flowchart LR
    A["Workflow.definition_code\n(DSL source)"] --> B["sync_triggers_cache()\ntrigger_extractor.py"]
    B --> C["Workflow.triggers_cache\n(JSON column)"]
    C --> D["Event dispatcher\n(at runtime)"]
```

`sync_triggers_cache` is called from:
- `POST /workflows` — on creation
- `PUT /workflows/{id}` — on update
- `POST /workflows/parse` — on code parse
- `POST /workflows/from-template/{id}` — on template instantiation

Sources: [backend/app/api/endpoints/workflows.py:184-191](), [backend/app/api/endpoints/workflows.py:239-258]()

### Project Template Discovery

`GET /workflows/project-templates` scans all active workflows whose `triggers_cache` contains an entry with `"event": "project.created"` and returns a list of workflow IDs and their `match.template` identifiers. The frontend uses this to populate the template selector in the project creation dialog.

Sources: [backend/app/api/endpoints/workflows.py:193-227]()

---

## Node Discovery and Registration

Workflow nodes are registered at startup through Python's decorator pattern. `discover_workflow_nodes()` (called from `startup()`) scans the `app.services.workflow` package and triggers the `@register_node` decorators, which insert node metadata into the `NodeRegistry`.

Each registered node declares:
- A **type string** (e.g., `"Novel.Load"`, `"Card.BatchUpsert"`)
- A **category** and **label** for the UI
- An **input model** and **output model** (Pydantic classes) — these generate the `input_schema` and `output_schema` served to the frontend

```mermaid
flowchart TD
    A["discover_workflow_nodes()\nstartup.py"] --> B["NodeRegistry\nregistry.py"]
    B --> C["@register_node decorated classes\n(scanned from app.services.workflow.*)"]
    C --> D["NodeMetadata\n{type, category, label, input_schema, output_schema}"]
    D --> E["GET /nodes/types\n→ NodeTypesResponse"]
    D --> F["GET /nodes/{node_type}/metadata"]
    D --> G["GET /workflow-node-types/categories"]
```

The frontend calls `GET /nodes/types` to populate the node library panel in Workflow Studio.

Sources: [backend/app/core/startup.py:54-61](), [backend/app/api/endpoints/workflows.py:75-166]()

---

## Execution Engine

### Execution Flow

When a client calls `GET /workflows/{workflow_id}/execute-stream`, the backend:

1. Fetches the `Workflow` record and checks `is_active` and non-empty `definition_code`
2. Creates or reuses a `WorkflowRun` record (idempotency key: `manual_exec:{workflow_id}:{5-second_window}`)
3. Parses the code with `WorkflowParser` (from `app.services.workflow.parser.marker_parser`)
4. Instantiates `AsyncExecutor` with a `StateManager`
5. Registers the executor in the module-level `_running_executors` dict (keyed by `run_id`)
6. Streams SSE events as nodes execute

```mermaid
sequenceDiagram
    participant C as "Client"
    participant API as "GET /workflows/{id}/execute-stream"
    participant RM as "RunManager"
    participant P as "WorkflowParser"
    participant E as "AsyncExecutor"
    participant SM as "StateManager"
    participant DB as "WorkflowRun / NodeExecutionState"

    C->>API: GET execute-stream
    API->>RM: create_run(workflow_id, idempotency_key)
    RM->>DB: INSERT WorkflowRun (status=running)
    API->>P: parser.parse(code)
    P-->>API: ExecutionPlan (statements)
    API->>E: AsyncExecutor(session, state_manager, run_id)
    API-->>C: SSE: {type: run_started, run_id: N}
    loop "for each node"
        E-->>C: SSE: {type: start, statement: ...}
        E->>SM: persist NodeExecutionState
        E-->>C: SSE: {type: progress, percent: N}
        E-->>C: SSE: {type: complete, result: ...}
    end
    E->>SM: update_run_status(run_id, succeeded)
    API-->>C: SSE: {type: end}
```

Sources: [backend/app/api/endpoints/workflows.py:449-652]()

### SSE Event Types

| `type` field | When fired | Extra fields |
|---|---|---|
| `run_started` | Immediately after run record is created | `run_id` |
| `start` | When a node begins executing | `statement` |
| `progress` | Periodic node progress | `percent`, `message`, `statement` |
| `complete` | Node finished successfully | `result`, `statement` |
| `error` | Node or engine error | `error`, `statement` |
| `paused` | Engine paused (pause API called) | `message` |
| `end` | All nodes completed | `message` |

### Pause and Resume

`_running_executors` (a module-level `dict[int, AsyncExecutor]`) stores active executor instances. Calling `POST /workflows/runs/{run_id}/pause`:
1. Looks up the executor by `run_id`
2. Calls `executor.pause()` (synchronous, immediately sets a flag)
3. Updates `WorkflowRun.status = "paused"` in the database

`POST /workflows/runs/{run_id}/resume` delegates to `RunManager.resume_run()`, which re-calls `execute-stream` with `resume=True` and the existing `run_id`. On resume, `ExecutionState.clear_node_states()` is **not** called; the existing `NodeExecutionState` records are read to restore previously-completed node outputs.

`POST /workflows/runs/{run_id}/cancel` delegates to `RunManager.cancel_run()`.

Sources: [backend/app/api/endpoints/workflows.py:392-446](), [backend/app/api/endpoints/workflows.py:550-565]()

---

## API Endpoints

### Workflow CRUD

| Method | Path | Description |
|---|---|---|
| `GET` | `/workflows` | List all workflows |
| `POST` | `/workflows` | Create workflow (triggers `sync_triggers_cache`) |
| `GET` | `/workflows/{id}` | Get single workflow |
| `PUT` | `/workflows/{id}` | Update workflow (triggers `sync_triggers_cache`) |
| `DELETE` | `/workflows/{id}` | Delete workflow and runs (cascade) |

### Run Management

| Method | Path | Description |
|---|---|---|
| `GET` | `/workflows/{id}/execute-stream` | Execute workflow (SSE stream) |
| `POST` | `/workflows/runs/{run_id}/cancel` | Cancel a running workflow |
| `POST` | `/workflows/runs/{run_id}/pause` | Pause a running workflow |
| `POST` | `/workflows/runs/{run_id}/resume` | Resume a paused workflow |
| `GET` | `/workflows/{id}/runs` | List runs for a workflow |
| `GET` | `/runs` | List all runs (all workflows) |
| `GET` | `/workflows/runs/{run_id}` | Get a single run |
| `GET` | `/workflows/runs/{run_id}/status` | Get run + node states |
| `DELETE` | `/workflows/runs/{run_id}` | Delete run (must not be `running`) |

### Node Type Discovery

| Method | Path | Description |
|---|---|---|
| `GET` | `/nodes/types` | All node types with schemas (`NodeTypesResponse`) |
| `GET` | `/nodes/{node_type}/metadata` | Single node metadata and output field list |
| `GET` | `/workflow-node-types/categories` | Node types grouped by category |

### Code Workflow Utilities

| Method | Path | Description |
|---|---|---|
| `POST` | `/workflows/parse` | Parse/validate DSL code; returns statement list |
| `POST` | `/workflows/rename-variable` | Rename a variable and update all references |
| `POST` | `/workflows/code` | Create workflow from code |
| `GET` | `/workflows/{id}/code` | Retrieve code + revision hash |
| `POST` | `/workflows/{id}/patch` | Apply patch ops with revision check |
| `POST` | `/workflows/{id}/validate` | Full static analysis (types, expressions) |
| `GET` | `/workflows/project-templates` | Workflows usable as project creation templates |
| `GET` | `/workflows/templates` | Workflows marked `is_template=True` |
| `POST` | `/workflows/from-template/{id}` | Instantiate a template as a new workflow |

Sources: [backend/app/api/endpoints/workflows.py:70-973]()

### WorkflowHeaderMiddleware

`WorkflowHeaderMiddleware` (from `app.core.middleware.workflow`) is added before CORS in `main.py`. It injects the `X-Workflows-Started` response header (declared in `expose_headers`) so clients can detect when a request triggered background workflow execution.

Sources: [backend/main.py:62-73]()

---

## Code Structure Map

```mermaid
graph TD
    subgraph "API Layer"
        EP["app/api/endpoints/workflows.py\nrouter: APIRouter"]
    end

    subgraph "Service Layer"
        WS["app/services/workflow/\n__init__.py"]
        RM["RunManager"]
        ENG["engine/\nasync_executor.py\nstate_manager.py\nexecution_state.py"]
        PARSE["parser/\nmarker_parser.py\nmarker_renamer.py"]
        REG["registry.py\nNodeRegistry\ndiscover_workflow_nodes()"]
        TE["trigger_extractor.py\nsync_triggers_cache()"]
        VAL["validator.py\nvalidate_workflow()"]
        CL["cleanup.py\ncleanup_expired_runs()"]
        PATCH["patcher.py\nexecute_patch_with_validation()"]
    end

    subgraph "Core Layer"
        EVT["app/core/events.py\nemit_event()\non_event()"]
        SU["app/core/startup.py\nstartup()\ncleanup_zombie_runs()"]
        MW["app/core/middleware/workflow.py\nWorkflowHeaderMiddleware"]
        CFG["app/core/config.py\nWorkflowSettings"]
    end

    subgraph "Data Layer"
        MDL["app/db/models.py\nWorkflow\nWorkflowRun\nNodeExecutionState"]
    end

    EP --> WS
    EP --> RM
    EP --> ENG
    EP --> PARSE
    EP --> TE
    EP --> VAL
    EP --> PATCH
    WS --> REG
    WS --> RM
    ENG --> MDL
    REG --> EVT
    SU --> REG
    SU --> EVT
    MDL --> MDL
```

Sources: [backend/app/api/endpoints/workflows.py:1-30](), [backend/app/core/startup.py:1-62](), [backend/app/api/router.py:1-30]()