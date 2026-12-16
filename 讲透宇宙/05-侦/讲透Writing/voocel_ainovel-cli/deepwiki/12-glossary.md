<!-- source: DeepWiki mcp.deepwiki.com · repo voocel/ainovel-cli · page 12 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- cmd/ainovel-cli/main.go
- docs/architecture.md
- go.mod
- go.sum
- internal/agents/agentcore_contract_test.go
- internal/agents/build.go
- internal/domain/story.go
- internal/flow/router.go
- internal/flow/router_exhaustive_test.go
- internal/flow/router_test.go
- internal/flow/state.go
- internal/host/engine.go
- internal/host/engine_test.go
- internal/host/host.go
- internal/host/imp/publish.go
- internal/logger/logger.go
- internal/logger/logger_test.go
- internal/revision/migration.go
- internal/revision/revision_test.go
- internal/store/outline_test.go
- internal/store/progress.go
- internal/store/progress_test.go
- internal/tools/read_draft_test.go
- internal/tools/save_foundation.go
- internal/tools/save_foundation_test.go

</details>



This page provides technical definitions for domain-specific terminology, architectural concepts, and Chinese-language constructs used throughout the `ainovel-cli` codebase.

## Core System Entities

### Host
The **Host** is the runtime shell responsible for lifecycle management, model switching, and event projection. It services the `engine` (deterministic loop) and `arbiter` (LLM-as-function).
*   **Implementation**: `type Host struct` [internal/host/host.go:38-84]()
*   **Key Functions**: `New` [internal/host/host.go:96-213](), `Start` [internal/host/host.go:250-252](), `Resume` [internal/host/host.go:284-286]()

### Engine
The **Engine** is a deterministic execution engine that implements the `LoadState → Route → Precheck → RunWorker` loop. It executes decisions but does not participate in literary judgment.
*   **Implementation**: `type engine struct` [internal/host/engine.go:29-69]()
*   **Deadlock Policy**: Triggers Arbiter consultation after 3 repeated instructions and hard aborts after 5 [internal/host/engine.go:73-76]().

### Arbiter
The **Arbiter** handles semantic decision-making (e.g., selecting a planner, triage of user interventions, or resolving deadlock). It takes facts as input and produces structured decisions.
*   **Implementation**: `internal/arbiter` package [internal/host/engine.go:17]()
*   **Audit**: Every decision is logged to `decisions.jsonl` for playback and auditing [docs/architecture.md:165-166]().

### Worker
Autonomous LLM agents (Architect, Writer, Editor) that execute open-ended creative tasks. They are invoked programmatically by the Engine via `subagent.Runner`.
*   **Implementation**: `BuildWorkers` [internal/agents/build.go:109-200]()
*   **Isolation**: Each worker has its own context and model configuration [internal/agents/build.go:159-161]().

### Store
The persistence layer providing a unified interface to various sub-stores (Progress, Outline, Checkpoints, etc.). It ensures atomicity via `temp + rename` operations.
*   **Implementation**: `type Store struct` [internal/store/store.go:18-31]() (Note: Reference from architecture doc as `internal/store` is composition root).

---

## Architectural Mapping

The following diagrams bridge the **Natural Language Space** (User/Prompt concepts) to the **Code Entity Space** (Structs and Functions).

### Request to Persistence Flow
"The flow of a user's prompt through the system to the physical disk."

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Write a cyberpunk novel'"]
        Steer["[用户干预] 'Add more action'"]
    end

    subgraph "Code Entity Space"
        Host["internal/host.Host"]
        Engine["internal/host.engine"]
        Router["internal/flow.Route"]
        Arbiter["internal/arbiter.DecideIntervention"]
        SubAgent["internal/agents.BuildWorkers (Writer/Architect)"]
        Store["internal/store.Store"]
    end

    UserPrompt -->|Start()| Host
    Steer -->|Steer()| Host
    Host -->|DecideIntervention| Arbiter
    Host -->|start()| Engine
    Engine -->|Route(state)| Router
    Router -->|Instruction| Engine
    Engine -->|runWorker()| SubAgent
    SubAgent -->|Tool Execute| Store
