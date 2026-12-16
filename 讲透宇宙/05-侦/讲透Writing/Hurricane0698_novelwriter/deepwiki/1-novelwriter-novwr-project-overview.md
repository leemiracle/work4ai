<!-- source: DeepWiki mcp.deepwiki.com · repo Hurricane0698/novelwriter · page 1 NovelWriter (NovWr) — Project Overview · fetched 2026-11-12 -->

# NovelWriter (NovWr) — Project Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- app/config.py
- app/schemas.py
- docs/screenshot.png
- web/src/__tests__/NovelStudioPage.test.tsx
- web/src/lib/postcheckWarnings.ts
- web/src/lib/warningMessages.ts
- web/src/types/api.ts

</details>



NovelWriter (NovWr) is a specialized AI-powered writing engine designed for long-form fiction. Unlike generic chat interfaces, NovWr treats world-building as a first-class citizen, ensuring that AI-generated prose remains consistent with a complex, evolving "World Model" [README.md:11-13]().

The platform is built on the philosophy that the core challenge of long-form writing is not word count, but the management of world consistency and logical integrity [README.md:53-55]().

## System Philosophy: The World Model
The heart of NovWr is its **World Model**, which moves beyond simple context windows. It structures the narrative into **Entities**, **Relationships**, and **Systems** [README.md:71-73](). 
- **Entities**: Characters, locations, items, or factions.
- **Relationships**: Dynamic bonds between entities (e.g., "A is the mentor of B").
- **Systems**: Rules governing the world, such as power levels or political hierarchies.

When a writer requests a continuation, the system performs a "context injection" by identifying relevant entities in the current chapter and pulling their structured data into the LLM prompt [README.md:98]().

## Two-Mode Architecture
NovWr provides two distinct workspaces to balance creative flow with structural governance:

| Workspace | Purpose | Key Code Entities |
| :--- | :--- | :--- |
| **Studio** | The writing front-line. Focuses on drafting, parallel version generation, and rapid iteration. | `NovelStudioPage.tsx`, `ChapterEditor`, `ContinuationResultsStage` |
| **Atlas** | The "God View" command center. Used for managing the structured World Model and auditing consistency. | `NovelAtlasPage.tsx`, `EntityNavigator`, `SystemsWorkspace` |

For more details on the technical implementation of these workspaces, see [Frontend — React Application](#5).

## High-Level Architecture
The system follows a modern decoupled architecture with a Python/FastAPI backend and a React 19 frontend [README.md:33-39]().

### System Component Interaction
The following diagram illustrates how the primary systems relate, bridging the user's natural language intent with the underlying code structures.

**Diagram: Request Flow from Studio to World Model**
```mermaid
graph TD
    subgraph "Frontend (React Space)"
        A["NovelStudioPage"] -- "POST /api/novels/{id}/continue" --> B["api.ts:streamContinuation"]
    end

    subgraph "Backend (FastAPI Space)"
        B -- "Invoke" --> C["app/core/continuation:continue_novel_stream"]
        C -- "Extract Keywords" --> D["app/core/lorebook:LoreManager"]
        D -- "Query DB" --> E["app/models:WorldEntity"]
        C -- "Assemble Prompt" --> F["app/core/context_assembly:assemble_writer_context"]
        F -- "Request" --> G["app/core/llm_client:AIClient"]
    end

    subgraph "Persistence"
        E --> H[("SQLAlchemy / SQLite")]
    end
```
**Sources:** [README.md:253-265](), [app/schemas.py:130-156](), [web/src/types/api.ts:63-70]()

## Key Subsystems

### 1. AI Generation & Quality Control
NovWr utilizes a multi-layered generation pipeline. Beyond the LLM call, it includes:
- **Prose Quality Checks**: Deterministic analysis of paragraph length and sentence patterns [app/schemas.py:187-193]().
- **Post-generation Validation**: Detecting "lore drift" where the AI might contradict established entity attributes [app/schemas.py:179-186]().

For details, see [AI Generation Engine](#2.4) and [Prose Quality Checks & Post-generation Validation](#2.5).

### 2. Background Processing (Bootstrap & Indexing)
To handle large novels, NovWr uses an asynchronous pipeline to extract world data:
- **Bootstrap**: Automatically extracts entities and relationships from existing text [app/schemas.py:269-296]().
- **Window Index**: A search artifact that tracks entity co-occurrence across the novel's timeline [app/schemas.py:42-46]().

For details, see [Window Index & Bootstrap Pipeline](#3).

### 3. Novel Copilot
The Copilot is a "read-only" research assistant that uses a "Find -> Open -> Read" workflow to provide suggestions without overwriting the author's work [README.md:80-82]().

For details, see [Novel Copilot](#4).

## Configuration & Deployment
NovWr is designed with a **Self-Host First** mentality [README.md:84-87](). It supports two deployment modes:
- **Self-host**: Default mode, local SQLite database, no usage quotas [app/config.py:29-30]().
- **Hosted**: Multi-user mode with GitHub OAuth and quota management [app/config.py:87-95]().

**Diagram: Configuration & Settings Hierarchy**
```mermaid
graph LR
    subgraph "Input Sources"
        ENV[".env file"]
        OS["OS Environment Variables"]
    end

    subgraph "Code Logic"
        SET["app/config:Settings"]
        GET["app/config:get_settings()"]
    end

    ENV --> SET
    OS --> SET
    SET --> GET
    GET --> API["app/main:FastAPI App"]
```
**Sources:** [app/config.py:24-129](), [app/config.py:163-168]()

For details, see [Getting Started & Configuration](#1.1) and [Application Architecture](#1.2).

---

