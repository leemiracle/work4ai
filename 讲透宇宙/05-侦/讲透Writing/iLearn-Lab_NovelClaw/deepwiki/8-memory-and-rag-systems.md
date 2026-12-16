<!-- source: DeepWiki mcp.deepwiki.com · repo iLearn-Lab/NovelClaw · page 8 Memory and RAG Systems · fetched 2026-11-12 -->

# Memory and RAG Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/novelclaw/local_web_portal/app/templates/base.html
- apps/novelclaw/workflow/executor.py

</details>



NovelClaw utilizes a multi-layered memory architecture to solve the "long-context" problem inherent in novel writing. Unlike simple chat interfaces that rely solely on window context, NovelClaw maintains narrative continuity across hundreds of thousands of words through a combination of structured **Claw Banks**, vector-based **Retrieval-Augmented Generation (RAG)**, and automated **Consistency Checking**.

The system ensures that a character introduced in Chapter 1 retains their eye color, personality traits, and past decisions in Chapter 50 without exhausting the LLM's context window.

### Architecture Overview

The memory subsystem is integrated directly into the `CompositiveExecutor` [apps/novelclaw/workflow/executor.py:48-63](), which coordinates four primary components:

1.  **MemorySystem**: Manages structured narrative data (Claw Banks).
2.  **Retriever**: Handles vector-based semantic search across the manuscript and knowledge bases.
3.  **ConsistencyChecker**: Validates new drafts against established canon.
4.  **RealtimeEditor**: Performs surgical text corrections based on memory violations.

### Narrative Memory Flow

The following diagram illustrates how narrative data flows from the generation process into the long-term memory systems and back into the LLM context.

**Figure 1: Narrative Data & Code Entity Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Narrative)"
        A["Draft Prose"] -- "Fact Extraction" --> B["Narrative Facts"]
        B -- "Indexing" --> C["Project Memory"]
        C -- "Context Injection" --> D["Next Chapter Prompt"]
    end

    subgraph "Code Entity Space (Implementation)"
        E["WriterAgent"] -- "generates" --> F["Manuscript File"]
        F -- "processed by" --> G["MemorySystem.update_chapter_memory()"]
        G -- "updates" --> H["CLAW_BANKS (JSON)"]
        G -- "embeds in" --> I["VectorStore (ChromaDB)"]
        I -- "queried by" --> J["Retriever.retrieve()"]
        J -- "injected via" --> K["BaseAgent._build_messages()"]
    end

    E -.-> A
    H -.-> C
    K -.-> D
```
**Sources:** [apps/novelclaw/rag/memory_system.py:1-50](), [apps/novelclaw/agents/base_agent.py:110-145](), [apps/novelclaw/workflow/executor.py:164-179]()

---

### 8.1 MemorySystem and Claw Banks
The `MemorySystem` is the central authority for "Project Memory." It organizes information into 16 specialized **CLAW_BANKS**, such as `entity_state` (characters), `world_state` (settings), and `continuity_facts`. This structured approach allows agents to perform targeted lookups rather than relying on noisy semantic searches for critical facts.

*   **Schema**: Managed via `memory_index.json`.
*   **Key Feature**: Automatic rolling summaries and fact card extraction after each chapter.

For details, see [MemorySystem and Claw Banks](#8.1).

**Sources:** [apps/novelclaw/rag/memory_system.py:25-80]()

### 8.2 RAG Pipeline: Retriever and VectorStore
While Claw Banks handle structured facts, the RAG pipeline manages unstructured "knowledge." The `Retriever` [apps/novelclaw/rag/retriever.py:15-30]() interfaces with a `VectorStore` (backed by ChromaDB) to perform semantic searches across two domains:
1.  **Static Knowledge Base**: Lore, research materials, or genre-specific tropes provided by the user.
2.  **Dynamic Project Memory**: The evolving manuscript itself, chunked and embedded by the `DocumentProcessor`.

For details, see [RAG Pipeline: Retriever, VectorStore, and Document Processor](#8.2).

**Sources:** [apps/novelclaw/rag/retriever.py:10-50](), [apps/novelclaw/workflow/executor.py:42-45]()

### 8.3 Consistency and Realtime Editing
The `ConsistencyChecker` acts as the "Editor-in-Chief." It compares the output of the `WriterAgent` against the `MemorySystem` to detect contradictions (e.g., a dead character reappearing). If a violation is found, the `RealtimeEditor` [apps/novelclaw/rag/realtime_editor.py:15-40]() is invoked to perform surgical, non-destructive edits to the prose to align it with the established canon.

*   **TurningPointTracker**: Monitors the narrative for major shifts (e.g., a betrayal) and updates the memory banks to reflect the new status quo.

For details, see [Consistency Checker, Realtime Editor, and Turning Point Tracker](#8.3).

**Sources:** [apps/novelclaw/workflow/executor.py:51-63](), [apps/novelclaw/rag/consistency_checker.py:10-35]()

---

### System Integration Matrix

The following table describes how memory components are exposed to the UI via the `Web Portal Backend` [apps/novelclaw/local_web_portal/app/main.py]().

| Feature | Code Entity | UI Template | Purpose |
| :--- | :--- | :--- | :--- |
| **Story Premise** | `CLAW_BANKS["story_premise"]` | `console_memory_zone.html` | High-level narrative goals. |
| **Character Profiles**| `CharacterAgent` / `entity_state` | `console_characters.html` | Tracks character evolution. |
| **World Building** | `WorldAgent` / `world_state` | `console_world.html` | Tracks locations and rules. |
| **Continuity Log** | `TurningPointTracker` | `console_status.html` | Log of narrative milestones. |

**Sources:** [apps/novelclaw/local_web_portal/app/templates/base.html:58-65](), [apps/novelclaw/workflow/executor.py:164-175]()

---

