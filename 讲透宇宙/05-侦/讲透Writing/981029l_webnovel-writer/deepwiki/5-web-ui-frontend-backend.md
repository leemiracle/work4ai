<!-- source: DeepWiki mcp.deepwiki.com · repo 981029l/webnovel-writer · page 5 Web UI: Frontend & Backend · fetched 2026-11-12 -->

# Web UI: Frontend & Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/__pycache__/main.cpython-310.pyc
- backend/main.py
- backend/requirements.txt
- backend/routers/__init__.py
- backend/routers/__pycache__/__init__.cpython-310.pyc
- backend/routers/__pycache__/characters.cpython-310.pyc
- backend/routers/__pycache__/outlines.cpython-310.pyc
- backend/services/ai_service.py
- backend/services/skill_executor.py
- frontend/src/views/ProjectView.vue

</details>



The Webnovel Writer Web UI provides a modern, graphical interface for managing the long-form creative writing process. It is built as a decoupled application featuring a **FastAPI** backend and a **Vue 3** frontend. This system bridges the gap between the natural language "Skills" (defined in the `.claude/skills` directory) and a structured workspace for the author.

## Architecture Overview

The application follows a two-layer routing architecture. The backend serves as a proxy and coordinator, while the frontend manages complex state transitions between project selection and the active writing workspace.

### System Bridge: Skills to Web API
The core innovation of the Web UI is the `SkillExecutor` class. It allows the FastAPI backend to programmatically invoke the same `.claude` slash-command workflows used in the CLI, ensuring consistency across both interfaces.

| Component | Responsibility | Key Entities |
| :--- | :--- | :--- |
| **Frontend** | User Interface & Workspace State | `ProjectStore`, `WorkspaceLayout`, `Axios Client` |
| **Backend** | API Routing & Skill Execution | `SkillExecutor`, `ProjectsManager`, `AIService` |
| **Skills Layer** | Business Logic & LLM Workflows | `/webnovel-plan`, `/webnovel-write`, `/webnovel-review` |

### Code-to-System Mapping
The following diagram illustrates how web requests are routed through the backend to trigger the underlying writing skills.

**Web-to-Skill Request Flow**
```mermaid
graph TD
    subgraph "Frontend Space (Vue/Vite)"
        UI["WorkspaceView.vue"] -- "POST /api/chapters/write" --> AX["api/index.js (Axios)"]
    end

    subgraph "Backend Space (FastAPI)"
        R["routers/chapters.py"] -- "calls" --> SE["SkillExecutor.py"]
        SE -- "invokes" --> CL["Skill: /webnovel-write"]
        SE -- "uses" --> AI["AIService.py"]
    end

    subgraph "Data & Skill Space"
        CL -- "reads/writes" --> ST["state.json"]
        CL -- "queries" --> RAG["vectors.db"]
        AI -- "requests" --> LLM["OpenAI/Claude API"]
    end
```
Sources: [backend/main.py:14-38](), [backend/services/skill_executor.py:43-49](), [frontend/src/views/ProjectView.vue:6-10]()

---

## Backend API (FastAPI)

The backend is organized into functional routers that map directly to the system's data modules. It manages multi-project registration via the `ProjectsManager` and handles long-running AI tasks using Server-Sent Events (SSE) for real-time feedback in the UI.

### Key Services
*   **SkillExecutor**: The bridge that executes `.claude/skills` logic within the Python environment [backend/services/skill_executor.py:43-45]().
*   **AIService**: A centralized wrapper for OpenAI-compatible APIs, supporting both standard and streaming completions [backend/services/ai_service.py:19-25]().
*   **ProjectsManager**: Manages the registry of webnovel projects and handles project-level configuration [backend/main.py:32]().

For detailed documentation on the API endpoints and service logic, see **[Backend API (FastAPI)](#5.1)**.

Sources: [backend/main.py:14-38](), [backend/services/skill_executor.py:1-40]()

---

## Frontend Application (Vue/Vite)

The frontend is a Single Page Application (SPA) built with **Vue 3**, **Vite**, and **Pinia**. It features a "Premium Redesign" focused on a high-density information workspace suitable for professional writers.

### Two-Layer Routing
The frontend uses a hierarchical routing strategy:
1.  **Project Selector (HomeView)**: Users select an existing project or initialize a new one via the `ProjectView` [frontend/src/views/ProjectView.vue:2-10]().
2.  **Workspace (WorkspaceLayout)**: Once a project is active, the UI switches to a sidebar-driven workspace containing the Dashboard, Outline Editor, Writing Room, and Entity Manager.

### Main Workspace Views
*   **Dashboard**: Project health and progress overview.
*   **Outline View**: Tree-based management of volumes and chapters [backend/routers/outlines.py:28-38]().
*   **Write View**: The primary editor where `webnovel-write` is triggered.
*   **Entity Manager**: Interface for the `CharacterLibrary` and world-building files [backend/routers/characters.py:2-5]().

For details on frontend components, stores, and the UI architecture, see **[Frontend Application (Vue/Vite)](#5.2)**.

Sources: [frontend/src/views/ProjectView.vue:12-30](), [backend/routers/outlines.py:28-38]()

---

## Workspace Integration Diagram

This diagram shows how the `ProjectStore` acts as the source of truth for the frontend, synchronizing with the backend routers.

**Frontend State & Backend Sync**
```mermaid
sequenceDiagram
    participant UI as Vue Component
    participant Store as Pinia (projectStore)
    participant API as FastAPI Router
    participant Skill as SkillExecutor

    UI->>Store: dispatch fetchStatus()
    Store->>API: GET /api/projects/status
    API-->>Store: return ProjectMetadata
    Store-->>UI: update Reactive State

    UI->>API: POST /api/chapters/write (chapter_id)
    API->>Skill: run_skill("webnovel-write", args)
    Skill-->>API: Stream SSE Events
    API-->>UI: Progress Updates (SSE)
```
Sources: [frontend/src/views/ProjectView.vue:194-208](), [backend/services/skill_executor.py:43-49](), [backend/main.py:31-38]()

---