```
**Sources**: [internal/host/host.go:38-84](), [internal/host/engine.go:29-69](), [internal/flow/router.go:1-50](), [docs/architecture.md:74-92]()

---

## Domain Jargon

### Phase vs. Flow
The system distinguishes between long-term project progress and immediate operational state.
*   **Phase**: Project-level milestones (`init` → `premise` → `outline` → `writing` → `complete`). [internal/store/progress.go:49-51](), [README.md:90-113]()
*   **Flow**: Immediate task state within the writing phase (`writing`, `reviewing`, `rewriting`, `polishing`, `steering`). [internal/store/progress.go:126-132](), [README.md:114-141]()

### Story Compass (指南针)
A high-level steering mechanism for long-form novels. It tracks the `ending_direction`, `open_threads`, and `estimated_scale`.
*   **Usage**: Updated via `save_foundation` with type `update_compass` [internal/tools/save_foundation.go:27]().
*   **Constraint**: Confirms threads are closed before `complete_book` is allowed [internal/tools/save_foundation.go:27]().

### Chapter Contract (章节契约)
A set of constraints passed to the Writer for a specific chapter. In code, this is managed via `plan_chapter` and validated during `commit_chapter`.
*   **Validation**: `commit_chapter` records dominant strands and hook types [internal/store/progress.go:152-205]().

### StopGuard
A safety mechanism that prevents an LLM from ending its turn (`end_turn`) before it has successfully called a mandatory tool (e.g., `commit_chapter`).
*   **Implementation**: `guard.NewArchitectStopGuard` [internal/agents/build.go:189-191]() and `guard.NewWriterStopGuard` [internal/agents/build.go:197-199]().

---

## Context Management Terms

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **CompactRatio** | Threshold of context window usage that triggers compression. | [README.md:192-192]() |
| **WriterRestorePack** | Data injected into a Writer's context after compression to prevent "amnesia". | [internal/agents/build.go:117-117]() |
| **FullSummary** | LLM-driven summarization of the conversation history. | [README.md:188-189]() |
| **StoreSummaryCompact** | Zero-cost compression using existing chapter summaries from the Store. | [README.md:187-187]() |

---

## Technical Concept Mapping

### Tool-as-a-Service (TaaS) Architecture
"How high-level agent intents become atomic file operations."

```mermaid
graph LR
    subgraph "Agent Intent"
        W_Intent["Writer: 'I'm done with Chapter 5'"]
    end

    subgraph "Tool Execution (Code)"
        CommitTool["internal/tools.CommitChapterTool"]
        MarkProgress["internal/store.ProgressStore.MarkChapterComplete"]
        AtomicWrite["internal/store.IO.WriteJSONUnlocked"]
    end

    subgraph "Persistence Space"
        FinalFile["chapters/ch5.txt"]
        ProgFile["meta/progress.json"]
    end

    W_Intent -->|Execute()| CommitTool
    CommitTool --> MarkProgress
    MarkProgress --> AtomicWrite
    AtomicWrite -->|temp+rename| ProgFile
    CommitTool -->|Save Artifact| FinalFile
```
**Sources**: [internal/tools/commit_chapter.go:1-137](), [internal/store/progress.go:152-205](), [docs/architecture.md:36-38]()

---

## Chinese-Language Concepts

### AI 味 (AI Tone)
Refers to stereotypical LLM writing patterns. The system uses an `anti_ai_tone` reference pack.
*   **Enforcement**: The Editor reviews the draft for AI tone violations [README.md:18-19]().

### 伏笔 (Foreshadowing)
Tracked via `dominant_strand` and state changes during the commit process.
*   **Storage**: Progress store maintains `StrandHistory` [internal/store/progress.go:182-191]().

### 疲劳词 (Fatigue Words)
Commonly overused words or phrases. The `StyleStatsIndex` tracks word frequency to help the Writer avoid repetition.
*   **Implementation**: `tools.StyleStatsIndex` [internal/host/host.go:43](), [internal/agents/build.go:112]().

**Sources**:
* `internal/host/host.go`
* `internal/host/engine.go`
* `internal/agents/build.go`
* `internal/store/progress.go`
* `internal/tools/save_foundation.go`
* `internal/flow/router.go`
* `docs/architecture.md`
* `README.md`