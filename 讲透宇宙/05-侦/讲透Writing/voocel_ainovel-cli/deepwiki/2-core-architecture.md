<!-- source: DeepWiki mcp.deepwiki.com · repo voocel/ainovel-cli · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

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



The `ainovel-cli` engine follows an **LLM-driven, Host-serviced** architecture. The core philosophy is to let Large Language Models (LLMs) act as primary decision-makers for creative processes while a deterministic Go-based **Engine** provides a stable runtime, manages state transitions, and enforces atomic persistence [README.md:23-26](), [docs/architecture.md:3-5]().

## The Three-Layer Model

The system is organized into three distinct layers of responsibility, ensuring that creative logic is decoupled from technical infrastructure.

### 1. Entry & Host (The Shell)
The **Entry** layer (TUI or Headless) handles user interaction and display [cmd/ainovel-cli/main.go:112-128](). The **Host** acts as the runtime wrapper (`internal/host/host.go`) that manages the lifecycle of the execution [internal/host/host.go:26-35](). It performs startup, crash recovery, and event projection to the UI, but it delegates creative decisions to the **Engine** and **Arbiter** [docs/architecture.md:97-97]().

### 2. Engine, Arbiter & Workers (The Brain)
- **Engine**: A deterministic loop (`internal/host/engine.go`) that reads facts from the Store, computes the next step via the `flow.Router`, and runs Workers [internal/host/engine.go:26-29]().
- **Arbiter**: A set of semantic decision functions (`internal/arbiter`) used for non-deterministic branching, such as handling user interventions or deadlock resolution [README.md:48-48](), [docs/architecture.md:25-25]().
- **Workers**: Specialized LLM agents (**Architect**, **Writer**, **Editor**) that perform autonomous creative cycles [README.md:49-49]().

### 3. Store & Persistence (The Fact Layer)
The **Store** manages the "Source of Truth." It uses an atomic file I/O pattern (`tmp + rename`) to prevent corruption [docs/architecture.md:88-89](). It tracks three categories of facts: **Progress** (state index), **Checkpoints** (step-level audit trails), and **Artifacts** (novel content, outlines, and summaries) [docs/architecture.md:50-57]().

---

## Core Design Principles

The architecture is governed by five "Iron Laws" to ensure stability over 500+ chapter writing sessions:

1.  **Deterministic Routing**: "Who to dispatch next" is computed by the `flow.Route` pure function based on facts, ensuring zero LLM overhead for flow control [docs/architecture.md:24-24]().
2.  **Semantic Arbitration**: Boundary-crossing decisions (e.g., "how to resolve a deadlock") are handled by the **Arbiter**, with every decision logged for audit [docs/architecture.md:66-68]().
3.  **Tools as the Sole Interface**: Workers cannot touch the filesystem directly. Every tool call must return facts, not instructions [docs/architecture.md:61-62]().
4.  **Observation Discipline**: The UI and diagnostic systems (`internal/diag`) are passive consumers. They read events but never modify the control flow [docs/architecture.md:40-49]().
5.  **Explicit Deadlock Boundaries**: The Engine tracks repeat instructions. If a worker fails to advance the state, the system triggers an Arbiter consultation or a hard melt-down after 5 repeats [internal/host/engine.go:73-76]().

---

## Control Flow: From Input to Output

Control flow starts with user input and enters a deterministic loop where the Engine orchestrates Workers through the `subagent.Runner`.

### System Flow Diagram
This diagram bridges the **Natural Language Space** (Instructions/Prompts) with the **Code Entity Space** (Engine, Router, Arbiter).

```mermaid
graph TD
    subgraph "Entry Layer"
        User["User Input/Steer"]
    end

    subgraph "Host Layer (internal/host)"
        H["host.Host"]
        E["host.engine"]
        R["flow.Route (Pure Function)"]
        G["ChapterAdvanceGate"]
    end

    subgraph "Agent Layer (internal/agents)"
        W["Workers (Writer/Architect/Editor)"]
        A["Arbiter (Semantic Decisions)"]
    end

    subgraph "Persistence Layer (internal/store)"
        S["store.Store"]
        CP["CheckpointStore"]
    end

    User -->|"/start or steer"| H
    H -->|enqueue| E
    E -->|LoadState| S
    S -.->|Facts| R
    R -->|Instruction| E
    E -->|Allow?| G
    E -->|Run| W
    E -->|Decide| A
    W -->|tool_call| T["Tools (internal/tools)"]
    T -->|Atomic Save| S
    T -->|Append| CP
    A -->|Decision| E
```
**Sources:** [internal/host/engine.go:183-255](), [docs/architecture.md:72-92](), [README.md:28-45]()

### Component Association Table

| System Name | Code Entity / File Path | Role |
| :--- | :--- | :--- |
| **Deterministic Engine** | `internal/host/engine.go:engine` | The core loop: `LoadState` → `Route` → `runWorker` [internal/host/engine.go:26-29](). |
| **Flow Router** | `internal/flow/router.go:Route` | Computes `Instruction` from `FlowState` [docs/architecture.md:63-64](). |
| **Semantic Arbiter** | `internal/arbiter/` | LLM-based decision functions for intervention and failure [docs/architecture.md:66-68](). |
| **Store** | `internal/store/store.go:Store` | Manages `Progress`, `Checkpoints`, and `Artifacts` [docs/architecture.md:89-91](). |
| **Advance Gate** | `internal/host/gate.go:ChapterAdvanceGate` | Enforces "User Review" mode and chapter limits [internal/host/engine.go:43-43](). |

---

## Detailed Subsystems

For deep technical details on each layer, refer to the following child pages:

### [Host Runtime](#2.1)
Covers the `host.Host` lifecycle (idle/running/paused), the `engine` loop execution, and the `BudgetSentinel` for cost control.
*See [Host Runtime](#2.1) for details.*

### [Flow Router and Dispatcher](#2.2)
Explains how `flow.Route` maps project facts to the next `Instruction` and how the Engine handles deadlock detection via `repeats` counters.
*See [Flow Router and Dispatcher](#2.2) for details.*

### [Agent Orchestration](#2.3)
Details the assembly of the specialized sub-agents (Writer, Architect, Editor) and the `StopGuard` mechanism that prevents premature turn ending.
*See [Agent Orchestration](#2.3) for details.*

### [Context Management](#2.4)
Describes the hierarchical memory model (Volume/Arc/Chapter) and the `StoreSummaryCompact` pipeline for handling long-form narrative context.
*See [Context Management](#2.4) for details.*

**Sources:** [internal/host/engine.go:1-76](), [docs/architecture.md:1-103](), [README.md:24-82]()

---

