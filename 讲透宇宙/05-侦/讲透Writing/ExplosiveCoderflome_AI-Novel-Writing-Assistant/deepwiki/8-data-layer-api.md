<!-- source: DeepWiki mcp.deepwiki.com · repo ExplosiveCoderflome/AI-Novel-Writing-Assistant · page 8 Data Layer & API · fetched 2026-11-12 -->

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

