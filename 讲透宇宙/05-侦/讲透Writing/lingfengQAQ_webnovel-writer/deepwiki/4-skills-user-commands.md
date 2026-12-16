<!-- source: DeepWiki mcp.deepwiki.com · repo lingfengQAQ/webnovel-writer · page 4 Skills (User Commands) · fetched 2026-11-12 -->

# Skills (User Commands)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude-plugin/marketplace.json
- README.md
- webnovel-writer/.claude-plugin/plugin.json
- webnovel-writer/scripts/chapter_outline_loader.py
- webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py
- webnovel-writer/skills/webnovel-init/SKILL.md
- webnovel-writer/skills/webnovel-plan/SKILL.md
- webnovel-writer/skills/webnovel-review/SKILL.md
- webnovel-writer/skills/webnovel-write/SKILL.md

</details>



## Purpose and Scope

This page documents the seven user-facing commands (skills) that form the primary interface to the `webnovel-writer` system. Skills are Claude Code commands invoked with the `/webnovel-*` prefix. They orchestrate the underlying agent layer and data modules to perform high-level operations like planning, writing, and auditing long-form fiction.

For detailed documentation of the chapter writing workflow, see [webnovel-write](#4.1). For information about the agents that skills invoke, see [Agents](#5). For the data structures that skills read and write, see [Data Management](#6).

**Sources:** [README.md:15-19](), [README.md:35-43]()

---

## Overview

The system provides seven skills organized into functional categories. These commands bridge the gap between Natural Language requests and the complex execution logic of the Python backend and AI agents.

| Skill | Category | Primary Function | Typical Usage Frequency |
|-------|----------|------------------|------------------------|
| `/webnovel-init` | Setup | Project initialization, genre selection | Once per project |
| `/webnovel-plan` | Planning | Volume/chapter outline creation | Once per volume |
| `/webnovel-write` | Production | Chapter generation with quality gates | Once per chapter |
| `/webnovel-review` | Quality | Post-production quality audit | As needed |
| `/webnovel-query` | Inspection | Runtime data lookup | As needed |
| `/webnovel-learn` | Memory | Reusable pattern extraction | As needed |
| `/webnovel-dashboard`| Visual | Read-only project visualization | As needed |
| `/webnovel-doctor` | Maintenance | Project health check | As needed |

**Sources:** [README.md:35-43](), [README.md:196-205]()

---

## Skill Architecture

### File System Structure

Skills are implemented as Claude Code skill definitions. Each skill is a self-contained subdirectory containing metadata and behavior prompts that define how Claude should use the available tools (Bash, Read, Grep).

```
webnovel-writer/
├── .claude-plugin/plugin.json # Plugin manifest
├── agents/                    # Agent prompt definitions
│   ├── context-agent.md
│   ├── data-agent.md
│   └── reviewer.md
└── skills/                    # Skill definitions
    ├── webnovel-init/SKILL.md
    ├── webnovel-plan/SKILL.md
    ├── webnovel-write/SKILL.md
    ├── webnovel-review/SKILL.md
    ├── webnovel-query/SKILL.md
    ├── webnovel-resume/SKILL.md
    ├── webnovel-learn/SKILL.md
    └── webnovel-dashboard/SKILL.md
```

**Sources:** [README.md:104-113](), [README.md:196-205](), [webnovel-writer/.claude-plugin/plugin.json:1-18]()

### Skill to System Architecture Mapping

The following diagram shows how skills map to the three-layer system architecture, associating system names with code entities.

```mermaid
graph TD
    subgraph "User Interface Layer (Skills)"
        INIT["/webnovel-init"]
        PLAN["/webnovel-plan"]
        WRITE["/webnovel-write"]
        REVIEW["/webnovel-review"]
        QUERY["/webnovel-query"]
        LEARN["/webnovel-learn"]
        DASH["/webnovel-dashboard"]
        DOCTOR["/webnovel-doctor"]
    end
    
    subgraph "Agent Layer (Prompts)"
        CA[("context-agent.md")]
        REV[("reviewer.md")]
        DA[("data-agent.md")]
        DECON[("deconstruction-agent.md")]
    end
    
    subgraph "Python Execution Layer (Scripts)"
        WEBNOVEL_PY["webnovel.py (CLI Entry)"]
        SM["state_manager.py"]
        IM["index_manager.py"]
        RAG["rag_adapter.py"]
        PROJ_WRITER["projection_writer.py"]
        USER_REPORT["user_report.py"]
    end
    
    subgraph "Data Layer (Persistence)"
        STATE["state.json"]
        INDEX_DB["index.db (SQLite)"]
        VECTORS_DB["vectors.db (SQLite)"]
        MEMORY_JSON["project_memory.json"]
        STORY_SYSTEM["story-system/"]
        SUMMARIES["summaries/"]
        SCRATCHPAD["memory_scratchpad.json"]
    end
    
    INIT --> WEBNOVEL_PY
    PLAN --> WEBNOVEL_PY
    WRITE --> WEBNOVEL_PY
    REVIEW --> WEBNOVEL_PY
    QUERY --> WEBNOVEL_PY
    LEARN --> WEBNOVEL_PY
    DASH --> WEBNOVEL_PY
    DOCTOR --> WEBNOVEL_PY

    WEBNOVEL_PY -- "orchestrates" --> CA
    WEBNOVEL_PY -- "orchestrates" --> REV
    WEBNOVEL_PY -- "orchestrates" --> DA
    WEBNOVEL_PY -- "orchestrates" --> DECON

    WEBNOVEL_PY -- "calls" --> SM
    WEBNOVEL_PY -- "calls" --> IM
    WEBNOVEL_PY -- "calls" --> RAG
    WEBNOVEL_PY -- "calls" --> PROJ_WRITER
    WEBNOVEL_PY -- "calls" --> USER_REPORT

    SM -- "manages" --> STATE
    IM -- "manages" --> INDEX_DB
    RAG -- "manages" --> VECTORS_DB
    PROJ_WRITER -- "writes to" --> STATE
    PROJ_WRITER -- "writes to" --> INDEX_DB
    PROJ_WRITER -- "writes to" --> VECTORS_DB
    PROJ_WRITER -- "writes to" --> MEMORY_JSON
    PROJ_WRITER -- "writes to" --> SUMMARIES
    PROJ_WRITER -- "writes to" --> SCRATCHPAD
    
    INIT -- "creates" --> STORY_SYSTEM
    PLAN -- "updates" --> STORY_SYSTEM
    WRITE -- "commits to" --> STORY_SYSTEM
    
    QUERY -- "reads from" --> INDEX_DB
    QUERY -- "reads from" --> STATE
    DASH -- "reads from" --> INDEX_DB
    DASH -- "reads from" --> STATE
    DASH -- "reads from" --> MEMORY_JSON
```

**Diagram: Skill to System Architecture Mapping**

This diagram illustrates the flow from a user command (Skill) through the orchestration scripts and AI agents down to the persistence layer. `/webnovel-write` is the most complex, invoking the `webnovel.py` CLI which coordinates multiple agents and projection writers.

**Sources:** [README.md:48-60](), [README.md:150-163](), [README.md:208-213](), [webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py:51-60]()

---

## Command Interface Patterns

### Input Argument Patterns

Skills accept arguments following these patterns:

| Pattern | Example | Skills |
|---------|---------|--------|
| No arguments | `/webnovel-init`, `/webnovel-resume`, `/webnovel-dashboard` | init, resume, dashboard, doctor |
| Single integer | `/webnovel-write 1`, `/webnovel-plan 1` | write, plan |
| Range notation | `/webnovel-review 1-5` | review |
| Keyword/Tag | `/webnovel-query 萧炎`, `/webnovel-query 伏笔` | query |
| Natural Language | `/webnovel-learn "这个钩子设计有效"` | learn |

**Sources:** [README.md:198-205]()

### State Mutation Categories

```mermaid
graph LR
    subgraph "Read-Only (Safety)"
        QUERY["/webnovel-query"]
        DASH["/webnovel-dashboard"]
        DOCTOR["/webnovel-doctor"]
    end
    
    subgraph "Write-Active (Mutation)"
        INIT["/webnovel-init"]
        PLAN["/webnovel-plan"]
        WRITE["/webnovel-write"]
        LEARN["/webnovel-learn"]
        RESUME["/webnovel-resume"]
        REVIEW["/webnovel-review"]
    end
    
    subgraph "Code Entities (Persistence)"
        STATE["state.json"]
        INDEX["index.db"]
        VECTORS["vectors.db"]
        MEM["project_memory.json"]
        STORY_SYSTEM["story-system/"]
        SUMMARIES["summaries/"]
        SCRATCHPAD["memory_scratchpad.json"]
    end
    
    INIT --> STATE
    INIT --> STORY_SYSTEM
    PLAN --> STATE
    PLAN --> STORY_SYSTEM
    WRITE --> STATE
    WRITE --> INDEX
    WRITE --> VECTORS
    WRITE --> MEM
    WRITE --> STORY_SYSTEM
    WRITE --> SUMMARIES
    WRITE --> SCRATCHPAD
    LEARN --> MEM
    REVIEW --> INDEX
    REVIEW --> STATE
    
    QUERY -.reads.-> INDEX
    QUERY -.reads.-> STATE
    QUERY -.reads.-> MEM
    DASH -.reads.-> INDEX
    DASH -.reads.-> STATE
    DASH -.reads.-> MEM
    DOCTOR -.reads.-> INDEX
    DOCTOR -.reads.-> STATE
    DOCTOR -.reads.-> STORY_SYSTEM
    RESUME -.reads.-> STATE
    RESUME -.reads.-> STORY_SYSTEM
```

**Diagram: Skill State Mutation Patterns**

This diagram associates user commands with the specific files they mutate. `/webnovel-write` is the primary writer for the database files (`index.db`, `vectors.db`), while `/webnovel-dashboard` and `/webnovel-query` are primarily read-only to prevent accidental data corruption. `/webnovel-doctor` is also read-only.

**Sources:** [README.md:48-60](), [webnovel-writer/skills/webnovel-init/SKILL.md:10-14](), [webnovel-writer/skills/webnovel-plan/SKILL.md:10-14](), [webnovel-writer/skills/webnovel-write/SKILL.md:2-5](), [webnovel-writer/skills/webnovel-review/SKILL.md:2-5]()

---

## Individual Skill Summaries

### /webnovel-init - Project Initialization
**Purpose:** Bootstraps a new project by creating the directory structure, genre templates, and initial state files. It involves a structured interactive process to collect core story information.
- **Key Files:** `.webnovel/state.json`, `设定集/`, `大纲/总纲.md`, `.story-system/MASTER_SETTING.json`.
- **Details:** For a comprehensive guide, see [Project Initialization](#2.2).
- **Sources:** [README.md:37](), [webnovel-writer/skills/webnovel-init/SKILL.md:2-5](), [webnovel-writer/skills/webnovel-init/SKILL.md:13-14]()

### /webnovel-plan - Outlining
**Purpose:** Generates volume-level outlines, detailed chapter beats, and a timeline based on the overall master outline. It also integrates new settings discovered during planning back into the setting collection.
- **Example:** `/webnovel-plan 1` (Plans the first volume).
- **Details:** For a detailed explanation of the planning process, see [webnovel-plan](#4.2).
- **Sources:** [README.md:38](), [webnovel-writer/skills/webnovel-plan/SKILL.md:2-5]()

### /webnovel-write - Chapter Production
**Purpose:** The core workflow command for generating a chapter. It orchestrates context assembly, draft generation, a five-dimensional parallel review, polishing, data extraction, and Git backup. It supports different execution modes.
- **Modes:** Standard, `--fast`, `--minimal`.
- **Details:** For a complete breakdown of the chapter writing workflow, see [webnovel-write](#4.1).
- **Sources:** [README.md:39](), [webnovel-writer/skills/webnovel-write/SKILL.md:2-5](), [webnovel-writer/skills/webnovel-write/SKILL.md:15-20]()

### /webnovel-review - Quality Audit
**Purpose:** Evaluates the quality of completed chapters using a multi-dimensional review agent. This skill is distinct from the inline review gate within `/webnovel-write` and is used for historical analysis and generating quality trend reports.
- **Example:** `/webnovel-review 1-5` (Reviews chapters 1 through 5).
- **Details:** For more information on the review process and its outputs, see [webnovel-review](#4.3).
- **Sources:** [README.md:40](), [webnovel-writer/skills/webnovel-review/SKILL.md:2-5]()

### /webnovel-query - Knowledge Retrieval
**Purpose:** Provides a mechanism to query the system's knowledge base for entities, settings, foreshadowing, and overall system status. It supports different query levels and types.
- **Example:** `/webnovel-query 萧炎` (Queries information about the character Xiao Yan).
- **Details:** For a comprehensive guide on querying, see [webnovel-query](#4.4).
- **Sources:** [README.md:41]()

### /webnovel-resume - Failure Recovery
**Purpose:** A recovery skill designed to handle task interruptions and workflow breakpoints. It detects stalled tasks, analyzes recovery options, and can perform cleanup operations.
- **Details:** For an in-depth look at the recovery mechanisms, see [webnovel-resume](#4.5).
- **Sources:** [README.md:220-221]()

### /webnovel-learn and /webnovel-dashboard
**Purpose:** `/webnovel-learn` extracts reusable writing patterns and insights into `project_memory.json` for long-term memory. `/webnovel-dashboard` launches a read-only visualization panel that displays project status, entity graphs, outlines, and chapter progress.
- **Details:** For more information on memory extraction and the dashboard's capabilities, see [webnovel-learn and webnovel-dashboard](#4.6).
- **Sources:** [README.md:42-43]()

---

