<!-- source: DeepWiki mcp.deepwiki.com · repo xiamuceer-j/MuMuAINovel · page 12 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- backend/.env.example
- backend/app/api/chapters.py
- backend/app/api/characters.py
- backend/app/api/inspiration.py
- backend/app/api/outlines.py
- backend/app/api/relationships.py
- backend/app/api/settings.py
- backend/app/api/wizard_stream.py
- backend/app/models/settings.py
- backend/app/schemas/chapter.py
- backend/app/schemas/outline.py
- backend/app/schemas/settings.py
- backend/app/services/chapter_context_service.py
- backend/app/services/foreshadow_service.py
- backend/app/services/json_helper.py
- backend/app/services/plot_analyzer.py
- backend/app/services/plot_expansion_service.py
- backend/app/services/prompt_service.py
- frontend/package-lock.json
- frontend/package.json
- frontend/pnpm-lock.yaml
- frontend/src/pages/Chapters.tsx
- frontend/src/pages/Outline.tsx
- frontend/src/pages/RelationshipGraph.tsx
- frontend/src/pages/Relationships.tsx
- frontend/src/pages/Settings.tsx
- frontend/src/services/api.ts
- frontend/src/store/hooks.ts
- frontend/src/types/index.ts

</details>



This glossary defines technical terms, architectural patterns, and domain-specific jargon used within the MuMuAINovel codebase. It serves as a reference for onboarding engineers to understand the mapping between natural language features and their underlying code implementations.

## 1. Core Architectural Patterns

### Outline Modes (大纲模式)
The system supports two distinct workflows for transforming high-level plot points into chapter content, governed by the `outline_mode` field in the `Project` model [backend/app/models/project.py]().

| Term | Code Entity | Description |
|:---|:---|:---|
| **One-to-One** | `one-to-one` | A mode where one `Outline` entity maps directly to exactly one `Chapter`. Creating an outline automatically triggers chapter stub creation [backend/app/api/outlines.py:75-87](). |
| **One-to-Many** | `one-to-many` | The advanced workflow where one high-level `Outline` is expanded into multiple detailed `Chapters` via an intermediate `ExpansionPlan` [backend/app/services/chapter_context_service.py:15-16](). |

### Context Building (上下文构建)
To maintain narrative consistency, the system dynamically gathers project metadata, character details, and previous plot points before calling an LLM.

**Context Construction Flow**
```mermaid
graph TD
    A["Request: Generate Chapter"] --> B["ContextBuilder Selection"]
    B -- "Project.outline_mode == 'one-to-many'" --> C["OneToManyContextBuilder"]
    B -- "Project.outline_mode == 'one-to-one'" --> D["OneToOneContextBuilder"]
    C --> E["Fetch StoryMemory & PlotAnalysis"]
    D --> E
    E --> F["Format via PromptService"]
    F --> G["AIService.generate_text_stream"]
```
*Sources: [backend/app/services/chapter_context_service.py:14-17](), [backend/app/api/chapters.py:14-17]()*

---

## 2. AI & Prompt Subsystem

### RTCO Framework
A structured prompting framework used in `PromptService` [backend/app/services/prompt_service.py:78-80]() to ensure reliable LLM outputs.
*   **R (Role):** System role definition (e.g., "资深的世界观设计师" [backend/app/services/prompt_service.py:82]()).
*   **T (Task):** Specific creative objective (e.g., "构建完整的世界观设定" [backend/app/services/prompt_service.py:87]()).
*   **C (Constraints):** Formatting and content taboos (e.g., "禁止事项" [backend/app/services/prompt_service.py:189]()).
*   **O (Output):** Strict JSON schema requirements (e.g., "输出格式" [backend/app/services/prompt_service.py:135]()).

### SSE (Server-Sent Events)
The primary protocol for real-time AI interactions, allowing the backend to push incremental updates to the frontend [backend/app/utils/sse_response.py]().

