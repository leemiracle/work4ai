<!-- source: DeepWiki mcp.deepwiki.com · repo Hurricane0698/novelwriter · page 8 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .github/ISSUE_TEMPLATE/bug_report.yml
- .gitignore
- Dockerfile
- README.md
- alembic/versions/029_add_window_index_freshness_contract.py
- alembic/versions/032_add_auth_identities.py
- app/api/auth.py
- app/core/auth.py
- app/core/bootstrap.py
- app/core/cache.py
- app/core/context_assembly.py
- app/core/continuation_postcheck.py
- app/core/copilot/research_tools.py
- app/core/copilot/scope.py
- app/core/derived_assets/__init__.py
- app/core/derived_assets/jobs.py
- app/core/generator.py
- app/core/indexing/__init__.py
- app/core/indexing/builder.py
- app/core/indexing/lifecycle.py
- app/core/indexing/rebuild.py
- app/core/text/__init__.py
- app/core/text/catalog.py
- app/core/text/zh.py
- app/schemas.py
- app/utils/prompts.py
- docs/screenshot.png
- scripts/selfhost_smoke.sh
- tests/bootstrap/test_runtime.py
- tests/copilot/test_runtime.py
- tests/indexing/test_freshness_contract.py
- tests/test_continuation_postcheck.py
- tests/test_github_oauth_login.py
- tests/test_invite_quota.py
- tests/test_prompt_catalog.py
- tests/test_release_pipeline_contract.py
- tests/test_upload_novel.py
- web/src/__tests__/NovelStudioPage.test.tsx
- web/src/components/generation/ProseWarningsPanel.tsx
- web/src/components/novel-copilot/NovelCopilotCard.tsx
- web/src/components/studio/stages/ContinuationResultsStage.tsx
- web/src/constants/labels.ts
- web/src/lib/postcheckWarnings.ts
- web/src/lib/uiMessages.ts
- web/src/lib/warningMessages.ts
- web/src/pages/NovelStudioPage.tsx
- web/src/types/api.ts

</details>



This page provides technical definitions and code pointers for domain-specific terms, abbreviations, and architectural concepts used within the NovelWriter (NovWr) codebase.

## Core System Modes

### Studio (NovWr Studio)
The primary writing workspace designed for immersive drafting. It manages the lifecycle of a chapter from initial prompt to multi-variant generation and final adoption.
*   **Implementation**: `web/src/pages/NovelStudioPage.tsx` [web/src/pages/NovelStudioPage.tsx:1-50]()
*   **Key Logic**: Manages stage-based navigation (Chapter, Write, Results) and coordinates with the backend generation engine.

### Atlas (NovWr Atlas)
The world-building and governance workspace. It provides a structural view of the "World Model," allowing authors to manage entities, relationships, and systems.
*   **Implementation**: `web/src/src/pages/NovelAtlasPage.tsx` (referenced in [README.md:75-79]())
*   **Purpose**: Ensures "World Model consistency" by providing tools for manual entry and AI-assisted extraction.

### Selfhost vs. Hosted
*   **Selfhost**: A deployment mode intended for private use. It defaults to a single administrative user, local SQLite storage, and "Bring Your Own Key" (BYOK) for LLM access. [Dockerfile:62-67](), [app/config.py]()
*   **Hosted**: A multi-tenant environment supporting GitHub OAuth, invite codes, and centralized quota management. [deploy/hosted/docker-compose.yml:132-135]()

---

## World Model Concepts

### World Model
The underlying graph of structured knowledge that represents the novel's setting. It consists of three primary primitives: Entities, Relationships, and Systems.
*   **Source**: [app/models.py](), [app/core/world/]()
*   **Data Flow**: Extracted during **Bootstrap**, stored in the DB, and injected into the LLM context during **Continuation**.

### Entity (`WorldEntity`)
A discrete person, place, item, or faction within the story.
*   **Code**: `WorldEntity` class in `app/models.py`. [app/core/bootstrap.py:33]()
*   **Attributes**: Includes `name`, `entity_type`, `aliases`, and `visibility`.

### Relationship (`WorldRelationship`)
A typed link between two entities (e.g., "A is the father of B").
*   **Code**: `WorldRelationship` class in `app/models.py`. [app/core/bootstrap.py:33]()
*   **Signature**: A unique hash (`relationship_signature`) used to prevent duplicate extraction. [app/core/bootstrap.py:26-28]()

### System (`WorldSystem`)
High-level rules or frameworks governing the world, such as magic systems, power levels, or historical timelines.
*   **Code**: `WorldSystem` class in `app/models.py`. [app/core/copilot/research_tools.py:21]()

---

## AI & Generation Pipeline

### Continuation
The process of generating the next segment of prose based on the current chapter and user instructions.
*   **Entry Point**: `continue_novel` or `continue_novel_stream` in `app/core/generator.py`.
*   **Request Schema**: `ContinueRequest` defines `num_versions`, `prompt`, and `target_chars`. [app/schemas.py:130-155]()

