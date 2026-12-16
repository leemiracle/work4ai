# Page: Overview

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

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CLAUDE.md
- docs/plans/2026-03-01-v8-auto-write-design.md
- references/multi-tool-install.md
- references/user-guide.md
- scripts/auto_novel_writer.py
- scripts/install-portable-skill.sh
- scripts/performance.py

</details>



This page provides a technical guide for installing the **Novel Creator Skill v8.0** across various AI-assisted development environments. It covers environment setup, multi-LLM provider configuration, and the execution of the core three-command workflow used to initialize and advance a novel project.

## Installation Overview

The skill is designed as a portable set of Markdown definitions and Python execution scripts. It supports five major AI toolchains: **Claude Code**, **Codex**, **OpenCode**, **Gemini CLI**, and **Antigravity**. The installation process standardizes the skill entry points and deploys the necessary backend scripts.

### Supported AI Tools & Commands

| Tool | Installation Command | Default Destination |
| :--- | :--- | :--- |
| **Claude Code** | `bash scripts/install-portable-skill.sh --tool claude-code --force` | `~/.claude/skills/novel-claude-ai` |
| **Codex** | `bash scripts/install-portable-skill.sh --tool codex --force` | `~/.codex/skills/novel-claude-ai` |
| **OpenCode** | `bash scripts/install-portable-skill.sh --tool opencode --force` | `~/.opencode/skills/novel-claude-ai` |
| **Gemini CLI** | `bash scripts/install-portable-skill.sh --tool gemini-cli --force` | `~/.gemini/skills/novel-claude-ai` |
| **Antigravity** | `bash scripts/install-portable-skill.sh --tool antigravity --force` | `~/.antigravity/skills/novel-claude-ai` |

Sources: [references/user-guide.md:38-47](), [references/multi-tool-install.md:12-40](), [scripts/install-portable-skill.sh:55-67]()

### Installation Logic and Data Flow

The `install-portable-skill.sh` script manages the deployment of core assets. For **Claude Code**, it performs an additional step by installing specialized Agent definitions to the `~/.claude/agents/` directory to support the multi-agent editorial team.

**Skill Installation Data Flow**

```mermaid
graph TD
    subgraph "Source Repository"
        A["SKILL.md / novel-creator.md"]
        B["scripts/*.py"]
        C["templates/"]
        D[".claude/agents/*.md"]
    end

    subgraph "Install Script (install-portable-skill.sh)"
        E["copy_core()"]
        F["write_entry()"]
        G["write_manifest()"]
        H["install_claude_agents()"]
    end

    subgraph "Target Skill Directory"
        I["TOOL_COMPAT.json"]
        J["ENTRYPOINT / CLAUDE.md"]
        K["Deployed Scripts & Templates"]
    end

    A & B & C --> E
    D --> H
    E --> K
    F --> J
    G --> I
    H --> L["~/.claude/agents/"]
```

Sources: [scripts/install-portable-skill.sh:110-150](), [scripts/install-portable-skill.sh:202-233](), [CLAUDE.md:72-109]()

## Multi-LLM Configuration

The system utilizes a unified AI Provider layer implemented in `novel_chapter_writer.py`. Users can configure specific providers by creating a `.novel_writer_config.yaml` file in the novel project root.

### Provider Setup

To configure a provider, copy the template and set the required environment variables:
`cp scripts/novel_writer_config.template.yaml <project-root>/.novel_writer_config.yaml`

| Provider | `ai_provider` value | Environment Variable |
| :--- | :--- | :--- |
| **OpenAI** | `openai` | `OPENAI_API_KEY` |
| **Anthropic** | `anthropic` | `ANTHROPIC_API_KEY` |
| **Kimi (Moonshot)** | `kimi` | `MOONSHOT_API_KEY` |
| **GLM (Zhipu)** | `glm` | `GLM_API_KEY` |
| **MiniMax** | `minimax` | `MINIMAX_API_KEY` |
| **Local (Ollama)** | `local` | N/A (uses `local_api_url`) |

Sources: [references/user-guide.md:70-131](), [docs/plans/2026-03-01-v8-auto-write-design.md:147-166]()

## The Beginner Three-Command Workflow

The skill provides a simplified entry point for users through three high-level commands that orchestrate the complex underlying Python scripts.

### 1. Project Initialization (`/一键开书`)
This command initializes the directory structure and seeds the project with a story idea.
*   **Action**: Calls `novel_flow_executor.py one-click`.
*   **Output**: Creates `00_memory/`, `02_knowledge_base/`, `03_manuscript/`, and `.flow/`.

### 2. The Writing Loop (`/继续写`)
The core command for generating content. It executes a full pipeline: RAG retrieval → Content Generation → Quality Gate Check → Memory Update.
*   **Action**: Calls `novel_flow_executor.py continue-write`.
*   **Parameters**: Accepts a query (plot direction) and optional flags like `--auto-research` to trigger `research_agent.py` if knowledge gaps are detected.

### 3. Error Recovery (`/修复本章`)
If a chapter fails the quality gate, this command uses the generated `repair_plan.md` to fix the text.
*   **Action**: Calls `gate_repair_plan.py` followed by a targeted rewrite.

Sources: [references/user-guide.md:17-32](), [references/user-guide.md:154-212](), [CLAUDE.md:22-36]()

## System Architecture: Natural Language to Code Entity Mapping

The following diagram maps the high-level user commands to the specific Python classes and functions that handle the logic.

**Command-to-Entity Mapping**

```mermaid
graph LR
    subgraph "Natural Language Commands"
        CMD1["/一键开书 (one-click)"]
        CMD2["/继续写 (continue-write)"]
        CMD3["/一键写书 (auto-run)"]
    end

    subgraph "Code Entity Space"
        E1["novel_flow_executor.py"]
        E2["novel_chapter_writer.py"]
        E3["chapter_gate_check.py"]
        E4["plot_rag_retriever.py"]
        E5["auto_novel_writer.py"]
        E6["research_agent.py"]
    end

    CMD1 --> E1
    CMD2 --> E1
    E1 --> E4["plot_rag_retriever.py"]
    E1 --> E2["novel_chapter_writer.py"]
    E1 --> E3["chapter_gate_check.py"]
    CMD3 --> E5
    E5 --> E6
    E5 --> E1
```

Sources: [CLAUDE.md:72-101](), [scripts/novel_flow_executor.py:1-20](), [scripts/auto_novel_writer.py:1-10]()

## Performance and Optimization

For large-scale novels (1M+ words), the system implements optimization strategies in `performance.py`.

*   **Tokenizer**: Uses an n-gram cache and pre-compiled regex (`_CHARS_RE`, `_ENGLISH_RE`) to achieve a 4x speedup in processing large texts. [scripts/performance.py:17-93]()
*   **Parallel Processing**: The `ParallelProcessor` class utilizes `ProcessPoolExecutor` for CPU-intensive tasks like building the RAG index. [scripts/performance.py:141-175]()
*   **Batching**: `batch_process` ensures memory-friendly operations when updating the knowledge base or retrieving large contexts. [scripts/performance.py:207-232]()

Sources: [scripts/performance.py:1-15](), [scripts/performance.py:26-57](), [docs/plans/2026-03-01-v8-auto-write-design.md:91-131]()

---

# Page: Project Directory Structure & File Conventions

# Project Directory Structure & File Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 00_memory/novel_plan.md
- 00_memory/novel_state.md
- novel-creator.md
- references/gate-artifacts-spec.md
- scripts/gate_repair_plan.py

</details>



This page defines the canonical directory layout and file naming conventions for the `novel-creator-skill` system. Adherence to this structure is mandatory for the orchestration engine, RAG retriever, and quality gate system to function correctly. The system uses a tiered storage approach to separate long-term memory, research data, active manuscripts, and editorial artifacts.

## Canonical Directory Layout

The project structure is designed to support long-form narrative generation (up to 3 million words) by isolating different types of context and state information.

| Directory | Purpose | Key Contents |
|:---|:---|:---|
| `00_memory/` | **Core State & Memory** | Long-term tracking of plot, characters, and world state. |
| `02_knowledge_base/` | **Research & RAG** | External knowledge, setting details, and RAG indices. |
| `03_manuscript/` | **Draft Storage** | The "Source of Truth" for all completed chapter text. |
| `04_editing/` | **Editorial Artifacts** | Gate check results, style calibrations, and repair plans. |
| `.flow/` | **Execution State** | Internal JSON states for the auto-writer and orchestrator. |
| `scripts/` | **Tooling** | Python scripts for gate checks, RAG, and style analysis. |

### Data Flow & System Interaction

The following diagram illustrates how the core system components interact with the directory structure during a typical writing cycle.

**System-Directory Interaction Map**
```mermaid
graph TD
    subgraph "Code Entity Space"
        Executor["novel_flow_executor.py"]
        Gate["chapter_gate_check.py"]
        Retriever["plot_rag_retriever.py"]
        Repair["gate_repair_plan.py"]
    end

    subgraph "Natural Language Space (Files)"
        Mem["00_memory/ (State/Plan)"]
        KB["02_knowledge_base/ (RAG Index)"]
        MS["03_manuscript/ (MD Chapters)"]
        Edit["04_editing/gate_artifacts/"]
    end

    Executor -->|Reads| Mem
    Executor -->|Writes| MS
    Retriever -->|Indexes| MS
    Retriever -->|Queries| KB
    Gate -->|Validates| MS
    Gate -->|Generates| Edit
    Repair -->|Reads| Edit
    Repair -->|Writes| Edit
```
**Sources:** [SKILL.md:1-50](), [references/gate-artifacts-spec.md:1-31](), [scripts/gate_repair_plan.py:101-188]()

---

## Directory Details

### 00_memory/ (Long-Term Memory)
This directory contains the "Global Context" of the novel. It is the primary source for maintaining consistency over hundreds of chapters.

*   **`novel_plan.md`**: The master blueprint. Contains the core concept, 3-million-word volume breakdown, and "Red Lines" (absolute rules) that the AI must never violate [00_memory/novel_plan.md:1-35]().
*   **`novel_state.md`**: The immediate context. Tracks the current chapter, active plot lines, character locations, and the "Next Chapter Task" [00_memory/novel_state.md:1-30]().
*   **`character_tracker.md`**: Detailed logs of character arcs, physical descriptions, and current status.
*   **`timeline.md`**: Chronological log of all events to prevent temporal paradoxes.

### 02_knowledge_base/ (Knowledge & RAG)
Used by the `plot_rag_retriever.py` to store searchable indices.
*   **Strict Rule**: This directory must **not** contain chapter manuscript files (e.g., `第xx章.md`). Such files must reside in `03_manuscript/` to avoid RAG pollution [references/gate-artifacts-spec.md:30-30]().
*   **Contents**: `story_index.json`, world-building docs, and research notes generated by `research_agent.py`.

### 03_manuscript/ (The Manuscript)
The canonical home for all finished chapters.
*   **Convention**: Files must be in Markdown (`.md`) format [references/gate-artifacts-spec.md:29-29]().
*   **Naming**: Usually follows `第N章_标题.md` or similar slugified formats.

### 04_editing/ (The Quality Gate)
Every chapter must pass through a "Gate" before it is considered final. Artifacts are stored in `04_editing/gate_artifacts/<chapter_id>/` [references/gate-artifacts-spec.md:3-4]().

**Required Artifacts per Chapter:**
1.  `memory_update.md`: Changes to be synced back to `00_memory/`.
2.  `consistency_report.md`: Logic and continuity check results.
3.  `style_calibration.md`: Analysis of prose style against the global style library.
4.  `copyedit_report.md`: Grammatical and de-AI polishing notes.
5.  `publish_ready.md`: The final, polished version of the chapter.
6.  `gate_result.json`: Machine-readable pass/fail status [references/gate-artifacts-spec.md:6-12]().

---

## File Naming & Enforcement Conventions

The system enforces strict naming and location rules via `chapter_gate_check.py` and `gate_repair_plan.py`.

### Enforcement Logic
If a file is misplaced or misnamed, the `gate_repair_plan.py` script maps these failures to specific corrective actions.

| Failure Type | Enforcement Logic (Code Entity) | Required Correction |
|:---|:---|:---|
| **Storage Policy** | `chapter_storage_policy` | Move file to `03_manuscript/` [scripts/gate_repair_plan.py:26-30]() |
| **KB Pollution** | `knowledge_base_contains_chapter_files` | Remove `.md` chapters from `02_knowledge_base/` [scripts/gate_repair_plan.py:32-36]() |
| **Missing Artifact** | `memory_update` / `consistency_report` | Re-run specific command (e.g., `/更新记忆`) [scripts/gate_repair_plan.py:38-48]() |
| **Keyword Check** | `publish_ready_keyword` | Ensure `publish_ready.md` contains "PASS" or "可发布" [scripts/gate_repair_plan.py:69-73]() |

### Slugification & Chapter IDs
The system uses `slugify` from `common.py` to normalize chapter filenames into `chapter_id` strings used for directory naming in `04_editing/gate_artifacts/` [scripts/gate_repair_plan.py:105-107]().

**Entity Mapping Diagram**
```mermaid
graph LR
    subgraph "File System"
        FN["Filename: 第1章_觉醒.md"]
        ID["chapter_id: 第1章_觉醒"]
    end

    subgraph "Logic (common.py / gate_repair_plan.py)"
        Slug["slugify()"]
        Resolve["resolve_chapter()"]
    end

    FN --> Resolve
    Resolve --> Slug
    Slug --> ID
    ID -->|"Path Construction"| Path["04_editing/gate_artifacts/{chapter_id}/"]
```
**Sources:** [scripts/gate_repair_plan.py:13-20](), [scripts/gate_repair_plan.py:103-107](), [references/gate-artifacts-spec.md:25-31]()

---

## Execution State (`.flow/`)
Internal state management for autonomous modes.
*   **`auto_write_state.json`**: Tracks the progress of the `/一键写书` (auto-write) command, including current volume, chapter count, and last successful breakpoint.
*   **`flow_metrics.json`**: Stores performance data like average runtime and gate pass rates for the `benchmark_novel_flow.py` tool.

**Sources:** [SKILL.md:50-100](), [scripts/gate_repair_plan.py:129-146]()

---

# Page: Core Orchestration Engine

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

# Page: one-click: Project Initialization

# one-click: Project Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/novel_flow_executor.py
- scripts/test_novel_flow_executor.py
- templates/character_tracker.template.md
- templates/foreshadowing_tracker.template.md
- templates/idea_seed.template.md
- templates/million_word_blueprint.template.md
- templates/novel_plan.template.md
- templates/novel_state.template.md
- templates/style_anchor.template.md
- templates/timeline.template.md
- templates/world_state.template.md

</details>



The `one-click` command (aliased as `/一键开书`) is the entry point for any new literary project within the `novel-creator-skill` ecosystem. Its primary responsibility is to transform a high-level idea into a structured, machine-readable, and AI-augmented project environment. It establishes the foundational directory hierarchy, populates essential memory templates, initializes tracking metadata, and prepares the initial RAG (Retrieval-Augmented Generation) index.

## Command Implementation

The command is orchestrated by the `novel_flow_executor.py` script. When invoked with the `one-click` argument, it triggers a sequence of initialization steps designed to minimize manual setup for the author.

### Core Execution Flow

1.  **Directory Creation**: Generates the standard four-layer directory structure (`00_memory`, `02_knowledge_base`, `03_manuscript`, `04_editing`) and the hidden `.flow` state directory [scripts/novel_flow_executor.py:60]().
2.  **Template Population**: Copies and hydrates Markdown templates from the `templates/` directory using provided metadata like `--title`, `--genre`, and `--idea` [scripts/novel_flow_executor.py:34]().
3.  **Graph & Anchor Initialization**: Creates the initial `story_graph.json` and `outline_anchors.json` to begin plot tracking.
4.  **First Chapter Stubbing**: Creates "Chapter 1" as a stub file in `03_manuscript` to signal the starting point for the writing loop [scripts/test_novel_flow_executor.py:49]().

### Technical Entity Mapping

The following diagram illustrates how the natural language inputs from the user are mapped to specific code entities and filesystem structures during the `one-click` process.

**Diagram 1: Initialization Data Flow**

```mermaid
graph TD
    subgraph "User Input (Natural Language Space)"
        Input_Title["--title 'Mist Port'"]
        Input_Genre["--genre 'Mystery'"]
        Input_Idea["--idea 'Detective finds a list'"]
    end

    subgraph "novel_flow_executor.py (Code Entity Space)"
        CMD_OneClick["one-click command"]
        Func_EnsureDir["ensure_dir()"]
        Func_WriteText["write_text()"]
        Var_TemplateDir["TEMPLATE_DIR"]
    end

    subgraph "Project Filesystem (Storage Space)"
        Dir_Memory["00_memory/"]
        File_Plan["novel_plan.md"]
        File_State["novel_state.md"]
        Dir_MS["03_manuscript/"]
        File_C1["第1章-开篇待写.md"]
    end

    Input_Title --> CMD_OneClick
    Input_Genre --> CMD_OneClick
    Input_Idea --> CMD_OneClick

    CMD_OneClick --> Func_EnsureDir
    Func_EnsureDir --> Dir_Memory
    Func_EnsureDir --> Dir_MS

    Var_TemplateDir --> Func_WriteText
    Func_WriteText --> File_Plan
    Func_WriteText --> File_State
    Func_WriteText --> File_C1
```

**Sources:** [scripts/novel_flow_executor.py:10-65](), [scripts/test_novel_flow_executor.py:35-50](), [templates/novel_plan.template.md:1-10]()

---

## Directory & Template Hydration

The system uses a set of `.template.md` files to seed the project's "Long-Term Memory." During initialization, the executor replaces placeholders (e.g., `{TITLE}`, `{GENRE}`) with the user's input.

### Key Templates Initialized

| Template File | Target Path | Purpose |
| :--- | :--- | :--- |
| `novel_plan.template.md` | `00_memory/novel_plan.md` | Core plot constraints and world rules [templates/novel_plan.template.md:1-10](). |
| `novel_state.template.md` | `00_memory/novel_state.md` | Real-time progress tracking and "Next Chapter" planning [templates/novel_state.template.md:1-10](). |
| `character_tracker.template.md` | `00_memory/character_tracker.md` | Dynamic state tracking for protagonists and NPCs [templates/character_tracker.template.md:1-10](). |
| `style_anchor.template.md` | `00_memory/style_anchor.md` | Linguistic DNA and "De-AI" anti-patterns [templates/style_anchor.template.md:1-10](). |
| `timeline.template.md` | `00_memory/timeline.md` | Chronological log of in-story events [templates/timeline.template.md:1-10](). |

**Sources:** [scripts/novel_flow_executor.py:34](), [templates/novel_plan.template.md:1-35](), [templates/style_anchor.template.md:1-119]()

---

## System State Initialization

Beyond Markdown files, `one-click` initializes JSON-based tracking systems that the `Core Orchestration Engine` uses for logic validation.

### Story Graph & Outline Anchors

The initialization process seeds two critical files in `00_memory/`:
1.  **`story_graph.json`**: An empty graph structure that will eventually store nodes (characters, locations) and edges (relationships, events).
2.  **`outline_anchors.json`**: Derived from the `novel_plan.md` [templates/novel_plan.template.md:13-20](), this file sets the "anchors" that the `Outline Anchor Manager` uses to prevent the AI from resolving plot points too early.

### RAG Index Seeding

The system prepares the `00_memory/retrieval/` directory. While no chapters exist yet, the directory structure for `chapter_meta` and the `story_index.json` are established to ensure that the first call to `/继续写` (continue-write) has a valid target for its indexing pass [scripts/test_novel_flow_executor.py:74-79]().

**Diagram 2: Internal System Initialization**

```mermaid
graph LR
    subgraph "Initialization Logic"
        Init_Exec["novel_flow_executor.py"]
    end

    subgraph "Persistence Layer"
        JSON_Graph["story_graph.json"]
        JSON_Anchors["outline_anchors.json"]
        JSON_Index["story_index.json"]
    end

    subgraph "Logic Modules"
        Mod_Graph["story_graph_builder.py"]
        Mod_Anchor["outline_anchor_manager.py"]
        Mod_RAG["plot_rag_retriever.py"]
    end

    Init_Exec -- "calls" --> Mod_Graph
    Init_Exec -- "calls" --> Mod_Anchor
    Init_Exec -- "prepares" --> Mod_RAG

    Mod_Graph -- "writes" --> JSON_Graph
    Mod_Anchor -- "writes" --> JSON_Anchors
    Mod_RAG -- "initializes" --> JSON_Index
```

**Sources:** [scripts/novel_flow_executor.py:25-30](), [scripts/test_novel_flow_executor.py:74-79](), [templates/novel_plan.template.md:13-20]()

---

## Verification and Idempotency

The initialization is tested via `test_one_click_init` in the integration suite. It ensures that:
1.  All directories are present [scripts/test_novel_flow_executor.py:48]().
2.  The first chapter file is created with the `<!-- NOVEL_FLOW_STUB -->` marker [scripts/novel_flow_executor.py:56]().
3.  Subsequent calls to `one-click` in the same directory do not overwrite existing progress (idempotency check).

**Sources:** [scripts/test_novel_flow_executor.py:35-50](), [scripts/novel_flow_executor.py:56-65]()

---

# Page: continue-write: The Chapter Writing Loop

# 2.2 continue-write: The Chapter Writing Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/command-playbook.md
- scripts/novel_chapter_writer.py
- scripts/novel_flow_executor.py
- scripts/test_novel_flow_executor.py

</details>



The `/继续写` (`continue-write`) command is the central orchestration loop for chapter creation. It automates the transition from a "stub" (placeholder) chapter to a finished, gate-verified manuscript. It manages the flow between plot retrieval, beat sheet generation, AI writing, quality evaluation, and automated repair.

## 1. Execution Flow Overview

The command follows a strictly ordered pipeline to ensure that every chapter adheres to the project's established constraints and quality bars.

### High-Level Logic
1.  **State Detection**: Identifies the current target chapter (either passed via `--chapter-file` or the first available stub in `03_manuscript/`).
2.  **Constraint Injection**: Retrieves context from the RAG system, Story Graph, and Outline Anchors.
3.  **Drafting**: If the chapter is a stub, it invokes the `NovelChapterWriter` or uses a template-based expansion.
4.  **Quality Gate**: Runs the `ChapterGateCheck` to validate word count, consistency, and pacing.
5.  **Auto-Repair**: If the gate fails, it triggers the `GateRepairPlan` and attempts a "minimal fix" (e.g., re-writing specific segments or moving misplaced files).
6.  **Bookkeeping**: Updates the `story_graph.json`, RAG index, and pacing history once the chapter passes.

### System Architecture Diagram
This diagram maps the natural language command to the underlying code entities and data flow.

"continue-write" Command Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        CMD["/继续写 (continue-write)"]
        QUERY["Query: 'Protagonist discovers secret'"]
    end

    subgraph "Code Entity Space: scripts/novel_flow_executor.py"
        EXEC["novel_flow_executor.py"]
        CACHE["continue_write_cache.json"]
        LOCK["continue_write.lock"]
        
        subgraph "Writing Pipeline"
            WRITER["novel_chapter_writer.py"]
            HUMAN["text_humanizer.py"]
        end
        
        subgraph "Quality Control"
            GATE["chapter_gate_check.py"]
            REPAIR["gate_repair_plan.py"]
        end
    end

    subgraph "Data Space"
        MANUSCRIPT["03_manuscript/*.md"]
        MEMORY["00_memory/"]
        RAG["story_index.json"]
    end

    CMD -->|"--query"| EXEC
    EXEC -->|Check Lock| LOCK
    EXEC -->|Check Cache| CACHE
    EXEC -->|Extract Context| MEMORY
    EXEC -->|Generate Prose| WRITER
    WRITER -->|De-AI Polish| HUMAN
    HUMAN -->|Write to| MANUSCRIPT
    MANUSCRIPT -->|Validate| GATE
    GATE -->|Fail| REPAIR
    REPAIR -->|Fix| EXEC
    GATE -->|Pass| RAG
```
**Sources:** `scripts/novel_flow_executor.py:25-65` (), `scripts/novel_flow_executor.py:295-350` (), `references/command-playbook.md:26-33` ().

---

## 2. Pre-Write Constraint Injection

Before a single word is written, the system gathers "constraints" to prevent hallucinations and ensure plot continuity.

*   **Pacing Mode**: Resolved via `PACING_MODE_PROFILES` (fast, standard, immersive), which sets `min_chars` and `max_skip_density` [scripts/novel_flow_executor.py:67-73]().
*   **Event Recommendations**: Extracts valid event types (e.g., `conflict_thrill`, `bond_deepening`) to guide the `BeatSheetGenerator` [scripts/novel_flow_executor.py:109-118]().
*   **Context Extraction**: The `ContextExtractor` pulls the previous 5 chapters and character states to populate the `ProjectContext` [scripts/novel_chapter_writer.py:176-210]().

**Sources:** `scripts/novel_flow_executor.py:67-118` (), `scripts/novel_chapter_writer.py:105-116` ().

---

## 3. The Writing & Humanizing Pipeline

The system uses a multi-persona approach to avoid "AI-style" monotony.

### Persona Rotation
The `NovelChapterWriter` rotates between three novelist personas every three chapters:
1.  **Immersive**: Focuses on sensory details and "show, don't tell."
2.  **Psychological**: Focuses on internal character motivations.
3.  **Tension/Pacing**: Focuses on dialogue and plot momentum.

### De-AI Processing
The `text_humanizer.py` (integrated into the writer) performs a two-pass polish:
*   **Pattern Detection**: Flags "AI-isms" like "不禁" (cannot help but), "仿佛" (as if), and "此时此刻" (at this moment) [scripts/novel_flow_executor.py:36-55]().
*   **Structural Rebalancing**: The `_normalize_paragraph_variance` function splits overly long paragraphs and merges fragments to create a more natural reading rhythm [scripts/novel_flow_executor.py:153-177]().

**Sources:** `scripts/novel_chapter_writer.py:72-103` (), `scripts/novel_flow_executor.py:36-55` (), `scripts/novel_flow_executor.py:153-177` ().

---

## 4. Quality Gate & Auto-Repair

The "Gate" is the final arbiter of whether a chapter is "Publish Ready."

| Check Category | Implementation | Failure Action |
| :--- | :--- | :--- |
| **Length/Structure** | `min_chars`, `min_paragraphs` | Trigger `GateRepairPlan` |
| **Pacing** | `max_skip_density` (summary detection) | Pacing-specific LLM rewrite |
| **Consistency** | `consistency_report.md` | Manual or AI-assisted fix |
| **File Hygiene** | Check for misplaced chapters in `02_knowledge_base` | `auto_fix_after_gate_failure` (Move file) |

### Auto-Repair Logic
If `chapter_gate_check.py` returns a failure, the executor calls `auto_fix_after_gate_failure`. This function can perform:
1.  **Misplaced Chapter Relocation**: Moves chapters incorrectly saved in the knowledge base back to the manuscript folder [scripts/novel_flow_executor.py:105-106 (test reference)]().
2.  **Narrative Bridge Insertion**: If dialogue is too heavy, it inserts narrative bridges via `_rebalance_dialogue_heavy_text` [scripts/novel_flow_executor.py:180-199]().
3.  **Rollback**: If all repair attempts fail and `--rollback-on-failure` is set, the system restores the chapter to its pre-write state [scripts/test_novel_flow_executor.py:149-160]().

**Sources:** `scripts/novel_flow_executor.py:180-199` (), `scripts/test_novel_flow_executor.py:80-106` (), `scripts/test_novel_flow_executor.py:149-160` (), `references/command-playbook.md:118-124` ().

---

## 5. Post-Write Bookkeeping

Once a chapter passes the gate, the system performs "clean-up" to ensure the long-term memory remains accurate.

### Data Flow Post-Success
```mermaid
graph LR
    subgraph "Finalization"
        CHAPTER["Validated Chapter"]
        META["Chapter Meta (.json)"]
    end

    subgraph "Memory Updates"
        GRAPH["story_graph.json"]
        RAG["story_index.json"]
        PACING["pacing_tracker.py"]
    end

    CHAPTER -->|Trigger| GRAPH
    CHAPTER -->|Trigger| RAG
    CHAPTER -->|Update History| PACING
    CHAPTER -->|Generate| META
