<!-- source: DeepWiki mcp.deepwiki.com · repo leenbj/novel-creator-skill · page 2 Core Orchestration Engine · fetched 2026-11-12 -->

# Core Orchestration Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/command-playbook.md
- scripts/novel_flow_executor.py
- scripts/test_novel_flow_executor.py

</details>



The **Core Orchestration Engine** is the central execution layer of the novel-creator-skill. It is primarily implemented in `novel_flow_executor.py`, which acts as the "brain" coordinating various subsystems—from RAG retrieval and manuscript generation to quality gate enforcement and memory updates. It provides a unified CLI interface that abstracts complex multi-step workflows into high-level commands.

## Overview of Orchestration Logic

The engine is designed to ensure that no chapter is written in isolation. Every execution cycle follows a strict pipeline: **Context Retrieval → Drafting → Multi-Stage Validation → Memory Consolidation**. This prevents the "forgetting" problem common in long-form AI generation and maintains a consistent narrative quality baseline.

### Central Execution Flow
The `novel_flow_executor.py` manages the following critical responsibilities:
*   **State Locking & Idempotency**: Uses `.flow/continue_write.lock` to prevent concurrent writes and `continue_write_cache.json` to skip redundant processing of the same chapter [scripts/novel_flow_executor.py:60-64]().
*   **Pacing Control**: Maps user-defined pacing modes (`fast`, `standard`, `immersive`) to specific word count floors and "Beat Sheet" expansion depths [scripts/novel_flow_executor.py:67-73]().
*   **Auto-Recovery**: If a chapter fails the Quality Gate, the engine attempts "minimal repairs" or misplaced chapter relocation before rolling back to a known good state [scripts/novel_flow_executor.py:6-8]().

### System Architecture Diagram
This diagram illustrates how the `novel_flow_executor.py` bridges the user's natural language intent with the underlying code entities.

**Execution Pipeline & Entity Mapping**
```mermaid
graph TD
    User(["User Command"]) -->|"/继续写 (continue-write)"| Exec["novel_flow_executor.py"]
    
    subgraph "Context Space"
        Exec -->|Call| RAG["plot_rag_retriever.py"]
        Exec -->|Query| Anchors["outline_anchor_manager.py"]
        RAG -->|Read| Index["story_index.json"]
    end

    subgraph "Writing Space"
        Exec -->|Invoke| Writer["novel_chapter_writer.py"]
        Writer -->|Generate| Draft["03_manuscript/*.md"]
    end

    subgraph "Validation Space"
        Exec -->|Check| Gate["chapter_gate_check.py"]
        Gate -->|Fail| Repair["gate_repair_plan.py"]
        Repair -->|Retry| Exec
        Gate -->|Pass| Update["Memory Update Loop"]
    end

    Update -->|Sync| Graph["story_graph_updater.py"]
    Update -->|Archive| KB["02_knowledge_base/"]
```
**Sources:** [scripts/novel_flow_executor.py:25-30](), [references/command-playbook.md:26-32]()

---

## Primary Orchestration Commands

The engine exposes four primary commands that drive the lifecycle of a novel project.

### 1. one-click: Project Initialization
The `/一键开书` command handles the "Cold Start" problem. It transforms a high-level idea into a structured project directory.
*   **Role**: Creates the 5-layer directory structure and populates initial memory files like `novel_plan.md`.
*   **Key Action**: It initializes the first "Stub" chapter in `03_manuscript/` to prepare for the writing loop.
*   **Details**: For more information, see [one-click: Project Initialization](#2.1).

### 2. continue-write: The Chapter Writing Loop
The `/继续写` command is the most frequently used entry point. It automates the transition from a "Stub" (placeholder) to a "Publish-Ready" chapter.
*   **Role**: Orchestrates the "Retrieve → Write → Gate → Update" cycle.
*   **Logic**: It detects if a chapter is a stub [scripts/novel_flow_executor.py:56-58](), invokes the LLM to expand it, and then runs the `chapter_gate_check.py` [scripts/novel_flow_executor.py:120-123]().
*   **Details**: For more information, see [continue-write: The Chapter Writing Loop](#2.2).

### 3. revise-outline & brainstorm
These commands handle mid-story pivots and creative ideation.
*   **revise-outline**: A three-step cascade that recalculates story anchors, marks the knowledge graph for updates, and rebuilds the RAG index [references/command-playbook.md:147-151]().
*   **brainstorm**: An interactive mode for exploring plot branches without immediately committing to the manuscript.
*   **Details**: For more information, see [revise-outline & brainstorm Commands](#2.3).

### 4. Auto-Write Scheduler
The `/一键写书` mode (managed by `auto_novel_writer.py`) provides full autonomy.
*   **Role**: It acts as a loop wrapper around `continue-write`, managing a state machine to write dozens of chapters without human intervention.
*   **Persistence**: Tracks progress in `.flow/auto_write_state.json`.
*   **Details**: For more information, see [Auto-Write Scheduler](#2.4).

---

## Subsystem Coordination

The engine uses a specific set of rules to coordinate between different modules:

| Subsystem | Coordination Mechanism | File/Entity |
| :--- | :--- | :--- |
| **Consistency** | Pre-write constraint injection | `writing_constraints` dict [scripts/novel_flow_executor.py:109-117]() |
| **Quality** | Post-write gate enforcement | `chapter_gate_check.py` [scripts/novel_flow_executor.py:120]() |
| **Recovery** | Snapshots and Rollbacks | `FLOW_SNAPSHOT_DIR` [scripts/novel_flow_executor.py:63]() |
| **Pacing** | Skip-density & Min-char floors | `PACING_MODE_PROFILES` [scripts/novel_flow_executor.py:67-73]() |

### Code-to-Logic Mapping
This diagram shows how specific Python functions in the executor map to the high-level orchestration steps.

**Orchestrator Internal Logic**
```mermaid
graph LR
    subgraph "novel_flow_executor.py"
        Entry["main() / parse_args"] --> Cmd{Command Type}
        
        Cmd -->|one-click| Init["_handle_one_click()"]
        Cmd -->|continue-write| Cont["_handle_continue_write()"]
        
        Cont -->|Step 1| Pacing["_resolve_pacing_mode()"]
        Cont -->|Step 2| Provider["_resolve_draft_provider()"]
        Cont -->|Step 3| RetryLoop["_auto_retry_logic"]
        
        RetryLoop -->|Call| Gate["chapter_gate_check.py"]
        RetryLoop -->|On Fail| Fix["_auto_fix_after_gate_failure()"]
    end
```
**Sources:** [scripts/novel_flow_executor.py:83-84](), [scripts/novel_flow_executor.py:137-145](), [scripts/novel_flow_executor.py:202-207]()

**Sources:**
*   `scripts/novel_flow_executor.py`
*   `references/command-playbook.md`
*   `scripts/test_novel_flow_executor.py`

---