### Context Assembly
The subsystem responsible for selecting which parts of the World Model and Lorebook to inject into the LLM prompt based on the current chapter's content.
*   **Logic**: `app/core/context_assembly.py`.
*   **Process**: Uses Aho-Corasick matching to find entity names in the recent text and pulls relevant metadata into `<supplementary_lore>` tags. [app/schemas.py:194-204]()

### Prose Check
A deterministic post-generation validation layer that flags quality issues like repeated n-grams or abnormal sentence lengths.
*   **Code**: `app/core/prose_check.py`.
*   **UI Component**: `ProseWarningsPanel`. [web/src/components/generation/ProseWarningsPanel.tsx:12-32]()

### Lore Drift (Continuation Postcheck)
AI-driven or regex-based detection of inconsistencies between the generated text and the established World Model.
*   **Code**: `app/core/continuation_postcheck.py`.
*   **Storage**: `postcheckActiveWarningsStorage` tracks these in the frontend. [web/src/components/studio/stages/ContinuationResultsStage.tsx:13-16]()

---

## Background Processing & Jobs

### Bootstrap
An automated pipeline that scans existing chapters to "seed" the World Model by extracting entities and relationships.
*   **States**: `pending` → `tokenizing` → `extracting` → `windowing` → `refining` → `completed`. [app/core/bootstrap.py:51-58]()
*   **Refinement**: Uses LLM to deduplicate and categorize candidates found during tokenization. [app/core/bootstrap.py:228-230]()

### Window Index
A derived search artifact (usually a serialized index) used for high-speed context retrieval.
*   **Status Contract**: `missing`, `stale`, `fresh`, or `failed`. [app/core/indexing/lifecycle.py:25-36]()
*   **Rebuild**: Triggered when chapter text changes, incrementing the `window_index_revision`. [app/core/indexing/lifecycle.py:64-77]()

### Derived Asset Job
A generic framework for managing long-running background tasks that produce data artifacts (like the Window Index).
*   **Code**: `app/core/derived_assets/`. [app/core/indexing/lifecycle.py:11-19]()

---

## Novel Copilot

### Tool Loop
The iterative process where the Copilot agent calls internal "tools" (find, open, read) to gather evidence before presenting a suggestion.
*   **Tools**: `load_scope_snapshot`, `find`, `open`, `read`. [app/core/copilot/research_tools.py:47-115]()
*   **Cognitive Flow**: Follows a strict "Find -> Open -> Read" flow to minimize hallucination. [README.md:81-82]()

### Evidence Pack
A discrete unit of information (e.g., a chapter snippet or an entity's history) retrieved by the Copilot during research.
*   **Implementation**: `EvidencePack` in `app/core/copilot/workspace.py`. [app/core/copilot/research_tools.py:19]()

---

## Technical Mapping Diagrams

### From Natural Language to Code Entities (Generation)
This diagram shows how a user's intent in the "Natural Language Space" is transformed into structured code objects during the generation process.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt: 'Write a fight scene'"]
        B["Chapter Content: 'Monkey King enters...'"]
    end

    subgraph "Code Entity Space (app/core/)"
        C["ContinueRequest (app/schemas.py)"]
        D["ContextAssembler (app/core/context_assembly.py)"]
        E["AhoCorasick (app/core/lorebook/)"]
        F["WorldEntity (app/models.py)"]
        G["AIClient (app/core/ai_client.py)"]
    end

    A --> C
    B --> E
    E --> F
    F --> D
    C --> D
    D --> G
    G --> H["ContinuationResponse (app/schemas.py)"]
```
**Sources**: [app/schemas.py:130-155](), [app/core/context_assembly.py](), [app/core/copilot/research_tools.py:205-212]()

### Bootstrap Pipeline Data Flow
This diagram maps the logical steps of world extraction to the specific functions and statuses in the codebase.

```mermaid
graph LR
    subgraph "Input"
        CH["Chapter Text"]
    end

    subgraph "Pipeline (app/core/bootstrap.py)"
        T["tokenize_text"]
        EX["extract_candidates"]
        REF["refine_candidates_with_llm"]
    end

    subgraph "Database (app/models.py)"
        JOB["BootstrapJob (Status: refining)"]
        ENT["WorldEntity (Origin: bootstrap)"]
    end

    CH --> T
    T --> EX
    EX --> JOB
    JOB --> REF
    REF --> ENT
```
**Sources**: [app/core/bootstrap.py:51-69](), [app/core/bootstrap.py:228-230](), [app/models.py]()

---

## Common Abbreviations
| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **BYOK** | Bring Your Own Key | Users provide their own `OPENAI_API_KEY` in the UI. [README.md:87]() |
| **SSE** | Server-Sent Events | Used for streaming AI responses to the frontend. [web/src/services/api.ts]() |
| **SPA** | Single Page Application | The React frontend architecture. [web/src/App.tsx]() |
| **ORM** | Object-Relational Mapping | SQLAlchemy's role in mapping `app/models.py` to the DB. [app/models.py]() |
| **CJK** | Chinese, Japanese, Korean | Language-specific logic for tokenization and prose checks. [app/core/continuation_postcheck.py]() |

**Sources**: [README.md:87](), [app/schemas.py:130-155](), [app/core/bootstrap.py:51-69](), [app/core/indexing/lifecycle.py:25-36]()