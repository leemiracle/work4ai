<!-- source: DeepWiki mcp.deepwiki.com · repo voocel/ainovel-cli · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- cmd/ainovel-cli/main.go
- docs/architecture.md
- internal/agents/agentcore_contract_test.go
- internal/host/engine.go
- internal/host/engine_test.go
- internal/logger/logger.go
- internal/logger/logger_test.go

</details>



`ainovel-cli` is an automated, long-form AI novel writing engine designed to produce complete books (200–500+ chapters) from a single prompt with minimal human intervention. The system utilizes a **Hybrid Deterministic-Autonomous** architecture [README.md:23-26](). In this model, a high-level **Engine** handles all state transitions and routing via deterministic code, while specialized **Workers** (Architect, Writer, Editor) perform creative tasks within autonomous LLM loops [docs/architecture.md:24-27]().

## Core Philosophy: Deterministic Engine, Autonomous Workers

The architecture is built on the principle of "Facts are deterministic, Semantics are autonomous" [docs/architecture.md:3-5]().

*   **Deterministic Engine**: The `internal/host/engine.go` executes the main loop. It reads facts from the `Store`, consults a pure `flow.Route` function to determine the next step, and dispatches the appropriate Worker [internal/host/engine.go:26-29]().
*   **Autonomous Workers**: Creative agents (Architect, Writer, Editor) manage their own internal logic and tool calls. They communicate results back to the Engine only through physical artifacts in the `Store` [README.md:49-50]().
*   **Semantic Arbiter**: When the Engine encounters a decision that requires "understanding" (e.g., triage of user intervention or resolving a deadlock), it invokes an **Arbiter**—a single-call LLM function that returns structured JSON decisions [README.md:56-56]().
*   **Atomic Persistence**: All progress is saved via "Tools" that perform atomic operations using a `temp + rename` pattern to ensure the `Store` remains consistent even after a crash [docs/architecture.md:38-38]().

### System Architecture Overview

The following diagram illustrates the relationship between the entry points, the Host runtime, the specialized Agents, and the underlying Store.

**System Entity Relationship**
```mermaid
graph TD
    subgraph "Entry Layer"
        TUI["internal/entry/tui"]
        Headless["internal/entry/headless"]
    end

    subgraph "Host Layer (Go Runtime)"
        Host["internal/host/Host"]
        Engine["internal/host/engine"]
        Router["internal/flow/Router"]
        Arbiter["internal/arbiter"]
    end

    subgraph "Agent Layer (LLM Loops)"
        Arch["Architect Agent"]
        Writer["Writer Agent"]
        Editor["Editor Agent"]
    end

    subgraph "Service Layer"
        Tools["internal/tools"]
        Store["internal/store"]
    end

    TUI --> Host
    Headless --> Host
    Host --> Engine
    Engine -- "LoadState" --> Store
    Engine -- "Route(state)" --> Router
    Engine -- "RunWorker" --> Arch & Writer & Editor
    Engine -- "Decide(facts)" --> Arbiter
    Arch & Writer & Editor -- "Tool Call" --> Tools
    Tools -- "Atomic Write" --> Store
```
Sources: [README.md:28-45](), [docs/architecture.md:72-92](), [internal/host/engine.go:26-29]()

## Key Capabilities

### 1. Rolling Planning (Compass & Horizon)
Instead of planning 500 chapters upfront—which leads to hollow outlines—the system uses a **Compass** (end-goal direction) and **Horizon-based planning** [README.md:145-155](). The `Architect` agent expands the detailed outline for the next "Arc" only when the current one is nearing completion, referencing the most recent chapter summaries and character snapshots [README.md:158-160]().

### 2. Multi-Agent Specialization
The workload is divided among specialized roles, each with a distinct system prompt and toolset [README.md:56-61]():
*   **Arbiter**: Performs semantic triage (e.g., deciding if user input requires a rewrite or just a minor adjustment) [README.md:56-56]().
*   **Architect**: Manages the foundation (world rules, characters) and the hierarchical outline [README.md:57-57]().
*   **Writer**: Executes a strict five-step protocol: Plan → Draft → Consistency Check → Commit [README.md:74-81]().
*   **Editor**: Conducts 7-dimension quality reviews (Consistency, Pacing, Aesthetic, etc.) [README.md:18-18]().

### 3. Context Management & Memory
To handle massive novels, the system employs a tiered memory model [README.md:165-171]():
*   **Hierarchical Summaries**: Chapters are compressed into Arc summaries, and Arcs into Volume summaries [README.md:173-173]().
*   **Smart Recommendations**: The `novel_context` tool automatically pulls relevant foreshadowing, character states, and style rules into the prompt [README.md:76-76]().
*   **Context Compression**: When a model's window is nearly full, the system triggers a multi-stage pipeline (e.g., `StoreSummaryCompact`) to swap raw history for structured facts [README.md:180-189]().

### 4. Robust Tooling & Store
The **Store** is the "Source of Truth." Agents cannot write to the filesystem directly; they must use **Tools** [docs/architecture.md:89-93](). Every tool execution that changes state creates a `Checkpoint`, allowing the Engine to resume exactly where it left off after a failure [README.md:14-14]().

**Data Flow: Atomic Chapter Commitment**
```mermaid
sequenceDiagram
    participant W as Writer Agent
    participant T as internal/tools/CommitChapter
    participant P as internal/store/ProgressStore
    participant C as internal/store/CheckpointStore
    participant D as internal/store/DraftsStore

    W->>T: commit_chapter(content, metadata)
    activate T
    T->>D: SaveDraft(chapter_id, content)
    T->>P: UpdateProgress(completed_chapters, total_words)
    T->>C: AppendCheckpoint(Step: "commit", Scope: "chapter")
    T-->>W: Success (Instruction: next_chapter)
    deactivate T
```
Sources: [README.md:80-81](), [docs/architecture.md:38-38](), [internal/host/engine.go:54-58]()

## Navigation

For deeper technical dives into specific subsystems, refer to the following child pages:

*   **[Getting Started](#1.1)**: Installation, first-run setup wizard, CLI flags, and understanding the TUI vs. Headless modes. Covers [cmd/ainovel-cli/main.go:29-73]().
*   **[Configuration Reference](#1.2)**: Detailed reference for `config.json` and `ainovel.json`, including provider definitions, role-to-model mappings, and budget settings. Covers [internal/bootstrap/config.go]().

---
Sources: [README.md:1-215](), [docs/architecture.md:1-105](), [internal/host/engine.go:1-180](), [cmd/ainovel-cli/main.go:29-128]()

---

