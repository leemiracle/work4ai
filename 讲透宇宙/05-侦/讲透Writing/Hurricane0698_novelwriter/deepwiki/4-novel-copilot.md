<!-- source: DeepWiki mcp.deepwiki.com · repo Hurricane0698/novelwriter · page 4 Novel Copilot · fetched 2026-11-12 -->

# Novel Copilot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/core/copilot/__init__.py
- app/core/copilot/apply.py
- app/core/copilot/prompting.py
- app/core/copilot/research_tools.py
- app/core/copilot/scope.py
- app/core/copilot/suggestions.py
- app/core/copilot/tracing.py
- app/core/copilot/workspace.py
- tests/copilot/test_runtime.py
- web/src/components/novel-copilot/NovelCopilotCard.tsx
- web/src/constants/labels.ts

</details>



The **Novel Copilot** is an AI-powered research and governance assistant designed to help authors maintain consistency across their work. Unlike generic chat interfaces, the Copilot is deeply integrated with the [World Model — Backend Logic](#2.6) and the [Window Index — Lifecycle & Derived Asset Jobs](#3.2). It operates within a strict "Research-to-Suggestion" loop, ensuring that every claim made by the AI is backed by verifiable evidence from the novel's text or existing world data.

### System Architecture

The Copilot architecture is designed around the principle of **backend-mediated agency**. The LLM does not directly edit the database; instead, it participates in a tool-loop to gather evidence, proposes "Claims," which the backend then compiles into "Suggestions" for the user to review and apply.

#### High-Level Workflow
1.  **Scope Initialization**: A `CopilotSession` is opened with a specific `CopilotRuntimeProfile` (e.g., `focused_research` or `draft_governance`) [app/core/copilot/scope.py:101-107]().
2.  **Research Tool Loop**: The agent uses tools like `find`, `open`, and `read` to query the [Window Index — Lifecycle & Derived Asset Jobs](#3.2) and [World Model — Backend Logic](#2.6) [app/core/copilot/research_tools.py:47-115]().
3.  **Evidence Assembly**: Discovered facts are stored in a `Workspace` as `EvidencePack` objects [app/core/copilot/workspace.py:17-25]().
4.  **Suggestion Compilation**: The agent proposes changes. The backend validates these against the live DB state to create `CompiledSuggestion` cards [app/core/copilot/suggestions.py:177-184]().
5.  **User Approval (Apply)**: The user reviews suggestions in the UI. Applying a suggestion executes a transactional write to the world model [app/core/copilot/apply.py:168-173]().

#### Natural Language to Code Entity Mapping

The following diagram bridges the user's intent in the "Natural Language Space" to the specific backend entities and state machines that manage the Copilot lifecycle.

**Copilot Lifecycle & Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        A["'Help me fix consistency in Chapter 5'"] --> B["'What is Zhang San's cultivation level?'"]
    end

    subgraph "Code Entity Space (System State)"
        B -->|POST /sessions| CS["CopilotSession (app/models.py)"]
        CS -->|POST /runs| CR["CopilotRun (app/models.py)"]
        
        CR -->|executes| TL["run_tool_loop (app/core/copilot/tool_loop.py)"]
        TL -->|uses| RT["research_tools.py"]
        
        RT -->|finds| EP["EvidencePack (app/core/copilot/workspace.py)"]
        EP -->|compiled into| SG["CompiledSuggestion (app/core/copilot/suggestions.py)"]
        
        SG -->|Apply| AT["apply_suggestions (app/core/copilot/apply.py)"]
        AT -->|Updates| WM["WorldEntity / Relationship (app/models.py)"]
    end

    style CS stroke-width:2px
    style CR stroke-width:2px
    style WM stroke-width:2px
```
Sources: [app/models.py:93-97](), [app/core/copilot/tool_loop.py:78-81](), [app/core/copilot/suggestions.py:56-67](), [app/core/copilot/apply.py:168-173]()

### Integration with the World Model

The Copilot acts as the primary interface for **World Model Governance**. It uses a `ScopeSnapshot` to load a consistent view of the world before a research run begins.

| Component | Role in Copilot | Code Reference |
| :--- | :--- | :--- |
| **ScopeSnapshot** | Captures a point-in-time view of entities, relationships, and systems. | [app/core/copilot/scope.py:64-81]() |
| **EvidenceItem** | A verifiable snippet (chapter excerpt or world row) used to justify a suggestion. | [app/core/copilot/scope.py:84-98]() |
| **Runtime Profile** | Determines the "depth" of research (e.g., `broad_exploration` vs `focused_research`). | [app/core/copilot/scope.py:34-35]() |
| **Apply Boundary** | The transition where an AI "Draft" becomes a "Confirmed" manual entry. | [app/core/copilot/__init__.py:11-12]() |

### The Research Tool Loop

The Copilot does not rely on the LLM's internal memory. It uses a deterministic toolset to interact with the project's data.

**Research Tool Execution Flow**
```mermaid
sequenceDiagram
    participant LLM as AI Agent
    participant RT as research_tools.py
    participant WI as WindowIndex (Search)
    participant DB as SQLAlchemy (World Model)

    LLM->>RT: find(query="Zhang San", scope="story_text")
    RT->>WI: query_index()
    WI-->>RT: match_segments[]
    RT-->>LLM: EvidencePack[ID: "pk_123", preview: "..."]

    LLM->>RT: open(pack_id="pk_123")
    RT-->>LLM: full_chapter_excerpt

    LLM->>RT: read(target_refs=[{"type": "entity", "id": 1}])
    RT->>DB: query(WorldEntity).get(1)
    DB-->>RT: Entity(name="Zhang San")
    RT-->>LLM: Live entity state
```
Sources: [app/core/copilot/research_tools.py:47-115](), [app/core/copilot/workspace.py:147-152]()

### Subsystem Details

The Copilot system is divided into three major areas:

1.  **Backend Research & Lifecycle**: Manages sessions, runs, and the execution of tools against the novel's data. Covers how the AI "thinks" and "searches."
    *   For details, see [Copilot Backend — Research Tools & Session Lifecycle](#4.1).
2.  **Suggestions & Application**: Handles the compilation of AI claims into actionable suggestions and the transactional logic required to update the World Model safely.
    *   For details, see [Copilot Backend — Suggestions & Apply](#4.2).
3.  **Frontend UI Components**: The React implementation of the Copilot drawer, research process visualization, and suggestion cards.
    *   For details, see [Copilot Frontend — UI Components](#4.3).

Sources: [app/core/copilot/__init__.py:4-15](), [app/core/copilot/scope.py:1-40](), [web/src/components/novel-copilot/NovelCopilotCard.tsx:19-40]()

---

