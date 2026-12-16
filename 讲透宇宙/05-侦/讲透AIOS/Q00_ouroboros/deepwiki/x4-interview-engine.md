<!-- source: DeepWiki mcp.deepwiki.com · repo Q00/ouroboros · extra page Interview Engine · fetched 2026-11-16 -->

# Interview Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/brownfield/SKILL.md](skills/brownfield/SKILL.md)
- [src/ouroboros/bigbang/ambiguity.py](src/ouroboros/bigbang/ambiguity.py)
- [src/ouroboros/bigbang/brownfield.py](src/ouroboros/bigbang/brownfield.py)
- [src/ouroboros/bigbang/interview.py](src/ouroboros/bigbang/interview.py)
- [src/ouroboros/bigbang/seed_generator.py](src/ouroboros/bigbang/seed_generator.py)
- [src/ouroboros/cli/commands/init.py](src/ouroboros/cli/commands/init.py)
- [src/ouroboros/mcp/server/adapter.py](src/ouroboros/mcp/server/adapter.py)
- [src/ouroboros/mcp/tools/__init__.py](src/ouroboros/mcp/tools/__init__.py)
- [src/ouroboros/mcp/tools/authoring_handlers.py](src/ouroboros/mcp/tools/authoring_handlers.py)
- [src/ouroboros/mcp/tools/brownfield_handler.py](src/ouroboros/mcp/tools/brownfield_handler.py)
- [src/ouroboros/mcp/tools/definitions.py](src/ouroboros/mcp/tools/definitions.py)
- [src/ouroboros/mcp/tools/pm_handler.py](src/ouroboros/mcp/tools/pm_handler.py)
- [src/ouroboros/persistence/brownfield.py](src/ouroboros/persistence/brownfield.py)
- [src/ouroboros/persistence/schema.py](src/ouroboros/persistence/schema.py)
- [tests/integration/mcp/test_server_adapter.py](tests/integration/mcp/test_server_adapter.py)
- [tests/unit/bigbang/test_ambiguity.py](tests/unit/bigbang/test_ambiguity.py)
- [tests/unit/bigbang/test_brownfield.py](tests/unit/bigbang/test_brownfield.py)
- [tests/unit/bigbang/test_interview.py](tests/unit/bigbang/test_interview.py)
- [tests/unit/bigbang/test_seed_generator.py](tests/unit/bigbang/test_seed_generator.py)
- [tests/unit/cli/test_init_hitl.py](tests/unit/cli/test_init_hitl.py)
- [tests/unit/cli/test_init_runtime.py](tests/unit/cli/test_init_runtime.py)
- [tests/unit/cli/test_mcp_startup_cleanup.py](tests/unit/cli/test_mcp_startup_cleanup.py)
- [tests/unit/mcp/tools/test_brownfield_handler.py](tests/unit/mcp/tools/test_brownfield_handler.py)
- [tests/unit/mcp/tools/test_definitions.py](tests/unit/mcp/tools/test_definitions.py)
- [tests/unit/mcp/tools/test_handler_subagent_wiring.py](tests/unit/mcp/tools/test_handler_subagent_wiring.py)
- [tests/unit/mcp/tools/test_round5_fixes.py](tests/unit/mcp/tools/test_round5_fixes.py)
- [tests/unit/persistence/test_brownfield_store.py](tests/unit/persistence/test_brownfield_store.py)

</details>



## Purpose and Scope

The Interview Engine implements the **Socratic questioning protocol** that refines vague user ideas into clear, executable specifications. This document covers the `InterviewEngine` and `PMInterviewEngine` classes, their state management, brownfield project detection via `CodebaseExplorer`, and the question generation pipeline.

For information about how interview results are converted into YAML specifications, see [3.4 Seed Generation and Ontology](). For the MCP tool handlers that expose interview functionality, see [5.2.5 MCP Server and Tools](). For the command-line interface, see [4.1.1 ooo interview]().

---

## System Overview

The Interview Engine orchestrates multi-round conversations between the user and an LLM-based Socratic interviewer. It persists state between sessions, automatically detects brownfield projects, and generates questions that target the highest sources of ambiguity.

### Key Responsibilities

