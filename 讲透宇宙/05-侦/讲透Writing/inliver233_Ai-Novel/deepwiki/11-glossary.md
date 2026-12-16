<!-- source: DeepWiki mcp.deepwiki.com · repo inliver233/Ai-Novel · page 11 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/auth.py
- backend/app/api/routes/llm_preset.py
- backend/app/api/routes/llm_profiles.py
- backend/app/api/routes/outline.py
- backend/app/api/routes/projects.py
- backend/app/api/routes/prompts.py
- backend/app/core/config.py
- backend/app/llm/capabilities.py
- backend/app/main.py
- backend/app/models/__init__.py
- backend/app/resources/prompt_presets/outline_generate_v3/templates/sys.outline.contract.json.md
- backend/app/resources/prompt_presets/outline_generate_v3/templates/user.outline.material.md
- backend/app/schemas/llm_test.py
- backend/app/services/context_budget_observability.py
- backend/app/services/fractal_memory_service.py
- backend/app/services/generation_service.py
- backend/app/services/graph_context_service.py
- backend/app/services/memory_retrieval_service.py
- backend/app/services/prompt_task_catalog.py
- backend/app/services/user_activity_service.py
- backend/app/services/user_usage_service.py
- backend/app/services/vector_rag_service.py
- backend/tests/test_admin_user_stats.py
- backend/tests/test_fractal_memory_service.py
- backend/tests/test_graph_context_prompt_block_limits.py
- backend/tests/test_llm_profile_sync_preset_defaults.py
- backend/tests/test_memory_preview_endpoints.py
- backend/tests/test_outline_generation_guidance.py
- backend/tests/test_user_usage_stats.py
- frontend/src/components/ui/ProgressBar.test.tsx
- frontend/src/components/ui/ProgressBar.tsx
- frontend/src/components/writing/AiGenerateDrawer.tsx
- frontend/src/index.css
- frontend/src/lib/uiCopy.ts
- frontend/src/pages/OutlinePage.tsx
- frontend/src/pages/ProjectWizardPage.tsx
- frontend/src/pages/PromptStudioPage.tsx
- frontend/src/pages/PromptTemplatesPage.tsx
- frontend/src/pages/RegisterPage.tsx
- frontend/src/pages/TaskCenterPage.tsx
- frontend/src/pages/WorldBookPage.tsx
- frontend/src/pages/WritingPage.tsx
- frontend/src/pages/taskCenter/ProjectTaskRuntimePanel.tsx
- frontend/src/pages/writing/useChapterGeneration.ts
- frontend/src/services/apiClient.ts
- frontend/src/services/sseClient.ts

</details>



This page defines the core technical terms, domain concepts, and architectural abbreviations used throughout the **ainovel** codebase. It serves as a reference for onboarding engineers to bridge the gap between creative writing terminology and the underlying implementation.

## Core Domain Concepts

### Project & Project Settings
A **Project** is the root entity for all creative work. It contains metadata like `genre`, `logline`, and `world_setting`. **ProjectSettings** [backend/app/models/project_settings.py]() extends this by storing configuration for the writing process, such as the `style_guide` and `constraints` [backend/app/api/routes/outline.py:145-148]().

### Outline
The structural backbone of a story. An **Outline** [backend/app/models/outline.py:50]() consists of a `content_md` (human-readable text) and a `structure_json` [backend/app/api/routes/outline.py:84-85]().
*   **Segmented Generation**: A mode triggered for projects with $\ge 80$ chapters [backend/app/api/routes/outline.py:67](). It generates the outline in batches to avoid LLM context window limits and output truncation [backend/tests/test_outline_generation_guidance.py:59-64]().

### Chapter Marker
A specific syntax used in LLM streaming responses to denote structural boundaries. The `createChapterMarkerStreamParser` [frontend/src/services/chapterMarkerStreamParser.ts:9]() in the frontend identifies these markers to provide real-time UI feedback during generation.

### World Book
A collection of `WorldBookEntry` items. These are "lore" snippets (characters, locations, items) that are conditionally injected into the LLM prompt based on keyword triggers found in the current writing context [frontend/src/pages/writing/useChapterGeneration.ts:205-209]().

---

## Technical Infrastructure

### SSE (Server-Sent Events)
The primary protocol for real-time AI generation. The backend uses `create_sse_response` [backend/app/api/routes/outline.py:41]() to stream tokens, progress updates, and results. The frontend utilizes a specialized `SSEPostClient` [frontend/src/services/sseClient.ts:76]() to handle these streams, which supports standard events like `progress`, `chunk`, and `result` [frontend/src/services/sseClient.ts:4-24]().

