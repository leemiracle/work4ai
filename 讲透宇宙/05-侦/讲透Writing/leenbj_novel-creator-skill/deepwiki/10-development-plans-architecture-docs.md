<!-- source: DeepWiki mcp.deepwiki.com · repo leenbj/novel-creator-skill · page 10 Development Plans & Architecture Docs · fetched 2026-11-12 -->

# Development Plans & Architecture Docs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/plans/2026-03-08-300w-architecture-design.md
- docs/plans/2026-03-08-300w-implementation-plan.md
- plans/task_plan.md
- scripts/style_fingerprint.py

</details>



This page provides a high-level overview of the internal design documents, implementation roadmaps, and architectural evolution of the `novel-creator-skill` system. It serves as the entry point for understanding how the system scales from a simple CLI tool to a robust engine capable of managing 3-million-word long-form fiction.

The development of this system is guided by a "Consistency First" philosophy, ensuring that as the word count grows, character logic, world-building rules, and narrative style remain stable through automated loops.

## Architecture & Implementation Plans
The system architecture has evolved through several major iterations, culminating in the **v10.0 "Full Integration"** design. This design focuses on bridging the gap between isolated scripts and the core writing loop.

### Core Design Principles
*   **Maximum Automation**: Advanced features like knowledge graph updates and style fingerprinting are enabled by default to minimize human overhead [docs/plans/2026-03-08-300w-architecture-design.md:9-9]().
*   **Closed-Loop Consistency**: Every data entity (character status, plot anchors) must be both "read" before writing and "updated" after a chapter is finalized [docs/plans/2026-03-08-300w-architecture-design.md:11-11]().
*   **Phase-Based Evolution**: Development is divided into Phase A (Core Data Loops), Phase B (Writing Quality Pipeline), and Phase C (Standardization & Testing) [docs/plans/2026-03-08-300w-architecture-design.md:149-152]().

### Integration Pipeline
The `continue-write` command executes a 16-step pipeline that integrates RAG, knowledge graphs, outline anchors, and anti-resolution guards into a single workflow [docs/plans/2026-03-08-300w-architecture-design.md:17-44]().

**Sources:**
* [docs/plans/2026-03-08-300w-architecture-design.md:1-152]()
* [plans/task_plan.md:1-67]()

For details, see [Architecture & Implementation Plans](#10.1).

## Million-Word Roadmap & Scaling Strategy
Scaling to a million words (and beyond to 3M) requires more than just long-context windows; it requires a structured "Memory Hierarchy."

### The Five-Layer Consistency Framework
The system manages long-term coherence through five distinct layers:
1.  **Memory Files**: High-level state tracking in `00_memory/`.
2.  **RAG Retrieval**: Semantic search for specific plot details.
3.  **Knowledge Graph**: Explicit relationship and status tracking (e.g., character locations).
4.  **Outline Anchors**: Hard constraints on plot progression to prevent premature resolution.
5.  **Cross-Agent Review**: Periodic batch auditing of the narrative by independent AI personas.

### Scaling Strategy
The roadmap defines specific volume structures and "Context Refresh" intervals to ensure that the LLM's active window is always populated with the most relevant, non-polluted information.

**Sources:**
* [docs/plans/2026-03-08-300w-implementation-plan.md:1-11]()
* [plans/task_plan.md:3-8]()

For details, see [Million-Word Roadmap & Scaling Strategy](#10.2).

## Technical Evolution Diagram
The following diagram illustrates how the "Natural Language Space" (the story being written) is mapped to the "Code Entity Space" (the scripts and data structures) during a standard execution cycle.

**Writing Cycle Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Story Concepts)"
        A["Plot History"]
        B["Character Status"]
        C["Narrative Style"]
        D["Chapter Prose"]
    end

    subgraph "Code Entity Space (System Implementation)"
        E["plot_rag_retriever.py"]
        F["story_graph.json"]
        G["style_fingerprint.py"]
        H["novel_chapter_writer.py"]
        I["chapter_gate_check.py"]
    end

    A -- "Indexed by" --> E
    B -- "Stored in" --> F
    C -- "Analyzed by" --> G
    E -- "Context Injection" --> H
    F -- "Context Injection" --> H
    G -- "Prompt Tuning" --> H
    H -- "Generates" --> D
    D -- "Validated by" --> I
    I -- "Updates" --> F
```
**Sources:**
* [docs/plans/2026-03-08-300w-architecture-design.md:17-44]()
* [scripts/style_fingerprint.py:1-8]()

## System Integration Bridge
This diagram shows how the core orchestrator (`novel_flow_executor.py`) bridges various specialized modules to maintain system integrity.

**Orchestrator Integration Bridge**
```mermaid
graph LR
    subgraph "Execution Controller"
        Main["novel_flow_executor.py"]
    end

    subgraph "Quality & Style Entities"
        Humanizer["text_humanizer.py"]
        Fingerprint["style_fingerprint.py"]
        Gate["chapter_gate_check.py"]
    end

    subgraph "Consistency Entities"
        Graph["story_graph_builder.py"]
        Anchor["outline_anchor_manager.py"]
        RAG["plot_rag_retriever.py"]
    end

    Main -- "invoke / check" --> Anchor
    Main -- "query context" --> RAG
    Main -- "generate-context" --> Graph
    Main -- "humanize / detect" --> Humanizer
    Main -- "validate" --> Gate
    Main -- "extract / update" --> Fingerprint
```
**Sources:**
* [docs/plans/2026-03-08-300w-implementation-plan.md:13-134]()
* [plans/task_plan.md:9-14]()

## Current Status & Roadmap Milestones
The system recently achieved a "100/100" score on the skill-creator audit, marking the completion of the core integration phase [plans/task_plan.md:66-67]().

| Milestone | Status | Key Deliverables |
| :--- | :--- | :--- |
| **Phase A: Data Loops** | Completed | `story_graph` context injection, `outline_anchor` advancement [plans/task_plan.md:17-22]() |
| **Phase B: Quality Pipe** | Completed | Beat Sheet workflow, `text_humanizer` integration [plans/task_plan.md:23-27]() |
| **Phase C: Standardization** | Completed | Integration tests, `revise-outline` command [plans/task_plan.md:28-32]() |
| **v11.0: 3M Word Scaling** | Planning | Multi-volume logic, distributed RAG indexing |

**Sources:**
* [plans/task_plan.md:33-67]()
* [docs/plans/2026-03-08-300w-architecture-design.md:147-152]()

---

