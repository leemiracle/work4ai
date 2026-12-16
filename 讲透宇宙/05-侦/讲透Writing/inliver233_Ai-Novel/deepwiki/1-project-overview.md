<!-- source: DeepWiki mcp.deepwiki.com · repo inliver233/Ai-Novel · page 1 Project Overview · fetched 2026-11-12 -->

# Project Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- backend/app/core/config.py
- backend/app/main.py
- backend/app/models/__init__.py
- backend/app/services/user_usage_service.py
- backend/tests/test_user_usage_stats.py
- frontend/README.md
- frontend/src/components/ui/ProgressBar.test.tsx
- frontend/src/components/ui/ProgressBar.tsx
- frontend/src/index.css
- frontend/src/lib/uiCopy.ts
- frontend/src/pages/RegisterPage.tsx

</details>



`ainovel` (Atelier) is a professional web-based creative writing platform designed for long-form novel orchestration and AI-assisted generation [README.md:1-7](). It combines a high-performance **FastAPI** backend with a modern **React SPA** frontend to provide a structured workflow for authors, from initial world-building to batch chapter generation.

## System Architecture

The project follows a decoupled architecture using a RESTful API and Server-Sent Events (SSE) for real-time generation feedback.

### High-Level Component Interaction
The following diagram illustrates how the frontend components interact with backend services and code entities.

**Diagram: System Component Bridge**
```mermaid
graph LR
    subgraph "Frontend (React SPA)"
        UI["AppShell Layout"] -- "apiClient" --> API
        UI -- "SSEPostClient" --> SSE["SSE Stream Handler"]
    end

    subgraph "Backend (FastAPI)"
        API["router.py"] -- "Depends(get_db)" --> DB[("SQLAlchemy Models")]
        API -- "call_llm" --> LLM["LLM Client Dispatcher"]
        API -- "enqueue" --> Worker["RQ Worker / Task Queue"]
    end

    subgraph "Storage & Services"
        DB --- M["app.models.*"]
        Worker --- T["ProjectTask System"]
        LLM --- P["LLM Profiles / Presets"]
    end
```
Sources: [backend/app/main.py:15-27](), [backend/app/api/router.py:1-15](), [README.md:9-13]()

### Tech Stack
*   **Frontend**: React, TypeScript, Vite, Tailwind CSS (using the "Paper-Ink" design system) [frontend/README.md:1-8](), [frontend/src/index.css:40-60]().
*   **Backend**: FastAPI, SQLAlchemy (ORM), Pydantic (Settings/Validation) [backend/app/main.py:9-18](), [backend/app/core/config.py:61-68]().
*   **Data Store**: PostgreSQL (Production) or SQLite (Local/Dev) [backend/app/core/config.py:192-198]().
*   **Task Queue**: Redis + `rq` for background generation and heavy RAG tasks [backend/app/core/config.py:95-97]().
*   **Vector Search**: `pgvector` or `Chroma` for RAG capabilities [backend/app/core/config.py:119-125]().

## Key Capabilities

The system is built around a "Writing Workflow" that leverages structured memory to maintain long-term consistency.

| Capability | Code Entity / Model | Description |
| :--- | :--- | :--- |
| **Writing Workflow** | `Chapter`, `Outline` | SSE-based streaming generation for outlines and chapters [backend/app/models/__init__.py:46-56](). |
| **Knowledge Management** | `WorldBookEntry`, `Character` | Keyword-triggered world-building entries and character cards [backend/app/models/__init__.py:47-85](). |
| **Fractal Memory** | `FractalMemory` | Hierarchical context compression (Scenes → Arcs → Sagas) to bypass LLM context limits [backend/app/models/__init__.py:48](). |
| **Structured Memory** | `MemoryEntity`, `MemoryRelation` | A graph-based memory system for tracking character relationships and plot events [backend/app/models/__init__.py:73-77](). |
| **Task Orchestration** | `ProjectTask`, `BatchGenerationTask` | Async background workers for bulk chapter generation and index rebuilding [backend/app/models/__init__.py:44-62](). |

Sources: [README.md:14-48](), [backend/app/models/__init__.py:1-86]()

## Code Entity Relationship
This diagram maps natural language concepts to the specific Python classes and database models that implement them.

**Diagram: Entity Mapping**
```mermaid
classDiagram
    class Project {
        +UUID id
        +String title
    }
    class ProjectSettings {
        +String genre
        +String writing_style
    }
    class Outline {
        +Integer chapter_number
        +String title
    }
    class Chapter {
        +String content
        +String status
    }
    class LLMProfile {
        +String api_key_encrypted
        +String provider
    }

    Project "1" *-- "1" ProjectSettings : "configures"
    Project "1" *-- "n" Outline : "defines structure"
    Outline "1" -- "1" Chapter : "realizes"
    Project "1" -- "n" LLMProfile : "uses for generation"
```
Sources: [backend/app/models/__init__.py:1-86](), [README.md:18-21]()

## Getting Started

To get the project running locally, you can use the provided Docker Compose configuration or a manual setup.

1.  **Environment Setup**: Copy `.env.docker.example` to `.env.docker` and configure your `AUTH_ADMIN_PASSWORD` [README.md:53-58]().
2.  **Deployment**: Run `docker compose up -d --build` to start the backend, frontend, worker, and database [README.md:60-65]().
3.  **Local Dev (SQLite)**: For simple development, the backend can run with SQLite using `uvicorn app.main:app --workers 1` [backend/app/main.py:68-79](), [README.md:94-102]().

For detailed instructions on deployment and environment configuration, see **[Getting Started & Deployment](#1.1)** and **[Application Configuration (Settings)](#1.2)**.

## Project Navigation

*   **[Backend Architecture](#2)**: Deep dive into the FastAPI application, database layer, and task queue.
*   **[LLM Integration Layer](#3)**: How the system handles multiple providers and prompt engineering.
*   **[Writing Workflow](#4)**: Details on the end-to-end process from project wizard to batch generation.
*   **[Memory & Knowledge Systems](#5)**: Technical details on RAG, World Book, and Fractal Memory.
*   **[Frontend Architecture](#6)**: Overview of the React application structure and design system.
*   **[Task Center & Observability](#9)**: Monitoring background jobs and user activity.

Sources: [frontend/src/lib/uiCopy.ts:11-44]()

---

