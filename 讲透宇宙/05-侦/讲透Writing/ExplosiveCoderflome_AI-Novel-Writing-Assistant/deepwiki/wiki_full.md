# Page: Project Overview

# Project Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AGENTS.md
- CONTRIBUTING.md
- LICENSE
- NOTICE
- README.md
- client/package.json
- desktop/package.json
- docs/README.md
- docs/design/style-engine-boundary-prd-v2.md
- docs/plans/prompt-workbench-context-and-step-runtime-plan.md
- docs/releases/release-notes.md
- package.json
- server/package.json
- shared/package.json

</details>



The **AI Novel Writing Assistant** (AI Novel Production Engine) is an open-source, AI-native production system designed specifically for long-form novel creation. Unlike traditional "chat-based" writing tools that focus on single-paragraph completions, this system is built to manage the entire lifecycle of a novel—from a vague initial spark to structured world-building, hierarchical planning, and automated drafting with stylistic consistency.

The project is architected as a **monorepo** to ensure tight coupling between the creative logic (Backend), the interactive workspace (Frontend), and the shared domain models (Shared).

## Core Design Philosophy

The system is built on several key product judgments:
1.  **AI-Director Model**: AI is not just a text generator; it is a system role that participates in planning, judgment, scheduling, execution, and tracking [README.md:53-53]().
2.  **Beginner-First UX**: The target audience is prioritized as newcomers who may not understand fiction craft, structure, or novel production workflows [README.md:51-51](), [AGENTS.md:35-43]().
3.  **Completion over Perfection**: The system focuses on "how to finish the whole book" first, with optimization following as a secondary step [README.md:52-52]().
4.  **Structural Integrity**: Long-form writing fails when it drifts. The system uses a multi-layer planning approach (Novel → Volume → Chapter → Scene) to maintain narrative coherence [README.md:108-113]().

## System Architecture

The project utilizes a three-layer monorepo structure managed by `pnpm` [package.json:10-17]().

### Monorepo Structure

| Package | Technology Stack | Responsibility |
| :--- | :--- | :--- |
| **`client/`** | React 19, Vite 7, TailwindCSS, Plate.js [client/package.json:16-60]() | Interactive workspace, Director dashboard, Creative Hub UI, and real-time state management. |
| **`server/`** | Node.js 20+, Express 5, Prisma 7, LangChain/LangGraph [server/package.json:47-66]() | AI Director services, RAG pipeline, LLM routing, and persistent storage via SQLite. |
| **`shared/`** | TypeScript [shared/package.json:1-7]() | Unified domain types, API contracts, and shared constants used by both client and server. |
| **`desktop/`** | Electron 35, better-sqlite3 [desktop/package.json:21-29]() | Windows desktop runtime for local-first execution. |

### High-Level Entity Relationship

This diagram maps the conceptual "Natural Language Space" (Story ideas) to the "Code Entity Space" (Prisma models and Services).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Idea / Prompt"] --> B["Story Macro"]
        B --> C["World & Characters"]
        C --> D["Volume Strategy"]
    end

    subgraph "Code Entity Space (server/src/)"
        D --> E["NovelService"]
        E --> F[("Prisma: Novel")]
        F --> G[("Prisma: VolumePlan")]
        G --> H[("Prisma: Chapter")]
        
        I["NovelDirectorService"] -- "Orchestrates" --> F
        J["NovelCorePipelineService"] -- "Generates" --> H
    end

    subgraph "UI Space (client/src/)"
        K["NovelEdit.tsx"] -- "Visualizes" --> F
        L["CreativeHubPage.tsx"] -- "Interacts with" --> I
    end
```
**Sources:** [README.md:106-114](), [README.md:150-202]().

## Key Subsystems

### 1. AI Director & Pipeline
The **Director** manages the high-level workflow. It can take a project from a "Book Contract" (defining the premise and selling points) through "Volume Strategy" into "Chapter Execution" [README.md:65-72]().
*   **Key Code:** `NovelDirectorService`, `NovelCorePipelineService`, `NovelWorkflowTask`.
*   **Details:** For details, see [Novel Lifecycle & AI Director](#2).

### 2. Volume & Story Planning
The system breaks down a novel into volumes (arcs). Each volume has its own "Beat Sheet" and "Chapter List" to ensure the story hits necessary emotional beats and plot points [README.md:111-113]().
*   **Key Code:** `VolumePlan`, `VolumeBeatSheet`, `StoryMacroPlanService`.
*   **Details:** For details, see [Volume Planning & Story Structure](#3).

### 3. LLM Layer & Prompt Registry
A centralized factory for routing tasks (planning, writing, reviewing, repairing) to different LLM providers (OpenAI, DeepSeek, SiliconFlow, xAI, etc.) based on task requirements [README.md:99-101]().
*   **Key Code:** `getLLM`, `ModelRouteConfig`, `PromptAsset`.
*   **Details:** For details, see [LLM Layer & Prompt System](#4).

### 4. RAG & Knowledge Base
Retrieval-Augmented Generation (RAG) ensures the AI remembers world-building details and character facts across hundreds of chapters using vector search [README.md:25-25](), [README.md:103-103]().
*   **Key Code:** `RagIndexService`, `VectorStoreService` (Qdrant).
*   **Details:** For details, see [RAG & Knowledge Base](#5).

### 5. Creative Hub
A conversational agent interface that allows authors to interact with their story assets using natural language. It uses an **Intent Planner** to translate user requests into tool calls [README.md:73-78]().
*   **Key Code:** `AgentRuntime`, `RunExecutionService`, `toolRegistry`.
*   **Details:** For details, see [Creative Hub & Agent System](#6).

### 6. Content Adaptation (Comic & Drama)
The system supports adapting novels into visual media formats like Comics and Short Dramas through specialized production pipelines [README.md:131-143]().
*   **Key Code:** `ComicProject`, `DramaProject`, `ComicPanelScriptService`, `DramaBatchOrchestrator`.
*   **Details:** For details, see [Adaptation Modules](#10).

## Developer Quick Links

### Environment & Setup
The project requires **Node 20.19+, 22.12+, or 24+** and **pnpm 10.6.0+** [package.json:6-9]().
*   **Details:** For details, see [Getting Started & Environment Setup](#1.1).

### Technical Deep Dives
*   **Architecture Detail:** For details, see [Architecture Overview](#1.2).
*   **Data Models:** For details, see [Prisma Schema & Data Models](#8.1).
*   **API Reference:** For details, see [REST API Routes](#8.2).

---
**Sources:** [README.md:1-150](), [package.json:1-69](), [server/package.json:1-78](), [client/package.json:1-61](), [AGENTS.md:33-44]().

---

# Page: Getting Started & Environment Setup

# Getting Started & Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- CONTRIBUTING.md
- LICENSE
- NOTICE
- client/index.html
- client/package.json
- client/src/api/novel/production.ts
- client/src/components/layout/ServerStartupGate.tsx
- client/src/main.tsx
- client/src/pages/drama/components/DramaEpisodeAudioPanel.tsx
- client/src/pages/novels/components/NovelEditView.tsx
- client/src/pages/novels/components/VersionHistoryTab.tsx
- docs/archive/project-init-spec.md
- docs/checkpoints/llm-schema-refactor-checkpoint.md
- docs/design/style-engine-prompt-compiler-v1.md
- docs/design/style-engine-v1.md
- docs/design/world-management-v2.md
- docs/wiki/workflows/novel-snapshot-retention.md
- package.json
- server/.env.example
- server/package.json
- server/scripts/prune-snapshots.cjs
- server/src/modules/novel/production/http/novelProductionRoutes.ts
- server/src/services/drama/audio/TTSProviderPort.ts
- server/src/services/novel/application/NovelApplicationServices.ts
- server/src/services/novel/novelCoreSnapshotService.ts
- shared/package.json

</details>



This page provides technical instructions for setting up the AI Novel Writing Assistant development environment. The project is managed as a TypeScript monorepo using `pnpm` workspaces, requiring specific Node.js versions and environment configurations for the frontend, backend, and shared logic.

## 1. System Requirements

The project enforces specific engine versions to ensure compatibility across the monorepo [package.json:6-9]().

| Requirement | Version |
| :--- | :--- |
| **Node.js** | `^20.19.0`, `^22.12.0`, or `>=24.0.0` [package.json:7]() |
| **pnpm** | `>=10.6.0` [package.json:8]() |
| **Operating System** | Linux, macOS, or Windows (WSL2 recommended) |

**Sources:** [package.json:1-9]()

---

## 2. Monorepo Structure

The project uses `pnpm` workspaces to manage three primary packages and an optional desktop shell [package.json:11-22]().

### 2.1 Package Overview
*   **`client/`**: React + Vite frontend application [client/package.json:2-8]().
*   **`server/`**: Express + Prisma backend, handling AI orchestration, RAG, and data persistence [server/package.json:2-19]().
*   **`shared/`**: Shared TypeScript types and Zod schemas used by both client and server [shared/package.json:2-12]().
*   **`desktop/`**: Electron-based desktop distribution [package.json:19-22]().

### 2.2 Data Flow & Dependency Diagram
The following diagram illustrates how the packages interact during development.

**Monorepo Package Interactions**
```mermaid
graph TD
    subgraph "Monorepo Root"
        Root["package.json"]
        Scripts["scripts/wait-for-port.cjs"]
    end

    subgraph "Packages"
        Shared["@ai-novel/shared"]
        Server["@ai-novel/server"]
        Client["@ai-novel/client"]
        Desktop["@ai-novel/desktop"]
    end

    Shared -- "exports (dist/index.js)" --> Server
    Shared -- "exports (dist/index.js)" --> Client
    Server -- "REST API (Port 3000)" --> Client
    Client -- "Vite Dev (Port 5173)" --> Desktop
    
    Scripts -- "Polls Port 3000" --> Server
    Scripts -- "Triggers" --> Client
```

**Sources:** [package.json:10-22](), [server/package.json:48](), [client/package.json:17](), [shared/package.json:8-21]()

---

## 3. Environment Configuration

The application requires environment variables to be defined in `.env` files. While a root `.env.example` exists as a reference [/.env.example:1-5](), the workspaces load from their respective directories.

### 3.1 Server Environment (`server/.env`)
Key configurations include database paths and LLM provider credentials [server/.env.example:1-65]().

| Variable | Description | Default |
| :--- | :--- | :--- |
| `PORT` | Backend server port [server/.env.example:1]() | `3000` |
| `DATABASE_URL` | Prisma connection string (PostgreSQL optional) | SQLite (default) |
| `OPENAI_API_KEY` | Primary LLM provider key [server/.env.example:25]() | (Required) |
| `RAG_ENABLED` | Toggle for Retrieval-Augmented Generation [server/.env.example:67]() | `true` |
| `QDRANT_URL` | Vector database endpoint [server/.env.example:75]() | `http://127.0.0.1:6333` |

### 3.2 Client Environment (`client/.env`)
The frontend requires the API base URL to communicate with the server [/.env.example:133]().

| Variable | Description | Value |
| :--- | :--- | :--- |
| `VITE_API_BASE_URL` | Server API endpoint | `http://localhost:3000/api` |

**Sources:** [server/.env.example:1-100](), [/.env.example:1-134]()

---

## 4. Installation & Startup

### 4.1 Dependency Installation
From the root directory, run:
```bash
pnpm install
```
This command installs dependencies for all workspaces and handles internal linking of the `@ai-novel/shared` package [package.json:1-5]().

### 4.2 Database Initialization
The server uses Prisma. Initialize the database schema and seed data using the following commands [server/package.json:37-43]():
```bash
# Generate Prisma Client and run migrations
pnpm db:migrate
# Seed the database with initial story modes and genres
pnpm db:seed
```

### 4.3 Running the Development Environment
The project uses `concurrently` to start all services with a single command [package.json:11-12]():
```bash
pnpm dev
```

#### Startup Logic & `wait-for-port.cjs`
To prevent the frontend from making API calls before the backend is ready, the `dev:client:wait` script utilizes `scripts/wait-for-port.cjs` [package.json:18]().

**Execution Flow:**
1.  **`dev:shared`**: Starts `tsc` in watch mode for the shared library [shared/package.json:26]().
2.  **`dev:server`**: Runs `ensure-dev-prisma.cjs` and starts the Express server via `ts-node-dev` [server/package.json:19]().
3.  **`dev:client:wait`**: Executes `wait-for-port.cjs --port 3000` before starting Vite [package.json:18]().
4.  **Vite Launch**: Once the server port is active, `pnpm dev:client` is executed [package.json:17-18]().

**Bootstrapping Sequence Diagram**
```mermaid
sequenceDiagram
    participant P as pnpm dev
    participant S as Server (@ai-novel/server)
    participant W as wait-for-port.cjs
    participant C as Client (@ai-novel/client)

    P->>S: pnpm dev:server
    P->>W: node scripts/wait-for-port.cjs --port 3000
    S->>S: ts-node-dev src/app.ts
    S->>S: Express App Listening on 3000
    loop Connection Polling
        W->>S: TCP Check (Port 3000)
        S-->>W: Connection Accepted
    end
    W->>P: Port Ready
    P->>C: pnpm dev:client (Vite)
```

**Sources:** [package.json:11-22](), [server/package.json:17-22](), [client/package.json:7-11](), [shared/package.json:25-27]()

---

## 5. Development Tools & Testing

The monorepo provides several utility scripts for maintenance and testing.

### 5.1 Resetting Novel Data
For testing the generation pipeline from scratch, developers can use the `devResetNovelChapters` utility [client/src/api/novel/production.ts:101-107](). This is accessible via the `NovelEditView` UI [client/src/pages/novels/components/NovelEditView.tsx:73-85]().

### 5.2 Test Suites
Tests are categorized by their scope:
*   **Fast Tests**: `pnpm test` (Server-side unit tests) [server/package.json:26]().
*   **Integration Tests**: `pnpm test:integration` (Full pipeline tests) [server/package.json:27]().
*   **Client Tests**: `pnpm test:client` [package.json:49]().

### 5.3 Drama & Comic Modules
If working on adaptation modules (Short Drama/Comic), additional environment variables for TTS and Video providers are required [server/.env.example:102-125](). The system includes a `MockTTSProvider` for local development without external API costs [server/src/services/drama/audio/TTSProviderPort.ts:25-39]().

**Sources:** [server/package.json:25-33](), [client/src/api/novel/production.ts:97-107](), [server/src/services/drama/audio/TTSProviderPort.ts:168-170]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- desktop/package.json
- docs/releases/release-notes.md
- docs/wiki/architecture/event-side-effect-boundaries.md
- docs/wiki/architecture/module-boundaries.md
- server/src/app.ts
- server/src/events/sideEffects/NovelSideEffectJobService.ts
- server/src/events/sideEffects/NovelSideEffectWorker.ts
- server/src/events/sideEffects/index.ts
- server/src/prisma/migrations.sqlite/20260526110000_novel_side_effect_jobs/migration.sql
- server/src/prisma/migrations/20260526110000_novel_side_effect_jobs/migration.sql
- shared/index.ts

</details>



This page describes the technical architecture of the AI Novel Writing Assistant. The system is designed as an "AI-Director" model, where the AI is not merely a text-completion engine but a system-level role that plans, executes, and audits the entire novel lifecycle [README.md:37-43]().

## 1. Monorepo Structure

The project uses a three-layer monorepo architecture managed by `pnpm` workspaces [README.md:7-9](). This ensures type safety across the network boundary and centralizes business logic.

| Layer | Technology Stack | Primary Responsibility |
| :--- | :--- | :--- |
| **Client** | React, Vite, Tailwind, TanStack Query | Novel workspace UI, Creative Hub interface, and state management hooks [README.md:8-9](). |
| **Server** | Express, Prisma, Node.js | Business logic orchestration, AI Director pipelines, and RAG services [README.md:9-14](). |
| **Shared** | TypeScript | Common interfaces, Enums, and API contract types [shared/index.ts:1-32](). |

## 2. System Architecture & Data Flow

The system is divided into several major subsystems that collaborate to transform a high-level "Idea" into a structured "Novel".

### Subsystem Relationship Diagram
The following diagram illustrates how the major components interact.

```mermaid
graph TD
    subgraph "Frontend (React/Vite)"
        NovelEdit["NovelEdit.tsx"]
        CreativeHub["CreativeHubPage"]
        TaskCenter["Task Center"]
    end

    subgraph "Orchestration Layer"
        Director["NovelDirectorService"]
        Pipeline["NovelPipelineRuntimeService"]
        Workflow["NovelWorkflowRuntimeService"]
    end

    subgraph "AI & Knowledge Engine"
        LLMFactor["LLM Factory"]
        RAG["RagIndexService"]
        StyleEngine["StyleEngineService"]
    end

    subgraph "Persistence (Data Entity Space)"
        Prisma["PrismaClient"]
        DB[("SQLite/PostgreSQL")]
        VectorDB[("Qdrant")]
    end

    NovelEdit -->|API Calls| Director
    CreativeHub -->|Intents| Workflow
    Director -->|Triggers| Pipeline
    Pipeline -->|Prompts| LLMFactor
    Pipeline -->|Context| RAG
    Pipeline -->|Constraints| StyleEngine
    
    Director & Pipeline & Workflow --> Prisma
    Prisma --> DB
    RAG --> VectorDB
```
Sources: [README.md:7-14](), [server/src/app.ts:41-61](), [docs/wiki/architecture/module-boundaries.md:11-14]().

---

## 3. The AI-Director Model

The core philosophy of the codebase is the **AI-Director**. Unlike traditional "Co-pilot" editors, the Director manages the novel through a state-machine-like workflow [README.md:47-54]().

### 3.1 Director Pipeline Phases
The Director guides a novel through several sequential checkpoints [README.md:65-72]():
1.  **Candidate Selection**: Generating book-level directions (Title, Pitch) from a prompt.
2.  **Book Contract (Framing)**: Finalizing the "Framing" (Selling points, audience, tone).
3.  **Character Setup**: Building the character cast, identity anchors, and relations.
4.  **Volume Strategy**: Planning the narrative arc and volume counts.
5.  **Structured Outline**: Decomposing the strategy into chapter lists and beat sheets.
6.  **Auto Execution**: Automated generation of chapters with audit and repair loops.

### 3.2 Workflow & Pipeline Runtime
The system handles long-running AI tasks through specialized services:
*   **`NovelWorkflowRuntimeService`**: Manages the high-level Director stages and task state transitions [server/src/app.ts:31](), [docs/wiki/architecture/module-boundaries.md:28-29]().
*   **`NovelPipelineRuntimeService`**: Orchestrates the batch generation of chapters, ensuring consistency and quality gates [server/src/app.ts:48](), [server/src/app.ts:61]().

---

## 4. Technical Subsystems

### 4.1 Generation Pipeline (The "Writer")
The generation process is encapsulated in the `ChapterRuntimeCoordinator`. It moves chapters through a defined lifecycle involving drafting, auditing, and repairing [docs/wiki/architecture/module-boundaries.md:22-24](), [docs/wiki/architecture/module-boundaries.md:34]().

```mermaid
stateDiagram-v2
    [*] --> "Pending" : createChapter()
    "Pending" --> "Drafting" : ChapterRuntimeCoordinator.run()
    "Drafting" --> "Auditing" : AuditService.audit()
    "Auditing" --> "Repairing" : runRepairLoop()
    "Auditing" --> "Finalizing" : ChapterTimelineFinalizationService
    "Repairing" --> "Finalizing"
    "Finalizing" --> [*]
```
Sources: [docs/wiki/architecture/module-boundaries.md:22-27](), [docs/wiki/architecture/module-boundaries.md:75-76]().

### 4.2 Retrieval-Augmented Generation (RAG)
The system uses `RagIndexService` to manage knowledge. Documents are chunked and stored in a vector database. During chapter generation, the system retrieves relevant facts (World settings, character history) to ensure continuity [README.md:92-98](), [server/src/app.ts:45]().

### 4.3 Style Engine & Writing Formula
Writing style is a first-class asset. The **Style Engine** allows users to extract style features from existing text and bind them to a novel [README.md:85-91](). These rules are compiled into instructions for the LLM during generation [README.md:89-90]().

---

## 5. Resilience & Event-Driven Side Effects

Because AI tasks can take minutes to complete, the system includes robust recovery and background processing:
*   **`NovelSideEffectJob`**: A持久化队列 for background tasks like character dynamic synchronization and RAG re-indexing [docs/wiki/architecture/event-side-effect-boundaries.md:9-15]().
*   **`NovelSideEffectWorker`**: A background worker that leases and executes side-effect jobs with exponential backoff and idempotency [server/src/events/sideEffects/NovelSideEffectWorker.ts:19-37](), [server/src/events/sideEffects/NovelSideEffectJobService.ts:55-70]().
*   **`ChapterTimelineFinalizationService`**: A strict boundary that ensures all timeline events and facts are committed before a chapter is considered "done" [docs/wiki/architecture/module-boundaries.md:24-27]().

### Side Effect Execution Flow
```mermaid
sequenceDiagram
    participant Bus as "novelEventBus"
    participant Handler as "EventHandler"
    participant DB as "Prisma/SQLite"
    participant Worker as "NovelSideEffectWorker"

    Bus->>Handler: ChapterFinalizedEvent
    Handler->>DB: enqueueJob(jobType: SYNC_CHARACTERS)
    Note over Worker, DB: Worker polls every 5s
    Worker->>DB: leaseNext()
    DB-->>Worker: Job Data
    Worker->>Worker: execute(job)
    Worker->>DB: markSucceeded()
```
Sources: [server/src/events/sideEffects/NovelSideEffectWorker.ts:39-50](), [docs/wiki/architecture/event-side-effect-boundaries.md:9-16](), [server/src/events/sideEffects/NovelSideEffectJobService.ts:115-148]().

---

## 6. Key Data Models

| Model | Code Entity | Description |
| :--- | :--- | :--- |
| **Novel** | `Novel` | The root entity containing metadata, status, and configuration [server/src/app.ts:130](). |
| **Chapter** | `Chapter` | Individual units of text with generation states and quality scores [docs/wiki/architecture/module-boundaries.md:24](). |
| **SideEffectJob** | `NovelSideEffectJob` | Represents a background task for domain side effects [server/src/prisma/migrations/20260526110000_novel_side_effect_jobs/migration.sql:1-19](). |
| **Workflow** | `NovelWorkflowTask` | State machine tracking for the AI Director phases [server/src/app.ts:31](). |
| **Drama/Comic** | `DramaProject` / `ComicProject` | Adaptation projects derived from a source novel [server/src/app.ts:134-135](). |

Sources: [server/src/app.ts:119-150](), [docs/wiki/architecture/module-boundaries.md:73-81]().

---

# Page: Novel Lifecycle & AI Director

# Novel Lifecycle & AI Director

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TASK.md
- client/src/components/layout/NovelWorkspaceRail.tsx
- client/src/pages/novels/NovelEdit.tsx
- client/src/pages/novels/components/NovelAutoDirectorProgressPanel.tsx
- client/src/pages/novels/components/NovelEditView.types.ts
- client/src/pages/novels/components/NovelTaskDrawer.tsx
- client/src/pages/novels/components/novelAutoDirectorProgressPanelQueryKeys.test.mjs
- client/src/pages/novels/novelWorkspaceNavigation.test.mjs
- client/src/pages/novels/novelWorkspaceNavigation.ts
- docs/wiki/workflows/auto-director-runtime.md
- server/src/prompting/registry.ts
- server/src/services/novel/director/NovelDirectorService.ts
- server/src/services/novel/director/projections/DirectorTaskSnapshotService.ts
- server/src/services/novel/workflow/NovelWorkflowService.ts
- server/tests/directorDashboardViewBuilder.test.js
- server/tests/novelDirectorRetry.test.js
- shared/types/novel.ts
- shared/types/novelDirector.ts

</details>



The AI Novel Writing Assistant operates on an **AI-Director model**, where the system acts as a coordinator for planning, execution, and quality control rather than just a simple text completion engine [TASK.md:5-7](). This page provides a high-level overview of the novel's journey from a vague inspiration to a structured, chapter-by-chapter production.

## The End-to-End Lifecycle

The novel creation process is managed by the `NovelDirectorService`, which orchestrates the transition from creative intent to granular scene execution [server/src/services/novel/director/NovelDirectorService.ts:105-146]().

### 1. Conceptualization & Framing
The lifecycle begins in the `NovelCreate` page. The AI Director generates **Director Candidates**—multiple sets of titles, themes, and "Book Contracts" (target audience, selling points, and first 30-chapter promises) [shared/types/novelDirector.ts:57-78]().
*   **For details, see [Novel Creation & Director Candidates](#2.1).**

### 2. Macro Planning
Once a direction is confirmed, the system enters the **Story Macro** phase. It decomposes the idea into a structured foundation using the `StoryMacroPlanService` [server/src/services/novel/director/NovelDirectorService.ts:39-42](). This includes world-building axioms and a dynamic character cast.
*   **For details, see [Director Pipeline Phases](#2.2).**

### 3. Volume Strategy & Skeleton
Long-form narratives are divided into **Volumes**. The Director creates a **Volume Strategy** and a **Volume Skeleton** (opening hooks, pressure sources, and payoffs for each volume) via the `NovelVolumeService` [server/src/services/novel/director/NovelDirectorService.ts:112]().

### 4. Structured Outline & Chaptering
The "Skeleton" is expanded into a **Beat Sheet** (rhythm board) and then into a specific **Chapter List**. This phase bridges the gap between high-level plot points and actionable writing tasks [server/tests/novelDirectorRetry.test.js:144-168]().

### 5. Chapter Execution & Runtime
The **Chapter Runtime** handles the actual generation. It assembles a context package to drive the LLM through a `draft` -> `review` -> `repair` loop [TASK.md:15-18](). The `NovelDirectorAutoExecutionRuntime` manages this for batch processing [server/src/services/novel/director/NovelDirectorService.ts:119-141]().
*   **For details, see [Novel Edit Workspace (Frontend)](#2.3).**

### 6. Workflow Task Management
As chapters are written, the system updates the story state. If the quality falls below thresholds, the system applies a "Quality Budget" (patch -> rewrite -> replan) [shared/types/novelDirector.ts:141-174]().
*   **For details, see [Workflow Task Management](#2.4).**

---

## AI Director System Architecture

The AI Director is the orchestration layer that manages transitions between phases. It supports primary run modes such as `full_book_autopilot` (completely automated) and `auto_to_ready` (stops after planning) [shared/types/novelDirector.ts:82-89]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how high-level creative concepts (Natural Language Space) map to specific system entities and data models (Code Entity Space).

**Diagram: Concept-to-Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space (User Intent)"]
        A["FuzzyInspiration"]
        B["BookDirection"]
        C["StoryRules"]
        D["CharacterGrowth"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space (System Implementation)"]
        A --> E["NovelCreate.tsx"]
        B --> F["BookContract"]
        C --> G["StoryConstraintEngine"]
        D --> H["CharacterTimeline"]
        
        F --> I["NovelDirectorService"]
        G --> I
        H --> I
    end
    
    I --> J["Prisma.Novel"]
    I --> K["Prisma.VolumePlan"]
    I --> L["NovelWorkflowTask"]
end
```
**Sources:** [server/src/services/novel/director/NovelDirectorService.ts:105-146](), [shared/types/novel.ts:145-186](), [shared/types/novelDirector.ts:192-200](), [shared/types/novelWorkflow.ts:17-18]()

---

## Lifecycle State Machine

The progression of a novel is tracked via `NovelWorkflowCheckpoint` and `ChapterStatus`. The system uses a "Takeover" mechanism in the `NovelEdit.tsx` UI to prevent conflicts while the AI Director is running background tasks [client/src/pages/novels/NovelEdit.tsx:106-123]().

**Diagram: Novel Progress & UI Takeover Flow**
```mermaid
stateDiagram-v2
    [*] --> candidate_selection_required: "Novel Created"
    candidate_selection_required --> book_contract_ready: "Confirm Direction"
    book_contract_ready --> character_setup_required: "Generate Cast"
    character_setup_required --> volume_strategy_ready: "Approve Characters"
    volume_strategy_ready --> chapter_batch_ready: "Generate Skeleton"
    
    state "AITakeoverMode" as Takeover {
        chapter_batch_ready --> Running: "NovelDirectorAutoExecutionRuntime"
        Running --> quality_repair: "Quality Check Fail"
        quality_repair --> Running: "Auto Repair"
    }
    
    Running --> workflow_completed: "Final Audit Passed"
    workflow_completed --> [*]

    note right of Takeover
        UI uses NovelEditTakeoverState
        managed by useNovelEditWorkflow
    end
```
**Sources:** [client/src/pages/novels/components/NovelAutoDirectorProgressPanel.tsx:123-152](), [client/src/pages/novels/NovelEdit.tsx:71-74](), [shared/types/novelDirector.ts:141-152]()

---

## Summary of Major Components

| Component | Code Identifier | Responsibility |
| :--- | :--- | :--- |
| **Director Task** | `NovelAutoDirectorTaskSummary` | Tracks background progress and current stage [shared/types/novel.ts:114-130](). |
| **Checkpoints** | `NovelWorkflowCheckpoint` | Defines "Hard Gates" where the system pauses for user input [client/src/pages/novels/components/NovelAutoDirectorProgressPanel.tsx:123-152](). |
| **Execution Plan** | `DirectorAutoExecutionPlan` | Defines the scope (chapters/volumes) for automated writing [shared/types/novelDirector.ts:192-200](). |
| **Quality Ledger** | `DirectorQualityLoopBudgetLedger` | Tracks repair attempts and prevents infinite loops [shared/types/novelDirector.ts:176-179](). |
| **Takeover State** | `NovelEditTakeoverState` | Manages frontend UI locking during AI execution [client/src/pages/novels/components/NovelEditView.types.ts:74](). |

**Sources:** [shared/types/novel.ts](), [shared/types/novelDirector.ts](), [client/src/pages/novels/NovelEdit.tsx]()

---

# Page: Novel Creation & Director Candidates

# Novel Creation & Director Candidates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/api/novel/core.ts
- client/src/api/novel/shared.ts
- client/src/lib/directorCockpitActions.ts
- client/src/lib/novelWorkflowTaskUi.ts
- client/src/pages/Home.tsx
- client/src/pages/novels/NovelCreate.tsx
- client/src/pages/novels/NovelList.tsx
- client/src/pages/novels/components/NovelAutoDirectorCandidateDialog.tsx
- client/src/pages/novels/components/NovelAutoDirectorCandidateSelectionContent.tsx
- client/src/pages/novels/components/NovelAutoDirectorDialog.shared.ts
- client/src/pages/novels/components/NovelAutoDirectorDialog.tsx
- client/src/pages/novels/components/NovelAutoDirectorIdeaInspirationPanel.tsx
- client/src/pages/novels/components/NovelAutoDirectorSetupPanel.tsx
- client/src/pages/novels/components/NovelBasicInfoForm.tsx
- client/src/pages/novels/components/NovelExistingProjectTakeoverDialog.tsx
- client/src/pages/novels/components/useNovelAutoDirectorCandidateMutations.ts
- client/src/pages/novels/hooks/useNovelEditInitialization.ts
- client/src/pages/novels/novelBasicInfo.shared.ts
- client/src/pages/novels/novelEditTakeover.shared.ts
- client/src/pages/settings/ModelRouteFields.tsx
- client/src/pages/settings/ModelRoutesPage.tsx
- client/src/pages/settings/modelRoutes.utils.ts
- server/src/llm/reasoning.ts
- server/src/prisma/migrations.sqlite/20260426110000_character_library_sync/migration.sql
- server/src/prompting/prompts/novel/ideaInspiration.promptSchemas.ts
- server/src/prompting/prompts/novel/ideaInspiration.prompts.ts
- server/src/services/novel/novelCoreCrudService.ts
- server/src/services/task/adapters/AgentRunTaskAdapter.ts
- server/src/services/task/taskVisibility.ts
- server/tests/reasoningHandling.test.js

</details>



The **Novel Creation** process is the entry point of the system's "AI-Director" model. It transitions a user's vague inspiration into a structured **Book Contract** through a candidate generation and refinement flow. This phase is managed by the `NovelDirectorService` (server-side) and visualized through the `NovelAutoDirectorDialog` (client-side).

## 1. Creation Flow Overview

The creation lifecycle is designed to minimize cognitive load for beginners while providing high-level steering for experienced writers. It consists of three primary stages: **Idea Input**, **Candidate Selection**, and **Automated Pipeline Execution**.

### Natural Language to Code Entity Mapping
The following diagram illustrates how user inputs in the UI map to backend services and data models.

**Diagram: Creation Flow Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace_UI"
        A["NovelCreate.tsx"] -- "Idea/Inspiration" --> B["NovelAutoDirectorDialog.tsx"]
        B -- "Selection/Refinement" --> C["NovelAutoDirectorCandidateSelectionContent.tsx"]
    end

    subgraph "CodeEntitySpace_Server"
        B -- "POST /api/novel-workflow/bootstrap" --> D["NovelWorkflowService.bootstrapNovelWorkflow"]
        C -- "POST /api/novel-director/confirm-candidate" --> E["confirmDirectorCandidate"]
        E -- "Updates" --> F["Prisma.Novel"]
        E -- "Initializes" --> G["NovelWorkflowTask"]
    end

    F -- "Linked to" --> H["Book Contract (Framing)"]
```
Sources: [client/src/pages/novels/NovelCreate.tsx:7-8](), [client/src/pages/novels/components/NovelAutoDirectorDialog.tsx:19-23](), [server/src/services/novel/novelCoreCrudService.ts:26-30]()

---

## 2. Director Candidates & Refinement

When a user submits an idea, the system generates a batch of **Director Candidates**. Each candidate represents a distinct creative direction (e.g., different plot twists, tones, or protagonist paths).

### Key Functions & Logic
- **Idea Generation**: Users can manually enter ideas or use `generateDirectorIdeaInspirations` to get AI-suggested angles [client/src/pages/novels/components/NovelAutoDirectorDialog.tsx:22-23]().
- **Candidate Generation**: The system produces `DirectorCandidateBatch` objects. Multiple batches can be merged using `mergeDirectorCandidateBatches` [client/src/pages/novels/components/NovelAutoDirectorDialog.tsx:9-12]().
- **Correction Presets**: Users can apply `DirectorCorrectionPreset` (e.g., "More Conflict") to refine the candidates [client/src/pages/novels/components/NovelAutoDirectorDialog.tsx:14-18]().
- **Title Workshop**: `applyDirectorCandidateTitleOption` allows users to cycle through AI-generated titles for a selected candidate [client/src/pages/novels/components/NovelAutoDirectorDialog.tsx:64-66]().

### Data Flow: Candidate Lifecycle
| Phase | Action | Entity |
| :--- | :--- | :--- |
| **Inspiration** | `onGenerateIdeaInspirations` | `DirectorIdeaInspiration` |
| **Generation** | `buildAutoDirectorRequestPayload` | `DirectorCandidateBatch` |
| **Refinement** | `toggleDirectorCorrectionPreset` | Updated `DirectorCandidate` |
| **Confirmation** | `confirmDirectorCandidate` | `Prisma.Novel` + `NovelWorkflowTask` |

Sources: [client/src/pages/novels/components/NovelAutoDirectorDialog.tsx:105-121](), [client/src/pages/novels/components/NovelAutoDirectorDialog.shared.ts:51-105](), [client/src/pages/novels/components/NovelAutoDirectorSetupPanel.tsx:127-135]()

---

## 3. Run Modes & The Book Contract

The **Book Contract** is a conceptual anchor representing the finalized "framing" of the novel (title, genre, target audience, selling points). Once confirmed, the system initiates a background workflow based on the selected **Run Mode**.

### Run Modes (`DirectorRunMode`)
The system supports three primary execution strategies defined in `RUN_MODE_OPTIONS`:
1. `stage_review`: (Implicit in some flows) The AI stops at major milestones for user approval.
2. `auto_to_ready`: AI prepares book-level planning, volume/chapter arrangements, and execution resources, then stops for user confirmation before writing [client/src/pages/novels/components/NovelAutoDirectorDialog.shared.ts:21-26]().
3. `auto_to_execution`: AI prepares planning and immediately begins executing (writing/reviewing) a specific range of chapters [client/src/pages/novels/components/NovelAutoDirectorDialog.shared.ts:28-31]().
4. `full_book_autopilot`: AI attempts to complete the entire book planning and execution lifecycle with minimal intervention [client/src/pages/novels/components/NovelAutoDirectorDialog.shared.ts:16-19]().

**Diagram: Run Mode Logic & State**
```mermaid
graph TD
    subgraph "DirectorRunModes"
        M1["full_book_autopilot"]
        M2["auto_to_ready"]
        M3["auto_to_execution"]
    end

    subgraph "ExecutionState"
        S1["Story Macro"]
        S2["Character Setup"]
        S3["Volume Strategy"]
        S4["Chapter Execution"]
    end

    M2 -- "Stops at" --> S3
    M3 -- "Targets" --> S4
    M1 -- "Continuous" --> S4
```
Sources: [client/src/pages/novels/components/NovelAutoDirectorDialog.shared.ts:14-32](), [client/src/pages/novels/components/NovelAutoDirectorDialog.tsx:115-117]()

---

## 4. Workflow Persistence & Takeover

All Director actions are wrapped in a `NovelWorkflowTask`. This ensures that long-running LLM processes can survive server restarts or browser refreshes.

### Existing Project Takeover
The `NovelExistingProjectTakeoverDialog` allows the AI Director to "take over" a manually created project or resume an interrupted one.
- **Readiness Check**: `getDirectorTakeoverReadiness` determines if a project has enough metadata to be managed by the AI [client/src/pages/novels/components/NovelExistingProjectTakeoverDialog.tsx:13-14]().
- **Strategy Selection**: Users can choose to `continue_existing` progress or `restart_current_step` [client/src/pages/novels/components/NovelExistingProjectTakeoverDialog.tsx:81-92]().

### Checkpoints & Status UI
The system uses `NovelWorkflowCheckpoint` to track where the AI is in the lifecycle:
- `candidate_selection_required`: Initial direction choice.
- `book_contract_ready`: Framing is finalized.
- `character_setup_required`: Waiting for character cast approval.
- `chapter_batch_ready`: Planning is done, waiting to start writing.

**Status Mapping Table**
| Checkpoint | UI Label | Action Required |
| :--- | :--- | :--- |
| `candidate_selection_required` | "等待确认书级方向" | Choose a candidate [client/src/lib/novelWorkflowTaskUi.ts:35-37]() |
| `character_setup_required` | "角色准备待审核" | Review character list [client/src/lib/novelWorkflowTaskUi.ts:41-43]() |
| `chapter_batch_ready` | "自动执行已暂停" | Trigger batch writing [client/src/lib/novelWorkflowTaskUi.ts:47-49]() |

Sources: [client/src/lib/novelWorkflowTaskUi.ts:34-57](), [client/src/pages/novels/novelEditTakeover.shared.ts:20-46](), [client/src/pages/novels/components/NovelExistingProjectTakeoverDialog.tsx:158-163]()

---

# Page: Director Pipeline Phases

# Director Pipeline Phases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TASK.md
- docs/wiki/workflows/auto-director-world-setup.md
- docs/wiki/workflows/lazy-chapter-planning.md
- server/src/prompting/registry.ts
- server/src/services/novel/director/NovelDirectorService.ts
- server/src/services/novel/director/automation/novelDirectorAutoExecution.ts
- server/src/services/novel/director/automation/novelDirectorAutoExecutionCheckpointRuntime.ts
- server/src/services/novel/director/automation/novelDirectorAutoExecutionRuntime.ts
- server/src/services/novel/director/automation/novelDirectorAutoExecutionRuntimePorts.ts
- server/src/services/novel/director/automation/novelDirectorAutoExecutionRuntimePreparation.ts
- server/src/services/novel/director/automation/novelDirectorAutoExecutionScopeRuntime.ts
- server/src/services/novel/director/novelDirectorPipelineRuntime.ts
- server/src/services/novel/director/runtime/DirectorNodeRunner.ts
- server/src/services/novel/director/runtime/DirectorPolicyEngine.ts
- server/src/services/novel/director/runtime/DirectorRuntimeService.ts
- server/src/services/novel/director/runtime/DirectorRuntimeStore.ts
- server/src/services/novel/director/runtime/novelDirectorTakeoverRuntime.ts
- server/src/services/novel/director/state/DirectorStateReader.ts
- server/src/services/novel/director/workflowStepRuntime/DirectorCoreStepModuleRuntime.ts
- server/src/services/novel/director/workflowStepRuntime/WorkflowStepModule.ts
- server/src/services/novel/director/workflowStepRuntime/directorCandidateStepModules.ts
- server/src/services/novel/director/workflowStepRuntime/directorExecutionStepModules.ts
- server/src/services/novel/director/workflowStepRuntime/directorPlanningStepModules.ts
- server/src/services/novel/director/workflowStepRuntime/directorStructuredOutlineStepFactory.ts
- server/src/services/novel/director/workflowStepRuntime/directorStructuredOutlineStepModules.ts
- server/src/services/novel/director/workflowStepRuntime/directorWorkflowPlans.ts
- server/src/services/novel/director/workflowStepRuntime/directorWorkflowStepIds.ts
- server/src/services/novel/director/workflowStepRuntime/directorWorkflowStepModules.ts
- server/src/services/novel/director/workflowStepRuntime/directorWorkflowStepRegistry.ts
- server/src/services/novel/director/workflowStepRuntime/directorWorkflowStepShared.ts
- server/src/services/novel/production/GenerationDecisionEngine.ts
- server/src/services/novel/workflow/NovelWorkflowService.ts
- server/tests/directorNodeRunner.test.js
- server/tests/directorRuntimePolicy.test.js
- server/tests/directorStateReader.test.js
- server/tests/directorWorkflowStepModules.test.js
- server/tests/generationDecisionEngine.test.js
- server/tests/novelDirectorAutoExecutionRuntime.test.js
- server/tests/novelDirectorPipelineRuntime.test.js
- server/tests/novelDirectorRetry.test.js
- server/tests/novelDirectorRuntimeOrchestrator.test.js
- server/tests/novelDirectorStageNodeAdapters.test.js
- server/tests/novelDirectorTakeover.test.js
- shared/types/novelDirector.ts

</details>



The **Director Pipeline** is a managed sequence of high-level creative tasks orchestrated by the `NovelDirectorService`. It automates the transition from a raw story idea to a fully structured novel ready for chapter-by-chapter execution. This pipeline operates as a state machine within the `NovelWorkflowTask` framework, allowing for long-running background execution, manual checkpoints, and automated recovery across server restarts.

## Pipeline Orchestration

The pipeline is primarily driven by the `NovelDirectorService` in `[server/src/services/novel/director/NovelDirectorService.ts:105-146]()`. It manages the flow between sequential phases, each responsible for a different layer of the novel's hierarchy. The service utilizes the `NovelDirectorRuntimeOrchestrator` to execute modular steps defined as `WorkflowStepModule` `[server/src/services/novel/director/NovelDirectorService.ts:142-146]()`.

### The Director Progress Tracker
To provide real-time feedback, the service tracks progress through distinct stages.
- **Key Implementation**: The `NovelDirectorPipelineRuntime` determines the `safeStartPhase` and iterates through a predefined sequence: `story_macro`, `book_contract`, `world_setup`, `character_setup`, `volume_strategy`, and `structured_outline` `[server/src/services/novel/director/novelDirectorPipelineRuntime.ts:101-114]()`.
- **Progress Breakdown**: Progress is reported via the `DirectorEventProjectionService` and `DirectorRuntimeService`, which provide fields like `progressBreakdown` and `displayStatus` to the frontend `[server/src/services/novel/director/NovelDirectorService.ts:114-115]()`, `[TASK.md:23-24]()`.

### Sequence Diagram: Pipeline Execution Flow
This diagram shows how `NovelDirectorService` coordinates with specialized runtime orchestrators and step modules.

```mermaid
sequenceDiagram
    participant ND as "NovelDirectorService"
    participant OR as "NovelDirectorRuntimeOrchestrator"
    participant PR as "NovelDirectorPipelineRuntime"
    participant AE as "NovelDirectorAutoExecutionRuntime"
    participant WS as "WorkflowStepModule"

    ND->>PR: "runPipeline(input)"
    PR->>PR: "resolveSafeDirectorPipelineStartPhase"
    
    loop "For each Phase in [Macro, Contract, World, Character, Volume, Outline]"
        PR->>OR: "runStepModule(module)"
        OR->>WS: "inspectReadiness / inspectCompletion"
        WS-->>OR: "Ready to run"
        OR->>WS: "runNode (via DirectorRuntime)"
        WS-->>OR: "Artifacts produced"
    end

    PR-->>ND: "Pipeline Completed"
    
    Note over ND, AE: "If runMode is auto_to_execution"
    ND->>AE: "runFromReady(taskId, novelId)"
    AE->>AE: "autoExecutionLoop"
```
**Sources**: `[server/src/services/novel/director/NovelDirectorService.ts:142-146]()`, `[server/src/services/novel/director/novelDirectorPipelineRuntime.ts:101-118]()`, `[server/src/services/novel/director/automation/novelDirectorAutoExecutionRuntime.ts:58-70]()`.

---

## Phase Deep Dive

### 1. Story Macro & Book Contract
The entry point of the creative process. It transforms the initial idea into a core story plan and a "Book Contract" (a set of constraints and promises).
- **Implementation**: Managed by `runDirectorStoryMacroPhase` and `runDirectorBookContractPhase` `[server/src/services/novel/director/novelDirectorPipelineRuntime.ts:35-37]()`.
- **Step Module**: `getDirectorPlanningStepModule("story_macro")` `[server/src/services/novel/director/novelDirectorPipelineRuntime.ts:120-120]()`.

### 2. Character & World Setup
Generates a cast of characters and world axioms that fit the story's themes.
- **Implementation**: `runDirectorCharacterSetupPhase` `[server/src/services/novel/director/novelDirectorPipelineRuntime.ts:29-29]()`.
- **Quality Gate**: Character setup results can return `waiting_review`, pausing the pipeline for user approval if the generated cast doesn't meet quality thresholds `[server/src/services/novel/director/novelDirectorPipelineRuntime.ts:63-72]()`.

### 3. Volume Strategy
Determines the high-level pacing and major milestones for the book's volumes.
- **Implementation**: `runDirectorVolumeStrategyPhase` `[server/src/services/novel/director/novelDirectorPipelineRuntime.ts:31-31]()`.
- **Logic**: Uses the `volume.strategy.generate` step module to produce a `VolumePlanDocument` `[server/tests/directorWorkflowStepModules.test.js:58-61]()`.

### 4. Structured Outline
Drills down into the volume to create a scene-by-scene roadmap, including beat sheets and chapter lists.
- **Implementation**: `runDirectorStructuredOutlinePhase` `[server/src/services/novel/director/novelDirectorPipelineRuntime.ts:30-30]()`.
- **High Memory Management**: This phase uses `assertHighMemoryStartAllowed` to ensure the server has enough resources for generating dense chapter detail bundles `[server/src/services/novel/director/novelDirectorPipelineRuntime.ts:89-98]()`.

### 5. Auto Execution (Autopilot)
The final phase where the director hands off to the chapter generation pipeline.
- **Implementation**: `NovelDirectorAutoExecutionRuntime.runFromReady` `[server/src/services/novel/director/automation/novelDirectorAutoExecutionRuntime.ts:58-70]()`.
- **Behavior**: It manages an `autoExecutionLoop` that monitors pipeline jobs, handles quality repairs, and applies "Circuit Breakers" if repetitive failures occur `[server/src/services/novel/director/automation/novelDirectorAutoExecutionRuntime.ts:160-161]()`, `[server/src/services/novel/director/automation/novelDirectorAutoExecutionRuntime.ts:99-110]()`.

---

## Checkpoints and Resume Targets

The pipeline is designed to be asynchronous and interruptible via a "Takeover" mechanism.

### Takeover Strategy
When a user resumes a novel project, the `NovelDirectorService` uses `resolveDirectorTakeoverPlan` to determine where to restart.
- **Strategies**: `continue_existing` (preserves progress) or `fresh_start` (overwrites) `[server/tests/novelDirectorTakeover.test.js:78-82]()`.
- **Heuristics**: If a volume is planned but chapters are missing "Execution Contracts" (scene cards), the takeover routes back to `structured_outline` even if the user requested `chapter_execution` `[server/tests/novelDirectorTakeover.test.js:105-126]()`.

### Circuit Breakers
In `full_book_autopilot` mode, the system protects against LLM "hallucination loops" or repeated quality failures.
- **Reasons**: `auto_repair_exhausted`, `replan_loop`, `model_unavailable`, `usage_anomaly` `[shared/types/novelDirector.ts:110-121]()`.
- **State**: The `DirectorCircuitBreakerState` tracks failure counts and suggests recovery actions like `switch_model` or `manual_repair` `[shared/types/novelDirector.ts:122-139]()`.

---

## Data Flow: Director State to Persistence

This diagram maps the high-level Director concepts to the underlying Code Entities and Database models.

```mermaid
graph TD
    subgraph "Natural Language / UI Space"
        A["DirectorCandidateRequest"] --> B["NovelAutoDirectorProgressPanel"]
        B --> C["Takeover / Resume Action"]
    end

    subgraph "Code Entity Space (server/src/...)"
        D["NovelDirectorService"] -- "orchestrates" --> E["NovelDirectorPipelineRuntime"]
        E -- "runs" --> F["WorkflowStepModule"]
        F -- "produces" --> G["DirectorWorkspaceArtifactInventory"]
        D -- "delegates" --> H["NovelDirectorAutoExecutionRuntime"]
    end

    subgraph "Persistence (Prisma Schema)"
        I[("prisma.novelWorkflowTask")]
        J[("prisma.artifact")]
        K[("prisma.volumePlan")]
        L[("prisma.chapter")]
    end

    D --> I
    G --> J
    F -- "writes" --> K
    H -- "triggers pipeline" --> L
```
**Sources**: `[server/src/services/novel/director/NovelDirectorService.ts:105-146]()`, `[server/src/services/novel/director/novelDirectorPipelineRuntime.ts:101-118]()`, `[server/src/services/novel/director/workflowStepRuntime/WorkflowStepModule.ts:10-15]()`, `[server/src/services/novel/director/automation/novelDirectorAutoExecutionRuntime.ts:49-50]()`.

### Phase Status Table

| Phase | Internal Stage | Step Module ID | Recovery Logic |
| :--- | :--- | :--- | :--- |
| **Story Macro** | `story_macro` | `story.macro.plan` | `replanNovel` |
| **Book Contract** | `book_contract` | `book.contract.create` | `regenerateField` |
| **Character Setup** | `character_setup` | `character.base.skeleton` | `healBrokenCandidateSeed` |
| **Volume Strategy** | `volume_strategy` | `volume.strategy.generate` | `resetDirectorTakeoverCurrentStep` |
| **Structured Outline** | `structured_outline` | `volume.beat_sheet.generate` | `backfill_structured_outline` |
| **Auto Execution** | `chapter_execution` | `chapter.draft.write` | `auto_repair_loop` |

**Sources**: `[server/src/services/novel/director/novelDirectorPipelineRuntime.ts:107-114]()`, `[server/src/services/novel/director/workflowStepRuntime/directorWorkflowStepModules.ts:38-48]()`, `[TASK.md:16-22]()`.

---

# Page: Novel Edit Workspace (Frontend)

# Novel Edit Workspace (Frontend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- client/src/api/novel/production.ts
- client/src/components/layout/NovelWorkspaceRail.tsx
- client/src/pages/drama/components/DramaEpisodeAudioPanel.tsx
- client/src/pages/novels/NovelChapterEdit.tsx
- client/src/pages/novels/NovelEdit.tsx
- client/src/pages/novels/components/ChapterExecutionQueueCard.tsx
- client/src/pages/novels/components/ChapterExecutionResultPanel.tsx
- client/src/pages/novels/components/ChapterManagementTab.tsx
- client/src/pages/novels/components/NovelAutoDirectorProgressPanel.tsx
- client/src/pages/novels/components/NovelEditView.tsx
- client/src/pages/novels/components/NovelEditView.types.ts
- client/src/pages/novels/components/NovelTaskDrawer.tsx
- client/src/pages/novels/components/OutlineTab.tsx
- client/src/pages/novels/components/VersionHistoryTab.tsx
- client/src/pages/novels/components/VolumePayoffOverviewCard.tsx
- client/src/pages/novels/components/chapterEditor/AIDiffPanel.tsx
- client/src/pages/novels/components/chapterEditor/ChapterEditorShell.tsx
- client/src/pages/novels/components/chapterEditor/ChapterTextEditor.tsx
- client/src/pages/novels/components/chapterEditor/chapterEditorUtils.ts
- client/src/pages/novels/components/chapterInsights/ChapterExecutionInsightsSidebar.tsx
- client/src/pages/novels/components/chapterInsights/ChapterExecutionOverviewPanel.tsx
- client/src/pages/novels/components/chapterInsights/TimelinePanel.tsx
- client/src/pages/novels/components/chapterInsights/chapterInsights.types.ts
- client/src/pages/novels/components/novelAutoDirectorProgressPanelQueryKeys.test.mjs
- client/src/pages/novels/hooks/useNovelEditChapterRuntime.ts
- client/src/pages/novels/novelEditPlanningTabs.ts
- client/src/pages/novels/novelWorkspaceNavigation.test.mjs
- client/src/pages/novels/novelWorkspaceNavigation.ts
- docs/wiki/workflows/auto-director-runtime.md
- docs/wiki/workflows/novel-snapshot-retention.md
- server/.env.example
- server/scripts/prune-snapshots.cjs
- server/src/modules/novel/production/http/novelProductionRoutes.ts
- server/src/services/drama/audio/TTSProviderPort.ts
- server/src/services/novel/application/NovelApplicationServices.ts
- server/src/services/novel/chapterEditor/NovelChapterEditorService.ts
- server/src/services/novel/director/projections/DirectorTaskSnapshotService.ts
- server/src/services/novel/novelCoreSnapshotService.ts
- server/tests/chapterEditorPreview.test.js
- server/tests/directorDashboardViewBuilder.test.js
- shared/types/novel.ts

</details>



The **Novel Edit Workspace** is the central command center for novel production within the AI Novel Writing Assistant. It transitions the creative process from abstract ideas to structured assets and eventually to generated chapters. It is implemented primarily in `NovelEdit.tsx`, which orchestrates a complex state machine involving manual authoring and AI-led automation (the "Takeover" mechanism).

## 1. Workspace Architecture

The workspace is designed as a multi-tab interface where each tab represents a specific layer of the novel's lifecycle. It uses a "Stage Readiness" model to guide the user through the production pipeline.

### Core Components and Layout
The workspace is structured around `NovelEditView.tsx` [client/src/pages/novels/components/NovelEditView.tsx:51-175](), which renders the following:
*   **Navigation Sidebar/Header**: Displays project progress and current step labels based on `directorDisplayState` [client/src/pages/novels/components/NovelEditView.tsx:134-145]().
*   **Command Bar**: Contains "Project Overview", "Knowledge Binding", and "Task Center" access [client/src/pages/novels/components/NovelEditView.tsx:181-200]().
*   **Tabbed Content**: Swaps between the primary production panels (Basic, Macro, Character, Outline, Structured, Chapter, Pipeline) [client/src/pages/novels/components/NovelEditView.tsx:154-175]().

### Workspace State Flow
The workspace synchronizes local UI state with the backend using a combination of React Query for persistence and custom hooks for domain logic.

```mermaid
graph TD
    subgraph "NovelEdit.tsx (Command Center)"
        Init["useNovelEditInitialization"]
        Workflow["useNovelEditWorkflow"]
        Takeover["Takeover Mechanism"]
    end

    subgraph "Functional Hooks"
        Macro["useNovelStoryMacro"]
        Vol["useNovelVolumePlanning"]
        Runtime["useNovelEditChapterRuntime"]
        World["useNovelWorldSlice"]
    end

    subgraph "UI Components"
        V_Basic["BasicInfoTab"]
        V_Macro["StoryMacroPlanTab"]
        V_Vol["OutlineTab (Volume Strategy)"]
        V_Struct["StructuredOutlineTab (Chapters)"]
        V_Run["ChapterManagementTab"]
    end

    Init --> |"Initial Data"| V_Basic
    Workflow --> |"Lock/Unlock UI"| Takeover
    Takeover --> |"Overlay"| UI_Lock["AITakeoverContainer"]
    
    Macro --> V_Macro
    Vol --> V_Vol
    Vol --> V_Struct
    Runtime --> V_Run
```
**Sources:** [client/src/pages/novels/NovelEdit.tsx:61-71](), [client/src/pages/novels/components/NovelEditView.tsx:154-175]()

---

## 2. Production Tabs (Command Center)

The workspace is divided into logical production phases. Each phase has a "Ready" state determined by the presence of specific assets.

| Tab | Key Code Entity | Purpose | Readiness Criteria |
| :--- | :--- | :--- | :--- |
| **Basic** | `BasicInfoTab` | Identity, genre, and world binding. | Title is non-empty [client/src/pages/novels/components/NovelEditView.types.ts:90-141](). |
| **Story Macro** | `StoryMacroPlanTab` | Conflict engine and story constraints. | Constraint engine is built [client/src/pages/novels/components/NovelEditView.types.ts:143-169](). |
| **Character** | `NovelCharacterPanel` | Cast management and relationship net. | Character list > 0 [client/src/pages/novels/components/ChapterManagementTab.tsx:170-175](). |
| **Outline** | `OutlineTab` | Volume strategy and skeleton. | Volume plans exist [client/src/pages/novels/components/NovelEditView.types.ts:171-193](). |
| **Structured** | `StructuredOutlineTab` | Beat sheets and chapter detail. | Chapter list generated [client/src/pages/novels/components/NovelEditView.tsx:163-163](). |
| **Chapter** | `ChapterManagementTab` | Scene cards and text generation. | Selected chapter exists [client/src/pages/novels/components/ChapterManagementTab.tsx:165-165](). |
| **Pipeline** | `PipelineTab` | Batch execution and quality repair. | Quality summary exists [client/src/pages/novels/components/NovelEditView.tsx:166-167](). |

**Sources:** [client/src/pages/novels/components/NovelEditView.tsx:154-175](), [client/src/pages/novels/novelEditPlanningTabs.ts:1-165]()

---

## 3. The Takeover Mechanism

The **Takeover Mechanism** handles the hand-off between the user and the AI Director. When the AI is running a background pipeline (e.g., generating a batch of chapters), the workspace enters a "Locked" state to prevent data corruption.

### Takeover States
Managed by `useNovelEditWorkflow`, the takeover state maps from the `DirectorDashboardMode` [client/src/pages/novels/NovelEdit.tsx:106-123]():
*   **`running`**: AI is actively writing or planning. UI is locked [client/src/pages/novels/NovelEdit.tsx:111-111]().
*   **`waiting`**: AI reached a checkpoint (e.g., `character_setup_required`) and needs user approval [client/src/pages/novels/NovelEdit.tsx:113-114]().
*   **`action_required`**: The system is in a recovery state [client/src/pages/novels/NovelEdit.tsx:115-116]().
*   **`failed`**: The background task crashed. User must retry or resume manually [client/src/pages/novels/NovelEdit.tsx:117-118]().

### Implementation
The `AITakeoverContainer` [client/src/pages/novels/components/NovelEditView.tsx:17-17]() wraps the workspace. It uses the `NovelEditTakeoverState` [client/src/pages/novels/components/NovelEditView.types.ts:74-74]() to determine if an overlay should block user input.

**Sources:** [client/src/pages/novels/NovelEdit.tsx:106-123](), [docs/wiki/workflows/auto-director-runtime.md:55-70]()

---

## 4. State Management Hooks

The workspace delegates specific logic to specialized hooks to maintain maintainability.

### `useNovelEditInitialization`
Responsible for the initial data fetch of the novel, genre trees, and world options. It populates the `NovelBasicFormState` [client/src/pages/novels/hooks/useNovelEditInitialization.ts]().

### `useNovelVolumePlanning`
Manages the hierarchical planning from Volumes to Chapter Lists.
*   **Volume Strategy**: Generates `VolumeStrategyPlan` [client/src/pages/novels/NovelEdit.tsx:17-17]().
*   **Readiness Tracking**: Checks if the user can proceed from Strategy → Skeleton → Beat Sheet → Chapter List [client/src/pages/novels/components/NovelEditView.types.ts:25-25]().
*   **Sync Logic**: Handles merging AI-generated chapter lists into the existing database chapters [client/src/pages/novels/NovelEdit.tsx:76-77]().

### `useNovelEditChapterRuntime`
Coordinates the generation of specific chapters. It interfaces with the `ChapterRuntimeCoordinator` on the backend to trigger the draft-review-repair loop for a single chapter [client/src/pages/novels/hooks/useNovelEditChapterRuntime.ts](). It manages real-time streaming content via SSE [client/src/pages/novels/components/ChapterExecutionResultPanel.tsx:75-84]().

---

## 5. Data Flow: Planning to Execution

This diagram illustrates how a user's intent in the UI triggers backend services and updates the workspace state.

```mermaid
sequenceDiagram
    participant UI as ChapterManagementTab
    participant Hook as useNovelEditChapterRuntime
    participant API as api/novel/production.ts
    participant Srv as ChapterRuntimeCoordinator (Backend)

    UI->>Hook: onGenerateChapter(chapterId)
    Hook->>API: generateChapterPlan(novelId, chapterId)
    API->>Srv: startPipelineJob()
    Srv-->>API: SSE Stream (run_status, content_patch)
    API-->>Hook: Update streamContent state
    Hook-->>UI: Re-render with MarkdownViewer
    UI->>Hook: onRunFullAudit()
    Hook->>API: auditNovelChapter()
    Note over Hook, API: Triggers AuditService & Repair Loop
```
**Sources:** [client/src/pages/novels/components/ChapterManagementTab.tsx:37-50](), [client/src/pages/novels/components/ChapterExecutionResultPanel.tsx:43-134]()

## 6. Planning Components Detail

### Chapter Execution Result Panel
The `ChapterExecutionResultPanel` [client/src/pages/novels/components/ChapterExecutionResultPanel.tsx:43-176]() serves as the primary writing workspace. It handles:
1.  **Live Writing**: Displays real-time AI output using `MarkdownViewer` [client/src/pages/novels/components/ChapterExecutionResultPanel.tsx:75-92]().
2.  **Auto-Scroll**: Keeps the viewport at the bottom during streaming [client/src/pages/novels/components/ChapterExecutionResultPanel.tsx:107-119]().
3.  **Audit Prompts**: Contextual buttons for "Go to Audit" or "Auto Repair" based on `chapterStatus` [client/src/pages/novels/components/ChapterExecutionResultPanel.tsx:99-105]().

### Stage Readiness Steps
The `NovelWorkspaceRail` [client/src/components/layout/NovelWorkspaceRail.tsx:122-200]() provides high-level navigation across the workflow stages:
1.  **Basic Info** (`basic`) [client/src/pages/novels/novelWorkspaceNavigation.ts:43-43]()
2.  **Story Macro** (`story_macro`)
3.  **Character Setup** (`character`)
4.  **Volume Strategy** (`outline`)
5.  **Structured Outline** (`structured`)
6.  **Chapter Execution** (`chapter`)

**Sources:** [client/src/components/layout/NovelWorkspaceRail.tsx:40-45](), [client/src/pages/novels/novelWorkspaceNavigation.ts:33-45]()

---

# Page: Workflow Task Management

# Workflow Task Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/index.css
- client/src/lib/internalNavigation.ts
- client/src/mobile/autoDirector/mobileContracts.test.mjs
- client/src/mobile/autoDirector/mobileSupportContracts.ts
- client/src/pages/autoDirectorFollowUps/AutoDirectorFollowUpCenterPage.tsx
- client/src/pages/autoDirectorFollowUps/components/AutoDirectorFollowUpDetail.tsx
- client/src/pages/autoDirectorFollowUps/components/AutoDirectorFollowUpList.tsx
- client/src/pages/autoDirectorFollowUps/components/AutoDirectorFollowUpOverview.tsx
- client/src/pages/tasks/TaskCenterPage.tsx
- client/tests/internalNavigation.test.js
- client/tests/mobilePageContracts.test.js
- client/tests/mobileSiteNavigation.test.js
- docs/architecture/testing.md
- server/scripts/run-tests.cjs
- server/src/agents/tools/shared.ts
- server/src/modules/export/novelExport.mappers.ts
- server/src/modules/export/novelExport.service.ts
- server/src/modules/novel/http/novelHttpServices.ts
- server/src/services/novel/NovelProductionService.ts
- server/src/services/novel/application/sharedNovelServices.ts
- server/src/services/novel/workflow/novelWorkflowAutoDirectorReconciliation.ts
- server/src/services/task/RecoveryTaskService.ts
- server/src/services/task/TaskCenterService.ts
- server/src/services/task/adapters/NovelWorkflowTaskAdapter.ts
- server/src/services/task/adapters/PipelineTaskAdapter.ts
- server/src/services/task/autoDirectorFollowUps/AutoDirectorFollowUpActionExecutor.ts
- server/src/services/task/autoDirectorFollowUps/AutoDirectorFollowUpNotificationService.ts
- server/src/services/task/autoDirectorFollowUps/AutoDirectorFollowUpService.ts
- server/src/services/task/autoDirectorFollowUps/autoDirectorAutoApprovalAudit.ts
- server/src/services/task/autoDirectorFollowUps/autoDirectorFollowUpProjection.ts
- server/src/services/task/autoDirectorFollowUps/autoDirectorFollowUpReasonResolver.ts
- server/src/services/task/autoDirectorFollowUps/autoDirectorSafeFix.ts
- server/src/services/task/novelWorkflowTaskSummary.ts
- server/tests/autoDirectorAutoApprovalAudit.test.js
- server/tests/autoDirectorFollowUpActionExecutor.test.js
- server/tests/autoDirectorFollowUpNotificationService.test.js
- server/tests/autoDirectorFollowUpReasonResolver.test.js
- server/tests/autoDirectorFollowUpRoutes.test.js
- server/tests/autoDirectorValidationContract.test.js
- server/tests/novelWorkflowAutoDirectorReconciliation.test.js
- server/tests/novelWorkflowRecoveryNormalization.test.js
- server/tests/novelWorkflowRuntime.test.js
- server/tests/novelWorkflowTaskAdapterModelBinding.test.js
- shared/types/autoDirectorFollowUp.ts
- shared/types/autoDirectorValidation.ts
- shared/types/task.ts

</details>



The Workflow Task Management system provides a unified infrastructure for tracking, monitoring, and recovering long-running AI processes. It centers around a state machine that manages the lifecycle of complex operations—such as the **AI Director**'s multi-phase novel generation—and exposes them through a standardized **Task Center** UI.

## The Unified Task System

The system uses an **Adapter Pattern** to normalize various asynchronous processes (novel generation, book analysis, RAG indexing, image generation) into a single `UnifiedTaskSummary` format.

### Task State Machine
All tasks follow a standardized status lifecycle defined in `TaskStatus`:
*   `queued`: Task is created and waiting for resources.
*   `running`: Active execution (includes progress updates and heartbeats).
*   `waiting_approval`: Execution is paused at a checkpoint requiring user intervention (e.g., Director candidate selection).
*   `succeeded`: Terminal state for successful completion.
*   `failed`: Terminal state for errors; supports automated recovery hints.
*   `cancelled`: Manually terminated by the user.

**Sources:** [shared/types/task.ts:1-20](), [server/src/services/task/adapters/NovelWorkflowTaskAdapter.ts:69-91]()

### Architecture: Task Center & Adapters
The `TaskCenterService` acts as a facade, delegating requests to specific adapters based on the `TaskKind`.

| Entity | Role |
| :--- | :--- |
| `TaskCenterService` | Central coordinator for listing, retrying, and archiving tasks across all domains. |
| `NovelWorkflowTaskAdapter` | Maps `NovelWorkflowTask` (Prisma) to `UnifiedTaskDetail`, handling Director-specific metadata. |
| `PipelineTaskAdapter` | Manages lower-level `GenerationJob` and `NovelCorePipeline` chapter generation tasks. |
| `TaskCenterPage` | Frontend dashboard for global task monitoring and filtering. |

**Sources:** [server/src/services/task/TaskCenterService.ts:42-58](), [server/src/services/task/adapters/PipelineTaskAdapter.ts:61-64](), [client/src/pages/tasks/TaskCenterPage.tsx:51-79]()

## NovelWorkflowTask Implementation

The `NovelWorkflowTask` is the primary entity for tracking the AI Director's progress. It persists the state of the novel's lifecycle across server restarts and manages the transition between phases like Story Macro and Auto Execution.

### Data Flow & Normalization
The `NovelWorkflowTaskAdapter` performs heavy lifting to convert database rows into UI-friendly steps and action labels.

#### Diagram: Task Entity Mapping (Code Space to UI Space)
```mermaid
graph TD
    subgraph "Code Entity Space (Prisma/Server)"
        DB_ROW["NovelWorkflowTask (DB Row)"]
        DB_ROW -->|lane| LANE["'auto_director' / 'manual_create'"]
        DB_ROW -->|checkpointType| CP["Checkpoint Enum"]
        DB_ROW -->|currentItemKey| ITEM["Current Action Key"]
        DB_ROW -->|seedPayloadJson| SEED["DirectorWorkflowSeedPayload"]
    end

    subgraph "Task Center Logic"
        ADAPTER["NovelWorkflowTaskAdapter.ts"]
        STEP_GEN["buildNovelWorkflowDetailSteps()"]
        EXPLAIN["buildWorkflowExplainability()"]
    end

    subgraph "Natural Language / UI Space"
        UI_STEPS["UnifiedTaskStep[]"]
        UI_LABEL["nextActionLabel"]
        UI_NOTICE["DirectorTaskNotice"]
    end

    DB_ROW --> ADAPTER
    ADAPTER --> STEP_GEN
    STEP_GEN --> UI_STEPS
    ADAPTER -->|buildNovelWorkflowNextActionLabel| UI_LABEL
    ADAPTER -->|parseTaskNotice| UI_NOTICE
    ADAPTER --> EXPLAIN
```
**Sources:** [server/src/services/task/adapters/NovelWorkflowTaskAdapter.ts:45-47](), [server/src/services/task/adapters/NovelWorkflowTaskAdapter.ts:75-108](), [server/src/services/task/novelWorkflowDetailSteps.ts:78-107]()

### Checkpoint & Stage Mapping
The system maps granular internal keys to high-level user stages.

| Internal Key (`currentItemKey`) | UI Stage Label |
| :--- | :--- |
| `candidate_seed_alignment` | "角色与设定确认" |
| `book_contract` | "故事宏观规划" |
| `chapter_detail_bundle` | "结构化大纲" |
| `chapter_execution` | "章节执行" |
| `quality_repair` | "质量修复" |

**Sources:** [server/src/services/novel/workflow/novelWorkflow.shared.ts:22-30](), [server/src/services/task/novelWorkflowDetailSteps.ts:8-30]()

## Healing & Recovery Heuristics

To maintain a robust experience, the system includes "healing" logic that automatically repairs task states that are technically "failed" or "stale" but logically recoverable.

### Automatic Director Healing
*   **Artifact Completion Healing:** `healHistoricalAutoDirectorRecoveryFailure` detects cases where a task failed during a server restart but the underlying novel artifacts are complete. It transitions the task from `failed` to `waiting_approval` [server/tests/novelWorkflowRecoveryNormalization.test.js:7-63]().
*   **Stale Heartbeat Recovery:** `RecoveryTaskService` marks tasks as `pendingManualRecovery` if they lack heartbeats, allowing users to resume them from the Task Center [server/src/services/task/RecoveryTaskService.ts:81-92]().
*   **Auto-Reconciliation:** `syncActiveAutoDirectorAutoExecutionTaskState` synchronizes the `NovelWorkflowTask` with the underlying `GenerationJob` status to ensure the high-level task reflects real-time pipeline progress [server/src/services/novel/workflow/novelWorkflowAutoDirectorReconciliation.ts:141-160]().

**Sources:** [server/src/services/novel/workflow/novelWorkflowRecoveryHeuristics.ts:1-12](), [server/src/services/novel/workflow/novelWorkflowAutoDirectorReconciliation.ts:166-185]()

## Auto Director Follow-ups & Validation

The system uses a "Follow-up" mechanism to notify users of tasks requiring attention, such as blocked runtime gates or required candidate selections.

### Follow-up Reason Resolver
The `resolveAutoDirectorFollowUpReason` function evaluates task state and validation results to prioritize actions:
1.  **Validation Required (P0):** Blocks execution until safety checks (e.g., potential content overwrite) are resolved [server/src/services/task/autoDirectorFollowUps/autoDirectorFollowUpReasonResolver.ts:92-133]().
2.  **Manual Recovery (P0):** Service-interrupted tasks [server/src/services/task/autoDirectorFollowUps/autoDirectorFollowUpReasonResolver.ts:148-165]().
3.  **Candidate Selection (P1):** Requires user to pick a story direction [server/src/services/task/autoDirectorFollowUps/autoDirectorFollowUpReasonResolver.ts:236-250]().

### Validation Contracts
Before an Auto Director action executes, `validateAutoDirectorTakeoverRequest` checks the "Book Contract" and prerequisite assets (Character Count, Volume Strategy). It can trigger a `nextAction` of `auto_backfill_structured_outline` if the outline is missing before chapter execution.

**Sources:** [server/tests/autoDirectorValidationContract.test.js:10-44](), [server/src/services/task/autoDirectorFollowUps/autoDirectorFollowUpReasonResolver.ts:18-30]()

## Frontend: Task Center & Monitoring

The `TaskCenterPage` provides a centralized command center for global monitoring.

### Monitoring & Polling
*   **Adaptive Polling:** The `TaskCenterPage` uses `refetchInterval` (4000ms) only when active tasks (`running`, `queued`) are detected in the list [client/src/pages/tasks/TaskCenterPage.tsx:75-79]().
*   **Task Projection:** For Director tasks, the `DirectorRuntimeProjectionCard` shows real-time progress of the underlying pipeline [client/src/pages/tasks/TaskCenterPage.tsx:11-12]().

#### Diagram: Task Monitoring & Interaction Flow
```mermaid
sequenceDiagram
    participant UI as TaskCenterPage.tsx
    participant API as tasks.ts (Express)
    participant Svc as TaskCenterService.ts
    participant Adapt as NovelWorkflowTaskAdapter.ts
    participant Recon as AutoDirectorReconciliation.ts

    UI->>API: GET /api/tasks?kind=novel_workflow
    API->>Svc: listTasks()
    Svc->>Adapt: list()
    Adapt->>Recon: syncActiveAutoDirectorAutoExecutionTaskState()
    Recon-->>Adapt: Updated Task State
    Adapt-->>UI: UnifiedTaskSummary[]
    
    Note over UI: User clicks 'Retry'
    UI->>API: POST /api/tasks/:kind/:id/retry
    API->>Svc: retryTask(id)
    Svc-->>UI: Success (Refetch triggered)
```
**Sources:** [client/src/pages/tasks/TaskCenterPage.tsx:163-170](), [server/src/services/task/TaskCenterService.ts:199-220](), [server/src/services/novel/workflow/novelWorkflowAutoDirectorReconciliation.ts:141-160]()

### Archiving Logic
Terminal tasks can be archived to reduce noise. The `NovelWorkflowTaskAdapter` and `PipelineTaskAdapter` both utilize `getArchivedTaskIds` to filter the result set during `list()` operations.

**Sources:** [server/src/services/task/adapters/NovelWorkflowTaskAdapter.ts:41-44](), [server/src/services/task/adapters/PipelineTaskAdapter.ts:129-130]()

---

# Page: Volume Planning & Story Structure

# Volume Planning & Story Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/pages/novels/hooks/useNovelVolumePlanning.ts
- server/src/prompting/prompts/novel/volume/chapterList.prompts.ts
- server/src/prompting/prompts/novel/volume/contextBlocks.ts
- server/src/prompting/prompts/novel/volume/shared.ts
- server/src/services/novel/novelCoreReviewService.ts
- server/src/services/novel/volume/NovelVolumeService.ts
- server/src/services/novel/volume/chapterTitleDiversity.ts
- server/src/services/novel/volume/volumeChapterListGeneration.ts
- server/src/services/novel/volume/volumeGenerationHelpers.ts
- server/src/services/novel/volume/volumeGenerationOrchestrator.ts
- server/src/services/novel/volume/volumeGenerationSchemas.ts
- server/src/services/novel/volume/volumeModels.ts
- server/tests/chapter-runtime-routes.test.js
- server/tests/novelDirectorChapterTitleRepair.test.js
- server/tests/novelReviewContext.test.js
- server/tests/p0bRealPrismaChain.test.js
- server/tests/volumeChapterListChunking.test.js
- server/tests/volumeChapterTitleDiversity.test.js
- server/tests/volumeGenerationSchemas.test.js

</details>



This section covers the hierarchical planning system that bridges the high-level novel idea with the execution of specific scenes. The system decomposes a novel into a nested structure: **Novel → Volume → Chapter → Scene**, ensuring that every generated paragraph serves a structural purpose defined in the planning phase.

## Hierarchical Planning Overview

The planning system operates across three primary layers of abstraction, managed by the `NovelDirectorService` and specialized planning orchestrators.

| Layer | Entity | Responsibility | Key Service/Component |
| :--- | :--- | :--- | :--- |
| **Macro** | Story Macro | Theme, core conflict, and high-level story beats. | `StoryMacroPlanService` |
| **Meso** | Volume Plan | Pacing, volume-level "promises", and escalation. | `NovelVolumeService` / `VolumeGenerationOrchestrator` |
| **Micro** | Structured Outline | Chapter-by-chapter summaries and task sheets. | `ChapterExecutionContractService` |

### Data Flow & Entity Mapping
The following diagram illustrates how natural language concepts are transformed into structured code entities during the planning lifecycle.

**Diagram: Planning Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Story Idea"]
        B["Volume Arcs"]
        C["Chapter Beats"]
    end

    subgraph "Code Entity Space"
        A --> D["StoryMacroState"]
        D --> E["VolumePlanDocument"]
        E --> F["VolumePlan (Array)"]
        F --> G["Chapter (Entity)"]
    end

    subgraph "Persistence (Prisma)"
        D --- H["Novel Model"]
        F --- I["VolumePlan Model"]
        G --- J["Chapter Model"]
    end

    style D stroke-dasharray: 5 5
    style E stroke-dasharray: 5 5
```
**Sources:** [server/src/services/novel/volume/volumeModels.ts:39-50](), [server/src/services/novel/volume/volumeModels.ts:149-196](), [server/src/services/novel/volume/volumeGenerationOrchestrator.ts:152-164]()

---

## 3.1 Volume Generation Orchestrator
The `VolumeGenerationOrchestrator` is responsible for the transition from a single story idea to a multi-volume structure. It uses a state-merging pattern to incrementally build the `VolumePlanDocument`.

- **Scope Management**: Operations are divided into specific `VolumeGenerationScope` types, including `strategy` (volume count and budget), `skeleton` (hooks and climaxes), `beat_sheet` (rhythmic pacing), and `chapter_list`. [server/src/services/novel/volume/volumeGenerationOrchestrator.ts:1-4](), [server/src/services/novel/volume/volumeGenerationHelpers.ts:104-112]()
- **Budget Allocation**: The `allocateChapterBudgets` and `deriveChapterBudget` functions distribute a total chapter budget across volumes based on their relative importance and existing content. [server/src/services/novel/volume/volumeGenerationOrchestrator.ts:174-181](), [server/src/services/novel/volume/volumeGenerationHelpers.ts:32-35]()
- **Readiness Checks**: Before generation, `assertScopeReadiness` ensures that prerequisite data (like a confirmed strategy) exists before attempting to generate chapter lists. [server/src/services/novel/volume/volumeGenerationOrchestrator.ts:34-46]()

For details, see [Volume Generation Orchestrator](#3.1).

---

## 3.2 Story Macro & Structured Outline
The `StoryMacroPlanService` handles the "Framing" of the book. It uses a constraint engine to ensure that as the story expands, it doesn't violate the core premises established at the start.

- **Decomposition**: The `StoryMacroPlanService` breaks high-level intent into structured plans, ensuring alignment with the `bookContract`. [server/src/services/novel/volume/NovelVolumeService.ts:89-91](), [server/tests/novelReviewContext.test.js:107-118]()
- **Volume Workspace**: The `VolumeWorkspace` acts as a draft area where users can edit volumes and chapters before syncing them to the main chapter list. [server/src/services/novel/volume/volumeModels.ts:39-50](), [server/src/services/novel/volume/NovelVolumeService.ts:151-165]()
- **Beat Sheet Synchronization**: The system synchronizes the `VolumeBeatSheet` with the final `Chapter` list, ensuring that every plot beat is assigned to a specific chapter via `resolveVolumeChapterBeatKey`. [server/src/services/novel/volume/volumeGenerationHelpers.ts:169-191]()

For details, see [Story Macro & Structured Outline](#3.2).

---

## 3.3 Chapter Runtime & Generation Pipeline
Once the planning is complete, the `ChapterRuntimeCoordinator` takes over. It manages the actual text production for each chapter.

- **Context Assembly**: The `GenerationContextAssembler` gathers relevant `VolumePlan` details, character states, and RAG knowledge to provide the LLM with a complete "writing environment". [server/src/services/novel/novelCoreReviewService.ts:22-26](), [server/tests/novelReviewContext.test.js:13-140]()
- **Execution Pipeline**: Chapters move through a state machine managed by `ChapterRuntimeCoordinator`, which handles the drafting and repair streams. [server/src/services/novel/novelCoreReviewService.ts:56-59](), [server/tests/chapter-runtime-routes.test.js:166-170]()

For details, see [Chapter Runtime & Generation Pipeline](#3.3).

---

## 3.4 Audit, Review & Repair
To maintain quality over long-form text, the `NovelCoreReviewService` and `AuditService` perform automated checks after a chapter is drafted.

- **Audit Types**: Includes `continuity`, `character`, `plot`, and `mode_fit` checks to ensure the chapter fits the overall story structure. [server/src/services/novel/novelCoreReviewService.ts:180-191]()
- **Quality Loop**: If the `QualityScore` (coherence, pacing, etc.) falls below a threshold, the system triggers a repair or a `replan` recommendation. [server/src/services/novel/novelCoreReviewService.ts:33-52](), [server/src/services/novel/novelCoreReviewService.ts:99-114]()

For details, see [Audit, Review & Repair](#3.4).

---

## Planning Workflow Integration

The following diagram shows how the `NovelDirectorService` coordinates these services during the "Auto Director" flow.

**Diagram: Director Pipeline Coordination**
```mermaid
 sequenceDiagram
    participant D as NovelDirectorService
    participant M as StoryMacroPlanService
    participant V as VolumeGenerationOrchestrator
    participant N as NovelVolumeService

    D->>M: getPlan(novelId)
    M-->>D: StoryMacroPlan
    
    D->>V: generateVolumePlanDocument(scope="strategy")
    V-->>D: VolumeStrategyPlan
    
    D->>V: generateVolumePlanDocument(scope="skeleton")
    V-->>D: VolumePlan[]
    
    D->>N: persistActiveVolumeWorkspace(novelId, document)
```
**Sources:** [server/src/services/novel/volume/volumeGenerationOrchestrator.ts:166-222](), [server/src/services/novel/volume/NovelVolumeService.ts:196-203](), [server/src/services/novel/novelCoreReviewService.ts:139-141]()

### Key Data Structures
- **VolumePlan**: Contains the `title`, `summary`, `mainPromise`, and `climax` for a specific volume. [server/src/services/novel/volume/volumeModels.ts:150-168]()
- **VolumePlanningReadiness**: A set of booleans (`canGenerateStrategy`, `canGenerateSkeleton`, etc.) that controls the UI state in the `OutlineTab`. [client/src/pages/novels/hooks/useNovelVolumePlanning.ts:114-117](), [server/src/services/novel/volume/volumeModels.ts:12-17]()

**Sources:**
- `server/src/services/novel/volume/volumeModels.ts`
- `server/src/services/novel/volume/volumeGenerationOrchestrator.ts`
- `server/src/services/novel/novelCoreReviewService.ts`
- `client/src/pages/novels/hooks/useNovelVolumePlanning.ts`
- `server/tests/novelReviewContext.test.js`

---

# Page: Volume Generation Orchestrator

# Volume Generation Orchestrator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/pages/novels/components/StructuredChapterListCard.tsx
- client/src/pages/novels/components/StructuredOutlineWorkspace.tsx
- client/src/pages/novels/hooks/useNovelVolumePlanning.ts
- server/src/prompting/prompts/payoff/payoffLedgerSync.prompts.ts
- server/src/services/novel/NovelReferenceService.ts
- server/src/services/novel/volume/NovelVolumeService.ts
- server/src/services/novel/volume/volumeChapterListGeneration.ts
- server/src/services/novel/volume/volumeGenerationHelpers.ts
- server/src/services/novel/volume/volumeGenerationOrchestrator.ts
- server/src/services/novel/volume/volumeGenerationSchemas.ts
- server/src/services/novel/volume/volumeModels.ts
- server/src/services/novel/volume/volumePlanUtils.ts
- server/src/services/payoff/PayoffLedgerSyncService.ts
- server/src/services/payoff/payoffLedgerShared.ts
- server/tests/payoffLedgerShared.test.js
- server/tests/volumeChapterListChunking.test.js
- server/tests/volumeGenerationSchemas.test.js
- server/tests/volumeWorkspace.test.js

</details>



The **Volume Generation Orchestrator** is the central logic engine responsible for transforming a high-level novel idea into a structured multi-volume plan. It manages the sequential generation of volume strategies, plot skeletons, beat sheets, and detailed chapter lists, ensuring that each level of the hierarchy maintains narrative consistency and adheres to structural constraints.

## Purpose and Scope

The orchestrator, primarily implemented in `generateVolumePlanDocument`, coordinates the transition from a single "Story Macro" into a concrete "Volume Plan". It handles:
*   **Hierarchical Decomposition**: Breaking the book into volumes, then volumes into beats, and beats into chapters.
*   **Budget Management**: Calculating and distributing chapter counts across volumes based on estimated totals.
*   **State Merging**: Incrementally updating a `VolumePlanDocument` as the user or AI refines specific scopes.
*   **Readiness Validation**: Ensuring that prerequisite data (e.g., a Strategy Plan) exists before attempting dependent generations.

Sources: [server/src/services/novel/volume/volumeGenerationOrchestrator.ts:1-28](), [server/src/services/novel/volume/volumeModels.ts:39-50]()

## Volume Generation Scope

The orchestration is driven by the `VolumeGenerationScope`, which defines the granularity of the current operation.

| Scope | Purpose | Prerequisite |
| :--- | :--- | :--- |
| `strategy` | Generates the high-level multi-volume strategy (reward ladders, escalation). | Story Macro / Book Spec |
| `skeleton` | Creates the initial volume titles and high-level summaries. | Strategy Plan |
| `beat_sheet` | Generates a specific volume's narrative beats and chapter spans. | Strategy Plan |
| `chapter_list` | Expands a beat sheet into a sequence of specific chapters. | Beat Sheet |
| `rebalance` | Analyzes boundaries between volumes to ensure smooth transitions. | Chapter List |
| `chapter_detail` | Fills in specific chapter fields (purpose, boundaries, task sheets). | Chapter List |

Sources: [server/src/services/novel/volume/volumeGenerationHelpers.ts:104-112](), [server/src/services/novel/volume/volumeModels.ts:8-9]()

## Data Flow & Entity Mapping

The following diagram illustrates how natural language requirements are processed through the orchestration functions into structured database entities.

### Orchestration Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Guidance / .guidance"]
        B["StoryMode / .storyModePromptBlock"]
    end

    subgraph "Code Entity Space (Orchestrator)"
        C["generateVolumePlanDocument"]
        D["runStructuredPrompt"]
        E["VolumeGenerationScope"]
        F["allocateChapterBudgets"]
        J["volumeGenerationSchemas"]
    end

    subgraph "Persistence (Prisma)"
        G[("VolumePlan")]
        H[("VolumePlanVersion")]
        I[("Chapter (Execution)")]
    end

    A --> C
    B --> C
    C --> E
    E -- "strategy/skeleton" --> D
    C --> F
    F -- "Budgeting" --> D
    D -- "Zod Parsing" --> J
    J --> G
    G --> H
    G -- "VolumeChapterSyncService" --> I
```
Sources: [server/src/services/novel/volume/volumeGenerationOrchestrator.ts:173-220](), [server/src/services/novel/volume/volumeModels.ts:76-99](), [server/src/services/novel/volume/volumeGenerationSchemas.ts:89-124]()

## Implementation Details

### 1. Budget Allocation
The system uses `deriveChapterBudget` and `allocateChapterBudgets` to prevent narrative "thinning." It ensures a minimum chapter count per volume and uses `buildVolumeCountGuidance` to calculate the `allowedVolumeCountRange` based on the total `estimatedChapterCount`.

Sources: [server/src/services/novel/volume/volumeGenerationOrchestrator.ts:174-181](), [server/src/services/novel/volume/volumeBeatSheetChapterBudget.ts:1-20]()

### 2. Readiness Checks
Before invoking the LLM, `assertScopeReadiness` validates the `VolumePlanDocument` state. For example, it prevents generating a `chapter_list` if the `beat_sheet` for the `targetVolumeId` is missing or empty.

Sources: [server/src/services/novel/volume/volumeGenerationHelpers.ts:114-140](), [server/src/services/novel/volume/volumeGenerationOrchestrator.ts:32-46]()

### 3. State Merging & Persistence
When a new scope is generated, the orchestrator merges the result into the existing document using specialized merge functions (`mergeStrategyPlan`, `mergeSkeleton`, `mergeBeatSheet`, etc.) to preserve unaffected data.

*   **Document Construction**: `buildVolumeWorkspaceDocument` is the factory for the `VolumePlanDocument` object.
*   **Transaction Guard**: `runVolumeWorkspaceTransaction` ensures that document updates and version snapshots are atomic.
*   **Partial Status**: `setVolumeChapterListPartialStatus` marks a volume if its chapter list is being incrementally updated (e.g., during chunked generation).

Sources: [server/src/services/novel/volume/volumeWorkspaceDocument.ts:48-52](), [server/src/services/novel/volume/volumeWorkspacePersistence.ts:58-59](), [server/src/services/novel/volume/volumeGenerationHelpers.ts:85-102]()

### 4. Structured Output Handling
The orchestrator utilizes `runStructuredPrompt` with schemas defined in `volumeGenerationSchemas.ts`. These schemas include normalization logic to handle common LLM naming variations (aliases) for fields like `beatKey` or `chapterSpanHint`.

```mermaid
sequenceDiagram
    participant O as volumeGenerationOrchestrator
    participant R as promptRunner
    participant S as volumeGenerationSchemas
    participant P as Prisma (DB)

    O->>R: runStructuredPrompt(scope, input)
    R->>S: createSchema(scope)
    S-->>R: Zod Schema (with .transform aliases)
    R->>R: invoke LLM & parse JSON
    R-->>O: Validated Object
    O->>O: mergeResultIntoDocument()
    O->>P: persistActiveVolumeWorkspace()
```
Sources: [server/src/services/novel/volume/volumeGenerationOrchestrator.ts:189-220](), [server/src/services/novel/volume/volumeGenerationSchemas.ts:138-176](), [server/src/services/novel/volume/volumeWorkspacePersistence.ts:57-57]()

## UI Integration

The frontend manages this process via the `useNovelVolumePlanning` hook. It tracks `readiness` locally to enable/disable AI buttons in the `StructuredOutlineWorkspace`.

*   **Action Triggers**: Functions like `onGenerateBeatSheet` and `onGenerateChapterList` trigger the orchestration on the server.
*   **Sync Preview**: `StructuredOutlineWorkspace` displays a `syncPreview` showing which chapters will be created, updated, or deleted before applying changes to the database.

Sources: [client/src/pages/novels/hooks/useNovelVolumePlanning.ts:114-117](), [client/src/pages/novels/components/StructuredOutlineWorkspace.tsx:60-103](), [client/src/pages/novels/components/StructuredChapterListCard.tsx:118-135]()

## Error Handling and Recovery

The orchestrator implements several recovery mechanisms:
1.  **Semantic Validation**: Checks if the LLM-generated chapter counts align with the beat sheet's `chapterSpanHint`.
2.  **Telemetry**: `withHighMemoryVolumeGenerationGuard` monitors memory usage during large-scale generations to prevent server crashes.
3.  **Intermediate Persistence**: `persistIntermediateDocuments` allows the system to save progress after each phase (e.g., saving the strategy before starting the skeleton).

Sources: [server/src/services/novel/volume/volumeGenerationTelemetry.ts:60-65](), [server/src/services/novel/volume/volumeModels.ts:96-98](), [server/src/services/novel/volume/volumeGenerationOrchestrator.ts:30-31]()

---

# Page: Story Macro & Structured Outline

# Story Macro & Structured Outline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/pages/novels/components/StructuredChapterListCard.tsx
- client/src/pages/novels/components/StructuredOutlineWorkspace.tsx
- docs/wiki/architecture/novel-application-services.md
- server/src/prompting/prompts/novel/coreGeneration.prompts.ts
- server/src/prompting/prompts/novel/volume/chapterList.prompts.ts
- server/src/prompting/prompts/novel/volume/contextBlocks.ts
- server/src/prompting/prompts/novel/volume/shared.ts
- server/src/prompting/prompts/payoff/payoffLedgerSync.prompts.ts
- server/src/services/novel/NovelReferenceService.ts
- server/src/services/novel/novelCoreGenerationService.ts
- server/src/services/novel/novelCoreReviewService.ts
- server/src/services/novel/structuredOutline.ts
- server/src/services/novel/volume/chapterTitleDiversity.ts
- server/src/services/payoff/PayoffLedgerSyncService.ts
- server/src/services/payoff/payoffLedgerShared.ts
- server/tests/chapter-runtime-routes.test.js
- server/tests/novelDirectorChapterTitleRepair.test.js
- server/tests/novelDirectorStructuredOutlinePersistence.test.js
- server/tests/novelGenerationService.test.js
- server/tests/novelReviewContext.test.js
- server/tests/novelServiceBoundary.test.js
- server/tests/p0bRealPrismaChain.test.js
- server/tests/payoffLedgerShared.test.js
- server/tests/volumeChapterTitleDiversity.test.js

</details>



The Story Macro and Structured Outline system represents the transition from a high-level book concept (the "Director's Candidate") into a concrete, executable blueprint. This system decomposes a story idea into thematic expansions and structural constraints, eventually producing a chapter-by-chapter roadmap that drives the automated writing pipeline.

## Story Macro Planning Service

The `StoryMacroPlanService` is the primary orchestrator for decomposing a novel's core idea into structured planning fields. It manages the lifecycle of a `StoryMacroPlan`, which includes thematic expansion, structural decomposition, and the enforcement of narrative constraints.

### Core Operations

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `decompose` | Initial breakdown of a story seed. | Calls `storyMacroDecompositionPrompt` to generate thematic expansions and structural blocks. |
| `regenerateField` | Refines a specific macro field. | Uses `storyMacroFieldRegenerationPrompt` while respecting `lockedFields` to maintain consistency. |
| `savePlan` | Persists the macro state. | Upserts to the `StoryMacroPlan` table, serializing JSON fields for expansion and decomposition. |

### The Constraint Engine
The system uses a **Constraint Engine** to ensure that subsequent generation phases (like Volume Planning) adhere to the established macro rules. It tracks `lockedFields` to prevent the AI from hallucinating changes to finalized story pillars during regeneration.

**Sources:** [server/src/services/novel/novelCoreGenerationService.ts:16-38](), [server/src/services/novel/novelCoreReviewService.ts:139-141]()

---

## Structured Outline & Volume Generation

Once the Story Macro is finalized, the system transitions into volume-level planning. The `NovelCoreGenerationService` handles the creation of a `StructuredOutline`, while the `VolumePlanningService` manages the hierarchical expansion into volumes and beats.

### Data Flow: Concept to JSON
The transition from natural language "prose" outlines to "code-ready" structured data involves a specialized repair loop.

1.  **Generation**: `createStructuredOutlineStream` invokes the LLM with `novelStructuredOutlinePrompt` [server/src/services/novel/novelCoreGenerationService.ts:142-190]().
2.  **Validation**: `parseStrictStructuredOutline` enforces schema requirements (chapter order, non-empty fields) [server/src/services/novel/novelCoreGenerationService.ts:197-200]().
3.  **Repair**: If validation fails, `repairStructuredOutlineOutput` is called with the error reason to force the LLM to output valid JSON [server/src/services/novel/novelCoreGenerationService.ts:201-207]().

### System Entity Mapping: Outline Space
This diagram bridges the gap between the user's "Story Flow" and the system's "Data Entities".

Title: "Structured Outline Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Story Development Flow (Prose)"] --> B["novel.outline (Text)"]
    end

    subgraph "Code Entity Space"
        B --> C["NovelCoreGenerationService.createStructuredOutlineStream()"]
        C --> D["parseStrictStructuredOutline()"]
        D --> E["StructuredOutlineChapter[] (Interface)"]
        
        E --> F["Prisma.Novel.structuredOutline (JSON String)"]
        E --> G["NovelCoreGenerationService.syncChaptersFromOutline()"]
        G --> H["Prisma.Chapter (Database Rows)"]
    end

    subgraph "Schema Constraints"
        E -.-> I["chapter: number"]
        E -.-> J["title: string"]
        E -.-> K["summary: string"]
        E -.-> L["key_events: string[]"]
        E -.-> M["roles: string[]"]
    end
```
**Sources:** [server/src/services/novel/novelCoreGenerationService.ts:142-210](), [server/src/services/novel/structuredOutline.ts:1-30](), [server/src/prompting/prompts/novel/coreGeneration.prompts.ts:14-22]()

---

## Structured Outline Workspace (Frontend)

The `StructuredOutlineWorkspace.tsx` provides the UI for managing the hierarchy of Volumes, Beat Sheets, and Chapters. It utilizes the `useStructuredOutlineWorkspaceStore` to manage local state, including selection and visibility filters [client/src/pages/novels/components/StructuredOutlineWorkspace.tsx:8-10]().

### Synchronization Logic
A critical feature of the workspace is the **Chapter List Synchronization**. When the structured outline changes, the system generates a "Sync Preview" to show the user which database records will be created, updated, or deleted [client/src/pages/novels/components/StructuredOutlineWorkspace.tsx:28-35]().

### Beat Sheet Alignment
The workspace visualizes the alignment between "Beats" (narrative milestones) and "Chapters" (structural units).
*   **Beat Span Matching**: `chapterMatchesBeat` checks if a chapter's order falls within a beat's specified range [client/src/pages/novels/components/StructuredOutlineWorkspace.tsx:160-162]().
*   **Filtering**: `visibleChapters` are filtered based on the `selectedBeatKey` to help authors focus on specific narrative segments [client/src/pages/novels/components/StructuredOutlineWorkspace.tsx:160-167]().

### Chapter Detail Refinement
The workspace allows for "Deep Refinement" of individual chapters. `StructuredChapterDetailCard` handles fields like `purpose`, `exclusiveEvent`, `conflictLevel`, and `sceneCards` [server/tests/novelDirectorStructuredOutlinePersistence.test.js:95-106]().

**Sources:** [client/src/pages/novels/components/StructuredOutlineWorkspace.tsx:60-175](), [client/src/pages/novels/components/StructuredChapterListCard.tsx:44-53](), [server/tests/novelDirectorStructuredOutlinePersistence.test.js:31-93]()

---

## Technical Data Flow: Macro to Chapter Execution

The following diagram illustrates how a high-level seed idea is decomposed and eventually transformed into discrete `Chapter` entities in the database, including the persistence of refined chapter details.

Title: "Story Macro to Chapter Pipeline"
```mermaid
sequenceDiagram
    participant User as "User (Frontend)"
    participant NCGS as "NovelCoreGenerationService"
    participant VP as "VolumePlanningService"
    participant DB as "Prisma (Postgres/SQLite)"

    User->>NCGS: "createStructuredOutlineStream()"
    NCGS->>NCGS: "parseStrictStructuredOutline()"
    NCGS->>DB: "Update Novel (structuredOutline JSON)"
    
    User->>VP: "generateVolumes(scope: 'chapter_detail')"
    VP->>VP: "applyCompleteChapterDetail()"
    VP->>DB: "Update Chapter (sceneCards, taskSheet, conflictLevel)"
    
    Note over User, DB: "Chapters are now ready for ChapterRuntimeCoordinator"
```
**Sources:** [server/src/services/novel/novelCoreGenerationService.ts:142-210](), [server/tests/novelDirectorStructuredOutlinePersistence.test.js:124-166](), [server/src/services/novel/novelCoreReviewService.ts:54-59]()

## Quality Gates and Diversity Rules

To ensure high-quality structural planning, the system enforces several constraints during the generation of chapter lists and titles:

*   **Chapter Title Diversity**: Rejects repetitive structures like "X of Y" (X的Y) or "A, B" (A，B) if they exceed a certain density. It also blocks first-person titles or titles that read like plot synopses [server/src/services/novel/volume/chapterTitleDiversity.ts:158-176]().
*   **Chapter Function Quality**: Detects "passive" chapter flows (e.g., consecutive chapters where the protagonist only "realizes" or "discovers" things without taking action) and enforces "payoff" or "hook" patterns at the end of narrative beats [server/src/prompting/prompts/novel/volume/chapterList.prompts.ts:77-228]().
*   **Prompt Budgeting**: Uses `NOVEL_PROMPT_BUDGETS` to manage the token context window for volume and chapter list generation [server/src/prompting/prompts/novel/volume/chapterList.prompts.ts:265-276]().

**Sources:** [server/tests/volumeChapterTitleDiversity.test.js:158-201](), [server/src/prompting/prompts/novel/volume/chapterList.prompts.ts:77-240]()

---

# Page: Chapter Runtime & Generation Pipeline

# Chapter Runtime & Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/api/novel.ts
- docs/wiki/prompts/novel-generation-quality-guards.md
- docs/wiki/workflows/chapter-production-chain.md
- server/src/prompting/core/contextBudget.ts
- server/src/prompting/prompts/novel/chapterArtifactDelta.prompts.ts
- server/src/prompting/prompts/novel/chapterLayeredContext.ts
- server/src/prompting/prompts/novel/chapterWriter.prompts.ts
- server/src/prompting/prompts/novel/characterDynamics.prompts.ts
- server/src/services/audit/AuditService.ts
- server/src/services/novel/NovelArtifactService.ts
- server/src/services/novel/NovelCoreService.ts
- server/src/services/novel/NovelGenerationService.ts
- server/src/services/novel/NovelPipelineService.ts
- server/src/services/novel/NovelReviewService.ts
- server/src/services/novel/NovelService.ts
- server/src/services/novel/application/NovelApplicationContracts.ts
- server/src/services/novel/chapterWritingGraph.ts
- server/src/services/novel/dynamics/CharacterDynamicsMutationService.ts
- server/src/services/novel/dynamics/characterDynamicsSchemas.ts
- server/src/services/novel/dynamics/characterDynamicsUtils.ts
- server/src/services/novel/novelCorePipelineService.ts
- server/src/services/novel/novelCoreShared.ts
- server/src/services/novel/pipelineJobState.ts
- server/src/services/novel/runtime/ChapterArtifactBackgroundSyncService.ts
- server/src/services/novel/runtime/ChapterArtifactDeltaService.ts
- server/src/services/novel/runtime/ChapterArtifactSyncService.ts
- server/src/services/novel/runtime/ChapterRuntimeCoordinator.ts
- server/src/services/novel/runtime/GenerationContextAssembler.ts
- server/src/services/novel/runtime/chapterRuntimePipeline.ts
- server/src/services/styleEngine/StyleDetectionService.ts
- server/src/services/styleEngine/StyleRewriteService.ts
- server/tests/chapterLayeredContext.test.js
- server/tests/chapterRuntimeCoordinator.test.js
- server/tests/chapterRuntimePipeline.test.js
- server/tests/novelDirectorAutoExecution.test.js
- server/tests/novelPipelineService.test.js
- server/tests/novelPipelineState.test.js
- server/tests/promptContextBrokerRuntime.test.js
- server/tests/prompting.test.js
- server/tests/structuredNormalization.test.js
- shared/types/chapterRuntime.ts

</details>



The Chapter Runtime system is the execution engine of the AI Novel Writing Assistant. It transforms structural plans (beats, scenes, and missions) into narrative prose through a multi-stage pipeline involving context assembly, drafting, automated review, and iterative repair. It follows a "Double Channel" architecture: a hot path for content generation and an asynchronous channel for artifact back-filling.

## 1. Chapter Runtime Architecture

The runtime is managed by the `ChapterRuntimeCoordinator`, which acts as the high-level controller for individual chapter generation. It orchestrates the flow between data retrieval, LLM streaming, and post-generation processing.

### Double Channel Strategy
To minimize user wait times, the system separates content generation from heavy asset synchronization:
- **Hot Path**: Drafting -> Acceptance Gate -> Optional Local Repair. [docs/wiki/workflows/chapter-production-chain.md:11-18]()
- **Artifact Delta Channel**: Asynchronous extraction of summaries, facts, state deltas, and character dynamics once the text is stable. [docs/wiki/workflows/chapter-production-chain.md:20-22]()

### Component Interaction

**Diagram: Chapter Runtime Flow**
```mermaid
graph TD
    subgraph "Request Layer"
        "novelRouter" -- "generate" --> "ChapterRuntimeCoordinator[ChapterRuntimeCoordinator]"
    end

    subgraph "Context Space"
        "ChapterRuntimeCoordinator" -- "assemble" --> "Assembler[GenerationContextAssembler]"
        "Assembler" -- "query" --> "DB[(Prisma DB)]"
        "Assembler" -- "retrieve" --> "RAG[RagService]"
    end

    subgraph "Execution Space"
        "ChapterRuntimeCoordinator" -- "stream" --> "Graph[ChapterWritingGraph]"
        "Graph" -- "invoke" --> "LLM[LLM Factory]"
        "LLM" -- "callback" --> "Sync[ChapterArtifactSyncService]"
    end

    subgraph "Quality Gate"
        "Sync" -- "assess" --> "Gate[ChapterQualityGateService]"
        "Gate" -- "score < threshold" --> "Repair[ChapterRepairStreamRuntime]"
        "Repair" -- "patch" --> "Sync"
    end

    "Gate" -- "pass" --> "Finalize[ChapterContentFinalizationService]"
```
Sources: [server/src/services/novel/runtime/ChapterRuntimeCoordinator.ts:54-103](), [docs/wiki/workflows/chapter-production-chain.md:11-20](), [server/src/services/novel/runtime/ChapterContentFinalizationService.ts:1-20]()

## 2. GenerationContextAssembler

The `GenerationContextAssembler` gathers "Natural Language Space" assets and packages them into a `GenerationContextPackage`. It enforces a "Layered Context" strategy to manage LLM token budgets. [server/src/services/novel/runtime/GenerationContextAssembler.ts:1-20]()

### Context Composition
The assembler pulls data into several key blocks:
- **Chapter Mission**: Objectives and `mustAdvance` beats. [server/src/prompting/prompts/novel/chapterLayeredContext.ts:162-185]()
- **Obligation Contract**: Hard constraints like `mustHitNow`, `requiredPayoffTouches`, and `forbiddenCrossings`. [docs/wiki/workflows/chapter-production-chain.md:70-71]()
- **Character Hard Facts**: Identity, faction, and power level constraints to prevent AI "hallucinations" regarding character status. [docs/wiki/workflows/chapter-production-chain.md:55-58]()
- **Timeline Context**: Anchors from previous chapters and open "hooks" that must be addressed. [docs/wiki/workflows/chapter-production-chain.md:47-53]()

Sources: [server/src/services/novel/runtime/GenerationContextAssembler.ts:144-220](), [server/src/prompting/prompts/novel/chapterLayeredContext.ts:58-66]()

## 3. The Generation Pipeline (chapterRuntimePipeline)

The `runPipelineChapterWithRuntime` function defines the lifecycle of a chapter's creation, supporting automated retries and quality scoring. [server/src/services/novel/runtime/chapterRuntimePipeline.ts:147-160]()

### Pipeline Lifecycle
1. **Drafting**: The `chapterWriterPrompt` (v5) generates prose. It includes "Anti-AI" rules and specific narrative POV controls. [server/src/prompting/prompts/novel/chapterWriter.prompts.ts:17-30]()
2. **Review**: Automated audit of continuity, character logic, and plot pacing. [server/src/services/novel/runtime/chapterRuntimePipeline.ts:220-235]()
3. **Acceptance Gate**: Uses a structured schema to determine if the chapter is `patchable` or needs a `heavy_repair`. [docs/wiki/workflows/chapter-production-chain.md:76-79]()
4. **Repair**: Employs a "Patch-First" strategy. If a `targetExcerpt` can be uniquely identified, the system performs a local replacement instead of a full rewrite. [docs/wiki/workflows/chapter-production-chain.md:81-83]()

Sources: [server/src/services/novel/runtime/chapterRuntimePipeline.ts:183-250](), [docs/wiki/workflows/chapter-production-chain.md:24-30]()

## 4. Automated Pipeline (NovelCorePipelineService)

The `NovelCorePipelineService` manages bulk generation jobs (`GenerationJob`), providing persistence, recovery, and concurrency control. [server/src/services/novel/novelCorePipelineService.ts:64-74]()

### Execution Control
- **Deduplication**: Prevents multiple active pipelines for the same novel/chapter range. [server/src/services/novel/novelCorePipelineService.ts:114-125]()
- **Heartbeat**: Maintains a `heartbeatAt` timestamp to allow the system to detect and recover crashed workers. [server/src/services/novel/novelCorePipelineService.ts:26-30]()
- **Stage Progression**: Transitions through `generating_chapters`, `reviewing`, and `repairing`. [server/src/services/novel/runtime/chapterRuntimePipeline.ts:13-17]()

**Diagram: Pipeline Task State Machine**
```mermaid
stateDiagram-v2
    [*] --> "queued[GenerationJob.status=queued]"
    "queued[GenerationJob.status=queued]" --> "running[GenerationJob.status=running]" : NovelCorePipelineService.runPipelineJob
    
    state "running[GenerationJob.status=running]" {
        [*] --> "generating[Stage: generating_chapters]"
        "generating[Stage: generating_chapters]" --> "reviewing[Stage: reviewing]"
        "reviewing[Stage: reviewing]" --> "repairing[Stage: repairing]" : Score < 75
        "repairing[Stage: repairing]" --> "reviewing[Stage: reviewing]"
        "reviewing[Stage: reviewing]" --> "finalizing" : Score >= 75
    }
    
    "running[GenerationJob.status=running]" --> "completed[GenerationJob.status=completed]" : All Chapters Done
    "running[GenerationJob.status=running]" --> "failed[GenerationJob.status=failed]" : Max Retries Exceeded
    "running[GenerationJob.status=running]" --> "cancelled[GenerationJob.status=cancelled]" : User Interrupt
```
Sources: [server/src/services/novel/novelCorePipelineService.ts:96-112](), [server/src/services/novel/runtime/chapterRuntimePipeline.ts:153-180](), [server/src/services/novel/pipelineJobState.ts:20-25]()

## 5. Quality Guards & Artifact Sync

The system uses specific "Guards" to prevent common LLM narrative failures. [docs/wiki/prompts/novel-generation-quality-guards.md:1-12]()

### Narrative Guards
- **Completed Milestones**: Prevents the AI from re-pursuing goals already achieved in previous chapters. [docs/wiki/prompts/novel-generation-quality-guards.md:26-32]()
- **Scene Pattern Blacklist**: Prevents repetitive scene setups (e.g., "starting every chapter in a tavern"). [docs/wiki/prompts/novel-generation-quality-guards.md:36-40]()
- **Volume Milestone Guards**: Prevents high-impact events from occurring too early in a volume's pacing. [docs/wiki/prompts/novel-generation-quality-guards.md:46-52]()

### Artifact Delta Sync
After text is finalized, `ChapterArtifactDeltaService` extracts structured data:
- **Summary & Concrete Facts**: High-level narrative updates.
- **Character Knowledge States**: Tracks what specific characters know vs. what they are still ignorant of (information boundaries). [docs/wiki/prompts/novel-generation-quality-guards.md:66-68]()
- **State Deltas**: Updates to the world state, resources, and relationship dynamics.

Sources: [docs/wiki/workflows/chapter-production-chain.md:39-41](), [server/src/prompting/prompts/novel/chapterArtifactDelta.prompts.ts:55-57](), [docs/wiki/prompts/novel-generation-quality-guards.md:58-64]()

## 6. Code Entity Map

| Code Entity | File Path | Role |
| :--- | :--- | :--- |
| `ChapterRuntimeCoordinator` | `server/src/services/novel/runtime/ChapterRuntimeCoordinator.ts` | Orchestrates the generation and repair streams. |
| `NovelCorePipelineService` | `server/src/services/novel/novelCorePipelineService.ts` | Background job runner for multi-chapter generation. |
| `GenerationContextAssembler` | `server/src/services/novel/runtime/GenerationContextAssembler.ts` | Compiles layered context blocks for prompts. |
| `ChapterArtifactDeltaService` | `server/src/services/novel/runtime/ChapterArtifactDeltaService.ts` | Extracts story assets from generated text. |
| `ChapterQualityGateService` | `server/src/services/novel/runtime/ChapterQualityGateService.ts` | Evaluates chapter acceptance and repairability. |

Sources: [server/src/services/novel/runtime/ChapterRuntimeCoordinator.ts:54-60](), [server/src/services/novel/novelCorePipelineService.ts:64-67](), [server/src/services/novel/runtime/GenerationContextAssembler.ts:65-75]()

---

# Page: Audit, Review & Repair

# Audit, Review & Repair

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/api/novelChapterSummary.ts
- client/src/pages/novels/chapterExecution.utils.ts
- client/src/pages/novels/hooks/useChapterExecutionActions.ts
- docs/plans/chapter-aftermath-consolidation-followup-plan.md
- docs/wiki/workflows/novel-fact-ledger.md
- docs/wiki/workflows/timeline-constraint-layer.md
- server/src/events/handlers/registerNovelEventHandlers.ts
- server/src/events/sideEffects/NovelSideEffectJobHandlers.ts
- server/src/events/sideEffects/NovelSideEffectJobTypes.ts
- server/src/events/types.ts
- server/src/modules/timeline/timeline-checker.service.ts
- server/src/modules/timeline/timeline-context.service.ts
- server/src/modules/timeline/timeline-extractor.service.ts
- server/src/modules/timeline/timeline-prompt-adapter.ts
- server/src/modules/timeline/timeline.repository.ts
- server/src/modules/timeline/timeline.service.ts
- server/src/prompting/prompts/audit/audit.prompts.ts
- server/src/prompting/prompts/novel/chapterAcceptance.prompts.ts
- server/src/prompting/prompts/novel/chapterPatchRepair.prompts.ts
- server/src/prompting/prompts/novel/review.prompts.ts
- server/src/prompting/prompts/novel/volume/chapterList.prompts.ts
- server/src/prompting/prompts/novel/volume/contextBlocks.ts
- server/src/prompting/prompts/novel/volume/shared.ts
- server/src/services/novel/NovelChapterSummaryService.ts
- server/src/services/novel/chapterPatchRepairService.ts
- server/src/services/novel/chapterSummarySchemas.ts
- server/src/services/novel/fact/factLedgerFilter.ts
- server/src/services/novel/novelCoreReviewService.ts
- server/src/services/novel/quality/ChapterQualityLoopService.ts
- server/src/services/novel/runtime/ChapterAcceptanceAssessmentService.ts
- server/src/services/novel/runtime/ChapterContentFinalizationService.ts
- server/src/services/novel/runtime/ChapterPipelineRuntimeAdapter.ts
- server/src/services/novel/runtime/ChapterQualityGateService.ts
- server/src/services/novel/runtime/ChapterStreamGenerationOrchestrator.ts
- server/src/services/novel/runtime/repair/ChapterRepairStreamRuntime.ts
- server/src/services/novel/volume/chapterTitleDiversity.ts
- server/tests/chapter-runtime-routes.test.js
- server/tests/chapterPatchRepair.test.js
- server/tests/chapterQualityLoop.test.js
- server/tests/eventSideEffects.test.js
- server/tests/factLedgerFilter.test.js
- server/tests/novelDirectorChapterTitleRepair.test.js
- server/tests/novelReviewContext.test.js
- server/tests/p0bRealPrismaChain.test.js
- server/tests/volumeChapterTitleDiversity.test.js
- shared/types/chapterPatchRepair.ts
- shared/types/chapterQualityLoop.ts

</details>



The **Audit, Review & Repair** system is a critical quality-control layer within the AI Novel Writing Assistant. It transitions generated text from a "draft" state to a "reviewed" or "repaired" state by performing multi-dimensional analysis against story constraints, character consistency, and narrative pacing.

## 1. AuditService

The `AuditService` is responsible for the objective analysis of chapter content. It breaks down the evaluation into specific `AuditType` categories to ensure comprehensive coverage of novel quality.

### Audit Types
*   **`continuity`**: Checks for factual consistency, timeline errors, and environmental persistence [server/src/services/audit/AuditService.ts:49-49]().
*   **`character`**: Validates character motivations, dialogue consistency, and personality adherence [server/src/services/audit/AuditService.ts:50-50]().
*   **`plot`**: Evaluates narrative progression, conflict intensity, and structural integrity [server/src/services/audit/AuditService.ts:51-51]().
*   **`mode_fit`**: Ensures the text aligns with the selected `StoryMode` (e.g., "Cthulhu", "Suspense") and its specific tropes [server/src/services/audit/AuditService.ts:52-52]().

### Implementation Details
The service uses `runStructuredPrompt` with the `auditChapterPrompt` to generate an `AuditReport` [server/src/services/audit/AuditService.ts:102-102](). It integrates with `RagServices` to retrieve "consistency facts" and "novel bible" entries to provide a factual baseline for the LLM [server/src/services/audit/AuditService.ts:191-198]().

**Sources:** [server/src/services/audit/AuditService.ts:45-138](), [server/src/prompting/prompts/audit/audit.prompts.ts:169-233]()

---

## 2. NovelCoreReviewService

The `NovelCoreReviewService` acts as the orchestrator for the quality lifecycle. It manages the flow from raw content to a scored `QualityReport` and coordinates the subsequent repair streams.

### Key Functions
*   **`reviewChapter`**: Triggers a full audit, updates the chapter's `chapterStatus` based on whether it passes quality gates, and persists a `QualityReport` [server/src/services/novel/novelCoreReviewService.ts:61-84]().
*   **`createRepairStream`**: Initiates an LLM stream to rewrite sections of the chapter based on identified issues via the `ChapterRuntimeCoordinator` [server/src/services/novel/novelCoreReviewService.ts:119-121]().
*   **`replanNovel`**: If an audit failure is severe, this service triggers the `plannerService` to adjust the future chapter plans [server/src/services/novel/novelCoreReviewService.ts:155-178]().

### Quality Gate Integration
The service uses `ChapterQualityLoopService` to record assessments. If a chapter fails significantly, it is marked as `needs_repair` [server/src/services/novel/quality/ChapterQualityLoopService.ts:114-121]().

**Sources:** [server/src/services/novel/novelCoreReviewService.ts:54-121](), [server/src/services/novel/quality/ChapterQualityLoopService.ts:125-161]()

---

## 3. The Repair Loop & Auto-Repair

The system implements an automated loop to resolve `ReviewIssue` objects. This process bridges the gap between high-level user intent and the underlying code entities.

### Logic Flow: Audit & Repair Pipeline
Title: Chapter Quality Lifecycle
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        A["User requests 'Run Full Audit'"]
        B["System identifies 'Character OOC' issue"]
        C["User clicks 'Auto Repair'"]
    end

    subgraph "Code Entity Space (Server/Services)"
        A --> D["AuditService.auditChapter()"]
        D --> E["auditChapterPrompt (LLM)"]
        E --> F["AuditReport & AuditIssue (DB)"]
        F --> B
        B --> G["NovelCoreReviewService.createRepairStream()"]
        G --> H["ChapterRuntimeCoordinator.createRepairStream()"]
        H --> I["chapterRepairPrompt (LLM)"]
        I --> J["Prisma.chapter.update(status: 'pending_review')"]
        J --> C
    end

    F -- "If replanRecommended" --> K["PlannerService.replan()"]
```
**Sources:** [server/src/services/novel/novelCoreReviewService.ts:119-121](), [server/src/services/novel/runtime/ChapterRuntimeCoordinator.ts:56-59](), [server/src/prompting/prompts/novel/review.prompts.ts:171-225]()

---

## 4. Finalization & Fact Ledger

When a chapter passes the quality gate, it is finalized. A key part of this is the **Novel Fact Ledger**, which prevents the LLM from hallucinating or repeating already-completed events in future chapters.

### Fact Ledger Principles
*   **`completed`**: Process-oriented goals finished (e.g., "Obtained the contract") [docs/wiki/workflows/novel-fact-ledger.md:38-38]().
*   **`revealed`**: Information/secrets exposed to characters [docs/wiki/workflows/novel-fact-ledger.md:39-39]().
*   **`state_changed`**: Irreversible changes like character death [docs/wiki/workflows/novel-fact-ledger.md:40-40]().

### Finalization Data Flow
Title: Chapter Finalization & Fact Sync
```mermaid
graph LR
    subgraph "Finalization Logic"
        CFS["ChapterContentFinalizationService"]
        QGS["ChapterQualityGateService"]
        NFS["NovelFactService"]
    end

    subgraph "Data Persistence"
        DB_CH["Prisma.chapter"]
        DB_FACT["Prisma.NovelFactEntry"]
    end

    CFS -- "1. runAcceptanceGateOnly" --> QGS
    QGS -- "2. Check Obligations" --> CFS
    CFS -- "3. If Pass: writeAcceptedFacts" --> NFS
    NFS -- "4. Store Facts" --> DB_FACT
    CFS -- "5. markChapterStatus('pending_review')" --> DB_CH
```
**Sources:** [server/src/services/novel/runtime/ChapterContentFinalizationService.ts:60-124](), [docs/wiki/workflows/novel-fact-ledger.md:43-65]()

---

## 5. Repair Modes & Prompting

The system utilizes specialized prompts for different repair intensities.

| Mode | Prompt Asset | Purpose |
| :--- | :--- | :--- |
| **Light Repair** | `auditChapterLightPrompt` | Quick check to see if a chapter can proceed or needs a full audit [server/src/prompting/prompts/audit/audit.prompts.ts:75-167](). |
| **Full Repair** | `chapterRepairPrompt` | Performs "minimal necessary repair" to fix identified issues without a full rewrite [server/src/prompting/prompts/novel/review.prompts.ts:171-213](). |
| **Acceptance** | `chapterAcceptancePrompt` | Detailed validation of `mustHitNow` obligations and structural constraints [server/src/prompting/prompts/novel/chapterAcceptance.prompts.ts:200-205](). |

### Prompt Budgets
Audits and repairs are resource-intensive. The system uses specific token budgets defined in `NOVEL_PROMPT_BUDGETS`:
*   `chapterReview`: 2600 tokens [server/src/prompting/prompts/novel/promptBudgetProfiles.ts:18-18]().
*   `chapterRepair`: 1600 tokens [server/src/prompting/prompts/novel/promptBudgetProfiles.ts:19-19]().

**Sources:** [server/src/prompting/prompts/novel/promptBudgetProfiles.ts:1-21](), [server/src/prompting/prompts/audit/audit.prompts.ts:75-175]()

---

# Page: LLM Layer & Prompt System

# LLM Layer & Prompt System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- server/src/llm/capabilities.ts
- server/src/llm/connectivity.ts
- server/src/llm/factory.ts
- server/src/llm/modelRouter.ts
- server/src/llm/providers.ts
- server/src/llm/structuredInvoke.ts
- server/src/llm/structuredOutput.ts
- server/src/llm/usageTracking.ts
- server/src/prompting/prompts/bookAnalysis/bookAnalysis.prompts.ts
- server/src/prompting/prompts/novel/directorPlanning.prompts.ts
- server/src/routes/chat.ts
- server/src/routes/llm.ts
- server/src/services/bookAnalysis/bookAnalysis.sectionWriter.ts
- server/src/services/bookAnalysis/bookAnalysisSchemas.ts
- server/tests/bookAnalysis.test.js
- server/tests/bookFraming.test.js
- server/tests/directorLlmUsageTracking.test.js
- server/tests/llmProviders.test.js
- server/tests/modelRouter.test.js
- server/tests/novelDirectorSchemas.test.js
- server/tests/structuredInvoke.test.js
- shared/types/llm.ts

</details>



The LLM Layer is the central interface for all generative capabilities within the AI Novel Writing Assistant. It abstracts provider-specific SDKs into a unified interface, implements a robust prompt registry for versioned AI assets, and provides a sophisticated model routing system that selects the best model for specific tasks (e.g., "writer" vs "planner").

## Core Architecture

The system is designed around a factory pattern that resolves configuration from multiple sources: environment variables, database settings, and task-specific overrides.

### LLM Interface & Data Flow
The following diagram illustrates how a request from a service is transformed into a concrete LLM call, incorporating structured output profiles and task-specific routing.

**LLM Resolution Flow**
```mermaid
graph TD
    subgraph "Service Layer"
        Service["StructuredInvoke: runStructuredPrompt"]
    end

    subgraph "LLM Layer (server/src/llm)"
        Factory["factory.ts: getLLM"]
        Router["modelRouter.ts: resolveModel"]
        Profile["structuredOutput.ts: resolveStructuredOutputProfile"]
        Caps["capabilities.ts: getJsonCapability"]
    end

    subgraph "External Providers"
        LangChain["ChatOpenAI (LangChain)"]
        Anthropic["createAnthropicLLM"]
    end

    Service -- "TaskType + Schema" --> Factory
    Factory -- "Lookup Task Defaults" --> Router
    Factory -- "Determine Strategy" --> Profile
    Router -- "Base Config" --> Caps
    Factory -- "Instantiate" --> LangChain
    Factory -- "Instantiate" --> Anthropic
```
Sources: [server/src/llm/factory.ts:197-240](), [server/src/llm/modelRouter.ts:61-146](), [server/src/llm/structuredInvoke.ts:120-162]()

## Subsystem Overviews

### 4.1 LLM Factory & Model Routing
The `getLLM` factory (and its underlying `resolveLLMClientOptions`) is the primary entry point for obtaining a configured model instance [server/src/llm/factory.ts:197](). 

*   **Task Routing**: The `ModelRouteConfig` allows users to map tasks like `planner`, `writer`, or `critical_review` to specific models and temperatures [server/src/llm/modelRouter.ts:30-42](). It handles aliases like `outline_planning` mapping to the `planner` route [server/src/llm/modelRouter.ts:21-28]().
*   **Capability Negotiation**: The system detects if a model supports `json_schema` or `json_object` formats [server/src/llm/capabilities.ts:86-103](). It also handles strict parameter requirements, such as Kimi K2 models requiring a fixed `temperature: 1` [server/src/llm/capabilities.ts:35-45]().
*   **Usage Tracking**: All calls are wrapped with `attachLLMUsageTracking` to record token consumption and associate it with specific `workflowTaskId` or `novelId` via `AsyncLocalStorage` [server/src/llm/usageTracking.ts:180-201]().

For details, see [LLM Factory & Model Routing](#4.1).

### 4.2 Prompt Registry & Structured Output
The application utilizes a `PromptAsset` registry pattern to manage prompts as typed code entities [server/src/prompting/prompts/novel/directorPlanning.prompts.ts:97-102]().

*   **Structured Invoke**: The `structuredInvoke.ts` module provides `invokeStructuredLlmDetailed`, which manages a sequence of strategies (e.g., trying `json_schema` first, then falling back to `prompt_json`) to ensure valid data is returned [server/src/llm/structuredInvoke.ts:88-101]().
*   **JSON Repair**: If an LLM returns truncated or malformed JSON, `parseStructuredLlmRawContentDetailed` attempts automated recovery, including stripping markdown fences and fixing truncated strings [server/src/llm/structuredInvokeParser.ts:150-180]().

**Prompt Asset Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space"
        Asset["directorPlanning.prompts.ts: directorCandidatePrompt"]
        Schema["novelDirectorSchemas.ts: directorCandidateResponseSchema"]
        Parser["structuredInvokeParser.ts: parseStructuredLlmRawContentDetailed"]
    end

    subgraph "Natural Language Space"
        SystemMsg["'You are a book-level planning director...'"]
        OutputRules["'Output strictly valid JSON according to schema...'"]
    end

    Asset -- "render()" --> SystemMsg
    Asset -- "Zod Schema" --> Schema
    Schema -- "Validation" --> Parser
    Parser -- "Extracts" --> OutputRules
```
Sources: [server/src/prompting/prompts/novel/directorPlanning.prompts.ts:114-156](), [server/src/llm/structuredInvokeParser.ts:100-130](), [server/src/services/novel/director/runtime/novelDirectorSchemas.ts:4-7]()

For details, see [Prompt Registry & Structured Output](#4.2).

### 4.3 Provider Settings & Balance Monitoring
The system supports a wide array of providers including DeepSeek, Kimi, SiliconFlow, and custom OpenAI-compatible endpoints [server/src/llm/providers.ts:4-10]().

*   **Secret Management**: API keys and base URLs are managed via `secretStore` and cached in `providerSecrets` within the factory [server/src/llm/factory.ts:153-166]().
*   **Connectivity & Test**: `llmConnectivityService` allows probing both "plain" text and "structured" JSON capabilities for any configured provider [server/src/routes/llm.ts:190-208]().
*   **Fallback Logic**: A dedicated `structured-fallback` setting allows the system to switch to a reliable model (like GPT-4o) if the primary model fails structured output validation [server/src/routes/llm.ts:122-133]().

For details, see [Provider Settings & Balance Monitoring](#4.3).

## Supported Providers & Capability Matrix

| Provider | Default Model | JSON Object | JSON Schema | Reasoning Toggle |
| :--- | :--- | :--- | :--- | :--- |
| **DeepSeek** | `deepseek-chat` | Yes | No | Yes |
| **Kimi** | `moonshot-v1-32k` | Yes (Stable) | No | No |
| **Gemini** | `gemini-1.5-pro` | Yes | Yes | No |
| **GLM** | `glm-4` | Yes | No | No |
| **Anthropic** | `claude-3-5-sonnet` | No | No | No |

Sources: [server/src/llm/capabilities.ts:104-163](), [server/src/llm/structuredOutput.ts:165-194]()

## Task Type Routing

The `TaskType` determines the default temperature and formatting constraints:

| Task Type | Default Temp | Default Provider | Purpose |
| :--- | :--- | :--- | :--- |
| `planner` | 0.3 | DeepSeek | High-level story structure and logic. |
| `writer` | 0.8 | DeepSeek | Creative prose generation and dialogue. |
| `review` | 0.2 | DeepSeek | Quality auditing and consistency checks. |
| `repair` | 0.4 | DeepSeek | Fixing malformed JSON or narrative errors. |
| `critical_review`| 0.1 | DeepSeek | High-precision logical validation. |

Sources: [server/src/llm/modelRouter.ts:61-146]()

---

# Page: LLM Factory & Model Routing

# LLM Factory & Model Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/components/common/LLMSelector.tsx
- client/src/components/layout/AppLayout.tsx
- client/src/components/layout/TaskRecoveryDialog.tsx
- client/src/components/ui/dialog.tsx
- client/src/pages/genres/components/GenreEditDialog.tsx
- client/src/pages/novels/components/NovelAutoDirectorCandidateDialog.tsx
- client/src/pages/novels/components/NovelAutoDirectorCandidateSelectionContent.tsx
- client/src/pages/novels/components/useNovelAutoDirectorCandidateMutations.ts
- client/src/pages/settings/ModelRouteFields.tsx
- client/src/pages/settings/ModelRoutesPage.tsx
- client/src/pages/settings/modelRoutes.utils.ts
- client/src/store/llmStore.ts
- server/src/llm/capabilities.ts
- server/src/llm/connectivity.ts
- server/src/llm/factory.ts
- server/src/llm/modelCatalog.ts
- server/src/llm/modelRouter.ts
- server/src/llm/providers.ts
- server/src/llm/reasoning.ts
- server/src/llm/usageTracking.ts
- server/src/prisma/migrations.sqlite/20260426110000_character_library_sync/migration.sql
- server/src/routes/chat.ts
- server/src/routes/creativeHub.ts
- server/src/routes/llm.ts
- server/tests/directorLlmUsageTracking.test.js
- server/tests/llmProviders.test.js
- server/tests/modelRouter.test.js
- server/tests/reasoningHandling.test.js
- shared/types/llm.ts

</details>



The LLM Factory and Model Routing system provides a unified abstraction layer for interacting with multiple Large Language Model (LLM) providers. It manages provider credentials, resolves specific model configurations based on task types (e.g., writing vs. planning), and handles capability negotiation such as JSON mode support, reasoning toggles, and temperature constraints.

## LLM Factory Architecture

The core of the LLM layer is the `getLLM` factory function [server/src/llm/factory.ts:228-251](). It abstracts the underlying LangChain `ChatOpenAI` client, providing a consistent interface regardless of whether the provider is OpenAI, DeepSeek, or a local Ollama instance.

### Data Flow: From Request to Client
The factory follows a multi-step resolution process to determine the final parameters for an LLM connection:

1.  **Task Identification**: If a `TaskType` is provided, the system queries the `ModelRouteConfig` via `resolveModel` to find the preferred provider and model for that specific role [server/src/llm/factory.ts:209-216]().
2.  **Secret Resolution**: The system checks the internal `providerSecrets` cache, then the Prisma database (`APIKey` table) via `secretStore.getProvider`, and finally environment variables to find the API key and base URL [server/src/llm/factory.ts:176-195]().
3.  **Capability Negotiation**: Specific model quirks (like Kimi's fixed temperature requirements) are applied via `resolveModelTemperature` [server/src/llm/capabilities.ts:66-84]().
4.  **Structured Output Setup**: The system determines the best strategy (e.g., `json_schema`, `json_object`, or `prompt_json`) based on the model's profile [server/src/llm/factory.ts:275-285]().
5.  **Client Instantiation**: A `ChatOpenAI` instance is created with the resolved options and wrapped with debug logging, request limiting, and usage tracking [server/src/llm/factory.ts:231-249]().

### Entity Mapping: Factory Resolution
The following diagram illustrates how high-level requests are resolved into concrete code entities.

**LLM Client Resolution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Task Intent)"
        A["TaskType: 'writer'"]
        B["TaskType: 'planner'"]
    end

    subgraph "Code Entity Space (Resolution Logic)"
        C["resolveLLMClientOptions()"]
        D["resolveModel()"]
        E["ModelRouteConfig (DB)"]
        F["getLLM() Factory"]
        G["ChatOpenAI Client"]
    end

    subgraph "Infrastructure Space (Secrets & Config)"
        H["secretStore / APIKey Table"]
        I["PROVIDERS Config"]
        J["process.env"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E -- "Returns Provider/Model" --> C
    C --> H
    C --> I
    C --> J
    C -- "ResolvedLLMClientOptions" --> F
    F --> G
```
**Sources:** [server/src/llm/factory.ts:197-226](), [server/src/llm/modelRouter.ts:143-169](), [server/src/llm/providers.ts:25-126]()

---

## Model Routing & Task Types

The system uses a "Role-Based Routing" strategy. Instead of hardcoding model names in business logic, services request a model for a specific `TaskType`.

### Supported Task Types
The `TaskType` enum defines the primary roles in the novel generation pipeline [server/src/llm/modelRouter.ts:25-33]():

| Task Type | Purpose | Default Provider | Default Temp |
| :--- | :--- | :--- | :--- |
| `planner` | High-level story structure and volume strategy | DeepSeek | 0.3 |
| `writer` | Creative prose generation and drafting | DeepSeek | 0.8 |
| `review` | Critique and quality assessment | DeepSeek | 0.2 |
| `repair` | Fixing logic errors or truncated JSON | DeepSeek | 0.4 |
| `summary` | Compressing context and generating notes | DeepSeek | 0.2 |
| `chat` | Conversational interaction in Creative Hub | DeepSeek | 0.7 |

**Sources:** [server/src/llm/modelRouter.ts:42-83](), [server/src/llm/modelRouter.ts:25-33]()

### Model Route Configuration
Users can override these defaults via the **Model Routes Page** in the UI [client/src/pages/settings/ModelRoutesPage.tsx:47-50](). These overrides are stored in the `ModelRouteConfig` table and managed via `upsertModelRouteConfig` [server/src/routes/llm.ts:166-188]().

---

## Provider Management

The assistant supports both **Built-in Providers** (pre-configured) and **Custom Providers** (OpenAI-compatible).

### Built-in Providers
Built-in providers are defined in `PROVIDERS` [server/src/llm/providers.ts:25-126](). They include:
*   **DeepSeek**: Default for most tasks due to high reasoning capability.
*   **SiliconFlow**: Used for high-speed Qwen/DeepSeek deployments.
*   **OpenAI/Anthropic**: Industry standard models.
*   **Kimi (Moonshot)**: Specific handling for `kimi-k2` series which requires `temperature: 1` [server/src/llm/capabilities.ts:35-45]().
*   **Ollama**: Local execution, defaults to `requiresApiKey: false` [server/src/llm/providers.ts:116-125]().

### Model Catalog Cache
To populate the UI `LLMSelector` without constant API calls, the system fetches and caches available models from providers via `getProviderModels` [server/src/llm/modelCatalog.ts:187-216](). The cache uses a `TTL` of 30 minutes [server/src/llm/modelCatalog.ts:24-25]().

**Provider Interaction Diagram**
```mermaid
graph LR
    subgraph "Client UI"
        UI["LLMSelector.tsx"]
        Store["useLLMStore (Zustand)"]
    end

    subgraph "Server API"
        Router["GET /api/llm/providers"]
        Catalog["modelCatalog.ts"]
    end

    subgraph "External Providers"
        DS["DeepSeek API"]
        SF["SiliconFlow API"]
        OL["Ollama (Local)"]
    end

    UI --> Store
    UI -- "Fetch Models" --> Router
    Router --> Catalog
    Catalog -- "Fetch /v1/models" --> DS
    Catalog -- "Fetch /v1/models" --> SF
    Catalog -- "Local Discovery (/api/tags)" --> OL
```
**Sources:** [client/src/components/common/LLMSelector.tsx:75-79](), [server/src/routes/llm.ts:35-81](), [server/src/llm/modelCatalog.ts:162-185]()

---

## Capability Negotiation

Different models have varying levels of support for structured outputs and parameter ranges. The `capabilities.ts` module centralizes this logic.

### JSON Mode Support
The `getJsonCapability` function determines if a model supports `response_format: { type: "json_object" }` [server/src/llm/capabilities.ts:86-176]().
*   **Supported**: OpenAI (GPT-5+), DeepSeek, Kimi (non-thinking series), Gemini [server/src/llm/capabilities.ts:112-158]().
*   **Not Supported**: Anthropic (uses Tool-use), SiliconFlow (provider-dependent), Kimi-Thinking, Ollama [server/src/llm/capabilities.ts:127-140](), [server/src/llm/capabilities.ts:159-162]().

### Parameter Compatibility
Certain models have strict validation on parameters:
*   **Kimi K2/2.5**: These models will error if temperature is not exactly `1`. `resolveModelTemperature` automatically overrides user input for these models [server/src/llm/capabilities.ts:50-54]().
*   **Minimax**: Clamps temperature between `0.01` and `1` [server/src/llm/capabilities.ts:56-61]().
*   **Max Tokens**: The frontend and backend clamp `maxTokens` to prevent API errors, typically between 256 and 32768 [client/src/components/common/LLMSelector.tsx:48-50]().

**Sources:** [server/src/llm/capabilities.ts:47-64](), [server/tests/llmProviders.test.js:32-49]()

---

## Model Catalog & Connectivity

The system provides a connectivity service to verify configurations before they are used in long-running pipelines.

*   **Connectivity Test**: `llmConnectivityService.testConnection` performs a lightweight probe (plain or structured) to verify API key and URL validity [server/src/routes/llm.ts:190-209]().
*   **Route Testing**: The `testModelRoutes` endpoint iterates through all configured task routes and checks their health, returning latency and status [server/src/routes/llm.ts:109-120]().

### Structured Fallback
The system supports a global `StructuredFallback` configuration [server/src/routes/llm.ts:122-154](). If a primary model fails to produce valid JSON, the system can automatically retry using a more reliable model (e.g., GPT-5) configured in this section.

**Sources:** [server/src/llm/connectivity.ts](), [server/src/routes/llm.ts:135-154](), [client/src/pages/settings/ModelRoutesPage.tsx:102-111]()

---

# Page: Prompt Registry & Structured Output

# Prompt Registry & Structured Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/api/promptWorkbench.ts
- client/src/pages/promptWorkbench/PromptWorkbenchPage.tsx
- docs/wiki/prompts/novel-generation-quality-guards.md
- docs/wiki/prompts/prompt-registry-and-structured-output.md
- scripts/summarize-llm-repair-log.cjs
- server/src/llm/repairLogging.ts
- server/src/llm/structuredInvoke.ts
- server/src/llm/structuredInvokeRepair.ts
- server/src/llm/structuredOutput.ts
- server/src/prompting/PromptWorkbenchService.ts
- server/src/prompting/context/defaultContextRegistry.ts
- server/src/prompting/context/promptContextResolution.ts
- server/src/prompting/context/runtimeContextResolvers.ts
- server/src/prompting/core/contextBudget.ts
- server/src/prompting/core/promptRunner.ts
- server/src/prompting/core/promptTypes.ts
- server/src/prompting/prompts/bookAnalysis/bookAnalysis.prompts.ts
- server/src/prompting/prompts/novel/chapterLayeredContext.ts
- server/src/prompting/prompts/novel/directorManualEditImpact.prompts.ts
- server/src/prompting/prompts/novel/directorPlanning.prompts.ts
- server/src/prompting/prompts/novel/directorWorkspaceAnalysis.prompts.ts
- server/src/prompting/prompts/novel/timelineExtractor.prompts.ts
- server/src/routes/promptWorkbench.ts
- server/src/services/bookAnalysis/bookAnalysis.sectionWriter.ts
- server/src/services/bookAnalysis/bookAnalysisSchemas.ts
- server/src/services/novel/runtime/GenerationContextAssembler.ts
- server/src/services/styleEngine/StyleDetectionService.ts
- server/src/services/styleEngine/StyleRewriteService.ts
- server/tests/bookAnalysis.test.js
- server/tests/bookFraming.test.js
- server/tests/chapterLayeredContext.test.js
- server/tests/chapterStructuredOutputNormalization.test.js
- server/tests/novelDirectorSchemas.test.js
- server/tests/promptContextBrokerRuntime.test.js
- server/tests/promptWorkbench.test.js
- server/tests/prompting.test.js
- server/tests/structuredInvoke.test.js
- server/tests/timelineConstraintLayer.test.js
- shared/types/chapterRuntime.ts
- shared/types/timeline.ts

</details>



The application employs a centralized **Prompt Registry** and a robust **Structured Output** pipeline to ensure that LLM interactions are versioned, validated, and resilient. This system bridges the gap between natural language instructions and the strictly typed data structures required by the novel generation engine, enforcing a policy where creative semantic judgment is AI-first rather than hard-coded. [docs/wiki/prompts/prompt-registry-and-structured-output.md:5-12]()

## 1. PromptAsset Registry Pattern

The `PromptAsset` is the core primitive for defining LLM tasks. Instead of scattered string templates, all product-level prompts are registered in a central registry that enforces versioning and governance. [docs/wiki/prompts/prompt-registry-and-structured-output.md:14-17]()

### Key Components
*   **PromptAsset Interface**: Defines the `id`, `version`, `taskType` (e.g., `planner`, `writer`, `repair`), `mode` (`structured` or `text`), and a `render` function. [server/src/prompting/core/promptTypes.ts:16-22](), [server/src/prompting/PromptWorkbenchService.ts:22-45]()
*   **Central Registry**: Manages a map of versioned keys (e.g., `planner.chapter.plan@v1`). This prevents duplicate registrations and allows the system to resolve assets dynamically via `getRegisteredPromptAsset`. [server/src/prompting/registry.ts:12-23](), [server/tests/prompting.test.js:88-155]()
*   **Governance Rules**: Product-level prompts must be registered. Deterministic code is restricted to handling structural contracts (e.g., ID existence, enum normalization), while creative semantics (e.g., "does this character fit the genre?") are handled by AI via structured output. [docs/wiki/prompts/prompt-registry-and-structured-output.md:18-22]()

### Registry Mapping Examples
| Key | Task Type | Purpose |
| :--- | :--- | :--- |
| `novel.director.blueprint@v1` | `planner` | Generates the director's execution blueprint. |
| `novel.character.castOptions@v2` | `planner` | Proposes character candidates for a novel. |
| `style.detection@v1` | `analysis` | Detects style violations against a contract. |
| `chapter.writer@v1` | `writer` | The core prompt for drafting chapter content. |

**Sources:** [server/src/prompting/registry.ts:23-100](), [server/tests/prompting.test.js:88-155](), [docs/wiki/prompts/prompt-registry-and-structured-output.md:13-32]()

---

## 2. Structured Output Pipeline

The system uses `runStructuredPrompt` to ensure LLM responses conform to Zod schemas. This bridges "Natural Language Space" and "Code Entity Space" through automated validation and repair. [server/src/prompting/core/promptRunner.ts:82-95]()

### Data Flow: Prompt to Entity
The following diagram illustrates how a raw prompt input is transformed into a validated code entity.

**Diagram: Natural Language to Code Entity Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace [Natural Language Space]"
        A["PromptAsset.render()"] -- "preparePromptExecution" --> B["BaseMessages"]
        B -- "appendStructuredOutputHint" --> C["Messages + JSON Schema Hint"]
    end

    subgraph "LLMExecution [LLM Execution Space]"
        C -- "invokeStructuredLlmDetailed" --> D["getLLM() Instance"]
        D -- "Raw LLM Output" --> E["parseStructuredLlmRawContentDetailed"]
    end

    subgraph "CodeEntitySpace [Code Entity Space]"
        E -- "Zod.parse()" --> F["Typed Object (e.g. ChapterWriteContext)"]
        F -- "Service Logic" --> G["Prisma DB / Application State"]
    end

    subgraph "ResilienceLoop [Resilience Loop]"
        E -- "Parse Error" --> H["repairWithLlm"]
        H -- "Retry with Error Feedback" --> D
        F -- "Semantic Violation" --> I["semanticRetryPolicy"]
        I -- "Re-run Prompt" --> A
    end
```
**Sources:** [server/src/prompting/core/promptRunner.ts:45-101](), [server/src/llm/structuredInvoke.ts:5-30](), [docs/wiki/prompts/prompt-registry-and-structured-output.md:20-22]()

---

## 3. Resilience & JSON Repair

Structured output is protected by a multi-stage healing process to handle unstable LLM outputs. [docs/wiki/prompts/prompt-registry-and-structured-output.md:60-66]()

### Repair and Retry Layers
1.  **JSON Repair (`repairWithLlm`)**: Handles syntax errors (e.g., truncated JSON, missing braces). It uses a high-capability model to fix the raw string based on schema requirements. [server/src/llm/structuredInvoke.ts:182-218]()
2.  **Semantic Retries**: Defined in `PromptAsset.semanticRetryPolicy`. If the JSON is syntactically correct but fails business logic (e.g., `postValidate` fails), the runner re-executes the prompt with feedback. [server/src/prompting/core/promptRunner.ts:133-135](), [docs/wiki/prompts/prompt-registry-and-structured-output.md:21-22]()
3.  **Schema Normalization**: Uses Zod `preprocess` to handle common LLM drift, such as converting numbers-as-strings or normalizing enum aliases (e.g., mapping `active` to `pending_payoff`). [docs/wiki/prompts/prompt-registry-and-structured-output.md:25-27]()

**Sources:** [server/src/llm/structuredInvoke.ts:55-111](), [server/src/prompting/core/promptRunner.ts:70-139](), [docs/wiki/prompts/prompt-registry-and-structured-output.md:30-32]()

---

## 4. Context Blocks & Layered Context

To manage token budgets and prevent "context pollution," information is injected into prompts as discrete, prioritized blocks. [docs/wiki/prompts/novel-generation-quality-guards.md:70-76]()

### Context Block Structure
Each block is created via `createContextBlock` and contains:
*   **Priority**: Higher values (e.g., 99 for `chapter_mission`) are preserved during truncation. [server/src/prompting/core/contextBudget.ts:11-20]()
*   **Required Flag**: If `true`, the block cannot be dropped even if over budget. [server/src/prompting/core/contextBudget.ts:97-101]()
*   **AllowSummary**: If the budget is exceeded, the system can attempt to summarize the block instead of dropping it. [server/src/prompting/core/contextBudget.ts:34-71]()

### Layered Context in Chapter Generation
The `chapterLayeredContext.ts` utility assembles blocks for the `chapterWriter` prompt, including:
*   **Book/Volume Window**: High-level constraints and milestone guards. [server/src/prompting/prompts/novel/chapterLayeredContext.ts:97-160]()
*   **Chapter Mission**: Immediate objectives and `mustAdvance` items. [server/src/prompting/prompts/novel/chapterLayeredContext.ts:162-190]()
*   **Quality Guards**: Specific blocks like `completedMilestones` and `recentScenePatterns` to prevent repetitive generation. [docs/wiki/prompts/novel-generation-quality-guards.md:26-45]()

**Sources:** [server/src/prompting/core/contextBudget.ts:1-105](), [server/src/prompting/prompts/novel/chapterLayeredContext.ts:32-42](), [docs/wiki/prompts/novel-generation-quality-guards.md:1-12]()

---

## 5. Implementation Summary

### Primary Execution Components
| Entity | Role | Key File |
| :--- | :--- | :--- |
| `runStructuredPrompt` | Orchestrates rendering, execution, and semantic retries. | `promptRunner.ts` |
| `invokeStructuredLlmDetailed` | Handles low-level schema validation and syntax repair. | `structuredInvoke.ts` |
| `ContextBroker` | Resolves data requirements into context blocks. | `ContextBroker.ts` |
| `PromptWorkbenchService` | Provides metadata for the UI and preview capabilities. | `PromptWorkbenchService.ts` |

**Diagram: System Component Interaction**
```mermaid
sequenceDiagram
    participant S as GenerationService
    participant PR as promptRunner.ts
    participant CB as ContextBroker
    participant SI as structuredInvoke.ts
    participant LLM as LLM Provider

    S->>PR: runStructuredPrompt(asset, input)
    PR->>CB: resolve(requirements)
    CB-->>PR: PromptContextBlocks
    PR->>PR: selectContextBlocks(budget)
    PR->>SI: invokeStructuredLlmDetailed(schema, messages)
    SI->>LLM: Request (with JSON Schema)
    LLM-->>SI: Raw Response
    alt Syntax Error
        SI->>SI: repairWithLlm()
    end
    SI->>SI: Zod.parse()
    SI-->>PR: Structured Output
    alt postValidate Fails
        PR->>PR: Semantic Retry Loop
    end
    PR-->>S: Validated Code Entity
```
**Sources:** [server/src/prompting/core/promptRunner.ts:4-10](), [server/src/llm/structuredInvoke.ts:11-30](), [server/src/prompting/PromptWorkbenchService.ts:129-154]()

---

## 6. Prompt Governance & Quality Guards

The system maintains stability through strict governance rules:
1.  **Telemetry**: Every `PromptAsset` execution generates telemetry tracking repair rates, semantic retry rates, and token usage. [docs/wiki/prompts/prompt-registry-and-structured-output.md:22]()
2.  **Immutability**: Once a version is registered, its rendering logic is frozen; changes require a version bump. [docs/wiki/prompts/prompt-registry-and-structured-output.md:17]()
3.  **Quality Guards**: Specific constraints (e.g., `keyMilestoneGuards`) are injected into context to prevent LLM "pacing drift," such as writing a climax too early. [docs/wiki/prompts/novel-generation-quality-guards.md:46-58]()

**Sources:** [server/tests/prompting.test.js:88-155](), [docs/wiki/prompts/novel-generation-quality-guards.md:88-98](), [docs/wiki/prompts/prompt-registry-and-structured-output.md:28-31]()

---

# Page: Provider Settings & Balance Monitoring

# Provider Settings & Balance Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/api/settings.ts
- client/src/components/autoDirector/AutoDirectorApprovalStrategyPanel.tsx
- client/src/components/layout/LLMSelectionBootstrap.tsx
- client/src/components/layout/TaskRecoveryContext.tsx
- client/src/pages/characters/components/CharacterImageDialog.tsx
- client/src/pages/settings/AutoDirectorApprovalPreferenceCard.tsx
- client/src/pages/settings/AutoDirectorChannelSettingsCard.tsx
- client/src/pages/settings/AutoDirectorSettingsSection.tsx
- client/src/pages/settings/SettingsPage.tsx
- client/src/pages/settings/autoDirectorEventOptions.test.mjs
- client/src/pages/settings/autoDirectorEventOptions.ts
- client/src/pages/settings/components/ProviderConfigDialog.tsx
- client/src/pages/settings/components/ProviderSettingsSection.tsx
- client/src/pages/settings/components/ProviderStatusCard.tsx
- client/src/pages/settings/components/SettingsMaintenanceSection.tsx
- client/src/pages/settings/components/SettingsNavigationCards.tsx
- client/src/pages/settings/components/SettingsReadinessCard.tsx
- client/src/pages/settings/components/SettingsSectionGroup.tsx
- client/src/pages/settings/components/StyleEngineRuntimeSettingsCard.tsx
- docs/wiki/architecture/image-generation-providers.md
- docs/wiki/architecture/read-path-performance-boundaries.md
- docs/wiki/product/settings-readiness.md
- server/src/config/rag.ts
- server/src/routes/settings.ts
- server/src/routes/settings/customProviderRoutes.ts
- server/src/services/rag/EmbeddingService.ts
- server/src/services/rag/VectorStoreService.ts
- server/src/services/settings/AutoDirectorChannelSettingsService.ts
- server/src/services/settings/ProviderImageSettingsService.ts
- server/src/services/settings/RagSettingsService.ts
- server/tests/routes.test.js
- server/tests/settingsImageGeneration.test.js

</details>



This page details the technical implementation of the AI Novel Writing Assistant's provider management system. It covers how API keys are secured and utilized, the mechanism for supporting custom OpenAI-compatible providers, real-time balance monitoring for major LLM vendors, and the lifecycle of RAG (Retrieval-Augmented Generation) embedding settings.

## Provider & API Key Management

The application uses a hybrid approach for LLM provider configuration, supporting both environment variables and database-backed settings. Built-in providers (e.g., DeepSeek, OpenAI, SiliconFlow, Kimi) have hardcoded defaults that can be overridden by the user in the `SettingsPage` [client/src/pages/settings/SettingsPage.tsx:50]().

### Configuration Flow

1.  **Initialization**: On server startup or provider request, the system fetches active keys from the database. `APIKeyStatus` objects are built to reflect whether a provider is "configured" (has a key) and "active" [server/src/routes/settings.ts:184-240]().
2.  **Resolution**: The `resolveLLMClientOptions` function [server/src/llm/factory.ts:137-212]() determines the effective configuration by checking:
    *   Explicit overrides in the function call.
    *   Database-stored `APIKey` records via `secretStore` [server/src/services/settings/secretStore.ts]().
    *   Environment variables (e.g., `DEEPSEEK_API_KEY`) via `getProviderEnvApiKey` [server/src/llm/providers.ts:199]().
3.  **Validation**: It ensures required fields (API Key, Model, Base URL) are present before instantiating the `ChatOpenAI` client [server/src/llm/factory.ts:214-226]().

### Custom Providers

Users can add arbitrary OpenAI-compatible providers. These are assigned a unique ID with a `custom_` prefix [server/src/routes/settings/customProviderRoutes.ts](). Unlike built-in providers, custom providers require the user to specify the `baseURL` and `model` manually in the `ProviderConfigDialog` [client/src/pages/settings/components/ProviderConfigDialog.tsx]().

### Model Capability Negotiation

The system performs capability negotiation via `getJsonCapability` [server/src/llm/capabilities.ts:61-134]() to decide whether to use `response_format: { type: "json_object" }`. 
*   **Fixed Temperature**: Certain models, like Moonshot's Kimi K2 series, require a fixed temperature (e.g., `1.0`). This is enforced by `resolveModelTemperature` [server/src/llm/capabilities.ts:48-59]().
*   **JSON Mode Exclusion**: Thinking models (e.g., `kimi-k2-thinking-turbo`) are explicitly excluded from forced JSON mode to prevent interference with reasoning tokens [server/src/llm/capabilities.ts:101]().

**Provider Configuration Data Flow**

```mermaid
graph TD
    subgraph "ClientSpace[client/src/pages/settings/]"
        SP["SettingsPage.tsx"] -- "saveAPIKeySetting()" --> AC["apiClient[client/src/api/client.ts]"]
    end

    subgraph "ServerSpace[server/src/]"
        RT["routes/settings.ts"] -- "secretStore.setSecret" --> DB[("SQLite APIKey Table")]
        LF["llm/factory.ts"] -- "loadProviderApiKeys()" --> DB
        LF -- "resolveLLMClientOptions()" --> RC["ResolvedLLMClientOptions"]
        RC --> LLM["LangChain ChatOpenAI"]
    end

    subgraph "NaturalLanguageSpace"
        User["User enters API Key"] --> SP
        Provider["LLM Provider API (OpenAI/DeepSeek/etc)"]
    end

    LLM -- "REST Request" --> Provider
```
*Sources: [server/src/llm/factory.ts:137-212](), [server/src/routes/settings.ts:184-240](), [client/src/pages/settings/SettingsPage.tsx:189-203]()*

---

## Provider Balance Monitoring

The `ProviderBalanceService` [server/src/services/settings/ProviderBalanceService.ts:233]() provides a unified interface for checking credits across different vendor APIs.

### Implementation Details

| Provider | Method | Data Source |
| :--- | :--- | :--- |
| **DeepSeek** | GET `/user/balance` | Official API [server/src/services/settings/ProviderBalanceService.ts:116]() |
| **SiliconFlow** | GET `/user/info` | Official API [server/src/services/settings/ProviderBalanceService.ts:155]() |
| **Kimi** | GET `/users/me/balance` | Official API [server/src/services/settings/ProviderBalanceService.ts:194]() |

The service normalizes varied vendor responses into a standard `ProviderBalanceStatus` [client/src/api/settings.ts:40-57]() containing currency, cash balance, and voucher balance. The frontend displays this via `ProviderStatusCard` [client/src/pages/settings/components/ProviderStatusCard.tsx:112-117]().

---

## RAG Embedding & Runtime Lifecycle

RAG settings govern how the system generates vectors for the Knowledge Base. These are managed through `RagSettingsService` [server/src/services/settings/RagSettingsService.ts]() and `RagRuntimeSettingsService` [server/src/services/settings/RagRuntimeSettingsService.ts]().

### Settings Lifecycle & Auto-Reindexing

When a user updates embedding settings (e.g., switching models), the system detects if the change necessitates a re-index of existing documents.

1.  **Update**: `PUT /api/settings/rag` triggers `saveRagEmbeddingSettings` [server/src/routes/settings.ts:131-161]().
2.  **Detection**: If the `embeddingModel` or `embeddingProvider` changes, the server checks the `autoReindexOnChange` flag [server/src/routes/settings.ts:78]().
3.  **Execution**: If enabled, the server automatically calls `ragIndexService.enqueueReindex("all")` [server/tests/routes.test.js:110-117](), invalidating old vectors and starting a background job to generate new ones.

### Writing Style Runtime
The "Style Engine Runtime" allows users to configure the `styleExtractionTimeoutMs` [client/src/pages/settings/components/StyleEngineRuntimeSettingsCard.tsx:101-105](). This controls how long the system waits for an LLM to extract a style profile from sample text before timing out [server/src/routes/settings.ts:100-106]().

**RAG Settings Update Logic**

```mermaid
sequenceDiagram
    participant UI as SettingsPage.tsx
    participant API as routes/settings.ts
    participant RSS as RagSettingsService.ts
    participant RIS as RagIndexService.ts
    participant DB as Prisma (Setting)

    UI->>API: PUT /api/settings/rag (New Model)
    API->>RSS: saveRagEmbeddingSettings(body)
    RSS->>DB: Update embeddingModel
    RSS-->>API: { shouldReindex: true }
    alt autoReindexOnChange == true
        API->>RIS: enqueueReindex("all")
        RIS-->>API: { reindexQueuedCount: N }
    end
    API-->>UI: 200 OK (Success + Queue Count)
```
*Sources: [server/src/routes/settings.ts:72-98](), [server/tests/routes.test.js:110-167](), [client/src/api/settings.ts:210-236]()*

---

## Performance Boundaries

To prevent the UI from freezing during startup, the application follows "Read Path Performance Boundaries" [docs/wiki/architecture/read-path-performance-boundaries.md:1-11]():
*   `GET /api/settings/api-keys` only returns local configuration status; it does **not** trigger remote model discovery [docs/wiki/architecture/read-path-performance-boundaries.md:13-15]().
*   Model lists are cached and only refreshed via explicit user action (`refresh-models` endpoint) [server/src/routes/settings.ts:6]().
*   The `SettingsReadinessCard` [client/src/pages/settings/components/SettingsReadinessCard.tsx:48-115]() provides a summary of system health without blocking the main settings load.

## Key Functions & Classes

### LLM Factory
*   `getLLM(provider, options)`: Primary entry point for obtaining a LangChain `ChatOpenAI` instance [server/src/llm/factory.ts:214]().
*   `resolveLLMClientOptions(...)`: Merges environment, database, and task-specific routing [server/src/llm/factory.ts:137]().

### Connectivity Service
*   `llmConnectivityService.testConnection(...)`: Performs a lightweight "ping" to verify API keys [server/src/routes/settings.ts:18]().

### API Endpoints Summary

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/api/settings/api-keys` | Lists providers and configuration status [client/src/api/settings.ts:190]() |
| `POST` | `/api/settings/api-keys/:provider/refresh-balance` | Triggers real-time balance check [client/src/api/settings.ts:200]() |
| `PUT` | `/api/settings/rag` | Updates RAG/Embedding configuration [client/src/api/settings.ts:210]() |
| `GET` | `/api/llm/model-routes` | Returns mapping of task types to models [client/src/api/settings.ts:121]() |

*Sources: [server/src/routes/settings.ts](), [client/src/api/settings.ts](), [docs/wiki/architecture/read-path-performance-boundaries.md]()*

---

# Page: RAG & Knowledge Base

# RAG & Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/api/knowledge.ts
- client/src/components/knowledge/KnowledgeBindingPanel.tsx
- client/src/components/knowledge/KnowledgeDocumentPicker.tsx
- client/src/lib/textFile.ts
- client/src/pages/knowledge/KnowledgePage.tsx
- client/src/pages/knowledge/components/KnowledgeDocumentDetailDialog.tsx
- client/src/pages/knowledge/components/KnowledgeDocumentsTab.tsx
- client/src/pages/knowledge/components/KnowledgeOpsTab.tsx
- client/src/pages/knowledge/components/knowledgeRagUi.ts
- docs/wiki/rag/knowledge-and-context-assembly.md
- server/src/routes/rag.ts
- server/src/services/knowledge/KnowledgeService.ts
- server/src/services/rag/RagIndexService.ts
- server/tests/knowledgeServiceStatus.test.js
- server/tests/ragJobListing.test.js

</details>



The Retrieval-Augmented Generation (RAG) system provides the AI Novel Writing Assistant with a "long-term memory" and reference capability. It allows the generation pipeline to retrieve relevant context from uploaded documents—such as world settings, plot references, or character bibles—to ensure consistency and depth during the creative process.

### System Overview

The RAG architecture consists of a document management frontend, a background indexing worker, and a vector-based retrieval service. Documents are processed into semantic chunks, converted into high-dimensional vectors (embeddings), and stored in a vector database for efficient similarity searching.

#### Core Components and Data Flow

The following diagram illustrates how natural language documents are transformed into searchable code entities within the system.

**Document Ingestion to Vector Space**
```mermaid
graph TD
    subgraph "Natural Language Space (Client)"
        A["Raw .txt File"] -- "readTextFile()" --> B["Normalized Text"]
        B -- "createKnowledgeDocument()" --> C["KnowledgeDocument (API)"]
    end

    subgraph "Processing & Code Entity Space (Server)"
        C -- "RagIndexJob" --> D["RagIndexService"]
        D -- "splitRagChunks()" --> E["Text Chunks"]
        E -- "EmbeddingService.embedTexts()" --> F["Vectors (Float32Array)"]
        F -- "VectorStoreService.upsertPointBatch()" --> G[("Qdrant Collection")]
    end

    subgraph "Retrieval Space"
        H["Generation Prompt"] -- "VectorStoreService.search()" --> G
        G -- "Top-K Results" --> I["Context Blocks"]
        I --> J["LLM Generator"]
    end
```
**Sources:** [client/src/lib/textFile.ts:183-210](), [server/src/services/rag/RagIndexService.ts:173-189](), [server/src/services/rag/EmbeddingService.ts:5-10](), [client/src/api/knowledge.ts:135-142]().

---

### Knowledge Document Management

The system manages knowledge through a versioned document model. Users can upload `.txt` files, which the system automatically decodes using a multi-candidate encoding detection strategy (UTF-8, GB18030, etc.) and a scoring heuristic to prevent "mojibake" (corrupted text) [client/src/lib/textFile.ts:1-55]().

Key features include:
- **Versioning:** Every document can have multiple versions stored in `KnowledgeDocumentVersion`. Only one version is "active" and indexed for RAG at a time [server/src/services/knowledge/KnowledgeService.ts:162-171]().
- **Binding:** Documents can be bound to specific Novels or Worlds, ensuring the AI retrieves context relevant to the current project [client/src/api/knowledge.ts:184-208]().
- **Status Control:** Documents transition between `enabled`, `disabled`, and `archived`. Archiving a document triggers a cleanup of its existing vector chunks [server/src/services/knowledge/KnowledgeService.ts:48-52](), [docs/wiki/rag/knowledge-and-context-assembly.md:19-20]().

For details, see [Knowledge Document Management](#5.1).

**Sources:** [client/src/lib/textFile.ts:183-210](), [server/src/services/knowledge/KnowledgeService.ts:117-173](), [client/src/pages/knowledge/components/KnowledgeDocumentsTab.tsx:113-158]().

---

### RAG Indexing Pipeline

The indexing pipeline is an asynchronous process that transforms text into a searchable vector index. This process is governed by `RagIndexJob` and monitored via the `KnowledgeOpsTab` [client/src/pages/knowledge/components/KnowledgeOpsTab.tsx:94-172]().

#### Indexing Workflow
1. **Chunking:** Text is split into segments based on `chunkSize` and `chunkOverlap` settings (defaults: 800/120) [server/src/services/rag/RagIndexService.ts:9-10](), [client/src/pages/knowledge/KnowledgePage.tsx:72-73]().
2. **Embedding:** Chunks are processed by `EmbeddingService` in adaptive batches (e.g., 64) to generate vectors [server/src/services/rag/RagIndexService.ts:173-189]().
3. **Storage:** Vectors are upserted into **Qdrant** via `VectorStoreService` [server/src/services/rag/RagIndexService.ts:6-7]().

**System Health & Monitoring**
The `getRagHealth` API monitors the connectivity and status of the embedding provider and the Qdrant instance [server/src/routes/rag.ts:96-123]().

**RAG System Configuration (Default Settings)**
| Config Key | Code Identifier | Default Value |
| :--- | :--- | :--- |
| Provider | `ragForm.embeddingProvider` | `openai` |
| Chunk Size | `ragForm.chunkSize` | `800` |
| Vector Store | `ragForm.qdrantUrl` | `http://127.0.0.1:6333` |
| Final Top-K | `ragForm.finalTopK` | `8` |

For details, see [RAG Indexing Pipeline](#5.2).

**Sources:** [server/src/services/rag/RagIndexService.ts:37-58](), [client/src/pages/knowledge/KnowledgePage.tsx:53-81](), [server/src/routes/rag.ts:96-123]().

---

### Retrieval & Recall Testing

Before using a document in generation, authors can use the **Recall Test** feature in the `KnowledgeDocumentDetailDialog`. This allows manual verification of retrieval quality by inspecting returned chunks and their similarity scores [client/src/pages/knowledge/components/KnowledgeDocumentDetailDialog.tsx:106-152]().

**Retrieval Logic Flow**
```mermaid
sequenceDiagram
    participant U as User/Pipeline
    participant V as VectorStoreService
    participant Q as Qdrant DB

    U->>V: search(queryText, filters)
    Note right of V: RagIndexService.utils.normalizeRagText()
    V->>V: Generate Query Vector
    V->>Q: POST /collections/{name}/points/search
    Note over Q: Cosine Similarity
    Q-->>V: List of Point IDs & Payloads
    V-->>U: KnowledgeRecallTestResult (Hits + Scores)
```
**Sources:** [server/src/services/rag/RagIndexService.ts:9-10](), [client/src/api/knowledge.ts:173-182](), [client/src/pages/knowledge/components/KnowledgeDocumentDetailDialog.tsx:127-152]().

---

# Page: Knowledge Document Management

# Knowledge Document Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/api/knowledge.ts
- client/src/components/knowledge/KnowledgeBindingPanel.tsx
- client/src/components/knowledge/KnowledgeDocumentPicker.tsx
- client/src/lib/textFile.ts
- client/src/pages/knowledge/KnowledgePage.tsx
- client/src/pages/knowledge/components/KnowledgeDocumentDetailDialog.tsx
- client/src/pages/knowledge/components/KnowledgeDocumentsTab.tsx
- client/src/pages/knowledge/components/KnowledgeOpsTab.tsx
- client/src/pages/knowledge/components/knowledgeRagUi.ts
- docs/wiki/rag/knowledge-and-context-assembly.md
- server/src/routes/rag.ts
- server/src/services/knowledge/KnowledgeService.ts
- server/src/services/rag/RagIndexService.ts
- server/tests/knowledgeServiceStatus.test.js
- server/tests/ragJobListing.test.js

</details>



The Knowledge Document Management system serves as the centralized asset repository for vectorized data used in Retrieval-Augmented Generation (RAG). It transitions documents from temporary inputs into permanent, versioned `KnowledgeDocument` assets that can be bound to specific Novels or Worlds to provide persistent context during the AI generation process [docs/wiki/rag/knowledge-and-context-assembly.md:1-8]().

## Document Ingestion & Encoding Detection

The system primarily supports `.txt` file ingestion. To prevent mojibake (character encoding errors), the client-side ingestion pipeline performs heuristic encoding detection before submitting the content to the server [client/src/lib/textFile.ts:183-210]().

### Encoding Detection Logic
The `readTextFile` utility [client/src/lib/textFile.ts:183-210]() implements a scoring mechanism to determine the most likely encoding:
1.  **BOM Detection**: Checks for UTF-8, UTF-16LE, or UTF-16BE Byte Order Marks [client/src/lib/textFile.ts:4-15]().
2.  **UTF-8 Validation**: If no BOM is found, it validates the byte sequence against UTF-8 standards [client/src/lib/textFile.ts:57-181]().
3.  **Candidate Scoring**: It iterates through candidates (`utf-8`, `gb18030`, `gbk`, `big5`, etc.) and scores the decoded string [client/src/lib/textFile.ts:33-55]().
    *   **Positive**: CJK characters (+2 per char) [client/src/lib/textFile.ts:49]().
    *   **Negative**: Replacement characters `\uFFFD` (-12), control characters (-6), and specific "mojibake tokens" like `銆€` or `鏈功` (-8) [client/src/lib/textFile.ts:43-54]().

**Sources:** `client/src/lib/textFile.ts`, `client/src/pages/knowledge/KnowledgePage.tsx`

## Data Model & Versioning

The system distinguishes between a document's metadata and its actual content through a versioning pattern.

| Entity | Role |
| :--- | :--- |
| `KnowledgeDocument` | Tracks title, filename, status (`enabled`, `disabled`, `archived`), and the `activeVersionId` [server/src/services/knowledge/KnowledgeService.ts:147-160](). |
| `KnowledgeDocumentVersion` | Stores raw text, character count, and `contentHash` for a specific upload [server/src/services/knowledge/KnowledgeService.ts:162-171](). |
| `KnowledgeBinding` | Maps a `KnowledgeDocument` to a `targetType` (`novel` or `world`) [server/src/services/knowledge/KnowledgeService.ts:54-66](). |

### Version Activation Flow
When a user uploads a file with an existing title, the `KnowledgeService` creates a new `KnowledgeDocumentVersion` [server/src/services/knowledge/KnowledgeService.ts:193-203](). Only the **Active Version** is indexed. Activating a version via `activateVersion` triggers a `rebuild` job to replace existing vector chunks [server/src/services/knowledge/KnowledgeService.ts:42-46]().

**Sources:** `server/src/services/knowledge/KnowledgeService.ts`, `client/src/api/knowledge.ts`

## KnowledgePage Architecture

The `KnowledgePage` [client/src/pages/knowledge/KnowledgePage.tsx:41]() manages these assets via three tabs:

1.  **Documents Tab (`KnowledgeDocumentsTab`)**: Handles uploads, status toggling, and manual reindexing [client/src/pages/knowledge/components/KnowledgeDocumentsTab.tsx:33]().
2.  **Ops Tab (`KnowledgeOpsTab`)**: Displays RAG health (via `getRagHealth`) and background job progress [client/src/pages/knowledge/components/KnowledgeOpsTab.tsx:34]().
3.  **Settings Tab (`KnowledgeEmbeddingSettingsCard`)**: Configures the `EmbeddingProvider`, batch sizes, and Qdrant connection details [client/src/pages/knowledge/KnowledgePage.tsx:53-81]().

### Knowledge Document Ingestion Data Flow

```mermaid
graph TD
    subgraph "Client (Browser)"
        A["File Input (.txt)"] --> B["readTextFile()"]
        B --> C["detectTxtBomEncoding()"]
        B --> D["scoreDecodedTxt()"]
        D --> E["createKnowledgeDocument()"]
    end

    subgraph "Server (Express / Prisma)"
        E --> F["POST /knowledge/documents"]
        F --> G["KnowledgeService.createDocument()"]
        G --> H["Prisma: KnowledgeDocument + Version"]
        H --> I["RagIndexService.enqueueOwnerJob('rebuild')"]
    end

    subgraph "Vector Space (Qdrant)"
        I --> J["Upsert Vectors (Owner: knowledge_document)"]
    end
```

**Sources:** `client/src/pages/knowledge/KnowledgePage.tsx`, `server/src/services/knowledge/KnowledgeService.ts`, `server/src/services/rag/RagIndexService.ts`

## Entity Binding & Retrieval

Documents can be bound to novels or worlds to ensure the AI uses specific reference material.

### Binding Components
*   **`KnowledgeBindingPanel`**: Fetches existing bindings and provides a "Save" action to persist changes [client/src/api/knowledge.ts:184-208]().
*   **`KnowledgeDocumentPicker`**: UI for selecting multiple documents. It supports "Auto" mode where the system defaults to bound documents [docs/wiki/rag/knowledge-and-context-assembly.md:21-25]().

### Retrieval Hierarchy
Context is resolved using the following priority [docs/wiki/rag/knowledge-and-context-assembly.md:12-14]():
1.  **Explicit Selection**: If `knowledgeDocumentIds` are provided.
2.  **Entity Bindings**: Bound documents for the specific Novel or World.
3.  **Global Enabled**: Fallback to all documents with `status: "enabled"`.

### Knowledge Binding to Code Entity Space

```mermaid
graph LR
    subgraph "UI Layer"
        P["KnowledgeBindingPanel"]
        KDP["KnowledgeDocumentPicker"]
    end

    subgraph "API Layer (api/knowledge.ts)"
        UNKD["updateNovelKnowledgeDocuments()"]
        UWKD["updateWorldKnowledgeDocuments()"]
    end

    subgraph "Service Layer (KnowledgeService.ts)"
        BND["updateBindings()"]
    end

    subgraph "Data Layer (Prisma Models)"
        NB["KnowledgeBinding (novelId)"]
        WB["KnowledgeBinding (worldId)"]
        KD["KnowledgeDocument"]
    end

    P --> KDP
    P -- "novelId" --> UNKD
    P -- "worldId" --> UWKD
    UNKD --> BND
    UWKD --> BND
    BND --> NB
    BND --> WB
    NB --> KD
    WB --> KD
```

**Sources:** `client/src/api/knowledge.ts`, `server/src/services/knowledge/KnowledgeService.ts`, `docs/wiki/rag/knowledge-and-context-assembly.md`

## RAG Operations & Health Monitoring

The system monitors the RAG pipeline through `getRagHealth` [server/src/routes/rag.ts:96-123](), checking:
*   **Embedding Service**: Provider (OpenAI/SiliconFlow) connectivity and model status [server/src/routes/rag.ts:99]().
*   **Vector Store**: Qdrant availability [server/src/routes/rag.ts:100]().

### Indexing Job Lifecycle
Jobs are tracked via `RagIndexJob` in Prisma [server/src/services/rag/RagIndexService.ts:1](). The frontend polls `getRagJobs` when status is `queued` or `running` [client/src/pages/knowledge/KnowledgePage.tsx:111-119]().
Stages include: `loading_source` → `chunking` → `embedding` → `upserting_vectors` [server/src/services/rag/RagIndexService.ts:38-49]().

**Sources:** `server/src/services/rag/RagIndexService.ts`, `server/src/routes/rag.ts`, `client/src/api/knowledge.ts`

---

# Page: RAG Indexing Pipeline

# RAG Indexing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/api/knowledge.ts
- client/src/api/settings.ts
- client/src/components/knowledge/KnowledgeBindingPanel.tsx
- client/src/components/knowledge/KnowledgeDocumentPicker.tsx
- client/src/components/layout/LLMSelectionBootstrap.tsx
- client/src/components/layout/TaskRecoveryContext.tsx
- client/src/lib/textFile.ts
- client/src/pages/knowledge/KnowledgePage.tsx
- client/src/pages/knowledge/components/KnowledgeDocumentDetailDialog.tsx
- client/src/pages/knowledge/components/KnowledgeDocumentsTab.tsx
- client/src/pages/knowledge/components/KnowledgeOpsTab.tsx
- client/src/pages/knowledge/components/knowledgeRagUi.ts
- client/src/pages/settings/SettingsPage.tsx
- docs/wiki/architecture/read-path-performance-boundaries.md
- docs/wiki/rag/knowledge-and-context-assembly.md
- server/src/config/rag.ts
- server/src/routes/rag.ts
- server/src/routes/settings.ts
- server/src/services/knowledge/KnowledgeService.ts
- server/src/services/rag/EmbeddingService.ts
- server/src/services/rag/RagIndexService.ts
- server/src/services/rag/VectorStoreService.ts
- server/src/services/settings/RagSettingsService.ts
- server/tests/knowledgeServiceStatus.test.js
- server/tests/ragJobListing.test.js
- server/tests/routes.test.js

</details>



The RAG (Retrieval-Augmented Generation) Indexing Pipeline is responsible for transforming raw knowledge documents and novel entities into searchable vector representations. It handles the lifecycle of document ingestion, recursive chunking, embedding generation via external providers, and synchronization with the Qdrant vector database.

## Pipeline Architecture

The indexing process is orchestrated by the `RagIndexService`, which coordinates specialized services for embedding and vector storage. The pipeline operates asynchronously using a job-based model to handle large-scale document processing without blocking the main application thread.

### System Overview Diagram

This diagram illustrates the flow from "Natural Language Space" (Source Documents) to "Code Entity Space" (Vector Store).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Novel/World/Chapter Content"]
        B["Knowledge Documents"]
    end

    subgraph "RagIndexService Orchestration"
        C["RagIndexService.loadSourceDocuments()"]
        D["splitRagChunks()"]
        E["RagIndexJob (Database)"]
    end

    subgraph "Code Entity Space"
        F["EmbeddingService.embedTexts()"]
        G["VectorStoreService.upsertPointBatchAdaptive()"]
        H[("Qdrant Collection")]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```
Sources: [server/src/services/rag/RagIndexService.ts:81-84](), [server/src/services/rag/RagIndexService.ts:191-192](), [server/src/services/rag/VectorStoreService.ts:120-125](), [server/src/services/rag/utils.ts:63-63]()

## RagIndexService & Job Lifecycle

The `RagIndexService` manages the state and execution of indexing tasks. Jobs are stored in the `RagIndexJob` table and processed through a series of stages defined in the `RagJobProgressSnapshot`.

### Key Functions
- `enqueueReindex(scope, id, tenantId)`: Entry point to queue new indexing tasks for a specific scope (novel, world, or all) [server/src/services/rag/RagIndexService.ts:446-446]().
- `processJob(jobId)`: The main execution loop that transitions a job through its lifecycle, including loading source documents and calling the embedding provider [server/src/services/rag/RagIndexService.ts:546-546]().
- `updateJobProgress(jobId, progress)`: Persists the current stage (e.g., `chunking`, `embedding`, `upserting_vectors`) and percentage to the database [server/src/services/rag/RagIndexService.ts:122-138]().

### Job Stages
| Stage | Description |
| :--- | :--- |
| `loading_source` | Retrieving text from `Novel`, `World`, or `Chapter` entities via Prisma [server/src/services/rag/RagIndexService.ts:40-40](). |
| `chunking` | Breaking text into manageable pieces based on token budgets and character counts [server/src/services/rag/RagIndexService.ts:41-41](). |
| `embedding` | Calling `EmbeddingService` to generate vectors using providers like OpenAI or SiliconFlow [server/src/services/rag/RagIndexService.ts:42-42](). |
| `upserting_vectors` | Synchronizing vectors to Qdrant with adaptive batching to avoid timeouts [server/src/services/rag/RagIndexService.ts:45-45](). |

Sources: [server/src/services/rag/RagIndexService.ts:37-58](), [server/src/services/rag/RagIndexService.ts:122-138](), [server/src/services/rag/RagIndexService.ts:191-230]()

## Chunking Strategy

The system uses a recursive chunking strategy to ensure that text segments are semantically coherent while remaining within the strict token limits of embedding models.

### Implementation Details
- **Token Estimation**: `estimateTokenCount` uses a heuristic that accounts for CJK (Chinese, Japanese, Korean) characters, treating them as approximately one token per character, while ASCII text is estimated at 4 characters per token [server/src/services/rag/utils.ts:156-166]().
- **Recursive Splitting**: The `splitRagChunks` function first attempts to split by paragraphs (`\n{2,}`), then by sentences. If a unit still exceeds the `effectiveChunkSize`, it performs a hard split with overlap [server/src/services/rag/utils.ts:63-154]().
- **Adaptive Budgeting**: `resolveEmbeddingChunkTokenBudget` calculates a "safe" budget (typically 85% of the model's hard limit) to prevent API rejection due to token estimation errors [server/src/services/rag/embeddingModelLimits.ts:26-35]().

Sources: [server/src/services/rag/utils.ts:63-166](), [server/src/services/rag/embeddingModelLimits.ts:26-35]()

## Embedding & Vector Store Services

### EmbeddingService (OpenAI / SiliconFlow)
The `EmbeddingService` abstracts provider-specific logic and handles network resilience.
- **Adaptive Batching**: The service processes texts in batches defined by `embeddingBatchSize` in settings (default 64) [server/src/services/rag/RagIndexService.ts:159-171]().
- **Retry Logic**: Implements exponential backoff for network errors or rate limits, configured via `embeddingMaxRetries` [server/src/services/settings/RagSettingsService.ts:81-81]().

### VectorStoreService (Qdrant)
The `VectorStoreService` manages the connection to the Qdrant vector database.
- **Collection Management**: `ensureCollection` checks for the existence of the collection and creates it with `Cosine` distance and proper dimensions if missing [server/src/services/rag/VectorStoreService.ts:202-227]().
- **Adaptive Upserting**: If a large batch of vectors causes a timeout in Qdrant, `upsertPointBatchAdaptive` recursively splits the batch into smaller halves until the request succeeds [server/src/services/rag/VectorStoreService.ts:120-166]().

### Data Flow: Embedding to Vector Store

```mermaid
sequenceDiagram
    participant RIS as RagIndexService
    participant ES as EmbeddingService
    participant VSS as VectorStoreService
    participant Q as Qdrant DB

    RIS->>ES: embedTexts(chunks)
    loop Batch Processing
        ES->>ExternalAPI: POST /embeddings (OpenAI/SiliconFlow)
        ExternalAPI-->>ES: vectors[]
    end
    ES-->>RIS: { vectors, provider, model }
    
    RIS->>VSS: ensureCollection(dimension)
    RIS->>VSS: upsertPointBatchAdaptive(points)
    loop Recursive Split on Timeout
        VSS->>Q: PUT /points
        alt Timeout Error
            VSS->>VSS: Split points in half
            VSS->>Q: Retry split batch
        end
    end
```
Sources: [server/src/services/rag/RagIndexService.ts:159-189](), [server/src/services/rag/VectorStoreService.ts:120-166](), [server/src/services/rag/VectorStoreService.ts:202-227]()

## Health Checks & Recall Testing

The pipeline includes built-in monitoring and verification tools accessible via the Knowledge Page.

- **Service Health**: The `getRagHealth` function checks connectivity for both the embedding provider and the Qdrant instance, returning a status payload for the UI [client/src/api/knowledge.ts:54-66]().
- **Recall Testing**: Users can perform "Recall Tests" on specific documents via `testKnowledgeDocumentRecall`. This executes a vector search against the current index to verify that relevant chunks are retrieved with high scores [client/src/api/knowledge.ts:173-182]().
- **Cleanup**: `RagJobCleanupService` provides methods to clear finished jobs (`succeeded`, `failed`, `cancelled`) from the database to maintain performance [server/tests/ragJobListing.test.js:32-33]().

Sources: [client/src/api/knowledge.ts:54-66](), [client/src/api/knowledge.ts:173-182](), [server/tests/ragJobListing.test.js:32-33](), [client/src/pages/knowledge/components/KnowledgeOpsTab.tsx:70-92]()

---

# Page: Creative Hub & Agent System

# Creative Hub & Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/pages/creativeHub/CreativeHubPage.tsx
- client/src/pages/creativeHub/components/CreativeHubTurnSummaryCard.tsx
- client/src/pages/creativeHub/hooks/useCreativeHubRuntime.ts
- client/src/pages/creativeHub/lib/creativeHubSyntheticMessages.ts
- client/src/pages/creativeHub/lib/plannerLabels.ts
- docs/wiki/workflows/quality-debt-attribution.md
- server/src/agents/planner/parser.ts
- server/src/agents/planner/utils.ts
- server/src/agents/runtime/answerComposer.ts
- server/src/agents/tools/bookAnalysisToolSchemas.ts
- server/src/agents/tools/bookAnalysisTools.ts
- server/src/agents/tools/worldToolSchemas.ts
- server/src/agents/tools/worldTools.ts
- server/src/agents/types.ts
- server/src/creativeHub/CreativeHubService.ts
- server/src/creativeHub/creativeHubTurnSummary.ts
- server/src/prompting/prompts/storyWorldSlice/storyWorldSlice.prompts.ts
- server/tests/planner.test.js
- server/tests/runtime.test.js
- shared/types/creativeHub.ts

</details>



The **Creative Hub** is the central conversational interface of the AI Novel Writing Assistant, powered by a multi-agent architecture. Unlike the structured pipelines of the Novel Director, the Creative Hub allows for natural language interaction, diagnostic reasoning, and flexible tool execution. It translates user intent into actionable plans, executes them through a registry of specialized tools, and maintains a collaborative dialogue for novel co-creation.

## System Architecture

The system follows a "Plan-Execute-Compose" lifecycle. When a user sends a message, the **Intent Planner** first identifies the underlying goal and required context. This plan is then handed to the **Agent Runtime**, which orchestrates tool calls (e.g., fetching chapter content, generating world axioms). Finally, the **Answer Composer** generates a grounded response.

### Logic Flow: Natural Language to Code Execution

The following diagram illustrates how a user's natural language request is transformed into specific code entities and executed.

```mermaid
graph TD
    User["User Input (Natural Language)"] --> Parser["parseIntentWithLLM()"]
    
    subgraph "Intent Planner Space"
        Parser --> Intent["StructuredIntent Object"]
        Intent --> Compiler["compileIntentToPlan()"]
        Compiler --> Plan["AgentPlan (Actions + Risk Level)"]
    end

    subgraph "Code Entity Space (Agent Runtime)"
        Plan --> Runtime["AgentRuntime.run()"]
        Runtime --> ToolRegistry["toolRegistry (AgentToolName)"]
        ToolRegistry --> ListNovels["list_novels"]
        ToolRegistry --> CreateNovel["create_novel"]
        ToolRegistry --> ProduceNovel["produce_novel (Macro)"]
        ToolRegistry --> WriteChapter["write_chapter"]
        ToolRegistry --> AuditContinuity["audit_chapter_continuity"]
    end

    subgraph "Response Generation"
        Runtime --> Results["ToolExecutionResult[]"]
        Results --> Composer["composeAssistantMessage()"]
        Composer --> UI["CreativeHubPage (Synthetic Messages)"]
    end

    style Parser stroke-dasharray: 5 5
    style ToolRegistry stroke-width: 2px
```

**Sources:** [server/src/agents/planner/parser.ts:11-23](), [server/src/agents/types.ts:7-57](), [server/src/agents/runtime/answerComposer.ts:1-19](), [server/src/agents/tools/bookAnalysisTools.ts:154-175]()

---

## 6.1 Intent Planner & Compiler

The **Intent Planner** is the "brain" of the conversational system. It uses a specialized LLM prompt (`plannerIntentPrompt`) via `parseIntentWithLLM` to parse raw text into a `StructuredIntent` object. This object captures the identified `AgentIntentName`, confidence scores, and extracted parameters like `chapterSelectors` or `novelTitle`.

The **Compiler** (`compileIntentToPlan`) then maps these intents to a sequence of `PlannedAction` steps. A key feature is the `produce_novel` macro, which expands a single user request into a 10-step production chain including `create_novel`, `generate_world_for_novel`, `generate_novel_characters`, and `queue_pipeline_run`. It also utilizes an `INTENT_ALIAS_MAP` to normalize various user phrasings to standard internal intents.

For details, see [Intent Planner & Compiler](#6.1).

**Sources:** [server/src/agents/planner/parser.ts:11-23](), [server/src/agents/types.ts:109-149](), [server/tests/planner.test.js:198-225](), [server/src/agents/planner/utils.ts:4-62]()

---

## 6.2 Agent Runtime & Tool Registry

The **Agent Runtime** is responsible for the safe execution of the plan. It manages a `toolRegistry` containing over 50 specialized tools categorized by domain. These include `novelTools`, `worldTools` (e.g., `bind_world_to_novel`), and `bookAnalysisTools` (e.g., `audit_chapter_continuity`).

The runtime enforces an **Approval Policy**: high-risk actions trigger an `approval_gate` interrupt. The final output is generated by the `answerComposer`, which constructs "Grounding Facts" from `ToolExecutionResult` summaries to ensure the LLM's response is factually accurate to the database state. For collaborative intents, it uses `composeCollaborativeAnswer` to offer options or ask for missing information.

For details, see [Agent Runtime & Tool Registry](#6.2).

### Agent Tool Interaction Map

| Tool Category | Key Code Entities (AgentToolName) | Purpose |
| :--- | :--- | :--- |
| **Workspace** | `list_novels`, `select_novel_workspace` | Manage active project context. |
| **World** | `bind_world_to_novel`, `list_worlds` | Manage world-novel associations. |
| **Production** | `queue_pipeline_run`, `produce_novel` | Trigger automated writing pipelines. |
| **Analysis** | `audit_chapter_continuity`, `list_book_analyses` | Diagnostic and structural checks. |
| **Inspection** | `get_chapter_content`, `get_novel_context` | Retrieve novel data for grounding. |

**Sources:** [server/src/agents/types.ts:8-68](), [server/src/agents/runtime/answerComposer.ts:36-55](), [server/src/agents/tools/worldTools.ts:63-80](), [server/src/agents/tools/bookAnalysisTools.ts:18-30]()

---

## 6.3 Creative Hub UI

The **Creative Hub UI** (`CreativeHubPage`) provides a specialized chat interface. it uses the `useCreativeHubRuntime` hook to manage the lifecycle of a `CreativeHubThread`, including message history and streaming updates.

The interface supports **Synthetic Messages**, which are non-conversational UI elements injected into the chat stream via `buildRunArtifactMessages`:
- **Turn Summary:** A `creative_hub_turn_summary` card showing the results of an agent's turn.
- **Debug Trace:** A technical log of tool calls (`creative_hub_tool_call`) and results (`creative_hub_tool_result`).
- **Approval Gate:** An interactive prompt for confirming high-risk actions.

The UI also manages **Resource Binding** (`CreativeHubResourceBinding`), ensuring that if a user opens the Hub from a specific novel or world, the context is automatically applied to the session.

For details, see [Creative Hub UI](#6.3).

```mermaid
graph LR
    subgraph "Frontend Components"
        Page["CreativeHubPage.tsx"]
        Runtime["useCreativeHubRuntime.ts"]
        Sidebar["CreativeHubSidebar.tsx"]
        Synth["creativeHubSyntheticMessages.ts"]
    end

    subgraph "Data Binding"
        Params["URLSearchParams (novelId, worldId)"]
        Binding["CreativeHubResourceBinding"]
    end

    subgraph "Message Types"
        Msg["Standard Chat Message"]
        Summary["turn_summary"]
        Trace["debug_trace"]
    end

    Page --> Runtime
    Page --> Sidebar
    Runtime --> Synth
    Params --> Binding
    Binding --> Page
    Synth --> Summary
    Synth --> Trace
```

**Sources:** [client/src/pages/creativeHub/CreativeHubPage.tsx:31-44](), [client/src/pages/creativeHub/lib/creativeHubSyntheticMessages.ts:35-85](), [client/src/pages/creativeHub/lib/creativeHubSyntheticMessages.ts:189-208](), [shared/types/creativeHub.ts]()

---

# Page: Intent Planner & Compiler

# Intent Planner & Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/pages/creativeHub/CreativeHubPage.tsx
- client/src/pages/creativeHub/components/CreativeHubTurnSummaryCard.tsx
- client/src/pages/creativeHub/hooks/useCreativeHubRuntime.ts
- client/src/pages/creativeHub/lib/creativeHubSyntheticMessages.ts
- client/src/pages/creativeHub/lib/plannerLabels.ts
- server/src/agents/approvalPolicy.ts
- server/src/agents/planner/compiler.ts
- server/src/agents/planner/intentPromptSupport.ts
- server/src/agents/planner/parser.ts
- server/src/agents/planner/utils.ts
- server/src/agents/runtime/answerComposer.ts
- server/src/agents/runtime/runtimeHelpers.ts
- server/src/agents/toolRegistry.ts
- server/src/creativeHub/CreativeHubService.ts
- server/src/creativeHub/creativeHubRuntimeHelpers.ts
- server/src/creativeHub/creativeHubTurnSummary.ts
- server/src/prompting/workflows/workflowRegistry.ts
- server/src/services/planner/PlannerService.ts
- server/src/services/planner/plannerContextBlocks.ts
- server/src/services/planner/replanDecision.ts
- server/tests/planner.test.js
- server/tests/plannerContextBlocks.test.js
- server/tests/replanDecision.test.js
- server/tests/runtime.test.js
- server/tests/tools.test.js
- shared/types/creativeHub.ts

</details>



The **Intent Planner & Compiler** is the cognitive engine of the Creative Hub. It is responsible for translating high-level natural language goals from the user into structured, executable execution plans. This subsystem bridges the gap between ambiguous user requests (e.g., "Finish my novel") and discrete system operations (e.g., creating entities, generating outlines, and queuing pipeline runs).

## 1. Intent Parsing Lifecycle

The lifecycle begins when a user submits a goal through the `CreativeHubPage` [client/src/pages/creativeHub/CreativeHubPage.tsx:108-132](). The `AgentRuntime` invokes the planner to interpret the user's message.

### parseIntentWithLLM
This function uses a specialized LLM prompt (`plannerIntentPrompt`) to transform the raw text and conversation history into a `StructuredIntent` object [server/src/agents/planner/parser.ts:11-23](). 

The `StructuredIntent` includes:
*   **intent**: A categorized action name (e.g., `produce_novel`, `write_chapter`) [server/src/agents/types.ts:93]().
*   **confidence**: A numerical score of the LLM's certainty [server/src/agents/types.ts:94]().
*   **chapterSelectors**: Extracted metadata for targeting specific ranges or chapters [server/src/agents/types.ts:113-124]().

### normalizeIntentPayload
Before compilation, the system applies normalization logic to ensure consistency. The `INTENT_ALIAS_MAP` maps various natural language synonyms to a canonical intent [server/src/agents/planner/utils.ts:4-62](). For example, "finish_novel" and "continue_production" are both normalized to `produce_novel` [server/src/agents/planner/utils.ts:6-8]().

**Sources:** [server/src/agents/planner/parser.ts:11-23](), [server/src/agents/planner/utils.ts:4-62](), [client/src/pages/creativeHub/CreativeHubPage.tsx:108-132]()

## 2. Intent to Plan Compilation

The `compileIntentToPlan` function is the core logic that transforms a `StructuredIntent` into an `AgentPlan` [server/src/agents/planner/compiler.ts:30-74]().

### Compilation Workflow
1.  **Context Resolution**: Determines if the plan requires `novel_context` (when a `novelId` is present) or `global_context` [server/src/agents/planner/compiler.ts:33-45]().
2.  **Workflow Mapping**: Calls `resolveWorkflow` to fetch the sequence of tools required for the specific intent [server/src/agents/planner/compiler.ts:47]().
3.  **Action Generation**: Wraps tool calls into `PlannedAction` objects with reasoning and idempotency keys using `toolAction` [server/src/agents/planner/compiler.ts:13-28]().
4.  **Risk Assessment**: Calculates a `riskLevel` ("low", "medium", "high") and sets `requiresApproval` based on the `HIGH_RISK_TOOLS` set [server/src/agents/planner/compiler.ts:6-11](), [server/src/agents/planner/compiler.ts:66-71]().

### Data Flow: Natural Language to Code Entities

The following diagram illustrates how a user request for "Full Production" is decomposed into specific system tool calls defined in the `AgentPlan`.

**Intent Translation Diagram**
```mermaid
graph TD
    UserRequest["'Create Anti Hero Legend and start production'"] -- "parseIntentWithLLM" --> SIntent["StructuredIntent (intent: produce_novel)"]
    SIntent -- "compileIntentToPlan" --> APlan["AgentPlan"]
    
    subgraph "Code Entity Space (Tool Registry)"
        T1["create_novel"]
        T2["generate_world_for_novel"]
        T3["generate_novel_characters"]
        T4["generate_story_bible"]
        T5["generate_novel_outline"]
        T6["generate_structured_outline"]
        T7["sync_chapters_from_structured_outline"]
        T8["queue_pipeline_run"]
    end
    
    APlan --> T1
    APlan --> T2
    APlan --> T3
    APlan --> T4
    APlan --> T5
    APlan --> T6
    APlan --> T7
    APlan --> T8
```

**Sources:** [server/src/agents/planner/compiler.ts:30-74](), [server/tests/planner.test.js:198-225](), [server/src/agents/planner/compiler.ts:6-11]()

## 3. The `produce_novel` Macro Workflow

The `produce_novel` intent is a "macro" that expands into a multi-step production chain. This is the primary entry point for the AI-Director model to take a novel from concept to execution [server/tests/planner.test.js:198-225]().

| Tool | Purpose | Source |
| :--- | :--- | :--- |
| `create_novel` | Initializes the database record | [server/tests/planner.test.js:215]() |
| `generate_world_for_novel` | Creates axioms and setting rules | [server/tests/planner.test.js:216]() |
| `generate_novel_characters` | Populates the cast | [server/tests/planner.test.js:218]() |
| `generate_story_bible` | Consolidates world and character data | [server/tests/planner.test.js:219]() |
| `generate_novel_outline` | Defines the high-level story arc | [server/tests/planner.test.js:220]() |
| `generate_structured_outline` | Decomposes the arc into volumes and chapters | [server/tests/planner.test.js:221]() |
| `sync_chapters_from_structured_outline` | Materializes chapter records in the DB | [server/tests/planner.test.js:222]() |
| `preview_pipeline_run` | Performs a dry-run check | [server/tests/planner.test.js:223]() |
| `queue_pipeline_run` | Triggers the automated writing pipeline | [server/tests/planner.test.js:224]() |

**Sources:** [server/tests/planner.test.js:198-225](), [server/src/agents/planner/utils.ts:4-15]()

## 4. Replan Decision Engine

A critical part of the planning lifecycle is the `ReplanDecision` logic, which determines if the current generation plan needs to be interrupted due to narrative drift or audit failures [server/src/services/planner/replanDecision.ts:25-55]().

The `buildReplanDecision` function evaluates several signals:
*   **overdue_payoff**: When a narrative payoff deadline (chapter order) has passed [server/src/services/planner/replanDecision.ts:136-138]().
*   **blocking_audit**: High-severity issues found by the `AuditService` [server/src/services/planner/replanDecision.ts:142-144]().
*   **next_action_replan**: Explicit signal from the generation state [server/src/services/planner/replanDecision.ts:139-141]().

**Replan Logic Flow**
```mermaid
graph TD
    Input["ReplanDecisionInput (Snapshot, Audit, Ledger)"] --> Signal["pickSignal"]
    Signal -- "overdue_payoff" --> Action["resolveReplanAction"]
    Signal -- "blocking_audit" --> Action
    Action -- "stop_for_replan" --> Recommendation["ReplanRecommendation (recommended: true)"]
    Action -- "local_patch_plan" --> Recommendation
    Recommendation --> Window["resolveWindowMode (forward vs surrounding)"]
    Window --> Final["Affected Chapter Orders"]
```

**Sources:** [server/src/services/planner/replanDecision.ts:134-150](), [server/src/services/planner/replanDecision.ts:179-193](), [server/tests/replanDecision.test.js:45-96]()

## 5. Risk Levels & Approval Gates

The compiler assigns risk levels to prevent accidental data loss or excessive API costs.

*   **Low Risk**: Read-only queries like `list_novels` or `social_opening`. `requiresApproval` is `false` [server/tests/planner.test.js:49-51]().
*   **High Risk**: Actions in `HIGH_RISK_TOOLS` (e.g., `queue_pipeline_run`, `apply_chapter_patch`) always set `requiresApproval` to `true` [server/src/agents/planner/compiler.ts:6-11](), [server/src/agents/planner/compiler.ts:71]().

**Approval Workflow Diagram**
```mermaid
sequenceDiagram
    participant P as PlannerService
    participant R as AgentRuntime
    participant UI as CreativeHubPage
    
    P->>R: AgentPlan (requiresApproval: true)
    R->>UI: Interrupt (waiting_approval)
    UI->>User: Display Approval Gate
    User->>UI: Approve / Reject
    UI->>R: resolveCreativeHubInterrupt
    Note over R: If Approved, execute high-risk tools via RunExecutionService
```

**Sources:** [server/src/agents/planner/compiler.ts:6-11](), [server/src/agents/planner/compiler.ts:71](), [client/src/pages/creativeHub/CreativeHubPage.tsx:10-16](), [server/tests/runtime.test.js:17-33]()

## 6. Answer Composition & Collaborative Guidance

If an intent is ambiguous or requires user input, the `answerComposer` generates a collaborative response instead of executing tools.

*   **Collaboration First**: Intents like `create_novel` or `write_chapter` often trigger a "co-creation" mode if info is missing [server/src/agents/runtime/answerComposer.ts:9-19]().
*   **Guidance Options**: The system can offer specific options (e.g., "3 core setting directions") via `composeCollaborativeAnswer` [server/src/agents/runtime/answerComposer.ts:110-135]().
*   **Grounding Facts**: The assistant's response is grounded in the results of executed tools using `buildGroundingFacts` to ensure accuracy [server/src/agents/runtime/answerComposer.ts:36-55]().

**Sources:** [server/src/agents/runtime/answerComposer.ts:9-19](), [server/src/agents/runtime/answerComposer.ts:36-55](), [server/src/agents/runtime/answerComposer.ts:110-135]()

---

# Page: Agent Runtime & Tool Registry

# Agent Runtime & Tool Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/api/novelDirector.ts
- client/src/components/autoDirector/DirectorRuntimeProjectionCard.tsx
- client/src/pages/novels/components/ChapterExecutionActionPanel.tsx
- client/src/pages/novels/components/chapterExecution.shared.tsx
- docs/wiki/workflows/quality-debt-attribution.md
- server/src/agents/approvalPolicy.ts
- server/src/agents/planner/compiler.ts
- server/src/agents/planner/intentPromptSupport.ts
- server/src/agents/runtime/runtimeHelpers.ts
- server/src/agents/toolRegistry.ts
- server/src/agents/tools/bookAnalysisToolSchemas.ts
- server/src/agents/tools/bookAnalysisTools.ts
- server/src/agents/tools/directorRuntimeToolSchemas.ts
- server/src/agents/tools/directorRuntimeTools.ts
- server/src/agents/tools/worldToolSchemas.ts
- server/src/agents/tools/worldTools.ts
- server/src/agents/types.ts
- server/src/creativeHub/creativeHubRuntimeHelpers.ts
- server/src/prompting/prompts/storyWorldSlice/storyWorldSlice.prompts.ts
- server/src/prompting/workflows/workflowRegistry.ts
- server/src/services/novel/director/runtime/DirectorEventProjectionService.ts
- server/tests/directorEventProjection.test.js
- server/tests/tools.test.js
- shared/types/directorRuntime.ts

</details>



The **Agent Runtime** is the execution engine of the Creative Hub, responsible for transforming a high-level `AgentPlan` into concrete side effects and user-facing responses. It manages the lifecycle of an agent "run," handles tool invocations across multiple domain categories (novel, world, character, knowledge, etc.), enforces approval policies for high-risk actions, and composes final natural language answers based on execution results.

## AgentRuntime & Execution Flow

The `AgentRuntime` class serves as the primary entry point for executing user intents. It orchestrates the transition from the **Planner** (which generates the plan) to the **RunExecutionService** (which executes the tools).

### Key Execution Lifecycle
1.  **Plan Compilation**: The `compileIntentToPlan` function [server/src/agents/planner/compiler.ts:23-67]() converts a `StructuredIntent` [server/src/agents/types.ts:109-149]() into an `AgentPlan` containing a list of `PlannedAction` objects [server/src/agents/types.ts:231-235]().
2.  **Run Initialization**: `AgentRuntime` creates a new `AgentRun` record in the database to track progress, state, and usage [server/src/agents/types.ts:151-166]().
3.  **Tool Execution**: The `RunExecutionService` iterates through the planned `ToolCall` objects [server/src/agents/types.ts:222-229](). If an action requires approval and hasn't been granted, the run enters an `interrupted` state.
4.  **Result Aggregation**: Once tools are executed, results are collected into `ToolExecutionResult` objects [server/src/agents/runtime/runtimeHelpers.ts:11-18]().
5.  **Response Composition**: The `answerComposer` uses these results to generate a final natural language message for the user [server/src/agents/types.ts:206-207]().

### Natural Language to Code Entity Mapping: Execution
The following diagram illustrates how a user's natural language request moves from the intent space into the execution of specific code functions.

Title: Intent to Tool Execution Flow
```mermaid
graph TD
    User["User Message"] -- "parseIntentWithLLM" --> Intent["StructuredIntent (shared/types/agent.ts)"]
    Intent -- "compileIntentToPlan" --> Plan["AgentPlan (shared/types/agent.ts)"]
    
    subgraph "Code Entity Space: Runtime"
        Plan -- "AgentRuntime.run()" --> RES["RunExecutionService"]
        RES -- "executeTool()" --> Registry["toolRegistry (server/src/agents/toolRegistry.ts)"]
        Registry -- "Invoke" --> ToolFn["Tool Implementation Functions"]
    end

    subgraph "Code Entity Space: Tools"
        ToolFn -- "create_novel" --> NovelService["NovelService.create()"]
        ToolFn -- "search_knowledge" --> RagService["RagIndexService.search()"]
        ToolFn -- "run_director_next_step" --> DirectorService["NovelDirectorService.runNextStep()"]
    end
```
Sources: [server/src/agents/planner/compiler.ts:23-67](), [server/src/agents/runtime/runtimeHelpers.ts:11-18](), [server/src/agents/types.ts:109-149](), [server/src/agents/types.ts:222-235]()

---

## Tool Registry & Categories

The `toolRegistry` is a centralized catalog of all capabilities available to the agents. Tools are categorized by domain to maintain modularity. Each tool is defined by an `AgentToolName` [server/src/agents/types.ts:8-68](), a Zod schema for input validation, and an execution function.

| Category | Key Tools | Purpose |
| :--- | :--- | :--- |
| **novelTools** | `create_novel`, `get_novel_context`, `generate_novel_outline` | Core novel lifecycle and metadata management. |
| **worldTools** | `bind_world_to_novel`, `generate_world_for_novel`, `list_worlds` | Managing setting axioms and world-novel relationships [server/src/agents/tools/worldTools.ts:1-10](). |
| **characterTools** | `generate_novel_characters`, `get_character_states`, `list_base_characters` | Managing character casts and their current states. |
| **knowledgeTools**| `search_knowledge`, `list_knowledge_documents` | Interfacing with the RAG system for factual retrieval. |
| **directorTools** | `run_director_next_step`, `analyze_director_workspace`, `get_director_run_status` | Orchestrating the Auto-Director pipeline [server/src/agents/tools/directorRuntimeTools.ts:8-12](). |
| **formulaTools** | `list_writing_formulas`, `get_writing_formula_detail` | Accessing narrative templates and style rules. |

### Tool Implementation Mapping
Title: Tool Registry to Service Mapping
```mermaid
graph LR
    subgraph "Registry (toolRegistry.ts)"
        T1["'create_novel'"]
        T2["'search_knowledge'"]
        T3["'list_worlds'"]
        T4["'run_director_next_step'"]
        T5["'audit_chapter_continuity'"]
    end

    subgraph "Service Layer (Code Entities)"
        S1["NovelService.ts"]
        S2["RagIndexService.ts"]
        S3["WorldService.ts"]
        S4["NovelDirectorService.ts"]
        S5["BookAnalysisTools.ts"]
    end

    T1 --> S1
    T2 --> S2
    T3 --> S3
    T4 --> S4
    T5 --> S5
```
Sources: [server/src/agents/types.ts:8-68](), [server/src/agents/tools/directorRuntimeTools.ts:8-54](), [server/src/agents/tools/bookAnalysisTools.ts:154-180]()

---

## Approval Policy

To ensure safety and user control, the system implements an **Approval Policy**. High-risk actions (e.g., those that overwrite user content or start expensive long-running processes) are flagged during the planning phase.

- **Risk Levels**: Actions are classified as `low`, `medium`, or `high` risk [server/src/agents/planner/compiler.ts:59-63]().
- **Approval Gates**: If `requiresApproval` is true, the `RunExecutionService` will pause execution and issue an `onApprovalRequired` callback [server/src/agents/types.ts:187-193]().
- **Satisfied States**: A tool call only executes if `approvalSatisfied` is true or if the tool is considered "safe" (read-only) [server/src/agents/types.ts:228-229]().
- **Director Policy Integration**: The `switch_director_policy` tool allows agents to adjust the automation level (e.g., `suggest_only` vs `auto_safe_scope`) [server/src/agents/tools/directorRuntimeTools.ts:24-26]().

Sources: [server/src/agents/planner/compiler.ts:59-66](), [server/src/agents/types.ts:187-194](), [server/src/agents/tools/directorRuntimeTools.ts:24-41]()

---

## Answer Composition & Response Generation

The `answerComposer` is responsible for the final "Natural Language Space" output. It synthesizes tool results into a coherent narrative, often using grounding facts from the environment.

### Collaboration-First Logic
For intents like `create_novel` or `produce_novel`, the composer prioritizes a "co-creation" tone. If critical information is missing, the agent is instructed to ask follow-up questions or offer options rather than failing.

### Key Composition Entities
- **`DirectorEventProjectionService`**: Used to transform complex runtime snapshots [shared/types/directorRuntime.ts:102-112]() into human-readable headlines like "步骤完成：生成书级规划资产" [server/src/services/novel/director/runtime/DirectorEventProjectionService.ts:108-130]().
- **`buildStatusOutput`**: Formats the `DirectorRuntimeProjection` [shared/types/directorRuntime.ts:5-15]() into a structured summary including `headline`, `detail`, and `nextActionLabel` [server/src/agents/tools/directorRuntimeTools.ts:170-193]().
- **`summarizeOutput`**: A utility that converts specific tool results (e.g., `list_novels`) into human-readable sentences [server/src/agents/runtime/runtimeHelpers.ts:82-160]().

### Visualizing Progress
In the UI, these composed answers are often accompanied by `DirectorRuntimeProjectionCard` components, which display `visibleRiskBadges` (e.g., "已暂存质量债") and `progressSummary` derived from the tool outputs [client/src/components/autoDirector/DirectorRuntimeProjectionCard.tsx:139-160]().

Sources: [server/src/services/novel/director/runtime/DirectorEventProjectionService.ts:108-130](), [server/src/agents/tools/directorRuntimeTools.ts:170-193](), [client/src/components/autoDirector/DirectorRuntimeProjectionCard.tsx:139-160](), [shared/types/directorRuntime.ts:192-210]()

---

# Page: Creative Hub UI

# Creative Hub UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/pages/creativeHub/CreativeHubPage.tsx
- client/src/pages/creativeHub/components/CreativeHubTurnSummaryCard.tsx
- client/src/pages/creativeHub/hooks/useCreativeHubRuntime.ts
- client/src/pages/creativeHub/lib/creativeHubSyntheticMessages.ts
- client/src/pages/creativeHub/lib/plannerLabels.ts
- server/src/agents/planner/parser.ts
- server/src/agents/planner/utils.ts
- server/src/agents/runtime/answerComposer.ts
- server/src/creativeHub/CreativeHubService.ts
- server/src/creativeHub/creativeHubTurnSummary.ts
- server/tests/planner.test.js
- server/tests/runtime.test.js
- shared/types/creativeHub.ts

</details>



The **Creative Hub UI** is the conversational command center of the AI Novel Writing Assistant. It provides a unified interface where users can interact with an AI Agent to perform complex tasks across the entire novel lifecycle—from brainstorming settings to executing full production pipelines. It bridges the gap between natural language intent and discrete system actions (tools).

## Overview and Purpose

The Creative Hub is designed as a "Collaborative Workspace" rather than a simple chatbot. It maintains stateful conversations (Threads) and allows for **Resource Binding**, where specific entities (Novels, Worlds, Characters) are attached to the context of the conversation.

Key capabilities include:
*   **Intent Planning**: Translating user goals into structured plans via `parseIntentWithLLM` [server/src/agents/planner/parser.ts:11-23]().
*   **Synthetic Messaging**: Displaying system-level events (tool calls, summaries, traces) as interactive UI components within the chat stream [client/src/pages/creativeHub/lib/creativeHubSyntheticMessages.ts:35-85]().
*   **Interrupt Handling**: Managing "Approval Gates" for high-risk actions like starting expensive generation jobs or applying content changes [client/src/pages/creativeHub/hooks/useCreativeHubRuntime.ts:60-68]().

## System Architecture

The Creative Hub UI follows a layered architecture connecting the React frontend to the Agentic backend.

### Natural Language to Code Entity Mapping

The following diagram illustrates how user input is transformed into executable code entities.

**Diagram: Intent to Execution Flow**
```mermaid
graph TD
    User["User Input (Goal)"] -- "streamCreativeHubRun()" --> Hook["useCreativeHubRuntime.ts"]
    Hook -- "POST /threads/:id/runs" --> API["api/creativeHub.ts"]
    
    subgraph "Natural Language Space"
        User
    end

    subgraph "Code Entity Space"
        API -- "parseIntentWithLLM()" --> Intent["StructuredIntent (agents/types.ts)"]
        Intent -- "compileIntentToPlan()" --> Plan["AgentPlan (shared/types/agent.ts)"]
        Plan -- "RunExecutionService" --> Steps["AgentStep[] (Prisma)"]
    end

    Steps -- "stream callback" --> Frames["CreativeHubStreamFrame"]
    Frames -- "buildRunArtifactMessages()" --> UI["Synthetic Messages (UI)"]
```
Sources: [client/src/pages/creativeHub/hooks/useCreativeHubRuntime.ts:196-208](), [server/src/agents/planner/parser.ts:11-23](), [client/src/pages/creativeHub/lib/creativeHubSyntheticMessages.ts:102-118](), [server/src/agents/planner/compiler.js:7-30]().

## Frontend Components and Hooks

### CreativeHubPage
The entry point for the hub. It manages search parameters for resource binding and initializes the conversation state.
*   **Resource Binding**: It extracts entity IDs (novel, world, chapter, etc.) from the URL via `buildBindingsFromSearch` [client/src/pages/creativeHub/CreativeHubPage.tsx:31-44]().
*   **Thread Management**: Handles the creation and switching of conversation threads using `createThreadMutation` and `activeThreadId` state [client/src/pages/creativeHub/CreativeHubPage.tsx:112-178]().

### useCreativeHubRuntime
A custom hook that integrates with `@assistant-ui/react-langgraph` to manage the message stream. It processes `CreativeHubStreamFrame` events from the server and converts them into UI-renderable messages.
*   **Stream Processing**: It uses `streamCreativeHubRun` to communicate with the backend and handles events like `creative_hub/tool_call` and `creative_hub/run_status` [client/src/pages/creativeHub/hooks/useCreativeHubRuntime.ts:196-228]().
*   **State Merging**: It uses `mergeDisplayMessages` to combine standard chat messages with synthetic system traces and summaries [client/src/pages/creativeHub/lib/creativeHubSyntheticMessages.ts:120-156]().

### CreativeHubSidebar
Provides navigation and context management, including the `CreativeHubThreadList` for historical conversations and entity binding displays [client/src/pages/creativeHub/CreativeHubPage.tsx:23-24]().

Sources: [client/src/pages/creativeHub/CreativeHubPage.tsx:1-178](), [client/src/pages/creativeHub/hooks/useCreativeHubRuntime.ts:1-228](), [client/src/pages/creativeHub/lib/creativeHubSyntheticMessages.ts:120-156]().

## Synthetic Messages and Traces

To maintain transparency, the UI renders "Synthetic Messages" that provide visibility into the Agent's internal logic.

| Message Type | Code Identifier | Purpose |
| :--- | :--- | :--- |
| **Turn Summary** | `creative_hub_turn_summary` | A high-level recap of the agent's actions, impact, and suggestions for next steps [client/src/pages/creativeHub/lib/creativeHubSyntheticMessages.ts:35-55](). |
| **Debug Trace** | `creative_hub_debug_trace` | A technical log of tool calls, results, and status changes [client/src/pages/creativeHub/lib/creativeHubSyntheticMessages.ts:57-85](). |
| **Approval Gate** | `creative_hub/interrupt` | A blocking UI element requiring user "Approve" or "Reject" [client/src/pages/creativeHub/hooks/useCreativeHubRuntime.ts:60-68](). |

### Turn Summary Generation
The `buildCreativeHubTurnSummary` function aggregates data from the planner and execution results to create a structured overview, including `intentSummary`, `actionSummary`, and `nextSuggestion` [server/src/creativeHub/creativeHubTurnSummary.ts:113-196]().

Sources: [client/src/pages/creativeHub/lib/creativeHubSyntheticMessages.ts:35-85](), [server/src/creativeHub/creativeHubTurnSummary.ts:219-245](), [client/src/pages/creativeHub/components/CreativeHubTurnSummaryCard.tsx:37-85]().

## Intent Planning and Tool Mapping

The Planner uses LLMs to parse the user's `goal` into a `StructuredIntent`.

**Table: Intent Mapping Examples**
| User Input | Detected Intent | Target Tool(s) |
| :--- | :--- | :--- |
| "What happened in Ch 1-2?" | `query_chapter_content` | `summarize_chapter_range` [server/tests/planner.test.js:7-30]() |
| "Create novel X" | `create_novel` | `create_novel` [server/tests/planner.test.js:119-135]() |
| "Start full production" | `produce_novel` | Chain: `create_novel` -> `generate_world` -> `generate_story_bible` -> ... [server/tests/planner.test.js:198-225]() |
| "List my worlds" | `list_worlds` | `list_worlds` [server/tests/planner.test.js:87-101]() |

**Diagram: Tool Reasoning Mapping**
```mermaid
graph LR
    subgraph "UI Layer"
        Input["User: 'Create Anti Hero Legend'"]
    end

    subgraph "Planner (parser.ts / compiler.js)"
        Intent["Intent: create_novel"]
        Plan["AgentPlan"]
    end

    subgraph "Tool Registry"
        Tool["tool: 'create_novel'"]
        InputParams["input: { title: 'Anti Hero Legend' }"]
    end

    Input --> Intent
    Intent -- "compileIntentToPlan()" --> Plan
    Plan -- "actions" --> Tool
    Tool --> InputParams
```
Sources: [server/src/agents/planner/parser.ts:11-23](), [server/src/agents/planner/utils.ts:4-62](), [server/tests/planner.test.js:119-135]().

## Data Flow: Message Streaming

The Hub uses Server-Sent Events (SSE) via `streamCreativeHubRun` to provide a real-time experience.

1.  **Request**: Client sends `messages`, `checkpointId`, and `resourceBindings` [client/src/pages/creativeHub/hooks/useCreativeHubRuntime.ts:196-208]().
2.  **Execution**: The backend `AgentRuntime` executes the plan.
3.  **Streaming**: Frames are emitted for UI updates:
    *   `creative_hub/tool_call`: Triggers a debug entry showing tool input [client/src/pages/creativeHub/lib/creativeHubSyntheticMessages.ts:189-207]().
    *   `creative_hub/tool_result`: Updates the entry with success/failure and output summary [client/src/pages/creativeHub/lib/creativeHubSyntheticMessages.ts:209-228]().
    *   `creative_hub/turn_summary`: Emitted at the end of a turn to provide the final recap [client/src/pages/creativeHub/lib/creativeHubSyntheticMessages.ts:163-165]().
4.  **Response Composition**: `composeAssistantMessage` (using `answerComposer.ts`) generates the final text response based on grounding facts from tool results [server/src/agents/runtime/answerComposer.ts:36-55]().

Sources: [client/src/pages/creativeHub/hooks/useCreativeHubRuntime.ts:188-245](), [client/src/pages/creativeHub/lib/creativeHubSyntheticMessages.ts:158-245](), [server/src/agents/runtime/answerComposer.ts:1-135]().

---

# Page: Supporting Modules

# Supporting Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/api/styleEngine.ts
- client/src/pages/antiAiRules/AntiAiRulesPage.tsx
- client/src/pages/bookAnalysis/BookAnalysisPage.tsx
- client/src/pages/bookAnalysis/bookAnalysis.types.ts
- client/src/pages/bookAnalysis/bookAnalysis.utils.ts
- client/src/pages/bookAnalysis/components/BookAnalysisDetailPanel.tsx
- client/src/pages/bookAnalysis/components/BookAnalysisSectionCard.tsx
- client/src/pages/bookAnalysis/components/BookAnalysisSidebar.tsx
- client/src/pages/bookAnalysis/hooks/bookAnalysisWorkspace.types.ts
- client/src/pages/bookAnalysis/hooks/useBookAnalysisWorkspace.ts
- client/src/pages/writingFormula/WritingFormulaPage.tsx
- client/src/pages/writingFormula/components/WritingFormulaEditorPanel.tsx
- client/src/pages/writingFormula/components/WritingFormulaSidebar.tsx
- client/src/pages/writingFormula/writingFormula.utils.ts
- server/src/prompting/prompts/style/style.promptSchemas.ts
- server/src/prompting/prompts/style/style.prompts.ts
- server/src/routes/styleEngine.ts
- server/src/routes/styleEngineExtraction.ts
- server/src/services/styleEngine/AntiAiRuleService.ts
- server/src/services/styleEngine/StyleProfileService.ts
- server/src/services/styleEngine/helpers.ts
- server/tests/style-engine.test.js
- shared/types/styleEngine.ts

</details>



Supporting modules provide the creative foundation and structural constraints necessary for the AI Director and Pipeline to generate high-quality, consistent narrative content. These auxiliary systems manage long-term assets like world rules, character traits, and stylistic preferences that persist across multiple volumes and chapters.

## System Relationship Overview

The following diagram illustrates how supporting modules interface with the core novel generation flow and the data layer.

**Supporting Module Integration Map**
```mermaid
graph TD
    subgraph "Creative Foundation (Code Entity Space)"
        WM["WorldService / NovelWorldSliceService"]
        CS["CharacterPreparationService / CharacterLibrary"]
        SE["StyleProfileService / StyleBindingService"]
        GM["GenreService / StoryModeService"]
    end

    subgraph "Core Generation Pipeline"
        DP["NovelDirectorService"]
        CR["ChapterRuntimeCoordinator"]
    end

    subgraph "Data Persistence (Prisma)"
        DB[("prisma.styleProfile / prisma.antiAiRule")]
    end

    WM -->|Context Injection| DP
    CS -->|Cast Constraints| CR
    SE -->|StyleContract / AntiAi| CR
    GM -->|Structural Logic| DP
    
    WM & CS & SE & GM <--> DB
```
**Sources:** [server/src/routes/styleEngine.ts:7-14](), [server/tests/style-engine.test.js:5-15](), [shared/types/styleEngine.ts:99-107]()

---

## 7.1 World Building
The World Building module manages the physical and metaphysical rules of the story universe. It utilizes `WorldService` to define axioms and layered generation (e.g., geography, magic systems, history). The `NovelWorldSliceService` handles "slices" of the world relevant to specific novels, ensuring consistency while allowing for local overrides.

*   **Key Components:** `WorldService`, `NovelWorldSliceService`, `WorldWorkspace` (UI).
*   **For details, see [World Building](#7.1).**

---

## 7.2 Character System
The Character System acts as a central repository for all story participants. It goes beyond simple metadata by using `CharacterPreparationService` to enforce quality gates (like preventing abstract names) and `CharacterDynamicsService` to track evolving relationships (`RelationState`) and timelines.

*   **Key Components:** `CharacterLibrary`, `CharacterPreparationService`, `NovelCharacterPanel`.
*   **For details, see [Character System](#7.2).**

---

## 7.3 Style Engine & Writing Formula
This module governs the "voice" of the AI. It allows users to extract styles from existing text via `StyleDetectionService` [server/src/routes/styleEngine.ts:21]() and apply them through `StyleProfile` objects. The `StyleBindingService` [server/tests/style-engine.test.js:9]() manages how these profiles are associated with novels or specific tasks. The `StyleCompiler` [server/tests/style-engine.test.js:5]() assembles these rules into a `StyleContract` used by the LLM prompts [shared/types/styleEngine.ts:99-107]().

*   **Key Components:** `StyleProfileService`, `StyleRewriteService`, `AntiAiRuleService`, `WritingFormulaPage` [client/src/pages/writingFormula/WritingFormulaPage.tsx:50]().
*   **For details, see [Style Engine & Writing Formula](#7.3).**

**Sources:** [server/src/routes/styleEngine.ts:16-23](), [shared/types/styleEngine.ts:249-260](), [server/src/prompting/prompts/style/style.prompts.ts:92-100]()

---

## 7.4 Book Analysis
The Book Analysis module uses a CQRS pattern to deconstruct existing works into actionable insights. It breaks down documents into eight key sections (e.g., `plot_structure`, `character_system`, `style_technique`) and can publish these findings to Novel Knowledge or use them to generate new `StyleProfile` assets [client/src/api/styleEngine.ts:143-152]().

*   **Key Components:** `BookAnalysisService`, `BookAnalysisPage` [client/src/pages/bookAnalysis/BookAnalysisPage.tsx:6](), `BookAnalysisDetailPanel` [client/src/pages/bookAnalysis/components/BookAnalysisDetailPanel.tsx:61]().
*   **For details, see [Book Analysis](#7.4).**

**Sources:** [client/src/pages/bookAnalysis/hooks/useBookAnalysisWorkspace.ts:39-63](), [shared/types/bookAnalysis.ts:1-20]() (implied by imports in [client/src/pages/bookAnalysis/hooks/bookAnalysisWorkspace.types.ts:1-9]())

---

## 7.5 Story Modes & Genres
This module provides the structural taxonomy for the assistant. `GenreService` manages a hierarchical tree of genres, while `StoryModeService` defines the `StoryModeProfile`—a set of constraints including `coreDrive`, `conflictCeiling`, and `mandatorySignals` that guide the LLM's plotting logic.

*   **Key Components:** `GenreManagementPage`, `StoryModeManagementPage`.
*   **For details, see [Story Modes & Genres](#7.5).**

---

## Technical Mapping: Style & Analysis Entities

The following table maps style and analysis modules to their primary code entry points and data models.

| Module | Primary Service | Frontend Entry Point | Prisma Model |
| :--- | :--- | :--- | :--- |
| **Style Engine** | `StyleProfileService` [server/src/routes/styleEngine.ts:12]() | `WritingFormulaPage.tsx` [client/src/pages/writingFormula/WritingFormulaPage.tsx:50]() | `StyleProfile`, `StyleBinding` |
| **Anti-AI Rules** | `AntiAiRuleService` [server/src/routes/styleEngine.ts:18]() | `AntiAiRulesPage.tsx` [client/src/pages/antiAiRules/AntiAiRulesPage.tsx:35]() | `AntiAiRule` |
| **Book Analysis** | `BookAnalysisService` | `BookAnalysisPage.tsx` [client/src/pages/bookAnalysis/BookAnalysisPage.tsx:6]() | `BookAnalysis`, `BookAnalysisSection` |
| **Extraction** | `StyleExtractionTaskService` [server/tests/style-engine.test.js:8]() | `WritingFormulaCreateDialog.tsx` | `Task` (type: style_extraction) |

**Sources:** [server/src/routes/styleEngine.ts:16-23](), [client/src/api/styleEngine.ts:21-46](), [client/src/pages/bookAnalysis/hooks/bookAnalysisWorkspace.types.ts:32-54]()

---

# Page: World Building

# World Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/wiki/workflows/quality-debt-attribution.md
- server/src/agents/tools/bookAnalysisToolSchemas.ts
- server/src/agents/tools/bookAnalysisTools.ts
- server/src/agents/tools/worldToolSchemas.ts
- server/src/agents/tools/worldTools.ts
- server/src/agents/types.ts
- server/src/prompting/prompts/storyWorldSlice/storyWorldSlice.prompts.ts

</details>



The World Building system provides a multi-layered, structured framework for creating and maintaining fictional settings. It transitions from high-level "Axioms" (core rules) to detailed "Layers" (geography, culture, etc.), ensuring consistency through automated audits and providing a "Slice" of this data to the Novel Director during the writing process.

## WorldService & Core Architecture

`WorldService` is the primary orchestrator for world-related operations, including lifecycle management, layered generation, and synchronization with RAG (Retrieval-Augmented Generation) indexes [server/src/services/world/WorldService.ts:78-100](). It utilizes a modular internal architecture where specific logic is delegated to specialized sub-services.

### Layered Generation Flow
World building follows a strict order defined by `WORLD_LAYER_ORDER` [server/src/services/world/WorldService.ts:13](). Generation typically flows from the **Foundation** (Axioms and Background) through **Power** (Magic/Tech), **Society**, **Culture**, **History**, and finally **Conflict** [server/src/routes/world.ts:51-54]().

**Key Functions:**
*   `createWorld`: Initializes a world, seeds its structure, and manages initial Knowledge Base bindings [server/src/services/world/WorldService.ts:105-179]().
*   `buildWorldLayerGeneration`: Handles the LLM-driven expansion of specific world dimensions based on the existing foundation [server/src/services/world/WorldService.ts:37]().
*   `checkWorldConsistency`: Invokes the improvement service to find contradictions between different world layers [server/src/services/world/WorldService.ts:33]().

### System Architecture Diagram

This diagram maps the logical world-building phases to the internal service functions and data structures.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Inspiration/Prompt"]
        B["World Axioms (Core Rules)"]
        C["World Layers (Detail)"]
    end

    subgraph "Code Entity Space (WorldService)"
        direction TB
        D["analyzeWorldInspiration()"]
        E["buildStructuredRulesFromAxiomTexts()"]
        F["buildWorldLayerGeneration()"]
        G["checkWorldConsistency()"]
        
        subgraph "Data Structures"
            H["WorldStructuredData"]
            I["WorldConsistencyReport"]
        end
    end

    A --> D
    D --> B
    B --> E
    E --> H
    H --> F
    F --> C
    C --> G
    G --> I
```
Sources: [server/src/services/world/WorldService.ts:15-51](), [server/src/services/world/WorldService.ts:101-103](), [shared/types/world.ts:1-15]()

## World Structure & Axioms

The system enforces a structured data model to prevent "hallucination drift" in long-running projects.

### Axioms
Axioms are the non-negotiable rules of the world. `WorldService` uses `worldAxiomSuggestionPrompt` to help users brainstorm these constraints [server/src/services/world/WorldService.ts:12](). Once defined, they are converted into structured rules using `buildStructuredRulesFromAxiomTexts` [server/src/services/world/WorldService.ts:17]().

### Layered Structure
The world is stored in a `WorldStructuredData` object, which includes:
*   **Profile:** Name, type, and summary.
*   **Rules:** Derived from axioms [server/src/prompting/prompts/storyWorldSlice/storyWorldSlice.prompts.ts:37-50]().
*   **Forces & Locations:** Entity-based definitions [server/src/prompting/prompts/storyWorldSlice/storyWorldSlice.prompts.ts:52-83]().
*   **Relations:** A graph of how factions and locations interact [server/src/routes/world.ts:228-233]().

### Visualization
The `buildWorldVisualizationPayload` function transforms the structured world data into a graph-ready format, including a `factionGraph` (nodes/edges) and a `geographyMap` [server/src/services/world/worldVisualization.ts:27-45](). It uses `FACTION_TYPE_ALIASES` to categorize entities like "states", "organizations", and "races" for the UI [server/src/services/world/worldVisualization.ts:53-88]().

Sources: [server/src/services/world/WorldService.ts:15-26](), [server/src/services/world/worldVisualization.ts:10-45](), [server/src/routes/world.ts:228-233](), [server/src/prompting/prompts/storyWorldSlice/storyWorldSlice.prompts.ts:37-83]()

## NovelWorldSliceService

While a World can be massive, the AI writer only needs a relevant "Slice" for the current chapter. `NovelWorldSliceService` manages this extraction and detects when the slice has become "stale" relative to the master World data.

### Staleness & Overrides
*   **Staleness Detection:** The service tracks the `updatedAt` timestamps of the parent World. If the World is updated, the Novel's slice is marked as stale [server/src/services/world/worldServiceShared.ts:67]().
*   **Overrides:** Users can define `storyWorldSliceOverrides` to customize how world elements appear specifically in one novel without changing the global World definition [server/src/routes/novelWorldSliceRoutes.ts:5-6]().
*   **Rebuilding Slices:** The `rebuildStoryWorldSlice` tool allows the AI to refresh the slice based on new story inputs [server/src/agents/tools/worldTools.ts:12-13]().

### Data Flow: World to Novel

```mermaid
graph LR
    subgraph "World Repository"
        W["Prisma.World"]
        WS["WorldService"]
    end

    subgraph "Novel Context"
        NS["NovelWorldSliceService"]
        SLC["WorldSlice (JSON)"]
        OVR["Slice Overrides"]
    end

    subgraph "Execution"
        DIR["NovelDirectorService"]
        SWP["storyWorldSlicePrompt"]
    end

    W -- "getWorldStructure()" --> WS
    WS -- "Extraction" --> NS
    NS -- "Apply Overrides" --> SLC
    OVR -.-> SLC
    SLC -- "Context Injection" --> DIR
    SLC -- "Prompt Input" --> SWP
```
Sources: [server/src/routes/novelWorldSliceRoutes.ts:32-58](), [server/src/services/novel/NovelService.ts:30-35](), [server/src/services/world/WorldService.ts:48-50](), [server/src/prompting/prompts/storyWorldSlice/storyWorldSlice.prompts.ts:85-157]()

## Agent Tools for World Building

The Agent system interacts with the World module through specialized tools defined in `worldTools.ts` [server/src/agents/tools/worldTools.ts:22-24]().

| Tool Name | Action Type | Description |
| :--- | :--- | :--- |
| `list_worlds` | `read` | Lists global world resources [server/src/agents/tools/worldTools.ts:25-62](). |
| `bind_world_to_novel` | `mutate` | Associates a specific world with a novel [server/src/agents/tools/worldTools.ts:63-137](). |
| `unbind_world_from_novel` | `mutate` | Removes world association [server/src/agents/tools/worldTools.ts:138-197](). |
| `get_world_detail` | `read` | Fetches structure, version, and conflict counts [server/src/agents/tools/worldTools.ts:198-221](). |
| `rebuild_story_world_slice`| `mutate` | Updates the novel-specific world slice [server/src/agents/tools/worldToolSchemas.ts:93-105](). |

Sources: [server/src/agents/tools/worldTools.ts:1-221](), [server/src/agents/tools/worldToolSchemas.ts:1-106]()

## World Workspace UI

The `WorldWorkspace.tsx` component serves as the command center for world building [client/src/pages/worlds/WorldWorkspace.tsx:56]().

### Key Tabs & Functionality
*   **Overview Tab:** General metadata and summary [client/src/pages/worlds/WorldWorkspace.tsx:47]().
*   **Axioms Card:** Interface for `suggestWorldAxioms` and `updateWorldAxioms` [client/src/pages/worlds/WorldWorkspace.tsx:43]().
*   **Layers Tab:** Manages the sequential generation of world dimensions (Foundation -> Power -> Society, etc.) [client/src/pages/worlds/WorldWorkspace.tsx:46]().
*   **Structure Tab:** Detailed editing of the `WorldStructuredData` [client/src/pages/worlds/WorldWorkspace.tsx:48]().
*   **Consistency Tab:** Displays reports from `checkWorldConsistency` and allows users to "ignore" or "resolve" detected contradictions [client/src/pages/worlds/WorldWorkspace.tsx:44]().

### State Management
The workspace uses `useQuery` to fetch world details and `useMutation` for all AI-driven generation tasks [client/src/pages/worlds/WorldWorkspace.tsx:79-116](). It tracks `layerDrafts` locally before they are committed to the database via `saveLayerMutation` [client/src/pages/worlds/WorldWorkspace.tsx:62, 166-169]().

Sources: [client/src/pages/worlds/WorldWorkspace.tsx:42-54](), [client/src/pages/worlds/WorldWorkspace.tsx:150-170](), [client/src/api/world.ts:108-151]()

## API Surface

The World Building module is exposed via several specialized routes in `server/src/routes/world.ts`:

| Route | Method | Description |
| :--- | :--- | :--- |
| `/worlds` | `GET` | Lists all worlds [server/src/routes/world.ts:335]() |
| `/worlds/:id/axioms/suggest` | `POST` | Generates suggested axioms via LLM [server/src/routes/world.ts:436]() |
| `/worlds/:id/layers/:layerKey/generate` | `POST` | Triggers generation for a specific world layer [server/src/routes/world.ts:474]() |
| `/worlds/:id/consistency/check` | `POST` | Runs the consistency audit engine [server/src/routes/world.ts:546]() |
| `/worlds/:id/structure/backfill` | `POST` | Synchronizes legacy text fields into structured JSON [server/src/routes/world.ts:742]() |

Sources: [server/src/routes/world.ts:330-750]()

---

# Page: Character System

# Character System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/api/character.ts
- client/src/api/novel/characters.ts
- client/src/pages/characters/CharacterLibrary.tsx
- client/src/pages/characters/components/CharacterCard.tsx
- client/src/pages/characters/components/CharacterEditDialog.tsx
- client/src/pages/novels/components/CharacterAssetWorkspace.tsx
- client/src/pages/novels/components/CharacterCastOptionsSection.tsx
- client/src/pages/novels/components/NovelCharacterPanel.tsx
- client/src/pages/novels/hooks/useNovelCharacterMutations.ts
- client/src/store/chatStore.ts
- server/src/modules/export/http/novelExport.ts
- server/src/modules/novel/characters/http/novelCharacterDynamicsRoutes.ts
- server/src/modules/novel/characters/http/novelCharacterPreparationRoutes.ts
- server/src/modules/novel/characters/http/novelCharacterResourceRoutes.ts
- server/src/modules/novel/characters/http/novelCharacterSyncRoutes.ts
- server/src/modules/novel/characters/http/novelCharacterVisibleProfileRoutes.ts
- server/src/modules/novel/characters/http/novelSnapshotCharacterRoutes.ts
- server/src/modules/novel/planning/http/novelPlanningRoutes.ts
- server/src/prompting/prompts/novel/characterPreparation.contextBlocks.ts
- server/src/prompting/prompts/novel/characterPreparation.promptSchemas.ts
- server/src/prompting/prompts/novel/characterPreparation.prompts.ts
- server/src/routes/character.ts
- server/src/services/character/characterGenerate.ts
- server/src/services/character/characterGenerateReference.ts
- server/src/services/novel/characterPrep/CharacterPreparationService.ts
- server/src/services/novel/characterPrep/characterCastGeneration.ts
- server/src/services/novel/characterPrep/characterCastQuality.ts
- server/src/services/novel/characterPrep/characterPreparationSupplemental.ts
- server/src/services/novel/characterProfile/CharacterVisibleProfileService.ts
- server/tests/characterCastQuality.test.js
- server/tests/characterVisibleProfile.test.js
- server/tests/novelCharacterGenderRoutes.test.js
- server/tests/novelDirectorCharacterGate.test.js
- shared/types/novelCharacter.ts

</details>



The Character System is a multi-layered framework designed to manage the lifecycle of characters from initial conceptualization to detailed behavioral modeling. It bridges the gap between high-level story ideas and concrete, actionable character assets used by the LLM during chapter generation.

## 1. Character Library & Base Characters

The Character Library serves as a global repository for "Base Characters" that can be reused across different novels or worlds.

*   **Data Model**: Base characters are persisted via the `BaseCharacter` Prisma model, containing fields for personality, background, development arcs, and appearance [server/src/routes/character.ts:23-35]().
*   **AI Generation**: Characters can be generated from natural language descriptions using `generateBaseCharacterFromAI` [server/src/services/character/characterGenerate.ts:170](). This involves a two-stage pipeline:
    1.  **Skeleton Generation**: `baseCharacterSkeletonPrompt` creates the core persona and drive [server/src/services/character/characterGenerate.ts:153-168]().
    2.  **Final Detail**: `baseCharacterFinalPrompt` expands the skeleton into a full profile [server/src/services/character/characterGenerate.ts:169-182]().
*   **Image Management**: Each character can have multiple image assets. Users can set a "Primary Image" which is then used as the visual anchor for the character [client/src/pages/characters/CharacterLibrary.tsx:47-58]().
*   **Revision & Sync**: The `characterLibrarySyncService` tracks revisions of base characters and manages proposals to update characters in specific novels when the base setting changes [server/src/routes/character.ts:137-142]().

**Sources**: [server/src/routes/character.ts](), [server/src/services/character/characterGenerate.ts](), [client/src/pages/characters/CharacterLibrary.tsx]()

---

## 2. Character Preparation Service

`CharacterPreparationService` is responsible for "casting" characters for a specific novel. It manages the transition from a story seed to a finalized "Character Cast" through `generateAutoCharacterCastOption` [server/src/services/novel/characterPrep/CharacterPreparationService.ts:41-42]().

### Character Cast Quality Gates
To ensure AI-generated characters are high-quality and not just "functional placeholders," the system implements strict quality gates in `characterCastQuality.ts`.

| Issue Code | Description | Logic |
| :--- | :--- | :--- |
| `abstract_name` | Detects placeholder names like "Protagonist Slot" or "Mentor". | RegEx check against `ABSTRACT_NAME_PATTERNS` [server/src/services/novel/characterPrep/characterCastQuality.ts:75-93](). |
| `missing_gender` | Ensures every character has a defined gender for grammatical consistency. | Checks `member.gender` field [server/src/services/novel/characterPrep/characterCastQuality.ts:220-229](). |
| `anchor_mismatch` | Ensures the cast matches specific identity "anchors" in the story input. | Uses `extractCharacterAnchorHints` to find required identities (e.g., "Zhao Gao") and verifies their presence in the cast [server/src/prompting/prompts/novel/characterPreparation.contextBlocks.ts:157-196](). |
| `english_residue` | Blocks content with excessive Latin characters in Chinese-targeted novels. | `hasTooMuchLatinText` calculates ratio of Latin to Chinese characters [server/src/services/novel/characterPrep/characterCastQuality.ts:100-108](). |

**Sources**: [server/src/services/novel/characterPrep/CharacterPreparationService.ts](), [server/src/services/novel/characterPrep/characterCastQuality.ts](), [server/tests/characterCastQuality.test.js](), [server/src/prompting/prompts/novel/characterPreparation.contextBlocks.ts]()

---

## 3. Character Dynamics & Assets

Beyond individual profiles, the system tracks how characters interact and evolve within a specific novel.

*   **CharacterDynamicsService**: Manages relationships between characters. Each `CharacterRelation` defines `surfaceRelation`, `hiddenTension`, and `conflictSource` [server/src/services/novel/characterPrep/CharacterPreparationService.ts:175-189]().
*   **CharacterTimeline**: Tracks character-specific events throughout the novel chapters. The `syncCharacterTimeline` function extracts events from written chapters to maintain a consistent history [client/src/api/novel/characters.ts:111-116]().
*   **Visible Profile**: `CharacterVisibleProfileService` generates and manages "visible profile fields" (样貌记忆点, 声音口吻, etc.) that the LLM uses to maintain sensory consistency in writing [client/src/pages/novels/components/CharacterAssetWorkspace.tsx:73-80]().
*   **Character Resources**: The `CharacterResourceLedgerItem` tracks items, clues, or status effects (e.g., "hidden_card", "clue") held by characters across chapters [client/src/pages/novels/components/CharacterAssetWorkspace.tsx:155-168]().

**Sources**: [server/src/services/novel/characterPrep/CharacterPreparationService.ts](), [client/src/pages/novels/components/CharacterAssetWorkspace.tsx](), [client/src/api/novel/characters.ts]()

---

## 4. Technical Architecture & Data Flow

The following diagrams illustrate how natural language descriptions are transformed into structured code entities.

### Diagram: Character Generation Flow
This diagram shows the path from a user's prompt to a Prisma-stored `BaseCharacter`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Description (String)"]
        Constraints["CharacterGenerateConstraints (Object)"]
    end

    subgraph "Code Entity Space (Server)"
        Route["POST /api/character/generate"]
        Service["characterGenerate.ts: generateBaseCharacterFromAI"]
        Skeleton["Skeleton Stage: baseCharacterSkeletonPrompt"]
        Final["Final Detail Stage: baseCharacterFinalPrompt"]
        Prisma["Prisma: baseCharacter.create()"]
    end

    UserPrompt --> Route
    Constraints --> Route
    Route --> Service
    Service --> Skeleton
    Skeleton --> Final
    Final --> Prisma
```
**Sources**: [server/src/routes/character.ts:167-182](), [server/src/services/character/characterGenerate.ts:153-182]()

### Diagram: Quality Gate & Anchor Matching
This diagram demonstrates how the `CharacterCastQuality` logic bridges the "Idea Seed" to the "Validated Cast".

```mermaid
graph LR
    subgraph "Idea Seed"
        StoryInput["'Liu Xueting travels to Qin and becomes Zhao Gao'"]
    end

    subgraph "Extraction & Logic"
        Extract["extractCharacterAnchorHints()"]
        Anchors["{ hiddenIdentity: 'Zhao Gao' }"]
    end

    subgraph "Quality Gate (characterCastQuality.ts)"
        Assess["assessCharacterCastBatch()"]
        CheckName["isAbstractSlotLikeName()"]
        CheckAnchor["textCorpusCarriesAnchor()"]
    end

    subgraph "Code Entity Space"
        Valid["autoApplicable: true"]
        Invalid["issues: [abstract_name]"]
    end

    StoryInput --> Extract
    Extract --> Anchors
    Anchors --> Assess
    Assess --> CheckName
    Assess --> CheckAnchor
    CheckName --> Invalid
    CheckAnchor --> Valid
```
**Sources**: [server/src/services/novel/characterPrep/characterCastQuality.ts:38-60](), [server/src/prompting/prompts/novel/characterPreparation.contextBlocks.ts:157-180]()

---

## 5. Frontend Implementation

### CharacterAssetWorkspace
The `CharacterAssetWorkspace` is the central component for managing novel-specific character details, including their current state, goals, and sensory profiles [client/src/pages/novels/components/CharacterAssetWorkspace.tsx:170-204]().

*   **Secret Status**: Heuristically determines if a character has hidden information based on their `currentState` or `currentGoal` [client/src/pages/novels/components/CharacterAssetWorkspace.tsx:82-91]().
*   **Resource Display**: Adjusts visibility of character resources based on their `castRole` (e.g., Protagonists show all, NPCs show only narrative-critical items) [client/src/pages/novels/components/CharacterAssetWorkspace.tsx:104-138]().

### NovelCharacterPanel
The `NovelCharacterPanel` provides a high-level overview of the novel's cast, including "Quick Create" forms and "Supplemental Character" generation for filling plot holes [client/src/pages/novels/components/NovelCharacterPanel.tsx:171-217]().

*   **State Management**: Uses `useNovelCharacterMutations` to handle complex async operations like `syncAllCharacterTimeline` and `evolveNovelCharacter` [client/src/pages/novels/hooks/useNovelCharacterMutations.ts:95-110]().
*   **Director Takeover**: Integrates with the `NovelDirector` pipeline via `DirectorTakeoverEntryPanel` to allow manual intervention during the character setup phase [client/src/pages/novels/components/NovelCharacterPanel.tsx:34]().

**Sources**: [client/src/pages/novels/components/CharacterAssetWorkspace.tsx](), [client/src/pages/novels/components/NovelCharacterPanel.tsx](), [client/src/pages/novels/hooks/useNovelCharacterMutations.ts]()

---

# Page: Style Engine & Writing Formula

# Style Engine & Writing Formula

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/api/styleEngine.ts
- client/src/pages/antiAiRules/AntiAiRulesPage.tsx
- client/src/pages/writingFormula/WritingFormulaPage.tsx
- client/src/pages/writingFormula/components/WritingFormulaEditorPanel.tsx
- client/src/pages/writingFormula/components/WritingFormulaSidebar.tsx
- client/src/pages/writingFormula/writingFormula.utils.ts
- docs/wiki/prompts/novel-generation-quality-guards.md
- server/src/prompting/core/contextBudget.ts
- server/src/prompting/prompts/novel/chapterLayeredContext.ts
- server/src/prompting/prompts/style/style.promptSchemas.ts
- server/src/prompting/prompts/style/style.prompts.ts
- server/src/routes/styleEngine.ts
- server/src/routes/styleEngineExtraction.ts
- server/src/services/novel/runtime/GenerationContextAssembler.ts
- server/src/services/styleEngine/AntiAiRuleService.ts
- server/src/services/styleEngine/StyleDetectionService.ts
- server/src/services/styleEngine/StyleProfileService.ts
- server/src/services/styleEngine/StyleRewriteService.ts
- server/src/services/styleEngine/helpers.ts
- server/tests/chapterLayeredContext.test.js
- server/tests/promptContextBrokerRuntime.test.js
- server/tests/prompting.test.js
- server/tests/style-engine.test.js
- shared/types/chapterRuntime.ts
- shared/types/styleEngine.ts

</details>



The Style Engine is a specialized subsystem designed to codify, extract, and enforce specific literary styles during the AI generation process. It transforms abstract "writing styles" into structured `StyleRuleSet` entities that constrain the LLM's narrative, characterization, language, and rhythm while providing a rigorous defense against "AI-flavored" prose.

## 1. System Architecture

The Style Engine operates as a bridge between raw text samples and structured prompt instructions. It uses a multi-layered approach to style application, allowing for global novel-level styles to be overridden or supplemented by chapter-specific or task-specific rules through a priority-based binding system.

### Style Entity Relationship
The following diagram illustrates how style assets relate to the core novel entities and the AI-Director's generation pipeline.

```mermaid
classDiagram
    class StyleProfile {
        +String id
        +StyleSourceType sourceType
        +NarrativeRules narrativeRules
        +CharacterRules characterRules
        +LanguageRules languageRules
        +RhythmRules rhythmRules
        +StyleProfileFeature[] extractedFeatures
    }
    class StyleBinding {
        +String targetId
        +StyleBindingTargetType targetType
        +Int priority
        +Float weight
    }
    class AntiAiRule {
        +String key
        +AntiAiRuleType type
        +String promptInstruction
        +Boolean autoRewrite
    }
    class StyleTemplate {
        +String key
        +StyleRuleSet rules
    }

    StyleProfile "1" -- "*" StyleBinding : bound to
    StyleProfile "*" -- "*" AntiAiRule : contains
    StyleTemplate ..> StyleProfile : initializes
    StyleBinding ..> Novel : target
    StyleBinding ..> Chapter : target
```
**Sources:** [shared/types/chapterRuntime.ts:25-31](), [server/src/routes/styleEngine.ts:29-59](), [server/tests/style-engine.test.js:67-91]()

## 2. Style Extraction & Profiling

The system supports creating `StyleProfile` entities through several methods: manual entry, extraction from reference text, conversion from `BookAnalysis`, or using pre-defined templates [server/src/routes/styleEngine.ts:35-36]().

### 2.1. Feature Extraction Pipeline
The `StyleProfileService` manages the lifecycle of turning text into rules. When extracting from a reference book or sample, it utilizes versioned prompts to identify linguistic "fingerprints".

1.  **Extraction**: The `styleProfileExtractionPrompt` identifies features categorized into `narrative`, `language`, `dialogue`, `rhythm`, or `fingerprint` groups [server/tests/prompting.test.js:48-50]().
2.  **Feature Mapping**: Each feature includes a `keepRulePatch` (to replicate the style) and an optional `weakenRulePatch` [server/src/routes/styleEngine.ts:38-52]().
3.  **Analysis**: For existing works, `styleProfileFromBookAnalysisPrompt` converts structural analysis into technical rules [server/tests/prompting.test.js:205-206]().

### 2.2. StyleRuleSet Structure
The engine decomposes style into four technical rule sets, managed as JSON objects in the database:

| Rule Category | Key Fields | Purpose |
| :--- | :--- | :--- |
| **Narrative** | `summary`, `progressionMode` | Controls plot pacing and structural flow. |
| **Character** | `emotionExpression`, `dialogueStyle` | Defines how characters think and speak. |
| **Language** | `register`, `sentenceVariation` | Dictates vocabulary choice and syntax. |
| **Rhythm** | `pace`, `paragraphDensity` | Manages the "beat" and visual density of text. |

**Sources:** [server/tests/style-engine.test.js:117-122](), [server/src/routes/styleEngine.ts:54-57]()

## 3. Anti-AI & Quality Enforcement

The `AntiAiRule` system targets common LLM "hallmarks" (e.g., overly explanatory internal monologues, repetitive transitions, or "AI-style" summaries).

*   **Rule Taxonomy**: Rules are categorized as `forbidden` (hard stop), `risk` (avoid), or `encourage` [shared/types/chapterRuntime.ts:26-26]().
*   **Detection**: `StyleDetectionService.check` performs a two-stage scan. It first uses a fast literal pattern match on `detectPatterns` to avoid unnecessary LLM calls [server/src/services/styleEngine/StyleDetectionService.ts:65-80](). If a match is found, it runs the `styleDetectionPrompt` to generate a `StyleDetectionReport` with a `riskScore` [server/src/services/styleEngine/StyleDetectionService.ts:82-98]().
*   **Rewrite**: If violations are found and `canAutoRewrite` is true, the `StyleRewriteService` applies the `styleRewritePrompt` to repair the text based on the detected issues [server/src/services/styleEngine/StyleRewriteService.ts:1-20]().

**Sources:** [server/src/services/styleEngine/StyleDetectionService.ts:31-126](), [server/tests/prompting.test.js:123-125]()

## 4. Implementation Detail: Style Compiler & Resolver

The `StyleRuntimeResolver` and `StyleCompiler` merge multiple profiles and rules into final prompt blocks.

### Data Flow: Code Entity Space
The diagram below shows how system classes interact to transform database entities into LLM-ready context.

```mermaid
graph TD
    subgraph "Database (Prisma)"
        P["StyleProfile"]
        B["StyleBinding"]
        A["AntiAiRule"]
    end

    subgraph "Service Layer"
        SRR["StyleRuntimeResolver"]
        SBS["StyleBindingService"]
        SC["StyleCompiler"]
    end

    subgraph "Context Assembler"
        GCA["GenerationContextAssembler"]
    end

    P & B & A --> SBS
    SBS --> SRR
    SRR --> SC
    SC -->|compiledBlocks| GCA
    GCA -->|style_contract block| LLM["LLM Prompt Runner"]
```

### Weighted Merging Logic
The `StyleCompiler` adjusts the intensity of instructions based on `weight` (0.3 to 1.0) and `priority`.
*   **Strong Weight (0.9+)**: Uses imperative language like "Forbidden" and "Must keep" [server/tests/style-engine.test.js:106-110]().
*   **Medium Weight (0.5)**: Softens instructions to "Avoid" or "Keep when natural" [server/tests/style-engine.test.js:107-112]().
*   **Global Baseline**: The `StyleBindingService` can inject a global anti-AI baseline (e.g., forbidding direct psychological explanation) even if no specific profile is bound [server/tests/style-engine.test.js:156-183]().

**Sources:** [server/src/services/styleEngine/StyleBindingService.ts:9-20](), [server/tests/style-engine.test.js:94-112](), [server/src/services/novel/runtime/GenerationContextAssembler.ts:9-9]()

## 5. Writing Formula Workbench

The `WritingFormulaPage` provides a "laboratory" environment for testing style profiles before applying them to a novel.

*   **Workbench Operations**: Supports `generate` (create from topic) and `rewrite` (apply style to existing text) modes [server/src/routes/styleEngine.ts:148-155]().
*   **Target Length Control**: Users can specify a `targetLength` for test writes, which the `StyleGenerationService` enforces [server/src/routes/styleEngine.ts:151-151]().
*   **Real-time Detection**: The workbench UI triggers `StyleDetectionService` to highlight "AI-flavor" or style violations immediately after generation [server/src/routes/styleEngine.ts:157-167]().

**Sources:** [server/src/routes/styleEngine.ts:147-175](), [client/src/pages/writingFormula/WritingFormulaPage.tsx:1-80]()

## 6. Context Budgeting & Layered Prompting

Styles are injected into the `chapterWriterPrompt` as a `style_contract` context block [server/src/prompting/prompts/novel/chapterLayeredContext.ts:22-22]().

*   **Sanitization**: The `sanitizeWriterContextBlocks` function ensures that the style contract does not exceed the token budget while maintaining high-priority narrative constraints [server/src/prompting/prompts/novel/chapterLayeredContext.ts:74-75]().
*   **Compression**: If the context exceeds the `writer` budget (default 2600 tokens), the `buildCompressionLog` tracks which style blocks were summarized or dropped based on their `priority` [server/src/prompting/core/contextBudget.ts:73-104]().

**Sources:** [server/src/prompting/prompts/novel/chapterLayeredContext.ts:1-42](), [server/src/prompting/core/contextBudget.ts:73-104](), [docs/wiki/prompts/novel-generation-quality-guards.md:71-77]()

---

# Page: Book Analysis

# Book Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/api/bookAnalysis.ts
- client/src/pages/bookAnalysis/BookAnalysisPage.tsx
- client/src/pages/bookAnalysis/bookAnalysis.types.ts
- client/src/pages/bookAnalysis/bookAnalysis.utils.ts
- client/src/pages/bookAnalysis/components/BookAnalysisDetailPanel.tsx
- client/src/pages/bookAnalysis/components/BookAnalysisSectionCard.tsx
- client/src/pages/bookAnalysis/components/BookAnalysisSidebar.tsx
- client/src/pages/bookAnalysis/hooks/bookAnalysisWorkspace.types.ts
- client/src/pages/bookAnalysis/hooks/useBookAnalysisWorkspace.ts
- server/src/llm/structuredInvoke.ts
- server/src/llm/structuredOutput.ts
- server/src/prompting/prompts/bookAnalysis/bookAnalysis.prompts.ts
- server/src/prompting/prompts/novel/directorPlanning.prompts.ts
- server/src/routes/bookAnalysis.ts
- server/src/services/bookAnalysis/BookAnalysisService.ts
- server/src/services/bookAnalysis/bookAnalysis.sectionWriter.ts
- server/src/services/bookAnalysis/bookAnalysisSchemas.ts
- server/tests/bookAnalysis.test.js
- server/tests/bookFraming.test.js
- server/tests/novelDirectorSchemas.test.js
- server/tests/structuredInvoke.test.js
- shared/types/bookAnalysis.ts

</details>



The **Book Analysis** system is a specialized module designed to decompose existing literary works or reference documents into structured creative intelligence. It uses the **CQRS (Command Query Responsibility Segregation)** pattern to manage the complex, multi-stage process of transforming raw text into high-level story components, which can then be used to seed new novels, create style profiles, or populate the **Novel Knowledge** base.

## 1. BookAnalysisService Architecture

The system is orchestrated by the `BookAnalysisServiceFacade`, which acts as a unified entry point for both frontend requests and background maintenance tasks. It delegates responsibilities to two specialized internal services:

*   **BookAnalysisQueryService**: Handles data retrieval, list filtering, and the generation of export formats (Markdown/JSON) [server/src/services/bookAnalysis/BookAnalysisService.ts:13-13]().
*   **BookAnalysisCommandService**: Manages the lifecycle of analysis jobs, including creation, section regeneration, and state transitions [server/src/services/bookAnalysis/BookAnalysisService.ts:14-14]().

### Data Flow & Execution Model

The following diagram illustrates the flow from a user request to the background execution of the analysis pipeline.

**Diagram: Book Analysis Request Pipeline**
```mermaid
sequenceDiagram
    participant UI as "BookAnalysisPage (client)"
    participant API as "Express Router (server/src/routes/bookAnalysis.ts)"
    participant Facade as "BookAnalysisServiceFacade"
    participant Cmd as "BookAnalysisCommandService"
    participant DB as "Prisma (SQLite/PostgreSQL)"

    UI->>API: POST /api/book-analysis (createSchema)
    API->>Facade: createAnalysis(input)
    Facade->>Cmd: createAnalysis(input)
    Cmd->>DB: Create BookAnalysis & Sections (status: queued)
    Note over Cmd: Background Job Triggered
    Cmd->>DB: Update status: running
    Note over Cmd: runStructuredPrompt for Sections
    Cmd->>DB: Update Section Content & Status (succeeded)
```
Sources: [server/src/services/bookAnalysis/BookAnalysisService.ts:12-124](), [server/src/routes/bookAnalysis.ts:94-106](), [client/src/pages/bookAnalysis/BookAnalysisPage.tsx:6-42]()

## 2. The Eight Analysis Sections

The system decomposes every document into eight standardized keys, defined in the shared types [shared/types/bookAnalysis.ts:5-13](). These keys ensure consistency across different analyzed books and allow for predictable integration with other subsystems.

| Section Key | Title | Description |
| :--- | :--- | :--- |
| `overview` | 拆书总览 | High-level summary, genre tags, and selling points [shared/types/bookAnalysis.ts:114-121](). |
| `plot_structure` | 剧情结构 | Deconstruction of mainline summary and escalation designs [shared/types/bookAnalysis.ts:122-130](). |
| `timeline` | 故事时间线 | Chronological mapping of key time nodes and event order [shared/types/bookAnalysis.ts:131-137](). |
| `character_system` | 人物系统 | Analysis of protagonist positioning and relationship networks [shared/types/bookAnalysis.ts:138-146](). |
| `worldbuilding` | 世界观与设定 | Extraction of world framework and rule systems [shared/types/bookAnalysis.ts:147-153](). |
| `themes` | 主题表达 | Core themes, motifs, and emotional tone [shared/types/bookAnalysis.ts:154-160](). |
| `style_technique` | 文风与技法 | Narrative POV, language style, and dialogue patterns [shared/types/bookAnalysis.ts:161-169](). |
| `market_highlights` | 商业化卖点 | Analysis of hook points and click drivers [shared/types/bookAnalysis.ts:170-177](). |

Sources: [shared/types/bookAnalysis.ts:5-34](), [shared/types/bookAnalysis.ts:113-178]()

## 3. Regeneration vs. Optimization

The system provides two distinct modes for refining AI-generated content through the `BookAnalysisCommandService`.

### Regeneration
This is a "hard reset" for a specific section. The `regenerateSection` function re-runs the LLM prompt for that specific key, completely replacing the existing `aiContent` [server/src/services/bookAnalysis/BookAnalysisService.ts:77-79]().
*   **Safety**: If a section is marked as `frozen`, the regeneration logic protects manual edits [shared/types/bookAnalysis.ts:197-197]().

### Optimization
This is a "soft refinement" guided by user instructions. Users can provide a specific prompt (e.g., "focus more on the protagonist's internal conflict") which is sent to `optimizeSectionPreview` [server/src/services/bookAnalysis/BookAnalysisService.ts:81-87]().
*   **Preview Flow**: The system generates an `optimizedDraft` but does not apply it immediately. The user must explicitly apply the preview in the UI to overwrite the current draft [client/src/pages/bookAnalysis/BookAnalysisPage.tsx:72-74]().

Sources: [server/src/services/bookAnalysis/BookAnalysisService.ts:77-87](), [client/src/pages/bookAnalysis/BookAnalysisPage.tsx:45-78]()

## 4. Reliability: Heartbeat and Watchdog

Because book analysis involves processing large volumes of text (often processing documents up to 300,000+ characters [client/src/pages/bookAnalysis/components/BookAnalysisSidebar.tsx:48-50]()), the system implements a **Watchdog** mechanism.

1.  **Watchdog Control**: The `BookAnalysisServiceFacade` exposes methods to `startWatchdog` and `stopWatchdog` [server/src/services/bookAnalysis/BookAnalysisService.ts:16-22]().
2.  **Recovery**: The `recoverTimedOutAnalyses` function identifies jobs that have stalled (e.g., due to server restart or LLM timeout) and marks them for recovery [server/src/services/bookAnalysis/BookAnalysisService.ts:28-30]().
3.  **Manual Intervention**: Jobs that cannot be automatically recovered are marked for manual recovery via `markPendingAnalysesForManualRecovery` [server/src/services/bookAnalysis/BookAnalysisService.ts:24-26]().

Sources: [server/src/services/bookAnalysis/BookAnalysisService.ts:16-34]()

## 5. Publishing to Novel Knowledge

Once an analysis is complete, it can be "published" to a specific Novel project, bridging the gap between raw document analysis and creative execution.

**Diagram: Publishing Data Flow**
```mermaid
graph TD
    subgraph "Book Analysis Domain"
        BA["BookAnalysis (ID)"]
        BAS["BookAnalysisSection (Keys)"]
    end

    subgraph "Novel Knowledge Domain"
        NK["Novel Knowledge Base"]
        SP["StyleProfile (Style Engine)"]
    end

    BA -->|publishToNovelKnowledge| NK
    BAS -->|style_technique| SP
    NK -->|Reference| AD["AI Director Pipeline"]
```

The publishing process performs the following:
1.  **Novel Integration**: The `publishToNovelKnowledge` method links the analysis results to a specific `novelId` [server/src/services/bookAnalysis/BookAnalysisService.ts:108-110]().
2.  **Style Extraction**: Users can trigger `createStyleProfileFromAnalysis`, which extracts parameters from the `style_technique` section to create a reusable profile in the Style Engine [client/src/pages/bookAnalysis/hooks/useBookAnalysisWorkspace.ts:233-250]().
3.  **Creative Hub Link**: Analysis results can be sent directly to the Creative Hub via the `OpenInCreativeHubButton` for immediate agent-assisted brainstorming [client/src/pages/bookAnalysis/BookAnalysisPage.tsx:12-19]().

Sources: [server/src/services/bookAnalysis/BookAnalysisService.ts:108-110](), [client/src/pages/bookAnalysis/hooks/useBookAnalysisWorkspace.ts:233-250](), [client/src/pages/bookAnalysis/BookAnalysisPage.tsx:12-19]()

---

# Page: Story Modes & Genres

# Story Modes & Genres

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/wiki/workflows/quality-debt-attribution.md
- server/src/agents/tools/bookAnalysisToolSchemas.ts
- server/src/agents/tools/bookAnalysisTools.ts
- server/src/agents/tools/worldToolSchemas.ts
- server/src/agents/tools/worldTools.ts
- server/src/agents/types.ts
- server/src/prompting/prompts/storyWorldSlice/storyWorldSlice.prompts.ts

</details>



The **Story Mode** and **Genre** systems provide a hierarchical taxonomy that constrains the AI Director's creative output. While Genres define the "what" (the setting and thematic category), Story Modes define the "how" (the structural mechanics, pacing, and emotional beats). Together, they form a "Book Contract" that the LLM must adhere to during outline generation and chapter execution.

## 1. Story Mode Hierarchical Library

Story Modes are managed as a tree structure (maximum 2 levels deep) [server/src/services/storyMode/StoryModeService.ts:79-81](). They represent specific narrative "engines" like "Face-Slapping (打脸)", "Slow-Burn Romance", or "Infinite Flow (无限流)".

### 1.1 StoryModeProfile Fields
The `StoryModeProfile` is a structured data object that defines the constraints for LLM generation. It is serialized and injected into prompts to ensure the AI understands the specific "rules" of the chosen mode.

| Field | Type | Description |
| :--- | :--- | :--- |
| `coreDrive` | `string` | The primary psychological hook (e.g., "Vengeance", "Curiosity"). |
| `readerReward` | `string` | What the reader gains emotionally (e.g., "Catharsis", "Sense of Wonder"). |
| `conflictCeiling` | `enum` | Limits intensity: `low`, `medium`, or `high`. [client/src/pages/storyModes/components/StoryModeProfileFields.tsx:83-91]() |
| `mandatorySignals` | `string[]` | Narrative beats that **must** occur to satisfy the genre. |
| `antiSignals` | `string[]` | "Red flags" the AI must avoid (e.g., "Protagonist being too passive"). |
| `progressionUnits` | `string[]` | How progress is measured (e.g., "Leveling up", "Clues found"). |
| `resolutionStyle` | `string` | How conflicts are typically resolved in this mode. |

Sources: [client/src/pages/storyModes/StoryModeManagementPage.tsx:43-57](), [client/src/pages/storyModes/components/StoryModeProfileFields.tsx:23-31]()

### 1.2 Implementation Logic
The `StoryModeService` handles the persistence and tree-building logic. It ensures sibling name uniqueness and prevents deep nesting beyond the supported 2-level architecture.

**Data Flow: Story Mode Management**
The following diagram bridges the UI components to the backend service and database entities.

Title: Story Mode Management Data Flow
```mermaid
graph TD
    subgraph "Frontend (React)"
        A["StoryModeManagementPage"] --> B["StoryModeProfileFields"]
        A --> C["StoryModeTreeCard"]
        D["useMutation (createStoryModeTree)"]
    end

    subgraph "API Layer"
        E["POST /api/story-modes"] --> F["StoryModeService.createStoryModeTree"]
    end

    subgraph "Service Layer"
        F --> G["normalizeDraft"]
        G --> H["validateDraftSubtree"]
        H --> I["prisma.$transaction"]
    end

    subgraph "Code Entity Space"
        I --> J[("Table: NovelStoryMode")]
        B -- "StoryModeProfile" --> G
    end
```
Sources: [server/src/services/storyMode/StoryModeService.ts:178-198](), [client/src/api/storyMode.ts:36-46]()

## 2. Genre Taxonomy Tree

Genres are managed as a 3-level tree [server/src/services/genre/GenreService.ts:55-57](). Unlike Story Modes, Genres primarily influence the setting, world-building axioms, and character archetypes.

### 2.1 Genre Constraints
A Genre node contains a `template` field [server/src/services/genre/GenreService.ts:10](). This template acts as a "Setting Blueprint" that is merged into the `StoryMacroPlan` during the initial phase of the Director Pipeline.

### 2.2 Genre Lifecycle
*   **Creation**: Can be created manually or via AI generation [client/src/pages/genres/GenreManagementPage.tsx:97-100]().
*   **Validation**: Deletion is blocked if any novels are currently bound to the genre or its descendants [client/src/pages/genres/components/GenreTreeItem.tsx:27-28]().
*   **Taxonomy**: Standardizes categories like "Xianxia > Classic Xianxia" vs "Urban > Supernatural Urban".

Sources: [server/src/services/genre/GenreService.ts:231-252](), [client/src/pages/genres/genreManagement.shared.ts:36-45]()

## 3. AI-Assisted Generation

The system allows users to bootstrap their taxonomy using LLMs. This is handled by `storyModeGenerate.ts` and `genreGenerate.ts`.

### 3.1 Recursive Node Generation
The AI can generate an entire tree from a single prompt or derive children for an existing parent.

*   **`generateStoryModeTreeDraft`**: Generates a root node and its immediate children based on a thematic prompt [server/src/routes/storyMode.ts:132-143]().
*   **`generateStoryModeChildDrafts`**: Takes an existing `parentId`, retrieves its profile, and asks the LLM to create specific sub-variations [server/src/routes/storyMode.ts:145-156]().

### 3.2 Constraint Mapping
When the LLM generates a novel outline, the `StoryModeProfile` is injected into the prompt context. The `AuditService` later uses the `mandatorySignals` and `antiSignals` to verify if the generated content matches the "Contract".

Title: Taxonomy Constraining LLM Generation
```mermaid
graph LR
    subgraph "Code Entity Space"
        SM["NovelStoryMode (Profile)"]
        G["NovelGenre (Template)"]
    end

    subgraph "Pipeline Execution"
        D["NovelDirectorService"]
        P["PromptAsset"]
    end

    SM -- "Inject profile fields" --> P
    G -- "Inject template" --> P
    P -- "Structured Prompt" --> LLM["LLM (OpenAI/DeepSeek)"]
    LLM -- "Generated Chapter/Outline" --> Audit["AuditService (mode_fit)"]
    
    Audit -- "Check mandatorySignals" --> Success["Valid"]
    Audit -- "Check antiSignals" --> Repair["Repair Loop"]
```
Sources: [server/src/services/storyMode/storyModeProfile.ts:4-5](), [server/src/services/novel/novelP0Utils.ts:218-223]()

## 4. Quality Debt & Agent Integration

The Story Mode and Genre settings are critical inputs for the **Agent System** and **Quality Audit** loops. When generation fails to meet the "Book Contract," the system performs a "Quality Debt Attribution" to diagnose if the failure was due to plan misalignment or structural drift.

### 4.1 Agent Tools for Analysis
The `BookAnalysisAgent` provides tools to inspect how well a story adheres to its defined modes and genres.

*   **`audit_chapter_continuity`**: Scans chapters for repetition clusters and milestone breaks that might violate the `StoryModeProfile` [server/src/agents/tools/bookAnalysisTools.ts:154-177]().
*   **`analyze_quality_debt_attribution`**: Aggregates failure reasons (A/B/D/E codes) to determine if the Story Mode constraints are "unreachable" given the current plot [server/src/agents/tools/bookAnalysisTools.ts:114-118]().

### 4.2 Root Cause Attribution (Phase 0)
The system categorizes failures into codes that help the Director decide whether to re-plan or repair [docs/wiki/workflows/quality-debt-attribution.md:9-15]():

| Code | Name | Relation to Story Mode |
| :--- | :--- | :--- |
| **D** | Plan Misaligned | The `mandatorySignals` are contradictory to the current world-state. |
| **E** | Signature Drift | The LLM is satisfying length requirements but drifting away from the `coreDrive`. |

Sources: [docs/wiki/workflows/quality-debt-attribution.md:1-15](), [server/src/agents/tools/bookAnalysisToolSchemas.ts:114-134]()

## 5. Key Functions and Classes

### 5.1 `StoryModeService`
Responsible for hierarchical operations and data integrity.
*   `listStoryModeTree()`: Fetches all nodes and assembles them into a recursive tree structure [server/src/services/storyMode/StoryModeService.ts:137-176]().
*   `createStoryModeNodeRecursive()`: A private transaction-safe method to persist nested drafts [server/src/services/storyMode/StoryModeService.ts:195-197]().

### 5.2 `StoryModeProfileFields` (Frontend)
A specialized form component that handles the complex mapping between multi-line text inputs and the `StoryModeProfile` array fields (`progressionUnits`, `mandatorySignals`, etc.) [client/src/pages/storyModes/components/StoryModeProfileFields.tsx:23-31]().

### 5.3 Data Sanitization
The system uses `sanitizeStoryModeProfile` to ensure that raw input from either the UI or AI generation matches the expected `StoryModeProfile` schema before saving to the database [server/src/services/storyMode/StoryModeService.ts:73]().

Sources: [server/src/services/storyMode/StoryModeService.ts:68-76](), [client/src/pages/storyModes/StoryModeManagementPage.tsx:100-114]()

---

# Page: Data Layer & API

# Data Layer & API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/api/novel.ts
- server/src/app.ts
- server/src/services/novel/NovelArtifactService.ts
- server/src/services/novel/NovelCoreService.ts
- server/src/services/novel/NovelGenerationService.ts
- server/src/services/novel/NovelPipelineService.ts
- server/src/services/novel/NovelReviewService.ts
- server/src/services/novel/NovelService.ts
- server/src/services/novel/application/NovelApplicationContracts.ts
- server/tests/novelPipelineService.test.js
- shared/index.ts

</details>



The **Data Layer & API** of the AI Novel Writing Assistant provides a robust foundation for persistent storage, complex business logic orchestration, and a structured communication bridge between the React frontend and the Express backend. It utilizes **Prisma** as the ORM with a **SQLite** database for portable data management and a deeply nested **Express** router structure to handle specialized novel-writing workflows.

## Persistence & Schema

The system uses Prisma to manage a comprehensive schema that tracks everything from high-level novel metadata to granular AI generation logs. The schema is designed to support a hierarchical story structure: `Novel` -> `VolumePlan` -> `Chapter` -> `PlotBeat`.

### Core Entity Relationships
The following diagram illustrates how high-level "Natural Language" concepts (like a Book or a Character) map to specific code entities in the Prisma schema.

**Diagram: Story Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Novel / Book"]
        B["Story Arc / Volume"]
        C["Chapter"]
        D["Character Cast"]
        E["Knowledge Base"]
    end

    subgraph "Code Entity Space (Prisma)"
        A1["model Novel"]
        B1["model VolumePlan"]
        C1["model Chapter"]
        D1["model Character"]
        E1["model KnowledgeChunk"]
        F1["model StoryStateSnapshot"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1
    
    A1 -->|1:N| B1
    B1 -->|1:N| C1
    A1 -->|1:N| D1
    A1 -->|1:N| F1
    A1 -->|1:N| E1
```
Sources: [server/src/app.ts:130-141](), [server/src/services/novel/NovelCoreService.ts:29-36](), [shared/index.ts:1-31]()

For a detailed breakdown of all models, enums, and their relational constraints, see **[Prisma Schema & Data Models](#8.1)**.

---

## API Architecture & Routing

The API is structured as a RESTful interface with specialized sub-routers for different functional domains. The main entry point is `createApp` in `app.ts`, which mounts various routers under the `/api` prefix [server/src/app.ts:78-150]().

### Router Structure
The system employs a modular routing strategy where `novelRouter` handles the core novel lifecycle, while specialized services like the `novelDirectorRouter` handle the automated pipeline logic.

| Router Path | Source File | Responsibility |
| :--- | :--- | :--- |
| `/api/novels` | `server/src/modules/novel/http/novel.ts` | Core CRUD for novels, chapters, and characters. |
| `/api/novels/director` | `server/src/services/novel/director/http/novelDirector.ts` | Orchestration of the AI Director pipeline. |
| `/api/novel-workflows` | `server/src/services/novel/director/http/novelWorkflows.ts` | Task-based workflow management and state. |
| `/api/worlds` | `server/src/modules/setup/world/http/index.ts` | World building and axiom management. |

**Diagram: API Request Flow**
```mermaid
graph LR
    subgraph "Client Space (React)"
        UI["React UI Component"]
        Client["API Client (client/src/api/novel.ts)"]
    end

    subgraph "Server Space (Express)"
        App["createApp (app.ts)"]
        NR["novelRouter"]
        NAS["NovelApplicationServices"]
        NCS["NovelCoreService"]
        DB[("SQLite (Prisma)")]
    end

    UI --> Client
    Client -->|HTTP Request| App
    App --> NR
    NR -->|Method Call| NAS
    NAS --> NCS
    NCS --> DB
```
Sources: [server/src/app.ts:119-148](), [server/src/services/novel/NovelCoreService.ts:38-112](), [server/src/services/novel/application/NovelApplicationContracts.ts:10-114](), [client/src/api/novel.ts:1-9]()

For a full list of endpoints and their expected payloads, see **[REST API Routes](#8.2)**.

---

## Service Layer Orchestration

The backend logic is organized into a capability-based service architecture. While `NovelCoreService` provides the raw CRUD and generation methods [server/src/services/novel/NovelCoreService.ts:29-36](), the `NovelApplicationServices` interface defines the high-level contract for the entire novel subsystem [server/src/services/novel/application/NovelApplicationContracts.ts:10-114]().

### Specialized Coordinators
*   **Pipeline Execution**: Managed by `NovelPipelineService` (deprecated in favor of `NovelProductionOrchestrator`) which coordinates `ChapterRuntimeCoordinator` for chapter generation [server/src/services/novel/NovelPipelineService.ts:13-22]().
*   **Generation**: `NovelGenerationService` handles streaming outputs for outlines, beats, and chapters [server/src/services/novel/NovelGenerationService.ts:13-22]().
*   **Review & Audit**: `NovelReviewService` manages quality reports and automated repair streams [server/src/services/novel/NovelReviewService.ts:7-21]().

---

## Shared Type Contracts

To ensure type safety across the monorepo, the `shared/` package contains the "Single Source of Truth" for data structures used by both the Vite client and Express server.

*   **API Contracts**: `shared/types/api.ts` ensures consistent response envelopes [shared/index.ts:1]().
*   **Domain Models**: Includes specialized types for `novelDirector`, `chapterRuntime`, and `volumePlanning` [shared/index.ts:6,24,30]().
*   **Workflow State**: `shared/types/novelWorkflow.ts` defines the state machine for background tasks [shared/index.ts:29]().

For details on the frontend API client and shared interfaces, see **[Shared Types & Frontend API Client](#8.3)**.

---

## Child Pages
*   **[Prisma Schema & Data Models](#8.1)**: Deep dive into the SQLite schema, relationships between Novels, Volumes, and Chapters, and indexing strategies.
*   **[REST API Routes](#8.2)**: Comprehensive documentation of Express endpoints, including novel, drama, and comic adaptation routes.
*   **[Shared Types & Frontend API Client](#8.3)**: Overview of the `@ai-novel/shared` package and how the frontend consumes the API via `react-query`.

---

# Page: Prisma Schema & Data Models

# Prisma Schema & Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/api/drama.ts
- client/src/api/queryKeys.ts
- client/src/pages/drama/DramaProjectPage.tsx
- client/src/pages/drama/components/DramaVisualPanel.tsx
- docs/wiki/workflows/short-drama-workspace.md
- server/src/modules/drama/http/dramaRoutes.ts
- server/src/prisma/migrations.sqlite/20260612000000_add_comic_module/migration.sql
- server/src/prisma/migrations.sqlite/20260616183000_comic_panel_prompt_metadata/migration.sql
- server/src/prisma/migrations/20260612000000_add_comic_module/migration.sql
- server/src/prisma/migrations/20260616183000_comic_panel_prompt_metadata/migration.sql
- server/src/prisma/schema.prisma
- server/src/prisma/schema.sqlite.prisma
- server/src/services/drama/DramaVideoPromptService.ts
- server/src/services/drama/production/DramaBatchOrchestrator.ts
- server/src/services/drama/video/VideoProviderPort.ts
- server/tests/dramaForge.test.js
- server/tests/dramaPipelineContract.test.js

</details>



This page provides a technical deep dive into the database schema of the AI Novel Writing Assistant. The system uses **Prisma** with **PostgreSQL** (production) and **SQLite** (local/desktop) as the data stores [server/src/prisma/schema.prisma:5-7](). The schema is designed to support a hierarchical story structure, long-running AI generation jobs, and specialized adaptation pipelines for Comic and Short Drama projects.

## Core Novel & Story Structure

The `Novel` model serves as the root entity for all creative projects. It stores high-level metadata, configuration for AI writing (POV, Pace, Emotion Intensity), and maintains relationships with all supporting entities like characters and chapters [server/src/prisma/schema.prisma:307-361]().

### Hierarchical Relationships
The structure follows a strict hierarchy to manage story complexity:
*   **Novel**: The container for the entire project [server/src/prisma/schema.prisma:307]().
*   **VolumePlan**: Manages large story arcs (Volumes). Each volume contains a list of chapters [server/src/prisma/schema.prisma:155-159]().
*   **Chapter**: The atomic unit of writing, containing the actual draft content and generation status [server/src/prisma/schema.prisma:161-168]().

### Data Flow: Novel to Entity Space
The following diagram illustrates how high-level novel definitions in the "Natural Language Space" (User Intent) map to specific Prisma models in the "Code Entity Space".

**Diagram: Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        A["'Write a 3-volume Cultivation Novel'"]
        B["'MC: Li Qiye, cold and calculating'"]
        C["'World: Nine Heavens, strict hierarchy'"]
    end

    subgraph "Code Entity Space (Prisma Models)"
        A -->|NovelService.createNovel| M1["Novel"]
        A -->|NovelVolumeService.generateVolumes| M2["VolumePlan"]
        B -->|CharacterPreparationService.createCharacter| M3["Character"]
        C -->|WorldService.createWorld| M4["World"]
        M1 --- M2
        M1 --- M3
        M1 --- M4
    end

    subgraph "Persistence"
        M1 & M2 & M3 & M4 --> DB[("Prisma Client")]
    end
```
**Sources:** [server/src/prisma/schema.prisma:307-361](), [server/src/prisma/schema.prisma:155-168]()

---

## AI Generation & Pipeline Models

The system tracks AI operations through specialized job models to ensure reliability and observability during long-running tasks.

### Generation & Pipeline Jobs
*   **GenerationJob**: Tracks individual LLM requests for chapter drafts or outlines [server/src/prisma/schema.prisma:369]().
*   **ChapterStatus**: An enum tracking the lifecycle of a chapter from `unplanned` to `completed` [server/src/prisma/schema.prisma:161-168]().
*   **AuditReport**: Stores the results of `AuditService` runs, categorizing issues into `continuity`, `character`, `plot`, or `mode_fit` [server/src/prisma/schema.prisma:254-259]().

### Story State & Snapshots
To maintain consistency across thousands of words, the system uses **Snapshots**:
*   **StoryStateSnapshot**: Captures the global state of the novel (facts, character positions, plot progress) at a specific point in time [server/src/prisma/schema.prisma:379]().
*   **NovelSnapshot**: Used for version control of the entire novel structure [server/src/prisma/schema.prisma:372]().

**Diagram: Pipeline Execution Flow**
```mermaid
sequenceDiagram
    participant C as ChapterRuntimeCoordinator
    participant P as NovelCorePipelineService
    participant DB as Prisma

    C->>P: startPipelineJob(novelId, options)
    P->>DB: Create GenerationJob (status: queued)
    P->>DB: Update Chapter (status: generating)
    Note over P: LLM Processing...
    P->>DB: Update GenerationJob (status: succeeded)
    P->>DB: Create AuditReport (type: continuity)
    P->>DB: Update Chapter (status: pending_review)
```
**Sources:** [server/src/prisma/schema.prisma:18-24](), [server/src/prisma/schema.prisma:161-168](), [server/src/prisma/schema.prisma:254-259]()

---

## Adaptation Pipelines: Short Drama & Comic

The codebase extends the core novel engine into visual media through `DramaProject` and `ComicProject` models. These models manage the conversion of text into scripts, storyboards, and video prompts.

### Short Drama (短剧) Data Model
The `DramaProject` orchestrates a production chain from `SourceBundle` to `VideoPrompt` [docs/wiki/workflows/short-drama-workspace.md:9-11]().

| Model | Purpose | Key Data / Enums |
| :--- | :--- | :--- |
| **DramaProject** | Root for short drama adaptation. | `source`, `track`, `strategy` [client/src/api/drama.ts:51-65]() |
| **DramaEpisode** | Scripted unit of the drama. | `isPaywall`, `qualityFlags`, `content` [client/src/api/drama.ts:67-85]() |
| **DramaShot** | Atomic visual unit (Camera/Action). | `keyframeData`, `dialogueAudioData` [client/src/api/drama.ts:183-197]() |
| **DramaVideoPrompt** | Versioned LLM input for video AI. | `status: superseded`, `resultUrl` [client/src/api/drama.ts:209-226]() |
| **DramaBatchJob** | Bulk production task (e.g., all keyframes). | `type: keyframes | videos | tts` [client/src/api/drama.ts:289-291]() |

**Diagram: Drama Production Code Entity Space**
```mermaid
graph LR
    subgraph "Adaptation Entities"
        DP["DramaProject"] --> DSB["DramaSourceBundle"]
        DP --> DE["DramaEpisode"]
        DE --> DST["DramaStoryboard"]
        DST --> DSHOT["DramaShot"]
        DSHOT --> DVP["DramaVideoPrompt"]
        DSHOT --> DBJ["DramaBatchJob"]
    end

    subgraph "Services & Orchestrators"
        DSO["DramaBatchOrchestrator"] -->|manages| DBJ
        DVPS["DramaVideoPromptService"] -->|creates| DVP
        DSKS["DramaShotKeyframeService"] -->|updates| DSHOT
    end
```
**Sources:** [client/src/api/drama.ts:51-226](), [server/src/services/drama/production/DramaBatchOrchestrator.ts:188-195](), [docs/wiki/workflows/short-drama-workspace.md:41-43]()

---

## Knowledge & RAG Models

The RAG (Retrieval-Augmented Generation) system manages how external knowledge and internal story facts are indexed and retrieved.

| Model | Purpose | Key Fields |
| :--- | :--- | :--- |
| **KnowledgeDocument** | External reference files uploaded by user. | `title`, `content`, `status` [server/src/prisma/schema.prisma:68-72]() |
| **KnowledgeChunk** | Granular segments used for embedding. | `content`, `vectorId`, `documentId` |
| **RagIndexJob** | Tracks background embedding process. | `status`, `jobType` [server/src/prisma/schema.prisma:54-66]() |
| **ConsistencyFact** | AI-extracted "truths" about the story. | `category: world | character | plot` [server/src/prisma/schema.prisma:32-38]() |

**Sources:** [server/src/prisma/schema.prisma:32-80]()

---

## Agentic & Creative Hub Models

The Creative Hub uses an agent-based architecture where the AI can plan and execute complex multi-step actions.

*   **AgentRun**: Represents a single session or "thread" in the Creative Hub [server/src/prisma/schema.prisma:184-191]().
*   **AgentStep**: Individual actions within a run, such as `planning`, `tool_call`, or `reasoning` [server/src/prisma/schema.prisma:207-215]().
*   **AgentApprovalStatus**: Handles human-in-the-loop gates for high-risk actions [server/src/prisma/schema.prisma:225-230]().

---

## Key Enums & Relationships Summary

### Key Enums
*   **ProjectMode**: Defines interaction style (`ai_led`, `co_pilot`, `draft_mode`, `auto_pipeline`) [server/src/prisma/schema.prisma:110-115]().
*   **ChapterGenerationState**: Detailed draft lifecycle (`planned`, `drafted`, `reviewed`, `repaired`, `approved`, `published`) [server/src/prisma/schema.prisma:9-16]().
*   **DramaBatchJobType**: Production categories for drama (`keyframes`, `videos`, `tts`) [client/src/api/drama.ts:245]() [server/src/services/drama/production/DramaBatchOrchestrator.ts:12]().

### Relationship Map
1.  **Novel (1) ↔ (N) Chapter**: A novel contains many chapters [server/src/prisma/schema.prisma:352]().
2.  **Novel (1) ↔ (N) VolumePlan**: A novel is divided into multiple volumes [server/src/prisma/schema.prisma:374]().
3.  **DramaProject (1) ↔ (N) DramaEpisode**: A project contains many episodes [client/src/api/drama.ts:68]().
4.  **DramaShot (1) ↔ (N) DramaVideoPrompt**: A shot can have multiple prompt versions (history) [docs/wiki/workflows/short-drama-workspace.md:41-42]().

**Sources:** [server/src/prisma/schema.prisma:9-290](), [client/src/api/drama.ts:1-245](), [server/src/services/drama/production/DramaBatchOrchestrator.ts:1-13]()

---

# Page: REST API Routes

# REST API Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/api/novel.ts
- client/src/api/settings.ts
- client/src/components/layout/LLMSelectionBootstrap.tsx
- client/src/components/layout/TaskRecoveryContext.tsx
- client/src/pages/settings/SettingsPage.tsx
- docs/wiki/architecture/read-path-performance-boundaries.md
- server/src/app.ts
- server/src/config/rag.ts
- server/src/routes/settings.ts
- server/src/services/novel/NovelArtifactService.ts
- server/src/services/novel/NovelCoreService.ts
- server/src/services/novel/NovelGenerationService.ts
- server/src/services/novel/NovelPipelineService.ts
- server/src/services/novel/NovelReviewService.ts
- server/src/services/novel/NovelService.ts
- server/src/services/novel/application/NovelApplicationContracts.ts
- server/src/services/rag/EmbeddingService.ts
- server/src/services/rag/VectorStoreService.ts
- server/src/services/settings/RagSettingsService.ts
- server/tests/novelPipelineService.test.js
- server/tests/routes.test.js
- shared/index.ts

</details>



This page documents the Express.js router structure and the REST API surface for the AI Novel Writing Assistant. The API is designed with a hierarchical structure, primarily centered around the `Novel` entity, but also includes supporting services for LLM management, World Building, and Task orchestration.

## Router Architecture

The application uses a modular router structure where `app.ts` serves as the central mounting point for various feature-based routers.

### Core Mounting Point
The main entry point `server/src/app.ts` initializes the Express application, configures CORS/Helmet/Morgan, and mounts sub-routers to specific path prefixes.

| Prefix | Router File | Description |
| :--- | :--- | :--- |
| `/api/novels` | `novel.ts` | The primary entry for novel management (CRUD, chapters, storyline). |
| `/api/novels/director` | `novelDirector.ts` | Novel lifecycle orchestration and phase management. |
| `/api/novel-workflows` | `novelWorkflowsRouter` | Workflow task management and automated execution. |
| `/api/llm` | `llmRouter.ts` | Model routing, provider keys, and connectivity checks. |
| `/api/tasks` | `tasksRouter.ts` | Unified task monitoring and recovery candidates. |
| `/api/worlds` | `worldRouter.ts` | World building, axioms, and library management. |
| `/api/settings` | `settingsRouter.ts` | Application-wide configuration (API keys, RAG, Style Engine). |
| `/api/creative-hub` | `creativeHubRouter.ts` | Conversational agent interface and tool execution. |
| `/api/drama` | `dramaRoutes.ts` | Short drama production pipeline. |
| `/api/comic` | `comicRoutes.ts` | Comic adaptation pipeline. |

Sources: [server/src/app.ts:119-150]()

### Data Flow: Request to Service
The API follows a pattern where the router handles validation (using Zod) and then delegates business logic to a corresponding Service class.

```mermaid
graph TD
    Client["Client (Browser/API)"] -- "HTTP Request" --> Express["Express App (createApp)"]
    Express -- "Middleware" --> Auth["authMiddleware"]
    Auth -- "Route Match" --> NovelRouter["Novel Router (novel.ts)"]
    
    subgraph SubRouters ["Novel Sub-Routers"]
        Base["Base (NovelCoreCrudService)"]
        Planning["Planning (NovelCoreStorylineService)"]
        Chapter["Chapter (NovelCoreGenerationService)"]
        Character["Character (NovelCoreCharacterService)"]
    end
    
    NovelRouter --> SubRouters
    SubRouters -- "Call" --> NovelCoreService["NovelCoreService"]
    NovelCoreService -- "Delegate" --> SubServices["Sub-Services (Crud/Storyline/etc)"]
    SubServices -- "ORM" --> Prisma["Prisma Client (prisma.js)"]
    Prisma -- "Query" --> DB[("SQLite DB")]
```
Sources: [server/src/app.ts:78-162](), [server/src/services/novel/NovelCoreService.ts:29-36](), [server/src/services/novel/NovelService.ts:14-19]()

## Novel Sub-Routers

The `novelRouter` (mounted at `/api/novels`) is a composite router that registers specialized sub-routers to handle the complex lifecycle of a novel.

### 1. Base & Framing Routes
Handles the basic CRUD operations for novels and high-level framing.
- **Key Functions**: `listNovels`, `createNovel`, `getNovelById`, `updateNovel`, `deleteNovel`.
Sources: [server/src/services/novel/NovelCoreService.ts:38-80]()

### 2. Storyline & Planning Routes
Manages the hierarchical structure, including draft versions, impact analysis, and activation.
- **Routes**: `/api/novels/:id/storyline`.
- **Key Functions**: `listStorylineVersions`, `createStorylineDraft`, `analyzeStorylineImpact`.
Sources: [server/src/services/novel/NovelCoreService.ts:50-72]()

### 3. Chapter & Generation Routes
Provides endpoints for the Chapter Editor and streaming generation.
- **Key Functions**: `listChapters`, `createChapter`, `updateChapter`, `createChapterStream`, `createBeatStream`.
Sources: [server/src/services/novel/NovelCoreService.ts:82-96](), [server/src/services/novel/NovelCoreService.ts:146-160]()

### 4. Character Routes
Manages character casts, evolution, and world consistency checks.
- **Key Functions**: `listCharacters`, `syncCharacterTimeline`, `evolveCharacter`, `checkCharacterAgainstWorld`.
Sources: [server/src/services/novel/NovelCoreService.ts:98-136]()

## LLM & Settings Routes

The `/api/settings` and `/api/llm` routes manage the bridge between the application and external AI providers.

### Model Routing and Connectivity
The system uses a `ModelRouteConfig` to map specific `TaskType` (e.g., `planner`, `writer`) to specific models.
- **Connectivity Check**: `GET /api/llm/model-routes` returns configured routes, while `testModelRouteConnectivity` performs real-time latency and capability (JSON mode) tests.
Sources: [client/src/api/settings.ts:121-167](), [server/tests/routes.test.js:53-66]()

### RAG & Embedding Settings
The `/api/settings/rag` routes manage the vector database configuration and embedding models.
- **Behavior**: Saving RAG settings (PUT) can trigger an automatic reindex of knowledge documents.
Sources: [server/src/routes/settings.ts:72-98](), [server/tests/routes.test.js:110-167]()

## Task & Recovery API

The `/api/tasks` prefix provides a unified interface for monitoring and recovering background processes.

### Read-Path Performance Boundaries
To maintain UI responsiveness, certain read paths (like listing tasks) are strictly isolated from expensive "heal" or "repair" operations.
- **Rule**: `GET /api/tasks` only returns light projections from the database. State repair is reserved for explicit user actions or background workers.
Sources: [docs/wiki/architecture/read-path-performance-boundaries.md:7-18]()

### Recovery Mechanism
The system identifies "stuck" tasks (e.g., due to server crash) as recovery candidates.
- **Endpoints**: `GET /api/tasks/recovery-candidates`, `POST /api/tasks/:id/resume`.
Sources: [client/src/components/layout/TaskRecoveryContext.tsx:4-8]()

## Implementation Mapping

This diagram maps REST API route concepts to their underlying code implementation entities.

```mermaid
graph LR
    subgraph "API Routes (Express)"
        R_Novel["/api/novels"]
        R_Settings["/api/settings"]
        R_Tasks["/api/tasks"]
    end

    subgraph "Service Layer (Node.js)"
        S_Core["NovelCoreService"]
        S_Bal["ProviderBalanceService"]
        S_Rec["RecoveryTaskService"]
    end

    subgraph "Data Layer (Prisma)"
        M_Novel["Novel Model"]
        M_Job["GenerationJob Model"]
        M_Task["NovelWorkflowTask Model"]
    end

    R_Novel --> S_Core
    R_Settings --> S_Bal
    R_Tasks --> S_Rec

    S_Core --> M_Novel
    S_Core --> M_Job
    S_Rec --> M_Task
```
Sources: [server/src/app.ts:119-150](), [server/src/services/novel/NovelCoreService.ts:29-36](), [server/src/services/task/RecoveryTaskService.ts:49]() (referenced)

## Middleware and Error Handling

### Authentication & Validation
- **Auth**: `authMiddleware` protects sensitive routes.
- **Validation**: `validate` middleware uses Zod schemas (e.g., `ragSettingsSchema`, `upsertApiKeySchema`) to enforce payload contracts before reaching services.
Sources: [server/src/routes/settings.ts:17-19](), [server/src/routes/settings.ts:56-98]()

### Global Error Handler
The `errorHandler` (mounted in `app.ts`) catches all unhandled exceptions, formatting them into a standard `ApiResponse` structure with an `error` string and `success: false` flag.
Sources: [server/src/app.ts:10](), [server/src/app.ts:151-159]()

Sources:
- [server/src/app.ts:1-162]()
- [server/src/routes/settings.ts:1-106]()
- [server/src/services/novel/NovelCoreService.ts:29-200]()
- [client/src/api/settings.ts:1-250]()
- [docs/wiki/architecture/read-path-performance-boundaries.md:1-40]()
- [client/src/components/layout/TaskRecoveryContext.tsx:1-168]()
- [server/tests/routes.test.js:53-167]()

---

# Page: Shared Types & Frontend API Client

# Shared Types & Frontend API Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/api/novelDirector.ts
- client/src/components/autoDirector/DirectorRuntimeProjectionCard.tsx
- client/src/pages/novels/components/ChapterExecutionActionPanel.tsx
- client/src/pages/novels/components/chapterExecution.shared.tsx
- server/src/agents/tools/directorRuntimeToolSchemas.ts
- server/src/agents/tools/directorRuntimeTools.ts
- server/src/app.ts
- server/src/services/novel/director/runtime/DirectorEventProjectionService.ts
- server/tests/directorEventProjection.test.js
- shared/index.ts
- shared/types/directorRuntime.ts

</details>



The `shared/` package acts as the single source of truth for data structures, enums, and validation schemas used by both the React frontend and the Express backend. This ensures type safety across the network boundary and simplifies the implementation of the frontend API client.

## Shared Type System

The shared package is organized by domain, providing TypeScript interfaces and Zod schemas for every major subsystem. These are exported via a central entry point at [shared/index.ts:1-31]().

### Core Domain Types

| Domain | File | Key Entities |
| :--- | :--- | :--- |
| **Novel & Framing** | `novel.ts` | `Novel`, `Chapter`, `AuditReport`, `StoryStateSnapshot` |
| **Director Runtime** | `directorRuntime.ts` | `DirectorArtifactRef`, `DirectorStepRun`, `DirectorRuntimeProjection`, `DirectorPolicyMode` |
| **AI Director** | `novelDirector.ts` | `DirectorCandidatesRequest`, `DirectorTakeoverRequest`, `DirectorQualityLoopBudgetNextAction` |
| **Chapter Runtime** | `chapterRuntime.ts` | `ChapterRuntimePackage`, `ChapterRuntimeContext`, `GenerationContextPackage` |
| **Volume Planning** | `volumePlanning.ts` | `VolumePlan`, `VolumeGenerationScope`, `ChapterSkeleton` |
| **LLM & Tasks** | `llm.ts`, `task.ts` | `LLMProvider`, `TaskStatus`, `UnifiedTaskDetail`, `ModelRouteConfig` |
| **Creative Hub** | `agent.ts` | `AgentPlan`, `PlannedAction`, `AgentRun` |

### Director Runtime & Artifacts
The `directorRuntime.ts` file defines the lifecycle of AI-generated assets. It includes `DIRECTOR_ARTIFACT_TYPES` such as `book_contract`, `story_macro`, and `chapter_draft` [shared/types/directorRuntime.ts:14-30](). The `DirectorArtifactRef` interface tracks versioning, status (draft/active/stale), and content references [shared/types/directorRuntime.ts:45-71]().

### Chapter Runtime & Execution Flow
The `chapterRuntime.ts` file defines the `ChapterRuntimePackage` used to pass full context to the writer [shared/types/chapterRuntime.ts:182-187](). In the frontend, `resolveChapterExecutionFlow` uses these types to determine the current stage (writing, review, repair, etc.) and UI labels [client/src/pages/novels/components/chapterExecution.shared.tsx:166-230]().

Sources: [shared/index.ts:1-31](), [shared/types/directorRuntime.ts:1-134](), [client/src/pages/novels/components/chapterExecution.shared.tsx:81-164]()

---

## Frontend API Client

The frontend communicates with the backend through a modular API client built on `axios` and `react-query`.

### API Module Structure
The client-side API is partitioned into services that mirror the backend router structure:
- **Novel Director**: `api/novelDirector.ts` handles the complex state of the AI Director, including `getDirectorRuntimeProjection` and `startDirectorTakeover` [client/src/api/novelDirector.ts:133-179]().
- **Settings**: `api/settings.ts` manages LLM providers and RAG configuration.
- **Tasks**: `api/tasks.ts` provides hooks for monitoring long-running AI jobs.

### React-Query `queryKeys` Pattern
To maintain a predictable cache, the system uses a centralized `queryKeys` object. This ensures that cache invalidation is consistent across different components. For example, the `DirectorRuntimeProjectionCard` relies on data fetched via these keys to display the `headline`, `progressSummary`, and `qualityDebtSummary` [client/src/components/autoDirector/DirectorRuntimeProjectionCard.tsx:193-220]().

**Director Runtime Entity Mapping**
```mermaid
graph TD
    subgraph "Frontend (React)"
        A["DirectorRuntimeProjectionCard.tsx"] -- "renders" --> B["DirectorRuntimeProjection"]
        C["api/novelDirector.ts"] -- "calls" --> D["GET /api/novels/director/tasks/:id"]
    end

    subgraph "Shared Layer (Code Entities)"
        B -.-> E["shared/types/directorRuntime.ts: DirectorRuntimeProjection"]
        F["shared/types/directorRuntime.ts: DirectorStepRun"]
        G["shared/types/directorRuntime.ts: DirectorEvent"]
    end

    subgraph "Backend (Express)"
        H["server/src/app.ts: novelDirectorRouter"] --> I["NovelDirectorService.ts"]
        I --> J["DirectorEventProjectionService.ts"]
    end

    D -- "HTTP Request" --> H
    J -- "builds" --> B
    J -.-> F
    J -.-> G
```
Sources: [client/src/api/novelDirector.ts:29-54](), [server/src/app.ts:130-132](), [server/src/services/novel/director/runtime/DirectorEventProjectionService.ts:1-15]()

---

## Director Event Projection

The `DirectorEventProjectionService` is a critical backend component that transforms raw execution data into a "Projection" that the frontend can easily consume.

### Projection Logic
1. **Status Resolution**: Determines if the director is `running`, `waiting_approval`, or `blocked` based on the latest `DirectorStepRun` [server/src/services/novel/director/runtime/DirectorEventProjectionService.ts:51-74]().
2. **Headline Generation**: Creates human-readable strings like "等待确认：执行章节生成批次" [server/src/services/novel/director/runtime/DirectorEventProjectionService.ts:108-130]().
3. **Risk & Debt**: Aggregates `qualityDebtSummary` (deferred chapters) and `qualityBudgetSummary` (remaining repair attempts) [server/src/services/novel/director/runtime/DirectorEventProjectionService.ts:197-217]().

### Tool Integration
The `directorRuntimeTools.ts` exposes these projections to the Agent system, allowing the AI to "see" the current state of the workspace and recommend the `nextAction` [server/src/agents/tools/directorRuntimeTools.ts:151-168]().

**System Logic: Natural Language to Code Entity**
```mermaid
graph LR
    subgraph "Natural Language / UI Concepts"
        N1["'The Director is stuck'"]
        N2["'Quality Debt'"]
        N3["'Next Recommended Step'"]
    end

    subgraph "Code Entity Space"
        E1["DirectorRuntimeProjection.blockedReason"]
        E2["DirectorRuntimeProjection.qualityDebtSummary"]
        E3["DirectorNextAction"]
        E4["DirectorStepRun.status = 'waiting_approval'"]
    end

    subgraph "Logic Providers"
        P1["DirectorEventProjectionService.ts"]
        P2["directorRuntimeTools.ts"]
    end

    N1 --> E1
    N1 --> E4
    N2 --> E2
    N3 --> E3
    P1 -- "populates" --> E1
    P1 -- "populates" --> E2
    P2 -- "interprets" --> E3
```
Sources: [server/src/services/novel/director/runtime/DirectorEventProjectionService.ts:76-87](), [server/src/agents/tools/directorRuntimeTools.ts:109-119](), [server/tests/directorEventProjection.test.js:30-72]()

---

## Chapter Execution Data Flow

The frontend `ChapterExecutionActionPanel` coordinates the generation and repair of chapters using shared types to manage button states and actions.

### Execution Lifecycle
- **Preparation**: Checks if the chapter is `unplanned` or lacks `taskSheet`/`sceneCards` [client/src/pages/novels/components/ChapterExecutionActionPanel.tsx:141-150]().
- **Generation**: Triggers `onGenerateSelectedChapter` which sets the status to `generating` [client/src/pages/novels/components/chapterExecution.shared.tsx:200-210]().
- **Audit & Repair**: If `chapterStatus` is `needs_repair`, it suggests an `onAutoRepair` action [client/src/pages/novels/components/ChapterExecutionActionPanel.tsx:116-123]().

| Shared Type / Function | Role | Source |
| :--- | :--- | :--- |
| `resolveChapterExecutionFlow` | Maps chapter state to UI progress stages | [client/src/pages/novels/components/chapterExecution.shared.tsx:166-180]() |
| `DirectorPolicyMode` | Controls if the Director runs automatically or waits | [shared/types/directorRuntime.ts:5-12]() |
| `DirectorArtifactRef` | Links generated content back to the Director run | [shared/types/directorRuntime.ts:45-55]() |

Sources: [client/src/pages/novels/components/ChapterExecutionActionPanel.tsx:80-169](), [client/src/pages/novels/components/chapterExecution.shared.tsx:1-41]()

---

# Page: Testing & Developer Tooling

# Testing & Developer Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/desktop-beta-release.yml
- .github/workflows/desktop-release.yml
- desktop/electron-builder.config.cjs
- desktop/scripts/publish-desktop-release.cjs
- desktop/scripts/run-electron-builder.cjs
- desktop/src/main.ts
- desktop/src/runtime/dataImport.ts
- desktop/src/runtime/logRetention.ts
- desktop/src/runtime/logging.ts
- docs/wiki/debugging/log-retention.md
- scripts/run-with-log.cjs
- scripts/update-desktop-release-notes.cjs
- server/src/db/runtimeMigrations.ts
- server/src/llm/sessionLogFile.ts
- server/src/platform/logging/logRetention.ts
- server/tests/logRetention.test.js
- server/tests/runtimeMigrations.test.js

</details>



This section provides an overview of the quality assurance infrastructure, logging systems, and developer utilities within the AI Novel Writing Assistant. The codebase employs a multi-layered testing strategy and a robust release pipeline for the desktop application.

## Test Suite Architecture

The testing infrastructure is primarily located in the `server/tests` directory and is powered by the native `node:test` runner. The suite is divided into functional areas including service integration, prompt governance, and system migrations.

### System Interaction Diagram: Test Runtime

The following diagram illustrates how the test suite and developer tools interact with core server components and the desktop runtime.

```mermaid
graph TD
    subgraph "Test Runner (node:test)"
        T1["novelPipelineRuntime.test.js"]
        T2["logRetention.test.js"]
        T3["runtimeMigrations.test.js"]
    end

    subgraph "Server Entities"
        NPRS["NovelPipelineRuntimeService"]
        LRS["logRetention.ts"]
        RMS["runtimeMigrations.ts"]
        P["better-sqlite3 / Prisma"]
    end

    subgraph "Developer Tooling"
        RWL["run-with-log.cjs"]
        EBC["run-electron-builder.cjs"]
    end

    T1 -->|Validates| NPRS
    T2 -->|Tests| LRS
    T3 -->|Tests| RMS
    RWL -->|Wraps| NPRS
    EBC -->|Patches| "electron-builder"
    RMS -->|Manages| P
```

**Sources:** [server/tests/logRetention.test.js:1-10](), [server/tests/runtimeMigrations.test.js:1-15](), [desktop/scripts/run-electron-builder.cjs:49-62]()

---

## Server Test Suite

The server test suite focuses on the reliability of long-running generation pipelines and data integrity. A critical component is the `runtimeMigrations.ts` which handles SQLite schema updates outside of standard Prisma migrations for the desktop environment [server/src/db/runtimeMigrations.ts:22-108]().

### Key Test Coverage
| Test File | Target Component | Purpose |
| :--- | :--- | :--- |
| `novelPipelineRuntime.test.js` | `NovelPipelineRuntimeService` | Verifies job recovery and `watchdog` stale job detection. |
| `logRetention.test.js` | `logRetention.ts` | Validates rotation of oversized logs and cleanup of expired files [server/tests/logRetention.test.js:25-59](). |
| `runtimeMigrations.test.js` | `runtimeMigrations.ts` | Ensures manual SQL backfills (e.g., `Character` arc fields) are applied correctly [server/src/db/runtimeMigrations.ts:23-37](). |

For details, see [Server Test Suite (#9.1)].

**Sources:** [server/tests/logRetention.test.js:96-111](), [server/src/db/runtimeMigrations.ts:124-137]()

---

## Logging & Session Debugging

The assistant implements a specialized logging system to track LLM interactions and system health. This is managed by `run-with-log.cjs` for CLI sessions and `sessionLogFile.ts` for the server runtime.

*   **LLM Debugging**: The system writes dedicated `.llm.jsonl` and `.llm-repair.jsonl` files to capture raw prompt exchanges [server/src/llm/sessionLogFile.ts:161-188]().
*   **Retention Policy**: Logs are automatically cleaned up based on age (default 30 days for standard, 14 days for LLM) [server/src/platform/logging/logRetention.ts:4-7]().
*   **Rotation**: Active log files are rotated once they exceed a size threshold (default 50MB) to prevent disk exhaustion [server/src/platform/logging/logRetention.ts:204-224]().

**Sources:** [scripts/run-with-log.cjs:26-36](), [server/src/llm/sessionLogFile.ts:82-91](), [desktop/src/runtime/logging.ts:24-30]()

---

## Desktop App & Release Pipeline

The desktop application uses Electron and a custom release pipeline defined in GitHub Actions. It features a complex bootstrap process that manages a local Express server and SQLite database.

### Release Workflow
The project uses `desktop-release.yml` and `desktop-beta-release.yml` to automate builds.
1.  **Icon Generation**: Python scripts generate multi-resolution assets [desktop/scripts/generate-desktop-icons.py]().
2.  **Patching**: `run-electron-builder.cjs` patches `app-builder-lib` to support custom NSIS templates and file traversal [desktop/scripts/run-electron-builder.cjs:49-62]().
3.  **Signing**: Windows releases are signed using `CSC_LINK` certificates unless explicitly opted out [desktop/electron-builder.config.cjs:16-34]().

### System Mapping: Desktop Runtime

```mermaid
graph LR
    MAIN["main.ts"] -->|Starts| SRV["runtime/server.ts"]
    MAIN -->|Checks| UPD["runtime/updater.ts"]
    MAIN -->|Manages| DATA["runtime/dataImport.ts"]
    SRV -->|Configures| PORT["resolveDesktopServerPort"]
    DATA -->|Imports| DB["better-sqlite3"]
    
    subgraph "Release Assets"
        EBCONFIG["electron-builder.config.cjs"]
        NSIS["NSIS Templates"]
    end
    
    EBCONFIG -->|Defines| NSIS
```

For details, see [Desktop App & Release Pipeline (#9.3)].

**Sources:** [.github/workflows/desktop-release.yml:51-64](), [desktop/src/main.ts:111-141](), [desktop/electron-builder.config.cjs:83-115]()

---

## Prompt Governance & Registry Tests

The `prompting.test.js` suite ensures that `PromptAsset` definitions remain consistent. It verifies registry integrity and ensures that structured prompts return data compliant with the system's Zod schemas.

For details, see [Prompt Governance & Registry Tests (#9.2)].

**Sources:** [server/src/llm/sessionLogFile.ts:190-210]()

---

# Page: Server Test Suite

# Server Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- server/scripts/director-chapter-draft-baseline-backfill.cjs
- server/scripts/director-recovery-sample-audit.cjs
- server/src/services/audit/AuditService.ts
- server/src/services/novel/chapterWritingGraph.ts
- server/src/services/novel/director/recovery/novelDirectorDownstreamReset.ts
- server/src/services/novel/director/recovery/novelDirectorRecovery.ts
- server/src/services/novel/director/runtime/DirectorNodeRunner.ts
- server/src/services/novel/director/runtime/DirectorPolicyEngine.ts
- server/src/services/novel/director/runtime/DirectorRuntimePersistence.ts
- server/src/services/novel/director/runtime/DirectorRuntimeService.ts
- server/src/services/novel/director/runtime/DirectorRuntimeSnapshotMerge.ts
- server/src/services/novel/director/runtime/DirectorRuntimeStore.ts
- server/src/services/novel/director/runtime/novelDirectorContinueRuntime.ts
- server/src/services/novel/director/runtime/novelDirectorTakeover.ts
- server/src/services/novel/director/workflowStepRuntime/DirectorCoreStepModuleRuntime.ts
- server/src/services/novel/director/workflowStepRuntime/WorkflowStepModule.ts
- server/src/services/novel/director/workflowStepRuntime/directorCandidateStepModules.ts
- server/src/services/novel/director/workflowStepRuntime/directorExecutionStepModules.ts
- server/src/services/novel/director/workflowStepRuntime/directorPlanningStepModules.ts
- server/src/services/novel/director/workflowStepRuntime/directorStructuredOutlineStepFactory.ts
- server/src/services/novel/director/workflowStepRuntime/directorStructuredOutlineStepModules.ts
- server/src/services/novel/director/workflowStepRuntime/directorWorkflowPlans.ts
- server/src/services/novel/director/workflowStepRuntime/directorWorkflowStepIds.ts
- server/src/services/novel/director/workflowStepRuntime/directorWorkflowStepModules.ts
- server/src/services/novel/director/workflowStepRuntime/directorWorkflowStepRegistry.ts
- server/src/services/novel/director/workflowStepRuntime/directorWorkflowStepShared.ts
- server/src/services/novel/novelCorePipelineService.ts
- server/src/services/novel/novelCoreShared.ts
- server/src/services/novel/pipelineJobState.ts
- server/src/services/novel/production/GenerationDecisionEngine.ts
- server/src/services/novel/runtime/ChapterArtifactSyncService.ts
- server/src/services/novel/runtime/ChapterRuntimeCoordinator.ts
- server/src/services/novel/runtime/chapterRuntimePipeline.ts
- server/tests/chapterRuntimeCoordinator.test.js
- server/tests/chapterRuntimePipeline.test.js
- server/tests/directorChapterDraftBaselineBackfill.test.js
- server/tests/directorNodeRunner.test.js
- server/tests/directorRecoverySampleAudit.test.js
- server/tests/directorRuntimePersistenceRace.test.js
- server/tests/directorRuntimePolicy.test.js
- server/tests/directorRuntimeStore.test.js
- server/tests/directorWorkflowStepModules.test.js
- server/tests/generationDecisionEngine.test.js
- server/tests/novelDirectorAutoExecution.test.js
- server/tests/novelDirectorRecovery.test.js
- server/tests/novelDirectorRuntimeOrchestrator.test.js
- server/tests/novelDirectorTakeoverReset.test.js
- server/tests/novelPipelineState.test.js

</details>



The Server Test Suite ensures the reliability of the novel generation pipeline, the integrity of the state machine, and the quality of AI-generated assets. It covers critical path components including the `NovelDirectorService` workflows, the `ChapterRuntimeCoordinator` runtimes, RAG indexing logic, and character cast quality gates.

## Core Runtime & Recovery Tests

These tests focus on the resilience of the generation services, specifically how they handle server restarts, task timeouts, and state recovery.

### Chapter Runtime & Pipeline
The `ChapterRuntimeCoordinator` manages the lifecycle of chapter generation, including drafting, reviewing, and repairing [server/src/services/novel/runtime/ChapterRuntimeCoordinator.ts:54-60]().

*   **Coordinator Orchestration**: The `ChapterStreamGenerationOrchestrator` handles the initial stream creation and content finalization [server/src/services/novel/runtime/ChapterRuntimeCoordinator.ts:82-90]().
*   **Pipeline Logic**: `runPipelineChapterWithRuntime` executes a sequential flow: generation -> review -> repair [server/src/services/novel/runtime/chapterRuntimePipeline.ts:147-153]().
*   **Empty Content Handling**: Tests in `chapterRuntimePipeline.test.js` verify that the system retries generation if the LLM returns empty content, up to `EMPTY_CONTENT_GENERATION_RETRY_LIMIT` [server/src/services/novel/runtime/chapterRuntimePipeline.ts:137-137]().
*   **Repair Escalation**: Verifies that "patch" failures (partial text replacement) are escalated to "heavy_repair" (full rewrite) when anchor points cannot be matched [server/tests/chapterRuntimePipeline.test.js:243-243]().

### Novel Pipeline State & Progress
Tests in `novelPipelineState.test.js` and `novelPipelineProgress.test.js` ensure that the `NovelCorePipelineService` maintains accurate progress tracking and status transitions.

*   **Job Reconciliation**: `reconcileActivePipelineJobsForRange` detects duplicate jobs for the same novel/chapter range and cancels redundant ones [server/src/services/novel/novelCorePipelineService.ts:114-125]().
*   **Heartbeat Mechanism**: A periodic heartbeat updates `heartbeatAt` to prevent the watchdog from marking active jobs as stale [server/src/services/novel/novelCorePipelineService.ts:26-26]().
*   **State Transitions**: Verifies that `listRecoverablePipelineJobs` identifies jobs in `queued` or `running` status that have stalled [server/src/services/novel/novelCorePipelineService.ts:168-181]().

**Sources**: [server/src/services/novel/runtime/ChapterRuntimeCoordinator.ts:54-103](), [server/src/services/novel/runtime/chapterRuntimePipeline.ts:147-183](), [server/src/services/novel/novelCorePipelineService.ts:114-186]().

## Director Workflow & Recovery

The AI Director system uses a modular step architecture to manage complex multi-stage novel creation tasks.

### Workflow Step Modules
The system defines discrete units of work called `WorkflowStepModule` [server/src/services/novel/director/workflowStepRuntime/WorkflowStepModule.ts:17-27]().

*   **Step Registry**: `directorWorkflowStepModuleRegistry` contains definitions for global tasks (candidate generation) and entity-specific tasks (chapter drafting) [server/tests/directorWorkflowStepModules.test.js:34-47]().
*   **Readiness Inspection**: Every module implements `inspectReadiness` to check for required artifacts before execution [server/src/services/novel/director/workflowStepRuntime/directorExecutionStepModules.ts:142-153]().
*   **Takeover Mechanism**: `DIRECTOR_TAKEOVER_STEP_MODULE` allows the system to resume a workflow from a specific manual entry point if the automated director fails [server/src/services/novel/director/workflowStepRuntime/directorCandidateStepModules.ts:5-6]().

### Recovery Sample Audits
The `directorRecoverySampleAudit.test.js` validates the logic used to diagnose failed workflows.

*   **Classification**: The `buildDirectorRecoverySampleAudit` function categorizes tasks based on error types, such as foreign key violations or transport timeouts [server/tests/directorRecoverySampleAudit.test.js:46-92]().
*   **Stale Command Detection**: Identifies commands that are no longer relevant due to newer state updates [server/tests/directorRecoverySampleAudit.test.js:119-126]().

### Data Flow: Director Runtime Execution
This diagram illustrates how the `NovelDirectorRuntimeOrchestrator` interacts with step modules and artifacts.

**Title: Director Orchestration Flow**
```mermaid
graph TD
    subgraph "Code Entity Space (Server)"
        NDRO["NovelDirectorRuntimeOrchestrator"]
        WSM["WorkflowStepModule"]
        DCSR["DirectorCoreStepModuleRuntime"]
    end

    subgraph "Data Models (Prisma)"
        DA_DB[("DirectorArtifact Table")]
        GJ_DB[("GenerationJob Table")]
    end

    subgraph "Phases"
        CP["Chapter Execution"]
        SO["Structured Outline"]
    end

    NDRO -->|runStepModule| WSM
    WSM -->|inspectReadiness| DA_DB
    WSM -->|execute| DCSR
    DCSR -->|runPipelineChapter| GJ_DB
    GJ_DB -->|onDone| DA_DB
```
**Sources**: [server/src/services/novel/director/runtime/novelDirectorRuntimeOrchestrator.ts:50-87](), [server/src/services/novel/director/workflowStepRuntime/directorExecutionStepModules.ts:118-140](), [server/src/services/novel/director/workflowStepRuntime/DirectorCoreStepModuleRuntime.ts:119-152]().

## Content Quality & Writing Constraints

### Chapter Writing Graph
The `ChapterWritingGraph` enforces stylistic and structural constraints during the generation process [server/src/services/novel/chapterWritingGraph.ts:107-108]().

*   **Opening Diversity**: `enforceOpeningDiversity` checks the current chapter's beginning against previous ones to prevent repetitive narrative hooks [server/src/services/novel/chapterWritingGraph.ts:117-123]().
*   **Target Length Control**: `enforceTargetLength` calculates the "missing word gap" and triggers continuation prompts if the LLM output is shorter than the `targetWordCount` [server/src/services/novel/chapterWritingGraph.ts:148-175]().
*   **Anti-Copy Guard**: `NovelContinuationService` rewrites content if it too closely resembles the training data or previous segments [server/src/services/novel/chapterWritingGraph.ts:131-138]().

### Character Cast Quality
The `characterCastQuality.ts` service implements a strict "Quality Gate" for AI-generated character suggestions.

*   **Abstract Name Detection**: Blocks characters with names like "功能位" (Function Slot) or "催化剂" (Catalyst) using `ABSTRACT_NAME_PATTERNS` [server/src/services/novel/characterPrep/characterCastQuality.ts:75-93]().
*   **Identity Anchors**: The system parses the user's story input to find "anchors" (e.g., "becoming a eunuch") and ensures generated characters fulfill these roles [server/src/services/novel/characterPrep/characterCastQuality.ts:202-229]().

### Data Flow: Writing Constraints Implementation
This diagram shows how natural language constraints are applied during the chapter drafting phase.

**Title: Natural Language to Generation Constraints**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Contract["'Fast-paced, high-pressure, 3000 words'"]
    end

    subgraph "Code Entity Space (Constraint Logic)"
        BLI["buildLengthInstruction"]
        EOD["enforceOpeningDiversity"]
        CWG["ChapterWritingGraph"]
    end

    subgraph "LLM Interaction"
        PR["PromptRunner"]
        Draft["Chapter Draft Text"]
    end

    Contract --> BLI
    BLI -->|wordRange| CWG
    EOD -->|diversityPenalty| CWG
    CWG --> PR
    PR --> Draft
    Draft -->|similarityCheck| EOD
```
**Sources**: [server/src/services/novel/chapterWritingGraph.ts:76-93](), [server/src/services/novel/chapterWritingGraph.ts:148-190](), [server/tests/chapterRuntimeCoordinator.test.js:137-148]().

## Infrastructure & API Tests

### RAG & Document Processing
`RagIndexService` tests verify the document ingestion pipeline.

*   **Batching**: Ensures `embedTextsInBatches` correctly slices text arrays according to the configured embedding batch size [server/src/services/rag/RagIndexService.ts:159-189]().
*   **Progress Tracking**: Verifies that the current indexing stage (`chunking`, `embedding`) is serialized into the job payload [server/src/services/rag/RagIndexService.ts:122-138]().

### Route Integration
Route tests verify the Express API surface and middleware.

*   **Novel Router**: Mounts sub-routers for production, planning, and director management [server/src/app.ts:114-118]().
*   **Error Handling**: Confirms that `errorHandler` correctly formats system errors into a standard API response [server/src/app.ts:131-139]().

**Sources**: [server/src/services/rag/RagIndexService.ts:80-157](), [server/src/app.ts:63-142]().

---

# Page: Prompt Governance & Registry Tests

# Prompt Governance & Registry Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/api/promptWorkbench.ts
- client/src/pages/promptWorkbench/PromptWorkbenchPage.tsx
- docs/wiki/prompts/novel-generation-quality-guards.md
- server/src/prompting/PromptWorkbenchService.ts
- server/src/prompting/core/contextBudget.ts
- server/src/prompting/core/promptRunner.ts
- server/src/prompting/core/promptTypes.ts
- server/src/prompting/prompts/novel/chapterLayeredContext.ts
- server/src/routes/promptWorkbench.ts
- server/src/services/novel/runtime/GenerationContextAssembler.ts
- server/src/services/styleEngine/StyleDetectionService.ts
- server/src/services/styleEngine/StyleRewriteService.ts
- server/tests/chapterLayeredContext.test.js
- server/tests/promptContextBrokerRuntime.test.js
- server/tests/promptWorkbench.test.js
- server/tests/prompting.test.js
- shared/types/chapterRuntime.ts

</details>



The Prompt Governance and Registry system ensures that all AI interactions within the application are centralized, versioned, and strictly decoupled from business logic. This subsystem provides a structured way to manage `PromptAsset` objects, enforce architectural boundaries through automated tests, and maintain a reliable registry for the AI Director, Agent, and Chapter Runtime.

## 1. Prompt Registry Architecture

The registry acts as a central lookup table for all versioned prompt assets. Instead of hardcoding prompt strings in services, the codebase uses a key-based lookup (e.g., `novel.volume.strategy@v2`) to retrieve the appropriate `PromptAsset` configuration.

### Registry Implementation
The registry is implemented in `server/src/prompting/registry.ts` and provides a unified interface for retrieving prompt metadata and rendering logic. It maps a unique string key (ID + Version) to a `PromptAsset` object [server/src/prompting/registry.ts:23-131]().

**Key Registry Components:**
*   **`PromptAsset`**: The core interface defining a prompt's ID, version, task type (writer, planner, review, etc.), language, context policy, and render function [server/src/prompting/core/promptTypes.ts:198-216]().
*   **`getRegisteredPromptAsset`**: The primary function used by the system to resolve a prompt by its identifier [server/src/prompting/registry.ts:133-135]().
*   **`PromptCatalogItem`**: A metadata-rich representation of an asset used by the developer workbench to display capabilities like Schema support and Repair policies [server/src/prompting/PromptWorkbenchService.ts:22-45]().

### Registry Data Flow
The following diagram illustrates how a service interacts with the registry and the `PromptRunner` to execute a structured prompt with built-in context assembly.

**Prompt Retrieval & Execution Flow**
```mermaid
graph TD
    Service["GenerationContextAssembler"] -- "buildChapterWriteContext" --> Runner["promptRunner.ts"]
    Runner -- "getRegisteredPromptAsset" --> Registry["PromptRegistry"]
    Registry -- "Returns" --> Asset["PromptAsset (chapterWriterPrompt)"]
    
    subgraph "Context Assembly"
        Runner -- "selectContextBlocks" --> Selector["contextSelection.ts"]
        Selector -- "Filter by Priority" --> Blocks["PromptContextBlock"]
    end

    Runner -- "render(input, context)" --> Messages["LangChain Messages"]
    Runner -- "invokeStructuredLlmDetailed" --> LLM["LLM Provider"]
    
    subgraph "Code Entity Space"
        Service
        Registry
        Asset
        Runner
        Selector
    end
```
Sources: [server/src/services/novel/runtime/GenerationContextAssembler.ts:27-37](), [server/src/prompting/core/promptRunner.ts:45-59](), [server/src/prompting/registry.ts:133-135]()

---

## 2. Prompt Governance Rules

To maintain long-term maintainability, the project enforces "Prompt Governance" via a dedicated test suite. These rules prevent "prompt leakage" where raw strings or LLM calls bypass the registry system.

### Governance Constraints
The governance suite [server/tests/prompting.test.js]() monitors the following:

| Rule | Enforcement | Implementation |
| :--- | :--- | :--- |
| **Registry Integrity** | Asserts that all critical assets (director, volume, style, world) are present in the registry [server/tests/prompting.test.js:88-145](). | `assert.ok(getRegisteredPromptAsset(id, version))` |
| **Schema Validation** | Ensures output schemas (e.g., `chapterArtifactDeltaOutputSchema`) correctly parse complex narrative states [server/tests/prompting.test.js:157-179](). | `zod.parse()` |
| **Context Layering** | Verifies that context blocks (e.g., `chapter_mission`, `volume_window`) are correctly prioritized and rendered [server/tests/chapterLayeredContext.test.js:14-112](). | `buildChapterWriterContextBlocks()` |
| **Budget Compliance** | Monitors that high-priority blocks do not exceed the token budget [server/src/prompting/core/contextBudget.ts:73-104](). | `buildCompressionLog()` |

### Governance Architecture Diagram
This diagram bridges the conceptual governance policies to the specific code entities that enforce them during the development lifecycle.

**Governance Enforcement Mechanism**
```mermaid
graph LR
    subgraph "Natural Language Space (Policies)"
        P1["'All prompts must be versioned'"]
        P2["'Narrative state must follow Schema'"]
        P3["'Context must fit LLM Budget'"]
    end

    subgraph "Code Entity Space (Enforcement)"
        T1["prompting.test.js"]
        T2["chapterLayeredContext.test.js"]
        C1["contextBudget.ts"]
        R1["PromptRegistry"]
        
        T1 -- "checkKeys" --> R1
        T1 -- "validate" --> S1["chapterArtifactDeltaOutputSchema"]
        T2 -- "renderBlocks" --> L1["chapterLayeredContext.ts"]
        L1 -- "estimateTokens" --> C1
    end

    P1 --> T1
    P2 --> T1
    P3 --> T2
```
Sources: [server/tests/prompting.test.js:80-155](), [server/src/prompting/core/contextBudget.ts:73-85](), [server/src/prompting/prompts/novel/chapterLayeredContext.ts:314-340]()

---

## 3. Context Management & Budgeting

A core part of prompt governance is managing the "Layered Context" to ensure LLMs have sufficient information without overflowing token limits.

### Context Blocks & Budgeting
Prompts are composed of `PromptContextBlock` entities. Each block has a `priority` and a `group` [server/src/prompting/core/promptTypes.ts:10-20]().
*   **Priority 99+**: Hard-required (e.g., Chapter Mission, Book Contract) [server/src/prompting/prompts/novel/chapterLayeredContext.ts:314-325]().
*   **Priority 50-90**: Situational (e.g., Character Dynamics, World Rules) [server/src/prompting/prompts/novel/chapterLayeredContext.ts:326-335]().
*   **Priority < 50**: Optional (e.g., RAG Context, Historical Issues).

The `buildCompressionLog` function simulates the selection process, recording which blocks were `dropped` or `summarized` to stay within the `totalBudgetTokens` [server/src/prompting/core/contextBudget.ts:73-104]().

### Quality Guard Mechanisms
The system implements specific "Guards" to prevent common LLM failures [docs/wiki/prompts/novel-generation-quality-guards.md:1-12]():
1.  **Completed Milestones**: Prevents LLMs from re-pursuing goals already marked as done [docs/wiki/prompts/novel-generation-quality-guards.md:26-35]().
2.  **Scene Pattern Blacklist**: Prevents repetitive scene setups (e.g., "主角走进旧仓库") [docs/wiki/prompts/novel-generation-quality-guards.md:36-45]().
3.  **Volume Key Milestone Guards**: Enforces pacing constraints defined in the volume strategy [docs/wiki/prompts/novel-generation-quality-guards.md:46-58]().

---

## 4. Developer Tooling: Prompt Workbench

The `PromptWorkbenchPage` provides a UI for developers to inspect and test prompt assets.

### Workbench Features
*   **Catalog Inspection**: Lists all registered prompts, their versions, and management status (e.g., "missing_slots") [client/src/pages/promptWorkbench/PromptWorkbenchPage.tsx:120-124]().
*   **Context Preview**: Visualizes how context blocks are assembled and which ones are dropped due to budget constraints [client/src/pages/promptWorkbench/PromptWorkbenchPage.tsx:231-250]().
*   **Slot Overrides**: Allows testing prompts with custom "slots" (inline value replacements) [client/src/pages/promptWorkbench/PromptWorkbenchPage.tsx:111-112]().
*   **Diagnosis**: Provides a `tracePreview` showing the exact `contextBlockIds` used in a generation [server/src/prompting/PromptWorkbenchService.ts:131-154]().

### Adding New Prompts
When adding a new prompt, developers must:
1.  Define the `PromptAsset` in `server/src/prompting/prompts/`.
2.  Register it in `server/src/prompting/registry.ts`.
3.  Add the key to the registry test suite in `server/tests/prompting.test.js` [server/tests/prompting.test.js:88-145]().
4.  (Optional) Define `editableSlots` if the prompt requires runtime customization [server/src/prompting/core/promptTypes.ts:42-49]().

Sources: [server/src/prompting/registry.ts:23-131](), [server/src/prompting/PromptWorkbenchService.ts:96-129](), [client/src/pages/promptWorkbench/PromptWorkbenchPage.tsx:175-212]()

---

# Page: Desktop App & Release Pipeline

# Desktop App & Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/desktop-beta-release.yml
- .github/workflows/desktop-release.yml
- client/src/components/layout/AppVersionBadge.tsx
- client/src/components/layout/Navbar.tsx
- client/src/components/layout/mobile/MobileSiteShell.tsx
- client/src/lib/constants.ts
- client/src/vite-env.d.ts
- client/vite.config.ts
- desktop/electron-builder.config.cjs
- desktop/scripts/publish-desktop-release.cjs
- desktop/scripts/run-electron-builder.cjs
- desktop/src/main.ts
- desktop/src/runtime/dataImport.ts
- desktop/src/runtime/logRetention.ts
- desktop/src/runtime/logging.ts
- docs/wiki/debugging/log-retention.md
- docs/wiki/workflows/desktop-release-versioning.md
- scripts/bump-desktop-version.cjs
- scripts/run-with-log.cjs
- scripts/trigger-desktop-release.cjs
- scripts/update-desktop-release-notes.cjs
- server/src/db/runtimeMigrations.ts
- server/src/llm/sessionLogFile.ts
- server/src/platform/logging/logRetention.ts
- server/tests/logRetention.test.js
- server/tests/runtimeMigrations.test.js

</details>



The AI Novel Writing Assistant is distributed as a cross-platform desktop application using **Electron**. This architecture allows for a local-first experience where the LLM orchestration, SQLite database, and vector store (RAG) run entirely on the user's machine while providing a native app shell.

## Desktop Application Architecture

The desktop application wraps the monorepo's frontend (`client/`) and backend (`server/`) into a single executable. It manages the lifecycle of the local Express server and provides bridge APIs for system-level operations like database migrations and log management.

### Local Server Lifecycle & Snapshots
The Electron main process (`desktop/src/main.ts`) is responsible for starting the backend server and monitoring its health. Communication between the renderer (UI) and the main process is handled via a set of "Snapshots" and "Subscribers" exposed through the `__AI_NOVEL_DESKTOP__` context bridge.

*   **Bootstrap Snapshot**: Tracks the application startup phases: `launching` → `starting-server` → `loading-ui` → `ready` [client/src/vite-env.d.ts:23-32]().
*   **Data Import Snapshot**: Manages the local SQLite database state, identifying if a fresh database was created or if a legacy database can be imported [client/src/vite-env.d.ts:33-39]().
*   **Updater Snapshot**: Tracks the state of the auto-update mechanism (e.g., `checking`, `downloading`, `update-available`) [client/src/vite-env.d.ts:54-68]().

### Runtime Configuration
The application detects its environment (Web vs. Desktop) at runtime to adjust API base URLs and feature availability.

| Constant | Description | Source |
| :--- | :--- | :--- |
| `APP_RUNTIME` | Set to `"desktop"` if running inside Electron, otherwise `"web"`. | [client/src/lib/constants.ts:49]() |
| `APP_VERSION` | Resolved from `desktop/package.json` or `VITE_APP_VERSION`. | [client/src/lib/constants.ts:51]() |
| `API_BASE_URL` | Defaults to `http://localhost:3000/api` for desktop. | [client/src/lib/constants.ts:112]() |

### System Integration Diagram
This diagram shows how the Electron Main process coordinates the internal server and the user interface.

**App Startup & Bridge Flow**
```mermaid
graph TD
    subgraph "Electron Main Process (desktop/src/main.ts)"
        Main["Main Entry"]
        Server["Express Server (server/)"]
        Migrations["Runtime Migrations"]
        Updater["Auto-Updater"]
    end

    subgraph "Renderer Process (client/)"
        UI["React UI"]
        Bridge["__AI_NOVEL_DESKTOP__ Bridge"]
    end

    Main -->|"1. Initialize"| Migrations
    Migrations -->|"2. Start"| Server
    Main -->|"3. Load"| UI
    UI <-->|"Invoke/Subscribe"| Bridge
    Bridge <-->|"IPC"| Main
    Server --- DB[("better-sqlite3 (dev.db)")]
```
Sources: [client/src/vite-env.d.ts:12-97](), [client/src/lib/constants.ts:29-54](), [desktop/src/main.ts:1-50]()

---

## Release Pipeline & Versioning

The project uses a strict versioning rule where `desktop/package.json` serves as the single source of truth for the entire stack's version [docs/wiki/workflows/desktop-release-versioning.md:9-11]().

### Version Management Scripts
Before a release, the version must be bumped using automated scripts to ensure consistency across the UI and the installer.

1.  **`pnpm release:desktop:bump X.Y.Z`**: Runs `scripts/bump-desktop-version.cjs` to update the version in `desktop/package.json`. It validates that the new version is a stable semver and greater than the current one [scripts/bump-desktop-version.cjs:91-96]().
2.  **`node scripts/trigger-desktop-release.cjs`**: Validates the environment (clean git tree, correct branch) and creates the git tag (e.g., `v0.3.20`) which triggers the GitHub Action [scripts/trigger-desktop-release.cjs:113-132]().

### GitHub Actions Workflows
Two primary workflows handle the automated build and distribution to GitHub Releases:

*   **Desktop Release (`desktop-release.yml`)**: Triggered by tags starting with `v*`. It builds the production installer, signs the Windows executable if credentials are provided, and publishes to the "release" channel [ .github/workflows/desktop-release.yml:5-18]().
*   **Desktop Beta Release (`desktop-beta-release.yml`)**: Triggered by `desktop-beta-v*` tags. It follows a similar path but targets the "beta" update channel [ .github/workflows/desktop-beta-release.yml:5-16]().

**Release Execution Flow**
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Script as trigger-desktop-release.cjs
    participant GHA as GitHub Actions
    participant EB as electron-builder

    Dev->>Script: Run with --dry-run
    Script-->>Dev: Validate Tag & Branch
    Dev->>Script: Run (Create Tag & Push)
    Script->>GHA: Trigger workflow (on push tags v*)
    GHA->>GHA: Setup Node 24 & pnpm
    GHA->>GHA: pnpm stage:desktop
    GHA->>EB: run-electron-builder.cjs
    EB->>GHA: .exe / .blockmap
    GHA->>Dev: Publish to GitHub Releases
```
Sources: [.github/workflows/desktop-release.yml:1-65](), [scripts/trigger-desktop-release.cjs:1-134](), [docs/wiki/workflows/desktop-release-versioning.md:15-20]()

---

## Electron Builder Configuration

The application uses `electron-builder` with a custom wrapper script `desktop/scripts/run-electron-builder.cjs` to handle environment-specific overrides and patching.

### Key Configuration Aspects
*   **NSIS Templates**: The script patches `electron-builder` at runtime to allow custom NSIS templates via `AI_NOVEL_EB_NSIS_TEMPLATES_DIR` [desktop/scripts/run-electron-builder.cjs:10-12]().
*   **Signing**: Windows releases require `CSC_LINK` and `CSC_KEY_PASSWORD` for code signing. The builder script normalizes these from various environment variable aliases [desktop/scripts/run-electron-builder.cjs:100-122]().
*   **Asset Generation**: Desktop icons are regenerated from source images using a Python script (`generate-desktop-icons.py`) during the CI process to ensure high-quality assets for all platforms [ .github/workflows/desktop-release.yml:48-52]().

### Build Environment Normalization
The `normalizeBuildEnvironment` function in the builder script determines if a release can proceed based on the channel and signing status:
*   **Beta Channel**: Allows unsigned releases by default.
*   **Release Channel**: Requires signing material unless `AI_NOVEL_ALLOW_UNSIGNED_RELEASE` is explicitly set to `true` [desktop/scripts/run-electron-builder.cjs:124-129]().

Sources: [desktop/scripts/run-electron-builder.cjs:90-140](), [desktop/electron-builder.config.cjs:1-30]()

---

## UI Versioning & Display

The frontend displays the current version in the `Navbar` and `MobileSiteShell` using the `AppVersionBadge` component.

*   **`AppVersionBadge.tsx`**: Formats the `APP_VERSION` string (e.g., adding a 'v' prefix) for display [client/src/components/layout/AppVersionBadge.tsx:8-14]().
*   **Vite Integration**: During web development, `vite.config.ts` injects the version from `desktop/package.json` into `import.meta.env.VITE_APP_VERSION` [client/vite.config.ts:68-70]().
*   **Desktop Injection**: In the desktop app, the version is provided by the Electron main process via `app.getVersion()` and injected into the renderer's `window.__AI_NOVEL_RUNTIME__` [docs/wiki/workflows/desktop-release-versioning.md:33]().

Sources: [client/src/components/layout/Navbar.tsx:28-31](), [client/src/components/layout/mobile/MobileSiteShell.tsx:65-68](), [client/src/lib/constants.ts:51]()

---

# Page: Adaptation Modules

# Adaptation Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/api/comic.ts
- client/src/api/drama.ts
- client/src/api/queryKeys.ts
- client/src/pages/comic/ComicImageGenerationNotice.tsx
- client/src/pages/comic/ComicProjectPage.tsx
- client/src/pages/comic/ComicWorkspacePage.tsx
- client/src/pages/comic/project/CharactersPanel.tsx
- client/src/pages/comic/project/EpisodeListPanel.tsx
- client/src/pages/comic/project/PanelsGridPanel.tsx
- client/src/pages/drama/DramaProjectPage.tsx
- client/src/pages/drama/components/DramaVisualPanel.tsx
- docs/wiki/workflows/comic-character-asset-pipeline.md
- docs/wiki/workflows/comic-panel-production-prompt-governance.md
- docs/wiki/workflows/short-drama-workspace.md
- server/src/modules/comic/http/comicRoutes.ts
- server/src/modules/drama/http/dramaRoutes.ts
- server/src/prisma/schema.prisma
- server/src/prisma/schema.sqlite.prisma
- server/src/prompting/prompts/comic/comic.prompts.ts
- server/src/services/adaptation/contracts/sourceBundle.ts
- server/src/services/adaptation/source/NovelSourceAdapter.ts
- server/src/services/adaptation/source/SourceContentPort.ts
- server/src/services/comic/ComicCharacterImageService.ts
- server/src/services/comic/ComicPanelImageService.ts
- server/src/services/comic/ComicPanelScriptService.ts
- server/src/services/drama/DramaVideoPromptService.ts
- server/src/services/drama/contracts/sourceBundle.ts
- server/src/services/drama/production/DramaBatchOrchestrator.ts
- server/src/services/drama/source/NovelSourceAdapter.ts
- server/src/services/drama/source/SourceContentPort.ts
- server/src/services/drama/video/VideoProviderPort.ts
- server/tests/adaptationDecoupling.test.js
- server/tests/comicDecoupling.test.js
- server/tests/dramaForge.test.js
- server/tests/dramaPipelineContract.test.js
- server/tests/novelAdaptationBoundary.test.js

</details>



The Adaptation Modules extend the core novel engine by providing specialized pipelines to transform written prose into visual media formats. Currently, the system supports two primary adaptation paths: **Comic (漫画)** and **Short Drama (短剧)**.

Both modules operate on a shared "Source-Bundle" abstraction, which decouples the adaptation process from the live novel state, allowing creators to freeze a version of the story before beginning the intensive visual production lifecycle.

## High-Level Adaptation Workflow

The transition from text to visual media follows a structured progression across both pipelines:

1.  **Source Ingestion**: Importing content from the Novel engine or raw text into a `SourceBundle` [server/src/prisma/schema.prisma:1008-1015]().
2.  **Strategic Planning**: Defining the adaptation's target audience, commercial "paywalls," and visual style [docs/wiki/workflows/short-drama-workspace.md:20-21]().
3.  **Structural Adaptation**: Converting chapters into episode outlines and subsequently into detailed scripts (panels for comics, shots for drama) [server/src/modules/drama/http/dramaRoutes.ts:11-18]().
4.  **Asset Production**: Generating consistent character designs and visual anchors [docs/wiki/workflows/comic-character-asset-pipeline.md:9-14]().
5.  **Media Generation**: Invoking external AI providers for images, video, and audio [server/src/services/drama/video/VideoProviderPort.ts:141-146]().

### Natural Language to Code Entity Space: Project Lifecycle

This diagram maps the conceptual adaptation phases to the underlying service architecture and data models.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Novel Content"] --> B["Adaptation Strategy"]
        B --> C["Visual Scripting"]
        C --> D["Media Assets"]
    end

    subgraph "Code Entity Space"
        direction TB
        E["NovelSourceAdapter"] --> F["DramaProject / ComicProject"]
        F --> G["DramaStrategyService / ComicEpisodePlanService"]
        G --> H["DramaStoryboardService / ComicPanelScriptService"]
        H --> I["DramaBatchOrchestrator / ComicBatchOrchestrator"]
        
        I --> J[("Prisma: DramaShot / ComicPanel")]
        I --> K["VideoProviderPort / ImageProvider"]
    end

    A -.-> E
    B -.-> G
    C -.-> H
    D -.-> K
```
**Sources:** [server/src/modules/drama/http/dramaRoutes.ts:7-25](), [server/src/modules/comic/http/comicRoutes.ts:6-14](), [docs/wiki/workflows/short-drama-workspace.md:9-18]()

---

## 10.1 Comic Adaptation Pipeline

The Comic module focuses on transforming narrative beats into a "Webtoon" style vertical scroll format. It emphasizes character consistency across panels and structured panel descriptions for image generation.

*   **Character Asset Pipeline**: Manages `character-sheet` (three-view designs), `character-expression` (emotion matrices), and `character-face` (crops for multi-character panels) [docs/wiki/workflows/comic-character-asset-pipeline.md:9-14]().
*   **Panel Scripting**: Uses `ComicPanelScriptService` to break down episodes into panels with specific `panelType` (establishing, close-up, action) and `densityLevel` [server/src/api/comic.ts:70-87]().
*   **Image Generation**: Orchestrated by `ComicPanelImageService`, which injects `visualAnchor` text and image references to maintain character stability [docs/wiki/workflows/comic-character-asset-pipeline.md:35-40]().

For details, see [Comic Adaptation Pipeline](#10.1).

---

## 10.2 Short Drama Production Pipeline

The Short Drama module is designed for the high-paced "vertical screen" (竖屏) drama industry. It incorporates commercial logic such as paywall placement and rhythm control into the creative process.

*   **Paywall Strategy**: The `paywallPlan` defines the `firstPaywallAt` episode and the `intensityCurve` required to convert free viewers into paying subscribers [server/tests/dramaForge.test.js:35-47]().
*   **Quality & Compliance**: The `DramaQualityGate` and `DramaComplianceService` automatically audit scripts for "cliffhanger strength" and regulatory risks (e.g., medical misinformation, violence) [server/tests/dramaForge.test.js:61-125]().
*   **Audio-Visual Production**: Features a versioned `DramaVideoPrompt` system and a `DramaBatchOrchestrator` to manage large-scale generation of shots, TTS (Text-to-Speech), and SRT subtitle exports [docs/wiki/workflows/short-drama-workspace.md:41-55]().

For details, see [Short Drama Production Pipeline](#10.2).

---

## Shared Infrastructure: Ports and Orchestration

Both adaptation modules share a common architectural pattern for interacting with external AI capabilities and managing asynchronous tasks.

### Media Provider Abstraction
To support various AI models (Sora, Kling, Runway, etc.), the system uses a "Port" pattern. Providers register their capabilities, such as whether they support reference images (`supportsRefImages`) or their cost per unit [server/src/api/drama.ts:228-243]().

```mermaid
classDiagram
    class VideoProviderPort {
        <<interface>>
        +createTask(params)
        +getTaskStatus(taskId)
    }
    class TTSProviderPort {
        <<interface>>
        +synthesize(params)
    }
    class DramaBatchOrchestrator {
        +processKeyframes()
        +processVideos()
        +processTTS()
    }
    
    DramaBatchOrchestrator --> VideoProviderPort : "invokes"
    DramaBatchOrchestrator --> TTSProviderPort : "invokes"
    VideoProviderPort <|-- MockVideoProvider : "implements"
    VideoProviderPort <|-- HttpVideoProvider : "implements"
```
**Sources:** [server/src/services/drama/video/VideoProviderPort.ts:25](), [server/src/services/drama/audio/TTSProviderPort.ts:21](), [server/src/services/drama/production/DramaBatchOrchestrator.ts:23]()

### Key Shared Components

| Component | Responsibility |
| :--- | :--- |
| **NovelSourceAdapter** | Extracts synopsis, beats, and characters from a `Novel` entity into a frozen `SourceBundle`. [server/src/services/drama/source/NovelSourceAdapter.ts]() |
| **Batch Orchestrators** | Manage long-running jobs for generating entire episodes of media, tracking costs and failures. [server/src/api/drama.ts:247-260]() |
| **History & Versioning** | Both `keyframeData` and `videoPrompts` maintain a `history` array to allow creators to revert to previous AI iterations. [docs/wiki/workflows/short-drama-workspace.md:39-42]() |

**Sources:** [server/src/prisma/schema.prisma:1008-1150](), [client/src/api/drama.ts:87-95](), [client/src/api/comic.ts:8-21]()

---

# Page: Comic Adaptation Pipeline

# Comic Adaptation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/api/comic.ts
- client/src/api/images.ts
- client/src/pages/comic/ComicImageGenerationNotice.tsx
- client/src/pages/comic/ComicProjectPage.tsx
- client/src/pages/comic/ComicWorkspacePage.tsx
- client/src/pages/comic/project/CharactersPanel.tsx
- client/src/pages/comic/project/EpisodeListPanel.tsx
- client/src/pages/comic/project/PanelsGridPanel.tsx
- docs/plans/ai-comic-adaptation-plan.md
- docs/wiki/workflows/comic-character-asset-pipeline.md
- docs/wiki/workflows/comic-panel-production-prompt-governance.md
- server/src/modules/comic/http/comicRoutes.ts
- server/src/prompting/prompts/comic/comic.prompts.ts
- server/src/prompting/prompts/image/image.prompts.ts
- server/src/routes/images.ts
- server/src/services/adaptation/contracts/sourceBundle.ts
- server/src/services/adaptation/source/NovelSourceAdapter.ts
- server/src/services/adaptation/source/SourceContentPort.ts
- server/src/services/comic/ComicCharacterImageService.ts
- server/src/services/comic/ComicEpisodePlanService.ts
- server/src/services/comic/ComicPanelImageService.ts
- server/src/services/comic/ComicPanelScriptService.ts
- server/src/services/comic/ComicProjectService.ts
- server/src/services/drama/contracts/sourceBundle.ts
- server/src/services/drama/source/NovelSourceAdapter.ts
- server/src/services/drama/source/SourceContentPort.ts
- server/src/services/drama/visual/DramaShotKeyframeService.ts
- server/src/services/image/ImageGenerationService.ts
- server/src/services/image/ImagePromptOptimizationService.ts
- server/src/services/image/imageAssetStorage.ts
- server/src/services/image/imageGenerationMappers.ts
- server/src/services/image/provider.ts
- server/src/services/image/types.ts
- server/tests/adaptationDecoupling.test.js
- server/tests/comicDecoupling.test.js
- server/tests/novelAdaptationBoundary.test.js
- shared/imagePrompt.ts

</details>



The **Comic Adaptation Pipeline** is a specialized content transformation engine designed to convert textual narratives (primarily from the `Novel` domain) into visual media formats, specifically **Webtoons (Long-strip comics)** and **Comic Dramas (Motion comics)** [docs/plans/ai-comic-adaptation-plan.md:5-7](). It leverages a shared adaptation infrastructure to ensure character consistency, stylistic unity, and automated batch production [docs/plans/ai-comic-adaptation-plan.md:22-27]().

## 1. Lifecycle & Architecture

The pipeline follows a decoupled architecture where the comic domain interacts with the novel domain only through a read-only adapter, ensuring the adaptation module can be split into a microservice if necessary [docs/plans/ai-comic-adaptation-plan.md:61-74]().

### Data Flow Diagram
This diagram illustrates the transition from "Natural Language Space" (Novel/Outline) to "Code Entity Space" (Prisma Models and Services).

```mermaid
graph TD
  subgraph "Natural Language Space"
    Novel["Novel Content / Original Text"]
    Outline["Episode Outlines (Synopses)"]
    Script["Panel-by-Panel Script"]
  end

  subgraph "Code Entity Space (Comic Subsystem)"
    NSA["NovelSourceAdapter"]
    CP_Service["ComicProjectService"]
    CE_Service["ComicEpisodePlanService"]
    CPS_Service["ComicPanelScriptService"]
    CPI_Service["ComicPanelImageService"]
    
    DB_Project[("Prisma: ComicProject")]
    DB_Bundle[("Prisma: ComicSourceBundle")]
    DB_Episode[("Prisma: ComicEpisode")]
    DB_Panel[("Prisma: ComicPanel")]
  end

  Novel -->|importSourceBundle| NSA
  NSA -->|Snapshot| DB_Bundle
  DB_Bundle --> CP_Service
  CP_Service -->|generateEpisodePlan| CE_Service
  CE_Service -->|Writes| DB_Episode
  Outline -->|generatePanelScript| CPS_Service
  CPS_Service -->|Writes| DB_Panel
  Script -->|generatePanelImage| CPI_Service
  CPI_Service -->|Updates| DB_Panel
```
**Sources:** [server/src/services/comic/ComicProjectService.ts:16-18](), [server/src/services/comic/ComicPanelScriptService.ts:16-18](), [docs/plans/ai-comic-adaptation-plan.md:131-139]()

## 2. Source Import & Snapshotting

To prevent "content drift" and ensure system decoupling, the pipeline uses an **"Import-as-Snapshot"** principle [docs/plans/ai-comic-adaptation-plan.md:124-130]().

*   **NovelSourceAdapter**: Implements `SourceContentPort` to read novel data via Prisma without direct service dependencies [server/src/services/comic/ComicPanelScriptService.ts:44-47]().
*   **ComicSourceBundle**: Stores a JSON snapshot of the story beats, characters, and synopses at the moment of import [server/src/api/comic.ts:19-21](), [docs/plans/ai-comic-adaptation-plan.md:190-198]().
*   **Tier-2 Snapshotting**: When generating scripts, the `ComicPanelScriptService` fetches the full text of specific chapters and caches them in `ComicEpisode.sourceText` to ensure dialogue-level detail is available for scriptwriting [server/src/services/comic/ComicPanelScriptService.ts:41-68]().

**Sources:** [server/src/services/comic/ComicPanelScriptService.ts:41-74](), [docs/plans/ai-comic-adaptation-plan.md:124-139]()

## 3. Character Asset Pipeline

Character consistency is maintained through a layered asset strategy managed by `ComicCharacterImageService` and `ComicCharacter` model [docs/wiki/workflows/comic-character-asset-pipeline.md:9-17]().

### Asset Components
| Asset Key | Type | Purpose | Source |
| :--- | :--- | :--- | :--- |
| `visualAnchor` | JSON/Text | Structural visual anchor (hair, clothing, features) | [client/src/api/comic.ts:34]() |
| `character-sheet` | Image | 3-view turnaround (Front, Side, Back) | [docs/wiki/workflows/comic-character-asset-pipeline.md:12]() |
| `character-expression` | Image | 6-expression reference sheet (Happy, Angry, etc.) | [docs/wiki/workflows/comic-character-asset-pipeline.md:13]() |
| `character-face` | Image | Cropped facial close-up for multi-character panels | [docs/wiki/workflows/comic-character-asset-pipeline.md:14]() |

### Implementation Details
*   **Reference Injection**: When generating a panel, the system prioritizes the full `character-sheet` for single-character frames and `character-face` crops for multi-character frames to reduce noise [docs/wiki/workflows/comic-character-asset-pipeline.md:37-39]().
*   **Appearance Locking**: The `visualAnchor.description` is appended to prompts to ensure the AI model maintains identity even when no reference image is available [docs/wiki/workflows/comic-character-asset-pipeline.md:44-46]().

**Sources:** [client/src/api/comic.ts:29-38](), [docs/wiki/workflows/comic-character-asset-pipeline.md:1-50]()

## 4. Script & Panel Production

The production process transforms an episode outline into a structured `ComicPanel` sequence [server/src/services/comic/ComicPanelScriptService.ts:119-155]().

### Panel Script Generation (`ComicPanelScriptService`)
The `generatePanelScript` function orchestrates the following:
1.  **Context Assembly**: Combines the episode outline, source text snapshot, character visual anchors, and cross-episode facts [server/src/services/comic/ComicPanelScriptService.ts:89-114]().
2.  **Density Control**: Users select `relaxed`, `balanced`, or `compact` modes, which adjust the target panel count and information density per frame [server/src/services/comic/ComicPanelScriptService.ts:82-87]().
3.  **Structured Output**: Uses `comicPanelScriptPrompt` to generate a JSON array of panels including `panelType`, `action`, `dialogues`, and `characterRefs` [server/src/prompting/prompts/comic/comic.prompts.ts:94-117]().

### Image Generation Logic
The `ComicPanelImageService` assembles the final prompt sent to image providers (e.g., DALL-E 3, Flux):
*   **Prompt Assembly**: Combines `Format Keywords` + `Style Keywords` + `Character Anchors` + `Dialogue Placement` + `Visual Script` [server/src/services/comic/ComicPanelImageService.ts:207-215]().
*   **Dialogue Hinting**: While the model renders the image, the prompt includes specific instructions for dialogue bubble types (`round`, `spike`, `cloud`, `caption`) and positions (`top-left`, etc.) [server/src/services/comic/ComicPanelImageService.ts:160-176]().

**Sources:** [server/src/services/comic/ComicPanelScriptService.ts:16-164](), [server/src/services/comic/ComicPanelImageService.ts:185-215](), [server/src/prompting/prompts/comic/comic.prompts.ts:181-198]()

## 5. Batch Orchestration & Export

### Batch Workflow
Production is managed by `ComicBatchOrchestrator` to handle high-concurrency image generation [server/src/api/comic.ts:110-117]().

```mermaid
sequenceDiagram
  participant Client as "PanelsGridPanel.tsx"
  participant CBO as "ComicBatchOrchestrator"
  participant CPIS as "ComicPanelImageService"
  participant DB as "Prisma Database"

  Client->>CBO: startEpisodeBatch(episodeId, provider)
  CBO->>DB: Create ComicBatchJob (status: running)
  loop For each pending Panel
    CBO->>CPIS: generatePanelImage(panelId)
    CPIS->>DB: Update ComicPanel (imageData: generating)
    CPIS-->>CBO: Success/Failure
    CBO->>DB: Update Job Progress
  end
  CBO->>DB: Update ComicBatchJob (status: completed)
  Client->>Client: Poll status and refresh UI
```
**Sources:** [client/src/api/comic.ts:110-117](), [client/src/pages/comic/project/PanelsGridPanel.tsx:77-115](), [server/src/services/comic/ComicPanelImageService.ts:21-33]()

### Export Pipeline
The `ComicExportService` handles the final assembly of comic assets [server/src/api/comic.ts:99-108]():
*   **Long Image Export**: Stitches individual `ComicPanel` images into a single vertical strip (Webtoon format) [client/src/api/comic.ts:145]().
*   **Slicing**: Optional logic to slice long images into smaller chunks for platform compatibility [client/src/api/comic.ts:146-152]().
*   **Artifacts**: Generated files are stored in `resolveGeneratedImagesRoot()/comic-panels/` and served via the `/api/comic/panel-images/` route [server/src/services/comic/ComicPanelImageService.ts:40-46]().

**Sources:** [server/src/api/comic.ts:99-108](), [server/src/services/comic/ComicPanelImageService.ts:40-46](), [client/src/pages/comic/ComicProjectPage.tsx:44-56]()

---

# Page: Short Drama Production Pipeline

# Short Drama Production Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/api/drama.ts
- client/src/api/queryKeys.ts
- client/src/components/layout/DesktopModelSetupGate.tsx
- client/src/components/layout/Sidebar.tsx
- client/src/components/layout/mobile/mobileSiteNavigation.ts
- client/src/pages/drama/DramaProjectPage.tsx
- client/src/pages/drama/DramaWorkspacePage.tsx
- client/src/pages/drama/components/DramaCharactersPanel.tsx
- client/src/pages/drama/components/DramaQualityPanel.tsx
- client/src/pages/drama/components/DramaSourcePanel.tsx
- client/src/pages/drama/components/DramaVisualPanel.tsx
- client/src/pages/drama/dramaDisplay.ts
- client/src/pages/help/HelpPage.tsx
- client/src/router/index.tsx
- docs/plans/novel-to-shortdrama-adaptation-plan.md
- docs/wiki/workflows/short-drama-workspace.md
- pnpm-lock.yaml
- server/src/middleware/validate.ts
- server/src/modules/drama/http/dramaRoutes.ts
- server/src/prisma/schema.prisma
- server/src/prisma/schema.sqlite.prisma
- server/src/prompting/prompts/drama/drama.prompts.ts
- server/src/services/comic/ComicBubbleLayoutService.ts
- server/src/services/comic/ComicExportService.ts
- server/src/services/drama/DramaCharacterImageService.ts
- server/src/services/drama/DramaComplianceService.ts
- server/src/services/drama/DramaContextAssembler.ts
- server/src/services/drama/DramaEpisodeOutlineService.ts
- server/src/services/drama/DramaExportService.ts
- server/src/services/drama/DramaProjectService.ts
- server/src/services/drama/DramaQualityGate.ts
- server/src/services/drama/DramaStrategyService.ts
- server/src/services/drama/DramaVideoPromptService.ts
- server/src/services/drama/engine/paywallPlanPolicy.ts
- server/src/services/drama/engine/rhythmEngine.ts
- server/src/services/drama/guidance/DramaGuidanceService.ts
- server/src/services/drama/production/DramaBatchOrchestrator.ts
- server/src/services/drama/video/VideoProviderPort.ts
- server/tests/dramaForge.test.js
- server/tests/dramaPipelineContract.test.js

</details>



The Short Drama Production Pipeline (短剧生产管线) is a specialized adaptation module designed to transform novel content or original ideas into structured, vertical-screen short drama projects. It manages the full lifecycle from source material ingestion and commercial strategy planning to script generation, visual asset production (storyboards/keyframes), and technical export (SRT/Timeline).

## Pipeline Overview

The pipeline is centered around the `DramaProject` entity, which serves as a container for the adaptation strategy, episodes, and visual production assets [server/src/prisma/schema.prisma:1316-1345](). Unlike the novel pipeline, the drama pipeline emphasizes "paywall rhythm" (付费卡点) and visual consistency across shots [docs/wiki/workflows/short-drama-workspace.md:5-9]().

### Core Lifecycle Stages
1.  **Source Bundle Assembly**: Ingesting novels (`novel_import`), raw text (`text_import`), or original ideas [client/src/api/drama.ts:5-6]().
2.  **Strategy & Paywall Planning**: Generating a `paywallPlan` that dictates rhythm and intensity [docs/wiki/workflows/short-drama-workspace.md:20-21]().
3.  **Episode & Script Production**: Creating outlines and dialogue scripts constrained by the strategy [server/src/services/drama/DramaScriptService.ts]().
4.  **Quality & Compliance Gate**: Validating scripts against rhythm requirements and platform compliance rules [server/src/services/drama/DramaQualityGate.ts]().
5.  **Visual Production**: Generating storyboards, keyframes, and video prompts [server/src/services/drama/DramaStoryboardService.ts]().
6.  **Batch Orchestration**: Managing concurrent tasks for video generation and TTS [server/src/services/drama/production/DramaBatchOrchestrator.ts]().

### Drama Pipeline Architecture
The following diagram bridges the high-level production phases to the backend services and data entities.

**Drama Production Entity Map**
```mermaid
graph TD
    subgraph "Input Layer"
        A["DramaSourceType"] -- "import" --> B["DramaSourceBundle"]
    end

    subgraph "Planning Layer"
        B --> C["DramaStrategyService"]
        C --> D["paywallPlan (JSON)"]
        D --> E["DramaEpisodeOutlineService"]
    end

    subgraph "Production Layer"
        E --> F["DramaScriptService"]
        F --> G["DramaQualityGate"]
        G -- "repairable" --> H["DramaRepairService"]
        G -- "approved" --> I["DramaStoryboardService"]
    end

    subgraph "Visual & Audio Layer"
        I --> J["DramaShotKeyframeService"]
        I --> K["DramaVideoPromptService"]
        I --> L["DramaBatchOrchestrator"]
        L --> M["VideoProviderPort"]
        L --> N["TTSProviderPort"]
    end

    subgraph "Persistence (Prisma)"
        D1[("DramaProject")]
        D2[("DramaEpisode")]
        D3[("DramaShot")]
        D4[("DramaVideoPrompt")]
    end

    C -.-> D1
    F -.-> D2
    I -.-> D3
    K -.-> D4
```
**Sources:** [docs/wiki/workflows/short-drama-workspace.md:9-25](), [server/src/prisma/schema.prisma:1316-1460](), [server/src/modules/drama/http/dramaRoutes.ts:7-25]()

---

## Strategy and Paywall Management

The `DramaStrategyService` generates a commercial roadmap for the project. A critical output is the `paywallPlan`, which ensures the drama meets the specific pacing requirements of short drama platforms [docs/wiki/workflows/short-drama-workspace.md:20-21]().

### Paywall Plan Policy
The `paywallPlan` is a structured JSON object containing:
*   `firstPaywallAt`: The episode number where the first payment is required (typically 8-15) [docs/wiki/workflows/short-drama-workspace.md:20]().
*   `cliffhangerStrengthThreshold`: The required intensity for episode endings [server/tests/dramaForge.test.js:39]().
*   `intensityCurve`: A mapping of emotion goals across episode ranges [server/tests/dramaForge.test.js:41-47]().

**Sources:** [server/src/services/drama/engine/paywallPlanPolicy.js](), [server/tests/dramaForge.test.js:28-58]()

---

## Quality Gate & Compliance

The `DramaQualityGate` acts as a mandatory checkpoint before a script can proceed to visual production. It evaluates scripts based on the `paywallPlan` and platform regulations [docs/wiki/workflows/short-drama-workspace.md:23-27]().

### Compliance Check Levels
Platform compliance is handled by `DramaComplianceService`, which categorizes issues into levels [server/tests/dramaForge.test.js:114-119]():
*   **Warn**: Non-blocking suggestions (e.g., minor vulgarity).
*   **Block**: Mandatory repairs required (e.g., medical misinformation, illegal acts) [docs/wiki/workflows/short-drama-workspace.md:26-27]().

### Quality Status Transitions
Episodes move through states defined in the `DramaEpisode` model: `planned` → `scripted` → `reviewed` → `needs_repair` → `approved` [client/src/pages/drama/DramaProjectPage.tsx:73-78]().

**Sources:** [server/src/services/drama/DramaQualityGate.ts](), [server/src/services/drama/DramaComplianceService.ts](), [server/tests/dramaForge.test.js:60-138]()

---

## Visual & Audio Production

The pipeline abstracts media generation through Provider Ports, allowing the system to swap between different AI models and external APIs.

### Video and Image Generation
*   **DramaShotKeyframeService**: Generates the initial frame (`keyframeData`) for a shot. It supports versioning, where old images are archived as `keyframe.vN.{ext}` [docs/wiki/workflows/short-drama-workspace.md:39-40]().
*   **DramaVideoPromptService**: Manages versioned video prompts. When a prompt is regenerated, the old record is marked as `superseded` [docs/wiki/workflows/short-drama-workspace.md:41-42]().
*   **VideoProviderPort**: An abstraction layer for video generation. It handles `refImages` by placing the keyframe at index 0 followed by character design sheets to ensure composition and character consistency [docs/wiki/workflows/short-drama-workspace.md:43, 66]().

### Audio (TTS) Production
The `TTSProviderPort` handles dialogue synthesis. It matches `speaker` names in scripts to `DramaCharacter.voiceProfile` to maintain voice consistency [docs/wiki/workflows/short-drama-workspace.md:46, 71]().

**Provider Port Interaction**
```mermaid
sequenceDiagram
    participant O as DramaBatchOrchestrator
    participant P as VideoProviderPort
    participant T as TTSProviderPort
    participant D as DramaShot (DB)

    O->>D: Fetch Target Shot
    O->>P: createTask(prompt, refImages)
    P-->>O: providerTaskId
    O->>D: Update shot.videoPrompt (status=queued)
    
    O->>T: synthesize(text, voiceId)
    T-->>O: audioUrl, durationSec
    O->>D: Update shot.dialogueAudioData (status=done)
```
**Sources:** [server/src/services/drama/video/VideoProviderPort.ts](), [server/src/services/drama/audio/TTSProviderPort.ts](), [docs/wiki/workflows/short-drama-workspace.md:43-54]()

---

## Batch Orchestration and Cost Tracking

`DramaBatchOrchestrator` manages large-scale production tasks across three categories: `keyframes`, `videos`, and `tts` [client/src/api/drama.ts:245]().

### Cost Estimation
Before running a batch, the system calculates an estimate via `estimateDramaEpisodeBatchJob`. 
*   **Units**: Images (for keyframes), Seconds (for video/TTS), or Lines [client/src/api/drama.ts:261-266]().
*   **Persistence**: Estimates and actual costs are stored in the `DramaBatchJob.progress` JSON field [docs/wiki/workflows/short-drama-workspace.md:50-51]().

### Export Formats
The `DramaExportService` provides two primary outputs [server/src/services/drama/DramaExportService.ts]():
1.  **SRT**: Subtitle files generated from shot durations and dialogue audio metadata [docs/wiki/workflows/short-drama-workspace.md:47]().
2.  **Timeline JSON**: A `ai-novel.drama.timeline.v1` format for external video editors, containing tracks for video, audio, and subtitles [docs/wiki/workflows/short-drama-workspace.md:48]().

**Sources:** [server/src/services/drama/production/DramaBatchOrchestrator.ts](), [client/src/api/drama.ts:245-287](), [docs/wiki/workflows/short-drama-workspace.md:49-54]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- TASK.md
- client/src/api/comic.ts
- client/src/api/drama.ts
- client/src/api/novelDirector.ts
- client/src/api/queryKeys.ts
- client/src/components/autoDirector/DirectorRuntimeProjectionCard.tsx
- client/src/pages/comic/ComicImageGenerationNotice.tsx
- client/src/pages/comic/ComicProjectPage.tsx
- client/src/pages/comic/ComicWorkspacePage.tsx
- client/src/pages/comic/project/CharactersPanel.tsx
- client/src/pages/comic/project/EpisodeListPanel.tsx
- client/src/pages/comic/project/PanelsGridPanel.tsx
- client/src/pages/drama/DramaProjectPage.tsx
- client/src/pages/drama/components/DramaVisualPanel.tsx
- client/src/pages/novels/components/ChapterExecutionActionPanel.tsx
- client/src/pages/novels/components/chapterExecution.shared.tsx
- desktop/package.json
- docs/releases/release-notes.md
- docs/wiki/prompts/novel-generation-quality-guards.md
- docs/wiki/workflows/comic-character-asset-pipeline.md
- docs/wiki/workflows/comic-panel-production-prompt-governance.md
- docs/wiki/workflows/short-drama-workspace.md
- server/src/agents/tools/directorRuntimeToolSchemas.ts
- server/src/agents/tools/directorRuntimeTools.ts
- server/src/modules/comic/http/comicRoutes.ts
- server/src/modules/drama/http/dramaRoutes.ts
- server/src/prisma/schema.prisma
- server/src/prisma/schema.sqlite.prisma
- server/src/prompting/core/contextBudget.ts
- server/src/prompting/prompts/comic/comic.prompts.ts
- server/src/prompting/prompts/novel/chapterLayeredContext.ts
- server/src/prompting/registry.ts
- server/src/services/adaptation/source/NovelSourceAdapter.ts
- server/src/services/comic/ComicCharacterImageService.ts
- server/src/services/comic/ComicPanelImageService.ts
- server/src/services/comic/ComicPanelScriptService.ts
- server/src/services/drama/DramaVideoPromptService.ts
- server/src/services/drama/production/DramaBatchOrchestrator.ts
- server/src/services/drama/video/VideoProviderPort.ts
- server/src/services/novel/director/NovelDirectorService.ts
- server/src/services/novel/director/runtime/DirectorEventProjectionService.ts
- server/src/services/novel/runtime/GenerationContextAssembler.ts
- server/src/services/novel/workflow/NovelWorkflowService.ts
- server/src/services/styleEngine/StyleDetectionService.ts
- server/src/services/styleEngine/StyleRewriteService.ts
- server/tests/chapterLayeredContext.test.js
- server/tests/directorEventProjection.test.js
- server/tests/dramaForge.test.js
- server/tests/dramaPipelineContract.test.js
- server/tests/novelDirectorRetry.test.js
- server/tests/promptContextBrokerRuntime.test.js
- server/tests/prompting.test.js
- shared/types/chapterRuntime.ts
- shared/types/directorRuntime.ts
- shared/types/novelDirector.ts

</details>



This glossary defines technical terms, domain concepts, and architectural jargon used within the AI Novel Writing Assistant codebase.

## 1. Core Architectural Concepts

### AI Director (Director Model)
A system-level role that manages the high-level planning and orchestration of a novel's lifecycle. Unlike a simple "autocomplete" AI, the Director is responsible for structural integrity, character consistency, and workflow state management.
*   **Implementation**: Managed by `NovelDirectorService` [server/src/services/novel/director/NovelDirectorService.ts:105-105]().
*   **Key States**: Tracks progress through phases like `story_macro`, `character_setup`, and `volume_strategy` using a runtime projection [server/src/services/novel/director/NovelDirectorService.ts:114-115]().

### Book Contract
A structural "agreement" or specification generated by the AI that defines the core constraints of the novel (genre, selling points, target audience, and "first 30 chapter promise"). It serves as the source of truth for all subsequent generation phases.
*   **Implementation**: `Novel` model fields such as `bookSellingPoint` and `first30ChapterPromise` [server/src/prisma/schema.prisma:312-314]().
*   **Service**: `BookContractService` [server/src/services/novel/BookContractService.ts]().

### Workflow Lane
The execution path a novel takes. Currently supports `manual_create` (user-led) and `auto_director` (AI-led automation).
*   **Code Pointer**: `NovelWorkflowLane` enum [server/src/prisma/schema.prisma:193-196]().

---

## 2. Novel Structure & Planning

### Story Macro
The "big picture" plan for the novel, including theme decomposition, expansion of core ideas, and constraint engineering.
*   **Logic**: Managed by `StoryMacroPlanService` [server/src/services/novel/storyMacro/StoryMacroPlanService.ts:39-39]().
*   **Data**: Stored within the `Novel` model's `structuredOutline` field [server/src/prisma/schema.prisma:336-336]().

### Volume (卷)
The primary organizational unit below the Novel level. A novel consists of multiple Volumes, each with its own "Strategy" and "Skeleton."
*   **Volume Plan**: Persisted via the `VolumePlan` model [server/src/prisma/schema.prisma:418-418]().
*   **Service**: `NovelVolumeService` [server/src/services/novel/volume/NovelVolumeService.ts]().

### Beat Sheet (节奏板)
A granular sequence of plot points (beats) within a volume that dictates the flow before chapters are split.
*   **Status**: Beats can be `planned`, `completed`, or `skipped` [server/src/prisma/schema.sqlite.prisma:26-30]().
*   **Data Structure**: `PlotBeat` model [server/src/prisma/schema.prisma:366-366]().

### Payoff & Foreshadowing (伏笔与回收)
Mechanisms for tracking narrative promises and their resolution.
*   **Foreshadowing**: Planting hints that must be resolved later.
*   **Payoff**: The resolution of a previously planted hint.
*   **Implementation**: Managed via the `PayoffLedgerItem` system [server/src/prisma/schema.prisma:628-644]().

---

## 3. Adaptation Modules (Comic & Drama)

### Source Bundle
A structural abstraction that aggregates novel content (synopsis, beats, hard facts) into a format suitable for adaptation into visual media.
*   **Drama**: `DramaSourceBundle` [client/src/api/drama.ts:87-95]().
*   **Comic**: `sourceBundle` field in `ComicProject` [client/src/api/comic.ts:19-19]().

### Paywall Plan (付费卡点计划)
A strategic plan for Short Drama (短剧) that defines which episodes are free, where the first paywall occurs, and the intensity of cliffhangers (hooks).
*   **Structure**: Includes `firstPaywallEpisode` and `intensityCurve` [docs/wiki/workflows/short-drama-workspace.md:20-21]().

### Visual Anchor (视觉锚点)
A descriptive string or image reference used to maintain character consistency across generated panels or video shots.
*   **Comic**: Stored in `ComicCharacter.visualAnchor` [client/src/api/comic.ts:34-34]().
*   **Drama**: Stored in `DramaCharacter.visualAnchor` [client/src/api/drama.ts:124-124]().

---

## 4. System Mapping Diagrams

### Diagram 1: Director Pipeline to Code Entities
This diagram maps the conceptual "Director Pipeline" phases to the specific service methods and state flags used in the codebase.

```mermaid
graph TD
  subgraph "Director Pipeline (NovelDirectorService)"
    A["[Start Director]"] --> B["runDirectorStoryMacroPhase"]
    B --> C["runDirectorCharacterSetupPhase"]
    C --> D["runDirectorVolumeStrategyPhase"]
    D --> E["runDirectorStructuredOutlinePhase"]
    E --> F["runAutoExecutionFromReady"]
  end

  subgraph "Persistence (Prisma Models)"
    B -.-> B1["Novel.structuredOutline"]
    C -.-> C1["CharacterCandidate"]
    D -.-> D1["VolumePlan"]
    F -.-> F1["Chapter (drafted)"]
  end

  subgraph "Task Tracking"
    T1["NovelWorkflowTask"] -- "checkpointType" --> B
    T1 -- "status" --> F
  end
```
**Sources**: [server/src/services/novel/director/NovelDirectorService.ts:105-146](), [server/src/prisma/schema.prisma:336-359](), [server/src/prisma/schema.prisma:198-205]().

### Diagram 2: Short Drama Production Flow
This diagram illustrates the data flow from a Novel source to a final Drama Project with visual assets.

```mermaid
graph LR
  subgraph "Input Layer"
    N1["Novel Source"] --> AS["assembleDramaSourceBundle"]
  end

  subgraph "Strategy & Script"
    AS --> DS["generateDramaStrategy"]
    DS --> DO["generateDramaOutline"]
    DO --> DE["generateDramaEpisodeScript"]
  end

  subgraph "Visual & Audio Assets"
    DE --> SB["generateDramaStoryboard"]
    SB --> KF["generateDramaShotKeyframe"]
    DE --> TTS["createDramaEpisodeBatchJob (TTS)"]
  end

  subgraph "Code Components"
    D_Service["DramaProjectService"]
    D_Routes["dramaRoutes.ts"]
    D_API["client/src/api/drama.ts"]
  end

  DS --- D_Routes
  DO --- D_Routes
  KF --- D_API
```
**Sources**: [server/src/modules/drama/http/dramaRoutes.ts:156-200](), [client/src/api/drama.ts:13-49](), [docs/wiki/workflows/short-drama-workspace.md:9-18]().

---

## 5. Domain Terms (Chinese/English)

| Chinese Term | English Translation | Code Symbol / Pointer |
| :--- | :--- | :--- |
| **开书** | Novel Initialization / Framing | `resolveDirectorBookFraming` [server/src/services/novel/director/NovelDirectorService.ts:43-43]() |
| **卷纲** | Volume Outline | `VolumePlan` [server/src/prisma/schema.prisma:418-418]() |
| **节奏板** | Beat Sheet | `PlotBeat` [server/src/prisma/schema.prisma:366-366]() |
| **伏笔** | Foreshadowing | `PayoffLedgerStatus.setup` [server/src/prisma/schema.prisma:274-274]() |
| **回收** | Payoff | `PayoffLedgerStatus.paid_off` [server/src/prisma/schema.prisma:277-277]() |
| **拆章** | Chapter Splitting | `generateDramaOutline` [client/src/api/drama.ts:20-20]() |
| **写法引擎** | Style Engine | `StyleProfileService` [server/src/services/novel/director/NovelDirectorService.ts:116-116]() |
| **拆书** | Book Analysis | `BookAnalysis` model [server/src/prisma/schema.prisma:1034-1034]() |
| **短剧赛道** | Drama Track | `DramaTrackRecommendation` [client/src/api/drama.ts:13-13]() |
| **三视图** | Three-View Sheet | `threeViewData` [client/src/api/drama.ts:130-130]() |

**Sources**: [README.md:65-103](), [server/src/prisma/schema.prisma:267-280](), [client/src/api/drama.ts:13-38]().