```

1.  **RAG Rebuild**: Calls `plot_rag_retriever.py build` to index the new content [references/command-playbook.md:72-76]().
2.  **Graph Update**: Updates character locations and item ownership in `story_graph.json`.
3.  **Pacing Tier Logging**: Infers the pacing tier (slow/medium/fast) based on event types and updates the global pacing history to prevent "pacing fatigue" [scripts/novel_flow_executor.py:87-100]().

**Sources:** `scripts/novel_flow_executor.py:87-100` (), `references/command-playbook.md:72-76` (), `scripts/test_novel_flow_executor.py:74-79` ().

---

# Page: revise-outline & brainstorm Commands

# revise-outline & brainstorm Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/interactive-brainstorming-playbook.md
- scripts/interactive_ideation_engine.py
- scripts/novel_flow_executor.py
- scripts/outline_anchor_manager.py
- scripts/story_graph_updater.py
- scripts/test_novel_flow_executor.py

</details>



This section covers the two primary commands used for structural adjustments and creative ideation: `/改纲续写` (revise-outline) and `/brainstorm`. While `/继续写` (continue-write) handles incremental progress, these commands manage the high-level narrative framework and the initial creative spark.

## 1. revise-outline: The Structural Cascade

The `/改纲续写` command (implemented via the `revise-outline` subcommand in `novel_flow_executor.py`) is used when the author changes the mid-to-long-term plot in `00_memory/novel_plan.md`. Because the system relies on a multi-layered consistency architecture, a change in the plan requires a synchronized update across three subsystems.

### 1.1. Three-Step Cascade Process

1.  **Anchor Recalculation**: The `outline_anchor_manager.py` parses the updated `novel_plan.md` to redefine volume boundaries, chapter ranges, and forbidden reveals.
2.  **Graph Cascade Tagging**: The `story_graph_updater.py` identifies nodes in the Knowledge Graph that are "downstream" of the change point, marking them for review to prevent continuity errors.
3.  **RAG Rebuild**: The `plot_rag_retriever.py` triggers an incremental re-indexing of the `02_knowledge_base` to ensure that subsequent retrieval queries reflect the new narrative direction.

### 1.2. Implementation Flow

The following diagram illustrates how `novel_flow_executor.py` coordinates these specialized managers during a revision.

**Diagram: Outline Revision Cascade**

```mermaid
graph TD
    subgraph "CLI Layer"
        CMD["/改纲续写 (revise-outline)"]
    end

    subgraph "Orchestrator: novel_flow_executor.py"
        EXEC["_handle_revise_outline()"]
    end

    subgraph "Subsystems"
        ANCHOR["outline_anchor_manager.py: cmd_recalculate()"]
        GRAPH["story_graph_updater.py: cmd_cascade()"]
        RAG["plot_rag_retriever.py: cmd_rebuild_index()"]
    end

    subgraph "Storage"
        PLAN["00_memory/novel_plan.md"]
        JSON_ANCHOR["00_memory/outline_anchors.json"]
        JSON_GRAPH["00_memory/story_graph.json"]
        RAG_IDX["00_memory/retrieval/story_index.json"]
    end

    CMD --> EXEC
    PLAN -.->|"Manual Edit"| CMD
    EXEC --> ANCHOR
    EXEC --> GRAPH
    EXEC --> RAG

    ANCHOR --> JSON_ANCHOR
    GRAPH --> JSON_GRAPH
    RAG --> RAG_IDX
```

**Sources:**
- `scripts/novel_flow_executor.py:10-29` (Imports and orchestration)
- `scripts/outline_anchor_manager.py:8-9` (Recalculate subcommand)
- `scripts/story_graph_updater.py:11-16` (Cascade subcommand)

---

## 2. brainstorm: Interactive Ideation

The `/brainstorm` command (supported by `interactive_ideation_engine.py`) is an interactive session designed to transform a "vague idea" into a structured project. It follows a 5-round convergence protocol to seed the novel's memory.

### 2.1. The 5-Round Convergence Protocol

The engine manages state across five specific rounds, defined in `ROUND_NAMES` and `ROUND_PROMPTS`:

| Round | Title | Focus Area | Key Data Points |
| :--- | :--- | :--- | :--- |
| 1 | Core Seed | Hook & Conflict | Genre, Tone, Protagonist Goal |
| 2 | Worldbuilding | Systems & Rules | Power Levels, Social Structure |
| 3 | Character Net | Dynamics | Personality, Antagonist Motivation |
| 4 | Plot Skeleton | Structure | Turning Points, Pacing (Fast vs. Slow) |
| 5 | Convergence | Finalization | Review and File Generation |

### 2.2. State Management and Data Flow

The `interactive_ideation_engine.py` does not interact with the user directly; it provides the state machine for the AI agent (Claude/Codex) to follow. It persists progress in `00_memory/ideation_session.json`.

**Diagram: Brainstorming Data Flow**

```mermaid
graph LR
    subgraph "User Interface"
        USER["Author Input"]
    end

    subgraph "AI Agent (Claude Code/Codex)"
        AGENT["Ideation Persona"]
    end

    subgraph "Code Entity: interactive_ideation_engine.py"
        INIT["cmd_init()"]
        COLL["cmd_collect()"]
        ADV["cmd_advance()"]
        GEN["cmd_generate()"]
    end

    subgraph "Output Artifacts"
        SEED["00_memory/idea_seed.md"]
        PLAN["00_memory/novel_plan.md"]
        GRAPH["00_memory/story_graph.json"]
    end

    USER <--> AGENT
    AGENT -->|"Initialize Session"| INIT
    AGENT -->|"Save Answers"| COLL
    AGENT -->|"Next Round"| ADV
    AGENT -->|"Final Build"| GEN

    GEN --> SEED
    GEN --> PLAN
    GEN --> GRAPH
```

**Sources:**
- `scripts/interactive_ideation_engine.py:34-71` (Round definitions and prompts)
- `scripts/interactive_ideation_engine.py:128-179` (`_build_idea_seed` implementation)
- `references/interactive-brainstorming-playbook.md:9-58` (5-round logic)

---

## 3. Anchor Management Technical Details

The `outline_anchor_manager.py` is critical for preventing "plot drift." It ensures the AI writer knows exactly which volume it is in and what information is "forbidden" to reveal yet.

### 3.1. Volume Parsing
The manager uses regular expressions (e.g., `_VOL_RE`) to parse `novel_plan.md`. It looks for patterns like `第一卷：起势 (第1-120章)` to determine the `chapter_range` for each volume.

### 3.2. Constraint Injection
When `cmd_check` is called, it generates a `current_node` containing:
- `allowed_plot_range`: The specific chapters currently being worked on.
- `forbidden_reveals`: A list of global and volume-specific secrets (e.g., "Ultimate Boss Identity") that the AI must not mention.

**Sources:**
- `scripts/outline_anchor_manager.py:71-80` (Volume Regex)
- `scripts/outline_anchor_manager.py:147-158` (`_build_current_node` logic)
- `scripts/outline_anchor_manager.py:208-230` (`cmd_check` implementation)

## 4. Graph Cascade Logic

When an outline is revised, `story_graph_updater.py` performs a "cascade" check. It identifies nodes where the `chapter` attribute is greater than the revision point.

- **Implementation**: The `cmd_cascade` function scans `story_graph.json`.
- **Action**: It marks affected nodes with a `needs_review: true` flag and generates a `cascade_report.md` in `00_memory/`.
- **Purpose**: This forces the consistency reviewer agent to verify if a character's death or a world-rule change in the new outline contradicts existing graph data.

**Sources:**
- `scripts/story_graph_updater.py:11-16` (Cascade purpose)
- `scripts/story_graph_updater.py:201-230` (Extract logic for graph updates)

---

# Page: Auto-Write Scheduler

# Auto-Write Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/plans/2026-03-01-v8-auto-write-design.md
- references/auto-write-guide.md
- references/user-guide.md
- scripts/auto_novel_writer.py
- scripts/novel_flow_executor.py
- scripts/test_novel_flow_executor.py

</details>



The Auto-Write Scheduler is the top-level orchestration layer of the `novel-creator-skill` system. Implemented primarily in `auto_novel_writer.py`, it enables a fully autonomous "/一键写书" (one-click write book) mode. It manages the entire lifecycle of a novel—from initial synopsis analysis and research to recursive chapter generation and quality enforcement—while maintaining state across sessions to support breakpoint resumption.

### Core Implementation & State Persistence

The scheduler operates as a state machine that persists its progress in a dedicated JSON file: `.flow/auto_write_state.json` [scripts/auto_novel_writer.py:30-31](). This persistence allows the system to recover from interruptions (API timeouts, process restarts) and continue exactly where it left off [scripts/auto_novel_writer.py:27-29]().

#### Key State Management Functions
- `init_state`: Initializes the state dictionary with project metadata, target word counts, and structural calculations [scripts/auto_novel_writer.py:109-159]().
- `load_state`: Retrieves the current execution context from the project root [scripts/auto_novel_writer.py:75-90]().
- `save_state`: Updates the state file and records a `last_checkpoint` timestamp [scripts/auto_novel_writer.py:93-106]().

**State Persistence Data Flow**

| Component | Description | Entity/Path |
| :--- | :--- | :--- |
| **State File** | Central JSON repository for execution status | `.flow/auto_write_state.json` |
| **Phase Tracker** | Current step in the pipeline (research, write, etc.) | `state["phase"]` |
| **Progress Metrics** | Counters for chapters, characters, and gate results | `state["chars_written"]`, `state["gate_passes"]` |
| **Checkpointing** | Logic to ensure no work is lost on restart | `load_state()` / `save_state()` |

Sources: [scripts/auto_novel_writer.py:30-31](), [scripts/auto_novel_writer.py:75-106](), [scripts/auto_novel_writer.py:109-159]()

---

### Structure Calculation & Volume Planning

Before writing begins, the scheduler calculates the novel's macro-structure based on the user's `target_chars` goal. This is handled by `compute_structure` [scripts/auto_novel_writer.py:40-62]().

The system enforces specific constraints to ensure narrative pacing:
- **Chapter Size**: Defaulted to ~3,500 characters [scripts/auto_novel_writer.py:41]().
- **Volume Size**: Dynamically scaled between 100k and 450k characters [scripts/auto_novel_writer.py:53]().
- **Volume Count**: Calculated to ensure the story is divided into logical arcs [scripts/auto_novel_writer.py:54]().

**Structure Calculation Logic**
```mermaid
graph TD
    Start["Target Chars (User Input)"] --> CalcChaps["total_chapters = target_chars // 3500"]
    CalcChaps --> CalcVolSize["chars_per_volume = clamp(100k, target_chars // 10, 450k)"]
    CalcVolSize --> CalcTotalVols["total_volumes = ceil(target_chars / chars_per_volume)"]
    CalcTotalVols --> StateInit["Update auto_write_state.json"]
```
Sources: [scripts/auto_novel_writer.py:40-62]()

---

### The Autonomous Execution Loop

The scheduler executes a "Research → Write → Gate" loop for every chapter. This is orchestrated by `_next_action` which determines the transition between phases [scripts/auto_novel_writer.py:239-248]().

#### 1. Research Phase
The system uses the `research_agent.py` to identify knowledge gaps based on the current chapter goal. It generates search keywords, performs research, and populates `02_knowledge_base/` [references/user-guide.md:215-230]().

#### 2. Writing Phase
The scheduler calls `novel_flow_executor.py` with the `continue-write` command [references/user-guide.md:177-184](). This involves:
- **Context Retrieval**: RAG-based lookup of previous chapters.
- **Drafting**: Using the `NovelChapterWriter` to generate prose [scripts/novel_flow_executor.py:137-146]().

#### 3. Gate & Repair Phase
Every chapter must pass the `ChapterGateCheck`. If the gate fails, the scheduler attempts an automatic repair (up to 3 retries) using `gate_repair_plan.py` and the `auto_fix_after_gate_failure` logic in the executor [scripts/novel_flow_executor.py:6-8](), [references/auto-write-guide.md:18-25]().

**System Architecture: Natural Language to Code Entity Mapping**

```mermaid
graph LR
    subgraph "Natural Language Space (User Intent)"
        UI["/一键写书 (One-Click Write)"]
        Synopsis["Synopsis/Idea"]
        Target["Target Word Count"]
    end

    subgraph "Code Entity Space (Implementation)"
        Scheduler["auto_novel_writer.py"]
        Executor["novel_flow_executor.py"]
        StateFile[".flow/auto_write_state.json"]
        
        UI --> Scheduler
        Scheduler -- "calculates" --> StateFile
        Scheduler -- "calls" --> Executor
        Executor -- "invokes" --> Writer["novel_chapter_writer.py"]
        Executor -- "verifies" --> Gate["chapter_gate_check.py"]
    end
```
Sources: [scripts/auto_novel_writer.py:1-10](), [scripts/novel_flow_executor.py:1-8](), [references/auto-write-guide.md:9-11]()

---

### Breakpoint Resume & Progress Reporting

The scheduler provides tools to monitor and resume long-running projects.

- **Resumption**: When `/一键写书` is called on an existing project, the script detects the `.flow/auto_write_state.json`, loads the progress, and skips already completed chapters [references/auto-write-guide.md:27-29]().
- **Reporting**: The `generate_progress_report` function provides a human-readable summary of word counts, completion percentages, and gate pass rates [scripts/auto_novel_writer.py:167-231]().

**Progress Report Data Points**
| Metric | Source Field in State | Purpose |
| :--- | :--- | :--- |
| **Completion %** | `chars_written` / `target_chars` | Overall project status |
| **Gate Pass Rate** | `gate_passes` / `total_gate` | Quality consistency tracking |
| **Current Stage** | `phase` | Identifies if currently researching or writing |
| **Repair Count** | `auto_repairs` | Monitors system "effort" to pass quality gates |

Sources: [scripts/auto_novel_writer.py:167-231](), [references/auto-write-guide.md:27-29](), [references/user-guide.md:314-326]()

---

### Technical Workflow Diagram

The following diagram illustrates the interaction between the scheduler and the underlying core scripts during a single chapter cycle.

```mermaid
sequenceDiagram
    participant S as auto_novel_writer.py
    participant E as novel_flow_executor.py
    participant R as research_agent.py
    participant G as chapter_gate_check.py

    S->>S: load_state()
    S->>R: research_agent.py gaps (Check knowledge needs)
    R-->>S: Knowledge gaps found
    S->>R: research_agent.py plan (Execute research)
    S->>E: continue-write (Start chapter production)
    E->>G: chapter_gate_check.py (Verify quality)
    alt Gate Failed
        E->>E: auto_fix_after_gate_failure()
    else Gate Passed
        E-->>S: Chapter Complete
    end
    S->>S: save_state() (Checkpoint progress)
```
Sources: [scripts/auto_novel_writer.py:239-248](), [scripts/novel_flow_executor.py:6-8](), [references/user-guide.md:272-282]()

---

# Page: Writing Pipeline

# Writing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/beat_sheet_generator.py
- scripts/chapter_synthesizer.py
- scripts/novel_chapter_writer.py

</details>



The **Writing Pipeline** is the sequence of operations that transforms a high-level chapter objective into a finished, human-like prose manuscript. This pipeline is designed to prevent "AI compression"—the tendency for LLMs to rush through plot points—by decomposing a single chapter into granular "Beats" before synthesis.

The pipeline is orchestrated primarily by `novel_flow_executor.py` [scripts/novel_flow_executor.py:1-50](), which coordinates the transition from planning to drafting.

### Pipeline Architecture

The writing process follows a three-stage structural decomposition:

1.  **Beat Sheet Generation**: Breaking the chapter goal into 3-5 micro-scenes (Beats).
2.  **Beat Expansion**: Expanding each micro-scene into 600–1200 words of detailed prose.
3.  **Chapter Synthesis**: Stitching expanded beats into a coherent chapter with transitions and hooks.

The following diagram illustrates the flow from code entities to the generated manuscript:

**Writing Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Planning Space"
        NP["novel_plan.md"] --> BSG["beat_sheet_generator.py"]
        OA["outline_anchors.json"] --> BSG
    end

    subgraph "Code Entity Space (Generation)"
        BSG -- "cmd_generate()" --> BSS["chXXXX_beat_sheet.json"]
        BSS -- "cmd_expand()" --> BEP["chXXXX_beatXX_expand.md"]
        BEP -- "AI Provider (NCW)" --> BER["Expanded Beat Prose"]
    end

    subgraph "Synthesis & Refinement"
        BER --> CSY["chapter_synthesizer.py"]
        CSY -- "cmd_synthesize()" --> CSM["chXXXX_synthesized.md"]
        CSM --> TH["text_humanizer.py"]
        TH -- "detect_patterns()" --> Final["Final Manuscript (.md)"]
    end

    NCW["novel_chapter_writer.py"] -.-> |"Manages LLM Calls"| BER
```
**Sources:** [scripts/beat_sheet_generator.py:7-11](), [scripts/chapter_synthesizer.py:2-10](), [scripts/novel_chapter_writer.py:5-10]().

---

### 1. Beat Sheet & Pacing Control
The `beat_sheet_generator.py` defines the "DNA" of a chapter. It prevents repetitive structure by enforcing `BEAT_TYPES` (Conflict, Bond, World Building, Revelation, Transition) [scripts/beat_sheet_generator.py:29-35](). 

*   **Pacing Profiles**: The system uses `PACING_PROFILES` (Fast, Standard, Immersive) to set word count targets and expansion directives [scripts/beat_sheet_generator.py:38-60]().
*   **Anti-Resolution**: Conflict beats are tagged with `anti_resolution: true` to ensure the AI doesn't resolve a major tension too early in the chapter [scripts/beat_sheet_generator.py:122-133]().

