<!-- source: DeepWiki mcp.deepwiki.com · repo LingyiChen-AI/AIComicBuilder · page 7 API Reference · fetched 2026-11-12 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/lib/api-fetch.ts
- src/lib/assert-project-ownership.ts

</details>



The AI Comic Builder provides a comprehensive REST API surface under the `/api/` prefix. The API is designed to handle long-running generative tasks through an asynchronous task queue, while providing synchronous CRUD operations for project metadata, characters, and shots.

All client-side requests are routed through a standardized `apiFetch` utility [src/lib/api-fetch.ts:10-24](), which automatically injects user identification headers for multi-tenant isolation. Server-side route handlers enforce data ownership by validating the `x-user-id` against the database [src/lib/assert-project-ownership.ts:10-21]().

## API Domain Architecture

The API is logically divided into three primary domains, each managing a specific set of resources and pipeline actions.

### Natural Language to Code Entity Mapping

The following diagram bridges the conceptual requirements of the user with the specific API route handlers and database entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Create a new story'"]
        B["'Add a character'"]
        C["'Generate the script'"]
        D["'Tweak the prompt'"]
    end

    subgraph "Code Entity Space"
        A --> R1["POST /api/projects"]
        R1 --> E1[("projects table")]
        
        B --> R2["POST /api/projects/:id/characters"]
        R2 --> E2[("characters table")]
        
        C --> R3["POST /api/projects/:id/generate"]
        R3 --> E3["Task Queue / Pipeline Handlers"]
        
        D --> R4["PUT /api/prompt-templates/:key"]
        R4 --> E4[("prompt_templates table")]
    end

    style E1 stroke-dasharray: 5 5
    style E2 stroke-dasharray: 5 5
    style E3 stroke-dasharray: 5 5
    style E4 stroke-dasharray: 5 5
```
Sources: [src/lib/api-fetch.ts:1-24](), [src/lib/assert-project-ownership.ts:1-21]()

---

## 7.1 Projects & Episodes API
This domain handles the high-level structural components of a comic. It includes the orchestration of the generation pipeline, where complex tasks (like script parsing or video assembly) are dispatched to the task worker.

*   **Core Resources**: `projects`, `episodes`.
*   **Key Operations**: 
    *   CRUD for projects and episodes.
    *   **Orchestration**: The `generate` route serves as the entry point for all AI-driven pipeline actions (e.g., `script-parse`, `shot-split`, `video-generate`).
    *   **Post-Processing**: Specialized routes for merging episodes into final videos and performing emotional analysis on scripts.

For details, see [Projects & Episodes API](#7.1).

## 7.2 Characters & Shots API
This domain manages the visual assets and scene-level data. It handles the transition from abstract script lines to concrete visual frames and video clips.

*   **Core Resources**: `characters`, `shots`, `shot_assets`.
*   **Key Operations**:
    *   Character visual definition, costume overrides, and relationship mapping.
    *   Shot management, including the upload of reference frames (first/last/scene).
    *   **Asset Versioning**: Managing multiple iterations of frames and videos through the `shot_assets` table.
    *   **Continuity**: Routes for checking visual consistency across shot sequences.

For details, see [Characters & Shots API](#7.2).

## 7.3 Prompt Templates & Agents API
This domain controls the "intelligence" of the system. It manages the modular prompt system and the integration with external LLM/Workflow agents (Bailian, Dify, Coze).

*   **Core Resources**: `prompt_templates`, `agents`, `agent_bindings`.
*   **Key Operations**:
    *   **Template Management**: CRUD for prompt slots, versioning, and applying presets.
    *   **Agent Integration**: Binding specific AI agents to project-level tasks.
    *   **Validation**: Testing prompt templates against the registry before deployment.

For details, see [Prompt Templates & Agents API](#7.3).

---

## Request Pattern & Security

### User Identification
The system uses a fingerprinting mechanism to identify users in a serverless-friendly way. The `apiFetch` wrapper ensures every request includes the `x-user-id` header.

```mermaid
sequenceDiagram
    participant Client as Browser (apiFetch)
    participant Server as Next.js API Route
    participant DB as SQLite (Drizzle)

    Client->>Server: Request + x-user-id Header
    Server->>Server: assertProjectOwnership()
    Server->>DB: SELECT FROM projects WHERE id=? AND userId=?
    DB-->>Server: Project Record / Null
    alt Authorized
        Server-->>Client: 200 OK + Data
    else Unauthorized
        Server-->>Client: 403 Forbidden / 404 Not Found
    end
```
Sources: [src/lib/api-fetch.ts:10-24](), [src/lib/assert-project-ownership.ts:10-21]()

### Error Handling
The API uses a standard `ApiError` class to propagate HTTP status codes and error messages from the backend to the frontend UI [src/lib/api-fetch.ts:3-8]().

| Status Code | Meaning |
| :--- | :--- |
| `200/201` | Success / Resource Created |
| `401/403` | Missing user ID or ownership violation |
| `404` | Resource not found in the user's scope |
| `500` | Internal pipeline or provider error |

Sources: [src/lib/api-fetch.ts:1-24](), [src/lib/assert-project-ownership.ts:1-21]()

---