*   **WizardProgressTracker:** A utility used in stream generators to send standardized progress updates like `preparing`, `generating`, and `parsing` [backend/app/api/wizard_stream.py:51-53]().
*   **ssePost:** The frontend utility in `sseClient.ts` that handles the stream over POST requests [frontend/src/services/api.ts:3]().

### MCP (Model Context Protocol)
An integration layer allowing the LLM to call external tools during generation.
*   **MCPPlugin:** Model for external tool server configurations [backend/app/api/settings.py]().
*   **Tool Discovery:** Dynamic querying of MCP servers for available functions [frontend/src/pages/Settings.tsx:4]().

---

## 3. Narrative Domain Terms

### Expansion Plan (章节规划)
In `one-to-many` mode, the `ExpansionPlan` acts as a bridge between an outline and concrete chapters. It contains `scenes`, `key_events`, and `characters_involved` [frontend/src/pages/Outline.tsx:68-83]().

### Plot Analyzer & Story Memory
The "Long-term Memory" system of the novel.
*   **PlotAnalyzer:** Extracts semantic meaning from written chapters [backend/app/services/plot_analyzer.py:55]().
*   **StoryMemory:** Stores extracted plot points and character states to prevent AI hallucinations [backend/app/models/memory.py:27]().

### Foreshadowing (伏笔管理)
A specialized service for tracking unresolved plot threads.
*   **ForeshadowService:** Analyzes text to detect when a narrative "hook" is introduced or resolved [backend/app/services/foreshadow_service.py:57]().

---

## 4. Technical Components Mapping

### From Feature to Code Entity

| Feature Name (CN) | Technical Term | Primary Code Files |
|:---|:---|:---|
| **项目向导** | Project Wizard | `wizard_stream.py`, `ProjectWizardNew.tsx` |
| **灵感模式** | Inspiration Mode | `Inspiration.tsx`, `inspiration.py` |
| **提示词工坊** | Prompt Workshop | `PromptWorkshop.tsx`, `prompt_service.py` |
| **拆书功能** | Book Import | `BookImport.tsx`, `book_import_service.py` |
| **写作风格** | Writing Styles | `WritingStyleManager`, `writing_style.py` |

### Data Flow: AI Generation to Database
This diagram illustrates how a "Generate" request moves through the system.

```mermaid
sequenceDiagram
    participant UI as "Chapters.tsx"
    participant API as "api/chapters.py"
    participant AS as "AIService"
    participant PS as "PromptService"
    participant DB as "PostgreSQL (AsyncSession)"

    UI->>API: POST /generate (SSE)
    API->>PS: build_prompt(context)
    PS-->>API: Formatted Prompt (RTCO)
    API->>AS: generate_text_stream()
    loop Token Streaming
        AS-->>API: text_chunk
        API-->>UI: data: {"content": "..."}
    end
    API->>DB: update Chapter(content, word_count)
    DB-->>API: Commit Transaction
    API-->>UI: event: finish
```
*Sources: [backend/app/api/chapters.py:78-103](), [backend/app/services/ai_service.py:53](), [frontend/src/pages/Chapters.tsx:97-115]()*

---

## 5. Database & State Terms

### Connection Pool (连接池)
The system uses `SQLAlchemy` with `asyncpg`. Configuration parameters like `DATABASE_POOL_SIZE` control concurrent connections [backend/.env.example:294]().

### User Isolation (多用户隔离)
The `user_id` is extracted from the session and used in queries (e.g., `Project.user_id == user_id`) to ensure data privacy [backend/app/api/wizard_stream.py:30-39]().

### Sync Hooks
Custom React hooks in `frontend/src/store/hooks.ts` that encapsulate logic for fetching data and updating the `Zustand` store.
*   **useChapterSync:** Handles fetching chapter lists and updating local state [frontend/src/pages/Chapters.tsx:6]().
*   **useOutlineSync:** Manages the state of the plot structure [frontend/src/pages/Outline.tsx:7]().

*Sources: [backend/app/database.py:12](), [backend/app/api/common.py:13](), [frontend/src/store/hooks.ts]() status.*