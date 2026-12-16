<!-- source: DeepWiki mcp.deepwiki.com · repo Hurricane0698/novelwriter · page 2 Backend — Core Systems · fetched 2026-11-12 -->

# Backend — Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/models.py
- app/schemas.py
- app/selfhost_db_bootstrap.py
- tests/test_chapter_crud.py
- tests/test_selfhost_db_bootstrap.py
- web/src/__tests__/NovelStudioPage.test.tsx
- web/src/lib/postcheckWarnings.ts
- web/src/lib/warningMessages.ts
- web/src/types/api.ts

</details>



The NovelWriter backend is a **FastAPI** application designed to manage the lifecycle of a novel, from initial draft ingestion to AI-assisted expansion. It coordinates a complex interplay between traditional relational data (SQLAlchemy), high-performance text matching (Aho-Corasick), and large language model (LLM) orchestration.

## System Architecture Overview

The backend is structured into several functional layers that separate data persistence, business logic, and the external API.

### Core Components and Code Mapping
The following diagram illustrates the relationship between logical backend systems and their primary implementation files.

**Backend System Map**
```mermaid
graph TD
    subgraph "API Layer"
        R_Nov["novels.py (Router)"]
        R_Wld["world.py (Router)"]
        R_Cop["copilot.py (Router)"]
    end

    subgraph "Core Logic"
        LLM["AI Generation Engine (llm.py)"]
        WM["World Model (world/)"]
        PQ["Prose Quality (prose_check.py)"]
        LM["Lore Manager (lorebook/)"]
    end

    subgraph "Data Persistence"
        ORM["SQLAlchemy Models (models.py)"]
        DB[("SQLite/PostgreSQL")]
    end

    R_Nov --> LLM
    R_Nov --> PQ
    R_Wld --> WM
    R_Cop --> WM
    LLM --> LM
    WM --> ORM
    ORM --> DB
```
Sources: [app/api/novels.py:1-50](), [app/models.py:24-100](), [app/schemas.py:17-40]()

---

## Subsystem Directories

### [Data Models & Database](#2.1)
The persistence layer uses **SQLAlchemy ORM**. The schema is centered around the `Novel` entity, which serves as the root for `Chapter`, `WorldEntity`, and `LoreEntry` records. A critical feature of the database layer is the **Self-host Bootstrap Logic**, which ensures that local SQLite databases are automatically migrated to the latest schema version on startup without manual CLI intervention.
*   **Key Entities**: `Novel`, `Chapter`, `WorldEntity`, `WorldRelationship`, `User`.
*   **Logic**: `ensure_selfhost_database_ready` handles unversioned schema upgrades for self-hosted users.
*   **For details, see [Data Models & Database](#2.1)**.

Sources: [app/models.py:24-160](), [app/selfhost_db_bootstrap.py:183-220]()

### [API Layer](#2.2)
The API is built with **FastAPI** and utilizes Pydantic schemas for strict request/response validation. It implements dependency injection for authentication and novel access control (`verify_novel_access`).
*   **Key Routers**: `/api/novels`, `/api/world`, `/api/copilot`, `/api/lorebook`.
*   **For details, see [API Layer](#2.2)**.

Sources: [app/schemas.py:17-130](), [app/api/novels.py:1-20]()

### [Authentication & Quota System](#2.3)
The system supports two deployment modes:
1.  **Self-hosted**: Single-user mode with no quotas.
2.  **Hosted**: Multi-tenant mode with GitHub OAuth, JWT-based sessions, and a three-step Quota Reservation lifecycle (`reserve` → `charge` → `finalize`) to prevent AI spend overruns.
*   **For details, see [Authentication & Quota System](#2.3)**.

Sources: [app/models.py:146-175](), [app/schemas.py:247-260]()

### [AI Generation Engine](#2.4)
This engine manages the `continue_novel` pipeline. It handles prompt assembly, context window management, and the actual LLM interaction. It supports **Bring Your Own Key (BYOK)** via custom headers and implements semaphores to limit concurrent AI generations.
*   **For details, see [AI Generation Engine](#2.4)**.

Sources: [app/schemas.py:130-157](), [app/schemas.py:207-210]()

### [Prose Quality Checks & Post-generation Validation](#2.5)
Post-generation, the backend runs two validation layers:
1.  **Prose Check**: Deterministic Python logic to detect repetitive n-grams or abnormal sentence lengths.
2.  **Continuation Postcheck**: Regex-based detection of "lore drift" (e.g., using a character name that hasn't been introduced or contradicts the world model).
*   **For details, see [Prose Quality Checks & Post-generation Validation](#2.5)**.

Sources: [app/schemas.py:172-193](), [web/src/lib/postcheckWarnings.ts:33-64]()

### [World Model — Backend Logic](#2.6)
The World Model is the "Source of Truth" for the novel's universe. It tracks entities and their relationships. The **Lorebook** is a performance-optimized subset of this data, using an **Aho-Corasick automaton** to perform keyword matching in `<10ms` for real-time context injection during AI generation.
*   **Logic**: `canonicalize_relationship_label` ensures consistency in how entities relate.
*   **For details, see [World Model — Backend Logic](#2.6) and [Lorebook & Context Injection](#2.7)**.

Sources: [app/models.py:104-144](), [app/schemas.py:218-246](), [web/src/types/api.ts:123-185]()

---

## Data Flow: From Request to Response

The following diagram bridges the **Natural Language Space** (User Input) to the **Code Entity Space** (Internal Models and Logic).

**Generation Request Lifecycle**
```mermaid
sequenceDiagram
    participant U as User (Frontend)
    participant A as API (novels.py)
    participant C as Context (assemble_writer_context)
    participant L as Lore (LoreManager)
    participant G as LLM (AIClient)
    participant V as Validator (prose_check.py)

    U->>A: POST /api/novels/{id}/chapters/{num}/continue
    Note over A: verify_novel_access()
    A->>C: assemble_writer_context()
    C->>L: Match Keywords (Aho-Corasick)
    L-->>C: LoreEntry Fragments
    C->>G: Send Prompt + Context
    G-->>A: Raw Text Stream
    A->>V: prose_check(text)
    V-->>A: List[ProseWarning]
    A->>U: NDJSON (Content + Warnings)
```
Sources: [app/api/novels.py:1-50](), [app/schemas.py:194-210](), [web/src/types/api.ts:63-114]()

## Core Backend Entities (Summary Table)

| Entity | Code Reference | Responsibility |
| :--- | :--- | :--- |
| **Novel** | `app.models.Novel` | Root container; tracks `window_index` and language. |
| **Chapter** | `app.models.Chapter` | Individual story segments; used for context assembly. |
| **WorldEntity** | `app.models.WorldEntity` | Characters, locations, or items in the world model. |
| **LoreEntry** | `app.models.LoreEntry` | Injected snippets triggered by keywords (`LoreKey`). |
| **DerivedAssetJob** | `app.models.DerivedAssetJob` | Background tasks for building search indices. |

Sources: [app/models.py:24-144](), [app/selfhost_db_bootstrap.py:77-90]()

---

