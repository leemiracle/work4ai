<!-- source: DeepWiki mcp.deepwiki.com · repo inliver233/Ai-Novel · page 4 Writing Workflow · fetched 2026-11-12 -->

# Writing Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/outline.py
- backend/app/resources/prompt_presets/outline_generate_v3/templates/sys.outline.contract.json.md
- backend/app/resources/prompt_presets/outline_generate_v3/templates/user.outline.material.md
- backend/tests/test_outline_generation_guidance.py
- frontend/src/components/writing/AiGenerateDrawer.tsx
- frontend/src/pages/OutlinePage.tsx
- frontend/src/pages/ProjectWizardPage.tsx
- frontend/src/pages/WritingPage.tsx
- frontend/src/pages/writing/useChapterGeneration.ts
- frontend/src/services/apiClient.ts
- frontend/src/services/sseClient.ts

</details>



The creative writing workflow in Ai-Novel is a multi-stage pipeline designed to transition from a high-level concept to a fully realized long-form novel. It leverages a combination of structured data (JSON schemas) and Large Language Models (LLMs) to ensure consistency across plot, characters, and style.

### Workflow Overview

The system follows a linear progression for project initialization, but allows for iterative loops between outline management and chapter generation.

1.  **Project Setup**: Defining the "Seed" (Genre, Logline, World Settings).
2.  **Outline Generation**: Creating the "Skeleton" (Chapters, Beats, and Plot Arcs).
3.  **Chapter Writing**: Developing the "Body" (Scene generation, Post-editing, Optimization).
4.  **Batch Generation**: Automated mass production of chapters based on the outline.
5.  **Post-Processing**: Refining content via specialized AI pipelines.

### Creative Lifecycle Diagram

The following diagram illustrates how user intent flows through the frontend components into the backend services and persistence layers.

**Creative Flow: Concept to Content**
```mermaid
graph TD
    subgraph "Natural Language Space (Frontend)"
        A["ProjectWizardPage"] -- "Configure Seed" --> B["OutlinePage"]
        B -- "Generate Structure" --> C["WritingPage"]
        C -- "Iterative Polish" --> D["BatchGenerationModal"]
    end

    subgraph "Code Entity Space (Backend)"
        B -- "POST /api/projects/:id/outline/generate" --> E["outline.py"]
        E -- "calls" --> F["call_llm_stream_messages"]
        F -- "validates" --> G["OutlinePayloadNormalizer"]
        
        C -- "POST /api/chapters/:id/generate" --> H["generation_pipeline.py"]
        H -- "records" --> I["write_generation_run"]
        
        D -- "POST /api/projects/:id/batch_generate" --> J["BatchGenerationTask"]
    end

    subgraph "Persistence (Database)"
        G -- "Save" --> K[("Outline Table")]
        I -- "Save" --> L[("GenerationRun Table")]
        J -- "Save" --> M[("ProjectTask Table")]
    end
```
**Sources:** [frontend/src/pages/ProjectWizardPage.tsx:122-182](), [backend/app/api/routes/outline.py:121-188](), [frontend/src/pages/writing/useChapterGeneration.ts:106-140](), [backend/app/services/run_store.py:37-37]()

---

### 4.1 Project Setup & Wizard
The `ProjectWizardPage` serves as the entry point for new projects. It tracks the state of initialization via `computeWizardProgress` [frontend/src/pages/ProjectWizardPage.tsx:89-98](). 

*   **Initialization Macro**: The `autoOutlineAndChapters` function allows for a one-click setup that generates a 12-chapter starting point [frontend/src/pages/ProjectWizardPage.tsx:122-153]().
*   **Contextual Seed**: Settings include `genre`, `logline`, `world_setting`, and `style_guide` [backend/app/resources/prompt_presets/outline_generate_v3/templates/user.outline.material.md:1-25]().

For details, see [Project Setup & Wizard](#4.1).

### 4.2 Outline Generation & Management
The `OutlinePage` manages the structural integrity of the story. For long-form novels (≥80 chapters), the system switches to a **Segmented Generation Mode** [backend/app/api/routes/outline.py:67-67]().

| Feature | Description | Code Reference |
| :--- | :--- | :--- |
| **Batch Sizing** | Calculates optimal chapter chunks (6-18) for generation. | [backend/app/api/routes/outline.py:56-57]() |
| **Gap Repair** | Identifies and fills missing chapter numbers in the sequence. | [backend/app/api/routes/outline.py:62-65]() |
| **Normalization** | Enforces JSON schema for chapter numbers and beats. | [backend/app/services/outline_payload_normalizer.py:52-52]() |

For details, see [Outline Generation & Management](#4.2).

### 4.3 Chapter Writing & AI Generation
The `WritingPage` provides an IDE-like environment for drafting. The `useChapterGeneration` hook manages the lifecycle of a generation request, including pre-flight checks and SSE (Server-Sent Events) streaming [frontend/src/pages/writing/useChapterGeneration.ts:106-136]().

*   **Plan-First Mode**: Forces the LLM to generate a scene plan before the prose [frontend/src/pages/writing/useChapterGeneration.ts:68-68]().
*   **Marker Stream Parser**: A specialized utility `createChapterMarkerStreamParser` identifies structural markers in the AI stream to update the UI in real-time [frontend/src/services/chapterMarkerStreamParser.ts:9-9]().

For details, see [Chapter Writing & AI Generation](#4.3).

### 4.4 Batch Generation
For high-volume production, the `BatchGenerationTask` handles asynchronous chapter creation. 

**Batch Execution Architecture**
```mermaid
sequenceDiagram
    participant UI as BatchGenerationModal
    participant API as api/routes/projects.py
    participant Worker as BatchGenerationWorker
    participant LLM as generation_pipeline.py

    UI->>API: POST /batch_generate
    API->>Worker: Queue ProjectTask
    loop For Each Chapter
        Worker->>LLM: run_step("generate")
        LLM-->>Worker: Content MD
        Worker->>Worker: Update Progress (SSE)
    end
    Worker-->>UI: Task Complete
```
**Sources:** [frontend/src/pages/writing/useChapterGeneration.ts:133-140](), [backend/app/api/routes/outline.py:41-49]()

For details, see [Batch Generation](#4.4).

### 4.5 Generation Pipeline & Post-Processing
The backend `generation_pipeline.py` defines the discrete steps of text production. Each generation is recorded as a `GenerationRun` to allow for comparison and audit [backend/app/services/run_store.py:37-37]().

*   **Post-Edit**: An optional pass to sanitize and refine AI prose [frontend/src/pages/writing/useChapterGeneration.ts:69-70]().
*   **Content-Optimize**: A high-level rewrite pass based on style guides [frontend/src/pages/writing/useChapterGeneration.ts:71-71]().
*   **Prompt Inspector**: A debugging tool to view the final rendered prompt before it hits the LLM [frontend/src/components/writing/AiGenerateDrawer.tsx:28-28]().

For details, see [Generation Pipeline & Post-Processing](#4.5).

---
**Sources:**
- `frontend/src/pages/ProjectWizardPage.tsx`
- `frontend/src/pages/WritingPage.tsx`
- `frontend/src/pages/OutlinePage.tsx`
- `backend/app/api/routes/outline.py`
- `frontend/src/pages/writing/useChapterGeneration.ts`
- `backend/app/resources/prompt_presets/outline_generate_v3/templates/sys.outline.contract.json.md`
- `frontend/src/services/sseClient.ts`

---

