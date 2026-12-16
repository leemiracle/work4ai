<!-- source: DeepWiki mcp.deepwiki.com · repo RhythmicWave/NovelForge · page 1 Overview · fetched 2026-11-12 -->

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