| Responsibility | Implementation |
|---------------|----------------|
| **Question Generation** | Uses LLM with Socratic interviewer persona to generate targeted questions [src/ouroboros/bigbang/interview.py:252-270]() |
| **State Persistence** | Saves/loads interview state to JSON files with file locking [src/ouroboros/bigbang/interview.py:440-520]() |
| **Brownfield Detection** | Auto-detects existing codebases and triggers exploration [src/ouroboros/bigbang/interview.py:270-285]() |
| **Conversation Tracking** | Maintains round-by-round Q&A history in `InterviewState` [src/ouroboros/bigbang/interview.py:162-180]() |
| **Ambiguity Storage** | Caches ambiguity scores and breakdowns to avoid redundant calculations [src/ouroboros/bigbang/interview.py:191-192]() |
| **PM Reframing** | Intercepts technical questions and reframes them for Product Managers [src/ouroboros/mcp/tools/pm_handler.py:99-112]() |

**Sources:** [src/ouroboros/bigbang/interview.py:1-200](), [src/ouroboros/mcp/tools/pm_handler.py:9-17]()

---

## Core Components

### Component Relationships

The following diagram illustrates the relationship between core Interview Engine classes and external services.

```mermaid
graph TB
    subgraph "Interview_Engine_Components"
        [Engine] --> [InterviewEngine]
        [PMEngine] --> [PMInterviewEngine]
        [State] --> [InterviewState]
        [Round] --> [InterviewRound]
    end
    
    subgraph "Brownfield_Support"
        [Explorer] --> [CodebaseExplorer]
        [BStore] --> [BrownfieldStore]
    end
    
    subgraph "Ambiguity_Assessment"
        [Scorer] --> [AmbiguityScorer]
        [Score] --> [AmbiguityScore]
        [Breakdown] --> [ScoreBreakdown]
    end
    
    subgraph "External_Dependencies"
        [LLM] --> [LLMAdapter]
        [FileLock] --> [file_lock]
    end
    
    [PMEngine] -->|wraps| [Engine]
    [Engine] -->|manages| [State]
    [State] -->|contains| [Round]
    [Engine] -->|uses| [LLM]
    [Engine] -->|uses| [Explorer]
    [Engine] -->|persists_with| [FileLock]
    [Explorer] -->|queries| [BStore]
    [Scorer] -->|produces| [Score]
    [Score] -->|contains| [Breakdown]
    [Engine] -.->|gated_by| [Scorer]
```

**Sources:** [src/ouroboros/bigbang/interview.py:162-230](), [src/ouroboros/bigbang/ambiguity.py:144-200](), [src/ouroboros/mcp/tools/pm_handler.py:3-17]()

### InterviewState

Pydantic model representing the persistent state of an interview session.

| Field | Type | Description |
|-------|------|-------------|
| `interview_id` | `str` | Unique identifier for the session [src/ouroboros/bigbang/interview.py:178]() |
| `status` | `InterviewStatus` | Current status (IN_PROGRESS, COMPLETED, ABORTED) [src/ouroboros/bigbang/interview.py:179]() |
| `rounds` | `list[InterviewRound]` | Ordered list of Q&A rounds [src/ouroboros/bigbang/interview.py:180]() |
| `initial_context` | `str` | User's initial idea or context [src/ouroboros/bigbang/interview.py:181]() |
| `is_brownfield` | `bool` | Whether this is an existing codebase [src/ouroboros/bigbang/interview.py:184]() |
| `codebase_paths` | `list[Path]` | Directories to explore for brownfield context [src/ouroboros/bigbang/interview.py:185]() |
| `ambiguity_score` | `float \| None` | Cached overall ambiguity score (0.0-1.0) [src/ouroboros/bigbang/interview.py:192]() |

**Sources:** [src/ouroboros/bigbang/interview.py:162-196]()

---

## Interview Lifecycle

### State Machine Diagram

```mermaid
stateDiagram-v2
    [*] --> IN_PROGRESS: "start_interview()"
    IN_PROGRESS --> IN_PROGRESS: "ask_next_question()"
    IN_PROGRESS --> IN_PROGRESS: "record_response()"
    IN_PROGRESS --> COMPLETED: "complete_interview()"
    IN_PROGRESS --> ABORTED: "abort"
    
    note right of IN_PROGRESS
        Gated by Ambiguity Score (<= 0.2)
        MIN_ROUNDS_BEFORE_EARLY_EXIT = 3
        AUTO_COMPLETE_STREAK_REQUIRED = 2
    end note
```

**Sources:** [src/ouroboros/bigbang/interview.py:35](), [src/ouroboros/bigbang/ambiguity.py:35-37]()