### Request ID (`request_id`)
A unique UUID assigned to every HTTP request via the `request_id_and_logging_middleware` [backend/app/main.py:179-182](). It is used for distributed tracing and log correlation. In the frontend, it is often displayed in error messages to facilitate debugging [frontend/src/lib/uiCopy.ts:6]().

### Task Queue & Watchdog
The system manages long-running background jobs (like batch chapter generation) via `ProjectTask`. The `project_task_watchdog` [backend/app/main.py:134]() is a background process started during the FastAPI lifespan that monitors and reconciles these tasks [backend/app/services/project_task_runtime_service.py:26]().

---

## Memory & Context Systems

| Term | Definition | Implementation Pointer |
| :--- | :--- | :--- |
| **Fractal Memory** | Hierarchical compression of story context (Scenes $\to$ Arcs $\to$ Sagas). | `FractalMemoryService` [backend/app/services/fractal_memory_service.py]() |
| **Structured Memory** | Graph-based storage of entities and relationships. | `MemoryEntity`, `MemoryRelation` [frontend/src/pages/taskCenter/TaskCenterPageSections.tsx]() |
| **Vector RAG** | Retrieval-Augmented Generation using embeddings and vector search. | `VectorRagService` [backend/app/services/vector_rag_service.py]() |
| **Story Memory** | Tracking of plot points, hooks, and open loops. | `StoryMemory` [frontend/src/lib/uiCopy.ts:89]() |

---

## System Interaction Diagrams

### Diagram: From User Intent to Code Entity
This diagram maps the natural language writing process to specific classes and routes in the codebase.

Title: Writing Workflow Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Generate an Outline'"]
        B["'Write Chapter 5'"]
        C["'Look up Character lore'"]
    end

    subgraph "Code Entity Space"
        A -->|POST /api/outline/generate| RA["outline.py:router"]
        RA -->|Uses| PN["OutlinePayloadNormalizer"]
        
        B -->|useChapterGeneration| UC["useChapterGeneration.ts"]
        UC -->|POST /api/chapters/generate| RC["chapters.py:router"]
        RC -->|Calls| GS["generation_pipeline.py"]
        
        C -->|Trigger| WB["WorldBookEntry"]
        WB -->|Retrieval| MRS["memory_retrieval_service.py"]
    end
```
Sources: [backend/app/api/routes/outline.py:54](), [frontend/src/pages/writing/useChapterGeneration.ts:106](), [backend/app/services/outline_payload_normalizer.py:52](), [backend/app/services/memory_retrieval_service.py]()

### Diagram: AI Generation Data Flow
This diagram illustrates how the system assembles context and handles the LLM response.

Title: AI Generation Context Assembly
```mermaid
graph LR
    subgraph "Input Assembly"
        P["ProjectSettings"]
        S["StyleGuide"]
        M["MemoryContextPack"]
    end

    subgraph "Processing Layer"
        P & S & M --> GS["generation_service.py"]
        GS -->|render_preset| PP["prompt_presets"]
        PP -->|call_llm_stream| LLM["LLM Provider"]
    end

    subgraph "Output Handling"
        LLM -->|Stream| SSE["SSEPostClient"]
        SSE -->|Parse| CM["chapterMarkerStreamParser.ts"]
        CM -->|Update| UI["WritingPage UI"]
    end
```
Sources: [backend/app/services/generation_service.py](), [frontend/src/services/sseClient.ts:76](), [frontend/src/services/chapterMarkerStreamParser.ts:9](), [backend/app/api/routes/outline.py:145-165]()

---

## Abbreviations Table

| Abbreviation | Full Name | Description |
| :--- | :--- | :--- |
| **MCP** | Memory Context Pack | A unified data structure containing all retrieved memory items for a prompt [frontend/src/pages/writing/writingPageCopy.ts:200](). |
| **RRF** | Reciprocal Rank Fusion | Algorithm used to combine results from keyword search and vector search [backend/app/services/vector_rag_service.py](). |
| **RBAC** | Role-Based Access Control | Permissions system checking if a `user_id` can edit a `project_id` [backend/app/api/deps.py:15](). |
| **OIDC** | OpenID Connect | Protocol used for LinuxDo external authentication [backend/app/api/routes/auth.py:191](). |
| **SSE** | Server-Sent Events | Unidirectional real-time communication for LLM token streaming [backend/app/utils/sse_response.py](). |

Sources: [frontend/src/pages/writing/writingPageCopy.ts:200](), [backend/app/api/deps.py:15](), [backend/app/api/routes/auth.py:191](), [backend/app/utils/sse_response.py]()