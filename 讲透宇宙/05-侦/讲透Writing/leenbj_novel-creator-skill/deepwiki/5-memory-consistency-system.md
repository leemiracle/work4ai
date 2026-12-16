<!-- source: DeepWiki mcp.deepwiki.com · repo leenbj/novel-creator-skill · page 5 Memory & Consistency System · fetched 2026-11-12 -->

# Memory & Consistency System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- SKILL.md

</details>



The **Memory & Consistency System** is a five-layer architecture designed to solve the primary challenges of long-form novel generation (up to 3 million words): setting amnesia, character drift, plot holes, and timeline contradictions. Instead of relying on a single large context window, the system uses a tiered approach that combines static state tracking, dynamic retrieval, structured knowledge, and external verification.

## Architecture Overview

The system operates on the principle of **Low Context Strategy** [SKILL.md:137-143](), where the AI is only provided with the minimum necessary information for the current task to prevent "thought pollution" and hallucination. Consistency is maintained through five specialized layers that synchronize after every chapter.

### The Five Layers of Consistency

| Layer | Mechanism | Primary Purpose |
| :--- | :--- | :--- |
| **Layer 1** | **Memory Files** | Tracking atomic state (characters, world, items) in `00_memory/`. |
| **Layer 2** | **RAG Plot Retrieval** | Semantic retrieval of relevant past events via `plot_rag_retriever.py`. |
| **Layer 3** | **Knowledge Graph** | Managing complex relationships and versioned entity states in `story_graph.json`. |
| **Layer 4** | **Outline Anchors** | Enforcing global pacing and preventing premature plot resolution. |
| **Layer 5** | **Cross-Agent Review** | External validation by a second AI agent to catch logical drift. |

**Sources:** [SKILL.md:46-58](), [README.md:31-40](), [README.md:124-216]()

---

## System Flow & Entity Mapping

The following diagram illustrates how the natural language concepts of "Story Memory" map to specific code entities and file structures during the writing loop.

### Consistency Data Flow (Code Space)

```mermaid
graph TD
    subgraph "Writing Phase (Input)"
        A["novel_plan.md"] --> B["ContextExtractor"]
        C["story_index.json"] -- "RAG Query" --> D["plot_rag_retriever.py"]
        E["story_graph.json"] -- "Sub-graph" --> B
        F["outline_anchors.json"] -- "Constraints" --> B
    end

    subgraph "Execution"
        B --> G["novel_flow_executor.py"]
        G --> H["novel_chapter_writer.py"]
    end

    subgraph "Consistency Sync (Post-Write)"
        H --> I["/更新记忆 (update-memory)"]
        I --> J["story_graph_updater.py"]
        I --> K["character_tracker.md"]
        I --> L["timeline.md"]
        H --> M["/更新剧情索引 (update-index)"]
        M --> N["story_index.json"]
    end

    style G stroke-width:4px
```
**Sources:** [SKILL.md:65-66](), [README.md:128-133](), [SKILL.md:203-211]()

---

## 5.1 Memory Files & State Management
The first layer consists of human-readable Markdown files in the `00_memory/` directory. These files serve as the "Source of Truth" for the current state of the world. After every chapter, the system executes `/更新记忆` to sync the latest events into these trackers. Key files include `character_tracker.md`, `timeline.md`, and `world_state.md`.

For details, see [Memory Files & State Management](#5.1).

**Sources:** [SKILL.md:88](), [SKILL.md:139-140]()

## 5.2 RAG Plot Retrieval System
The **Retrieval-Augmented Generation (RAG)** layer uses `plot_rag_retriever.py` to provide the writer with specific details from previous chapters that are relevant to the current scene. It uses a two-stage "Coarse-Filter + Fine-Rank" algorithm (BM25 + Semantic Re-ranking) to pull snippets without overwhelming the context window.

For details, see [RAG Plot Retrieval System](#5.2).

**Sources:** [README.md:134-152](), [SKILL.md:32]()

## 5.3 Story Knowledge Graph
While memory files are flat, the **Knowledge Graph** (`story_graph.json`) stores entities as nodes and their interactions as edges (e.g., `Character A` --[ally]--> `Character B`). Managed by `story_graph_builder.py` and `story_graph_updater.py`, this layer allows for "cascade updates"—if a city is destroyed in the plot, the graph automatically flags all characters currently located in that city.

For details, see [Story Knowledge Graph](#5.3).

**Sources:** [SKILL.md:160-163](), [README.md:154-177]()

## 5.4 Outline Anchor Manager
The `outline_anchor_manager.py` prevents the AI's natural tendency to resolve conflicts too quickly (the "Anti-Resolution" problem). It tracks the `current_chapter` against the `total_chapters` and injects hard constraints like `forbidden_reveals` and `allowed_plot_range` to ensure the story stays on track with the global plan.

For details, see [Outline Anchor Manager](#5.4).

**Sources:** [SKILL.md:165-168](), [README.md:178-196]()

## 5.5 Long-Term Context Manager
The `long_term_context_manager.py` acts as the orchestrator for the context window. It dynamically adjusts what information is sent to the LLM based on the current "Writing Stage" (e.g., Opening vs. Climax). It handles periodic context refreshes and manages the "Milestone Chapters" that are always kept in memory to maintain the core narrative arc.

For details, see [Long-Term Context Manager](#5.5).

**Sources:** [README.md:105-110](), [SKILL.md:142]()

---

## Consistency Verification Logic

The system enforces consistency through a "Gate" mechanism. If a chapter fails the consistency check, the writer is barred from proceeding to the next chapter until the logic is repaired.

### Consistency Gate Flow (Code Entities)

```mermaid
graph LR
    subgraph "Validation"
        A["chapter_gate_check.py"] --> B{"gate_result.json"}
    end

    subgraph "Verification Tools"
        B -- "Logic Fail" --> C["consistency_reviewer.py"]
        B -- "Pacing Fail" --> D["anti_resolution_guard.py"]
        B -- "Drift Fail" --> E["cross_agent_reviewer.py"]
    end

    subgraph "Resolution"
        C & D & E --> F["/修复本章 (fix-chapter)"]
        F --> G["gate_repair_plan.py"]
    end
```
**Sources:** [SKILL.md:12](), [SKILL.md:18](), [README.md:67-70](), [README.md:197-216]()

---