### PM Perspective and Metadata Persistence

The `PMInterviewHandler` manages `PMInterviewEngine` sessions, tracking `deferred_items` and `decide_later_items` which are persisted in a dedicated `pm_meta` JSON file [src/ouroboros/mcp/tools/pm_handler.py:72-112]().

```mermaid
sequenceDiagram
    participant User
    participant Handler as "PMInterviewHandler"
    participant Engine as "PMInterviewEngine"
    participant Meta as "pm_meta_*.json"

    Handler->>Meta: "load_pm_meta(session_id)"
    Handler->>Engine: "restore_meta(meta)"
    Handler->>Engine: "ask_next_question(answer)"
    Engine-->>Handler: "New Question + Metadata Diff"
    Handler->>Meta: "save_pm_meta(engine)"
    Handler-->>User: "Question + PM-specific context"
```

**Sources:** [src/ouroboros/mcp/tools/pm_handler.py:72-147]()

---

## Brownfield Detection and Exploration

### CodebaseExplorer and BrownfieldHandler

The `BrownfieldHandler` provides MCP tools to scan and manage existing project contexts [src/ouroboros/mcp/tools/brownfield_handler.py:72-84]().

| Action | Functionality |
|---------|----------------|
| **scan** | Walks directories to discover local repositories [src/ouroboros/mcp/tools/brownfield_handler.py:77-78]() |
| **register** | Manually adds a single repository by path [src/ouroboros/mcp/tools/brownfield_handler.py:78]() |
| **set_default** | Sets a repository as the primary context for interviews [src/ouroboros/mcp/tools/brownfield_handler.py:79-80]() |

**Sources:** [src/ouroboros/mcp/tools/brownfield_handler.py:72-84](), [src/ouroboros/persistence/brownfield.py:100-126]()

### Brownfield Context Injection

The following diagram bridges the user's natural language request with the underlying code entities managed by the system.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        [UserReq] --> ["'Add auth to my app'"]
        [AIQuest] --> ["'How should the new auth module integrate with existing JWT middleware?'"]
    end
    
    subgraph "Code_Entity_Space"
        [Repo] --> ["BrownfieldRepo(path='/app')"]
        [Store] --> ["BrownfieldStore (SQLite)"]
        [Context] --> ["codebase_context summary"]
    end
    
    [UserReq] -->|Triggers| [Store]
    [Store] -->|Loads| [Repo]
    [Repo] -->|Provides| [Context]
    [Context] -->|Injected_into| [AIQuest]
```

**Sources:** [src/ouroboros/mcp/tools/pm_handler.py:111-114](), [src/ouroboros/mcp/tools/brownfield_handler.py:103-115](), [src/ouroboros/persistence/brownfield.py:23-35]()

---

## Ambiguity Scoring (The Gate)

The interview process is governed by an **Ambiguity Threshold of 0.2** [src/ouroboros/bigbang/ambiguity.py:35](). Seed generation is blocked until this clarity level is reached.

### Scoring Dimensions

| Dimension | Weight (Greenfield) | Weight (Brownfield) | Floor (Auto-complete) |
|-----------|---------------------|---------------------|-----------------------|
| **Goal Clarity** | 40% | 35% | 0.75 |
| **Constraint Clarity** | 30% | 25% | 0.65 |
| **Success Criteria** | 30% | 25% | 0.70 |
| **Context Clarity** | N/A | 15% | 0.60 |

**Sources:** [src/ouroboros/bigbang/ambiguity.py:40-54]()

---

## Seed Generation

Once the interview reaches the ambiguity threshold, the `SeedGenerator` transforms the conversation into a structured YAML `Seed` [src/ouroboros/bigbang/seed_generator.py:51-74]().

```mermaid
graph TD
    [State] --> ["InterviewState<br/>(rounds + codebase_context)"]
    [Generator] --> ["SeedGenerator"]
    [SeedYAML] --> ["Seed (YAML)"]
    
    [State] --> [Generator]
    [Generator] -->|Extracts| [Goal] --> ["goal"]
    [Generator] -->|Extracts| [AC] --> ["acceptance_criteria"]
    [Generator] -->|Extracts| [Onto] --> ["ontology"]
    
    [Goal] & [AC] & [Onto] --> [SeedYAML]
```

**Sources:** [src/ouroboros/bigbang/seed_generator.py:90-122](), [src/ouroboros/mcp/tools/authoring_handlers.py:38-40]()

---