For details on beat types and pacing logic, see **[Beat Sheet Generator & Chapter Synthesizer (#3.1)]**.

**Sources:** [scripts/beat_sheet_generator.py:38-60](), [scripts/beat_sheet_generator.py:136-174]().

---

### 2. The Novel Chapter Writer (NCW)
The `novel_chapter_writer.py` acts as the execution layer. It handles the heavy lifting of context injection and LLM communication.

*   **Novelist Personas**: To avoid stylistic stagnation, the system rotates between three personas (Scene-Immersive, Character-Psychology, and Tension-Master) every three chapters [scripts/novel_chapter_writer.py:72-102]().
*   **Context Extraction**: The `ContextExtractor` class pulls data from `00_memory` and `02_knowledge_base` to ensure the AI "remembers" the current world state and character status [scripts/novel_chapter_writer.py:176-210]().
*   **Multi-Provider Support**: Supports OpenAI, Anthropic (including extended thinking models), and local LLMs via a unified `AIProvider` interface [scripts/novel_chapter_writer.py:56-67]().

For details on prompt engineering and AI configuration, see **[Novel Chapter Writer & AI Providers (#3.2)]**.

**Sources:** [scripts/novel_chapter_writer.py:72-102](), [scripts/novel_chapter_writer.py:118-160]().

---

### 3. Synthesis and Quality Check
Once individual beats are written, `chapter_synthesizer.py` merges them.

*   **Validation**: The `validate` command checks for "Skip Density"—the frequency of phrases like "A few days later" or "After a fierce battle"—which signal low-quality AI summarization [scripts/chapter_synthesizer.py:48-71]().
*   **Hook Detection**: It scans the final 200 characters for "hooks" (suspenseful keywords or punctuation) to ensure the chapter ends on a cliffhanger [scripts/chapter_synthesizer.py:135-139]().

**Sources:** [scripts/chapter_synthesizer.py:29-46](), [scripts/chapter_synthesizer.py:142-174]().

---

### 4. Text Humanization (De-AI)
The final stage of the pipeline is the `text_humanizer.py`. This is not a simple synonym swapper but a pattern-matching engine that targets 7 specific "AI-isms," such as "Significance Inflation" (e.g., "This moment changed everything") and "Triple Parallelism" (sentences structured in groups of three) [scripts/novel_chapter_writer.py:78-96]().

The humanizer performs a two-pass polish to lower the "AI signature" of the prose before the chapter is submitted to the **Quality Gate**.

For details on the 7 AI pattern categories and the polishing flow, see **[Text Humanizer: De-AI Processing (#3.3)]**.

**Sources:** [scripts/novel_chapter_writer.py:25-34](), [scripts/novel_chapter_writer.py:78-80]().

---

### Code Entity Mapping

| System Role | Code Entity | Primary File |
| :--- | :--- | :--- |
| **Orchestrator** | `NovelFlowExecutor` | [scripts/novel_flow_executor.py]() |
| **Planner** | `BeatSheetGenerator` | [scripts/beat_sheet_generator.py]() |
| **Drafting Engine** | `NovelChapterWriter` | [scripts/novel_chapter_writer.py]() |
| **Context Manager** | `ContextExtractor` | [scripts/novel_chapter_writer.py]() |
| **Assembler** | `ChapterSynthesizer` | [scripts/chapter_synthesizer.py]() |
| **Polisher** | `TextHumanizer` | [scripts/text_humanizer.py]() |

**Sources:** [scripts/novel_chapter_writer.py:118-210](), [scripts/beat_sheet_generator.py:1-20](), [scripts/chapter_synthesizer.py:1-20]().

---

# Page: Beat Sheet Generator & Chapter Synthesizer

# Beat Sheet Generator & Chapter Synthesizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/beat-pipeline-spec.md
- scripts/beat_sheet_generator.py
- scripts/chapter_synthesizer.py

</details>



The Beat Sheet Generator and Chapter Synthesizer constitute the multi-step writing pipeline (Phase 2) designed to solve the "AI compression" problem. By decomposing a single chapter into multiple micro-scenes (Beats), the system forces the LLM to expand on sensory details, dialogue, and internal monologues rather than rushing to a plot conclusion.

## Overview of the Multi-Step Pipeline

The traditional single-pass writing flow is replaced by a three-stage orchestration:
1.  **Beat Sheet Generation**: Dividing the chapter goal into 3-5 structured segments.
2.  **Beat Expansion**: Individually expanding each segment into 600-1200 words of prose.
3.  **Chapter Synthesis**: Merging expanded beats with transitions and temporal consistency checks.

### System Architecture & Data Flow

The following diagram illustrates how `beat_sheet_generator.py` and `chapter_synthesizer.py` interface with the project memory and the final manuscript.

**Diagram: Writing Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Goal["Chapter Goal"]
        Prev["Previous Ending"]
        Prose["Final Chapter Prose"]
    end

    subgraph "Code Entity Space (Scripts & Logic)"
        BSG["beat_sheet_generator.py"]
        CSY["chapter_synthesizer.py"]
        BTE["Beat Type Expansion Logic"]
        PPC["Pacing Profile Check"]
    end

    subgraph "Storage (JSON/MD)"
        Anchors["outline_anchors.json"]
        Sheet["chXXXX_beat_sheet.json"]
        Expands["chXXXX_beatYY_expand.md"]
        Synth["chXXXX_synthesized.md"]
    end

    Goal & Prev --> BSG
    Anchors -- "allowed_plot_range" --> BSG
    BSG -- "cmd_generate" --> Sheet
    Sheet -- "cmd_expand" --> BTE
    BTE --> Expands
    Expands --> CSY
    CSY -- "cmd_synthesize" --> Synth
    Synth -- "cmd_validate" --> PPC
    PPC --> Prose
```
**Sources:** [scripts/beat_sheet_generator.py:1-11](), [scripts/chapter_synthesizer.py:1-10](), [references/beat-pipeline-spec.md:9-64]()

---

## Beat Sheet Generator

The `beat_sheet_generator.py` script manages the structural skeleton of a chapter. It ensures that the plot doesn't advance too quickly and maintains a variety of scene types.

### Beat Types & Distribution Rules
The generator enforces specific types for each beat to ensure narrative variety [scripts/beat_sheet_generator.py:29-35]():
*   `conflict`: Physical or verbal confrontation.
*   `bond`: Emotional development or relationship building.
*   `world_building`: Introduction of settings or rules via character action.
*   `revelation`: Uncovering information or plot twists.
*   `transition`: Moving between major events.

**Validation Constraints** [scripts/beat_sheet_generator.py:136-174]():
1.  **Conflict Requirement**: Every chapter must contain at least one `conflict` beat.
2.  **Anti-Repetition**: No two consecutive beats can share the same type.
3.  **The Hook**: The final beat must leave a "hook" or unresolved tension (anti-resolution).
4.  **Quantity**: Chapters are limited to 3-5 beats to maintain focus.

### Pacing Profiles
Pacing is controlled via `PACING_PROFILES`, which adjust the `chapter_word_target` and expansion directives [scripts/beat_sheet_generator.py:38-60]():

| Profile | Word Target | Directive Focus |
| :--- | :--- | :--- |
| `fast` | 2800 | Essential conflicts only; minimal compression allowed. |
| `standard` | 3600 | Key processes must be shown "on-screen"; <20% summary. |
| `immersive` | 5200 | Sensory details, internal shifts, and full action sequences. |

**Sources:** [scripts/beat_sheet_generator.py:29-60](), [scripts/beat_sheet_generator.py:136-174](), [references/beat-pipeline-spec.md:30-34]()

---

## Beat Expansion Logic

Once the sheet is generated, `cmd_expand` creates detailed prompts for the LLM to write the actual prose for each beat.

### Micro-Moment Decomposition
To prevent "summary-style" writing, the generator injects `BEAT_TYPE_EXPANSION_REQUIREMENTS` into the expansion prompts [scripts/beat_sheet_generator.py:63-83]():
*   **Conflict**: Must involve at least two "back-and-forth" exchanges; results cannot be stated in one sentence.
*   **Bond**: Must use subtext (discrepancy between dialogue and internal emotion).
*   **World Building**: Rules must be shown through character interaction/resistance, not exposition.

### Anti-Resolution & Skip Detection
The system explicitly forbids "Skip Narration" phrases. The prompt generator identifies these as negative constraints [scripts/beat_sheet_generator.py:85-89]():
*   Forbidden: "After X days", "After a fierce battle", "In the blink of an eye".

**Sources:** [scripts/beat_sheet_generator.py:63-89](), [references/beat-pipeline-spec.md:35-49]()

---

## Chapter Synthesizer

The `chapter_synthesizer.py` script merges the expanded beats into a cohesive manuscript, ensuring the transitions are seamless and the quality meets the required thresholds.

### Synthesis Validation Metrics
The synthesizer performs a `validate` pass to check if the generated chapter adheres to the selected pacing profile [scripts/chapter_synthesizer.py:30-46]():

| Metric | Fast | Standard | Immersive |
| :--- | :--- | :--- | :--- |
| `min_chapter_chars` | 2500 | 3000 | 4500 |
| `max_skip_density` | 0.35 | 0.25 | 0.15 |
| `min_avg_chars_per_para` | 45 | 50 | 80 |

### Skip Density & Hook Detection
The synthesizer uses regex patterns (`_PACING_SKIP_PATTERNS`) to detect if the AI attempted to skip time or summarize results [scripts/chapter_synthesizer.py:49-53](). 
It also checks for "hooks" at the end of the chapter by looking for keywords like "but suddenly", "unbeknownst", or punctuation like "?" and "……" [scripts/chapter_synthesizer.py:85-89]().

**Diagram: Synthesis Logic Flow**
```mermaid
graph LR
    subgraph "Inputs"
        B1["Beat 1 MD"]
        B2["Beat 2 MD"]
        B3["Beat 3 MD"]
    end

    subgraph "chapter_synthesizer.py Logic"
        Collect["_collect_beat_texts"]
        Prompt["_build_synthesis_prompt"]
        CheckHook["_check_hook"]
        CheckPacing["_check_pacing_skip"]
    end

    B1 & B2 & B3 --> Collect
    Collect --> Prompt
    Prompt -- "LLM Synthesis" --> FinalMD["chXXXX_synthesized.md"]
    FinalMD --> CheckHook
    FinalMD --> CheckPacing
    CheckHook & CheckPacing --> Result["Validation Report"]
```

**Sources:** [scripts/chapter_synthesizer.py:30-53](), [scripts/chapter_synthesizer.py:135-141](), [scripts/chapter_synthesizer.py:179-232]()

---

## Implementation Details

### Key Functions
*   `cmd_generate` (in `beat_sheet_generator.py`): Initializes the `chXXXX_beat_sheet.json` file, calculating word targets per beat based on `PACING_PROFILES` [scripts/beat_sheet_generator.py:179-221]().
*   `_validate_beat_distribution`: Internal logic that checks for consecutive same-type beats and missing conflicts [scripts/beat_sheet_generator.py:136-174]().
*   `_build_synthesis_prompt` (in `chapter_synthesizer.py`): Constructs the final prompt that instructs the AI to add transitions, unify tense, and ensure temporal continuity [scripts/chapter_synthesizer.py:142-174]().
*   `_check_pacing_skip`: Scans the text for `summary_skip` and `time_skip` tokens to calculate the skip density [scripts/chapter_synthesizer.py:60-72]().

### File Structure Reference
*   **Memory Path**: `00_memory/beats/` [scripts/beat_sheet_generator.py:95]()
*   **Beat Sheet**: `ch{chapter:04d}_beat_sheet.json` [scripts/beat_sheet_generator.py:111]()
*   **Expanded Beat**: `ch{chapter:04d}_beat{beat_id:02d}_expand.md` [scripts/beat_sheet_generator.py:115]()
*   **Synthesized Chapter**: `ch{chapter:04d}_synthesized.md` [scripts/chapter_synthesizer.py:114]()

**Sources:** [scripts/beat_sheet_generator.py:94-133](), [scripts/chapter_synthesizer.py:77-116]()

---

# Page: Novel Chapter Writer & AI Providers

# Novel Chapter Writer & AI Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/content_expansion_engine.py
- scripts/dynamic_draft_generator.py
- scripts/long_term_context_manager.py
- scripts/novel_chapter_writer.py

</details>



The Novel Chapter Writer is the primary creative engine of the system, responsible for transforming structured plot points and beat sheets into high-quality narrative prose. It coordinates context extraction, prompt engineering, multi-provider AI interactions, and post-generation humanization to ensure stylistic consistency and narrative depth.

## 1. Core Orchestration: NovelChapterWriter

The `NovelChapterWriter` class in `scripts/novel_chapter_writer.py` serves as the central controller. It manages the lifecycle of a chapter's creation, from loading configuration to saving the final manuscript and updating project memory.

### Implementation Logic
1.  **Initialization**: Loads configuration via `ConfigManager` and initializes `ContextExtractor`.
2.  **Context Assembly**: Gathers data from previous chapters, character trackers, and style anchors.
3.  **Prompt Generation**: Uses `PromptGenerator` to create a persona-driven instruction set.
4.  **AI Execution**: Dispatches the prompt to the configured `AIProvider`.
5.  **Post-Processing**: Applies the `text_humanizer` (if available) and saves the output to `03_manuscript/`.

### Key Functions
- `write_chapter(chapter_no, chapter_goal)`: The main entry point for generating a specific chapter [scripts/novel_chapter_writer.py:330-385]().
- `_update_project_memory(context, content)`: Updates `00_memory/` files like `character_tracker.md` based on the newly written content [scripts/novel_chapter_writer.py:400-445]().

**Sources:** [scripts/novel_chapter_writer.py:255-450]()

---

## 2. Context & Configuration Management

The system relies on a multi-layered configuration and context extraction strategy to prevent "AI amnesia" and maintain world-state integrity.

### ConfigManager
The `ConfigManager` handles settings with a specific priority: **Config File (`.novel_writer_config.yaml`) > Environment Variables > Default Constants** [scripts/novel_chapter_writer.py:126-160]().

### ContextExtractor & LongTermContextManager
The `ContextExtractor` retrieves immediate context (last 5 chapters) [scripts/novel_chapter_writer.py:211-230](), while the `LongTermContextManager` provides a broader view based on the current writing stage.

| Writing Stage | Chapter Range | Window Size | Focus |
| :--- | :--- | :--- | :--- |
| `opening` | 1-10 | 3 Chapters | Worldbuilding & Protagonist |
| `rising` | 11-30 | 5 Chapters | Conflict Escalation |
| `climax_building` | 31-50 | 7 Chapters | Foreshadowing & Climax |
| `sustaining` | 51+ | 10 Chapters | Pacing & World Depth |

**Sources:** [scripts/novel_chapter_writer.py:118-253](), [scripts/long_term_context_manager.py:72-78](), [scripts/dynamic_draft_generator.py:32-37]()

---

## 3. Prompt Engineering & Personas

To avoid repetitive "AI-style" prose, the `PromptGenerator` utilizes eight entry modes and rotates between three distinct novelist personas every three chapters.

### Novelist Personas (`_NOVELIST_PERSONAS`)
1.  **Scene Immersive**: Focuses on sensory details and "showing, not telling" [scripts/novel_chapter_writer.py:73-80]().
2.  **Psychological**: Prioritizes internal character motivations and subtext [scripts/novel_chapter_writer.py:81-88]().
3.  **Tension/Pace**: Emphasizes narrative drive, dialogue differentiation, and cliffhangers [scripts/novel_chapter_writer.py:89-96]().

### System Architecture: From Goal to Prompt
The following diagram illustrates how natural language goals are transformed into code-driven prompts.

**Title: Writing Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Goal["Chapter Goal (novel_plan.md)"]
        Beat["Beat Sheet (03_manuscript/beat_sheet.md)"]
    end

    subgraph "Code Entity Space"
        CE["ContextExtractor"]
        PG["PromptGenerator"]
        DDG["DynamicDraftGenerator"]
        NCW["NovelChapterWriter"]
    end

    Goal --> CE
    Beat --> CE
    CE -- "ProjectContext" --> PG
    PG -- "System Prompt" --> NCW
    DDG -- "Draft Template" --> PG
    NCW -- "API Call" --> AI["AIProvider Implementation"]
```
**Sources:** [scripts/novel_chapter_writer.py:72-102](), [scripts/dynamic_draft_generator.py:103-121]()

---

## 4. AI Provider Implementations

The system supports a wide array of AI backends through a unified interface. Each provider is optimized for specific features like "Extended Thinking" or local execution.

### Supported Providers
- **OpenAI**: Standard GPT-4o integration [scripts/novel_chapter_writer.py:475-510]().
- **Anthropic**: Supports `claude-3-5-sonnet` with **Extended Thinking** blocks enabled for complex plotting [scripts/novel_chapter_writer.py:515-550]().
- **Kimi / GLM / MiniMax**: Specialized configurations for Chinese-language LLMs to improve idiomatic expression.
- **Local**: Support for Ollama or vLLM endpoints for privacy-conscious writing.

### Provider Selection Logic
Providers are instantiated via a factory pattern based on the `ai_provider` key in `DEFAULT_CONFIG` [scripts/novel_chapter_writer.py:56-67]().

**Sources:** [scripts/novel_chapter_writer.py:460-600]()

---

## 5. Content Expansion & Humanization

Once the AI generates a draft, it undergoes a two-stage refinement process to ensure it meets word count targets and quality standards.

### ContentExpansionEngine
If the generated text falls below the `target_chapter_chars` (default 3500), the `ContentExpansionEngine` applies five strategies to intelligently grow the text without "padding":
- `scene_expansion`: Adds environmental atmosphere [scripts/content_expansion_engine.py:193-206]().
- `dialogue_enrichment`: Adds subtext and character-specific tags [scripts/content_expansion_engine.py:58-60]().
- `psychological_depth`: Deepens internal monologues [scripts/content_expansion_engine.py:62-65]().

### Humanizer Pass
The `text_humanizer` (imported as `_humanizer_detect`) scans for 7 categories of AI patterns, such as "significance inflation" or "triple parallelism," and applies corrective rewriting to make the prose feel more organic [scripts/novel_chapter_writer.py:27-32]().

**Title: Post-Processing & Quality Flow**
```mermaid
graph LR
    Raw["Raw AI Text"] --> Expansion["ContentExpansionEngine"]
    Expansion --> Humanizer["text_humanizer.py"]
    Humanizer --> Gate["Chapter Gate Check"]
    
    subgraph "Expansion Strategies"
        scene["_expand_scenes"]
        psych["_deepen_psychology"]
        action["_detail_actions"]
    end
    
    Expansion -.-> scene
    Expansion -.-> psych
    Expansion -.-> action
```
**Sources:** [scripts/content_expansion_engine.py:48-76](), [scripts/novel_chapter_writer.py:25-34]()

---

# Page: Text Humanizer: De-AI Processing

# Text Humanizer: De-AI Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/humanizer-guide.md
- scripts/novel_chapter_writer.py

</details>



The Text Humanizer is a specialized subsystem designed to identify and mitigate "AI-flavored" writing patterns in generated novel chapters. LLMs often produce text that is overly neutral, predictable, and structurally repetitive. This module provides the logic to detect these patterns and generate targeted instructions for a two-pass polishing process that transforms safe, synthetic prose into more specific, character-driven narrative.

## Overview of AI Pattern Categories

The system categorizes AI writing artifacts into seven distinct groups, as defined in the `humanizer-guide.md` and implemented in `text_humanizer.py`.

| Category | Description | Examples |
| :--- | :--- | :--- |
| **AI Vocab** | High-frequency filler words that strip agency or rely on clichés. | `不禁`, `仿佛`, `嘴角微扬`, `心中暗道` |
| **Weak Adverbs** | Overuse of modifiers that soften actions instead of describing them. | `微微`, `淡淡`, `缓缓`, `轻轻` |
| **Significance Inflation** | Attributing unearned epic scale or "profound meaning" to minor events. | `意义深远`, `可谓是`, `前所未有` |
| **Conclusion Clichés** | Ending chapters with vague, hopeful, or "summary-style" platitudes. | `未来可期`, `充满希望`, `前途无量` |
| **Paragraph Starters** | Essay-style transitions at the beginning of narrative paragraphs. | `不难看出`, `由此可见`, `事实上` |
| **Formal Register** | Using academic or journalistic connectors in creative prose. | `与此同时`, `从而`, `诚然`, `一方面...` |
| **Triple Parallelism** | The tendency to group descriptions into sets of three (A, B, and C). | `勇气、智慧和决断力`, `激烈、残酷和牺牲` |

**Sources:** [references/humanizer-guide.md:32-122](), [scripts/text_humanizer.py:25-85]()

---

## Implementation & Data Flow

The `text_humanizer.py` script serves as the engine for detection and prompt generation. It is integrated into the writing pipeline via the `NovelChapterWriter` and the `ChapterGateCheck`.

### Humanizer Logic Flow
This diagram illustrates how the `text_humanizer.py` interacts with the manuscript and the AI during the polishing phase.

**Logic Integration Diagram**
```mermaid
graph TD
    subgraph "Code Entity Space"
        NCW["novel_chapter_writer.py"]
        TH["text_humanizer.py"]
        CGC["chapter_gate_check.py"]
    end

    subgraph "Natural Language Space"
        RAW["Raw AI Draft"]
        REP["Copyedit Report"]
        POL["Polished Prose"]
    end

    NCW -- "calls detect_patterns()" --> TH
    TH -- "scans" --> RAW
    TH -- "generates" --> REP
    CGC -- "validates patterns" --> TH
    TH -- "creates two-pass prompt" --> AI_POLISH["AI Polishing Agent"]
    AI_POLISH -- "outputs" --> POL
```
**Sources:** [scripts/novel_chapter_writer.py:25-34](), [scripts/text_humanizer.py:150-220]()

### Key Functions

*   `detect_patterns(text: str)`: Scans the input text using regex patterns defined for the 7 categories. It returns a dictionary of matches and a "humanization score".
    *   [scripts/text_humanizer.py:150-205]()
*   `generate_polishing_prompt(text: str, issues: dict)`: Constructs the "Two-Pass" prompt. The first pass removes the 7 patterns; the second pass is a self-critique where the AI identifies remaining synthetic elements.
    *   [scripts/text_humanizer.py:230-270]()
*   `get_humanizer_report(chapter_path: Path)`: Orchestrates the detection and formats a readable Markdown report used by the `ChapterGateCheck`.
    *   [scripts/text_humanizer.py:280-310]()

---

## The Two-Pass Polishing Flow

The system does not simply "find and replace." It forces the LLM through a structured refinement process to ensure the resulting text feels human-authored.

### Polishing Process Association
This diagram bridges the conceptual "Two-Pass" methodology to the specific code functions and prompts.

**Polishing Workflow Diagram**
```mermaid
sequenceDiagram
    participant U as User/Gate
    participant TH as text_humanizer.py
    participant LLM as AI Provider (Claude/GPT)

    U->>TH: run_humanizer_pass(manuscript)
    TH->>TH: detect_patterns()
    Note right of TH: Category 1-7 Detection
    TH->>LLM: Pass 1: "Remove AI Patterns" (using issues list)
    LLM-->>TH: Draft V2
    TH->>LLM: Pass 2: "Self-Critique & Specificity Injection"
    Note right of LLM: "Which parts still feel like AI?"
    LLM-->>TH: Final Humanized Text
    TH->>U: Save to 04_editing/copyedit_report.md
```
**Sources:** [references/humanizer-guide.md:15-30](), [scripts/text_humanizer.py:230-275]()

---

## Integration with the Quality Gate

The Humanizer is a mandatory step in the `ChapterGateCheck`. A chapter cannot be marked as `publish_ready.md` if it exceeds the threshold for AI-pattern density.

1.  **Detection Trigger**: During the `/继续写` (continue-write) command, `novel_flow_executor.py` triggers the gate check.
2.  **Report Generation**: `chapter_gate_check.py` calls `text_humanizer.py` to produce the `copyedit_report.md`.
3.  **Threshold Enforcement**: If the count of "Weak Adverbs" or "AI Vocab" exceeds the `QualityConfig` limits, the gate fails.
4.  **Auto-Repair**: The `gate_repair_plan.py` uses the humanizer prompt to automatically attempt a fix before requiring human intervention.

**Sources:** [scripts/chapter_gate_check.py:120-145](), [scripts/novel_flow_executor.py:450-480](), [references/humanizer-guide.md:135-149]()

### Threshold Examples (Configured in `config.py`)
| Metric | Warning Threshold | Failure Threshold |
| :--- | :--- | :--- |
| AI Vocab Count | > 5 per 1k words | > 10 per 1k words |
| Weak Adverb Density | > 3 per 1k words | > 8 per 1k words |
| Triple Parallelism | > 2 per chapter | > 5 per chapter |

**Sources:** [scripts/text_humanizer.py:45-60](), [scripts/config.py:80-95]()

---

# Page: Quality Gate System

# Quality Gate System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- novel-creator.md
- references/gate-artifacts-spec.md
- scripts/chapter_gate_check.py
- scripts/gate_repair_plan.py

</details>



The Quality Gate System is a five-step validation pipeline designed to transform abstract protocol constraints into executable "hard checks." It ensures that every chapter produced by the AI meets structural, stylistic, and narrative consistency requirements before being marked as publish-ready. This system prevents "thought pollution" and prevents AI hallucinations from propagating into the long-term memory of the novel.

### System Architecture Overview

The gate operates by verifying the existence and content of specific "artifacts" generated during the editing phase. These artifacts are stored in a chapter-specific directory under `04_editing/gate_artifacts/<chapter_id>/` [references/gate-artifacts-spec.md:3-4]().

**Gate Execution Workflow:**
1.  **Artifact Generation**: Commands like `/更新记忆`, `/检查一致性`, and `/校稿` generate Markdown reports [references/gate-artifacts-spec.md:18-21]().
2.  **Hard Validation**: `chapter_gate_check.py` validates file existence, timestamps, and specific quality metrics (e.g., paragraph uniqueness) [scripts/chapter_gate_check.py:31-39]().
3.  **Result Persistence**: A `gate_result.json` is produced, summarizing failures or confirming a "Pass" status [scripts/chapter_gate_check.py:221-222]().
4.  **Repair (Optional)**: If the gate fails, `gate_repair_plan.py` maps specific failures to a recovery roadmap [scripts/gate_repair_plan.py:23-78]().

### Code-to-Entity Mapping: Validation Logic

The following diagram illustrates how the natural language requirements for "Quality" are mapped to specific Python functions and file system entities.

**Quality Gate Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Requirements"
        R1["Storage Policy"]
        R2["Artifact Completeness"]
        R3["Narrative Pacing"]
        R4["Text Quality"]
    end

    subgraph "Code Entity Space (scripts/chapter_gate_check.py)"
        F1["check_chapter_storage()"]
        F2["required_artifacts()"]
        F3["check_pacing_review()"]
        F4["check_quality_report()"]
    end

    subgraph "File System (04_editing/)"
        A1["03_manuscript/*.md"]
        A2["memory_update.md"]
        A3["pacing_review.md"]
        A4["quality_report.md"]
    end

    R1 --> F1
    R2 --> F2
    R3 --> F3
    R4 --> F4

    F1 -.->|Validates| A1
    F2 -.->|Checks| A2
    F3 -.->|Parses| A3
    F4 -.->|Analyzes| A4
```
**Sources:** [scripts/chapter_gate_check.py:31-145](), [references/gate-artifacts-spec.md:6-12]()

---

## 4.1 Chapter Gate Check
The core validator, `chapter_gate_check.py`, enforces the "Hard Gate." It does not just check for file existence; it performs temporal validation to ensure artifacts were generated *after* the latest chapter edit [scripts/chapter_gate_check.py:73-74](). It also extracts quantitative metrics from `quality_report.md`, such as:
*   **Paragraph Unique Ratio**: Must be ≥ 0.85 to prevent AI repetitive phrasing [scripts/chapter_gate_check.py:102-103]().
*   **Max Duplicate Paragraph Repeat**: Must be ≤ 2 [scripts/chapter_gate_check.py:113-114]().

For details, see [Chapter Gate Check](#4.1).

**Sources:** [scripts/chapter_gate_check.py:1-128]()

---

## 4.2 Gate Repair & Auto-Fix
When a chapter fails the gate, the system provides a structured recovery path via `gate_repair_plan.py`. This script maps failure strings (e.g., "memory_update missing") to specific CLI commands required to fix the state [scripts/gate_repair_plan.py:38-42](). The `novel_flow_executor.py` also includes an `auto_fix_after_gate_failure` function to handle common structural errors like "Misplaced Chapters" found in the `02_knowledge_base` directory [scripts/chapter_gate_check.py:55-64]().

For details, see [Gate Repair & Auto-Fix](#4.2).

**Sources:** [scripts/gate_repair_plan.py:23-78](), [scripts/chapter_gate_check.py:55-64]()

---

## 4.3 Anti-Resolution Guard & Pacing Tracker
To prevent the AI from rushing the plot or resolving conflicts prematurely, the gate integrates with `anti_resolution_guard.py` and `pacing_tracker.py`. These components enforce "A/B/C Quotas":
*   **A**: Main conflict progression.
*   **B**: Key relationship shifts.
*   **C**: Core secret reveals.

Triggering more than one of these in a single chapter (outside of a climax) results in a pacing violation [scripts/chapter_gate_check.py:159-160](). The gate check script generates a `pacing_review.md` artifact that summarizes these tier-based constraints [scripts/chapter_gate_check.py:175-201]().

For details, see [Anti-Resolution Guard & Pacing Tracker](#4.3).

**Sources:** [scripts/chapter_gate_check.py:129-201]()

---

### Code-to-Entity Mapping: Repair Workflow

The repair system bridges the gap between a "Failed Gate" state and the "Publish-Ready" state by generating a `repair_plan.md`.

**Repair Pipeline Architecture**
```mermaid
graph LR
    subgraph "Failure Detection"
        JSON["gate_result.json"]
    end

    subgraph "Repair Logic (scripts/gate_repair_plan.py)"
        MAP["map_failure_to_steps()"]
        GEN["Generate repair_plan.md"]
    end

    subgraph "User/Executor Action"
        CMD1["/修复本章"]
        CMD2["Manual Correction"]
    end

    JSON --> MAP
    MAP --> GEN
    GEN --> CMD1
    CMD1 --> CMD2
    CMD2 -->|Re-run| JSON
```
**Sources:** [scripts/gate_repair_plan.py:23-146](), [references/gate-artifacts-spec.md:14-16]()

---

# Page: Chapter Gate Check

# Chapter Gate Check

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/chapter_gate_check.py

</details>



The `chapter_gate_check.py` script serves as the primary automated validator within the **Quality Gate System**. Its purpose is to transform protocol constraints into executable "hard checks," ensuring that no chapter is marked as finished until all required editorial artifacts exist, are temporally valid, and meet specific quality metrics. It acts as the final guardrail before a chapter is integrated into the permanent manuscript and memory.

## 1. Required Artifacts & Validation Logic

Every chapter must produce a set of six mandatory markdown artifacts located in the chapter's specific gate directory (e.g., `03_manuscript/volume_1/chapter_001_gate/`). The script verifies these files for existence, minimum size, and temporal consistency.

### Artifact Definitions
| Artifact File | Purpose | Validation Logic |
| :--- | :--- | :--- |
| `memory_update.md` | Incremental updates for character/world trackers. | Existence and size check. |
| `consistency_report.md` | Verification against RAG and Knowledge Graph. | Existence and size check. |
| `style_calibration.md` | Check for adherence to the style fingerprint. | Existence and size check. |
| `copyedit_report.md` | Results of the de-AI and grammar pass. | Existence and size check. |
| `publish_ready.md` | Final sign-off from the Chief Editor agent. | Must contain "PASS", "通过", or "可发布". |
| `quality_report.md` | Statistical quality metrics (duplication, etc.). | Must contain "通过：True" and meet ratio thresholds. |

### Temporal Validation
To prevent "stale" gate results (where a user edits the chapter text but forgets to re-run the gate), the script compares the `mtime` (modification time) of the gate artifacts against the `mtime` of the chapter manuscript file. If any artifact is older than the manuscript, the gate fails with a "stale process" error.

Sources: [scripts/chapter_gate_check.py:31-39](), [scripts/chapter_gate_check.py:67-75](), [scripts/chapter_gate_check.py:78-83]()

## 2. Quality Metrics & Duplicate Detection

The gate performs deep inspection of the `quality_report.md` to enforce linguistic variety and prevent AI "looping" or "hallucinated repetition."

*   **Paragraph Unique Ratio:** Calculated as `unique_paragraphs / total_paragraphs`. The gate enforces a minimum threshold of **0.85 (85%)**.
*   **Max Duplicate Paragraph Repeat:** Tracks the highest frequency of any single paragraph string. The gate enforces a maximum limit of **2** (i.e., no paragraph may appear more than twice).

### Data Flow: Quality Check
The following diagram illustrates how the `chapter_gate_check.py` script bridges the natural language reports generated by agents into structured boolean results.

```mermaid
graph TD
    subgraph "Natural Language Space (Markdown Reports)"
        QR["quality_report.md"]
        PR["publish_ready.md"]
        PC["pacing_review.md"]
    end

    subgraph "Code Entity Space (chapter_gate_check.py)"
        CQR["check_quality_report()"]
        CPR["check_publish_ready()"]
        CPV["check_pacing_review()"]
        MAIN["main()"]
    end

    QR -->|Regex Extraction| CQR
    PR -->|Keyword Search| CPR
    PC -->|Status Parsing| CPV

    CQR -->|bool| MAIN
    CPR -->|bool| MAIN
    CPV -->|bool| MAIN

    MAIN -->|Write| GSO["gate_result.json"]
```
Sources: [scripts/chapter_gate_check.py:86-126](), [scripts/chapter_gate_check.py:129-145]()

## 3. Temporal & Spatial Integrity

The script enforces strict directory conventions to prevent "file pollution" and ensure the RAG system indexes the correct files.

1.  **Storage Check:** Chapters must reside within the `03_manuscript/` directory and have a `.md` extension.
2.  **Misplaced Chapter Detection:** The function `find_misplaced_chapters` scans `02_knowledge_base/` for files matching the pattern `^第\d+章.*\.md$`. If a manuscript file is accidentally saved in the knowledge base, the gate triggers a failure to prevent RAG pollution.

```mermaid
sequenceDiagram
    participant S as chapter_gate_check.py
    participant FS as File System
    participant CM as check_chapter_storage()
    participant FMC as find_misplaced_chapters()

    S->>CM: Validate path for chapter_001.md
    CM->>FS: check relative_to(project_root)
    alt Path starts with 03_manuscript/
        CM-->>S: Success
    else Path elsewhere
        CM-->>S: Failure ("Chapter must be in 03_manuscript/")
    end

    S->>FMC: Scan 02_knowledge_base/
    FMC->>FS: rglob("*.md")
    FS-->>FMC: Found "第5章_测试.md"
    FMC-->>S: Return List[BadFiles]
```
Sources: [scripts/chapter_gate_check.py:42-52](), [scripts/chapter_gate_check.py:55-64]()

## 4. Pacing & Anti-Resolution Integration

In automated writing modes, `chapter_gate_check.py` acts as a proxy for the `pacing_tracker.py` and `anti_resolution_guard.py`. It generates a `pacing_review.md` artifact based on technical metrics if a semantic review hasn't been performed.

### A/B/C Quota Enforcement
The gate checks for "Anti-Resolution" violations. A chapter is flagged if it triggers two or more of the following "High Impact" events simultaneously:
*   **A (Main Conflict Advancement):** Significant plot progression.
*   **B (Major Relationship Upgrade):** Decisive character dynamic shifts.
*   **C (Core Secret Reveal):** Complete disclosure of a central mystery.

Simultaneous triggering of these quotas is considered "pacing collapse" and results in a gate failure.

Sources: [scripts/chapter_gate_check.py:148-173](), [scripts/chapter_gate_check.py:184-188]()

## 5. Output Schema: gate_result.json

Upon completion, the script can emit a `gate_result.json` file. This file is used by the `novel_flow_executor.py` to decide whether to proceed to the next chapter or trigger the `gate_repair_plan.py`.

### Schema Structure
| Field | Type | Description |
| :--- | :--- | :--- |
| `passed` | boolean | Global status of the gate. |
| `chapter_id` | string | Extracted chapter identifier. |
| `artifacts` | object | Dictionary of per-file status (exists, size, mtime). |
| `quality_metrics` | object | Parsed values for `unique_ratio` and `max_repeat`. |
| `pacing` | object | Results from the pacing tier and quota check. |
| `errors` | list | Detailed strings explaining every failure point. |

Sources: [scripts/chapter_gate_check.py:204-207](), [scripts/chapter_gate_check.py:210-226]()

---

# Page: Gate Repair & Auto-Fix

# Gate Repair & Auto-Fix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- novel-creator.md
- references/gate-artifacts-spec.md
- scripts/gate_repair_plan.py

</details>



The Gate Repair & Auto-Fix system provides a structured recovery mechanism when a chapter fails the quality gate checks. It bridges the gap between the static validation performed by `chapter_gate_check.py` and the active remediation required to move a chapter into a "publish-ready" state. This subsystem includes automated file relocation, targeted quality improvements via the humanizer, and the generation of human-readable repair plans.

### Overview of the Repair Workflow

When a chapter fails the gate, the system identifies specific failure modes (missing artifacts, misplaced files, or quality deficits) and maps them to a set of remediation steps. This process is triggered either manually via the `/修复本章` command or automatically during the `/一键写书` (auto-write) loop.

#### Logic Flow: Gate Failure to Repair
The following diagram illustrates how the system transitions from a failed gate check to a repair plan and subsequent auto-fix.

**Figure 1: Gate Failure Recovery Logic**
```mermaid
graph TD
    subgraph "Validation Phase"
        A["chapter_gate_check.py"] -- "writes" --> B["gate_result.json"]
    end

    subgraph "Repair Planning"
        B -- "read by" --> C["gate_repair_plan.py"]
        C -- "executes" --> D["map_failure_to_steps()"]
        D -- "outputs" --> E["repair_plan.md"]
    end

    subgraph "Auto-Fix Execution"
        E -- "triggers" --> F["auto_fix_after_gate_failure()"]
        F -- "Action 1" --> G["Relocate Chapter"]
        F -- "Action 2" --> H["Run Humanizer Pass"]
        F -- "Action 3" --> I["Re-run Gate Check"]
    end

    I -- "success" --> J["Proceed to next chapter"]
    I -- "fail" --> K["Human Intervention Required"]
```
**Sources:** [scripts/gate_repair_plan.py:4-22](), [references/gate-artifacts-spec.md:14-23]()

---

### Failure-to-Repair Mapping

The `gate_repair_plan.py` script is responsible for analyzing the `failures` list within `gate_result.json` and generating a sequence of corrective actions. It uses a mapping logic to ensure that the user (or the auto-writer) performs the minimum necessary steps to clear the gate.

| Failure Key (Substring) | Remediation Step |
| :--- | :--- |
| `chapter_storage_policy` | Move file to `03_manuscript/` and ensure `.md` extension. |
| `knowledge_base_contains_chapter_files` | Remove misplaced chapter files from `02_knowledge_base/`. |
| `memory_update` | Re-run `/更新记忆` and complete `memory_update.md`. |
| `consistency_report` | Re-run `/检查一致性` and resolve plot conflicts. |
| `style_calibration` | Re-run `/风格校准` to update style metrics. |
| `copyedit_report` | Re-run `/校稿` to generate the editing report. |
| `publish_ready` | Re-run `/校稿` and ensure "PASS" keyword is present. |

**Sources:** [scripts/gate_repair_plan.py:23-78]()

---

### Automated Fixes in the Executor

The `novel_flow_executor.py` contains the `auto_fix_after_gate_failure` function, which attempts to resolve common issues without human intervention. This is critical for the fully autonomous writing mode.

#### 1. Misplaced Chapter Relocation
The gate enforces strict directory separation. If a chapter file is detected in `02_knowledge_base/` or outside `03_manuscript/`, the auto-fix logic identifies the file and moves it to the correct canonical path.

#### 2. Targeted Quality Fixes (Humanizer Integration)
If the gate fails due to low quality scores (e.g., high "AI-flavor" or paragraph repetition), the executor invokes `text_humanizer.py`.
- **Pass 1:** De-AI processing to remove formal registers and clichéd conclusions.
- **Pass 2:** Polishing to improve sentence variety and dialogue flow.

#### 3. Command-Line Workflow (`/修复本章`)
The `/修复本章` command is a high-level wrapper that orchestrates the following:
1. Calls `gate_repair_plan.py` to generate `repair_plan.md` [references/gate-artifacts-spec.md:15-15]().
2. Displays the "Shortest Path" to repair to the user [scripts/gate_repair_plan.py:161-163]().
3. If in auto-mode, it executes the remediation commands sequentially.

**Sources:** [scripts/gate_repair_plan.py:101-188](), [references/gate-artifacts-spec.md:25-31]()

---

### Implementation Details: `gate_repair_plan.py`

The script functions as a standalone utility that can be called via CLI. It resolves chapter paths and generates both a JSON summary and a Markdown report.

- **`resolve_chapter`**: Normalizes absolute and relative paths to ensure the script finds the correct `04_editing/gate_artifacts/` directory [scripts/gate_repair_plan.py:16-20]().
- **`dedupe_steps`**: Ensures that if multiple failures require the same fix (e.g., re-running the gate), the step is only listed once [scripts/gate_repair_plan.py:81-89]().
- **`main` execution**:
    1. Loads `gate_result.json` from the artifact directory [scripts/gate_repair_plan.py:129-130]().
    2. Checks the `passed` boolean. If `True`, it exits gracefully [scripts/gate_repair_plan.py:136-140]().
    3. If `False`, it iterates through `failures`, maps them to steps, and writes `repair_plan.md` [scripts/gate_repair_plan.py:141-170]().

**Figure 2: Data Flow and Entity Association**
```mermaid
classDiagram
    class GateResult {
        +bool passed
        +list failures
        +datetime check_time
    }
    class RepairPlanGenerator {
        +resolve_chapter(path)
        +map_failure_to_steps(failure_str)
        +main()
    }
    class RepairPlanMD {
        +GeneratedTime
        +FailureItems
        +ShortestPathSteps
        +SuggestedCommands
    }

    GateResult --|> RepairPlanGenerator : "input (gate_result.json)"
    RepairPlanGenerator --|> RepairPlanMD : "output (repair_plan.md)"
    
    note for RepairPlanGenerator "Defined in scripts/gate_repair_plan.py"
    note for GateResult "Generated by scripts/chapter_gate_check.py"
```
**Sources:** [scripts/gate_repair_plan.py:101-188](), [references/gate-artifacts-spec.md:1-12]()

### Artifact Specifications
The repair process is not complete until the `repair_plan.md` is generated and the corresponding gate artifacts are updated. A successful repair must result in a `gate_result.json` where `passed` is `true`.

**Required Artifacts for Repair:**
- `repair_plan.md`: Located in `04_editing/gate_artifacts/<chapter_id>/` [references/gate-artifacts-spec.md:4-15]().
- Updated `publish_ready.md`: Must contain keywords like `可发布`, `通过`, or `PASS` [references/gate-artifacts-spec.md:28-28]().

**Sources:** [references/gate-artifacts-spec.md:25-31](), [scripts/gate_repair_plan.py:69-73]()

---

# Page: Anti-Resolution Guard & Pacing Tracker

# Anti-Resolution Guard & Pacing Tracker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/anti-resolution-cooldown-spec.md
- references/outline-anchor-quota-spec.md
- scripts/anti_resolution_guard.py
- scripts/event_matrix_scheduler.py
- scripts/pacing_tracker.py

</details>



The **Anti-Resolution Guard** and **Pacing Tracker** are specialized validation subsystems designed to counteract common AI writing tendencies, such as premature plot resolution and repetitive pacing. These tools ensure that long-form narratives maintain suspense and adhere to "Iron Law" pacing constraints.

## 1. Anti-Resolution Guard

The Anti-Resolution Guard (`anti_resolution_guard.py`) prevents the AI from prematurely closing core plot threads or failing to provide hooks for subsequent chapters. It acts as a "reverse brake" during the quality gate process.

### Core Mechanisms

*   **Tail Suspense Check**: Inspects the last 200 characters of a chapter for suspense keywords (e.g., "?", "suddenly", "who would have thought") to ensure every chapter ends with a hook [scripts/anti_resolution_guard.py:33-42, 99-107]().
*   **Resolution Signal Detection**: Scans for phrases indicating finality (e.g., "finally solved", "all problems resolved") which are forbidden in non-finale chapters [scripts/anti_resolution_guard.py:44-49, 110-117]().
*   **Forbidden Reveal Enforcement**: Cross-references the text against `forbidden_reveals` defined in `outline_anchors.json` to prevent accidental spoilers [scripts/anti_resolution_guard.py:80-87, 120-126]().
*   **A/B/C Quota Enforcement**: Enforces the "Iron Law" that a single chapter should only trigger one major advancement type [scripts/anti_resolution_guard.py:51-71, 129-153]():
    *   **A**: Substantial plot progression (e.g., "major breakthrough").
    *   **B**: Decisive relationship upgrade (e.g., "declared war", "confessed").
    *   **C**: Core secret revelation (e.g., "truth revealed").

### Implementation Flow

The following diagram shows how `anti_resolution_guard.py` interfaces with memory files to validate a chapter.

**Anti-Resolution Validation Flow**
```mermaid
graph TD
    subgraph "Input Data"
        CH_TEXT["Chapter Text"]
        ANCHORS["outline_anchors.json"]
    end

    subgraph "anti_resolution_guard.py"
        CMD_CHECK["cmd_check()"]
        EXTRACT_CORE["_extract_core_conflicts()"]
        CHECK_TAIL["_check_tail_suspense()"]
        CHECK_SIGNALS["_check_resolution_signals()"]
        CHECK_QUOTA["_check_quota_abc()"]
    end

    ANCHORS --> EXTRACT_CORE
    EXTRACT_CORE --> CMD_CHECK
    CH_TEXT --> CHECK_TAIL
    CH_TEXT --> CHECK_SIGNALS
    CH_TEXT --> CHECK_QUOTA
    
    CHECK_TAIL --> |"No hook"| WARN["Warning"]
    CHECK_SIGNALS --> |"High Risk"| ERR["Error (Gate Fail)"]
    CHECK_QUOTA --> |"Count > 1"| ERR
```
Sources: [scripts/anti_resolution_guard.py:158-216](), [references/anti-resolution-cooldown-spec.md:5-30]()

## 2. Pacing Tracker

The Pacing Tracker (`pacing_tracker.py`) maintains a historical record of "pacing tiers" (Slow, Medium, Fast) to ensure the novel adheres to volume-wide distribution rules.

### Pacing Tiers and Rules
The system categorizes chapters based on event types and enforces the following limits [scripts/pacing_tracker.py:29-48]():
*   **Fast Tier**: High tension/conflict. Limit: $\le 3$ per volume.
*   **Consecutive Fast**: Max 1 (cannot have two "Fast" chapters in a row).
*   **Slow Tier**: World-building/bonding. Minimum density: At least 1 slow chapter every 4 chapters.

### Tier Inference
If a tier is not explicitly provided, the system infers it from event types [scripts/pacing_tracker.py:106-124]():
*   `conflict_thrill` or `tension_escalation` $\rightarrow$ **Fast**.
*   `bond_deepening` or `world_painting` $\rightarrow$ **Slow**.
*   Mixed or others (e.g., `faction_building`) $\rightarrow$ **Medium**.

### Data Flow: Pacing Record & Check
The tracker persists state in `00_memory/pacing_history.json`.

**Pacing Tracking System**
```mermaid
graph LR
    subgraph "Storage"
        HISTORY_JSON["pacing_history.json"]
    end

    subgraph "pacing_tracker.py"
        RECORD["cmd_record()"]
        CHECK["cmd_check()"]
        INFER["infer_tier_from_event_types()"]
        REBUILD["_rebuild_volume_stats()"]
    end

    EVENT_TYPES["Event Types"] --> RECORD
    RECORD --> INFER
    INFER --> REBUILD
    REBUILD --> HISTORY_JSON
    
    HISTORY_JSON --> CHECK
    CHECK --> |"Exceeds max_fast"| FAIL["Gate Failure"]
```
Sources: [scripts/pacing_tracker.py:199-228, 230-265](), [scripts/pacing_tracker.py:63-78]()

## 3. Event Matrix Scheduler

The Event Matrix Scheduler (`event_matrix_scheduler.py`) manages the "cooldown" of specific plot devices to prevent repetitive "slapping" or "miracle" tropes.

### Event Cooldowns
Each event type has a specific cooldown period (measured in chapters) [scripts/event_matrix_scheduler.py:48-60]():
| Event Type | Label | Cooldown |
| :--- | :--- | :--- |
| `conflict_thrill` | 冲突爽点 | 2 Chapters |
| `bond_deepening` | 人物羁绊 | 1 Chapter |
| `faction_building` | 势力经营 | 2 Chapters |
| `world_painting` | 风土人情 | 3 Chapters |
| `tension_escalation` | 危机升级 | 2 Chapters |

### Logic and Recommendations
*   **Status Query**: `cmd_status` checks which event types are currently "available" based on the last used chapter [scripts/event_matrix_scheduler.py:158-184]().
*   **Recommendation**: `cmd_recommend` suggests event types for the next chapter, prioritizing those with the longest time since last use and enforcing the `max_consecutive_conflict` limit [scripts/event_matrix_scheduler.py:187-216]().

Sources: [scripts/event_matrix_scheduler.py:29-43, 102-105](), [references/anti-resolution-cooldown-spec.md:49-83]()

## 4. Integration with Quality Gate

Both the Anti-Resolution Guard and Pacing Tracker are invoked during the `continue-write` loop and the `chapter_gate_check.py` process. 

1.  **Pre-write**: `outline_anchor_manager.py` and `event_matrix_scheduler.py` inject constraints into the writing prompt [references/outline-anchor-quota-spec.md:45-55]().
2.  **Post-write**: `anti_resolution_guard.py check` and `pacing_tracker.py check` validate the draft.
3.  **Persistence**: If the gate passes, `pacing_tracker.py record` and `event_matrix_scheduler.py record` update the history [scripts/pacing_tracker.py:199-228](), [scripts/event_matrix_scheduler.py:230-255]().

Sources: [scripts/anti_resolution_guard.py:158-188](), [scripts/pacing_tracker.py:230-245]()

---

# Page: Memory & Consistency System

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

# Page: Memory Files & State Management

# Memory Files & State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 00_memory/chapter_summaries/recent.md
- 00_memory/character_tracker.md
- 00_memory/foreshadowing_tracker.md
- 00_memory/idea_seed.md
- 00_memory/million_word_blueprint.md
- 00_memory/next_chapter_task.md
- 00_memory/novel_findings.md
- 00_memory/novel_plan.md
- 00_memory/novel_state.md
- 00_memory/timeline.md
- 00_memory/world_state.md
- templates/novel_plan.template.md
- templates/novel_state.template.md

</details>



This section provides a technical reference for the `00_memory/` directory, which serves as the persistent state layer for the entire novel-creator-skill system. It explains the **Low Context Strategy**—a methodology designed to maintain long-term narrative consistency without overflowing LLM context windows—and details how state is synchronized after every chapter generation.

## Overview of the Memory System

The memory system is partitioned into three temporal layers:
1.  **Static/Long-Term (L3):** `novel_plan.md`, `million_word_blueprint.md`. These define the "North Star" of the project.
2.  **Dynamic/Mid-Term (L2):** `character_tracker.md`, `foreshadowing_tracker.md`, `world_state.md`, `timeline.md`. These track evolving entities and plot threads.
3.  **Immediate/Short-Term (L1):** `novel_state.md`, `chapter_summaries/recent.md`, `next_chapter_task.md`. These provide the direct context for the next 1-3 chapters.

### Data Flow: The Writing Loop

Every time the `/继续写` (continue-write) command is executed, the system follows a strict Read-Update-Write cycle:

Title: Memory Synchronization Flow
```mermaid
graph TD
    subgraph "Pre-Write: Context Extraction"
        A["novel_state.md"] --> E["ContextExtractor"]
        B["character_tracker.md"] --> E
        C["foreshadowing_tracker.md"] --> E
        D["novel_plan.md"] --> E
    end

    E --> F["PromptGenerator"]
    F --> G["NovelChapterWriter"]

    subgraph "Post-Write: State Update"
        G --> H["Chapter Gate Check"]
        H -- "Pass" --> I["Memory Update Pipeline"]
        I --> J["Update novel_state.md"]
        I --> K["Update character_tracker.md"]
        I --> L["Append timeline.md"]
        I --> M["Rotate chapter_summaries/recent.md"]
    end
```
**Sources:** [templates/novel_state.template.md:1-30](), [00_memory/novel_state.md:1-30]()

---

## Core Memory Files Reference

### 1. novel_plan.md (The Strategic Anchor)
This file is the "immutable" core of the novel. It prevents the AI from drifting away from the primary genre, core hook, and ultimate ending.
*   **Key Sections:** `## 核心设定` (Core Settings), `## 主线大纲` (Main Outline), `## 绝对规则` (Red Lines).
*   **Implementation:** Initialized via `templates/novel_plan.template.md` during the `/一键开书` process. It contains "Red Lines" [00_memory/novel_plan.md:30-34]() that the writer must never violate, such as power system scaling or character motivations.

### 2. novel_state.md (The Execution Pointer)
The most frequently accessed file, providing the current "cursor" position of the project.
*   **Fields:** `当前章节` (Current Chapter), `当前活跃剧情线` (Active Plot Threads), `最近5章摘要` (Recent 5-Chapter Summary).
*   **Role:** Acts as the primary input for the `ContextExtractor` to determine which sub-plots are currently active [00_memory/novel_state.md:11-12]().

### 3. character_tracker.md (Entity State)
Tracks the evolution of characters to prevent "memory loss" regarding their location, inventory, or physical state.
*   **Structure:** Divided into `## 主角` (Protagonist), `## 核心配角` (Core NPCs), and `## 已退场角色` (Archived Characters).
*   **Logic:** After a chapter is written, the system identifies which characters appeared and updates their `最近变化` (Recent Changes) [00_memory/character_tracker.md:15-16]().

### 4. foreshadowing_tracker.md (Logic Consistency)
A specialized ledger for managing narrative "Chekhov's Guns."
*   **ID System:** Uses `F{Volume}-{Index}` (e.g., `F1-001`) [00_memory/foreshadowing_tracker.md:4]().
*   **Status Tiers:**
    *   **🔴 Urgent:** Overdue foreshadowing that must be resolved immediately.
    *   **🟡 Active:** Planted but not yet reaped.
    *   **🟢 Long-term:** Cross-volume threads.
    *   **✅ Archived:** Successfully resolved [00_memory/foreshadowing_tracker.md:21-25]().

### 5. timeline.md (Temporal Integrity)
A chronological log of events to prevent time-travel paradoxes or inconsistent travel times.
*   **Format:** Tables mapping `故事时间` (Story Time) to `章节` (Chapter) and `影响` (Impact) [00_memory/timeline.md:15-17]().

---

## The Low Context Strategy

The system employs a "sliding window" approach to memory, ensuring the LLM is never overwhelmed by the total word count of a 1M+ word novel.

| Layer | File / Source | Retention Policy | Context Injection |
| :--- | :--- | :--- | :--- |
| **L1** | `recent.md` | Last 10 chapters | Full text summaries (300-500 words each) |
| **L2** | `mid_term.md` | Chapters 11-50 | Compressed 1-line bullet points |
| **L3** | `novel_plan.md` | Permanent | High-level goals and "Red Lines" |

### State Transition Logic
When `chapter_summaries/recent.md` exceeds 10 entries, the oldest entry is compressed and moved to `mid_term.md` [00_memory/chapter_summaries/recent.md:3-4](). This ensures the `ContextExtractor` only pulls the most relevant immediate history.

---

## Novel Findings & Error Prevention

`novel_findings.md` acts as a "Lessons Learned" log for the AI. It records consistency errors found during the **Quality Gate** phase and stores them so the `NovelChapterWriter` can avoid repeating them.

*   **Consistency Issues:** Maps specific chapters to problems and solutions [00_memory/novel_findings.md:5-8]().
*   **Style Deviations:** Records when the AI register becomes too formal or "AI-like" [00_memory/novel_findings.md:15-18]().

Title: Code Entity to Memory Mapping
```mermaid
classDiagram
    class "NovelFlowExecutor" {
        +execute_continue_write()
        +update_memory_after_write()
    }
    class "ContextExtractor" {
        +extract_active_state()
        +get_character_context()
    }
    class "MemoryFiles" {
        <<Folder: 00_memory/>>
        novel_state.md
        character_tracker.md
        foreshadowing_tracker.md
        novel_findings.md
    }

    "NovelFlowExecutor" --> "ContextExtractor" : "Uses"
    "ContextExtractor" ..> "MemoryFiles" : "Reads"
    "NovelFlowExecutor" ..> "MemoryFiles" : "Writes updates to"
```

**Sources:** [00_memory/novel_findings.md:1-22](), [00_memory/chapter_summaries/recent.md:1-21](), [00_memory/next_chapter_task.md:1-6]()

---

# Page: RAG Plot Retrieval System

# RAG Plot Retrieval System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 00_memory/retrieval/entity_chapter_map.json
- 00_memory/retrieval/flow_metrics.json
- 00_memory/retrieval/next_plot_context.md
- 00_memory/retrieval/query_cache.json
- 00_memory/retrieval/story_index.json
- references/rag-consistency-design.md
- scripts/benchmark_novel_flow.py
- scripts/plot_rag_retriever.py

</details>



The **RAG (Retrieval-Augmented Generation) Plot Retrieval System** is a lightweight, zero-dependency consistency layer designed to prevent "plot drift" in long-form fiction. By indexing previous chapters, character interactions, and plot milestones, it provides the LLM with relevant historical context before writing new scenes. This ensures that character motivations, unresolved foreshadowing, and specific world-building details remain consistent across hundreds of chapters.

### Core Objectives
*   **Contextual Recall**: Automatically suggest "which chapters to re-read" before writing new plot points [scripts/plot_rag_retriever.py:4-5]().
*   **Entity Tracking**: Map character appearances and relationship changes to specific chapter ranges [scripts/plot_rag_retriever.py:4-5]().
*   **Efficiency**: Use a two-stage retrieval process (coarse-filter + fine-rank) to avoid context window exhaustion [references/rag-consistency-design.md:18-19]().

---

## System Architecture & Data Flow

The system operates as a "pre-write" advisor. It analyzes the intended plot (the "Query"), retrieves relevant snippets from the manuscript and memory files, and generates a context advice file.

### Retrieval Pipeline Diagram
This diagram illustrates how a natural language query for a new chapter is transformed into a set of retrieved passages using code entities.

```mermaid
graph TD
    Query["Natural Language Query"] --> Trigger["analyze_query_trigger()"]
    
    subgraph "Indexing Phase (Incremental)"
        MS["03_manuscript/*.md"] --> Build["build_story_index()"]
        Build --> Meta["chapter_meta/*.meta.json"]
        Build --> Index["story_index.json"]
        Build --> EntityMap["entity_chapter_map.json"]
    end

    subgraph "Retrieval Phase"
        Trigger -- "should_trigger=True" --> Coarse["Coarse Filter (BM25/Token Overlap)"]
        Coarse --> Fine["Fine Rank (Multi-dimensional Scoring)"]
        Fine --> Snippets["extract_relation_snippets()"]
        Snippets --> Output["next_plot_context.md"]
    end

    Index -.-> Coarse
    EntityMap -.-> Snippets
    Meta -.-> Fine
```
**Sources:** [scripts/plot_rag_retriever.py:44-71](), [scripts/plot_rag_retriever.py:200-225](), [references/rag-consistency-design.md:28-32]()

---

## Key Components

### 1. The Tokenizer & BM25 Logic
The system uses a custom `Tokenizer` optimized for Chinese and English fiction. It generates 2-4 character n-grams for Chinese text and standard word tokens for English [scripts/plot_rag_retriever.py:31-33](). This allows for fuzzy matching of character names and plot keywords without requiring heavy embedding models.

### 2. Story Index & Metadata Sidecars
The retrieval engine relies on a structured index and individual chapter "sidecar" files:
*   **`story_index.json`**: The global registry containing chapter summaries, top keywords, and file paths [00_memory/retrieval/story_index.json:1-9]().
*   **`chapter_meta/*.meta.json`**: Per-chapter metadata including detected entities, events (from `TRIGGER_KEYWORDS`), locations, and conflict levels [scripts/plot_rag_retriever.py:200-218]().
*   **`entity_chapter_map.json`**: A reverse index mapping characters to the chapters where they appear [references/rag-consistency-design.md:30-30]().

### 3. Query Trigger Analysis
Not every writing task requires a full RAG search. The `analyze_query_trigger` function determines if retrieval is necessary based on:
*   **Entity Hits**: Presence of known character names from `character_tracker.md` [scripts/plot_rag_retriever.py:46-46]().
*   **Plot Keywords**: Presence of high-impact words (e.g., "conflict", "betrayal") [scripts/plot_rag_retriever.py:47-47]().
*   **Complexity**: Queries longer than 18 characters that aren't "light scenes" (daily life/transition) [scripts/plot_rag_retriever.py:49-51]().

**Sources:** [scripts/plot_rag_retriever.py:44-71](), [scripts/plot_rag_retriever.py:74-103]()

---

## Retrieval Implementation

### Two-Stage Retrieval Process
The system uses a sophisticated scoring mechanism to select the `Top-K` (default 4) most relevant chapters [references/rag-consistency-design.md:18-19]().

| Stage | Logic | Code Entity |
| :--- | :--- | :--- |
| **Coarse Filter** | Token overlap between query and chapter summaries/keywords. | `build_chapter_meta` / `story_index.json` |
| **Fine Rank** | Multi-factor scoring: token overlap, entity overlap, event overlap, recency bias, and conflict level bonus. | `00_memory/retrieval/query_cache.json` (saved results) |
| **Snippet Extraction** | Extracts specific 360-character passages around hit terms to avoid context overflow. | `split_passages` / `extract_relation_snippets` |

**Sources:** [scripts/plot_rag_retriever.py:149-171](), [scripts/plot_rag_retriever.py:106-146](), [00_memory/retrieval/query_cache.json:11-20]()

### Relationship Snippets
When a character is mentioned in the query, the system specifically looks for relationship-rich snippets in `character_tracker.md` or previous chapters to remind the LLM of the current status of that relationship [scripts/plot_rag_retriever.py:106-115]().

---

## Implementation Details: `plot_rag_retriever.py`

### Data Flow: Query to Context
This diagram maps the internal function calls during a retrieval operation.

```mermaid
sequenceDiagram
    participant CLI as novel_flow_executor
    participant RAG as plot_rag_retriever.py
    participant Cache as query_cache.json
    participant Index as story_index.json

    CLI->>RAG: search_plot(query)
    RAG->>RAG: normalize_query()
    RAG->>Cache: check_cache(query_hash)
    alt Cache Hit
        Cache-->>RAG: return cached_result
    else Cache Miss
        RAG->>RAG: analyze_query_trigger()
        RAG->>Index: load_docs()
        RAG->>RAG: score_chapters()
        RAG->>RAG: split_passages(Top-K)
        RAG->>Cache: update_cache()
    end
    RAG->>RAG: write_to_next_plot_context_md()
    RAG-->>CLI: return success
```
**Sources:** [scripts/plot_rag_retriever.py:40-41](), [references/rag-consistency-design.md:25-25](), [00_memory/retrieval/next_plot_context.md:1-5]()

### Key Functions
*   `build_chapter_meta()`: Generates the metadata sidecar for a chapter, including n-grams and entity extraction [scripts/plot_rag_retriever.py:200-220]().
*   `extract_location_candidates()`: Uses regex to identify setting-related keywords (e.g., "Station", "City", "Bridge") [scripts/plot_rag_retriever.py:174-185]().
*   `infer_conflict_level()`: Categorizes chapters into `high`, `medium`, or `low` conflict based on keyword density [scripts/plot_rag_retriever.py:187-198]().
*   `split_passages()`: Breaks long chapters into chunks (max 360 chars) to ensure the LLM receives precise context rather than "wall of text" [scripts/plot_rag_retriever.py:149-171]().

---

## Operational Workflow

1.  **Incremental Update**: After every chapter is written, the system runs an incremental index update to include the new content in `story_index.json` [references/rag-consistency-design.md:20-20]().
2.  **Pre-Write Retrieval**: Before the `continue-write` command generates a new chapter, it triggers a search.
3.  **Context Injection**: The results are written to `00_memory/retrieval/next_plot_context.md`. This file is then read by the `NovelChapterWriter` as part of the system prompt [references/rag-consistency-design.md:24-24]().
4.  **Caching**: To improve performance, identical queries against the same index version are served from `query_cache.json` [00_memory/retrieval/query_cache.json:3-8]().

**Sources:** [references/rag-consistency-design.md:34-39](), [scripts/benchmark_novel_flow.py:82-90]()

---

# Page: Story Knowledge Graph

# Story Knowledge Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/story-graph-schema.md
- scripts/story_graph_builder.py
- scripts/story_graph_updater.py

</details>



The Story Knowledge Graph is a structured consistency layer designed to maintain long-term coherence in novels exceeding millions of words. By transitioning from flat memory files to a formal graph structure (nodes and edges), the system enables machine-verifiable consistency checks for characters, locations, factions, and plot threads [references/story-graph-schema.md:5-8]().

## Core Architecture

The graph is persisted as a JSON file located at `00_memory/story_graph.json` [references/story-graph-schema.md:13-15](). It consists of three primary collections: nodes, edges, and a chronological timeline [references/story-graph-schema.md:16-23]().

### Node Types
The system enforces strict typing for all story entities to ensure metadata consistency [scripts/story_graph_builder.py:29-32]().

| Type | Description | Key Attributes |
| :--- | :--- | :--- |
| `character` | Individuals in the story | name, role, traits, status, power_level |
| `location` | Physical settings | name, region, description |
| `faction` | Organizations or groups | purpose, leader, members |
| `item` | Significant objects | owner, significance |
| `event` | Plot milestones | chapter, participants, outcome |
| `foreshadow` | Suspense/Plot seeds | status (planted/recalled/expired), target_chapter |
| `worldrule` | Metaphysical/Social laws | description, constraints |
| `power_system`| Progression mechanics | levels, rules |

Sources: [references/story-graph-schema.md:27-36](), [scripts/story_graph_builder.py:29-32]()

### Edge Types
Edges define the relationships between nodes, allowing the system to map the social and causal web of the novel [scripts/story_graph_builder.py:34-37]().

*   **Social:** `ally`, `enemy`, `mentor`, `subordinate`, `romantic`.
*   **Structural:** `belongs_to` (Character → Faction), `located_at` (Character/Event → Location).
*   **Narrative:** `triggers` (Event → Event), `foreshadows` (Foreshadow → Event), `owns` (Character → Item).

Sources: [references/story-graph-schema.md:58-72](), [scripts/story_graph_builder.py:34-37]()

## Implementation: Builder and Updater

The graph is managed by two primary scripts: `story_graph_builder.py` for structural operations and `story_graph_updater.py` for automated extraction during the writing loop.

### Story Graph Builder (`story_graph_builder.py`)
This script handles the CRUD (Create, Read, Update, Delete) operations and graph exports.
*   **`cmd_init`**: Initializes an empty graph with versioning and timestamps [scripts/story_graph_builder.py:112-129]().
*   **`cmd_add_node`**: Validates node types and generates unique IDs using `slugify(name)` [scripts/story_graph_builder.py:132-160]().
*   **`cmd_export`**: Generates a Mermaid.js representation of the graph for human visualization [scripts/story_graph_builder.py:9-10]().

### Story Graph Updater (`story_graph_updater.py`)
Integrated into the Quality Gate (Step 5), this script scans finished chapters to suggest graph updates [scripts/story_graph_updater.py:2-10]().
*   **`cmd_extract`**: Uses heuristic scanning to detect character status changes (death/injury), new events, and potential foreshadowing signals [scripts/story_graph_updater.py:201-230]().
*   **`_scan_status_changes`**: Searches for keywords like "died" or "wounded" within a 50-character window of known character names [scripts/story_graph_updater.py:84-134]().
*   **`cmd_apply`**: Batch executes the extracted suggestions by invoking the builder's logic [scripts/story_graph_updater.py:13]().

Sources: [scripts/story_graph_builder.py:1-160](), [scripts/story_graph_updater.py:1-230]()

## Data Flow: From Text to Graph Entity

This diagram illustrates how natural language prose is transformed into structured graph updates during the automated writing workflow.

**Prose to Entity Transformation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Chapter Text (.md)"] -- "read_text()" --> B["Prose Content"]
        B -- "Keyword Scanning" --> C["'Character A died'"]
    end

    subgraph "Code Entity Space (story_graph_updater.py)"
        D["cmd_extract()"]
        E["_scan_status_changes()"]
        F["Update Suggestion (JSON)"]
    end

    subgraph "Storage Space (story_graph.json)"
        G["node: character_a"]
        H["attr: status='dead'"]
    end

    B --> D
    D --> E
    E --> F
    F -- "cmd_apply()" --> G
    G --> H
```
Sources: [scripts/story_graph_updater.py:84-134](), [scripts/story_graph_updater.py:201-230](), [references/story-graph-schema.md:105-110]()

## Advanced Features

### Cascade Updates
When the outline is revised (`revise-outline`), the system performs a **Cascade Analysis**.
1.  **Marking**: Affected nodes and edges are tagged based on the revision scope [references/story-graph-schema.md:114]().
2.  **Impact Calculation**: The system calculates the "degrees of separation" to identify secondary entities impacted by the change [references/story-graph-schema.md:115]().
3.  **Reporting**: A cascade report is generated for user confirmation before bulk updates are applied [references/story-graph-schema.md:116-117]().

### Mermaid Export
The system can visualize the story web using the `export` subcommand.

**System Component Mapping**
```mermaid
graph LR
    subgraph "CLI Entry Points"
        CLI1["/一键开书"] -- "calls" --> B1["cmd_init"]
        CLI2["/检查一致性"] -- "calls" --> B2["cmd_extract"]
    end

    subgraph "Logic Layer (story_graph_builder.py)"
        B1["cmd_init"]
        B3["cmd_add_node"]
        B4["cmd_export"]
    end

    subgraph "Persistence"
        JSON["story_graph.json"]
        MMD["story_graph.mmd"]
    end

    B1 --> JSON
    B3 --> JSON
    JSON --> B4
    B4 --> MMD
```
Sources: [scripts/story_graph_builder.py:112-160](), [scripts/story_graph_updater.py:11-16](), [references/story-graph-schema.md:127-144]()

### Consistency Validation
Integrated into the Quality Gate, the `validate` command checks for:
*   **Temporal Logic**: Characters cannot participate in events after their `death_chapter` [references/story-graph-schema.md:110]().
*   **Spatial Logic**: Validates character movement between locations to prevent "teleportation" [references/story-graph-schema.md:123]().
*   **Foreshadowing**: Tracks "active" foreshadowing nodes and flags those that exceed their `target_chapter` without being recalled [references/story-graph-schema.md:124]().

Sources: [references/story-graph-schema.md:119-126](), [scripts/story_graph_builder.py:10]()

---

# Page: Outline Anchor Manager

# Outline Anchor Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 00_memory/million_word_blueprint.md
- references/outline-anchor-quota-spec.md
- scripts/outline_anchor_manager.py

</details>



The Outline Anchor Manager is a specialized subsystem designed to solve the "Global Vision Gap" in LLM-driven novel writing. AI models often tend to treat long-term plot arcs as short-term tasks, prematurely resolving conflicts or revealing major secrets in early chapters. The `outline_anchor_manager.py` script mitigates this by maintaining a persistent "progress bar" and injecting strict narrative constraints into the writing prompt.

[scripts/outline_anchor_manager.py:2-9]()
[references/outline-anchor-quota-spec.md:5-7]()

## Core Logic and Data Structure

The system tracks progress through a JSON-based anchor file located at `00_memory/outline_anchors.json`. This file acts as the single source of truth for the novel's structural state, mapping the current chapter to specific volume-level constraints.

### The Anchor Schema
The `outline_anchors.json` file contains:
- **Global Metadata**: Total targeted chapters, total volumes, and current progress percentage.
- **Volume Map**: An array of volume objects, each defining a `chapter_range`, `core_conflict`, and `must_not_reveal` list.
- **Current Node**: A dynamic object representing the specific constraints for the chapter currently being written.

[references/outline-anchor-quota-spec.md:15-43]()

### Constraint Injection
Before a chapter is written, the system generates a "Constraint Prompt" which includes:
- **Allowed Plot Range**: Defines which specific conflicts from the current volume are eligible for advancement.
- **Forbidden Reveals**: A list of secrets (e.g., "Ultimate Boss Identity") that the AI is strictly prohibited from mentioning.
- **Mandatory Tension**: A requirement to leave at least one conflict unresolved to ensure narrative momentum (hooking).

[references/outline-anchor-quota-spec.md:47-55]()
[scripts/outline_anchor_manager.py:147-158]()

## System Integration Diagram

The following diagram illustrates how the `outline_anchor_manager.py` bridges the high-level plan in `novel_plan.md` to the specific execution prompts used by the writing agents.

**Outline Anchor Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NP["novel_plan.md"]
    end

    subgraph "Code Entity Space: outline_anchor_manager.py"
        INIT["cmd_init()"]
        PARSE["_parse_volumes()"]
        CHECK["cmd_check()"]
        ADVANCE["cmd_advance()"]
        BUILD["_build_current_node()"]
    end

    subgraph "Persistence & Injection"
        OAJ["00_memory/outline_anchors.json"]
        PROMPT["Constraint Prompt Injection"]
    end

    NP -->|Reads| INIT
    INIT --> PARSE
    PARSE -->|Generates JSON| OAJ
    OAJ -->|Loads| CHECK
    CHECK --> BUILD
    BUILD -->|Outputs| PROMPT
    ADVANCE -->|Updates current_chapter| OAJ
```
Sources: [scripts/outline_anchor_manager.py:171-208](), [scripts/outline_anchor_manager.py:82-132](), [references/outline-anchor-quota-spec.md:15-43]()

## Subcommands and Workflow

The manager provides four primary operations to maintain the narrative "guardrails" throughout the project lifecycle.

| Subcommand | Function | Trigger Timing |
| :--- | :--- | :--- |
| `init` | Parses `novel_plan.md` to create the initial `outline_anchors.json`. | During `/一键开书` (one-click) initialization. |
| `check` | Generates the specific `allowed_plot_range` and `forbidden_reveals` for a chapter. | Immediately before calling the writing pipeline. |
| `advance` | Increments the `current_chapter` and updates the `current_node`. | After a chapter successfully passes the Quality Gate. |
| `recalculate` | Re-syncs all volume ranges and progress if the outline is changed. | During `/改纲续写` (revise-outline) operations. |

[scripts/outline_anchor_manager.py:4-9]()
[references/outline-anchor-quota-spec.md:67-72]()

## Initialization and Parsing

The `_parse_volumes` function uses regular expressions to extract structure from the human-readable `novel_plan.md`. It supports multiple formats, including Chinese numerals and explicit chapter ranges.

**Parsing Logic Flow**
```mermaid
flowchart TD
    START["_parse_volumes(plan_text)"] --> RE_MATCH{"Match _VOL_RE?"}
    RE_MATCH -- "Yes" --> EXTRACT["Extract Volume, Title, Conflict, Range"]
    RE_MATCH -- "No" --> SIMPLE_RE{"Match _VOL_SIMPLE_RE?"}
    
    SIMPLE_RE -- "Yes" --> CALC_RANGE["Distribute Chapters Evenly across Volumes"]
    SIMPLE_RE -- "No" --> FALLBACK["Default: 10 Volumes, 600 Chapters"]
    
    EXTRACT --> RETURN["Return List[Dict]"]
    CALC_RANGE --> RETURN
    FALLBACK --> RETURN
```
Sources: [scripts/outline_anchor_manager.py:82-132](), [scripts/outline_anchor_manager.py:71-80]()

### Handling Chinese Numerals
To ensure compatibility with Chinese-language plans, the manager includes a `_cn_to_int` utility that maps characters like "一" through "二十" to their integer equivalents, allowing the system to correctly identify "第一卷" (Volume 1) or "第十二卷" (Volume 12).

[scripts/outline_anchor_manager.py:28-41]()

## Anti-Resolution Guards

The `outline_anchor_manager.py` works in tandem with the Quality Gate to enforce "Anti-Resolution." If a chapter is found to have "over-stepped" its `allowed_plot_range` (e.g., resolving a conflict meant for Volume 3 in Volume 1), the `check` logic or the gate's `Anti-Resolution Guard` will trigger a failure, forcing a rewrite.

[references/outline-anchor-quota-spec.md:57-65]()
[scripts/outline_anchor_manager.py:155-157]()

Sources:
- `scripts/outline_anchor_manager.py`
- `references/outline-anchor-quota-spec.md`
- `00_memory/million_word_blueprint.md`

---

# Page: Long-Term Context Manager

# Long-Term Context Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/content_expansion_engine.py
- scripts/long_term_context_manager.py
- scripts/tests/test_long_term_context_manager.py

</details>



The Long-Term Context Manager is a core component designed to solve the problem of context loss and continuity drift in long-form novel generation. It implements a dynamic context windowing strategy that adjusts based on the story's progression stage, ensuring the LLM maintains a coherent grasp of character states, plot threads, and world rules over hundreds of chapters.

## Core Architecture

The system is encapsulated in the `LongTermContextManager` class, which orchestrates the retrieval and organization of historical story data into a structured format suitable for LLM consumption.

### Data Flow and Entity Mapping

The following diagram illustrates how the system bridges the gap between the physical file storage (00_memory, 03_manuscript) and the logical context objects used during the writing process.

**Diagram: Context Retrieval and Transformation Flow**
```mermaid
graph TD
    subgraph "Storage Space (Physical Files)"
        A["03_manuscript/chapter_*.md"]
        B["00_memory/retrieval/chapter_meta/*.json"]
        C["00_memory/character_tracker.md"]
        D["00_memory/world_state.md"]
    end

    subgraph "Code Entity Space (LongTermContextManager)"
        E["_get_recent_chapter_summaries()"]
        F["_get_character_states()"]
        G["_get_world_state()"]
        H["LongTermContext (Data Class)"]
    end

    subgraph "Natural Language Space (LLM Prompt)"
        I["Context Prompt"]
        J["Recent Summaries Section"]
        K["Character Status Section"]
    end

    A -.->|"Fallback if no meta"| E
    B -->|"Primary Source"| E
    C --> F
    D --> G

    E -->|"List[ChapterSummary]"| H
    F -->|"Dict[str, CharacterState]"| H
    G -->|"Dict[str, Any]"| H

    H -->|"build_context_prompt()"| I
    I --> J
    I --> K
```
Sources: [scripts/long_term_context_manager.py:66-94](), [scripts/long_term_context_manager.py:116-127]()

## Dynamic Context Windows

The manager employs a "Stage-Aware" windowing strategy. As a novel progresses, the complexity of the narrative usually increases, requiring a larger look-back window to maintain consistency.

| Stage | Chapter Range | Window Size (Chapters) | Description |
| :--- | :--- | :--- | :--- |
| `opening` | 1 - 10 | 3 | Focuses on immediate setup. |
| `rising` | 11 - 30 | 5 | Tracks early plot development. |
| `climax_building` | 31 - 50 | 7 | Manages increasing tension and subplots. |
| `sustaining` | 51+ | 10 | Maximum window for long-term stability. |

The window size is calculated via `_calculate_window_size(chapter_no)` [scripts/long_term_context_manager.py:137-142]().

## Key Components and Data Structures

### Data Classes
The system uses several specialized dataclasses to maintain structured memory:
*   **`ChapterSummary`**: Stores chapter metadata, key events, and character changes [scripts/long_term_context_manager.py:24-32]().
*   **`CharacterState`**: Tracks a character's current location, status, and relationships [scripts/long_term_context_manager.py:35-43]().
*   **`PlotThread`**: Manages the lifecycle (active, resolved, suspended) of specific story arcs [scripts/long_term_context_manager.py:46-54]().
*   **`LongTermContext`**: The aggregate container for all the above, plus world state and milestones [scripts/long_term_context_manager.py:57-64]().

### Context Refresh Logic
The system does not refresh the full context for every single chapter to save tokens and processing time. Instead, it uses a periodic and milestone-based trigger:
*   **Milestones**: Forced refresh at chapters 50, 100, 150, and 200 [scripts/long_term_context_manager.py:70]().
*   **Periodic**: Every 10 chapters [scripts/long_term_context_manager.py:77]().

This logic is implemented in `should_refresh_context(chapter_no)` and tested in the unit suite [scripts/tests/test_long_term_context_manager.py:76-88]().

## Implementation Details

### Summary Retrieval Mechanism
The manager first attempts to read structured metadata from `00_memory/retrieval/chapter_meta/` [scripts/long_term_context_manager.py:149-152](). If the metadata files are missing, it falls back to `_get_chapter_summaries_from_files()`, which performs a "fuzzy" extraction by reading the first 500 characters of manuscript files [scripts/long_term_context_manager.py:177-214]().

**Diagram: Context Assembly Logic**
```mermaid
sequenceDiagram
    participant App as NovelFlowExecutor
    participant Mgr as LongTermContextManager
    participant Cache as _context_cache
    participant Disk as File System

    App->>Mgr: get_context_for_chapter(chapter_no)
    Mgr->>Cache: Check if cache matches chapter_no
    alt Cache Hit
        Cache-->>Mgr: Return LongTermContext
    else Cache Miss
        Mgr->>Mgr: _calculate_window_size(chapter_no)
        Mgr->>Disk: Read chapter_meta/*.json
        Mgr->>Disk: Read character_tracker.md
        Mgr->>Disk: Read world_state.md
        Mgr->>Mgr: Instantiate LongTermContext
        Mgr->>Cache: Update Cache
    end
    Mgr-->>App: Return LongTermContext
```
Sources: [scripts/long_term_context_manager.py:95-135](), [scripts/tests/test_long_term_context_manager.py:111-127]()

## Integration with Content Expansion

The `LongTermContext` is utilized by the `ContentExpansionEngine` to ensure that when a chapter is being "fleshed out" (adding dialogue, psychological depth, or scene details), the additions remain consistent with the established context.

The `ExpansionContext` [scripts/content_expansion_engine.py:23-29]() acts as a bridge, carrying character states and previous endings into the expansion strategies like `scene_expansion` or `psychological_depth` [scripts/content_expansion_engine.py:51-76]().

Sources:
* `scripts/long_term_context_manager.py`
* `scripts/content_expansion_engine.py`
* `scripts/tests/test_long_term_context_manager.py`

---

# Page: Multi-Agent Editorial System

# Multi-Agent Editorial System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- SKILL.md
- references/editorial-team-protocol.md

</details>



The Multi-Agent Editorial System is a collaborative architecture designed to mimic a professional publishing house. By decomposing the monolithic "write a chapter" task into specialized roles, the system prevents common LLM failures such as **AI hallucination** (inventing unregistered facts), **character drift** (inconsistent behavior), and **thought pollution** (analytical meta-talk leaking into prose) [references/editorial-team-protocol.md:9-15]().

This system ensures that every chapter produced is factually consistent with the 3-million-word project memory, stylistically calibrated, and free of "AI-isms" before it ever reaches the final quality gate.

## Editorial Team Architecture

The system utilizes five distinct agent personas, each with a single responsibility and strict isolation boundaries. This "separation of concerns" ensures that the agent writing the prose is not the same agent checking the facts.

| Role | Code Entity / Responsibility | Key Output |
| :--- | :--- | :--- |
| **Planning Editor** | `planning-editor` / Translates high-level plot into actionable briefs [references/editorial-team-protocol.md:31-33](). | `CHAPTER_BRIEF` |
| **Novelist** | `novelist` / Generates pure creative prose based on the brief [references/editorial-team-protocol.md:42-44](). | `NOVEL_TEXT` |
| **Anti-AI Editor** | `anti-ai-editor` / Scans for and removes 7 categories of AI patterns [references/editorial-team-protocol.md:54-56](). | `HUMANIZED_TEXT` |
| **Consistency Reviewer** | `consistency-reviewer` / Fact-checks characters, locations, and timeline [references/editorial-team-protocol.md:69-71](). | `CONSISTENCY_REPORT` |
| **Chief Editor** | `Claude Code` / Orchestrates the flow and makes final "Publish" decisions [references/editorial-team-protocol.md:83-85](). | `gate_result.json` |

### Natural Language to Code Entity Mapping

The following diagram illustrates how the conceptual editorial roles map to specific system prompts and file-based communication channels.

**Editorial Data Flow Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space (Personas)"
        PE["Planning Editor"]
        NV["Novelist Agent"]
        AA["Anti-AI Editor"]
        CR["Consistency Reviewer"]
    end

    subgraph "Code Entity Space (Implementation)"
        MB["00_memory/character_tracker.md"]
        NP["00_memory/novel_plan.md"]
        ETM["editorial_team_manager.py"]
        CAR["cross_agent_reviewer.py"]
        TH["text_humanizer.py"]
    end

    NP -->|Read Plot| PE
    MB -->|Read State| PE
    PE -->|Generate| CB["CHAPTER_BRIEF_START/END"]
    CB --> NV
    NV -->|Generate| NT["NOVEL_TEXT_START/END"]
    NT --> AA
    AA -->|Refine| TH
    TH -->|Output| HT["HUMANIZED_TEXT_START/END"]
    HT --> CR
    CR -->|Validate| CAR
    CAR -->|P0/P1/P2 Errors| ETM
```
**Sources:** [references/editorial-team-protocol.md:101-127](), [SKILL.md:46-58](), [references/editorial-team-protocol.md:164-178]()

## Core Safeguards

### 1. Thought Pollution Isolation
To prevent "Agent thoughts" (e.g., "[In this scene, I will...]") from appearing in the manuscript, the system enforces strict **Isolation Markers**. Any content outside the `NOVEL_TEXT_START` and `NOVEL_TEXT_END` tags is discarded, and any meta-commentary found *inside* these tags triggers an automatic **P0 (Critical) Error** and immediate rewrite [references/editorial-team-protocol.md:97-110](), [references/editorial-team-protocol.md:129-138]().

### 2. The Multi-Agent Protocol
The system uses a structured protocol for agent communication, managed via `editorial_team_manager.py`. This includes:
*   **Snapshotting**: Capturing the state of all memory files before a writing session.
*   **Adjudication**: The Chief Editor evaluates the `CONSISTENCY_REPORT`. If a **P0 error** (e.g., a dead character appearing in a scene) is found, the chapter is rejected [references/editorial-team-protocol.md:87-91]().
*   **Human Intervention**: If an agent fails to resolve a P0 error after two attempts, the system pauses and requests human input [references/editorial-team-protocol.md:88-90]().

For a deep dive into the specific roles and command-line interactions, see **[Editorial Team Protocol (#6.1)](#)**.

## Cross-Agent Review (The "Second Pair of Eyes")

While the internal editorial team handles chapter-by-chapter production, the **Cross-Agent Reviewer** (`cross_agent_reviewer.py`) provides a higher-level "health check" for the novel.

**Review Coordination Diagram**
```mermaid
graph LR
    subgraph "Agent A (Writer)"
        CC["Claude Code"]
    end

    subgraph "Agent B (Reviewer)"
        CX["Codex / GPT-4o"]
    end

    subgraph "Review Artifacts"
        RR["04_editing/review_reports/"]
        UI["unresolved_issues.json"]
    end

    CC -->|Submits 10 Chapters| CX
    CX -->|Three-Dimension Review| RR
    RR -->|Update| UI
    UI -->|Inject Constraints| CC
```
**Sources:** [SKILL.md:183-188](), [SKILL.md:56-58]()

Key features of this subsystem include:
*   **Heterogeneous Review**: If Claude wrote the chapter, a different model (e.g., Codex/GPT-4o) reviews it to break "same-model bias" [SKILL.md:185-186]().
*   **Batch Analysis**: Performed every 10 chapters to detect slow-moving issues like "pacing fatigue" or "style drift" that are invisible at the single-chapter level [SKILL.md:186]().
*   **Conditional Pass**: If minor issues (P2) are found, the system allows progress but tracks them in `unresolved_issues.json` for future correction [references/editorial-team-protocol.md:90-91]().

For details on the review templates and routing logic, see **[Cross-Agent Review (#6.2)](#)**.

## Related Components
*   **Quality Gate**: The editorial team's output is the primary input for the final script-based gate checks. See [Chapter Gate Check (#4.1)](#).
*   **Humanizer**: The `anti-ai-editor` persona is powered by the `text_humanizer.py` logic. See [Text Humanizer (#3.3)](#).

**Sources:**
*   `SKILL.md:46-58` (Consistency mechanism layers)
*   `SKILL.md:183-188` (Cross-agent review overview)
*   `references/editorial-team-protocol.md:1-199` (Complete team role definitions and isolation protocols)

---

# Page: Editorial Team Protocol

# Editorial Team Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/editorial-team-protocol.md
- scripts/editorial_team_manager.py

</details>



The Editorial Team Protocol defines a multi-agent orchestration framework designed to eliminate common AI writing defects such as hallucinations, character drift, and "thought pollution" (where AI reasoning leaks into prose). By decomposing the writing process into five distinct roles with strict isolation boundaries, the system ensures that no single agent is responsible for both generation and verification.

## Design Motivation and Core Logic

Traditional single-agent writing flows suffer from three primary defects:
1.  **AI Hallucination**: Without independent verification, the writing agent may invent unregistered locations or scramble event sequences [references/editorial-team-protocol.md:13-13]().
2.  **Character Drift**: Lack of mandatory cross-referencing with character files leads to characters appearing in wrong locations or acting out of character [references/editorial-team-protocol.md:14-14]().
3.  **Instruction Leakage**: AI reasoning, labels (e.g., `[Chapter 1]`), or "Author Notes" often contaminate the final manuscript [references/editorial-team-protocol.md:15-15]().

The protocol addresses these by implementing a newsroom-style pipeline: **Planning Editor → Novelist → Anti-AI Editor → Consistency Reviewer → Chief Editor** [references/editorial-team-protocol.md:21-23]().

### Editorial Team Workflow
The following diagram bridges the conceptual roles to the implementation managed by `editorial_team_manager.py`.

**Diagram: Editorial Team Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Roles)"
        PE["planning-editor"]
        NV["novelist"]
        AA["anti-ai-editor"]
        CR["consistency-reviewer"]
        CE["chief-editor (Claude Code)"]
    end

    subgraph "Code Entity Space (scripts/editorial_team_manager.py)"
        SNAP["cmd_snapshot()"]
        REC["cmd_record_review()"]
        STAT["cmd_status()"]
        NH["cmd_need_human()"]
        LOG[".editorial_team/review_log.json"]
    end

    CE -- "Triggers" --> SNAP
    SNAP -- "Reads" --> MEM["00_memory/*.md"]
    PE -- "Generates" --> BRIEF["CHAPTER_BRIEF"]
    NV -- "Consumes Brief" --> TEXT["NOVEL_TEXT"]
    AA -- "Polishes" --> HUM["HUMANIZED_TEXT"]
    CR -- "Audits" --> REC
    REC -- "Updates" --> LOG
    CE -- "Checks" --> STAT
    CE -- "Checks" --> NH
```
**Sources:** [references/editorial-team-protocol.md:31-91](), [scripts/editorial_team_manager.py:67-202]()

---

## Team Roles and Responsibilities

### 1. Planning Editor (`planning-editor`)
*   **Responsibility**: Converts high-level plot goals into a structured `Chapter Brief` [references/editorial-team-protocol.md:33-33]().
*   **Constraints**: Must read `character_tracker.md` before every brief to verify character locations and states [references/editorial-team-protocol.md:36-36](). It does not write prose or perform creative interpretation of contradictions [references/editorial-team-protocol.md:40-40]().

### 2. Novelist (`novelist`)
*   **Responsibility**: Generates prose based strictly on the `Chapter Brief` [references/editorial-team-protocol.md:44-44]().
*   **Isolation**: Must wrap output in `NOVEL_TEXT_START` and `NOVEL_TEXT_END` markers [references/editorial-team-protocol.md:47-47]().
*   **Diversity**: Rotates through 8 narrative entry modes (e.g., action-first vs. dialogue-first) and switches perspectives every 3 chapters to avoid stylistic stagnation [references/editorial-team-protocol.md:48-49]().

### 3. Anti-AI Editor (`anti-ai-editor`)
*   **Responsibility**: Detects and minimizes AI writing patterns (clichés, weak adverbs, formal registers) [references/editorial-team-protocol.md:56-56]().
*   **Protocol**: Performs a two-pass scan. First, it flags issues across 7 categories; second, it applies minimal edits to transform abstractions into sensory descriptions [references/editorial-team-protocol.md:58-61]().

### 4. Consistency Reviewer (`consistency-reviewer`)
*   **Responsibility**: Audits the text for factual contradictions without judging literary quality [references/editorial-team-protocol.md:71-71]().
*   **Framework**: Checks character status, timeline logic, setting consistency, and template residue [references/editorial-team-protocol.md:73-78]().

### 5. Chief Editor (Orchestrator)
*   **Responsibility**: The primary agent (e.g., Claude Code) that coordinates the other agents and makes final publishing decisions [references/editorial-team-protocol.md:83-85]().
*   **Adjudication**: Manages the retry loop based on error severity (P0/P1/P2) [references/editorial-team-protocol.md:87-91]().

---

## Text Isolation Protocol

To prevent reasoning leakage, the protocol enforces strict markers. Any violation of these boundaries within the prose sections triggers an immediate **P0 (Critical)** error [references/editorial-team-protocol.md:129-131]().

| Marker Pair | Content |
| :--- | :--- |
| `CHAPTER_BRIEF_START/END` | Instructions and constraints from the Planning Editor. |
| `NOVEL_TEXT_START/END` | Raw prose from the Novelist. |
| `HUMANIZED_TEXT_START/END` | Polished prose from the Anti-AI Editor. |
| `CONSISTENCY_REPORT_START/END` | Audit findings from the Consistency Reviewer. |

**P0 Trigger Content (Forbidden in Prose):**
*   Bracketed placeholders like `[Insert Description Here]` [references/editorial-team-protocol.md:133-133]().
*   Meta-commentary like "Author's Note" or "In this scene, I intended to..." [references/editorial-team-protocol.md:136-137]().
*   Drafting markers such as `TODO` or `PLACEHOLDER` [references/editorial-team-protocol.md:135-135]().

---

## Implementation: `editorial_team_manager.py`

The `editorial_team_manager.py` script serves as the state-tracking backend for the Chief Editor. It does not call LLMs directly but provides the structured data needed for the team to function [scripts/editorial_team_manager.py:2-8]().

### Key Subcommands

1.  **`snapshot`**: Reads `00_memory` files (plan, state, character tracker, etc.) and generates a `team_context.json` file. This ensures all agents are working from the same source of truth [scripts/editorial_team_manager.py:67-111]().
2.  **`record-review`**: Appends a review entry to `.editorial_team/review_log.json`. It tracks the chapter number, stage, verdict (`pass`, `conditional`, `rewrite`), and error counts (P0/P1/P2) [scripts/editorial_team_manager.py:118-141]().
3.  **`status`**: Summarizes the last $N$ chapters to detect recurring quality issues [scripts/editorial_team_manager.py:148-172]().
4.  **`need-human`**: Evaluates the `review_log.json` against escalation rules [scripts/editorial_team_manager.py:179-202]().

### Error Adjudication and Escalation
The system tracks errors using a P-level system to decide if a chapter can proceed or requires a rewrite.

| Level | Severity | Action |
| :--- | :--- | :--- |
| **P0** | Critical | **Mandatory Rewrite**. Maximum 2 retries before human intervention [references/editorial-team-protocol.md:88-89](). |
| **P1** | Serious | Requires fix; can be "Conditional Pass" if fixed in next pass. |
| **P2** | Suggestion | Minor improvement; does not block publication. |

**Escalation Rules (Human Intervention):**
*   **Rule 1**: A single chapter fails to resolve P0 errors after 2 rewrite attempts [scripts/editorial_team_manager.py:39-39](), [scripts/editorial_team_manager.py:183-189]().
*   **Rule 2**: Three consecutive chapters are passed with "Conditional" status [scripts/editorial_team_manager.py:40-40](), [scripts/editorial_team_manager.py:192-200]().

**Diagram: Data Flow and State Persistence**
```mermaid
graph LR
    subgraph "Filesystem (.editorial_team/)"
        LOG["review_log.json"]
        CTX["team_context.json"]
    end

    subgraph "Execution Logic"
        MGR["editorial_team_manager.py"]
    end

    MGR -- "write" --> LOG
    MGR -- "write" --> CTX
    
    subgraph "Decision Logic (cmd_need_human)"
        R1{"P0 Rewrite > 2?"}
        R2{"Consecutive Conditional > 3?"}
        
        LOG --> R1
        LOG --> R2
        R1 -- "Yes" --> HUMAN["Request Human Intervention"]
        R2 -- "Yes" --> HUMAN
    end
```
**Sources:** [scripts/editorial_team_manager.py:36-62](), [scripts/editorial_team_manager.py:179-202]()

---

# Page: Cross-Agent Review

# Cross-Agent Review

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/cross-agent-review-protocol.md
- scripts/cross_agent_reviewer.py

</details>



The Cross-Agent Review system is a multi-agent editorial subsystem designed to eliminate the "self-review blind spot" inherent in single-LLM writing workflows. By routing chapter drafts to an independent external Agent (the Reviewer) with a specialized persona and a three-dimensional evaluation framework, the system ensures that logical inconsistencies, AI-generated artifacts, and pacing issues are caught before a chapter is finalized.

## 1. Overview and Design Goals

The primary objective of `cross_agent_reviewer.py` is to provide a rigorous quality check that operates outside the primary writing loop. This prevents "thought pollution" where the writing agent becomes blind to its own hallucinations or stylistic drifts.

**Key Design Principles:**
*   **Heterogeneous Review:** Routing tasks between different LLM providers (e.g., Claude-Code to Codex) to leverage diverse model biases [references/cross-agent-review-protocol.md:21-28]().
*   **Zero-Tolerance Persona:** The reviewer is configured as a "nitpicking editor" who focuses exclusively on flaws rather than praise [scripts/cross_agent_reviewer.py:30-39]().
*   **Structured Feedback:** Reports are standardized into three specific dimensions: Logic/Continuity, Reading Experience, and De-AI [scripts/cross_agent_reviewer.py:41-66]().

### Cross-Agent Review Workflow
The following diagram illustrates how a chapter moves from the writing agent through the internal gate and finally to the external cross-agent reviewer.

**Figure 1: Editorial Pipeline and Agent Routing**
```mermaid
graph TD
    subgraph "Internal Writing Loop (novel_flow_executor.py)"
        A["Writer Agent (e.g. Claude Code)"] --> B["Internal Quality Gate"]
        B -- "Pass" --> C["Trigger Cross-Agent Review"]
    end

    subgraph "Cross-Agent Subsystem (cross_agent_reviewer.py)"
        C --> D["cmd_review()"]
        D --> E{"Agent Router"}
        E -- "If Writer is Claude" --> F["Reviewer: Codex"]
        E -- "If Writer is Codex" --> G["Reviewer: Claude Code"]
        
        F & G --> H["Generate Review Task & Prompt"]
        H --> I["External Agent Execution"]
        I --> J["cmd_record()"]
    end

    subgraph "Adjudication & Escalation"
        J -- "P0 Issues Found" --> K["Force Rewrite Segment"]
        J -- "P1/P2 Issues" --> L["Conditional Pass"]
        J -- "No Issues" --> M["Finalize Chapter"]
        L --> N["Log to unresolved_issues.json"]
    end
```
**Sources:** [references/cross-agent-review-protocol.md:75-89](), [scripts/cross_agent_reviewer.py:68-73](), [scripts/cross_agent_reviewer.py:168-175]()

---

## 2. Reviewer Persona and Template

The system enforces a strict "Reviewer Persona" to ensure the AI does not default to polite, generic feedback. This persona is injected into every review prompt generated by `_build_review_prompt` [scripts/cross_agent_reviewer.py:131-164]().

### The Three-Dimension Template
Reviewers must output their findings using a specific Markdown structure [scripts/cross_agent_reviewer.py:41-66]():

| Dimension | Focus Areas | Severity Levels |
| :--- | :--- | :--- |
| **1. Logic & Continuity** | Timeline errors, teleportation, "eating settings" (contradictions), character state. | P0 (Fatal), P1 (Serious), P2 (Suggestion) |
| **2. Reading Experience** | Pacing, "cool point" density, word-padding (filler), emotional curves, end-of-chapter hooks. | Qualitative Score |
| **3. De-AI (Humanization)** | Translationese, over-summarization, dialogue homogeneity, hollow descriptions. | Qualitative Score |

**Sources:** [scripts/cross_agent_reviewer.py:30-66](), [references/cross-agent-review-protocol.md:30-72]()

---

## 3. Implementation Details

The core logic resides in `scripts/cross_agent_reviewer.py`. It manages the state of reviews, tracks history across multiple rounds, and handles the routing logic.

### Key Functions and Classes

*   **`ReviewConfig`**: A dataclass holding paths for review artifacts (stored in `04_editing/cross_reviews`) and thresholds for escalation [scripts/cross_agent_reviewer.py:77-84]().
*   **`cmd_review()`**: The entry point for generating a single-chapter review task. It checks the history of the chapter to determine the current `round_no` and retrieves previous unresolved issues to ensure the reviewer checks for fixes [scripts/cross_agent_reviewer.py:168-250]().
*   **`_select_reviewer()`**: Implements the `AGENT_ROUTES` mapping. If the writing tool is `claude-code`, it assigns `codex` as the reviewer, and vice-versa [scripts/cross_agent_reviewer.py:126-129]().
*   **`_build_review_prompt()`**: Aggregates the chapter text (truncated to 8000 characters), previous issues, and the persona/template into a final prompt [scripts/cross_agent_reviewer.py:131-164]().

### Data Flow: From Code to File System
This diagram shows how the Python functions interact with the project directory structure.

**Figure 2: Cross-Agent Data Persistence**
```mermaid
flowchart LR
    subgraph "Code Entities (scripts/cross_agent_reviewer.py)"
        CR["cmd_review()"]
        REC["cmd_record()"]
        UNR["cmd_unresolved()"]
    end

    subgraph "File System (04_editing/)"
        direction TB
        subgraph "cross_reviews/"
            T1["ch0001_round1_task.json"]
            P1["ch0001_round1_prompt.md"]
            R1["ch0001_round1.json"]
        end
        UI["unresolved_issues.json"]
    end

    CR --> T1
    CR --> P1
    REC --> R1
    REC -- "Update Issues" --> UI
    UNR -- "Read" --> UI
```
**Sources:** [scripts/cross_agent_reviewer.py:79-84](), [scripts/cross_agent_reviewer.py:93-112](), [scripts/cross_agent_reviewer.py:232-238]()

---

## 4. Batch Review Mechanism

While single-chapter reviews focus on local logic, the system triggers a **Batch Review** every 10 chapters (configured by `batch_interval`) [scripts/cross_agent_reviewer.py:83]().

The batch review expands the scope to include:
*   **Pacing Curves:** Analyzing the tension flow over a 10-chapter arc [references/cross-agent-review-protocol.md:113]().
*   **Subplot Balance:** Ensuring side stories are progressing [references/cross-agent-review-protocol.md:114]().
*   **Foreshadowing Density:** Checking for forgotten plot points or "unfired" Chekhov's guns [references/cross-agent-review-protocol.md:115]().

The output is saved as `04_editing/batch_review_ch{start}-{end}.md` [references/cross-agent-review-protocol.md:120]().

---

## 5. Failure Handling and Escalation

To prevent the system from getting stuck in an infinite loop of "review and rewrite," `cross_agent_reviewer.py` implements a **Convergence Detection** and **Conditional Pass** mechanism.

### Anti-Loop Logic
1.  **Max Rounds:** A single chapter is limited to `max_rounds` (default: 3) [scripts/cross_agent_reviewer.py:81]().
2.  **Convergence Check:** If the P0 (fatal) issues in Round 3 are identical to those in Round 2, the system determines the AI is unable to fix the error and halts for human intervention [scripts/cross_agent_reviewer.py:206-216]().
3.  **Conditional Pass:** If only P1/P2 issues remain after the round limit, the chapter is marked as "Conditional Pass." This allows the auto-writer to continue while logging the debt to `unresolved_issues.json` [references/cross-agent-review-protocol.md:97-101]().
4.  **Human Escalation:** If three consecutive chapters are marked as "Conditional Pass," the entire pipeline pauses and requests manual review [references/cross-agent-review-protocol.md:102]().

**Sources:** [scripts/cross_agent_reviewer.py:81-82](), [scripts/cross_agent_reviewer.py:206-216](), [references/cross-agent-review-protocol.md:91-102]()

---

# Page: Style System

# Style System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/style_library/style-dd66a72d.md
- plans/task_plan.md
- scripts/style_fingerprint.py

</details>



The **Style System** is a sophisticated linguistic analysis and enforcement framework designed to ensure that a 3-million-word novel maintains a consistent "human-like" voice. It moves beyond simple prompting by extracting quantitative metrics (fingerprints) from sample chapters and using them as hard constraints during the generation process.

The system addresses the "AI drift" problem—where long-form prose becomes increasingly formal, repetitive, or structurally identical over time—by implementing a recursive recalibration loop every 10 chapters.

### System Architecture

The Style System operates as a closed loop between analysis and generation. It bridges the gap between raw text (Natural Language Space) and structured constraints (Code Entity Space) by converting prose into a `style_profile` that the `NovelChapterWriter` can consume.

**Style Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Sample Chapters (.md)"]
        B["New Chapter Prose"]
    end

    subgraph "Code Entity Space"
        C["style_fingerprint.py"]
        D["style_anchor.md"]
        E["Global Style Library"]
        F["novel_chapter_writer.py"]
    end

    A -->|"extract_metrics()"| C
    C -->|"upsert_section()"| D
    C -->|"save_to_library()"| E
    D -->|"inject_constraints()"| F
    E -.->|"reference_genre()"| F
    F -->|"generate"| B
    B -->|"recalibrate (every 10 chs)"| C
```
Sources: [scripts/style_fingerprint.py:1-8](), [plans/task_plan.md:23-26]()

---

### Style Fingerprinting

The core of the system is the **Style Fingerprint Engine**, which performs CJK-specific (Chinese-Japanese-Korean) linguistic analysis. Unlike standard tokenizers, it focuses on punctuation density, dialogue-to-narrative ratios, and sentence complexity to define a unique "writer's signature."

Key metrics extracted include:
*   **Sentence Stats**: Average and maximum character counts per sentence [scripts/style_fingerprint.py:55-64]().
*   **Dialogue Ratio**: The percentage of CJK characters contained within quotation marks [scripts/style_fingerprint.py:78-88]().
*   **Perspective Labeling**: Automatic detection of First-Person vs. Third-Person narrative bias [scripts/style_fingerprint.py:119-141]().
*   **Punctuation Density**: Frequency of commas, exclamation marks (emotional outburst), and question marks (tension) [scripts/style_fingerprint.py:90-96]().

For a deep dive into the extraction logic and automated recalibration, see **[Style Fingerprint Engine (#7.1)]**.

---

### Genre & Style Library

To provide a starting point for new projects, the system maintains a **Genre Style Matrix**. This reference allows the `NovelFlowExecutor` to seed a project with industry-standard metrics for specific genres (e.g., "Suspense" vs. "Wuxia").

**Style Profile to Generation Mapping**
| Code Entity | Role in Style Enforcement | Data Source |
| :--- | :--- | :--- |
| `StyleProfile` | Stores `avg_sentence_chars`, `dialogue_ratio`, and `style_tags`. | [assets/style_library/style-dd66a72d.md:9-31]() |
| `WritingAction` | Provides explicit instructions like "Maintain dialogue at 0.12". | [assets/style_library/style-dd66a72d.md:33-37]() |
| `NovelChapterWriter` | Injects these metrics into the LLM system prompt. | [plans/task_plan.md:42-42]() |

For details on the genre matrix and using the global library, see **[Genre Style Matrix & Style Library (#7.2)]**.

---

### Style Enforcement Loop

Style is not just set at the beginning; it is enforced and corrected throughout the project lifecycle.

1.  **Initialization**: During `/一键开书` (one-click), a base style is selected or extracted from a seed chapter [plans/task_plan.md:51-51]().
2.  **Constraint Injection**: The `NovelChapterWriter` uses the `style_anchor.md` to set hard boundaries on sentence length and dialogue frequency [plans/task_plan.md:42-42]().
3.  **Automated Recalibration**: Every 10 chapters, the `novel_flow_executor.py` triggers `style_fingerprint.py` to analyze the most recent output and update the `style_anchor.md`, ensuring the style evolves naturally rather than drifting into AI-typical patterns [plans/task_plan.md:26-26]().

**Style System Component Interaction**
```mermaid
sequenceDiagram
    participant FE as novel_flow_executor.py
    participant SF as style_fingerprint.py
    participant SA as style_anchor.md
    participant CW as novel_chapter_writer.py

    FE->>SF: Trigger analysis (Every 10 Chapters)
    SF->>SF: sentence_stats() & dialogue_ratio()
    SF->>SA: upsert_section("核心指标")
    Note over SA: Updates style_anchor.md
    FE->>CW: continue-write command
    CW->>SA: Read current style constraints
    CW->>CW: Generate Chapter with Style Prompt
```
Sources: [scripts/style_fingerprint.py:177-205](), [plans/task_plan.md:18-26]()

---

# Page: Style Fingerprint Engine

# Style Fingerprint Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 00_memory/style_anchor.md
- 02_knowledge_base/12_style_skills.md
- assets/style_library/index.md
- assets/style_library/style-dd66a72d.md
- plans/task_plan.md
- references/genre-style-matrix.md
- references/million-word-roadmap.md
- scripts/style_fingerprint.py
- templates/style_anchor.template.md
- templates/style_skill.template.md

</details>



The **Style Fingerprint Engine** is a specialized subsystem responsible for extracting, quantifying, and enforcing literary style across long-form narratives. It converts raw prose into a mathematical and qualitative "fingerprint" to prevent the "AI-style drift" common in large language models. By analyzing CJK-specific metrics, it ensures that a novel maintains consistent sentence rhythms, dialogue ratios, and narrative perspectives over millions of words.

## 1. Core Architecture & Data Flow

The engine is primarily implemented in `style_fingerprint.py`. It operates by processing sample chapters to generate a `Style Profile`, which is then synchronized to both project-specific memory and a global style library.

### System Data Flow
The following diagram illustrates how raw text is transformed into a style fingerprint and distributed across the system.

**Diagram: Style Extraction and Synchronization Flow**
```mermaid
graph TD
    subgraph "Input Space"
        A["Sample Chapters (.md)"]
    end

    subgraph "style_fingerprint.py"
        B["read_texts()"] --> C["sentence_stats()"]
        B --> D["dialogue_ratio()"]
        B --> E["punctuation_density()"]
        B --> F["perspective()"]
        B --> G["top_phrases()"]
        
        C & D & E & F & G --> H["style_tags()"]
        H --> I["render_profile_md()"]
    end

    subgraph "Storage & Sync"
        I --> J["00_memory/style_anchor.md"]
        I --> K["assets/style_library/style-hash.md"]
        K --> L["assets/style_library/index.md"]
        I --> M["02_knowledge_base/12_style_skills.md"]
    end

    subgraph "Code Entities"
        N["novel_chapter_writer.py"] -- "Reads DNA" --> J
        O["novel_flow_executor.py"] -- "Triggers Recalibration" --> B
    end
```
**Sources:** `scripts/style_fingerprint.py:44-52`(), `scripts/style_fingerprint.py:207-240`(), `plans/task_plan.md:26-27`()

---

## 2. Quantitative CJK Metrics

The engine utilizes specific regex patterns to analyze Chinese-Japanese-Korean (CJK) text, focusing on character counts rather than word tokens to maintain accuracy in non-segmented languages.

### Key Metric Extractors
| Function | Metric | Logic / Regex |
| :--- | :--- | :--- |
| `sentence_stats` | Avg/Max Sentence Length | Splits by `[。！？!?]+` and counts CJK characters. |
| `paragraph_stats` | Avg Paragraph Length | Splits by `\n\s*\n+` to determine density. |
| `dialogue_ratio` | Dialogue vs. Narrative | Uses `DIALOGUE_RE` to find text within quotes `“”` or `「」`. |
| `punctuation_density` | Punctuation per Sentence | Calculates frequency of `，。！？；：…` relative to sentence count. |
| `perspective` | Narrative Label | Counts First Person (`我/我们`) vs Third Person (`他/她`) per 10k chars. |

**Sources:** `scripts/style_fingerprint.py:19-27`(), `scripts/style_fingerprint.py:55-96`(), `scripts/style_fingerprint.py:119-141`()

---

## 3. Qualitative Tagging & Phrase Extraction

Beyond raw numbers, the engine generates qualitative tags and identifies "linguistic tics" (frequent phrases) to guide the AI's persona.

### Style Tagging Logic
The `style_tags()` function assigns labels based on threshold triggers:
*   **Rhythm:** `短句快节奏` (Avg length ≤ 16) vs `长句沉浸` (Avg length ≥ 30).
*   **Driver:** `高对话驱动` (Ratio ≥ 0.45) vs `叙述驱动` (Ratio ≤ 0.15).
*   **Emotion:** `情绪外放` (Exclamation density ≥ 0.18).
*   **Logic:** `复句逻辑化` (Semicolon density ≥ 0.08).

### Phrase Extraction
The `top_phrases()` function extracts 2-3 character n-grams, filtering out `STOP_PHRASES` (e.g., "因为", "所以", "这个"). This identifies the specific vocabulary unique to the author's style or the specific genre.

**Sources:** `scripts/style_fingerprint.py:29-34`(), `scripts/style_fingerprint.py:99-116`(), `scripts/style_fingerprint.py:144-168`()

---

## 4. Style Synchronization & Recalibration

The engine is not a one-time setup tool; it is an integrated part of the long-term writing loop.

### 10-Chapter Recalibration
As defined in the 3M-word roadmap, the system triggers `style_fingerprint.py` every 10 chapters to update the `style_anchor.md`. This prevents "prose drift" where the AI gradually reverts to its default generic training data.

### The Style Anchor (`style_anchor.md`)
This file acts as the "Source of Truth" for the `novel_chapter_writer.py`. It contains:
1.  **风格DNA**: Hard constraints on sentence length and dialogue ratio.
2.  **风格样本**: 3-5 representative paragraphs (Action, Dialogue, Psychology, Atmosphere).
3.  **禁忌清单**: Redlines for "AI-isms" like "不禁", "映入眼帘", or "宛如".

**Diagram: Style Integration in Writing Loop**
```mermaid
sequenceDiagram
    participant Executor as novel_flow_executor.py
    participant Fingerprint as style_fingerprint.py
    participant Anchor as 00_memory/style_anchor.md
    participant Writer as novel_chapter_writer.py

    Note over Executor: Chapter 10, 20, 30...
    Executor->>Fingerprint: run(sample_paths=[recent_chapters])
    Fingerprint->>Fingerprint: Extract CJK Metrics
    Fingerprint->>Anchor: upsert_section("风格DNA")
    Note over Anchor: Metrics Updated
    
    Executor->>Writer: continue-write
    Writer->>Anchor: Read Style Constraints
    Writer->>Writer: Inject into System Prompt
```
**Sources:** `plans/task_plan.md:26-27`(), `00_memory/style_anchor.md:5-22`(), `00_memory/style_anchor.md:94-113`(), `scripts/style_fingerprint.py:177-205`()

---

## 5. Global Style Library

The engine maintains a `assets/style_library/` directory. Each time a style is extracted, a unique hash is generated using `_slugify_style()`, and a standalone markdown profile is created.

*   **Index Management:** The `assets/style_library/index.md` file tracks all known styles, allowing the user to apply a "Suspense" or "Wuxia" fingerprint to a new project during `one-click` initialization.
*   **Profile Structure:** Each profile includes "Writing Action Suggestions" (写作动作建议), translating raw metrics into actionable AI instructions (e.g., "Keep dialogue near 12%, prioritize narrative over plot correction if drifting").

**Sources:** `scripts/style_fingerprint.py:37-41`(), `assets/style_library/index.md:1-4`(), `assets/style_library/style-dd66a72d.md:33-37`()

---

# Page: Genre Style Matrix & Style Library

# Genre Style Matrix & Style Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/style_library/index.md
- assets/style_library/style-dd66a72d.md
- references/genre-style-matrix.md
- references/million-word-roadmap.md

</details>



The Style System provides a quantitative framework for defining, storing, and enforcing literary styles across a long-form novel. By combining a fixed **Genre Style Matrix** with a dynamic **Global Style Library**, the system ensures that AI-generated prose adheres to genre-specific norms (e.g., dialogue ratios for suspense vs. xuanhuan) while maintaining the unique "fingerprint" of the specific project.

## 1. Genre Style Matrix

The Genre Style Matrix serves as the foundational "baseline" for any new project. It defines the structural constraints and pacing norms for major web novel genres. When a project is initialized via `/一键开书` (one-click), the system uses this matrix to set the initial boundaries for the `PromptGenerator` and `ChapterSynthesizer`.

### Genre Baseline Definitions
The following table outlines the technical constraints applied to different genres:

| Genre | Perspective | Sentence Rhythm | Dialogue Ratio | Narrative Focus |
| :--- | :--- | :--- | :--- | :--- |
| **Xuanhuan (玄幻)** | 3rd Person Close | Medium-Short, Strong Beat | 35%-50% | Growth, Feedback, Climax |
| **Urban (都市)** | Mixed 1st/3rd | Short, Fast-Paced | 40%-60% | Reality Pressure, Reversal |
| **History (历史)** | 3rd Person | Medium-Long, Gradual | 25%-40% | Info Gaps, Power Games |
| **Suspense (悬疑)** | 1st/Limited 3rd | Short, Elliptical | 20%-35% | Clues, Misdirection |
| **Sci-Fi (科幻)** | 3rd Person | Stable Medium | 20%-35% | Logic, Action Consequences |

**Sources:** `references/genre-style-matrix.md:1-11`

### Selection & Constraint Logic
The system applies these styles using a hierarchical logic:
1. **Baseline Selection:** The genre is selected during project setup.
2. **Demographic Adjustment:** Sentence length and information density are scaled based on target reader age.
3. **Sample Priority:** If sample chapters are provided, their specific metrics (extracted via `style_fingerprint.py`) override the matrix baselines.
4. **Conflict Resolution:** If multiple styles are applicable, the system prioritizes the one that maximizes "Conflict Clarity."

**Sources:** `references/genre-style-matrix.md:13-18`

---

## 2. Global Style Library Index

The Style Library is a persistent repository of "Style Profiles" (fingerprints) stored in `assets/style_library/`. This allows the system to reuse successful writing styles across different projects or volumes.

### Data Flow: Fingerprint to Library
The library is automatically maintained by `style_fingerprint.py`. When a style is extracted from a sample or a successful chapter, it is assigned a unique hash and indexed.

**Style Application Diagram**
Title: Style Profile Application Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["style_fingerprint.py"] -->|Extracts Metrics| B["Style Profile (.md)"]
        B -->|Registers in| C["assets/style_library/index.md"]
        D["novel_chapter_writer.py"] -->|Reads| C
        D -->|Injects into| E["PromptGenerator"]
    end

    subgraph "Natural Language Space"
        F["Sample Text/Manuscript"] -->|Input| A
        E -->|System Prompt| G["LLM (Claude/GPT)"]
        G -->|Generates| H["Stylized Prose"]
    end
```
**Sources:** `assets/style_library/index.md:1-4`, `style_fingerprint.py` (referenced)

---

## 3. Style Profiles (The Fingerprint)

Each entry in the Style Library is a markdown file containing granular CJK (Chinese-Japanese-Korean) text metrics. These metrics are used by the `NovelChapterWriter` to calibrate the AI's output.

### Key Metrics in a Profile
A typical profile (e.g., `style-dd66a72d.md`) includes:
- **Structural Metrics:** Average sentence length, paragraph length, and dialogue-to-narrative ratio.
- **Punctuation Density:** Per-sentence frequency of commas, periods, question marks, and ellipses.
- **Lexical Fingerprint:** High-frequency 2-3 character phrases that define the "voice."
- **Writing Directives:** Explicit instructions for the LLM (e.g., "maintain 1st person perspective," "keep sentences near 12.42 characters").

**Sources:** `assets/style_library/style-dd66a72d.md:9-37`

---

## 4. Implementation in Chapter Generation

The `NovelChapterWriter` utilizes the Style Library to prevent "Style Drift," a common issue in million-word novels where the AI's prose becomes generic over time.

### Style Enforcement Mechanism
Title: Style Enforcement during Generation
```mermaid
graph LR
    subgraph "novel_chapter_writer.py"
        direction TB
        Config["ConfigManager"] -->|Fetch Profile| Profile["Style Profile (.md)"]
        Profile -->|Extract| Metrics["Avg Sentence Length, Dialogue %"]
        Metrics -->|Format| Prompt["PromptGenerator"]
    end

    subgraph "Prompt Construction"
        Prompt -->|Inject| Rules["'Writing Action Suggestions'"]
        Rules -->|Constraint| Output["Generated Chapter"]
    end
```

### Style Recovery & Recalibration
If the `Quality Gate` (specifically the `style_calibration.md` check) detects a drift from the target metrics:
1. The system triggers a `/风格提取` (Style Extract) on the last 5 successful chapters.
2. A new Style Profile is generated.
3. The `novel_plan.md` and `style_anchor.md` are updated with the new fingerprint to "re-center" the writing agent.

**Sources:** `references/million-word-roadmap.md:30-34`, `assets/style_library/style-dd66a72d.md:33-37`

---

## 5. Summary of Key Files

| File Path | Role |
| :--- | :--- |
| `references/genre-style-matrix.md` | Hard-coded genre benchmarks and selection rules. |
| `assets/style_library/index.md` | Global registry of all extracted style fingerprints. |
| `assets/style_library/style-[hash].md` | Individual style profile containing quantitative metrics. |
| `style_fingerprint.py` | The engine that calculates CJK metrics and generates profiles. |

**Sources:** `assets/style_library/index.md:1-4`, `references/genre-style-matrix.md:1-18`

---

# Page: Supporting Tools & Infrastructure

# Supporting Tools & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/rag-consistency-design.md
- scripts/benchmark_novel_flow.py
- scripts/common.py

</details>



This section provides an overview of the auxiliary scripts, configuration modules, and performance utilities that support the core writing and orchestration engines. These tools ensure the system remains performant at scale, provide deep research capabilities for various genres, and offer benchmarking tools to measure the quality and reliability of the novel generation process.

## Research Agent

The Research Agent is responsible for populating the `02_knowledge_base/` directory with structured information required for world-building and plot consistency. It maps specific genres (e.g., History, Sci-Fi, Urban, Xianxia) to relevant research dimensions and generates search keywords to fill gaps in the current knowledge base.

For details on genre mapping and search keyword generation, see [Research Agent](#8.1).

**Sources:**
- `scripts/research_agent.py`
- `references/rag-consistency-design.md:32-32`

## Common Utilities, Config & Performance

The infrastructure layer provides shared logic for file I/O, configuration management, and performance optimization. 

*   **Common Utilities (`common.py`):** Centralizes file operations like `read_text` [scripts/common.py:39-55](), `write_text` [scripts/common.py:58-76](), and JSON handling [scripts/common.py:83-144](). It also includes specialized novel utilities such as `chapter_no_from_name` [scripts/common.py:239-252]() and `slugify` [scripts/common.py:151-163]().
*   **Config Module (`config.py`):** Manages system-wide settings including `QualityConfig` and `RetrievalConfig`.
*   **Performance Module (`performance.py`):** Implements tokenization with n-gram caching and parallelized index building to handle million-word projects efficiently.

For details on shared helpers and performance tuning, see [Common Utilities, Config & Performance](#8.2).

**Sources:**
- `scripts/common.py:1-292`

## Benchmarking & Novel Analyzer

To maintain a high standard of output, the system includes tools for automated evaluation and post-hoc analysis.

*   **Benchmark Tool:** The `benchmark_novel_flow.py` script executes multi-round evaluations of the `continue-write` command [scripts/benchmark_novel_flow.py:82-88](). It tracks critical metrics such as `gate_pass_rate`, `avg_runtime_ms`, and `ok_rate` [scripts/benchmark_novel_flow.py:102-113]().
*   **Novel Analyzer:** A post-processing tool that generates `novel-analyzer.json` and `.md` reports, providing a bird's-eye view of plot density, character appearances, and pacing across the entire manuscript.

For details on metric tracking and analysis reports, see [Benchmarking & Novel Analyzer](#8.3).

**Sources:**
- `scripts/benchmark_novel_flow.py:1-128`

## System Integration: Infrastructure to Code

The following diagram illustrates how the infrastructure modules support the high-level commands and the underlying file system.

### Infrastructure Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (Commands)"
        C1["/继续写 (continue-write)"]
        C2["/一键开书 (one-click)"]
    end

    subgraph "Code Entity Space (Infrastructure)"
        B1["benchmark_novel_flow.py"]
        U1["common.py"]
        R1["plot_rag_retriever.py"]
        S1["story_index.json"]
    end

    subgraph "Storage (File System)"
        D1["00_memory/"]
        D2["02_knowledge_base/"]
    end

    C1 -->|Uses| R1
    C1 -->|Metrics tracked by| B1
    R1 -->|Updates| S1
    S1 -->|Stored in| D1
    U1 -->|Provides I/O for| C2
    C2 -->|Initializes| D2
```
**Sources:**
- `scripts/benchmark_novel_flow.py:16-16`
- `scripts/common.py:30-36`
- `references/rag-consistency-design.md:28-32`

### Performance & Retrieval Flow
```mermaid
graph LR
    subgraph "Processing Layer"
        T1["Tokenizer (performance.py)"]
        R2["plot_rag_retriever.py"]
    end

    subgraph "Data Structures"
        M1["entity_chapter_map.json"]
        M2["chapter_meta/*.meta.json"]
    end

    subgraph "Metrics"
        B2["eval_baseline.json"]
    end

    R2 -->|Refers to| M1
    R2 -->|Refers to| M2
    T1 -->|Optimizes| R2
    R2 -->|Performance logged in| B2
```
**Sources:**
- `references/rag-consistency-design.md:28-32`
- `scripts/benchmark_novel_flow.py:115-117`

## Child Pages
- [Research Agent](#8.1)
- [Common Utilities, Config & Performance](#8.2)
- [Benchmarking & Novel Analyzer](#8.3)

---

# Page: Research Agent

# Research Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/adaptation-workflow.md
- references/research-guide.md

</details>



The Research Agent is a specialized subsystem responsible for bridging the gap between a novel's creative requirements and factual or genre-specific knowledge. It automates the process of identifying knowledge gaps, generating targeted search queries based on genre conventions, and structuring retrieved information into the project's knowledge base.

## Overview and Purpose

The primary goal of `research_agent.py` is to ensure that the AI novelist has access to high-quality, grounded data—whether it be historical facts for a "History" (历史) novel or power system logic for a "Xuanhuan" (玄幻) story. It operates both as a standalone utility and as an integrated step in the automated writing pipeline.

### Key Capabilities
*   **Genre-Aware Dimension Mapping**: Tailors research focus based on the novel's genre (e.g., focusing on "Social Customs" for Urban novels vs. "Power Systems" for Xianxia). [references/research-guide.md:28-31]()
*   **Knowledge Gap Detection**: Analyzes current chapter goals against existing memory to identify what information is missing. [references/research-guide.md:33-34]()
*   **Structured Storage**: Automatically routes research findings into specific files within `02_knowledge_base/`. [references/research-guide.md:40-48]()
*   **Search Keyword Generation**: Produces optimized search strings for various AI tool search engines (Claude Code WebSearch, etc.). [references/research-guide.md:58-63]()

Sources: [references/research-guide.md:1-15](), [references/research-guide.md:28-38]()

---

## Data Flow: From Topic to Knowledge Base

The Research Agent follows a structured flow from identifying a research need to persisting the data.

### Research Execution Logic
The following diagram illustrates how `research_agent.py` coordinates with the project structure and external search tools.

**Research Agent Workflow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Topic["User Topic / Chapter Goal"]
        Genre["Genre (e.g., 历史, 科幻)"]
    end

    subgraph "Code Entity Space: research_agent.py"
        Gaps["gaps() Function"]
        Keywords["keywords() Function"]
        Plan["plan() Function"]
        Store["store() Function"]
    end

    subgraph "File System: 02_knowledge_base/"
        KB1["10_worldbuilding.md"]
        KB2["11_research_data.md"]
        KB3["12_style_skills.md"]
    end

    Topic --> Gaps
    Genre --> Keywords
    Gaps --> Plan
    Keywords --> Plan
    Plan -- "Search Queries" --> SearchEngine["External Search (WebSearch)"]
    SearchEngine -- "Raw Content" --> Store
    Store -- "Category Routing" --> KB1
    Store -- "Category Routing" --> KB2
    Store -- "Category Routing" --> KB3
```
Sources: [references/research-guide.md:9-15](), [references/research-guide.md:26-38](), [references/research-guide.md:40-48]()

---

## Implementation Details

### Genre-to-Research Mapping
The agent utilizes a mapping system to determine which "dimensions" are critical for a specific genre. This ensures that a historical novel prioritizes "Official Ranks" and "Geography" while a Sci-Fi novel prioritizes "Scientific Principles."

| Genre (题材) | Primary Research Dimensions |
| :--- | :--- |
| **历史 (History)** | Dynastic systems, social customs, historical figures, geography. |
| **玄幻/仙侠 (Fantasy)** | Power levels, cultivation logic, sect hierarchies, mythical items. |
| **都市 (Urban)** | Professional terminology, industry trends, legal/medical facts. |
| **科幻 (Sci-Fi)** | Physics theories, futuristic technology, alien biology. |

Sources: [references/research-guide.md:28-31](), [references/adaptation-workflow.md:21-24]()

### Research Depth Levels
The agent supports three tiers of research depth, which control the number of keywords generated and the exhaustiveness of the plan. [references/research-guide.md:18-22]()

| Depth | Keyword Count | Use Case |
| :--- | :---: | :--- |
| `quick` | 5 | Single concept lookup or minor fact-check. |
| `standard` | 15 | Default setting for pre-writing research. |
| `deep` | 30 | Major world-building or complex plot setup. |

Sources: [references/research-guide.md:18-22]()

---

### Knowledge Base Routing
When research content is stored via the `store` command, the agent uses category keywords to determine the destination file in `02_knowledge_base/`.

| Category Keywords | Target File |
| :--- | :--- |
| Worldview, Systems, Settings | `02_knowledge_base/10_worldbuilding.md` |
| History, Geography, Background | `02_knowledge_base/11_research_data.md` |
| Writing Techniques, Style | `02_knowledge_base/12_style_skills.md` |
| References, Analysis | `02_knowledge_base/13_reference_materials.md` |

Sources: [references/research-guide.md:40-48]()

---

## Integration with Writing Pipeline

The Research Agent is tightly integrated with `novel_flow_executor.py`. When the `--auto-research` flag is used during the `continue-write` command, the system triggers a "Pre-write Gap Detection" phase. [references/research-guide.md:49-56]()

**Auto-Research Integration**
```mermaid
sequenceDiagram
    participant Executor as novel_flow_executor.py
    participant Agent as research_agent.py
    participant KB as 02_knowledge_base/

    Executor->>Agent: gaps(chapter_goal)
    Agent->>KB: Scan existing data
    Agent-->>Executor: Return Knowledge Gaps
    Note over Executor, Agent: If gaps exist and --auto-research is ON
    Executor->>Agent: plan(topic, genre)
    Agent-->>Executor: Search Keywords
    Executor->>Search: Execute Web Search
    Search-->>Executor: Content
    Executor->>Agent: store(content, category)
    Agent->>KB: Update .md files
```
Sources: [references/research-guide.md:49-56](), [references/research-guide.md:33-38]()

---

## Command Reference

### Generating Search Keywords
Used to get a list of optimized strings for manual or automated searching.
```bash
python3 scripts/research_agent.py keywords --genre <genre> --topic "<topic>"
```
[references/research-guide.md:27-28]()

### Detecting Knowledge Gaps
Analyzes the chapter's objective to see if the knowledge base is sufficient.
```bash
python3 scripts/research_agent.py gaps --project-root <dir> --chapter-goal "<goal>"
```
[references/research-guide.md:33-34]()

### Storing Research Data
Persists information into the structured knowledge base.
```bash
python3 scripts/research_agent.py store \
  --project-root <dir> \
  --category "<category>" \
  --content "<content>" \
  --source "<url>"
```
[references/research-guide.md:36-38]()

---

## Special Use Case: Novel Adaptation (Deconstruction)
The Research Agent also supports the `/拆书` (Deconstruct Novel) workflow. In this mode, it is used to:
1.  Query basic information about an existing novel (themes, characters, core plot). [references/adaptation-workflow.md:16-19]()
2.  Search for professional book reviews and structural analyses. [references/adaptation-workflow.md:18-19]()
3.  Summarize these into a "Deconstruction Report" which serves as the foundation for "Guided Modification" (魔改). [references/adaptation-workflow.md:26-37]()

Sources: [references/adaptation-workflow.md:11-24](), [references/adaptation-workflow.md:39-60]()

---

# Page: Common Utilities, Config & Performance

# Common Utilities, Config & Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CLAUDE.md
- scripts/common.py
- scripts/performance.py

</details>



This section documents the foundational infrastructure of the Novel Creator Skill. It covers shared utility functions for file and text manipulation, centralized configuration management, and performance-optimized components designed to handle million-word novel projects.

## 1. Common Utilities (`common.py`)

The `common.py` module serves as the central repository for shared logic, ensuring consistency across the various specialized agents and executors in the system [scripts/common.py:1-6]().

### 1.1 File System & JSON Operations
The system employs "safe" wrappers for I/O to handle common issues like encoding mismatches or missing directories.

| Function | Role | Implementation Detail |
| :--- | :--- | :--- |
| `ensure_dir` | Directory Management | Recursively creates paths using `pathlib.Path.mkdir` [scripts/common.py:30-36](). |
| `read_text` | Safe Reading | Handles `UnicodeDecodeError` by falling back to "replace" mode [scripts/common.py:39-56](). |
| `write_text` | Atomic-like Writing | Ensures parent directories exist and adds a trailing newline [scripts/common.py:58-76](). |
| `load_json` | Schema Validation | Supports `required_keys` validation and returns defaults on failure [scripts/common.py:83-121](). |
| `save_json` | Data Persistence | Uses `ensure_ascii=False` to preserve Chinese characters [scripts/common.py:123-144](). |

### 1.2 Text Processing & Chapter Helpers
Novel-specific utilities handle character counting and chapter filename parsing.

*   **Character Counting**: `count_chars` provides two modes: `include_spaces=False` (default) counts only CJK characters `[\u4e00-\u9fff]`, while `True` counts all non-whitespace characters [scripts/common.py:171-192]().
*   **Slugify**: `slugify` converts titles into filename-friendly strings, preserving CJK characters while replacing others with hyphens [scripts/common.py:151-164]().
*   **Chapter Parsing**: `chapter_no_from_name` uses the `_CHAPTER_NO_RE` regex (`第(\d+)章`) to extract sequence numbers from filenames like "第15章 突破.md" [scripts/common.py:239-252]().

**Entity Mapping: Text Utilities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Chapter Title: '第15章 突破'"]
        B["Raw Manuscript Text"]
        C["File Path: '03_manuscript/...'"]
    end

    subgraph "Code Entity Space (common.py)"
        A --> D["chapter_no_from_name()"]
        D --> E["int: 15"]
        B --> F["count_chars(include_spaces=False)"]
        F --> G["int: CJK_Count"]
        C --> H["file_sha1()"]
        H --> I["str: SHA1_Hash"]
    end
```
Sources: [scripts/common.py:151-252]()

---

## 2. Configuration Management (`config.py`)

`config.py` centralizes the constants and quality thresholds used by the gate system and RAG retriever.

### 2.1 Quality & Retrieval Constants
The system defines strict boundaries for content quality and retrieval behavior.

*   **QualityConfig**: Defines the `MIN_CHAPTER_CHARS` (typically 1500-2000) and `MAX_PARAGRAPH_REPEAT_RATIO` (0.10) used by `chapter_gate_check.py` [scripts/config.py:10-25]().
*   **RetrievalConfig**: Sets the `COARSE_K` (candidate count) and `FINE_K` (final top-k) for the two-stage RAG process [scripts/config.py:30-45]().

### 2.2 Environment Overrides
The configuration supports environment variable overrides (e.g., `NOVEL_API_KEY`, `NOVEL_MODEL_NAME`) to allow flexible deployment across different AI providers (Kimi, GPT-4, Claude) without modifying the codebase [scripts/config.py:50-70]().

Sources: [scripts/config.py:1-70]()

---

## 3. Performance Optimization (`performance.py`)

To support million-word novels, the `performance.py` module provides optimized algorithms for tokenization and indexing [scripts/performance.py:1-8]().

### 3.1 High-Performance Tokenizer
The `Tokenizer` class implements a CJK-aware n-gram extraction strategy with an LRU cache.

*   **N-Gram Strategy**: It extracts 2-gram, 3-gram, and 4-gram sequences from Chinese text blocks identified by `_CHARS_RE` [scripts/performance.py:77-89]().
*   **Caching**: The `_get_ngrams` method caches results in `self._ngram_cache`. This optimization reduces tokenization time for 1 million words from ~8.5s to ~2.1s (a 4x speedup) [scripts/performance.py:41-65]().
*   **Generators**: `tokenize_generator` provides a memory-friendly alternative for processing massive text streams without loading all tokens into RAM [scripts/performance.py:95-121]().

### 3.2 Parallel Processing
The `ParallelProcessor` class abstracts `ProcessPoolExecutor` and `ThreadPoolExecutor` to accelerate CPU-intensive tasks like building the RAG index for hundreds of chapters [scripts/performance.py:141-175]().

**System Architecture: Performance Flow**
```mermaid
graph LR
    subgraph "Data Input"
        DATA["Raw Chapter Files (MD)"]
    end

    subgraph "Performance Layer (performance.py)"
        DATA --> PROC["ParallelProcessor.map()"]
        PROC --> TOK["Tokenizer.tokenize()"]
        TOK --> CACHE["_ngram_cache (LRU)"]
    end

    subgraph "Output Space"
        CACHE --> INDEX["story_index.json"]
        CACHE --> SEARCH["Fast BM25 Search"]
    end
    
    style PROC stroke-dasharray: 5 5
```
Sources: [scripts/performance.py:26-133](), [scripts/performance.py:141-175]()

## 4. Summary of Key Entities

| File | Primary Class/Function | Purpose |
| :--- | :--- | :--- |
| `common.py` | `load_json` / `save_json` | Robust state persistence for `.flow/` and `00_memory/` [scripts/common.py:83-144](). |
| `common.py` | `chapter_no_from_name` | Essential for ordering the manuscript during RAG builds [scripts/common.py:239-252](). |
| `performance.py` | `Tokenizer` | Core engine for the `plot_rag_retriever.py` BM25 implementation [scripts/performance.py:26-93](). |
| `performance.py` | `ParallelProcessor` | Used to parallelize chapter metadata extraction and indexing [scripts/performance.py:141-158](). |

Sources: [scripts/common.py:1-252](), [scripts/performance.py:1-200]()

---

# Page: Benchmarking & Novel Analyzer

# Benchmarking & Novel Analyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 00_memory/retrieval/flow_metrics.json
- 00_memory/retrieval/flow_metrics_summary.json
- references/rag-consistency-design.md
- scripts/benchmark_novel_flow.py

</details>



The **Benchmarking & Novel Analyzer** subsystem provides the infrastructure for measuring the performance, reliability, and quality of the novel generation pipeline. It enables automated evaluation of the `novel_flow_executor.py` through multi-round stress testing and post-hoc analysis of execution metrics stored in `flow_metrics.json`.

## 1. Automated Benchmarking Flow

The benchmarking process is driven by `scripts/benchmark_novel_flow.py`, which simulates multiple writing rounds to establish a performance baseline. It measures how effectively the system handles plot queries, the efficiency of the RAG retrieval system, and the success rate of the Quality Gate.

### Execution Logic
1.  **Initialization**: If the project does not exist, it triggers the `one-click` (一键开书) command to set up the directory structure and initial plan [scripts/benchmark_novel_flow.py:66-77]().
2.  **Multi-Round Execution**: It iterates through a series of plot queries (either default or provided via a JSON file) and executes the `continue-write` (继续写) command for each [scripts/benchmark_novel_flow.py:80-88]().
3.  **Metric Collection**: After each round, it captures the raw JSON output from the executor to extract runtime data and retrieval statistics [scripts/benchmark_novel_flow.py:89-99]().
4.  **Baseline Generation**: It aggregates the results into a summary file `00_memory/retrieval/eval_baseline.json` [scripts/benchmark_novel_flow.py:115-117]().

### Benchmark Data Flow
The following diagram illustrates how the benchmark script interacts with the core executor and the filesystem.

**Benchmark Execution Sequence**
```mermaid
graph TD
    subgraph "Benchmark Environment"
        B["benchmark_novel_flow.py"]
    end

    subgraph "Code Entity Space"
        E["novel_flow_executor.py"]
        RAG["plot_rag_retriever.py"]
    end

    subgraph "Filesystem (00_memory/retrieval/)"
        EB["eval_baseline.json"]
        FM["flow_metrics.json"]
    end

    B -- "subprocess.run([sys.executable, EXECUTOR, ...])" --> E
    E -- "Retrieval Stats" --> RAG
    E -- "JSON Output" --> B
    B -- "Aggregate Stats" --> EB
    E -- "Append Run Data" --> FM
```
Sources: [scripts/benchmark_novel_flow.py:15-32](), [scripts/benchmark_novel_flow.py:82-99](), [00_memory/retrieval/flow_metrics.json:1-15]()

## 2. Key Metrics & Tracking

The system tracks several critical Key Performance Indicators (KPIs) to ensure the stability of the writing process. These are persisted in `flow_metrics.json` and summarized in `flow_metrics_summary.json`.

### Metric Definitions
| Metric | Description | Source |
| :--- | :--- | :--- |
| `ok_rate` | Percentage of runs that completed without a fatal system error. | [scripts/benchmark_novel_flow.py:106]() |
| `gate_pass_rate` | Percentage of chapters that successfully passed the Quality Gate (publish-ready). | [scripts/benchmark_novel_flow.py:107]() |
| `avg_runtime_ms` | Average time taken to generate a chapter and run the gate. | [scripts/benchmark_novel_flow.py:110]() |
| `retry_rate` | Frequency of `auto_retry_actions` triggered by gate failures. | [scripts/benchmark_novel_flow.py:108]() |
| `idempotent_hit_rate` | Rate at which the system skipped generation due to existing valid drafts. | [scripts/benchmark_novel_flow.py:109]() |

### Metric Persistence
Every execution of the `novel_flow_executor.py` appends a record to `00_memory/retrieval/flow_metrics.json` [00_memory/retrieval/flow_metrics.json:1-15](). This data includes:
*   **Context Efficiency**: `retrieval_context_chars` and `retrieval_candidates` to monitor RAG performance [00_memory/retrieval/flow_metrics.json:9-10]().
*   **System Resilience**: `auto_retry_actions_count` to track how often the system must self-correct [00_memory/retrieval/flow_metrics.json:11]().

Sources: [00_memory/retrieval/flow_metrics.json:1-15](), [00_memory/retrieval/flow_metrics_summary.json:1-11](), [scripts/benchmark_novel_flow.py:101-113]()

## 3. Post-Hoc Analysis: Novel Analyzer

The **Novel Analyzer** (conceptualized as the tool generating `novel-analyzer.json/md`) provides a post-generation audit of the novel's consistency and RAG effectiveness. It leverages the "Retrieval-Pre-Check + Quality-Post-Gate" architecture to identify where the long-term consistency might be failing.

### Analysis Components
1.  **RAG Effectiveness**: Evaluates if the `plot_rag_retriever.py` correctly identified relevant characters and events before writing [references/rag-consistency-design.md:16-23]().
2.  **Metadata Audit**: Checks the `chapter_meta/*.meta.json` files for correct entity mapping and keyword overlap [references/rag-consistency-design.md:31]().
3.  **Consistency Gap Detection**: Compares the `next_plot_context.md` suggestions against the final `quality_report.md` to find logic drift [references/rag-consistency-design.md:32-38]().

### Consistency Validation Logic
The analyzer looks for the following sequence to validate a "Healthy" chapter:
1.  **Pre-write**: Metadata filtering (Top-K=4) identifies candidate chapters [references/rag-consistency-design.md:17-19]().
2.  **Execution**: Fixed reading of `novel_plan.md` and `novel_state.md` combined with RAG hits [references/rag-consistency-design.md:24]().
3.  **Post-write**: Update of `story_index.json` and `entity_chapter_map.json` [references/rag-consistency-design.md:28-30]().

**Analyzer Logic Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        P["Plot Idea"]
        C["Chapter Text"]
        R["Consistency Report"]
    end

    subgraph "Code Entity Space"
        RAG["plot_rag_retriever.py"]
        GATE["chapter_gate_check.py"]
        BM["benchmark_novel_flow.py"]
    end

    P -- "Input Query" --> RAG
    RAG -- "Context Injection" --> C
    C -- "Validation" --> GATE
    GATE -- "Metric: gate_pass_rate" --> BM
    GATE -- "Output" --> R
```
Sources: [references/rag-consistency-design.md:4-14](), [references/rag-consistency-design.md:38](), [scripts/benchmark_novel_flow.py:93-107]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/novel_flow_executor.py
- scripts/test_novel_flow_executor.py
- scripts/tests/test_content_expansion_engine.py
- scripts/tests/test_dynamic_draft_generator.py
- scripts/tests/test_integration.py
- scripts/tests/test_long_term_context_manager.py
- scripts/tests/test_p01_duplicate_detection.py

</details>



The testing infrastructure for the `novel-creator-skill` is located primarily in `scripts/tests/` and provides a combination of unit tests for individual subsystems and end-to-end integration tests for the full orchestration logic. The suite ensures that quality gates, memory management, and content generation remain consistent across updates.

### Test Suite Overview

The test suite covers the following core areas:
- **Draft Generation**: Validating that the `DynamicDraftGenerator` produces appropriate templates for different story stages (Opening, Rising, Climax, etc.) [scripts/tests/test_dynamic_draft_generator.py:46-54]().
- **Content Expansion**: Ensuring the `ContentExpansionEngine` correctly increases word count through dialogue enrichment and scene detail without losing plot facts [scripts/tests/test_content_expansion_engine.py:86-96]().
- **Context Management**: Verifying that the `LongTermContextManager` maintains correct sliding windows of chapter summaries and character states [scripts/tests/test_long_term_context_manager.py:54-67]().
- **Quality Gates**: Testing the `novel_flow_executor.py` quality evaluation logic, specifically for duplicate detection and paragraph variance [scripts/tests/test_p01_duplicate_detection.py:49-112]().

### Integration Testing Flow

The primary integration test, `test_novel_flow_executor.py`, performs end-to-end regression by simulating the `/一键开书` (one-click) and `/继续写` (continue-write) commands in a temporary directory environment [scripts/test_novel_flow_executor.py:29-50]().

#### System-to-Code Mapping: Execution Flow
The following diagram illustrates how the test suite interacts with the core execution entities.

**Integration Test Execution Path**
```mermaid
graph TD
    subgraph "Test Space"
        TEST["test_novel_flow_executor.py"]
        TMP["tempfile.mkdtemp"]
    end

    subgraph "Code Entity Space"
        EXEC["novel_flow_executor.py"]
        ONE_CLICK["one-click command"]
        CONT_WRITE["continue-write command"]
        GATE["evaluate_quality()"]
    end

    TEST -->|"subprocess.run"| EXEC
    EXEC --> ONE_CLICK
    EXEC --> CONT_WRITE
    CONT_WRITE --> GATE
    ONE_CLICK -->|"Init FS"| TMP
    GATE -->|"Check Metrics"| TMP
```
Sources: [scripts/test_novel_flow_executor.py:17-26](), [scripts/test_novel_flow_executor.py:35-46](), [scripts/novel_flow_executor.py:228-230]()

### Quality Gate Validation

A critical component of the testing suite is the validation of the Quality Gate. The tests specifically target "P0" issues, such as AI-generated text repeating paragraphs. The `evaluate_quality` function is tested against high-duplicate content to ensure it triggers a `paragraph_unique_ratio` failure [scripts/tests/test_p01_duplicate_detection.py:92-112]().

**Quality Metric Mapping**
| Metric Name | Code Entity / Constant | Threshold / Logic |
| :--- | :--- | :--- |
| Unique Paragraph Ratio | `paragraph_unique_ratio` | Must be >= 0.85 [scripts/tests/test_p01_duplicate_detection.py:160-161]() |
| Max Repeat Count | `max_duplicate_paragraph_repeat` | Typically <= 2 [scripts/tests/test_p01_duplicate_detection.py:162-163]() |
| Min Paragraphs | `min_paragraphs` | Configurable per command [scripts/test_novel_flow_executor.py:176-177]() |
| Sentence Count | `min_sentences` | Validates narrative density [scripts/tests/test_p01_duplicate_detection.py:89]() |

### Running Tests

Tests are designed to be run using the standard Python `unittest` framework. 

1. **Unit Tests**: Run individual subsystem tests.
   - `python3 scripts/tests/test_dynamic_draft_generator.py`
   - `python3 scripts/tests/test_content_expansion_engine.py`
2. **Integration Tests**: Run the full flow regression.
   - `python3 scripts/test_novel_flow_executor.py` [scripts/test_novel_flow_executor.py:1-2]()
3. **End-to-End Integration**: Use the consolidated integration script.
   - `python3 scripts/tests/test_integration.py` [scripts/tests/test_integration.py:7-8]()

### Relationship to Subsystems

The testing suite acts as the final arbiter for the **Quality Gate System** (Section 4) and validates the data integrity of the **Memory & Consistency System** (Section 5). For instance, `test_long_term_context_integration` ensures that the `LongTermContextManager` correctly identifies milestones like Chapter 50 or 100, which triggers specific summary and refresh logic [scripts/tests/test_integration.py:108-129]().

For detailed breakdowns of each test file and specific test cases, see [Unit & Integration Tests](#9.1).

Sources: [scripts/novel_flow_executor.py:67-73](), [scripts/test_novel_flow_executor.py:1-25](), [scripts/tests/test_integration.py:1-22](), [scripts/tests/test_p01_duplicate_detection.py:1-47]()

---

# Page: Unit & Integration Tests

# Unit & Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/tests/test_content_expansion_engine.py
- scripts/tests/test_dynamic_draft_generator.py
- scripts/tests/test_integration.py
- scripts/tests/test_long_term_context_manager.py
- scripts/tests/test_p01_duplicate_detection.py

</details>



The testing suite for the `novel-creator-skill` is designed to ensure the reliability of the automated writing pipeline, memory consistency, and the quality gate system. It comprises unit tests for individual components and integration tests that simulate end-to-end (E2E) workflows.

## 1. Writing Pipeline Component Tests

These tests focus on the generation and expansion logic used to create manuscript content.

### 1.1. Dynamic Draft Generator
The `test_dynamic_draft_generator.py` file validates the `DynamicDraftGenerator` class, which selects templates based on the current stage of the novel.

*   **Stage Determination**: Tests if the generator correctly maps chapter numbers to writing stages: `opening` (1-10), `rising` (11-30), `climax_building` (31-50), and `sustaining` (51+) [scripts/tests/test_dynamic_draft_generator.py:46-59]().
*   **Milestone Detection**: Ensures that key chapters (50, 100, 150, 200) are flagged as milestones to trigger specific summary and transition logic [scripts/tests/test_dynamic_draft_generator.py:60-71]().
*   **Draft Content**: Verifies that generated drafts contain stage-specific keywords and structure [scripts/tests/test_dynamic_draft_generator.py:73-119]().

### 1.2. Content Expansion Engine
The `test_content_expansion_engine.py` validates the `ContentExpansionEngine` and its five core strategies: `scene_expansion`, `dialogue_enrichment`, `psychological_depth`, `action_detail`, and `transition_smoothing` [scripts/tests/test_content_expansion_engine.py:147-160]().

*   **Heuristic Analysis**: Tests functions like `_needs_scene_expansion` and `_needs_dialogue` which analyze text density to decide if expansion is required [scripts/tests/test_content_expansion_engine.py:50-69]().
*   **Priority Ranking**: Validates `_analyze_expansion_priorities`, which assigns weights to different expansion strategies based on the current draft's deficiencies [scripts/tests/test_content_expansion_engine.py:162-175]().

**Sources**: [scripts/tests/test_dynamic_draft_generator.py:20-23](), [scripts/tests/test_content_expansion_engine.py:19-23]()

---

## 2. Memory & Context Tests

These tests ensure that the AI maintains a "long-term memory" and consistent character states across thousands of words.

### 2.1. Long-Term Context Manager
The `test_long_term_context_manager.py` file covers the `LongTermContextManager` class.

*   **Window Calculation**: Validates that the context window size (number of previous chapters retrieved) increases as the novel progresses (e.g., 3 chapters for `opening`, 10 for `sustaining`) [scripts/tests/test_long_term_context_manager.py:54-67]().
*   **Refresh Logic**: Tests `should_refresh_context`, which triggers a full context rebuild every 10 chapters or at milestones [scripts/tests/test_long_term_context_manager.py:76-88]().
*   **Caching**: Ensures that `get_context_for_chapter` returns cached `LongTermContext` objects unless a `force_refresh` is requested [scripts/tests/test_long_term_context_manager.py:111-127]().

**Sources**: [scripts/tests/test_long_term_context_manager.py:21-27]()

---

## 3. Quality Gate & Duplicate Detection

The Quality Gate is the primary defense against AI-generated artifacts like repetitive phrasing or lack of dialogue.

### 3.1. Paragraph Duplicate Detection (P0-01)
The `test_p01_duplicate_detection.py` file targets the `evaluate_quality` function in `novel_flow_executor.py` to prevent "thought loops" where the AI repeats the same paragraph multiple times.

*   **Failure Thresholds**: Validates that chapters with less than 85% unique paragraphs (calculated as `paragraph_unique_ratio`) fail the gate [scripts/tests/test_p01_duplicate_detection.py:49-115]().
*   **Repeat Limits**: Ensures that any single paragraph repeating more than twice triggers a failure via `max_duplicate_paragraph_repeat` [scripts/tests/test_p01_duplicate_detection.py:104-112]().

### 3.2. Integration & E2E Workflow
The `test_integration.py` file simulates the full movement of data through the system.

| Step | Function/Entity | Purpose |
| :--- | :--- | :--- |
| 1 | `generate_chapter_draft` | Creates initial structure based on stage. |
| 2 | `get_long_term_context` | Pulls recent summaries and character states. |
| 3 | `expand_chapter_content` | Enriches the draft using the expansion engine. |
| 4 | `evaluate_quality` | Runs the gate checks (char count, dialogue ratio). |

**Sources**: [scripts/tests/test_p01_duplicate_detection.py:49-51](), [scripts/tests/test_integration.py:162-191]()

---

## 4. System Entity Mapping

The following diagrams bridge the gap between high-level testing concepts and the specific code entities they exercise.

### Test Coverage Architecture
This diagram maps the test files to the core system classes they validate.

```mermaid
graph TD
    subgraph "Test_Suite"
        T1["test_dynamic_draft_generator.py"]
        T2["test_content_expansion_engine.py"]
        T3["test_long_term_context_manager.py"]
        T4["test_p01_duplicate_detection.py"]
        T5["test_integration.py"]
    end

    subgraph "Core_Entities"
        C1["DynamicDraftGenerator"]
        C2["ContentExpansionEngine"]
        C3["LongTermContextManager"]
        C4["evaluate_quality()"]
        C5["generate_chapter_draft()"]
    end

    T1 -- "validates" --> C1
    T2 -- "validates" --> C2
    T3 -- "validates" --> C3
    T4 -- "exercises" --> C4
    T5 -- "orchestrates" --> C5
    T5 -- "orchestrates" --> C2
```
**Sources**: [scripts/tests/test_dynamic_draft_generator.py:20-21](), [scripts/tests/test_content_expansion_engine.py:19-20](), [scripts/tests/test_long_term_context_manager.py:21-22](), [scripts/tests/test_p01_duplicate_detection.py:51]()

### Quality Gate Data Flow (Test Perspective)
This diagram illustrates how `test_p01_duplicate_detection.py` mocks data to verify the gate logic.

```mermaid
sequenceDiagram
    participant T as test_p01_duplicate_detection.py
    participant E as evaluate_quality()
    participant R as Quality_Report (JSON)

    T->>T: "Construct duplicate_paragraph"
    T->>E: "Call with chapter_content & Namespace(args)"
    E->>E: "Calculate paragraph_unique_ratio"
    E->>E: "Calculate max_duplicate_paragraph_repeat"
    E-->>T: "Return result dict"
    T->>T: "assertIn('paragraph_unique_ratio', result)"
    T->>T: "assertFalse(result['passed'])"
```
**Sources**: [scripts/tests/test_p01_duplicate_detection.py:53-112]()

## 5. Execution
Tests are executed using `unittest`. Individual test files can be run directly from the command line:
`python3 scripts/tests/test_integration.py` [scripts/tests/test_integration.py:7]().

**Sources**: [scripts/tests/test_integration.py:1-8]()

---

# Page: Development Plans & Architecture Docs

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

# Page: Architecture & Implementation Plans

# Architecture & Implementation Plans

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/plans/2026-03-01-v8-auto-write-design.md
- docs/plans/2026-03-08-300w-architecture-design.md
- docs/plans/2026-03-08-300w-implementation-plan.md
- docs/plans/2026-03-08-skill-quality-fixes.md
- docs/reports/2026-03-04-novel-creator-skill-audit-report.md
- plans/2026-03-09-100-point-fixes.md
- references/user-guide.md
- scripts/auto_novel_writer.py

</details>



This page documents the internal design specifications, implementation roadmaps, and quality improvement plans that guide the evolution of the Novel Creator Skill. It covers the architectural transition to support million-word long-form fiction, the Phase A/B integration strategy, and the "100-point" fix plan designed to eliminate technical debt and ensure system reliability.

## 300W Architecture Design

The v10.0 architecture is designed to support novels up to 3,000,000 words while maintaining plot consistency and human-like prose quality [docs/plans/2026-03-08-300w-architecture-design.md:1-3](). The core philosophy shifts from manual parameter tuning to **Maximum Automation**, where advanced features like RAG, Knowledge Graphs, and Style Fingerprinting are enabled by default [docs/plans/2026-03-08-300w-architecture-design.md:7-12]().

### The 16-Step Pipeline
The `continue-write` command has been expanded into a 16-step automated pipeline that spans three phases: Pre-writing, Writing, and Gatekeeping [docs/plans/2026-03-08-300w-architecture-design.md:17-44]().

**Data Flow: From Context to Prose**

```mermaid
graph TD
    subgraph PreWriting ["1. Pre-Writing Phase"]
        A["plot_rag_retriever"] --> B["story_graph_builder: generate-context"]
        B --> C["outline_anchor: check"]
        C --> D["anti_resolution: check"]
        D --> E["event_matrix: recommend"]
        E --> F["Merged Writing Query"]
    end

    subgraph Writing ["2. Writing Phase"]
        F --> G["beat_sheet_generator"]
        G --> H["LLM/Template Expansion"]
        H --> I["chapter_synthesizer: merge"]
    end

    subgraph Gatekeeping ["3. Gatekeeping Phase"]
        I --> J["text_humanizer: detect"]
        J -- "High AI Pattern" --> K["Auto-Humanize Loop"]
        K --> L["Quality Gate Check"]
    end

    subgraph PostWriting ["4. Post-Writing Phase"]
        L -- "Passed" --> M["story_graph_updater: apply"]
        M --> N["outline_anchor: advance"]
        N --> O["style_fingerprint: update (Every 10 Ch)"]
        O --> P["plot_rag_retriever: build"]
    end
```
**Sources:** [docs/plans/2026-03-08-300w-architecture-design.md:17-44](), [scripts/novel_flow_executor.py:1029-1035]()

## Implementation Roadmap (Phase A/B)

The implementation is divided into two primary phases to ensure data integrity before upgrading writing quality [docs/plans/2026-03-08-300w-architecture-design.md:147-152]().

### Phase A: Data Loop Closure
Phase A focuses on making the Knowledge Graph and Outline Anchors "read-write" rather than just "write-only."
*   **Knowledge Graph Integration**: Added `generate-context` to `story_graph_builder.py` to extract character locations, statuses, and unresolved foreshadowing into the prompt [docs/plans/2026-03-08-300w-implementation-plan.md:42-50]().
*   **Automatic Advancement**: The `outline_anchor_manager.py` now automatically calls `advance` after a chapter passes the gate, ensuring the plot window moves forward [docs/plans/2026-03-08-300w-architecture-design.md:102-109]().

### Phase B: Writing Quality Pipeline
Phase B introduces the **Beat Sheet Pipeline**, which decomposes a chapter into 5-8 micro-moments (Beats) before expansion [docs/plans/2026-03-08-300w-architecture-design.md:79-89]().
*   **Humanizer Loop**: If `text_humanizer.py` detects a high AI severity, the system triggers an automatic rewrite loop (up to 2 rounds) before the final gate check [docs/plans/2026-03-08-300w-architecture-design.md:69-77]().

**Sources:** [docs/plans/2026-03-08-300w-implementation-plan.md:13-152](), [docs/plans/2026-03-08-300w-architecture-design.md:147-152]()

## 100-Point Fixes Plan

To reach a "100-point" quality score, the system addressed several critical integration gaps identified during audits [plans/2026-03-09-100-point-fixes.md:1-5]().

| Fix ID | Priority | Target Entity | Issue Description | Resolution |
| :--- | :--- | :--- | :--- | :--- |
| **Fix 1** | P0 | `novel_flow_executor.py` | Humanizer key mismatch (`humanize_prompt` vs `prompt`) [plans/2026-03-09-100-point-fixes.md:13-19]() | Aligned key names to enable auto-correction loop. |
| **Fix 2** | P0 | `novel_flow_executor.py` | `BEAT_SHEET_STUB` not recognized as draft [plans/2026-03-09-100-point-fixes.md:23-33]() | Updated `chapter_is_draft_stub()` to detect beat sheet markers. |
| **Fix 3** | P1 | `cmd_one_click` | Graph/Anchor files not initialized [plans/2026-03-09-100-point-fixes.md:36-42]() | Forced creation of minimal JSON structures during initialization. |
| **Fix 4** | P1 | `continue_write` | RAG results not injected [plans/2026-03-09-100-point-fixes.md:46-56]() | Injected `q_payload` results into the `writing_query`. |
| **Fix 5** | P1 | `story_graph_builder.py` | Schema field inconsistency [plans/2026-03-09-100-point-fixes.md:59-67]() | Implemented dual-key reading (e.g., `planted_chapter` vs `chapter_planted`). |

**Sources:** [plans/2026-03-09-100-point-fixes.md:1-79]()

## Auto-Write Scheduler Design

The `/一键写书` (auto-write) command is managed by `auto_novel_writer.py`. It functions as a high-level orchestrator that maintains state across long-running processes [scripts/auto_novel_writer.py:2-10]().

### State Management & Breakpoint Resume
The system persists its state in `.flow/auto_write_state.json`, tracking volume progress, chapter counts, and gate failure rates [scripts/auto_novel_writer.py:127-159]().

**Natural Language to Code Entity Mapping: Auto-Write Loop**

```mermaid
graph LR
    subgraph "Natural Language (User Space)"
        U1["'Write a 2M word History novel'"]
        U2["'Resume from last night'"]
    end

    subgraph "Code Entity (System Space)"
        direction TB
        E1["auto_novel_writer.py:init_state()"]
        E2["auto_novel_writer.py:compute_structure()"]
        E3["novel_flow_executor.py:cmd_one_click()"]
        E4["novel_flow_executor.py:continue_write()"]
        E5[".flow/auto_write_state.json"]
    end

    U1 --> E1
    E1 --> E2
    E2 --> E3
    E3 --> E4
    E4 --> E5
    U2 --> E5
    E5 --> E4
```

**Key Implementation Details:**
*   **Structure Calculation**: `compute_structure()` determines the number of volumes and chapters based on target word counts (e.g., capping volumes at ~450k words) [scripts/auto_novel_writer.py:40-62]().
*   **Progress Tracking**: Tracks `gate_passes` and `auto_repairs` to generate human-readable reports via `generate_progress_report()` [scripts/auto_novel_writer.py:167-231]().

**Sources:** [scripts/auto_novel_writer.py:2-248](), [references/user-guide.md:291-313]()

## Quality Fixes & Skill Standards

Following a technical audit [docs/reports/2026-03-04-novel-creator-skill-audit-report.md:1-10](), the codebase underwent a "Skill Quality Fix" to meet high engineering standards.

1.  **Iron Law Enforcement**: Added strict constraints to `SKILL.md` to prevent the AI from bypassing gate checks or skipping consistency updates [docs/plans/2026-03-08-skill-quality-fixes.md:42-51]().
2.  **Protocol Documentation**: Created `editorial-team-protocol.md` to define the isolation of novel text from metadata using `NOVEL_TEXT_START/END` markers [docs/plans/2026-03-08-skill-quality-fixes.md:27-38]().
3.  **Path Protection**: Updated `install-portable-skill.sh` to include whitelist validation for destination directories, preventing accidental `rm -rf` on critical system paths [docs/reports/2026-03-04-novel-creator-skill-audit-report.md:137-147]().

**Sources:** [docs/plans/2026-03-08-skill-quality-fixes.md:1-71](), [docs/reports/2026-03-04-novel-creator-skill-audit-report.md:84-210]()

---

# Page: Million-Word Roadmap & Scaling Strategy

# Million-Word Roadmap & Scaling Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 00_memory/million_word_blueprint.md
- assets/style_library/index.md
- references/adaptation-workflow.md
- references/genre-style-matrix.md
- references/million-word-roadmap.md
- templates/million_word_blueprint.template.md

</details>



This page details the architectural design and templates used to scale the `novel-creator-skill` from a standard 100k-word novella to a massive 3M-word web-novel epic. It covers the structural breakdown of volumes, the 10-chapter sprint cycle, and the five-layer consistency framework required to maintain narrative integrity over thousands of pages.

## 1. Structural Scaling: The Million-Word Hierarchy

To prevent plot drift and "middle-book sag," the system enforces a hierarchical structure that breaks down a million-word goal into manageable execution units. This is managed primarily through the `million_word_blueprint.md` located in the project's memory directory.

### 1.1 Volume and Chapter Distribution
The system recommends a specific scale for long-form web-novels to ensure pacing remains tight while hitting word count targets.

| Unit | Recommended Scale | Purpose |
| :--- | :--- | :--- |
| **Total Word Count** | 2,000,000 - 5,000,000 | The ultimate project target. |
| **Volume (卷)** | 8 - 12 Volumes | Major story arcs (200k - 450k words each). |
| **Chapter (章)** | 40 - 80 per Volume | Individual narrative beats (2,500 - 4,500 words each). |
| **Sprint (冲刺)** | 10 Chapters | The basic unit of review and style recalibration. |

### 1.2 The Blueprint Template
The `million_word_blueprint.md` acts as the master schedule. It maps the high-level "Brainstorming" (一句话脑洞) into a structured roadmap.

1.  **Input Minimal Set**: Theme, Core Conflict, Protagonist Goal [references/million-word-roadmap.md:3-8]().
2.  **Structural Expansion**: One-sentence hook → Three-sentence selling points → Three-act twelve-node structure → Volume-level routes [references/million-word-roadmap.md:10-14]().
3.  **Milestone Tracking**: Specific goals for chapters 1-20, 21-50, 51-100, etc. [templates/million_word_blueprint.template.md:15-20]().

**Sources:**
- [references/million-word-roadmap.md:1-21]()
- [templates/million_word_blueprint.template.md:1-25]()
- [00_memory/million_word_blueprint.md:1-25]()

---

## 2. The 10-Chapter Sprint Cycle

At scale, the AI novelist's performance can degrade due to context pollution or "style drift." The system implements a mandatory review every 10 chapters.

### 2.1 Sprint Execution Flow
Every 10 chapters, the `novel_flow_executor.py` (orchestrated by the `/一键写书` auto-writer) triggers a "Sprint Review."

```mermaid
graph TD
    subgraph "Sprint_Loop_[10_Chapters]"
        A["Start Chapter N"] --> B["Write Chapter"]
        B --> C["Quality Gate Check"]
        C --> D{"N % 10 == 0?"}
        D -- "No" --> A
    end

    subgraph "Sprint_Review_Phase"
        D -- "Yes" --> E["Style Fingerprint Recalibration"]
        E --> F["Cross-Agent Review (P0/P1/P2)"]
        F --> G["Update story_graph.json"]
        G --> H["Recalculate Outline Anchors"]
        H --> I["Generate Next 10-Chapter Sprint Plan"]
    end
    
    I --> A
```

### 2.2 Handling Narrative "Loss of Control"
The roadmap defines three specific triggers for intervention during a sprint:
*   **Mainline Deviation**: Roll back to the last stable milestone in `novel_plan.md` [references/million-word-roadmap.md:31]().
*   **Character Drift**: Force adherence to `character_tracker.md` for the next scene [references/million-word-roadmap.md:32]().
*   **Style Drift**: Immediately execute style extraction and migration using `style_fingerprint.py` [references/million-word-roadmap.md:33]().

**Sources:**
- [references/million-word-roadmap.md:22-34]()
- [references/adaptation-workflow.md:85-92]()

---

## 3. Five-Layer Consistency Framework at Scale

To support 3M words, the system moves beyond simple prompt-filling and uses a layered data architecture to ensure the AI "remembers" the world state.

### 3.1 Data Flow: Natural Language to Code Entities
This diagram illustrates how narrative concepts are transformed into system-level constraints during the scaling process.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        A["Novel Plan (.md)"]
        B["World Building (.md)"]
        C["Character Biographies"]
    end

    subgraph "Code_Entity_Space"
        D["outline_anchor_manager.py"]
        E["story_graph.json"]
        F["plot_rag_retriever.py"]
        G["style_fingerprint.py"]
    end

    A -- "Initialize Anchors" --> D
    B -- "Build Nodes/Edges" --> E
    C -- "Character Tracking" --> E
    E -- "Context Injection" --> F
    F -- "Retrieve for LLM" --> H["Novel Chapter Writer"]
    G -- "Style Constraint" --> H
```

### 3.2 Scaling the Layers

| Layer | Implementation | Scaling Strategy |
| :--- | :--- | :--- |
| **1. Memory Files** | `00_memory/*.md` | **Low Context Strategy**: Only "recent" chapter summaries and the "next task" are kept in active context. |
| **2. RAG Retrieval** | `plot_rag_retriever.py` | Uses BM25 tokenization and `story_index.json` to pull relevant history without bloating the prompt. |
| **3. Knowledge Graph** | `story_graph.json` | Managed by `story_graph_builder.py`. Tracks 8 node types (character, worldrule, power_system, etc.) to detect logic breaks. |
| **4. Outline Anchors** | `outline_anchor_manager.py` | Prevents premature resolution by defining `forbidden_reveals` and `allowed_plot_range`. |
| **5. Style Fingerprint** | `style_fingerprint.py` | Extracts CJK metrics (sentence length, dialogue ratio) and saves to `assets/style_library/` to ensure the prose doesn't change as the model updates. |

**Sources:**
- [assets/style_library/index.md:1-4]()
- [references/genre-style-matrix.md:1-11]()

---

## 4. Genre-Style Scaling Matrix

The system uses a genre-specific matrix to adjust the "texture" of the prose as the novel scales. This prevents a "Historical Power Play" from reading like a "Xianxia Level-up" story over millions of words.

| Genre | Narrative Focus | Dialogue Ratio | Pacing Key |
| :--- | :--- | :--- | :--- |
| **Xianxia (玄幻升级)** | Growth/Feedback | 35% - 50% | Fast-paced beats [references/genre-style-matrix.md:5]() |
| **Historical (历史权谋)** | Information Gap | 25% - 40% | Restrained, slow build [references/genre-style-matrix.md:7]() |
| **Suspense (悬疑推理)** | Clues/Recycling | 20% - 35% | Precision/Twists [references/genre-style-matrix.md:8]() |
| **Romance (女性言情)** | Emotional Waves | 45% - 65% | Emotional traction [references/genre-style-matrix.md:10]() |

### Implementation in Scaling
When scaling, the `style_fingerprint.py` engine checks the current manuscript against these baselines. If the "Dialogue Ratio" in a Historical novel climbs to 60% (a sign of AI "chattiness"), the system triggers a style recalibration to pull the prose back to the 25%-40% range [references/genre-style-matrix.md:13-17]().

**Sources:**
- [references/genre-style-matrix.md:1-18]()
- [assets/style_library/index.md:1-4]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- SKILL.md
- plans/task_plan.md
- references/editorial-team-protocol.md
- scripts/anti_resolution_guard.py
- scripts/beat_sheet_generator.py
- scripts/chapter_gate_check.py
- scripts/chapter_synthesizer.py
- scripts/novel_chapter_writer.py
- scripts/novel_flow_executor.py
- scripts/pacing_tracker.py
- scripts/style_fingerprint.py
- scripts/test_novel_flow_executor.py

</details>



This page provides technical definitions, implementation details, and code pointers for the domain-specific terms, Chinese command names, and architectural concepts used in the `novel-creator-skill` codebase.

## 1. Core Command Glossary (Chinese to English)

These are the primary entry points for the system, mapping high-level user intentions to specific code execution paths.

| Chinese Command | CLI Equivalent | Primary Function | Implementation |
| :--- | :--- | :--- | :--- |
| `/一键开书` | `one-click` | Project initialization and directory seeding. | [scripts/novel_flow_executor.py:35-50]() |
| `/继续写` | `continue-write` | Orchestrates the RAG → Write → Gate loop. | [scripts/novel_flow_executor.py:64-107]() |
| `/修复本章` | `repair-chapter` | Automated recovery from Quality Gate failures. | [scripts/novel_flow_executor.py:198-230]() |
| `/改纲续写` | `revise-outline` | Cascade update of graph/anchors after plan change. | [plans/task_plan.md:60-61]() |
| `/脑洞建图` | `brainstorm` | Interactive ideation and graph seeding. | [plans/task_plan.md:50-51]() |
| `/校稿` | `humanize` | Two-pass de-AI and prose polishing. | [SKILL.md:92-93]() |

Sources: [scripts/novel_flow_executor.py:1-230](), [SKILL.md:1-225](), [plans/task_plan.md:1-67]()

## 2. Architectural Concepts

### 2.1 Quality Gate (质量门禁)
A five-step validation pipeline that every chapter must pass before being considered "published" (moved to a state where the next chapter can begin).
*   **Artifacts**: The gate produces sidecar files in `04_editing/gate_artifacts/` including `gate_result.json`, `pacing_review.md`, and `consistency_report.md`.
*   **Enforcement**: Controlled by `chapter_gate_check.py`. A `passed: true` value in `gate_result.json` is a hard requirement (Iron Law) to proceed.

### 2.2 Iron Law (铁律)
Hardcoded constraints that the AI agents and execution scripts must never violate.
*   **Constraint 1**: No skipping the Quality Gate.
*   **Constraint 2**: No mixing metadata (e.g., `[TODO]`) with novel prose.
*   **Constraint 3**: Anti-Resolution quota (max 1 major plot advancement per chapter).

### 2.3 Multi-Layer Consistency
The system ensures long-term coherence across millions of words using five distinct layers:
1.  **Gate Check**: Immediate per-chapter validation.
2.  **RAG**: Retrieval-Augmented Generation using BM25 and semantic ranking.
3.  **Story Graph**: A JSON-based knowledge graph of entities and relationships.
4.  **Outline Anchors**: A global progress tracker with "forbidden reveal" constraints.
5.  **Cross-Agent Review**: Independent verification by a secondary LLM.

**System Space to Code Space Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        UI1["'Continue writing the story'"]
        UI2["'Fix the quality issues'"]
        UI3["'Change the main plot'"]
    end

    subgraph "Code Entity Space (Implementation)"
        CF1["novel_flow_executor.py: continue-write"]
        CF2["novel_flow_executor.py: auto_fix_after_gate_failure"]
        CF3["novel_flow_executor.py: revise-outline"]
        
        PP1["beat_sheet_generator.py"]
        PP2["chapter_synthesizer.py"]
        PP3["text_humanizer.py"]
        
        GT1["chapter_gate_check.py"]
        GT2["anti_resolution_guard.py"]
    end

    UI1 --> CF1
    CF1 --> PP1
    PP1 --> PP2
    PP2 --> PP3
    PP3 --> GT1
    
    UI2 --> CF2
    CF2 --> GT1
    
    UI3 --> CF3
    CF3 --> GT2
```

Sources: [SKILL.md:8-23](), [SKILL.md:46-58](), [scripts/novel_flow_executor.py:125-146](), [scripts/chapter_gate_check.py:1-40]()

## 3. Writing Pipeline Terms

### Beat Sheet
A structured sequence of 3-5 "micro-scenes" (Beats) generated before the actual prose. It prevents the AI from rushing the plot by forcing it to expand on specific emotional or tactical moments.
*   **Types**: `conflict`, `bond`, `world_building`, `revelation`, `transition`.
*   **Implementation**: `beat_sheet_generator.py`.

### Anti-Resolution (反向刹车)
A mechanism to prevent the LLM's tendency to solve all problems too quickly.
*   **Pacing Tiers**: `fast`, `medium`, `slow`.
*   **A/B/C Quotas**:
    *   **A**: Main conflict advancement.
    *   **B**: Major relationship upgrade.
    *   **C**: Core secret reveal.
*   **Implementation**: `anti_resolution_guard.py`.

### Humanizer (去AI味)
A two-pass process to remove "AI-isms" (e.g., "嘴角微扬", "不禁", "意义深远").
*   **Pass 1**: Pattern detection and removal.
*   **Pass 2**: Self-reflection and stylistic polishing.
*   **Implementation**: `text_humanizer.py`.

**Writing Pipeline Data Flow**

```mermaid
sequenceDiagram
    participant Executor as novel_flow_executor.py
    participant BeatGen as beat_sheet_generator.py
    participant Writer as novel_chapter_writer.py
    participant Synth as chapter_synthesizer.py
    participant Human as text_humanizer.py

    Executor->>BeatGen: generate(chapter_goal)
    BeatGen-->>Executor: chXXXX_beat_sheet.json
    loop For each Beat
        Executor->>Writer: write_beat(beat_id)
        Writer-->>Executor: beat_expand.md
    end
    Executor->>Synth: synthesize(all_beats)
    Synth-->>Executor: synthesized_chapter.md
    Executor->>Human: humanize(synthesized_chapter)
    Human-->>Executor: final_prose.md
```

Sources: [scripts/beat_sheet_generator.py:29-60](), [scripts/chapter_synthesizer.py:30-53](), [scripts/anti_resolution_guard.py:52-71](), [scripts/novel_chapter_writer.py:72-97]()

## 4. Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ABC Quota** | Restriction limiting a chapter to only one major plot/relationship/secret milestone. | [scripts/anti_resolution_guard.py:129-153]() |
| **Anchor** | A synchronization point in `outline_anchors.json` used to track global progress. | [scripts/beat_sheet_generator.py:118-119]() |
| **Cascade** | A recursive update process that propagates changes through the Story Graph. | [plans/task_plan.md:59-60]() |
| **Draft Stub** | A placeholder file (e.g., `第5章-待写.md`) containing `<!-- NOVEL_FLOW_STUB -->`. | [scripts/novel_flow_executor.py:56-59]() |
| **P0 Error** | A fatal quality violation (e.g., AI metadata in prose) requiring immediate rewrite. | [references/editorial-team-protocol.md:129-138]() |
| **Skip Density** | Metric measuring the frequency of time-skip phrases (e.g., "days passed"). | [scripts/chapter_synthesizer.py:60-71]() |
| **Style Fingerprint** | A JSON profile of sentence length, dialogue ratio, and punctuation density. | [scripts/style_fingerprint.py:144-168]() |

Sources: [scripts/novel_flow_executor.py:56-80](), [scripts/chapter_synthesizer.py:30-71](), [scripts/anti_resolution_guard.py:129-153](), [scripts/style_fingerprint.py:1-210]()