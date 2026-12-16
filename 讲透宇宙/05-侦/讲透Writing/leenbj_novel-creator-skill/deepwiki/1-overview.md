<!-- source: DeepWiki mcp.deepwiki.com · repo leenbj/novel-creator-skill · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- SKILL.md
- novel-creator.json

</details>



The **Novel Claude AI** system is a full-lifecycle creation engine designed to take a web novel from a "fuzzy idea" to a 3-million-word finished manuscript [SKILL.md:2-3](). It solves the primary challenges of long-form AI writing: plot drift, character inconsistency, "AI-flavored" prose, and the tendency of LLMs to resolve conflicts too quickly [README.md:118-123]().

The system operates as a "skill" or "plugin" for advanced AI coding tools (Claude Code, Codex, etc.), providing a structured CLI-driven workflow that enforces professional editorial standards through automated "Iron Laws" [SKILL.md:8-22]().

## System Architecture

The architecture is built on a **Five-Layer Consistency Framework** to ensure that the story remains coherent over millions of words [SKILL.md:46-58]().

| Layer | Mechanism | Code Entity / Tool |
| :--- | :--- | :--- |
| **Layer 1** | **Chapter Gate** | `scripts/chapter_gate_check.py` [novel-creator.json:76]() |
| **Layer 2** | **RAG Retrieval** | `scripts/plot_rag_retriever.py` [novel-creator.json:60]() |
| **Layer 3** | **Knowledge Graph** | `00_memory/story_graph.json` [novel-creator.json:65]() |
| **Layer 4** | **Outline Anchors** | `references/outline-anchor-quota-spec.md` [SKILL.md:168]() |
| **Layer 5** | **Cross-Agent Review** | `references/cross-agent-review-protocol.md` [SKILL.md:188]() |

### Natural Language to Code Entity Mapping

The following diagram bridges user-facing commands and concepts to the underlying Python execution engine and file system.

**Core Orchestration Flow**
```mermaid
graph TD
    User["User Command"] -- "/一键开书 (one-click)" --> Executor["novel_flow_executor.py"]
    User -- "/继续写 (continue-write)" --> Executor
    User -- "/修复本章 (fix-chapter)" --> Executor

    subgraph "Logic Engine"
        Executor --> BSG["beat_sheet_generator.py"]
        BSG --> NCW["novel_chapter_writer.py"]
        NCW --> TH["text_humanizer.py"]
    end

    subgraph "Validation & Memory"
        TH --> CGC["chapter_gate_check.py"]
        CGC --> PRR["plot_rag_retriever.py"]
        CGC --> SGU["story_graph_updater.py"]
    end

    subgraph "File System"
        CGC -- "Write Artifacts" --> GA["04_editing/gate_artifacts/"]
        SGU -- "Update Graph" --> SGJ["00_memory/story_graph.json"]
    end
```
Sources: [novel-creator.json:83-98](), [SKILL.md:60-67](), [README.md:95-103]()

## Key Subsystems

### 1. The Writing Pipeline
Unlike simple "prompt-and-write" systems, this skill uses a **Multi-Step Pipeline**:
1.  **Beat Sheet Generation**: Decomposes a chapter into micro-moments [README.md:100]().
2.  **Beat Expansion**: Fleshes out each beat into full prose [SKILL.md:172]().
3.  **Chapter Synthesis**: Combines beats into a cohesive manuscript file in `03_manuscript/` [novel-creator.json:79-80]().

### 2. The Quality Gate
Every chapter must pass a mandatory 5-step loop before the next chapter can begin [SKILL.md:84-95]():
*   **Memory Sync**: Updates `00_memory/novel_state.md`.
*   **Consistency Check**: Validates against the Knowledge Graph.
*   **Style Calibration**: Ensures the prose matches the established "fingerprint".
*   **Copyedit (Humanizer)**: Removes 24 categories of "AI-flavor" [SKILL.md:92]().
*   **Gate Script**: A final programmatic check via `chapter_gate_check.py` [novel-creator.json:76]().

### 3. Anti-Resolution & Pacing
To prevent the AI from rushing to the ending, the system implements "Reverse Braking" (Anti-Resolution) [README.md:73-81](). It tracks an **Event Matrix** with cooling periods (e.g., a "Conflict Thrill" event triggers a 2-chapter cooldown) to ensure varied pacing [README.md:85-93]().

**Memory Layer Interaction**
```mermaid
graph LR
    subgraph "Natural Language Space"
        P["Plot Ideas"]
        C["Character Traits"]
        W["World Rules"]
    end

    subgraph "Code Entity Space"
        P --> RAG["plot_rag_retriever.py"]
        C --> SGB["story_graph_builder.py"]
        W --> SGB
        
        RAG --> SIJ["00_memory/retrieval/story_index.json"]
        SGB --> SGJ["00_memory/story_graph.json"]
        
        SIJ -.-> NCW["novel_chapter_writer.py"]
        SGJ -.-> NCW
    end
```
Sources: [novel-creator.json:53-68](), [README.md:134-177]()

## Child Pages

For detailed technical specifications, refer to the following sub-pages:

*   **[Getting Started & Installation](#1.1)**: How to set up the environment and run the beginner three-command workflow (`/一键开书`, `/继续写`, `/修复本章`) [SKILL.md:60-67]().
*   **[Project Directory Structure & File Conventions](#1.2)**: Details on the `00_memory`, `02_knowledge_base`, `03_manuscript`, and `.flow` directories [README.md:21]().

---
Sources: [SKILL.md:1-224](), [README.md:1-386](), [novel-creator.json:1-104]()

---

