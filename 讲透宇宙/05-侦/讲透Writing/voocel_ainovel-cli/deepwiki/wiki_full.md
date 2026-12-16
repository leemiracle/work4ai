# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- cmd/ainovel-cli/main.go
- config.example.jsonc
- internal/bootstrap/config.example.jsonc
- internal/bootstrap/config.go
- internal/bootstrap/config_test.go
- internal/bootstrap/configfile.go
- internal/bootstrap/configfile_test.go
- internal/bootstrap/models.go
- internal/bootstrap/setup.go
- internal/entry/tui/command_model.go
- internal/logger/logger.go
- internal/logger/logger_test.go

</details>



This section covers the initial setup, configuration, and execution of `ainovel-cli`. The system is designed to be self-bootstrapping, guiding users through a setup wizard on their first run to establish the necessary LLM provider credentials and global preferences.

## Installation

The project provides a one-liner installation script for Unix-like systems (macOS and Linux). This script detects the OS and architecture, downloads the latest release from GitHub, and installs it to a local binary directory.

```bash
curl -fsSL https://raw.githubusercontent.com/voocel/ainovel-cli/main/scripts/install.sh | sh
```
**Sources:** [README.md:196-201](), [cmd/ainovel-cli/main.go:43-49]()

## First-Run Setup Wizard

When the binary is executed and no configuration file is detected via `bootstrap.NeedsSetup` [internal/bootstrap/setup.go:23-33](), the system triggers the `bootstrap.RunSetup` wizard. This is an interactive Bubble Tea-based TUI that collects the minimum viable configuration to start writing.

### Setup Workflow
1.  **Provider Selection:** Choose from pre-configured presets (OpenRouter, Anthropic, DeepSeek, Ollama, etc.) or define a `custom` proxy [internal/bootstrap/setup.go:52-64]().
2.  **API Key:** Input the credential for the selected provider. Key masking is applied for security [internal/bootstrap/setup.go:201-206]().
3.  **Base URL:** Override the default API endpoint. This is pre-filled for local instances like Ollama (`http://localhost:11434/v1`) [internal/bootstrap/setup.go:61]().
4.  **Model Name:** Specify the primary model (e.g., `claude-3-5-sonnet-20241022`).

Upon completion, the wizard:
*   Saves the configuration to `~/.ainovel/config.json` [internal/bootstrap/setup.go:161-164]().
*   Generates a commented `config.example.jsonc` template in the same directory for reference [internal/bootstrap/setup.go:185-191]().
*   Ensures the global rules directory `~/.ainovel/rules/` exists for user-defined writing preferences [internal/bootstrap/setup.go:170-179]().

**Sources:** [internal/bootstrap/setup.go:79-183](), [cmd/ainovel-cli/main.go:53-64]()

## Configuration System

The configuration uses a tiered merge strategy implemented in `bootstrap.LoadConfig` [internal/bootstrap/configfile.go:68-97]().

### Tiered Loading Order
1.  **Global Config:** `~/.ainovel/config.json` (Lowest priority/Base settings) [internal/bootstrap/configfile.go:15-22]().
2.  **Project Config:** `./.ainovel/config.json` (Project-level overrides) [internal/bootstrap/configfile.go:47-51]().

The `bootstrap.mergeConfig` function performs a deep merge: non-zero fields in the project config overwrite global ones, while maps like `Providers` and `Roles` are merged by key [internal/bootstrap/configfile.go:136-217]().

### The "Provider-as-Pointer" Concept
In `ainovel-cli`, the top-level `provider` field is a **pointer** to a key within the `providers` map. This allows multiple roles to share the same credential while using different models or extra request parameters.

**Config Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRole["Agent Role (e.g. Writer)"]
        LLMService["LLM Service (e.g. OpenRouter)"]
    end

    subgraph "Code Entity Space (internal/bootstrap/config.go)"
        Config["Config struct"]
        RoleCfg["RoleConfig struct"]
        ProvCfg["ProviderConfig struct"]
        ModelCfg["ModelConfig struct"]
        
        Config -- "Roles map" --> RoleCfg
        Config -- "Providers map" --> ProvCfg
        ProvCfg -- "Models slice" --> ModelCfg
        RoleCfg -- "Provider field (string pointer)" --> ProvCfg
    end
    
    UserRole -.-> RoleCfg
    LLMService -.-> ProvCfg
```
**Sources:** [internal/bootstrap/config.go:51-82](), [internal/bootstrap/config.go:171-184](), [internal/bootstrap/config.go:200-222]()

## Execution Modes

The CLI supports two primary modes, determined by the `--headless` flag [cmd/ainovel-cli/main.go:50]().

### TUI Mode (Default)
The Terminal User Interface (TUI) provides a multi-pane view for event logs, streaming output, and project status.
*   **Entry Point:** `tui.Run(cfg, bundle, versionInfo)` [cmd/ainovel-cli/main.go:126-128]().
*   **Interaction:** Supports a command palette (e.g., `/model` to switch models, `/config` to edit providers) [internal/entry/tui/command_model.go:272-280]().

### Headless Mode
Used for automated environments or CI/CD.
*   **Flag:** `--headless` [cmd/ainovel-cli/main.go:167-168]().
*   **Prompt Input:** Requires `--prompt` or `--prompt-file`. Use `--prompt-file -` to read from stdin [cmd/ainovel-cli/main.go:230-242]().
*   **Entry Point:** `headless.Run(cfg, bundle, options)` [cmd/ainovel-cli/main.go:117-119]().

### CLI Flags Reference
| Flag | Description |
| :--- | :--- |
| `--headless` | Run without the TUI. Requires a prompt. |
| `--prompt <str>` | The novel requirement string. |
| `--prompt-file <path>` | Path to a file containing the requirement. |
| `--version` / `-v` | Print version information [cmd/ainovel-cli/main.go:145-151]().
| `update [version]` | Perform self-update to latest or specific version [cmd/ainovel-cli/main.go:205-223]().

**Sources:** [cmd/ainovel-cli/main.go:130-195]()

## Model and Role Management

The `bootstrap.ModelSet` manages `SwappableModel` instances for each role. This allows for "hot-swapping" models during a run without interrupting the engine [internal/bootstrap/models.go:41-49]().

### Role Assignments
Configurable roles in `knownRoles` include [internal/bootstrap/config.go:190-197]():
*   `architect`: World-building and outlining.
*   `writer`: Content generation.
*   `editor`: Quality review.
*   `import_*`: Specialized roles for the novel import pipeline.

### Failover System
The `RoleConfig` supports `Fallbacks`. If the primary model fails (rate limits, timeouts), the `failoverModel` attempts the request using the next available `ModelRef` in the fallback list [internal/bootstrap/models.go:149-163]().

**Model Lifecycle Diagram**
```mermaid
sequenceDiagram
    participant H as internal/host/host.go
    participant MS as bootstrap.ModelSet
    participant SM as bootstrap.SwappableModel
    participant AC as agentcore.ChatModel

    H->>MS: ForRole("writer")
    MS->>SM: StructuredOutputFacts()
    SM->>AC: Execute Request (agentcore.ChatModel)
    Note over SM, AC: User issues /model switch in TUI
    MS->>SM: Swap(newProvider, newModel, newInstance, jsonSchema)
    Note over SM: Future requests use newInstance transparently
```
**Sources:** [internal/bootstrap/models.go:72-94](), [internal/bootstrap/models.go:100-107](), [internal/bootstrap/models.go:138-145]()

## Output Directory Structure

The `OutputDir` is defined per project (defaults to the current working directory). Within this root, the following structure is maintained:

| Path | Purpose |
| :--- | :--- |
| `artifacts/` | Persisted narrative facts (Premise, Characters, Outline, Chapters). |
| `checkpoints/` | JSONL audit trails for step-level recovery [README.md:14-15](). |
| `sessions/` | Raw LLM request/response logs per agent role. |
| `logs/` | System execution logs (`ainovel.log`) [internal/logger/logger.go:82-93](). |
| `progress.json` | Current flow state and chapter completion status. |
| `usage.json` | Token usage and cost tracking for the project. |

**Sources:** [internal/bootstrap/config.go:202](), [internal/logger/logger.go:43-54](), [README.md:41-44]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config.example.jsonc
- internal/bootstrap/config.example.jsonc
- internal/bootstrap/config.go
- internal/bootstrap/config_test.go
- internal/bootstrap/configfile.go
- internal/bootstrap/configfile_test.go
- internal/bootstrap/models.go
- internal/bootstrap/setup.go
- internal/entry/tui/command_model.go
- internal/notify/notify.go
- internal/notify/notify_test.go

</details>



The configuration system in `ainovel-cli` manages LLM provider credentials, agent-to-model role assignments, budget constraints, and context window management. It utilizes a tiered merge strategy to allow global defaults while supporting project-specific overrides.

## Configuration Files and Hierarchy

The application resolves configuration by merging two distinct layers in increasing order of priority. This allows users to maintain a global credential store while fine-tuning model selection for specific novel projects.

| Layer | Path | Purpose |
| :--- | :--- | :--- |
| **Global** | `~/.ainovel/config.json` | Base credentials and default models. [internal/bootstrap/configfile.go:15-22]() |
| **Project** | `./.ainovel/config.json` | Project-specific style, budget, and model overrides. [internal/bootstrap/configfile.go:47-51]() |

### The "Provider as Pointer" Concept
A critical architectural detail is that the top-level `provider` and role-level `provider` fields act as **pointers** (keys) to entries within the `providers` map. Changing a provider name requires a corresponding entry in the `providers` block containing the `api_key` and `base_url`. [internal/bootstrap/config.example.jsonc:2-12]()

### Tiered Merge Logic
The `mergeConfig` function implements the following logic:
1. **Primitive Fields**: `Provider`, `ModelName`, `ReasoningEffort`, `Style`, and `ContextWindow` are overwritten if present in the overlay. [internal/bootstrap/configfile.go:137-151]()
2. **Maps**: `Providers` and `Roles` are merged by key. If a key exists in both, the overlay's sub-fields (like `APIKey`, `ExtraBody`, or `Fallbacks`) overwrite the base. [internal/bootstrap/configfile.go:154-206]()
3. **Structs**: `Budget` and `Notify` are replaced as entire blocks rather than merged field-by-field. [internal/bootstrap/configfile.go:209-214]()

**Sources:** [internal/bootstrap/configfile.go:68-97](), [internal/bootstrap/configfile.go:136-217]()

---

## Data Structures and Code Entities

The configuration is parsed into the `Config` struct, which serves as the source of truth for the `ModelSet` and the `Host` runtime.

### Configuration Entity Relationship
The following diagram illustrates how the `Config` struct maps to the runtime `ModelSet` and individual `SwappableModel` instances.

"Configuration to Runtime Mapping"
```mermaid
graph TD
    subgraph "Config Entity Space (internal/bootstrap/config.go)"
        C["Config"] --> P["Providers map[string]ProviderConfig"]
        C --> R["Roles map[string]RoleConfig"]
        C --> B["Budget BudgetConfig"]
    end

    subgraph "Code Execution Space (internal/bootstrap/models.go)"
        MS["ModelSet"] -- "ForRole(role)" --> SM["SwappableModel"]
        MS -- "ForRoleWithFailover()" --> FM["failoverModel"]
        SM -- "Swap()" --> AM["agentcore.ChatModel"]
    end

    C -- "Initial Load" --> MS
    R -- "createModelFromConfig()" --> AM
    P -- "API Credentials" --> AM
    MS -- "Swap(role, provider, model)" --> SM
```
**Sources:** [internal/bootstrap/config.go:199-228](), [internal/bootstrap/models.go:129-135](), [internal/bootstrap/models.go:201-238]()

---

## Provider and Model Definitions

### Provider Configuration
The `ProviderConfig` struct defines the connection parameters for an LLM API.
- **Type**: API protocol (e.g., `openai`, `anthropic`, `gemini`). If omitted, it must be a provider registered in `litellm`. [internal/bootstrap/config.go:158-168]()
- **ExtraBody**: Arbitrary parameters (like `temperature` or `top_p`) merged into the OpenAI-compatible request body. [internal/bootstrap/config.go:57-60]()
- **Extra**: HTTP-level configuration such as `headers` or `user_agent`. [internal/bootstrap/config.go:61-63]()
- **StreamIdleTimeout**: A watchdog timer for streaming responses. Defaults to 5 minutes, which is sufficient for reasoning models like DeepSeek-R1 that may have long silent thinking phases. [internal/bootstrap/config.go:64-69](), [internal/bootstrap/config.go:123-127]()

### Role-to-Model Mappings
The system supports specific model assignments for different agents via the `Roles` map. Valid roles include `architect`, `writer`, `editor`, and import-specific tasks like `import_segment`. [internal/bootstrap/config.go:190-197]()

**Sources:** [internal/bootstrap/config.go:50-82](), [internal/bootstrap/config.go:177-184]()

---

## Context Window and Compression Strategy

The configuration influences how the context engine handles memory. The system uses a proactive compression strategy to avoid "attention decay" in large-window models.

### Threshold Calculation
- **Default Window**: 200,000 tokens (if not explicitly configured). [internal/bootstrap/config.go:19]()
- **CompactRatio**: 0.85. Compression triggers when `tokens >= window * 0.85`. [internal/bootstrap/config.go:21-26]()
- **MinCompactReserve**: 8,000 tokens. Ensures enough buffer for large tool responses (like `commit_chapter`) after compression to prevent immediate re-triggering. [internal/bootstrap/config.go:28-31]()

The function `CompactReserveTokens(window)` calculates the reserve space:
`reserve = max(MinCompactReserve, window * (1 - CompactRatio))` [internal/bootstrap/config.go:39-48]()

---

## Budget and Notifications

### Budget Settings
The `BudgetConfig` allows users to set a "fuse" for project costs.
- **BookUSD**: Enables the budget policy if `> 0`.
- **HardStop**: If `true`, the `Host` aborts immediately upon exceeding budget. If `false`, it triggers a graceful shutdown after the current agent task. [internal/bootstrap/config.example.jsonc:121-129]()

### Notification Hooks
The `NotifyConfig` supports a `Command` field for custom alerting (e.g., mobile push via `curl`).
- **Execution**: Metadata is passed via environment variables: `NOTIFY_TITLE`, `NOTIFY_BODY`, `NOTIFY_KIND`, and `NOTIFY_LEVEL`. The full JSON payload is also sent to `stdin`. [internal/notify/notify.go:118-131]()
- **Supported Events**: `run_end`, `budget`, `advance_gate`, `stop_guard`, `plan_start`, `deadlock`, and `worker_failure`. [internal/notify/notify.go:28-36]()

"Notification Dispatch Flow"
```mermaid
graph LR
    subgraph "Host Runtime"
        E["Event Trigger"] --> N["notify.Notifier.Send(Notification)"]
    end

    subgraph "internal/notify/notify.go"
        N -- "Async Goroutine" --> D["deliver(nt)"]
        D -- "n.command != ''" --> RC["runCommand()"]
        D -- "n.command == ''" --> RS["runSystem()"]
    end

    subgraph "External"
        RC -- "Env Vars + Stdin" --> Shell["User Command (curl/ntfy)"]
        RS -- "Platform API" --> Desktop["OS Notification"]
    end
```
**Sources:** [internal/notify/notify.go:82-114](), [internal/notify/notify.go:141-148](), [internal/bootstrap/config.example.jsonc:131-144]()

---

# Page: Core Architecture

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

# Page: Host Runtime

# Host Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/prompt-cache-design.md
- internal/domain/usage.go
- internal/host/book_lock.go
- internal/host/book_lock_test.go
- internal/host/budget.go
- internal/host/budget_test.go
- internal/host/host.go
- internal/host/options.go
- internal/host/resume.go
- internal/host/usage.go
- internal/host/usage_replay.go
- internal/host/usage_test.go

</details>



The Host Runtime, implemented in `internal/host/host.go`, serves as the "thin shell" and orchestration layer of the system [internal/host/host.go:36-38](). Its primary responsibility is to manage the lifecycle of the creative process, coordinate events between the AI agents and the user interface, and enforce operational policies (such as budgets) without making any creative or narrative decisions itself [internal/host/host.go:36-37]().

## Lifecycle and State Management

The Host operates a finite state machine to manage the project's execution status.

### Lifecycle States
The runtime exists in one of four mutually exclusive states [internal/host/host.go:88-93]():
*   **`lifecycleIdle`**: The initial state upon creation.
*   **`lifecycleRunning`**: The active state where the `engine` is processing instructions.
*   **`lifecyclePaused`**: Execution is suspended, typically waiting for user intervention or manual pause.
*   **`lifecycleCompleted`**: The project has reached its final conclusion.

### Control Methods
The Host provides thread-safe methods to transition between these states:
*   **`Start(prompt)`**: Initializes a new project, clearing stale signals and setting the initial `FlowState` [internal/host/host.go:303-348]().
*   **`Resume()`**: Restarts a paused or stopped project from the last valid checkpoint by reloading state from the `Store` [internal/host/host.go:351-401]().
*   **`Abort()`**: Triggers a graceful shutdown by canceling the `engine` context and releasing exclusive locks [internal/host/host.go:449-468]().
*   **`Continue()`**: Resumes execution after a chapter completion to begin the next phase [internal/host/host.go:404-446]().

### Host Control Flow and State Transitions
The following diagram illustrates how Host methods trigger state changes and interact with the internal `engine`.

**Title: Host Lifecycle State Machine**
```mermaid
graph TD
    subgraph "Host States"
        IDLE["lifecycleIdle"]
        RUNNING["lifecycleRunning"]
        PAUSED["lifecyclePaused"]
        COMPLETED["lifecycleCompleted"]
    end

    IDLE -- "Start()" --> RUNNING
    PAUSED -- "Resume() / Continue()" --> RUNNING
    RUNNING -- "Abort() / Budget Stop" --> PAUSED
    RUNNING -- "flow.PhaseComplete" --> COMPLETED

    subgraph "Code Entities"
        H_START["Host.Start()"]
        H_RESUME["Host.Resume()"]
        H_ABORT["Host.Abort()"]
        ENG["internal/host/engine.go"]
    end

    H_START -.-> IDLE
    H_RESUME -.-> PAUSED
    H_ABORT -.-> RUNNING
    RUNNING == "Run Loop" ==> ENG
```
Sources: [internal/host/host.go:88-93](), [internal/host/host.go:303-468]()

---

## Operational Safeguards

### BudgetSentinel
The `BudgetSentinel` enforces financial limits defined in the configuration [internal/host/budget.go:21-22]().
*   **Monitoring**: It receives cost updates from the `UsageTracker` after every LLM call via the `OnCost` callback [internal/host/budget.go:70-71]().
*   **Thresholds**: It triggers a `warn` event at `WarnRatio` and an `error` event when the budget is exceeded [internal/host/budget.go:81-91]().
*   **Enforcement**: 
    *   **Soft Stop**: By default, it waits for a `subagent` tool execution to end before pausing to avoid interrupting a creative unit [internal/host/budget.go:96-104]().
    *   **Hard Stop**: If `HardStop` is enabled, it triggers an immediate `Abort` [internal/host/budget.go:85-88]().
*   **Blind Zone Detection**: If it detects 5 consecutive calls with zero cost increase (`blindZeroStreak`), it warns that the budget policy may be ineffective due to missing pricing data [internal/host/budget.go:49-51](), [internal/host/budget.go:75-77]().

### UsageTracker
The `UsageTracker` aggregates token usage and costs across all agents and models [internal/host/usage.go:31-32]().
*   **Normalization**: It maps specific sub-agents (e.g., `architect_short`) to general roles (`architect`) for consistent tracking [internal/host/usage.go:149]().
*   **Persistence**: It uses an `autoSaveLoop` to periodically flush usage data to `meta/usage.json` [internal/host/usage.go:67-68]().
*   **Cache Tracking**: It detects "Cache Breaks" where the input prefix remains stable but the cache hit rate drops significantly, signaling potential provider-side eviction [internal/host/usage.go:162-179]().
*   **Replay Mechanism**: On startup, if the usage file is missing, it can reconstruct the totals by scanning agent session logs (`.jsonl` files) via `ReplaySessions` [internal/host/usage_replay.go:42-58]().

**Title: Usage and Budget Coordination**
```mermaid
graph TD
    subgraph "Host Runtime"
        UT["UsageTracker"]
        BS["BudgetSentinel"]
    end

    subgraph "Persistence"
        US["meta/usage.json"]
        SS["meta/sessions/*.jsonl"]
    end

    UT -- "OnCost(total)" --> BS
    UT -- "autoSaveLoop" --> US
    SS -- "ReplaySessions()" --> UT
    BS -- "abort()" --> ENG["Engine (Stop)"]
    BS -- "report()" --> UI["TUI/Events"]
```
Sources: [internal/host/usage.go:31-75](), [internal/host/budget.go:70-118](), [internal/host/usage_replay.go:42-58]()

---

## The Observer and Telemetry

The `observer` (internal to `host.go`) projects internal agent events into UI-friendly structures and handles stream extraction [internal/host/host.go:211]().

### Event Projection
The Host maintains an `events` channel that carries `Event` objects containing metadata about agent activity, tool usage, and system status [internal/host/host.go:59](), [internal/host/host.go:205]().

### Resource Management
*   **Book Lease**: The Host acquires a file-based lock (`.ainovel.lock`) on the output directory to prevent concurrent access by multiple instances [internal/host/book_lock.go:17-21](), [internal/host/host.go:108-111]().
*   **Exclusive Tasks**: Background operations like `Import` or `Simulate` set an `exclusive` flag on the Host to prevent overlapping long-running jobs [internal/host/host.go:66-70]().

**Title: Host Internal Coordination**
| Entity | Responsibility | Source |
| :--- | :--- | :--- |
| `bookLease` | Cross-process directory locking using `flock`. | [internal/host/book_lock.go:19-21]() |
| `UsageTracker` | Token/Cost aggregation and cache break detection. | [internal/host/usage.go:46-80]() |
| `BudgetSentinel` | Enforcing spending limits and "blind zone" warnings. | [internal/host/budget.go:29-47]() |
| `observer` | Mapping `agentcore` events to Host `events` channel. | [internal/host/host.go:211]() |
| `exclusive` | Locking the Host for singular background tasks. | [internal/host/host.go:66]() |

Sources:
* [internal/host/host.go:36-93]()
* [internal/host/host.go:108-111]()
* [internal/host/host.go:205-211]()
* [internal/host/host.go:303-468]()
* [internal/host/budget.go:21-22]()
* [internal/host/budget.go:49-51]()
* [internal/host/budget.go:70-118]()
* [internal/host/usage.go:31-80]()
* [internal/host/usage.go:149-179]()
* [internal/host/usage_replay.go:42-58]()
* [internal/host/book_lock.go:17-21]()

---

# Page: Flow Router and Dispatcher

# Flow Router and Dispatcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture.md
- docs/chapter-advance-gate.md
- docs/engine-arbiter.md
- docs/engine-rfc.md
- internal/agents/agentcore_contract_test.go
- internal/agents/editor_stop_flow_test.go
- internal/flow/advance.go
- internal/flow/advance_test.go
- internal/flow/router.go
- internal/flow/router_exhaustive_test.go
- internal/flow/router_test.go
- internal/flow/state.go
- internal/host/advance_gate.go
- internal/host/advance_gate_test.go
- internal/host/engine.go
- internal/host/engine_test.go
- internal/revision/migration.go
- internal/revision/revision_test.go

</details>



The **Flow Router** and **Engine** form the Host's "central nervous system." Following the 2026-07-12 architecture evolution, the project moved from a long-running LLM Coordinator to a deterministic execution loop. The **Flow Router** is a pure function that computes the next `Instruction` from project facts, while the **Engine** (replacing the old Dispatcher logic) executes these instructions by directly running specialized Workers (Architect, Writer, Editor) or consulting the **Arbiter** for semantic decisions.

## Flow Router: The Pure Decision Engine

The `flow.Router` is a pure function that computes the next `Instruction` based on the current project `State`. By design, it contains no I/O or Store calls, making the core orchestration logic highly testable via exhaustive specification tests [internal/flow/router.go:3-10]().

### Decision Priority Matrix
The `Route` function evaluates facts in a strict hierarchy. The first matching condition determines the next instruction [internal/flow/router.go:90-105]():

| Priority | Condition | Next Action (Instruction) |
| :--- | :--- | :--- |
| 1 | `Phase == PhaseComplete` | `nil` (Host issues final summary) |
| 2 | `Phase != PhaseWriting` | `nil` or `architect`: Fill missing foundation [internal/flow/router.go:119-132]() |
| 3 | `PendingRewrites` not empty | `writer`: Rewrite/Polish specific chapter [internal/flow/router.go:135-147]() |
| 4 | `Flow == FlowSteering` | `nil` (User intervention in progress) |
| 5 | `AggregateRefresh` required | `editor`: Rebuild missing Arc/Vol summaries [internal/flow/router.go:161-191]() |
| 6 | `ImmediateFeedbackCount > 0` | `architect`: Process external revisions [internal/flow/router.go:193-199]() |
| 7 | Arc End & No Arc Review | `editor`: Perform arc-level review [internal/flow/router.go:205-213]() |
| 8 | Arc End & No Arc Summary | `editor`: Generate arc summary [internal/flow/router.go:214-219]() |
| 9 | Volume End & No Vol Summary | `editor`: Generate volume summary [internal/flow/router.go:220-225]() |
| 10 | Arc Needs Expansion | `architect_long`: Expand arc skeleton [internal/flow/router.go:226-230]() |
| 11 | Default | `writer`: Write next chapter [internal/flow/router.go:240-244]() |

**Sources:** [internal/flow/router.go:105-245](), [internal/flow/router_exhaustive_test.go:35-91]()

### Natural Language to Code Entity Space: Routing Flow
This diagram illustrates how narrative states map to code entities within the `flow` package.

```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Chapter Finished?"]
        N2["Is it an Arc Boundary?"]
        N3["Need Rewrite?"]
    end

    subgraph "Code Entity Space (internal/flow)"
        LS["LoadState()"] --> S["State struct"]
        S --> R["Route()"]
        R --> I["Instruction struct"]
        
        I -->|Agent| A["architect_long / writer / editor"]
        I -->|Task| T["'Write Chapter 5' / 'Expand Arc 2'"]
        
        P["domain.Progress"] --> S
        B["store.ArcBoundary"] --> S
    end

    N1 -.-> P
    N2 -.-> B
    N3 -.-> P
```
**Sources:** [internal/flow/router.go:31-53](), [internal/flow/state.go:14-37](), [internal/domain/runtime.go:123-138]()

---

## Engine: The Deterministic Loop

The `engine` (defined in `internal/host/engine.go`) is the serial executor that drives the writing process. It reads facts, calls the Router, and runs Workers directly using `subagent.Runner` [internal/host/engine.go:26-31]().

### Execution Cycle
1. **Load State**: Calls `flow.LoadState` to gather all facts from the `Store` [internal/host/engine.go:198-202]().
2. **Route**: Calls `flow.Route(state)` to get the next `Instruction` [internal/host/engine.go:217]().
3. **Pre-check & Gate**: Validates the instruction against the `ChapterAdvanceGate` to ensure user permissions (e.g., `/next`) are respected [internal/host/engine.go:232-247]().
4. **Run Worker**: Directly invokes `subagent.Runner.Run`. Progress events are relayed via `agentcore.WithToolProgress` to the TUI [internal/host/engine.go:95-98](), [internal/host/engine.go:255]().
5. **Deadlock Tracking**: If the Router returns the same `Agent+Task` multiple times without state progress, the Engine increments a `repeats` counter [internal/host/engine.go:60-63]().

### Deadlock and Failure Handling
The Engine enforces strict upper bounds on non-progressive loops [internal/host/engine.go:73-76]():
- **Repeats == 3**: The Engine consults the **Arbiter** (`deadlock` scenario) to find a semantic way out [internal/host/engine.go:248-253]().
- **Repeats == 5**: Hard abort/pause to prevent infinite token consumption [internal/host/engine.go:75]().
- **Worker Failure**: If a Worker returns an error, the Engine retries once. If it fails again, it consults the Arbiter (`worker_failure` scenario) [internal/host/engine.go:64-69]().

**Sources:** [internal/host/engine.go:183-265](), [docs/engine-rfc.md:1-50]()

---

## Arbiter: Semantic Decision Making

When the path forward is not deterministic (e.g., user intervention, complex failures, or choosing an Architect type), the Engine calls the **Arbiter**.

- **Pure Decisions**: Arbiter functions (e.g., `DecideIntervention`) are pure semantic evaluators that take facts and inputs and return structured decisions [docs/engine-arbiter.md:43-47]().
- **Decision Audit**: Every Arbiter decision is logged to `meta/decisions.jsonl` for offline replay and evaluation [docs/engine-arbiter.md:108-113]().
- **Boundary Submission**: While Arbiter decisions can be computed in parallel, any changes to the control state (like `hold` or `dispatch`) are queued and applied only at the Engine's loop boundary to ensure consistency [docs/engine-arbiter.md:127-130]().

**Sources:** [docs/engine-arbiter.md:49-60](), [internal/host/engine.go:78-86]()

---

## BudgetSentinel and Shutdown

The `BudgetSentinel` monitors cumulative token costs and enforces limits [internal/host/host.go:1-20]().

- **Hard Stop**: If `hardStop` is configured, the Engine is aborted immediately upon hitting the budget [internal/host/engine.go:261-264]().
- **Graceful Shutdown**: The Engine checks the budget at the end of every Worker run. If exceeded, it transitions to a `paused` state after the current task's artifacts are safely persisted [internal/host/engine.go:255-260]().

### System Entity Mapping: Control Flow
This diagram bridges the Host runtime entities to the execution flow.

```mermaid
sequenceDiagram
    participant E as engine (internal/host)
    participant R as flow.Router
    participant W as subagent.Runner (internal/agents)
    participant A as Arbiter (internal/arbiter)

    loop Deterministic Cycle
        E->>R: Route(State)
        alt Instruction found
            E->>W: Run(Agent, Task)
            W-->>E: Checkpoint / Error
        else No Instruction (Semantic Gap)
            E->>A: DecidePlanStart / DecideFailure
            A-->>E: Decision (Dispatch / Abort)
        end
        E->>E: trackDeadlock()
    end
```
**Sources:** [internal/host/engine.go:150-181](), [docs/architecture.md:73-92](), [internal/agents/agentcore_contract_test.go:5-20]()

**Sources for the entire page:**
- `internal/flow/router.go`
- `internal/flow/state.go`
- `internal/host/engine.go`
- `docs/architecture.md`
- `docs/engine-arbiter.md`
- `docs/engine-rfc.md`
- `internal/domain/runtime.go`
- `internal/flow/router_exhaustive_test.go`

---

# Page: Agent Orchestration

# Agent Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/prompts/arbiter-intervention.md
- go.mod
- go.sum
- internal/agents/build.go
- internal/agents/guard/guard_test.go
- internal/agents/guard/subagent_guards.go
- internal/arbiter/arbiter_test.go
- internal/arbiter/intervention.go
- internal/domain/runtime.go

</details>



The Agent Orchestration layer is responsible for assembling the hierarchical agent structure and defining the execution boundaries, memory strategies, and tool access for each participant. The system uses a **Coordinator-Subagent** pattern where a central `Coordinator` interprets host instructions and dispatches tasks to specialized sub-agents.

## BuildWorkers Pipeline

The `BuildWorkers` function in `internal/agents/build.go` serves as the composition root for the specialized sub-agents. It assembles the `architect_short`, `architect_long`, `writer`, and `editor` agents into a `subagent.Runner` [internal/agents/build.go:103-117]().

Key orchestration responsibilities of this pipeline include:
1.  **Tool Distribution**: Allocates specific toolsets to sub-agents. The `writer` receives tools like `NewDraftChapterTool` and `NewCommitChapterTool`, while the `editor` receives `NewSaveReviewTool` [internal/agents/build.go:130-145]().
2.  **Model Failover**: Configures agents with `ForRoleWithFailover`, allowing the system to switch models automatically if a provider returns a retryable error [internal/agents/build.go:159-161]().
3.  **Thinking Level Application**: Resolves reasoning effort (e.g., `ThinkingHigh`) based on the model's capabilities and user configuration [internal/agents/build.go:72-101]().
4.  **Prompt Caching**: Generates a stable `promptCacheBase` derived from the book directory's SHA256 hash to enable cross-session prompt caching without leaking local paths to providers [internal/agents/build.go:33-39, 187]().

### Orchestration Hierarchy Diagram

The following diagram illustrates how agents are assembled and their relationship to the Host and Store.

Title: Agent Assembly and Dispatch Architecture
```mermaid
graph TD
    subgraph "Entry Layer"
        H["internal/host/host.go: Host"]
    end

    subgraph "Orchestration Layer (internal/agents/build.go)"
        BW["BuildWorkers()"]
        Coord["internal/agents: Coordinator"]
        
        subgraph "Sub-Agents (subagent.Config)"
            AS["architect_short"]
            AL["architect_long"]
            WR["writer"]
            ED["editor"]
        end
    end

    subgraph "Infrastructure"
        S["internal/store/store.go: Store"]
        MS["internal/bootstrap: ModelSet"]
    end

    H -->|calls| BW
    BW -->|reads| MS
    BW -->|wires| Coord
    Coord -->|dispatches via subagent()| AS
    Coord -->|dispatches via subagent()| AL
    Coord -->|dispatches via subagent()| WR
    Coord -->|dispatches via subagent()| ED

    AS & AL & WR & ED -->|IO via Tools| S
    WR -.->|uses| WRP["WriterRestorePack"]
```
Sources: [internal/agents/build.go:109-220](), [internal/store/store.go:19](), [internal/bootstrap/models.go:15-20]()

## Sub-Agent Configuration

Each sub-agent is defined by a `subagent.Config` which dictates its behavior, retry logic, and mandatory output guards.

| Agent Name | Role | Max Turns | Retries | Stop Guard Factory |
| :--- | :--- | :--- | :--- | :--- |
| `architect_short` | Single-volume planning | 15 | 7 | `NewArchitectStopGuard` |
| `architect_long` | Multi-volume planning | 20 | 7 | `NewArchitectStopGuard` |
| `writer` | Chapter drafting | 30 | 7 | `NewWriterStopGuard` |
| `editor` | Review/Summary | 20 | 7 | `NewEditorStopGuard` |

### Idempotency and Retries
All sub-agents have `ToolsAreIdempotent` set to `true` [internal/agents/build.go:203, 221, 246](). Combined with `subagentMaxRetries = 7` [internal/agents/build.go:45](), this allows the `agentcore` runner to safely retry on network jitters or `503` errors without replaying tool side-effects, as tools only execute after a complete Assistant message is received [internal/agents/build.go:41-45]().

Sources: [internal/agents/build.go:41-46, 189-250]()

## StopGuard and Livelock Prevention

To ensure agents don't exit without persisting their work, `StopGuard` factories inject state-aware validation into the LLM's `end_turn` decision [internal/agents/guard/subagent_guards.go:50-60]().

### Checkpoint Delta Guard
The core mechanism is `newCheckpointDeltaGuard`, which captures a `baseline` checkpoint sequence at the start of a run [internal/agents/guard/subagent_guards.go:51-54](). It blocks termination unless specific `requiredSteps` (e.g., `commit` for the writer) have appeared in the `Store` since the baseline [internal/agents/guard/subagent_guards.go:88-93]().

### Escalation Logic
If an agent attempts to stop without fulfilling its contract, the guard:
1.  **Injects a Prompt**: Injects a specific message (e.g., `writerBlockMsg`) urging the agent to call the missing tool [internal/agents/guard/subagent_guards.go:133-145]().
2.  **Tracks Consecutive Blocks**: Increments a counter. If the agent fails to progress after `subagentMaxConsecutiveBlocks` (default 3), the guard upgrades the block to an `Escalate` signal, terminating the loop to prevent infinite token consumption [internal/agents/guard/subagent_guards.go:13-14, 101-108]().
3.  **Hard Stop Detection**: If the provider returns `safety` or `content_filter` stop reasons, the guard escalates immediately, as these are unrecoverable via prompt injection [internal/agents/guard/subagent_guards.go:34-37, 64-72]().

Title: StopGuard Enforcement Flow
```mermaid
sequenceDiagram
    participant LLM as Sub-Agent (LLM)
    participant SG as StopGuard (internal/agents/guard)
    participant ST as Store (internal/store)

    LLM->>SG: Request end_turn (StopReason=Stop)
    SG->>ST: Check Checkpoints since baseline
    alt Required step (e.g. 'commit') missing
        SG-->>LLM: Deny! InjectMessage: "You must call commit_chapter..."
        LLM->>LLM: Continue thinking/acting
    else Required step found
        SG-->>LLM: Allow end_turn
    end
    
    Note over SG: After 3 consecutive blocks without progress
    SG-->>LLM: Escalate (Force Terminate)
```
Sources: [internal/agents/guard/subagent_guards.go:13-116](), [internal/agents/guard/guard_test.go:35-57]()

## Dispatch and Arbiter Coordination

While `BuildWorkers` assembles the agents, the `Arbiter` (defined in `internal/arbiter`) decides *which* agent to dispatch based on user intervention.

### Intervention Friage
The `Arbiter` uses a `Contract` to parse user input into an `InterventionDecision` [internal/arbiter/intervention.go:144-152](). It follows a strict triage priority:
*   **Rules**: Updates long-term writing rules [assets/prompts/arbiter-intervention.md:27]().
*   **Hold**: Sets an `AdvanceHoldOp` to pause execution at boundaries or specific chapters [internal/arbiter/intervention.go:128-134]().
*   **Reopen**: Triggers a `ReopenOp` to move a completed book back into writing phase for revisions [internal/arbiter/intervention.go:137-141]().
*   **Dispatch**: Routes to either `architect` (for plot/structure) or `editor` (for re-evaluating existing chapters) [assets/prompts/arbiter-intervention.md:21-23]().

Sources: [internal/arbiter/intervention.go:128-172](), [assets/prompts/arbiter-intervention.md:1-28]()

---

# Page: Context Management

# Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/agents/context_manager.go
- internal/agents/ctxpack/builder.go
- internal/agents/ctxpack/restore.go
- internal/agents/ctxpack/strategy_test.go
- internal/tools/novel_context.go
- internal/tools/novel_context_builders.go
- internal/tools/novel_context_test.go

</details>



Context Management in `ainovel-cli` is a multi-layered system designed to maintain narrative consistency across long-form writing (200+ chapters) while operating within the finite token limits of Large Language Models (LLMs). The architecture moves away from simple "sliding windows" toward a hybrid model of **active compression**, **structured state recovery**, and **dynamic thresholding**.

## 1. The Four-Layer Memory Model

The system organizes information into four distinct layers, varying in granularity and persistence. This ensures that while the LLM's immediate context window is kept lean, no critical narrative facts are lost.

| Layer | Type | Content | Persistence |
| :--- | :--- | :--- | :--- |
| **Short-term Tail** | Raw Messages | The most recent turns of the current session (raw tool calls, user prompts, and drafts). | Memory (Session) |
| **ContextSummary** | Compressed Text | A synthesized summary of the messages removed during a compaction event. | Memory (Injected) |
| **Structured Store** | Artifacts | Ground-truth facts: `premise`, `layered_outline`, `characters`, and `world_rules`. | Disk (JSON) |
| **Restore Packs** | State Snapshots | A pre-assembled "narrative anchor" injected at the start of a sub-agent's run. | Disk (Checkpoint) |

### Memory Data Flow
The `ContextEngine` coordinates the transition of data between these layers [internal/agents/context_manager.go:48-53](). When the window exceeds thresholds, the engine applies strategies to convert "Short-term Tail" messages into a "ContextSummary" or relies on the "Structured Store" to provide the necessary background via the `novel_context` tool [internal/tools/novel_context.go:107-165]().

**Sources:** [internal/agents/context_manager.go:22-59](), [internal/tools/novel_context.go:107-165](), [internal/tools/novel_context_builders.go:10-30]()

---

## 2. Compaction Thresholds and Logic

The system uses specific configuration parameters to manage the context window, ensuring the model always has enough "headroom" for the next generation.

*   **`ContextWindow`**: The total capacity of the model, resolved from the provider configuration [internal/agents/context_manager.go:49]().
*   **`ReserveTokens`**: A buffer (e.g., 8000-15000 tokens) reserved for the system prompt and immediate tool outputs, preventing the engine from filling the window to 100% [internal/agents/context_manager.go:50]().

### Context Engine Configuration
The `newContextManager` function initializes the `agentcore` engine with a stack of strategies [internal/agents/context_manager.go:22-59](). It sets up `ToolResultMicrocompact` to handle large tool outputs and `FullSummary` for history compression [internal/agents/context_manager.go:34-38]().

**Sources:** [internal/agents/context_manager.go:11-59]()

---

## 3. Compaction Strategies

The `ContextEngine` executes a chain of strategies to reduce token count when thresholds are met.

### StoreSummaryCompact Strategy
This is the primary strategy for the **Writer** agent. Instead of just summarizing chat history, it builds a narrative-aware summary from the `Store` [internal/agents/ctxpack/strategy_test.go:16-22]().
1.  **Build Summary**: It extracts the current volume/arc, recent chapter summaries, and the active chapter plan [internal/agents/ctxpack/builder.go:103-163]().
2.  **Narrative Anchor**: It replaces discarded messages with a summary that includes "Active Foreshadowing" and "Pending Reviews" [internal/agents/ctxpack/builder.go:145-160]().
3.  **Injection**: It ensures that the LLM's "Working Memory" is seeded with store-derived facts rather than potentially hallucinated history [internal/agents/ctxpack/builder.go:67-67]().

### FullSummary Strategy
A fallback strategy that uses the LLM to summarize the discarded message history into a concise paragraph to maintain the "vibe" and immediate task context [internal/agents/context_manager.go:38-38]().

**Sources:** [internal/agents/ctxpack/builder.go:55-68](), [internal/agents/ctxpack/strategy_test.go:16-76](), [internal/agents/context_manager.go:34-39]()

---

## 4. WriterRestorePack

Because sub-agents (Writer, Architect, Editor) are ephemeral and may be restarted due to errors or model switches, the `WriterRestorePack` acts as a "Save Game" for the narrative state.

*   **Role**: It gathers critical facts needed for the Writer to resume exactly where it left off, especially after a compaction event has cleared the recent message history [internal/agents/ctxpack/restore.go:103-111]().
*   **Contents**: Includes `ChapterPlan`, `OutlineEntry`, `CharacterSnapshot`, and `ForeshadowEntry` [internal/agents/ctxpack/builder.go:17-31]().
*   **Lifecycle**: The `Refresh` method loads the current chapter's context from the store and caches it in memory [internal/agents/ctxpack/restore.go:115-152](). It is then injected via a `PostSummaryHook` [internal/agents/ctxpack/restore.go:171-182]().

**Sources:** [internal/agents/ctxpack/restore.go:103-182](), [internal/agents/ctxpack/builder.go:70-92]()

---

## 5. Implementation Diagrams

### Context Assembly Flow
This diagram shows how the `novel_context` tool bridges the persistent `Store` into the LLM's active context window, using the `chapterContextEnvelope`.

```mermaid
graph TD
    subgraph "Code Entity Space (internal/tools)"
        CT["ContextTool"]
        CB["prepareChapterContext"]
        EV["chapterContextEnvelope"]
    end

    subgraph "Natural Language Space (LLM Context)"
        WM["working_memory"]
        EM["episodic_memory"]
        RP["reference_pack"]
    end

    subgraph "Persistence (internal/store)"
        ST["Store (Summaries/World/Characters)"]
    end

    CT -- "1. Execute(chapter=N)" --> CB
    CB -- "2. Load from Store" --> ST
    ST -- "3. Data Points" --> CB
    CB -- "4. Populate" --> EV
    EV -- "5. apply()" --> WM
    EV -- "5. apply()" --> EM
    EV -- "5. apply()" --> RP
```
**Sources:** [internal/tools/novel_context.go:107-165](), [internal/tools/novel_context_builders.go:10-85]()

### Restore Pack Injection
This diagram illustrates how the `WriterRestorePack` ensures continuity during agent recovery or context compaction using the `PostSummaryHook`.

```mermaid
graph LR
    subgraph "internal/store"
        PS["ProgressStore"]
        DS["DraftStore"]
        WS["WorldStore"]
    end

    subgraph "internal/agents/ctxpack"
        WRP["WriterRestorePack"]
        BS["buildWriterRestoreText"]
    end

    subgraph "internal/agents"
        CE["corecontext.ContextEngine"]
        PSH["PostSummaryHook"]
    end

    PS & DS & WS -- "Refresh()" --> WRP
    WRP -- "Calls" --> BS
    WRP -- "Hook()" --> PSH
    PSH -- "Inject In-Memory Cache" --> CE
```
**Sources:** [internal/agents/ctxpack/restore.go:115-182](), [internal/agents/ctxpack/builder.go:70-92]()

---

## 6. Budget Management and Trimming

To prevent the `novel_context` tool from returning a payload that exceeds the LLM's input limits, the system implements a strict priority-based trimming mechanism.

1.  **Priority Budgeting**: The tool uses a default budget (e.g., 100KB for Writer mode) [internal/tools/novel_context.go:160-163]().
2.  **Trimming**: The `trimByBudget` function removes low-priority fields if the JSON payload is too large [internal/tools/novel_context.go:168-170]().
3.  **Loading Summary**: A `_loading_summary` is generated to tell the LLM exactly what was loaded and what was trimmed (e.g., `ch=3 tier=standard V1A2 角色:5(快照)`) [internal/tools/novel_context.go:188-230]().
4.  **Error Handling**: If core facts (like `progress.json`) are corrupt, the assembly fails immediately to prevent the agent from writing in an inconsistent state [internal/tools/novel_context_test.go:138-159]().

**Sources:** [internal/tools/novel_context.go:158-185](), [internal/tools/novel_context.go:188-230](), [internal/tools/novel_context_test.go:138-159]()

---

# Page: Agent Roles and Prompts

# Agent Roles and Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/prompts/architect-long.md
- assets/prompts/architect-short.md
- assets/prompts/editor.md
- assets/prompts/writer.md
- go.mod
- go.sum
- internal/agents/build.go
- internal/store/outline.go
- internal/store/store.go

</details>



This page provides an overview of the four specialized LLM agent roles within the `ainovel-cli` ecosystem. The system employs a "LLM-driven, Host-serviced" architecture, where the **Coordinator** acts as the central intelligence, delegating specific creative tasks to the **Architect**, **Writer**, and **Editor** via the `subagent` tool.

## Division of Creative Responsibility

The orchestration is designed as a long-loop process where the Host initializes the environment and then hands control to the Coordinator. Each agent operates with a specialized system prompt and a distinct context envelope, collaborating through shared artifacts in the `Store` [internal/store/store.go:15-40]().

### Agent Interaction Flow
The following diagram illustrates how the Coordinator manages the lifecycle of a novel by routing to sub-agents based on the project's state.

"Agent Delegation and Tool Flow"
```mermaid
graph TD
    subgraph "Host Runtime"
        H["internal/host/host.go"] -- "Start/Resume" --> C["Coordinator Agent"]
    end

    subgraph "Coordinator (Decision Maker)"
        C -- "subagent(role='architect')" --> A["Architect Agent"]
        C -- "subagent(role='writer')" --> W["Writer Agent"]
        C -- "subagent(role='editor')" --> E["Editor Agent"]
    end

    subgraph "Sub-Agents (Specialists)"
        A -- "save_foundation()" --> S[("internal/store/store.go")]
        W -- "commit_chapter()" --> S
        E -- "save_review()" --> S
    end

    C -- "novel_context()" --> S
```
Sources: [internal/agents/build.go:103-117](), [internal/store/store.go:15-40](), [assets/prompts/architect-long.md:1-9]()

---

## Coordinator Agent
The **Coordinator** is the sole decision-maker in the system. It interprets instructions from the Host (such as `[Host 下达指令]` or `[用户干预]`), evaluates the current `Progress` state, and decides which sub-agent to invoke.

- **Routing Logic**: It uses the `subagent()` tool to dispatch tasks. It does not write prose or plan outlines itself but ensures the workflow transitions correctly between planning, writing, and reviewing.
- **Intervention Handling**: When a user provides real-time feedback, the Coordinator assesses the impact and instructs the relevant sub-agent to adjust.
- **StopGuard**: A specialized mechanism implemented via `guard.NewArchitectStopGuard` and related factories to prevent the LLM from prematurely ending its turn before a critical tool has been successfully executed [internal/agents/build.go:189-191]().

For details on decision-making and routing, see **[Coordinator Agent](#3.1)**.

---

## Architect Agent
The **Architect** is responsible for the structural foundation of the novel. It operates in two modes: `architect-short` for high-density, single-volume stories [assets/prompts/architect-short.md:1-2]() and `architect-long` for multi-volume serialized works [assets/prompts/architect-long.md:1-2]().

- **Foundation Sequence**: It follows a strict initialization sequence: Premise → Characters → World Rules → Outline → Compass [assets/prompts/architect-long.md:21-118]().
- **Rolling Planning**: In long-form mode, it only generates detailed chapters for the current arc, leaving future arcs as "skeletons" to be expanded Just-In-Time (JIT) via `save_foundation(type="expand_arc")` [assets/prompts/architect-long.md:17-18]().
- **Story Compass**: Manages the `ending_direction` and `open_threads` to ensure long-term narrative consistency and handle the `complete_book` protocol [assets/prompts/architect-long.md:99-118]().

For details on structural planning and rolling outlines, see **[Architect Agent](#3.2)**.

---

## Writer Agent
The **Writer** focuses on the execution of individual chapters. It follows a rigid protocol to ensure that every chapter is grounded in the established world state and character arcs.

- **Five-Step Protocol**: `novel_context` → `read_chapter` → `plan_chapter` → `draft_chapter` → `check_consistency` → `commit_chapter` [assets/prompts/writer.md:5-12]().
- **Anti-AI Tone**: Enforces strict stylistic constraints, avoiding "AI-typical" phrasing and utilizing `style_stats` to prevent repetitive sentence structures [assets/prompts/writer.md:41-53]().
- **Cast Ledger**: Tracks minor characters via `recent_cast` to maintain continuity for characters not found in the main `characters.json` [assets/prompts/writer.md:57-64]().

For details on the chapter writing pipeline and stylistic enforcement, see **[Writer Agent](#3.3)**.

---

## Editor Agent
The **Editor** provides quality control by reviewing completed chapters or entire arcs. It does not modify text directly but issues "verdicts" that the Coordinator uses to trigger rewrites or polishes.

- **Seven-Dimension Framework**: Reviews work based on Consistency, Character, Pacing, Continuity, Foreshadowing, Hook, and Aesthetic [assets/prompts/editor.md:37-84]().
- **Verdict System**: Issues a verdict of `accept`, `polish`, or `rewrite` based on the severity of issues found (critical/error/warning) [assets/prompts/editor.md:124-142]().
- **Summarization**: Generates arc summaries (`save_arc_summary`) and volume summaries (`save_volume_summary`) to facilitate long-term memory [assets/prompts/editor.md:143-164]().

For details on the review dimensions and verdict system, see **[Editor Agent](#3.4)**.

---

## Prompt-to-Code Mapping

The following diagram bridges the natural language instructions found in the system prompts to the underlying Go structures and tool definitions.

"Prompt Logic to Code Entity Mapping"
```mermaid
graph LR
    subgraph "System Prompts (Natural Language)"
        P1["architect-long.md"]
        P2["writer.md"]
        P3["editor.md"]
    end

    subgraph "Store Entities (internal/store/)"
        D1["OutlineStore"]
        D2["ProgressStore"]
        D3["CharacterStore"]
    end

    subgraph "Tool Definitions (internal/agents/build.go)"
        T1["NewSaveFoundationTool"]
        T2["NewCommitChapterTool"]
        T3["NewSaveReviewTool"]
    end

    P1 -- "save_foundation" --> T1
    P2 -- "commit_chapter" --> T2
    P3 -- "save_review" --> T3
    T1 -- "Persists to" --> D1
    T2 -- "Updates" --> D2
    T2 -- "Refers to" --> D3
```
Sources: [internal/agents/build.go:122-145](), [internal/store/store.go:19-37](), [assets/prompts/writer.md:5-12](), [assets/prompts/editor.md:115-123]()

---

# Page: Coordinator Agent

# Coordinator Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/prompts/arbiter-intervention.md
- go.mod
- go.sum
- internal/agents/build.go
- internal/agents/guard/subagent_guards.go
- internal/arbiter/arbiter_test.go
- internal/arbiter/intervention.go
- internal/domain/runtime.go

</details>



The **Coordinator Agent** is the central nervous system of the `ainovel-cli` engine. In the "LLM-driven, Host-serviced" architecture, the Coordinator is the **sole decision-maker** [internal/agents/build.go:103-107](). It operates in a long-running loop, interpreting instructions from the Host, dispatching tasks to specialized sub-agents, and resolving creative or structural conflicts without human intervention [internal/agents/build.go:183-188]().

## Core Responsibilities

The Coordinator does not perform creative writing or detailed structural planning itself. Instead, it manages the high-level flow of the project by orchestrating four specific worker roles: `architect_short`, `architect_long`, `writer`, and `editor` [internal/agents/build.go:103-107]().

1.  **Instruction Interpretation**: Processes `[Host 下达指令]` messages to determine the next logical step in the writing pipeline.
2.  **Sub-Agent Routing**: Uses the `subagent()` tool to delegate work based on the current `Phase` (e.g., `PhaseOutline`, `PhaseWriting`) [internal/domain/runtime.go:11-17]().
3.  **Intervention Handling**: Evaluates `[用户干预]` (User Interventions) via the `arbiter` package to decide if the project needs a replan, a rewrite, or a persistent style directive [internal/arbiter/intervention.go:144-151]().
4.  **Failure Resolution**: When a sub-agent fails, the Coordinator analyzes the error and decides whether to retry or re-dispatch [internal/agents/build.go:41-45]().

## Implementation Logic

The Coordinator is built using the `agentcore` library. It is initialized in `BuildWorkers` (which assembles the runners) and utilizes a specific system prompt and toolset [internal/agents/build.go:109-117]().

### Decision Flow Diagram
The following diagram illustrates how the Coordinator maps Host signals and User inputs to specific code-level sub-agent calls.

**Coordinator Dispatch Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        HostInstr["[Host 下达指令]"]
        UserInter["[用户干预]"]
        FailMsg["Sub-agent Error"]
    end

    subgraph "Coordinator Logic (Arbiter & Build)"
        Proc["internal/arbiter/intervention.go"]
        SubTool["subagent.Runner"]
        Decision["InterventionDecision"]
    end

    subgraph "Sub-Agent Targets (internal/agents/build.go)"
        AL["architect_long"]
        AS["architect_short"]
        WR["writer"]
        ED["editor"]
    end

    HostInstr --> Proc
    UserInter --> Proc
    FailMsg --> Proc

    Proc --> Decision
    Decision -->|DispatchOp| SubTool

    SubTool -->|PlanningTier: Long| AL
    SubTool -->|PlanningTier: Short| AS
    SubTool -->|Flow: Writing| WR
    SubTool -->|Flow: Reviewing| ED
```
**Sources:** [internal/arbiter/intervention.go:144-172](), [internal/agents/build.go:193-240](), [internal/domain/runtime.go:20-28]()

### Routing and Intervention Protocols

The Coordinator (assisted by the `arbiter`) follows strict protocols defined in `arbiter-intervention.md` to ensure stability [assets/prompts/arbiter-intervention.md:1-4]():

| Input Scenario | Action / Code Entity | Logic / Condition |
| :--- | :--- | :--- |
| **Start Project** | `architect_long` | Default for series or complex structures [assets/prompts/arbiter-intervention.md:21-22](). |
| **Short Story** | `architect_short` | Used for single-volume or simple tasks [internal/agents/build.go:193-200](). |
| **User: "Continue"** | `AdvanceHoldOp` | Cancels existing holds to resume the `FlowWriting` [internal/arbiter/intervention.go:128-134](). |
| **User: "Change Style"**| `InterventionDecision.Rules` | Persists long-term writing rules to the `RulesStore` [internal/arbiter/intervention.go:146](). |
| **User: "Rewrite Ch X"**| `ReopenOp` | Moves a completed book back to `PhaseWriting` and queues chapters [internal/arbiter/intervention.go:137-141](). |
| **Sub-agent Error** | `subagentMaxRetries` | Workers retry up to 7 times with exponential backoff [internal/agents/build.go:41-45](). |

**Sources:** [internal/arbiter/intervention.go:144-151](), [assets/prompts/arbiter-intervention.md:13-27](), [internal/agents/build.go:41-45]()

## StopGuard and Livelock Prevention

To prevent "premature end_turn"—where an LLM claims to have finished a task without actually calling the required tools—the system employs a **StopGuard** mechanism [internal/agents/guard/subagent_guards.go:50-62]().

### The Checkpoint Delta Strategy
The `StopGuard` ensures that a sub-agent cannot finish its turn unless a new checkpoint has been written to the `store.Store` since the turn started [internal/agents/guard/subagent_guards.go:62-93]().

1.  **Baseline Capture**: When a sub-agent is invoked, the guard captures the `LatestGlobal()` checkpoint sequence number as a baseline [internal/agents/guard/subagent_guards.go:51-54]().
2.  **Verification**: Upon `end_turn`, the guard scans all checkpoints after the baseline. If no required `Step` (e.g., `commit`, `save_foundation`, `save_review`) exists, the stop is blocked [internal/agents/guard/subagent_guards.go:88-93]().
3.  **Message Injection**: If blocked, the guard injects a "nag" message via `InjectMessage` (e.g., "You must call commit_chapter...") to force the LLM to continue [internal/agents/guard/subagent_guards.go:114]().
4.  **Escalation**: If blocked more than `subagentMaxConsecutiveBlocks` (3 times), the guard triggers an `Escalate` to terminate the run and return control to the Host [internal/agents/guard/subagent_guards.go:101-107]().

### Entity Association: StopGuard Flow
```mermaid
sequenceDiagram
    participant C as Coordinator
    participant S as Sub-Agent (Writer/Architect)
    participant G as StopGuard (internal/agents/guard)
    participant ST as Store (CheckpointStore)

    C->>S: Run(task)
    Note over G: newCheckpointDeltaGuard captures Baseline Seq
    S->>S: LLM Reasoning...
    S->>G: StopDecision Check
    G->>ST: Check LatestGlobal() > Baseline?
    alt No New Checkpoint
        G-->>S: InjectMessage ("禁止结束: 请调用工具落盘...")
        S->>ST: commit_chapter() / save_foundation()
        S->>G: StopDecision Check
        G->>ST: Check LatestGlobal() > Baseline?
        G-->>C: Allow: true
    else Checkpoint Found
        G-->>C: Allow: true
    end
```
**Sources:** [internal/agents/guard/subagent_guards.go:50-116](), [internal/agents/build.go:189-192]()

## Handling User Interventions

The `arbiter` package collects `InterventionFacts` from the store to provide the Coordinator with a consistent snapshot of the project state [internal/arbiter/intervention.go:18-38]().

*   **Fact Collection**: `CollectInterventionFacts` gathers the current `Phase`, `Flow`, `CompletedChapters`, and `PendingRewrites` [internal/arbiter/intervention.go:57-95]().
*   **Safety Checks**: The `ValidateAgainst` method ensures that decisions are mechanically sound (e.g., you cannot `reopen` a book that isn't in the `PhaseComplete` state) [internal/arbiter/intervention.go:175-185]().
*   **Advance Holds**: Users can set specific pause points (e.g., "stop after chapter 10") using `AdvanceHoldOp`, which the Coordinator manages to prevent the engine from running indefinitely [internal/arbiter/intervention.go:129-134]().

**Sources:**
- `internal/agents/build.go`: Construction of sub-agent runners and thinking levels.
- `internal/arbiter/intervention.go`: Intervention decision schema and fact collection.
- `internal/agents/guard/subagent_guards.go`: Implementation of `NewWriterStopGuard`, `NewArchitectStopGuard`, and `NewEditorStopGuard`.
- `internal/domain/runtime.go`: Definitions for `Phase`, `FlowState`, and `Progress`.

---

# Page: Architect Agent

# Architect Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/prompts/arbiter-plan-start.md
- assets/prompts/architect-long.md
- assets/prompts/architect-short.md
- internal/domain/story.go
- internal/host/imp/publish.go
- internal/llmcontract/contract.go
- internal/llmcontract/contract_test.go
- internal/store/outline.go
- internal/store/outline_test.go
- internal/store/progress.go
- internal/store/progress_test.go
- internal/store/store.go
- internal/tools/read_draft_test.go
- internal/tools/save_foundation.go
- internal/tools/save_foundation_test.go

</details>



The **Architect Agent** is the creative strategist of the `ainovel-cli` system. Unlike the Writer, who focuses on prose and scene execution, the Architect is responsible for high-level narrative structure, world-building consistency, and long-term plot pacing. It operates in two distinct modes—**Short-form** and **Long-form**—and manages the structural evolution of the novel through a strictly sequenced foundation protocol.

## Architect Modes and Scope

The system dispatches different system prompts to the Architect based on the complexity and scale of the user's requirements. The `arbiter-plan-start` role determines the appropriate architect mode at the start of a project.

| Mode | Trigger / Suitability | Core Structure | Persistence |
| :--- | :--- | :--- | :--- |
| **Short-form** (`architect_short`) | Single conflict, single goal, 8-25 chapters. | Flat `Outline` | `outline.json` |
| **Long-form** (`architect_long`) | Multi-volume, long-term upgrade paths, 80-200+ chapters. | `LayeredOutline` | `layered_outline.json` |

Sources: [assets/prompts/arbiter-plan-start.md:5-7](), [assets/prompts/architect-short.md:21-30](), [assets/prompts/architect-long.md:1-1](), [internal/tools/save_foundation.go:64-70]()

---

## Foundation Initialization Sequence

The Architect follows a mandatory five-step sequence to initialize a project. Each step must be persisted via the `save_foundation` tool before moving to the next. The `novel_context` tool is used to track the `remaining` artifacts required for initialization [assets/prompts/architect-long.md:14-15]().

### 1. Premise Generation
The Architect defines the "Story Engine," including the core conflict, protagonist goals, and differentiation hooks.
- **Data Format**: Markdown with specific headers (14 for long-form, 10 for short-form).
- **Tool**: `save_foundation(type="premise", ...)` [internal/tools/save_foundation.go:135-142]().
- **Logic**: The title and synopsis are handled separately via `save_book` to ensure metadata integrity [assets/prompts/architect-long.md:26-30]().

### 2. Characters
Generates a JSON array of character objects.
- **Schema**: Includes `name`, `role`, `description`, `arc` (string), and `traits` (string array) [domain.Character:43-52]().
- **Constraint**: The `arc` field must be a single string describing the evolution, not an object [assets/prompts/architect-long.md:61-61]().

### 3. World Rules
Defines the "physics" and "social constraints" of the setting.
- **Schema**: `category`, `rule`, `boundary` [domain.WorldRule:139-144]().
- **Logic**: These rules act as hard constraints for the Writer and Editor agents.

### 4. Outline (Flat vs. Layered)
- **Short-form**: Generates a flat `outline.json` with all chapters [assets/prompts/architect-short.md:84-104]().
- **Long-form**: Generates a **Layered Outline**. Initially, it only details **Volume 1** (first arc detailed, others skeleton) and **Volume 2** (all skeleton arcs) [assets/prompts/architect-long.md:81-84]().

### 5. Story Compass
Required for long-form projects, establishing the "North Star" for the narrative [assets/prompts/architect-long.md:99-119]().

Sources: [assets/prompts/architect-long.md:32-119](), [assets/prompts/architect-short.md:51-140](), [internal/tools/save_foundation.go:134-210](), [internal/domain/story.go:34-61]()

---

## The Compass Sub-system

The `StoryCompass` is a specialized artifact used in long-form mode to prevent "narrative drift" during multi-hundred chapter runs. It acts as a thematic anchor that the Architect updates at volume boundaries.

**Story Compass Architecture**
```mermaid
graph TD
    subgraph "Code Entity Space: domain.StoryCompass"
        ED["EndingDirection (Thematic Goal)"]
        OT["OpenThreads (Active Plot Lines)"]
        ES["EstimatedScale (e.g., '4-6 Volumes')"]
    end

    subgraph "Natural Language Space: Architect Decisions"
        A["Analyze User Initial Prompt"] -->|Set Anchor| ES
        B["Identify Unresolved Foreshadows"] -->|Track| OT
        C["Define Ultimate Theme"] -->|Guide| ED
    end

    ES -->|Checked by| CP["complete_book Protocol"]
    OT -->|Must be Empty for| CP
```
Sources: [internal/domain/story.go:77-84](), [assets/prompts/architect-long.md:99-119]()

---

## Skeleton Arc Just-in-Time (JIT) Expansion

To maintain context efficiency, `ainovel-cli` does not generate 200 chapters at once. Instead, it uses a JIT expansion strategy managed by the `save_foundation(type="expand_arc")` tool [internal/tools/save_foundation.go:27-27]().

1.  **Skeleton State**: An `ArcOutline` exists with only a `title`, `goal`, and `estimated_chapters`. `IsExpanded()` returns `false` [internal/domain/story.go:87-96]().
2.  **Trigger**: The system detects `NeedsExpansion=true` via `CheckArcBoundary` when the last chapter of a detailed arc is reached [internal/store/outline.go:238-238]().
3.  **Expansion**: The Architect is summoned to "Expand Arc." It generates the `OutlineEntry` array for that specific arc [assets/prompts/architect-long.md:165-177]().
4.  **Persistence**: `Store.ExpandArc` replaces the skeleton with detailed chapters and flattens them into the global `outline.json` [internal/store/outline_test.go:169-208]().

Sources: [internal/domain/story.go:86-104](), [internal/store/outline.go:150-252](), [internal/tools/save_foundation.go:39-43]()

---

## Completion and the `complete_book` Protocol

The `complete_book` tool is the terminal state of the Architect's lifecycle. It transitions the project `Phase` to `Complete`, after which no further chapters can be added [internal/tools/save_foundation.go:86-90]().

### Completion Check-list
Before calling `complete_book` or宣告 a volume as `final`, the Architect must verify the **Completion Signals** [assets/prompts/architect-long.md:146-157]():
1.  **Scale Anchor**: Current chapters vs. `Compass.EstimatedScale`.
2.  **Ending Direction**: Has the core thematic question been answered?
3.  **Long-term Threads**: All `open_threads` must be cleared in the compass.
4.  **Foreshadows**: `active_foreshadow_count` should be 0.

**Foundation Completion Protocol**
```mermaid
sequenceDiagram
    participant A as Architect Agent
    participant T as SaveFoundationTool
    participant S as ProgressStore
    
    A->>A: "Check complete_book Checklist"
    Note over A: "Verify open_threads are empty"
    A->>T: "save_foundation(type='complete_book', reason='...')"
    T->>T: "Validate reason exists"
    T->>S: "MarkComplete()"
    S->>S: "UpdatePhase(domain.PhaseComplete)"
    S-->>T: "Success"
    T-->>A: "Result: {saved: true, type: 'complete_book'}"
```

Sources: [assets/prompts/architect-long.md:146-162](), [internal/tools/save_foundation.go:101-104](), [internal/store/progress.go:208-224](), [internal/domain/story.go:66-75]()

---

# Page: Writer Agent

# Writer Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/README.md
- assets/prompts/editor.md
- assets/prompts/writer.md
- assets/testdata/writer-golden.md
- docs/user-rules-runtime.md
- internal/tools/commit_chapter.go
- internal/tools/commit_chapter_test.go
- internal/tools/draft_chapter.go
- internal/tools/plan_chapter.go
- internal/tools/save_volume_summary.go

</details>



The **Writer Agent** is the creative core responsible for generating chapter content. It operates under a strict execution protocol that ensures narrative continuity, stylistic consistency, and adherence to the "Chapter Contract" provided by the planning phase.

## 1. Execution Protocol

The Writer must follow a linear five-step sequence to complete a chapter. This protocol is enforced via the system prompt to prevent the LLM from skipping critical consistency checks or dumping text directly into the chat instead of using tools.

| Step | Tool / Action | Purpose |
| :--- | :--- | :--- |
| **1. Context** | `novel_context(chapter=N)` | Loads working memory, episodic memory, and reference packs. |
| **2. Read** | `read_chapter` | Reads the end of the previous chapter or existing drafts. |
| **3. Plan** | `plan_chapter` | Defines beats, conflicts, and the "Chapter Contract". |
| **4. Draft** | `draft_chapter` | Generates text and saves it to the draft store (supports `write` or `append`). |
| **5. Verify** | `check_consistency` | Compares the draft against world rules and character states. |
| **6. Commit** | `commit_chapter` | Finalizes the chapter, updates world state, and advances progress. |

### Protocol Flow Diagram
This diagram maps the natural language steps in the system prompt to the underlying Go tool entities.

"Writer Execution Pipeline"
```mermaid
graph TD
    subgraph "Natural Language Protocol (assets/prompts/writer.md)"
        P1["1. novel_context"]
        P2["2. read_chapter"]
        P3["3. plan_chapter"]
        P4["4. draft_chapter"]
        P5["5. check_consistency"]
        P6["6. commit_chapter"]
    end

    subgraph "Code Entity Space (internal/tools/)"
        T1["novel_context.go"]
        T2["read_chapter.go"]
        T3["plan_chapter.go"]
        T4["draft_chapter.go"]
        T5["check_consistency.go"]
        T6["commit_chapter.go"]
    end

    P1 -.-> T1
    P2 -.-> T2
    P3 -.-> T3
    P4 -.-> T4
    P5 -.-> T5
    P6 -.-> T6

    T3 -- "SaveChapterPlan" --> DS["store.Drafts"]
    T4 -- "SaveDraft/AppendDraft" --> DS
    T6 -- "Accept" --> CR["store.ChapterRecords"]
    T6 -- "MarkChapterComplete" --> PS["store.Progress"]
```
Sources: `[assets/prompts/writer.md:3-12]()`, `[internal/tools/plan_chapter.go:79-84]()`, `[internal/tools/draft_chapter.go:95-134]()`, `[internal/tools/commit_chapter.go:23-27]()`

## 2. Breakpoint Resume Logic

The Writer is designed to be idempotent and resilient to interruptions. Before starting a new chapter, it evaluates the persistence state via `novel_context`.

*   **Existing Plan**: If `working_memory.chapter_plan` exists, the Writer skips `plan_chapter` and proceeds to drafting `[assets/prompts/writer.md:7-7]()`.
*   **Existing Draft**: If a draft exists, the Writer calls `read_chapter(source="draft")` to recover state. It then decides whether to continue (`append`), overwrite (`write`), or move to verification `[assets/prompts/writer.md:8-8]()`.
*   **Pending Commit Recovery**: The `commit_chapter` tool implements a Saga-like recovery. If a crash occurs during a commit, it reloads the `PendingCommit` from `Signals.LoadPendingCommit()` and replays the frozen payload rather than using new LLM arguments `[internal/tools/commit_chapter.go:86-113]()`.

Sources: `[assets/prompts/writer.md:5-9]()`, `[internal/tools/commit_chapter.go:86-113]()`, `[internal/tools/draft_chapter.go:71-90]()`

## 3. The Chapter Contract

The "Chapter Contract" is a structured set of requirements defined during `plan_chapter` and stored in the draft store. It acts as the "Definition of Done" for the Writer.

*   **Required Beats**: Specific plot points that must be reached `[internal/tools/plan_chapter.go:109]()`.
*   **Forbidden Moves**: Narrative paths that are explicitly banned to maintain consistency `[internal/tools/plan_chapter.go:110]()`.
*   **Continuity Checks**: Specific details (e.g., status of an injury) to verify against previous chapters `[internal/tools/plan_chapter.go:111]()`.
*   **Style Stats & Anti-Repetition**: The Writer is provided with `episodic_memory.style_stats`, a statistical summary of sentence patterns, top phrases, and repeated sentences to prevent "AI-isms" `[assets/prompts/writer.md:53-53]()`.

Sources: `[assets/prompts/writer.md:32-40]()`, `[internal/tools/plan_chapter.go:129-137]()`, `[assets/prompts/writer.md:53-55]()`

## 4. Minor Character Continuity (recent_cast)

While major characters are defined in `characters.json`, the Writer uses a `recent_cast` ledger for minor character continuity.

1.  **Read**: `episodic_memory.recent_cast` provides a list of recently active minor characters, including their `last_seen` chapter and `brief_role` `[assets/prompts/writer.md:61-61]()`.
2.  **Recall**: If the Writer uses a character from this list, it is instructed to `read_chapter` from the `last_seen` index to recover their specific voice and appearance `[assets/prompts/writer.md:61-61]()`.
3.  **Register**: New minor characters are introduced via the `cast_intros` field in `commit_chapter`, which updates the project's cast ledger `[assets/prompts/writer.md:62-62]()`.

Sources: `[assets/prompts/writer.md:57-63]()`, `[internal/tools/commit_chapter.go:61-64]()`

## 5. Commit Pipeline

The `commit_chapter` tool is a high-integrity operation that bridges the draft state to the permanent world state. It performs mechanical validation and atomic persistence.

### Commit Data Flow
"Chapter Commitment & State Synchronization"
```mermaid
graph LR
    W["Writer Agent"] -- "Execute(commitArgs)" --> CCT["CommitChapterTool"]
    
    subgraph "internal/tools/commit_chapter.go"
        CCT -- "LoadDraft" --> DS["store.Drafts"]
        CCT -- "Accept" --> CR["store.ChapterRecords"]
        CCT -- "UpdateWorldState" --> WS["store.World"]
        CCT -- "MarkChapterComplete" --> PS["store.Progress"]
    end

    WS -- "Save" --> FS["Foreshadows"]
    WS -- "Save" --> REL["Relationships"]
    WS -- "Save" --> STA["StateChanges"]
```
Sources: `[internal/tools/commit_chapter.go:181-220]()`, `[internal/tools/commit_chapter.go:348-370]()`

### Key Implementation Details
*   **Mechanical Checks**: The tool validates the draft against `user_rules.structured` (e.g., `forbidden_chars`, `forbidden_phrases`, and `fatigue_words`) `[internal/tools/commit_chapter.go:48-51]()`.
*   **Rewrite Handling**: If a chapter is in the `PendingRewrites` queue, `commit_chapter` executes an `executeRewriteCommit` flow, which preserves the original chapter's identity while updating its content and facts `[internal/tools/commit_chapter.go:145-150]()`.
*   **Livelock Prevention**: The tool rejects commits for the wrong chapter number or if the chapter is already completed without a pending rewrite signal `[internal/tools/commit_chapter.go:175-176]()`.

Sources: `[internal/tools/commit_chapter.go:145-176]()`, `[internal/tools/commit_chapter.go:415-440]()`, `[docs/user-rules-runtime.md:60-69]()`

---

# Page: Editor Agent

# Editor Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/prompts/editor.md
- assets/prompts/writer.md
- internal/store/session.go
- internal/store/session_test.go
- internal/tools/save_arc_summary.go
- internal/tools/save_arc_summary_test.go
- internal/tools/save_review.go
- internal/tools/save_review_test.go

</details>



The **Editor Agent** is the final quality gate in the `ainovel-cli` pipeline. Unlike the Writer, who focuses on immediate drafting, the Editor operates as a global reviewer responsible for structural integrity, aesthetic consistency, and narrative logic across chapters, arcs, and volumes. It enforces a strict seven-dimension review framework and acts as the primary defense against "AI-tone" (machine-like writing patterns).

## 1. Core Review Framework

The Editor evaluates content across seven distinct dimensions, providing a score (0-100) for each. These scores are processed by the `SaveReviewTool` to determine the final `verdict` (accept, polish, or rewrite).

### The Seven Dimensions
| Dimension | Focus Area | Code Entity / Source |
|:---|:---|:---|
| **Consistency** | World rules, timeline, character attributes, and state changes. | [assets/prompts/editor.md:41-46]() |
| **Character** | Behavioral alignment with personality settings and dialogue style. | [assets/prompts/editor.md:48-51]() |
| **Pacing** | Plot advancement, balance of strands, and chapter length. | [assets/prompts/editor.md:53-59]() |
| **Continuity** | Logical causality and natural scene transitions. | [assets/prompts/editor.md:60-63]() |
| **Foreshadow** | Health of the foreshadowing ledger; tracking plants and payoffs. | [assets/prompts/editor.md:65-68]() |
| **Hook** | Effectiveness of chapter-end hooks and variety of hook types. | [assets/prompts/editor.md:70-73]() |
| **Aesthetic** | Literary quality, narrative perspective, and anti-AI-tone enforcement. | [assets/prompts/editor.md:75-85]() |

### Sources:
- [assets/prompts/editor.md:39-85]()
- [internal/tools/save_review.go:41-67]()

## 2. Verdict System and Escalation Logic

The Editor issues a preliminary `verdict`, but the system performs deterministic validation and potential "escalation" through the `SaveReviewTool`.

### Verdict Determination
- **rewrite**: Presence of `critical` level issues (e.g., logic hard flaws, setting contradictions) [assets/prompts/editor.md:136]().
- **polish**: No `critical` issues, but presence of `error` level quality problems [assets/prompts/editor.md:137]().
- **accept**: Only `warning` or no issues; the most common result [assets/prompts/editor.md:138]().

### Tool Validation Logic
The `SaveReviewTool` performs several checks before persisting the result:
- **Chapter Completion**: The target chapter must already be marked as completed in the `ProgressStore` [internal/tools/save_review.go:92-94]().
- **Issue Scoping**: For chapter-level reviews, all issues must reference the specific chapter being reviewed [internal/tools/save_review_test.go:185-187]().
- **Atomic State Update**: The tool calls `Progress.ApplyReviewOutcome` to atomically update the `FlowState` and `PendingRewrites` queue before saving the review artifact [internal/tools/save_review.go:134-140]().

### Data Flow: Review to State Update
The following diagram illustrates how the Editor's review results propagate through the system entities.

**Diagram: Editor Review State Propagation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        E["Editor Agent"] -- "save_review(args)" --> T["SaveReviewTool"]
    end

    subgraph "Code Entity Space"
        T -- "1. Unmarshal & Normalize" --> N["normalizeReviewEntry"]
        N -- "2. Atomic Update" --> A["Progress.ApplyReviewOutcome"]
        A -- "Update Flow" --> FS["domain.FlowState"]
        A -- "Queue Chapters" --> PR["PendingRewrites"]
        T -- "3. Persist Artifact" --> W["WorldStore.SaveReview"]
        T -- "4. Audit Trail" --> C["Checkpoints.AppendArtifact"]
    end

    E -.->|Refers to| AE["assets/prompts/editor.md"]
    T -.->|Implemented in| SRT["internal/tools/save_review.go"]
    A -.->|Modifies| P["internal/domain/progress.go"]
```

### Sources:
- [internal/tools/save_review.go:69-143]()
- [assets/prompts/editor.md:124-142]()
- [internal/tools/save_review_test.go:144-202]()

## 3. Anti-AI-Tone Enforcement

The Editor is the primary enforcer of the "Anti-AI-Tone" policy. While the `Writer` is instructed to avoid these patterns [assets/prompts/writer.md:41](), the Editor must identify violations using the `anti_ai_tone` reference pack.

### Detection Criteria
- **Abstract vs Concrete**: Flagging abstract summaries ("贴标签") in favor of concrete sensory details (五感) [assets/prompts/editor.md:78]().
- **Structural Patterns**: Detecting "Triple Parallelism" (排比三连) or excessive four-character idioms [assets/prompts/editor.md:78]().
- **Statistical Analysis**: Using `episodic_memory.style_stats` to identify global pathologies, such as a high ratio of short-sentence endings or repetitive opening time-words [assets/prompts/editor.md:84]().
- **Dialogue Distinction**: Ensuring characters remain distinguishable even if speaker tags are removed [assets/prompts/editor.md:78]().

### Sources:
- [assets/prompts/editor.md:75-85]()
- [assets/prompts/writer.md:41-50]()

## 4. Multi-Level Summarization

For long-form projects, the Editor performs "Arc-level" and "Volume-level" distillation to maintain narrative consistency and style drift.

### Arc Summary & Style Distillation
When an arc concludes, the Editor calls `save_arc_summary`. This tool persists:
- **Character Snapshots**: Records `status`, `motivation`, and `power` changes for all active characters [internal/tools/save_arc_summary.go:39-45]().
- **Style Rules**: Distills `prose` (narrative style) and `dialogue` (character-specific voice) rules based on the arc's content [internal/tools/save_arc_summary.go:50-54]().
- **Aesthetic Taboos**: Records specific writing patterns to avoid in future arcs [internal/tools/save_arc_summary.go:53]().

### Diagram: Multi-Level Context Distillation
```mermaid
graph LR
    subgraph "Input Space"
        RC["read_chapter"] --> E["Editor Agent"]
        NC["novel_context"] --> E
    end

    subgraph "Tools Space"
        E -- "Finalize Arc" --> SAS["save_arc_summary"]
        E -- "Finalize Volume" --> SVS["save_volume_summary"]
    end

    subgraph "Persistence Space"
        SAS -- "Save Rules" --> WS["WorldStore.SaveStyleRules"]
        SAS -- "Save Snapshots" --> CS["CharactersStore.SaveSnapshots"]
        SAS -- "Save Summary" --> SS["SummariesStore.SaveArcSummary"]
        SVS -- "Save Summary" --> SS
    end

    SAS -.->|Defined in| AS_FILE["internal/tools/save_arc_summary.go"]
    WS -.->|Stored in| WS_PATH["meta/style_rules.json"]
    CS -.->|Stored in| CS_PATH["meta/snapshots/"]
```

### Sources:
- [internal/tools/save_arc_summary.go:38-64]()
- [internal/tools/save_arc_summary.go:95-128]()
- [assets/prompts/editor.md:152-161]()

## 5. Implementation Details

### Tool: `SaveReviewTool`
- **Path**: `internal/tools/save_review.go`
- **Responsibility**: Persists the `ReviewEntry` and updates the project's `FlowState`.
- **Constraint**: It is a write-tool; concurrency is disabled (`ConcurrencySafe = false`) to prevent race conditions during `Progress` updates [internal/tools/save_review.go:38]().

### Tool: `SaveArcSummaryTool`
- **Path**: `internal/tools/save_arc_summary.go`
- **Idempotency**: Implements `arcSummaryReplay` to allow retries of failed checkpoint writes without overwriting existing semantic artifacts if the content is identical [internal/tools/save_arc_summary.go:152-181]().
- **Validation**: Enforces strict object structures for `style_rules.dialogue`, rejecting simple string arrays [internal/tools/save_arc_summary.go:76-80]().

### Session Logging
All Editor interactions are recorded in `meta/sessions/agents/editor-ch[N].jsonl`. The `SessionStore` automatically compacts large inputs like `novel_context` results to save disk space while preserving metadata for cost tracking [internal/store/session.go:225-242]().

### Sources:
- [internal/tools/save_review.go:19-40]()
- [internal/tools/save_arc_summary.go:19-37]()
- [internal/store/session.go:17-33]()
- [internal/store/session.go:225-242]()

---

# Page: Tools Layer

# Tools Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/domain/story.go
- internal/host/imp/publish.go
- internal/store/outline_test.go
- internal/store/progress.go
- internal/store/progress_test.go
- internal/tools/commit_chapter.go
- internal/tools/commit_chapter_test.go
- internal/tools/novel_context.go
- internal/tools/novel_context_builders.go
- internal/tools/novel_context_test.go
- internal/tools/read_draft_test.go
- internal/tools/save_foundation.go
- internal/tools/save_foundation_test.go

</details>



The Tools Layer serves as the **exclusive interface** between the LLM agents and the persistent state of the novel. It implements a "Tool-as-a-Service" architecture where every interaction with the file system or project metadata is encapsulated in a tool call. This layer ensures that agents cannot directly manipulate the `Store`, enforcing strict data integrity and idempotency.

## Core Philosophy: The Atomic Three-Step

Every "write-type" tool in the system follows a mandatory atomic sequence to ensure that the project can always be recovered to a consistent state, even after a crash or network failure. Tools like `CommitChapterTool` implement a Saga-like pattern (Payload → Artifact → Progress → Checkpoint) to prevent partial writes [internal/tools/commit_chapter.go:67-67]().

1.  **Artifact Write**: The primary output (e.g., a chapter record or foundation file) is persisted to the `Store`.
2.  **Progress Advance**: The global `Progress` object is updated to reflect the new state (e.g., `AdvancePhase` or `MarkChapterComplete`) [internal/store/progress.go:89-107]().
3.  **Checkpoint Append**: A step-level record is appended to the audit trail, ensuring that the `Host` can verify completion upon resume.

### Tool Interface Contract

Tools are designed to be "fact-only". They return structured JSON data representing the result of an operation but never return natural language instructions. For example, `CommitChapterTool` returns a `commitOutput` which includes domain results and any `RuleViolations` [internal/tools/commit_chapter.go:48-51]().

#### Data Flow: Agent to Tool
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent (Coordinator/Writer/...)"] -- "tool_call (JSON)" --> B["Tool Interface"]
    end

    subgraph "Code Entity Space"
        B -- "Execute()" --> C["internal/tools"]
        C -- "Lock()" --> D["internal/store/IO.mu"]
        D -- "Write" --> E["Artifacts (.md/.json)"]
        D -- "Update" --> F["internal/store/ProgressStore"]
        D -- "Append" --> G["internal/store/CheckpointStore"]
    end
    
    E -.-> H["Success Fact (json.RawMessage)"]
    F -.-> H
    G -.-> H
    H -- "Return JSON" --> A
```
**Sources:** [internal/tools/commit_chapter.go:78-82](), [internal/store/progress.go:152-154](), [internal/store/progress.go:36-40]()

---

## 4.1 Foundation and Planning Tools

These tools are primarily utilized by the **Architect Agent** to establish the "Bible" of the novel and manage long-term structural expansion.

*   **`save_foundation`**: The unique persistence entry point for the novel's core. It handles `premise`, `layered_outline`, `characters`, `world_rules`, and `update_compass` [internal/tools/save_foundation.go:25-28](). It enforces phase-based protection, such as preventing full outline overwrites once the writing phase has begun [internal/tools/save_foundation.go:80-91]().
*   **`novel_context`**: The context assembly engine. It builds a `chapterContextEnvelope` for writers or an `architectContextEnvelope` for planners [internal/tools/novel_context_builders.go:25-36](). It includes a priority-based budget system to trim payloads (default 60KB-100KB) to fit LLM context windows [internal/tools/novel_context.go:160-164]().

For details, see [Foundation and Planning Tools](#4.1).

---

## 4.2 Chapter Writing Tools

The **Writer Agent** follows a strict tool-calling protocol to produce content. This ensures that every chapter is grounded in the established plan and checked for consistency before being finalized.

*   **`plan_chapter`**: Persists the goal, contract, and beats of a chapter.
*   **`draft_chapter`**: Writes the actual prose.
*   **`commit_chapter`**: A complex atomic pipeline that moves a draft to a final chapter record, updates the `StyleStatsIndex`, applies `ChapterFacts` (timeline, relationships, foreshadowing), and advances the `ProgressStore` [internal/tools/commit_chapter.go:23-27](). It handles crash recovery via `PendingCommit` signals [internal/tools/commit_chapter.go:86-99]().

For details, see [Chapter Writing Tools](#4.2).

---

## 4.3 Review and Summary Tools

Used by the **Editor Agent**, these tools facilitate the quality control loop and information compression necessary for long-form storytelling.

*   **`save_review`**: Records structured feedback across seven dimensions. It uses a verdict system to determine if a chapter is accepted or requires a rewrite.
*   **`save_arc_summary`**: Distills the events of a narrative arc into character snapshots and style rules to keep the context window lean for future chapters [internal/tools/novel_context_builders.go:38-58]().
*   **`ask_user`**: A specialized tool that bridges the automated agent loop to the TUI, allowing for human intervention when the agent reaches a decision boundary.

For details, see [Review and Summary Tools](#4.3).

---

## Tool Catalog Summary

The following table maps tools to their respective file-system artifacts and internal `Step` identifiers.

| Tool Name | Artifact Path | Primary Agent | Key Logic |
| :--- | :--- | :--- | :--- |
| `save_foundation` | `premise.md`, `characters.json` | Architect | Phase Transition [internal/tools/save_foundation.go:139-153]() |
| `novel_context` | N/A (Read-only) | All | Budget-aware Trimming [internal/tools/novel_context.go:168-175]() |
| `commit_chapter` | `chapters/XX.md` | Writer | Saga/PendingCommit [internal/tools/commit_chapter.go:166-172]() |
| `expand_arc` | `layered_outline.json` | Architect | Skeleton Calibration [internal/store/outline_test.go:169-185]() |

### Execution Logic: Concurrency and Safety
The system explicitly distinguishes between read-only and write-capable tools. Read-only tools like `novel_context` are marked `ConcurrencySafe` [internal/tools/novel_context.go:99-99](), while write tools like `commit_chapter` are not, ensuring they are never executed in parallel to prevent state corruption [internal/tools/commit_chapter.go:69-69]().

**Sources:** [internal/tools/novel_context.go:89-105](), [internal/tools/commit_chapter.go:60-76](), [internal/tools/save_foundation.go:25-46]()

---

# Page: Foundation and Planning Tools

# Foundation and Planning Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/prompts/architect-long.md
- assets/prompts/architect-short.md
- internal/domain/story.go
- internal/host/imp/publish.go
- internal/store/outline.go
- internal/store/outline_test.go
- internal/store/progress.go
- internal/store/progress_test.go
- internal/store/store.go
- internal/tools/novel_context.go
- internal/tools/novel_context_builders.go
- internal/tools/novel_context_test.go
- internal/tools/read_draft_test.go
- internal/tools/save_foundation.go
- internal/tools/save_foundation_test.go

</details>



The Foundation and Planning tools provide the structural backbone of the novel generation process. They are primarily utilized by the **Architect** agent to establish the narrative's "Ground Truth"—including the premise, character profiles, world-building rules, and the multi-tiered outline. These tools ensure that creative decisions are persisted into the `Store` and later assembled into a coherent context for the **Writer** and **Editor** agents.

## save_foundation

The `SaveFoundationTool` is the exclusive entry point for persisting structural project data. It acts as a gatekeeper that ensures structural changes are valid according to the project's current phase and planning tier [internal/tools/save_foundation.go:17-27]().

### Supported Types and Operations
The tool uses a `type` parameter to route data to the appropriate sub-system [internal/tools/save_foundation.go:37-45]():

| Type | Data Format | Persistence Target | Description |
| :--- | :--- | :--- | :--- |
| `premise` | Markdown | `premise.md` | Saves the core concept and sets the novel name [internal/tools/save_foundation.go:135-141](). |
| `characters` | JSON Array | `characters.json` | Persists the global character roster [internal/tools/save_foundation.go:167-175](). |
| `world_rules` | JSON Array | `world_rules.json` | Persists the magic/tech/social rules [internal/tools/save_foundation.go:177-185](). |
| `outline` | JSON Array | `outline.json` | Flat chapter list for short/mid-scale projects [internal/tools/save_foundation.go:143-166](). |
| `layered_outline` | JSON Array | `layered_outline.json` | Hierarchical Volume/Arc/Chapter structure [internal/tools/save_foundation.go:187-200](). |
| `expand_arc` | JSON Object | `layered_outline.json` | In-place expansion of a "skeleton" arc into chapters [internal/tools/save_foundation.go:217-235](). |
| `append_volume` | JSON Object | `layered_outline.json` | Appends a new Volume; can mark as `final` for收官 [internal/tools/save_foundation.go:237-257](). |
| `update_compass` | JSON Object | `meta/compass.json` | Updates the `StoryCompass` for long-term direction [internal/tools/save_foundation.go:259-267](). |
| `complete_book` | Empty `{}` | `progress.json` | Transitions project to `PhaseComplete` [internal/tools/save_foundation.go:269-282](). |

### Decision Audit and Constraints
For high-impact structural changes like `append_volume` or `complete_book`, the tool requires a `reason` parameter [internal/tools/save_foundation.go:98-104](). This reason is recorded in the `Decisions` store to provide an audit trail for why a story was extended or concluded. Additionally, the tool prevents full outline overwrites if the project is already in the `PhaseWriting` or `PhaseComplete` stages to protect data integrity [internal/tools/save_foundation.go:80-91]().

**Foundation Data Flow**
"Code Entity Space" mapping to "Natural Language Space":

```mermaid
graph TD
    subgraph "Architect Agent (LLM)"
        A["Decision: expand_arc"]
    end

    subgraph "Tools Layer (internal/tools/)"
        B["SaveFoundationTool.Execute()"]
        C["normalizeFoundationContent()"]
    end

    subgraph "Store Layer (internal/store/)"
        D["OutlineStore.SaveLayeredOutline()"]
        E["ProgressStore.UpdateVolumeArc()"]
        F["RunMetaStore.SetPlanningTier()"]
    end

    subgraph "Persistence (Filesystem)"
        G["layered_outline.json"]
        H["meta/progress.json"]
        I["meta/run_meta.json"]
    end

    A -->|JSON Args| B
    B --> C
    C --> D
    C --> E
    B --> F
    D --> G
    E --> H
    F --> I
```
Sources: [internal/tools/save_foundation.go:48-72](), [internal/store/outline.go:80-84](), [internal/store/progress.go:36-40]()

---

## novel_context Context Assembly Engine

The `ContextTool` (`novel_context`) is the primary mechanism for state retrieval. It is designed to be "read-only" and "concurrency-safe" [internal/tools/novel_context.go:97-99](). It assembles different "envelopes" of data based on whether it is being called by the **Coordinator/Architect** (planning mode) or the **Writer/Editor** (writing mode) [internal/tools/novel_context.go:118-138]().

### Context Envelopes
The system uses specialized structs to organize data into canonical paths that the LLM prompts expect:

1.  **`architectContextEnvelope`**: Contains `planning_memory`, `foundation_memory`, and `reference_pack` [internal/tools/novel_context_builders.go:32-36]().
2.  **`chapterContextEnvelope`**: Contains `working_memory` (current chapter focus), `episodic_memory` (previous chapter facts), and `reference_pack` [internal/tools/novel_context_builders.go:25-30]().

### The Assembly Pipeline
When `Execute` is called, the tool performs the following steps:
1.  **Base Context**: Loads `book`, `premise`, and `world_rules` [internal/tools/novel_context_builders.go:195-225]().
2.  **Progress Status**: If no chapter is requested, it provides a summary of the current `Phase`, `Flow`, and completed chapter counts [internal/tools/novel_context_builders.go:106-147]().
3.  **User Rules**: Injects project-specific rules and style snapshots into `working_memory.user_rules` [internal/tools/novel_context_builders.go:159-175]().
4.  **Style Stats**: For writers, it injects `style_stats` to prevent repetitive phrasing across chapters [internal/tools/novel_context_test.go:53-58]().
5.  **Budget Trimming**: To prevent context window overflow, the result is trimmed to a specific budget (100KB for Writers, 60KB for Architects) [internal/tools/novel_context.go:160-164]().

**Context Assembly Mapping**
This diagram bridges the `ContextTool` logic to the resulting JSON structure seen by agents:

```mermaid
graph LR
    subgraph "Internal Logic (internal/tools/)"
        T["ContextTool.Execute"]
        B["buildBaseContext"]
        P["buildProgressStatus"]
        U["buildUserRules"]
        S["buildSimulationProfile"]
    end

    subgraph "Context Envelope (JSON Structure)"
        subgraph "working_memory / planning_memory"
            R1["user_rules"]
            R2["simulation_profile"]
        end
        subgraph "foundation_memory"
            F1["premise"]
            F2["world_rules"]
            F3["foundation_status"]
        end
        subgraph "progress_status"
            ST1["phase"]
            ST2["completed_chapters"]
        end
    end

    T --> B
    T --> P
    T --> U
    T --> S
    
    B --> F1
    B --> F2
    P --> ST1
    P --> ST2
    U --> R1
    S --> R2
```
Sources: [internal/tools/novel_context.go:107-150](), [internal/tools/novel_context_builders.go:98-103]()

---

## Story Compass and Planning Memory

For long-form novels, the system uses a `StoryCompass` to manage the "Ending Direction" without requiring a fully detailed chapter list for the entire book. This allows the story to evolve dynamically while maintaining a thematic anchor.

### StoryCompass Structure
The compass is persisted via `OutlineStore` and contains:
- `EndingDirection`: A thematic description of the finale (e.g., "The protagonist chooses between power and conscience") [internal/domain/story.go:80]().
- `OpenThreads`: A list of narrative threads (sub-plots, relationship lines) that must be resolved [internal/domain/story.go:81]().
- `EstimatedScale`: A fuzzy estimate of the total volumes (e.g., "预计 4-6 卷") [internal/domain/story.go:82]().

### Planning Memory Envelope
When the Architect is active, the `novel_context` tool populates the `planning_memory` section. This includes the `planningVolumeOutline`, which is a read-only projection that keeps the context window lean by only showing detailed chapters for the current/upcoming arcs while keeping completed arcs as high-level summaries [internal/tools/novel_context_builders.go:38-58]().

### Key Data Entities

| Entity | Code Reference | Purpose |
| :--- | :--- | :--- |
| `OutlineEntry` | `domain.OutlineEntry` | Represents a single chapter's title, core event, and scenes [internal/domain/story.go:35-41](). |
| `VolumeOutline` | `domain.VolumeOutline` | A container for Arcs in layered mode; holds the `final` flag [internal/domain/story.go:55-61](). |
| `ArcOutline` | `domain.ArcOutline` | A sequence of chapters or a skeleton with `EstimatedChapters` [internal/domain/story.go:87-93](). |
| `Character` | `domain.Character` | Detailed profile including `Role`, `Arc`, and `Traits` [internal/domain/story.go:44-52](). |
| `WorldRule` | `domain.WorldRule` | A mechanical constraint with a `Category` and `Boundary` [internal/domain/story.go:140-144](). |

Sources: [internal/domain/story.go:1-144](), [internal/store/outline.go:19-22](), [internal/tools/novel_context_builders.go:40-58]()

---

# Page: Chapter Writing Tools

# Chapter Writing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/diag/rules_flow.go
- internal/domain/review.go
- internal/domain/review_test.go
- internal/store/chapter_records.go
- internal/tools/check_consistency.go
- internal/tools/commit_chapter.go
- internal/tools/commit_chapter_test.go
- internal/tools/commit_validation.go
- internal/tools/draft_chapter.go
- internal/tools/edit_chapter.go
- internal/tools/edit_chapter_test.go
- internal/tools/plan_chapter.go
- internal/tools/read_chapter.go
- internal/tools/save_volume_summary.go

</details>



The Chapter Writing Tools subsystem provides the atomic operations required for the **Writer Agent** to execute its strict protocol: planning, drafting, consistency checking, and committing. These tools bridge the "Natural Language Space" of creative writing with the "Code Entity Space" of persistent storage, ensuring that every narrative advancement is backed by structural integrity, world-state synchronization, and a robust recovery mechanism.

## Writing Lifecycle Overview

The chapter writing process is managed as a stateful pipeline. Tools are designed to be non-concurrent to prevent race conditions during the read-modify-write cycles of the novel's artifacts.

### Writing Pipeline Flow
The following diagram illustrates how tools transition the project state from a plan to a committed final chapter.

**Diagram: Chapter Writing Tool Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Chapter Idea"] --> B["Prose Draft"]
        B --> C["Polished Chapter"]
    end

    subgraph "Code Entity Space"
        direction TB
        T1["plan_chapter"] -- "Saves drafts/NN.plan.json" --> S1[("DraftsStore")]
        T2["draft_chapter"] -- "Saves drafts/NN.draft.md" --> S1
        T3["edit_chapter"] -- "Updates drafts/NN.draft.md" --> S1
        T4["check_consistency"] -- "Reads WorldStore/CharactersStore" --> R1["Validation Context"]
        T5["commit_chapter"] -- "Moves Draft to chapters/NN.md" --> S2[("FinalStore")]
        
        S1 -.-> T2
        S1 -.-> T3
        T2 --> T4
        T3 --> T4
        T4 --> T5
    end

    A -.-> T1
    B -.-> T2
    B -.-> T3
    C -.-> T5
```
**Sources:** [internal/tools/plan_chapter.go:23-27](), [internal/tools/draft_chapter.go:26-30](), [internal/tools/commit_chapter.go:60-64]()

---

## Core Writing Tools

### 1. Planning and Drafting
*   **`plan_chapter`**: Saves the writing goal, core conflict, and "Chapter Contract" (required beats and forbidden moves). It transitions the chapter status to `InProgress` via `ProgressStore.StartChapter` [internal/tools/plan_chapter.go:82-84]().
*   **`draft_chapter`**: Supports `write` (overwrite) and `append` (continuation) modes. It calculates the word count using `utf8.RuneCountInString` and persists the prose to the `drafts/` directory [internal/tools/draft_chapter.go:95-134]().
*   **`read_chapter`**: A read-only tool that allows agents to retrieve existing drafts or final chapters. It also features a `character` filter to extract dialogue samples for style imitation by scanning previous chapters [internal/tools/read_chapter.go:59-95]().

### 2. Consistency and Editing
*   **`check_consistency`**: Aggregates world rules, active foreshadowing, character aliases, and recent summaries into a single context object for the LLM to review against the current draft [internal/tools/check_consistency.go:53-88]().
*   **`edit_chapter`**: Provides a high-precision "find-and-replace" mechanism for polishing. It uses a **Seed Lifecycle**: if a draft does not exist but a final chapter does (common in rewriting), it "seeds" the draft by copying the final chapter to the `drafts/` folder [internal/tools/edit_chapter.go:150-173](). It is guarded by a `PendingRewrites` check to ensure only chapters queued for rework can be edited [internal/tools/edit_chapter.go:102-108]().

**Sources:** [internal/tools/plan_chapter.go:33-50](), [internal/tools/draft_chapter.go:36-45](), [internal/tools/read_chapter.go:31-40](), [internal/tools/edit_chapter.go:61-68](), [internal/tools/check_consistency.go:34-38]()

---

## The Commit Pipeline (`commit_chapter`)

The `commit_chapter` tool is the most complex operation in the writing subsystem. It executes an atomic multi-step pipeline (implemented as a Saga) to synchronize the narrative with the structural state of the novel.

### Atomic Pipeline and Recovery
The tool uses a `PendingCommit` mechanism to handle crashes. Before applying changes, it freezes the intent and the draft snapshot. If interrupted, the system replays the frozen payload rather than using new arguments from the LLM [internal/tools/commit_chapter.go:55-58](), [internal/tools/commit_chapter.go:102-113]().

### Execution Sequence
1.  **Validation**: Validates chapter numbers and ensures that foreshadowing updates (advance/resolve) reference IDs that were planted in current or previous chapters [internal/tools/commit_validation.go:12-50]().
2.  **World State Updates**: Processes structured facts including `timeline_events`, `foreshadow_updates`, `relationship_changes`, and `character_state_changes` [internal/domain/review.go:4-62]().
3.  **Foreshadow Restoration**: When rewriting a chapter, the tool automatically restores "own plants"—foreshadowing seeds originally planted in that chapter—to ensure narrative continuity in the global ledger [internal/domain/review.go:30-53]().
4.  **Cast Ledger**: Updates the `CastLedger` to track minor characters, recording their first appearance and roles to maintain consistency without cluttering the main `characters.json` [internal/tools/commit_chapter.go:62-63]().
5.  **Persistence**: Saves the final chapter record, moves the draft to `chapters/`, updates the `ProgressStore` (marking the chapter complete), and clears the `PendingCommit` signal [internal/tools/commit_chapter.go:23-27]().

### Livelock Prevention
To prevent "stuck" states, `commit_chapter` enforces flow constraints. For example, a rewrite commit requires the chapter to already exist in the `PendingRewrites` queue [internal/tools/commit_chapter.go:145-150](). It also handles `ChapterGaps` detection via diagnostics to ensure no chapters are skipped [internal/diag/rules_flow.go:118-145]().

**Diagram: Commit Tool Data Flow**
```mermaid
graph LR
    subgraph "Input Arguments"
        Args["commit_chapter(args)"]
    end

    subgraph "CommitChapterTool.Execute"
        V["validateCommitArgs"] --> PC["SavePendingCommit"]
        PC --> WS["Update WorldStore"]
        WS --> CR["ChapterRecordStore.Accept"]
        CR --> PR["ProgressStore.MarkChapterComplete"]
        PR --> CL["ClearPendingCommit"]
    end

    subgraph "Persistence Layer"
        S1[("WorldStore")]
        S2[("ChapterRecords")]
        S3[("ProgressStore")]
        S4[("SignalsStore")]
    end

    WS --> S1
    CR --> S2
    PR --> S3
    CL --> S4
```
**Sources:** [internal/tools/commit_chapter.go:78-180](), [internal/tools/commit_validation.go:12-50](), [internal/store/chapter_records.go:57-70]()

---

## Writing State Management

The writing tools interact heavily with the `ProgressStore` to maintain the integrity of the novel's lifecycle.

| State/Field | Purpose | Code Entity |
| :--- | :--- | :--- |
| `PendingRewrites` | Queue of chapters requiring rework by the Editor | `domain.Progress.PendingRewrites` |
| `ChapterRecord` | Versioned snapshot of a chapter's text and facts | `domain.ChapterRecord` |
| `ForeshadowUpdate` | Atomic change to a narrative seed | `domain.ForeshadowUpdate` |
| `ChapterContract` | Planning constraints (beats, forbidden moves) | `domain.ChapterPlan.Contract` |

**Sources:** [internal/domain/progress.go:1-50](), [internal/store/chapter_records.go:83-93](), [internal/domain/review.go:21-25](), [internal/tools/plan_chapter.go:129-137]()

---

# Page: Review and Summary Tools

# Review and Summary Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/store/session.go
- internal/store/session_test.go
- internal/tools/draft_chapter.go
- internal/tools/plan_chapter.go
- internal/tools/save_arc_summary.go
- internal/tools/save_arc_summary_test.go
- internal/tools/save_review.go
- internal/tools/save_review_test.go
- internal/tools/save_volume_summary.go

</details>



The Review and Summary tools facilitate the transition between creative generation and quality control. They allow the **Editor** agent to enforce narrative standards, track character evolution across arcs, and persist long-term user requirements. These tools bridge the gap between the "Natural Language Space" of creative writing and the "Code Entity Space" of state management and flow control.

## Overview of Review Tools

The review system is built around a seven-dimension scoring framework. When the Editor reviews a chapter, it doesn't just provide feedback; it triggers atomic state transitions in the `ProgressStore` [internal/tools/save_review.go:134-137]().

### save_review

`SaveReviewTool` is the primary tool for persisting the Editor's critique. It evaluates chapters across seven specific dimensions: `consistency`, `character`, `pacing`, `continuity`, `foreshadow`, `hook`, and `aesthetic` [internal/tools/save_review.go:56-66]().

**Key Behaviors:**
1.  **Scope Management:** Supports `chapter`, `arc`, and `global` review scopes. Arc-level reviews require that the chapter being reviewed is the boundary chapter of that arc [internal/tools/save_review.go:98-130]().
2.  **Atomic State Update:** The tool calls `t.store.Progress.ApplyReviewOutcome` to update the project flow state and the `PendingRewrites` queue before saving the review artifact itself [internal/tools/save_review.go:134-140]().
3.  **Conflict Prevention:** For aggregate scopes (`arc` and `global`), the tool rejects execution if a review already exists for that chapter with different content, ensuring idempotency [internal/tools/save_review.go:115-120]().
4.  **Contract Tracking:** Persists `contract_status` (met/partial/missed) and specific `contract_misses` to ensure the Writer adheres to the chapter plan [internal/tools/save_review.go:61-63]().

**Review Flow and State Mapping**

| Natural Language Concept | Code Entity / Implementation |
| :--- | :--- |
| **Review Dimension** | `domain.ReviewDimension` [internal/tools/save_review.go:51-55]() |
| **Chapter Contract** | `domain.ChapterContract` [internal/tools/plan_chapter.go:129-137]() |
| **Review Verdict** | `accept`, `polish`, `rewrite` [internal/tools/save_review.go:64-64]() |
| **Flow Transition** | `t.store.Progress.ApplyReviewOutcome()` [internal/tools/save_review.go:134-137]() |
| **Persistence** | `t.store.World.SaveReview()` [internal/tools/save_review.go:138-140]() |

Sources: [internal/tools/save_review.go:19-173](), [internal/tools/plan_chapter.go:100-139]()

## Summary and Directive Tools

As the novel progresses, the system must distill high-granularity chapter data into low-granularity arc and volume summaries to maintain context within LLM window limits.

### save_arc_summary
Used by the Editor at the end of a narrative arc. It captures:
*   **Character Snapshots:** Current status, power levels, and motivations [internal/tools/save_arc_summary.go:39-45]().
*   **Style Rule Distillation:** The Editor extracts concrete `prose` and `dialogue` rules (per character) to guide future writing [internal/tools/save_arc_summary.go:50-54]().
*   **Persistence:** Saves to `SummariesStore`, `CharactersStore`, and `WorldStore` (for style rules) [internal/tools/save_arc_summary.go:114-128]().

### save_volume_summary
A higher-level summary tool used when a volume is completed. 
*   **Completion Reconciler:** Upon saving a volume summary, it calls `ReconcileLayeredCompletion(t.store)` to check if the entire book is finished [internal/tools/save_volume_summary.go:95-101]().
*   **Persistence:** Writes to `summaries/vol-vXX.json` [internal/tools/save_volume_summary.go:84-89]().

### save_directive
Allows the **Coordinator** to persist "Long-term Instructions" from the user. 
*   **Add/Remove:** Supports adding new directives or removing existing ones by index [internal/tools/save_directive.go:68-88]().
*   **Global Impact:** These are stored in `meta/user_directives.json` and are intended to be injected into the `novel_context` of all agents [internal/tools/save_directive.go:16-18]().

Sources: [internal/tools/save_arc_summary.go:19-148](), [internal/tools/save_volume_summary.go:17-104](), [internal/tools/save_directive.go:19-102]()

## Interaction and Session Tools

### ask_user
When the LLM encounters ambiguity that it cannot resolve, it uses `ask_user`.
*   **Blocking Interaction:** The tool definitions a `Question` and `Options`. It relies on a handler provided by the `Host` to block execution until user input is received [internal/tools/ask_user.go:21-35]().

### Session Logging and Compaction
The `SessionStore` tracks all LLM interactions in JSONL format, but implements **compaction** to keep logs readable and save space.
*   **Compaction:** Large outputs from tools like `novel_context` or `read_chapter` are replaced with placeholders like `[session_compact: read_chapter 2000字 | 见 chapters/]` [internal/store/session.go:225-243]().
*   **Metadata Injection:** Only `assistant` messages with valid `Usage` statistics are tagged with `_meta` containing the provider and model name [internal/store/session.go:101-108]().

Sources: [internal/tools/ask_user.go:21-107](), [internal/store/session.go:17-150](), [internal/store/session.go:225-243]()

## Technical Diagrams

### Review and Flow State Logic
This diagram illustrates how the `SaveReviewTool` translates Editor feedback into structural changes in the `ProgressStore`.

```mermaid
graph TD
    subgraph "Natural Language Space (LLM)"
        ["Editor Review Result"] --> B["Dimensions (0-100)"]
        ["Editor Review Result"] --> C["Verdict (accept/polish/rewrite)"]
        ["Editor Review Result"] --> D["Contract Status (met/partial/missed)"]
    end

    subgraph "Code Entity Space (save_review.go)"
        B --> F["domain.ReviewEntry"]
        C --> G["reviewFlow()"]
        D --> F
        G --> H["reviewOutcome"]
        
        H --> I["Progress.ApplyReviewOutcome()"]
        I --> J["Progress.PendingRewrites"]
        I --> K["Progress.Flow"]
        
        F --> L["World.SaveReview()"]
        L --> M["Checkpoints.AppendArtifact()"]
    end
```
Sources: [internal/tools/save_review.go:69-153]()

### Arc Summary Data Flow
This diagram shows how `SaveArcSummaryTool` distributes data to multiple specialized stores.

```mermaid
graph LR
    subgraph "Tool Logic (save_arc_summary.go)"
        T["SaveArcSummaryTool.Execute()"]
    end

    subgraph "Store Layer (Persistence)"
        T -->|SaveSnapshots| S1["CharactersStore"]
        T -->|SaveStyleRules| S2["WorldStore"]
        T -->|SaveArcSummary| S3["SummariesStore"]
        T -->|AppendArtifacts| S4["CheckpointStore"]
    end

    subgraph "Artifact Files"
        S1 --> F1["meta/snapshots/vXXaXX.json"]
        S2 --> F2["meta/style_rules.json"]
        S3 --> F3["summaries/arc-vXXaXX.json"]
    end
```
Sources: [internal/tools/save_arc_summary.go:114-140]()

## Data Structures

### Review Dimensions
The Editor evaluates chapters using these standard dimensions.

| Dimension | Purpose |
| :--- | :--- |
| `consistency` | Logic and world-rule adherence. |
| `character` | Persona stability and motivation. |
| `pacing` | Scene rhythm and narrative speed. |
| `continuity` | Object/status persistence between scenes. |
| `foreshadow` | Planting and payoff of plot points. |
| `hook` | Reader engagement and chapter endings. |
| `aesthetic` | Prose quality and "AI-tone" avoidance. |

Sources: [internal/tools/save_review.go:51-66]()

### Arc Style Rules
Distilled rules used to maintain stylistic consistency in future arcs.

| Field | Description |
| :--- | :--- |
| `prose` | 3-5 concrete narrative style rules. |
| `dialogue` | Array of `CharacterVoice` (name + 2-3 specific rules). |
| `taboos` | List of writing patterns to avoid. |

Sources: [internal/tools/save_arc_summary.go:46-54]()

---

# Page: Store and Persistence Layer

# Store and Persistence Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- assets/prompts/architect-long.md
- assets/prompts/architect-short.md
- internal/store/append_log.go
- internal/store/doc.go
- internal/store/io.go
- internal/store/outline.go
- internal/store/signals.go
- internal/store/store.go
- internal/store/world.go
- internal/store/world_test.go
- scripts/install.sh

</details>



The Store and Persistence Layer is the state management core of `ainovel-cli`. It implements a file-system-based storage engine that ensures high reliability through atomic I/O patterns and provides a unified composition root for all narrative, technical, and session data.

## Store Composition Root

The `Store` struct [internal/store/store.go:16-40]() acts as the central coordinator for over 20 specialized sub-stores. This design allows for a clear separation of concerns: major narrative domains (like `Progress` or `Outline`) operate with independent locks, while the composition root manages cross-domain coordination through `crossMu` [internal/store/store.go:39]().

### Store Architecture and Code Mapping

The following diagram maps the high-level persistence concepts to the specific Go entities in the `internal/store` package.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Persistence Root"]
        B["Atomic File I/O"]
        C["Cross-Domain Coordination"]
        D["Sub-Store Management"]
    end

    subgraph "Code Entity Space"
        A1["Store struct"]
        B1["IO.WriteFileUnlocked()"]
        C1["Store.crossMu sync.Mutex"]
        D1["NewStore()"]
    end

    A -- "Implemented by" --> A1
    B -- "Pattern used in" --> B1
    C -- "Protects" --> C1
    D -- "Initialized in" --> D1

    A1 -->|"Composition"| S1["ProgressStore"]
    A1 -->|"Composition"| S2["OutlineStore"]
    A1 -->|"Composition"| S3["WorldStore"]
    A1 -->|"Composition"| S4["CheckpointStore"]
    A1 -->|"Composition"| S5["appendLog generic"]
```
**Sources:** [internal/store/store.go:16-40](), [internal/store/store.go:53-78](), [internal/store/io.go:36-64](), [internal/store/append_log.go:15-30]()

## Atomic File I/O Pattern

To prevent data corruption during crashes or power failures, `ainovel-cli` employs a "Write-Rename" pattern for all structured artifacts. The `IO` utility [internal/store/io.go:13-16]() performs the following steps:

1.  **Create Temporary File**: Creates a file with a `.tmp-*` suffix in the target directory [internal/store/io.go:41]().
2.  **Write and Sync**: Writes the data, sets permissions, and calls `Sync()` to ensure the OS flushes the buffer to disk [internal/store/io.go:48-59]().
3.  **Atomic Rename**: Uses `os.Rename` to replace the old file with the new one [internal/store/io.go:63]().

For growth-only facts like timelines and checkpoints, the system uses a **JSONL Append-Log** pattern [internal/store/append_log.go:15-30](). This includes a `committedJSONLinesUnlocked` check that discards uncommitted tails (records missing a trailing newline) upon restart [internal/store/append_log.go:227-242]().

**Sources:** [internal/store/io.go:36-64](), [internal/store/append_log.go:227-242](), [internal/store/doc.go:1-10]()

## Data Categories (The Four Facts)

The system categorizes all persisted data into four distinct functional groups:

| Category | Description | Primary Sub-Store |
| :--- | :--- | :--- |
| **Progress** | Tracks flow phase (Planning/Writing/Complete), chapter completion, and pending rewrites. | `ProgressStore` [internal/store/store.go:58]() |
| **Checkpoints** | Step-level audit trails (JSONL) for recovery and idempotency. | `CheckpointStore` [internal/store/store.go:70]() |
| **Artifacts** | The "content": chapters, world rules, characters, and outlines. | `DraftStore`, `OutlineStore`, `WorldStore` [internal/store/store.go:60-69]() |
| **Directives** | Long-term user instructions and style rules. | `UserRulesStore`, `DecisionStore` [internal/store/store.go:64-74]() |

### State Persistence Flow

The diagram below illustrates how sub-stores maintain narrative consistency through the `Store` composition root.

```mermaid
sequenceDiagram
    participant A as Architect Agent
    participant S as Store (Root)
    participant O as OutlineStore
    participant P as ProgressStore
    participant W as WorldStore

    A->>S: save_foundation(type="layered_outline")
    activate S
    S->>O: SaveLayeredOutline()
    Note right of O: Atomic tmp+rename<br/>JSON + MD sidecar
    O-->>S: success
    S->>P: CheckConsistency()
    Note right of P: Verify volumes match<br/>CurrentVolume/Arc
    S->>W: LoadWorldRules()
    S-->>A: FoundationFingerprint
    deactivate S
```
**Sources:** [internal/store/store.go:112-153](), [internal/store/outline.go:80-84](), [internal/store/store.go:226-236](), [assets/prompts/architect-long.md:13-19]()

## Cross-Domain Mutex Operations

While sub-stores like `DraftStore` and `UsageStore` use independent locks [internal/store/doc.go:4-6](), the `Store` root uses `crossMu` [internal/store/store.go:39]() to coordinate operations that span multiple files:

*   **Foundation Verification**: `FoundationMissing` checks across `Book`, `Outline`, `Characters`, and `World` stores to determine if the project can transition from Planning to Writing [internal/store/store.go:158-221]().
*   **Content Fingerprinting**: `FoundationFingerprint` generates a SHA256 hash of all foundation files to ensure the Architect is auditing the version currently on disk [internal/store/store.go:226-240]().
*   **Chapter Consistency**: `CheckConsistency` verifies that every chapter marked as "completed" in `Progress` has a corresponding physical file in `Drafts` [internal/store/store.go:112-128]().

**Sources:** [internal/store/store.go:112-153](), [internal/store/store.go:158-221](), [internal/store/store.go:226-240]()

---

## Detailed Sub-Store Documentation

For deeper technical details on specific persistence domains, see the following child pages:

### [Progress and Outline Stores](#5.1)
Details on `ProgressStore` (chapter tracking, `PendingRewrites` queue, `FlowState` transitions) and `OutlineStore` (layered persistence, boundary detection, and `StoryCompass` drift control).

### [World State and Narrative Stores](#5.2)
Covers `WorldStore` (foreshadowing ledger, timeline, world rules), `SummariesStore` (chapter/arc/volume summaries), `CharactersStore`, and `CastStore` for minor character continuity.

### [Checkpoints and Session Stores](#5.3)
Explains `CheckpointStore` (step-level JSONL audit trails for crash recovery), `SessionStore` (per-agent message logs), and `UsageStore` (token cost tracking and session replay).

---

# Page: Progress and Outline Stores

# Progress and Outline Stores

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/domain/story.go
- internal/domain/transitions.go
- internal/host/imp/publish.go
- internal/store/outline_test.go
- internal/store/progress.go
- internal/store/progress_test.go
- internal/store/run_meta.go
- internal/store/run_meta_test.go
- internal/tools/read_draft_test.go
- internal/tools/save_foundation.go
- internal/tools/save_foundation_test.go

</details>



The Progress and Outline stores are the primary engines of narrative persistence in `ainovel-cli`. While the `ProgressStore` tracks the technical state of the project (what chapter are we on, is there a rewrite pending), the `OutlineStore` maintains the structural blueprint of the story, ranging from high-level premises to granular chapter-by-chapter events.

## ProgressStore: Lifecycle and State Management

`ProgressStore` manages the `meta/progress.json` file, which serves as the "Source of Truth" for the project's current lifecycle stage [internal/store/progress.go:18,43](). It handles transitions between phases and tracks the specific status of the current chapter.

### Key Data Structures
The store operates on the `domain.Progress` struct, which includes:
- **Phase**: The high-level stage (`init`, `premise`, `outline`, `writing`, `complete`) [internal/store/progress.go:49,70,208]().
- **Flow**: The active micro-workflow (`writing`, `reviewing`, `rewriting`, `polishing`, `steering`) [internal/store/progress.go:127,249,275]().
- **InProgressChapter**: A signal indicating which chapter is currently being drafted but not yet committed [internal/store/progress.go:132,175]().
- **PendingRewrites**: A queue of chapter numbers flagged for revision [internal/store/progress.go:247,270]().
- **ReopenedFromComplete**: A flag indicating a finished book has been reopened for additional work [internal/store/progress.go:221,250]().

### Flow State Transitions
The `UpdatePhase` and `AdvancePhase` functions enforce a "forward-only" constraint for high-level phases [internal/domain/transitions.go:37-50](). `AdvancePhase` is specifically designed for repeatable tool calls to prevent accidental regression when saving old artifacts [internal/store/progress.go:89-107](). When the `PendingRewrites` queue is emptied via `CompleteRewrite`, the system automatically resets the `Flow` to `FlowWriting` [internal/store/progress.go:209-220]().

### Progress Data Flow
This diagram shows how the `ProgressStore` interacts with writing tools to move the project forward.

"Progress State Machine"
```mermaid
graph TD
    subgraph "Code Entities"
        PS["ProgressStore (internal/store/progress.go)"]
        DCT["DraftChapterTool (internal/tools/read_draft_test.go)"]
        CCT["CommitChapterTool (internal/host/imp/publish.go)"]
        SFT["SaveFoundationTool (internal/tools/save_foundation.go)"]
    end

    SFT -- "AdvancePhase(PhaseOutline)" --> PS
    DCT -- "StartChapter(n)" --> PS
    PS -- "Sets InProgressChapter" --> PS
    CCT -- "MarkChapterComplete(n)" --> PS
    PS -- "Clears InProgressChapter" --> PS
    PS -- "Updates CompletedChapters" --> PS
```
Sources: [internal/store/progress.go:111-136](), [internal/store/progress.go:152-205](), [internal/tools/save_foundation.go:139,151](), [internal/domain/transitions.go:11-33]()

## OutlineStore: Structural Persistence

`OutlineStore` manages the evolution of the story's structure. It supports two modes: **Flat** (for short/mid-scale novels) and **Layered** (for long-form epics with Volumes and Arcs).

### Flat vs. Layered Persistence
- **Flat Outline**: Stored as `outline.json` and rendered to `outline.md`. It is a simple list of `OutlineEntry` objects [internal/domain/story.go:35-41]().
- **Layered Outline**: Stored as `layered_outline.json`. It uses a hierarchy of `VolumeOutline` -> `ArcOutline` -> `OutlineEntry` [internal/domain/story.go:55-61,87-93]().
- **Synchronization**: When a layered outline is saved, the store automatically calls `domain.FlattenOutline` to update the flat `outline.json`, ensuring the `Writer` agent always has a sequential list of chapters to follow [internal/domain/story.go:124-137](), [internal/store/outline_test.go:30-67]().

### Boundary Detection and Expansion
The `CheckArcBoundary` function is critical for long-form narrative control. It determines if the current chapter marks the end of an Arc or Volume [internal/store/outline_test.go:69-95]().

| Boundary Flag | Meaning | Code Logic |
| :--- | :--- | :--- |
| `IsArcEnd` | Last chapter of the current arc reached. | Detected in `CheckArcBoundary` [internal/store/outline_test.go:79]() |
| `IsVolumeEnd` | Last arc of the current volume reached. | Detected in `CheckArcBoundary` [internal/store/outline_test.go:86]() |
| `NeedsExpansion` | The next arc exists but has no chapters (skeleton). | `!a.IsExpanded()` [internal/domain/story.go:96](), [internal/store/outline_test.go:147]() |
| `NeedsNewVolume` | Current volume ended and no future volume is planned. | Detected when no `NextVolume` found [internal/store/outline_test.go:89]() |

### StoryCompass: Drift Control
The `StoryCompass` (persisted via `SaveCompass`) allows the `Architect` to update the "ending direction" and "open threads" as the story evolves [internal/domain/story.go:79-84](). This prevents narrative drift by providing a persistent reference for the final destination, even if the intermediate volumes change during the writing process [internal/tools/save_foundation.go:27,164]().

## System Integration Diagram

This diagram bridges the Natural Language concepts (Planning, Writing, Reviewing) to the specific Code Entities and Store methods.

"Narrative Control Flow"
```mermaid
graph LR
    subgraph "Natural Language Space"
        P1["'Start a new chapter'"]
        P2["'Finish the current volume'"]
        P3["'Rewrite chapter 5'"]
    end

    subgraph "Code Entity Space"
        direction TB
        StartCh["ProgressStore.StartChapter(n)"]
        CheckBound["OutlineStore.CheckArcBoundary(n)"]
        SetRewrite["ProgressStore.SetPendingRewrites([5], reason)"]
        
        subgraph "Storage Files"
            PJSON["meta/progress.json"]
            LJSON["layered_outline.json"]
        end
    end

    P1 --> StartCh
    P2 --> CheckBound
    P3 --> SetRewrite

    StartCh -.-> PJSON
    CheckBound -.-> LJSON
    SetRewrite -.-> PJSON
```
Sources: [internal/store/progress.go:111-136](), [internal/store/progress.go:240-253](), [internal/store/outline_test.go:69-120]()

## Implementation Details

### Atomic Writes and Persistence
All store operations utilize an internal `IO` wrapper, which implements a `WithWriteLock` pattern to prevent race conditions during concurrent tool executions [internal/store/progress.go:15,56,71](). `RunMetaStore` specifically tracks the `PlanningTier` (short/mid/long) to determine which outline persistence strategy to use [internal/store/run_meta.go:253-265](), [internal/tools/save_foundation.go:92-96]().

### Chapter Management in Layered Outlines
Because global chapter numbers (e.g., Chapter 55) do not naturally exist in a layered structure, the system uses `FlattenOutline` to maintain a continuous global index [internal/domain/story.go:124-137](). The `EstimatedChapterCapacity` function provides a heuristic for context window management by summing real chapters in expanded arcs and `EstimatedChapters` in skeleton arcs [internal/domain/story.go:109-121]().

Sources:
- `internal/store/progress.go`
- `internal/store/run_meta.go`
- `internal/domain/story.go`
- `internal/domain/transitions.go`
- `internal/tools/save_foundation.go`
- `internal/store/outline_test.go`
- `internal/store/progress_test.go`

---

# Page: World State and Narrative Stores

# World State and Narrative Stores

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- internal/domain/cast.go
- internal/store/append_log.go
- internal/store/cast.go
- internal/store/cast_test.go
- internal/store/io.go
- internal/store/session.go
- internal/store/session_test.go
- internal/store/world.go
- internal/store/world_test.go
- internal/tools/save_arc_summary.go
- internal/tools/save_arc_summary_test.go
- scripts/install.sh

</details>



The **World State and Narrative Stores** constitute the long-term semantic memory of the novel project. While the Progress Store tracks "where" the process is, these stores track "what" has happened in the story, "who" is involved, and "how" the world operates. They provide the structured grounding necessary for LLM agents to maintain narrative consistency over hundreds of chapters.

## 1. WorldStore: The Narrative Ledger

The `WorldStore` acts as the repository for all factual developments within the story world. It manages timelines, foreshadowing, and character relationships through a dual-persistence pattern: saving data as structured JSONL for system consumption and as Markdown for human/LLM readability.

### Key Components
*   **Timeline Events**: Tracks chronological events using an `appendLog` pattern [internal/store/world.go:20-23](). `AppendTimelineEvents` uses a stable key to ensure idempotency, preventing timeline pollution if a chapter commit is retried after a crash [internal/store/world.go:68-70]().
*   **Foreshadow Ledger**: A state-machine-based ledger for plot seeds. Updates are applied via `UpdateForeshadow`, which supports three actions: `plant` (new seed), `advance` (development), and `resolve` (payoff) [internal/store/world.go:161-223]().
*   **Relationship State**: Maps the evolving connections between characters. It uses a `pairKey` mechanism to ensure that the relationship between "Character A" and "Character B" is stored consistently regardless of order [internal/store/world.go:242-253]().
*   **State Changes**: A granular log of specific character or world attribute shifts (e.g., "Health: Injured") persisted in `meta/state_changes.jsonl` [internal/store/world.go:34-39]().

### Data Flow: World State Update
The following diagram illustrates how the `WorldStore` processes updates from the `Writer` agent during the `commit_chapter` tool execution.

**Figure 1: World State Update Pipeline**
```mermaid
graph TD
    subgraph "Code Entity Space (internal/store/world.go)"
        WS["WorldStore Struct"]
        WS_UT["UpdateForeshadow()"]
        WS_ATE["AppendTimelineEvents()"]
        WS_URS["SaveRelationships()"]
    end

    subgraph "Natural Language Space (Narrative Facts)"
        F_PLANT["'plant' Foreshadow: Secret Heir"]
        T_EVT["Event: The King dies"]
        R_CHG["Relation: Rivals -> Enemies"]
    end

    F_PLANT --> WS_UT
    T_EVT --> WS_ATE
    R_CHG --> WS_URS

    WS_UT --> IO_JSON["foreshadow_ledger.json"]
    WS_UT --> IO_MD["foreshadow_ledger.md"]
    WS_ATE --> T_JSONL["timeline.jsonl"]
    WS_URS --> R_JSON["relationship_state.json"]
```
Sources: [internal/store/world.go:17-41](), [internal/store/world.go:161-223](), [internal/store/world.go:242-253]()

---

## 2. SummariesStore: Multi-Level Narrative Compression

The `SummariesStore` manages the hierarchical summaries of the novel. This allows the system to provide "distilled" context to agents without overflowing the LLM context window with raw chapter text.

### Summary Hierarchy
| Level | Scope | Persistence Path | Purpose |
| :--- | :--- | :--- | :--- |
| **Chapter** | Single Chapter | `summaries/ch{nn}.json` | Used for recent context and character appearance tracking. |
| **Arc** | Story Arc | `summaries/arc-v{v}a{a}.json` | Captures major plot shifts and style rule distillations. |
| **Volume** | Full Volume | `summaries/vol-v{v}.json` | Provides high-level grounding for the Architect. |

### Arc Summary and Style Rules
When an arc ends, the `SaveArcSummaryTool` is invoked to persist the `ArcSummary`, `CharacterSnapshots`, and `WritingStyleRules` [internal/tools/save_arc_summary.go:19-32](). This tool enforces strict validation, such as ensuring `style_rules.dialogue` contains character-specific voice rules rather than simple strings [internal/tools/save_arc_summary.go:46-54]().

Sources: [internal/tools/save_arc_summary.go:55-64](), [internal/tools/save_arc_summary.go:95-105]()

---

## 3. CharactersStore and CastLedger

The system distinguishes between **Core Characters** (designed by the Architect) and **Minor Characters** (emerging during writing).

### CharactersStore (Core)
Manages profiles for protagonists and key antagonists. It supports **Snapshots**, which capture character states (status, power, motivation) at the end of specific Arcs to track long-term development [internal/tools/save_arc_summary.go:39-45]().

### CastLedger (Minor)
The `CastStore` manages `meta/cast_ledger.json`. Unlike core characters, this ledger is automatically populated during chapter commitment.
*   **Idempotency**: `MergeAppearances` ensures that if a chapter is re-committed, appearance counts and chapter lists are not duplicated [internal/domain/cast.go:10-21]().
*   **BriefRole Backfilling**: If a character is first mentioned without a description, the store can backfill the `BriefRole` in a later chapter without overwriting existing data [internal/domain/cast.go:27-32]().
*   **Promotion**: Entries have a `Promoted` flag, indicating they have been moved to the core `characters.json` and should be skipped by `RecentActive` to avoid redundant context [internal/domain/cast.go:22-25]().

**Figure 2: Character Memory Architecture**
```mermaid
graph LR
    subgraph "Architect Space"
        CS["CharactersStore"]
        C_JSON["characters.json"]
    end

    subgraph "Writer Space"
        CL["CastStore (Ledger)"]
        L_JSON["cast_ledger.json"]
    end

    subgraph "Runtime Logic (internal/store/cast.go)"
        MA["MergeAppearances()"]
        RA["RecentActive()"]
    end

    MA -- "Filter core characters" --> CL
    RA -- "Recall for context" --> WriterAgent["Writer Agent"]
    C_JSON -- "Primary Profiles" --> WriterAgent
    L_JSON -- "Minor Character Refs" --> WriterAgent
```
Sources: [internal/domain/cast.go:1-32](), [internal/store/cast_test.go:18-43](), [internal/store/cast_test.go:160-185]()

---

## 4. DirectivesStore: Long-Term Steering

The `DirectivesStore` manages `meta/user_directives.json`, which stores persistent instructions from the user that influence the entire creative process (e.g., "Avoid flowery descriptions").

*   **Capacity Management**: Limited to a fixed number of active directives to prevent context bloating.
*   **Persistence**: Handled via the standard `IO` atomic write pattern.

---

## 5. SessionStore: LLM Interaction Logs

The `SessionStore` records LLM dialogue history to JSONL files in `meta/sessions/`. It includes specialized logic for managing large context volumes.

*   **Content Compaction**: To prevent log files from growing into gigabytes, `compactMessage` replaces large text blocks (like full chapter drafts or `novel_context` results) with placeholders like `[session_compact: novel_context 12345B]` [internal/store/session.go:191-212]().
*   **Meta Injection**: The store injects `_meta` fields (provider and model) into assistant messages that have `Usage` data. This allows for precise cost tracking and replay capability even if the model is switched during a run [internal/store/session.go:96-108]().
*   **Sequence Management**: Agent sessions are saved with incrementing suffixes (e.g., `writer-ch01.jsonl`, `architect-001.jsonl`) to preserve the history of retries and different tasks [internal/store/session.go:128-150]().

Sources: [internal/store/session.go:17-24](), [internal/store/session.go:79-86](), [internal/store/session.go:225-243]()

---

## 6. Implementation Details: Atomic I/O and AppendLogs

All stores utilize a central `IO` utility to ensure data integrity.

1.  **Atomic Writes**: The `WriteFileUnlocked` method creates a `.tmp` file, performs a `Sync()`, and then uses `os.Rename` to overwrite the target. This prevents partial writes during power failure [internal/store/io.go:36-64]().
2.  **AppendLog Pattern**: The `appendLog` struct manages JSONL files that only grow. It handles the migration from legacy JSON arrays to JSONL automatically [internal/store/append_log.go:15-30]().
3.  **Tail Recovery**: The `committedJSONLinesUnlocked` function detects if a JSONL file was interrupted during a write by checking for a trailing newline. If missing, it truncates the file to the last valid line to ensure the store remains parsable [internal/store/append_log.go:227-242]().

Sources: [internal/store/io.go:109-129](), [internal/store/append_log.go:81-110](), [internal/store/append_log.go:195-206]()

---

# Page: Checkpoints and Session Stores

# Checkpoints and Session Stores

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/prompt-cache-design.md
- internal/domain/usage.go
- internal/host/usage.go
- internal/host/usage_replay.go
- internal/host/usage_test.go
- internal/store/checkpoints.go
- internal/store/checkpoints_test.go
- internal/store/decisions.go
- internal/store/decisions_test.go
- internal/store/session.go
- internal/store/session_test.go
- internal/tools/save_arc_summary.go
- internal/tools/save_arc_summary_test.go

</details>



The **Checkpoints and Session Stores** provide the auditing, recovery, and observability backbone of `ainovel-cli`. These stores manage the granular history of agent operations, the full dialogue logs with LLMs, and the persistent tracking of token consumption and costs.

## 1. CheckpointStore

The `CheckpointStore` acts as a step-level audit trail. It records every significant state change or tool execution as a "checkpoint," allowing the system to verify completion of sub-tasks and recover from interruptions without repeating expensive LLM operations.

### Implementation and Persistence
- **Storage Format**: Data is persisted in `meta/checkpoints.jsonl` [internal/store/checkpoints.go:16]().
- **Memory Mirror**: A `cache` slice of `domain.Checkpoint` is maintained in memory for O(1) lookups of the latest state [internal/store/checkpoints.go:25]().
- **Atomic Sequencing**: An `atomic.Int64` (`seqGen`) ensures monotonically increasing sequence numbers even under concurrent tool execution [internal/store/checkpoints.go:24, 48, 71]().

### Key Mechanisms
- **Idempotency**: Before appending, the store checks if a checkpoint with the same `Scope`, `Step`, and `Digest` already exists. If found, it returns the existing record instead of creating a duplicate [internal/store/checkpoints.go:53-67]().
- **Artifact Digesting**: The `AppendArtifact` method reads a file, computes its SHA-256 hash, and stores the hash as the checkpoint's digest [internal/store/checkpoints.go:95-105]().
- **Multi-Artifact Fingerprinting**: `AppendArtifacts` generates a combined SHA-256 hash for multiple files. Any change in any associated file (e.g., during a chapter commit) triggers a new checkpoint [internal/store/checkpoints.go:109-125]().
- **Recovery**: On initialization, `loadFromDisk` reads the JSONL file to rebuild the memory cache and restore the sequence generator to the last known ID [internal/store/checkpoints.go:37-49]().

### Data Flow: Checkpoint Persistence
The following diagram illustrates how a tool execution results in a persisted checkpoint.

**Figure 1: Checkpoint Creation Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["Tool Implementation"] -- "calls" --> B["CheckpointStore.AppendArtifacts()"]
        B -- "reads files" --> C["IO.ReadFile()"]
        B -- "computes combined" --> D["sha256.New()"]
        B -- "calls" --> E["CheckpointStore.Append()"]
        E -- "appends" --> F["IO.AppendLineUnlocked()"]
        F -- "writes to" --> G["meta/checkpoints.jsonl"]
        E -- "updates" --> H["CheckpointStore.cache"]
    end

    subgraph "Natural Language Space"
        I["Step Completion"] --> J["Audit Trail Entry"]
        J --> K["Persistent JSONL"]
    end
```
**Sources:** [internal/store/checkpoints.go:53-125](), [internal/store/io.go:1-50]()

---

## 2. SessionStore

The `SessionStore` records the raw dialogue history between agents and LLMs. It is designed for high-volume logging while remaining readable by "compacting" large content blocks.

### Log Organization
Logs are partitioned to facilitate debugging and avoid massive files:
- **Sub-Agents**: Logged to `meta/sessions/agents/{agentName}-{suffix}.jsonl`. The suffix is either a chapter identifier (e.g., `ch01`) extracted from the task or a zero-padded sequence number [internal/store/session.go:128-150]().
- **Co-Creation**: Interaction logs for the co-creation mode are stored in `meta/sessions/cocreate.jsonl` [internal/store/session.go:64-71]().

### Content Compaction
To keep JSONL files manageable, `compactMessage` replaces large text blocks with placeholder metadata [internal/store/session.go:191-212]():
- **novel_context**: Replaced with a summary and byte count [internal/store/session.go:230-232]().
- **read_chapter**: Replaced with a character count and a pointer to the `chapters/` directory [internal/store/session.go:233-235]().
- **Generic Compaction**: Any tool result exceeding 8KB is replaced with a summary [internal/store/session.go:237-240]().

### Model Metadata
Each assistant message is decorated with a `_meta` field containing the `Provider` and `Model` used [internal/store/session.go:83-91](). This is retrieved via a `ModelLookup` function, ensuring that even if the LLM provider doesn't return the model name in the response, the store knows which model was active [internal/store/session.go:33, 96-108]().

**Sources:** [internal/store/session.go:19-150](), [internal/store/session.go:191-245]()

---

## 3. UsageTracker and UsageStore

The `UsageTracker` (managed by the Host) tracks token consumption and costs in real-time, while the `UsageStore` handles persistence.

### Real-time Tracking and Diagnostics
- **Accumulation**: `UsageTracker.Record` processes `agentcore.AgentMessage` to update input/output tokens and calculate costs using the `models.DefaultRegistry` [internal/host/usage.go:34-42, 135-153]().
- **Cache Diagnostics**: The tracker detects "cache breaks"—when the context prefix remains stable but cache hits drop significantly. This often indicates server-side eviction or routing drift [internal/host/usage.go:162-206]().
- **Sliding Window**: A `recentSampleCap` (10) sliding window of samples is maintained per agent role to distinguish initial cache warming from steady-state performance [internal/host/usage.go:21, 105-116]().

### Persistence and Debounced Saving
- **UsageState**: The persistent container includes `Overall`, `PerAgent`, and `PerModel` totals [internal/domain/usage.go:15-22]().
- **Debounced Save**: The tracker uses a `saveCh` and a background loop to batch multiple usage updates into a single disk write, preventing IO bottlenecks during rapid tool calls [internal/host/usage.go:67-71]().

### Session Replay (Recovery)
If the usage persistence file is missing, the system reconstructs state by scanning session logs [internal/host/usage_replay.go:42-56]().
- **replayFile**: Parses JSONL lines into `sessionRecord` structs, extracting usage and `_meta` information to re-populate the tracker [internal/host/usage_replay.go:94-137]().

**Figure 2: Usage Data Life Cycle**
```mermaid
graph LR
    subgraph "Runtime (Host)"
        A["Agent.OnMessage"] -- "Usage Info" --> B["UsageTracker.Record()"]
        B -- "calculates cost" --> C["models.DefaultRegistry"]
    end

    subgraph "Persistence (Store)"
        B -- "Debounced Signal" --> D["UsageStore.Save()"]
        D -- "Atomic Write" --> E["meta/usage.json"]
        
        F["Session Logs (*.jsonl)"] -- "ReplaySessions()" --> B
    end

    subgraph "Code Entities"
        E --- G["domain.UsageState"]
        F --- H["store.SessionStore"]
        B --- I["host.UsageTracker"]
    end
```
**Sources:** [internal/host/usage.go:31-80](), [internal/host/usage_replay.go:42-137](), [internal/domain/usage.go:9-36]()

---

## 4. DecisionStore

The `DecisionStore` provides an audit trail for high-level semantic decisions made by the LLM or the User (e.g., plan approvals, interventions).

- **Purpose**: It is intended for offline auditing and "Arbiter" evaluation, recording what facts were seen and what decision was reached [internal/store/decisions.go:16-19]().
- **Truncation**: Inputs are capped at `maxDecisionInputBytes` (8KB) to prevent massive audit files [internal/store/decisions.go:27, 59-62]().
- **Crash Resilience**: The store detects and repairs "uncommitted tails" (lines without a trailing newline) during initialization to prevent JSON corruption [internal/store/decisions.go:69-74, 104-122]().

**Sources:** [internal/store/decisions.go:14-78](), [internal/store/decisions.go:104-122]()

---

# Page: Terminal User Interface (TUI)

# Terminal User Interface (TUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/entry/tui/app.go
- internal/entry/tui/model.go
- internal/entry/tui/model_update.go
- internal/entry/tui/panels.go
- internal/entry/tui/panels_activity.go
- internal/entry/tui/panels_sidebar.go
- internal/entry/tui/theme.go
- internal/host/events.go
- internal/host/observer.go
- internal/host/observer_test.go
- internal/host/observer_tools.go

</details>



The Terminal User Interface (TUI) serves as the primary interactive layer of `ainovel-cli`, built using the **Bubble Tea** framework. It implements a Model-View-Update (MVU) architecture to bridge user input to the [Host Runtime](#2.1) while providing a real-time, four-pane visualization of the creative process.

### Architecture Overview

The TUI is encapsulated in the `tui.Model` struct, which manages the application state, including the runtime connection, viewports for different panels, and input buffers. It acts as a consumer of `host.Event` and `host.UISnapshot` data provided by the [Host Runtime](#2.1).

```mermaid
graph TD
    subgraph "TUI Layer (internal/entry/tui)"
        Model["Model (tui.Model)"]
        Update["Update Loop (Update)"]
        View["View Engine (View)"]
        Panels["Panels (panels.go)"]
    end

    subgraph "Host Layer (internal/host)"
        Host["Host (host.go)"]
        Observer["Observer (observer.go)"]
        Snapshot["UISnapshot (events.go)"]
    end

    Model -- "tea.Cmd (e.g. abortRuntime)" --> Host
    Observer -- "Event / Stream" --> Model
    Host -- "tickSnapshot" --> Snapshot
    Snapshot -- "tea.Msg" --> Update
    Update -- "State Mutation" --> Model
    Model -- "Render" --> Panels
    Panels -- "tea.View" --> View
```
**Sources:** [internal/entry/tui/model.go:53-107](), [internal/entry/tui/model_update.go:20-45](), [internal/host/observer.go:108-123](), [internal/host/events.go:50-121]()

---

### Application Modes

The TUI operates in three distinct lifecycle modes, governed by the `appMode` type, which dictate the layout and available interactions:

| Mode | Identifier | Description |
|:---|:---|:---|
| **New** | `modeNew` | The "Welcome Screen." Displays features and examples while waiting for initial novel requirements. |
| **Running** | `modeRunning` | The main workbench. Active when the Host is executing agents or paused for user intervention. |
| **Done** | `modeDone` | Reached after completion. The input box shifts to a `donePlaceholder` for exports or re-opening. |

**Sources:** [internal/entry/tui/model.go:38-42](), [internal/entry/tui/model_update.go:113-132](), [internal/entry/tui/panels.go:144-247](), [internal/entry/tui/model_update.go:124-124]()

---

### The Four-Pane Layout

When in `modeRunning`, the interface is divided into four functional quadrants using **Bubble Tea Viewports**:

1.  **Events (`viewport`):** A chronological log of `Category` types like `DISPATCH`, `TOOL`, and `SYSTEM`. It uses a "调度树" (dispatch tree) visual style where sub-agent tools are indented.
2.  **Stream (`streamVP`):** Real-time streaming output. It accumulates `streamRounds` and uses a `streamDirty` flag to optimize 60fps rendering of LLM "thinking" and "drafting" phases.
3.  **State (`stateVP`):** The left sidebar. Displays `UISnapshot` data including word counts, current `Flow` (e.g., `polishing`, `writing`), and per-agent token usage/cache hit rates.
4.  **Detail (`detailVP`):** The right sidebar. Provides context-sensitive information like the `OutlineSnapshot` or character lists.

For details on pane synchronization and the adaptive grid, see **[TUI Layout and Rendering](#6.1)**.

**Sources:** [internal/entry/tui/model.go:72-75](), [internal/entry/tui/panels_sidebar.go:14-107](), [internal/entry/tui/panels_activity.go:17-26](), [internal/entry/tui/model.go:230-237]()

---

### Input and Interaction

The TUI bridges user input to the runtime through several mechanisms:

*   **Command Palette:** Activated by the `/` prefix. It supports tab-completion for commands like `/model`, `/diag`, and `/export`.
*   **Direct Steer:** In `modeRunning`, text input is treated as user intervention. The `handleEnterKey` logic sends this to the Host to influence the LLM's next `Instruction`.
*   **Input History:** Navigation of previous inputs using `KeyUp`/`KeyDown` (when not in multi-line mode).
*   **Mouse Reporting Toggle:** Toggled via `Ctrl+R`. When `mouseOff` is true, mouse reporting is disabled (`tea.DisableMouse`) to allow native terminal text selection.

For details on command implementations and bracketed paste defense, see **[TUI Input and Commands](#6.2)**.

**Sources:** [internal/entry/tui/model_update.go:134-170](), [internal/entry/tui/model_update.go:203-220](), [internal/entry/tui/model_update.go:234-251]()

---

### TUI-Host Event Mapping

The TUI does not calculate logic; it projects the Host's internal state via an `observer`.

```mermaid
graph LR
    subgraph "Host Observer Logic"
        DS["dispatchStart()"]
        TS["handleToolUpdate()"]
        SS["streamClear()"]
    end

    subgraph "TUI Model Event"
        E_DISP["Category: DISPATCH"]
        E_TOOL["Category: TOOL"]
        E_STR["streamRounds++"]
    end

    DS --> E_DISP
    TS -- "ProgressToolStart" --> E_TOOL
    SS -- "LLM Call End" --> E_STR
```
**Sources:** [internal/host/observer.go:134-152](), [internal/host/observer_tools.go:14-60](), [internal/host/observer.go:167-172]()

---

### Co-Creation Logic

A specialized sub-system handles "Co-Creation" (starting a book via dialogue). The TUI manages `cocreateState` and processes `CoCreateReply` objects, which contain `Suggestions` that users can select via number keys.

For details on the XML protocol (reply/draft/suggestions tags), see **[Co-Creation Mode](#6.3)**.

**Sources:** [internal/entry/tui/model.go:55-55](), [internal/host/events.go:189-195](), [internal/entry/tui/model_update.go:70-71]()

---

### Visual Theme

The TUI utilizes the **Lipgloss** library with `AdaptiveColor` to support both light and dark terminal backgrounds.

| Style Variable | Visual Purpose |
|:---|:---|
| `colorAccent` | Titles and `DISPATCH` events. |
| `colorAccent2` | Architect agent identification and `USER` inputs. |
| `colorTool` | Writer agent identification and `TOOL` events. |
| `bodyTextColor` | Neutral content; defaults to `NoColor` on dark backgrounds for readability. |

**Sources:** [internal/entry/tui/theme.go:22-41](), [internal/entry/tui/theme.go:72-84](), [internal/entry/tui/panels_activity.go:198-209]()

---

# Page: TUI Layout and Rendering

# TUI Layout and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/domain/runtime_events.go
- internal/entry/tui/app.go
- internal/entry/tui/layout.go
- internal/entry/tui/panels.go
- internal/entry/tui/panels_activity.go
- internal/entry/tui/panels_outline.go
- internal/entry/tui/panels_sidebar.go
- internal/entry/tui/statusbar.go
- internal/entry/tui/theme.go
- internal/host/events.go
- internal/host/observer.go
- internal/host/observer_test.go
- internal/host/observer_tools.go
- internal/store/runtime_test.go
- internal/stylestat/stylestat_test.go

</details>



The `ainovel-cli` Terminal User Interface (TUI) is built using the **Bubble Tea** framework, employing a Model-View-Update (MVU) architecture. It provides a real-time, four-pane dashboard that visualizes the internal state of the Host runtime, the creative stream of LLM agents, and structured narrative artifacts.

## Four-Pane Layout Architecture

The TUI divides the terminal into four primary functional zones, managed by `Model` and rendered through specific viewport instances. The layout is calculated dynamically based on `tea.WindowSizeMsg` [internal/entry/tui/app.go:43-46]().

### Layout Geometry
The layout consists of:
1.  **State Pane (Left Sidebar):** Displays high-level project metadata, active agents, and resource usage [internal/entry/tui/panels.go:104-117]().
2.  **Events Pane (Top Center):** A scrollable audit trail of system events, tool executions, and state transitions [internal/entry/tui/panels_activity.go:17-26]().
3.  **Stream Pane (Bottom Center):** A real-time viewport for LLM "thinking" blocks and drafting text.
4.  **Detail Pane (Right Sidebar):** Context-aware rendering of the story outline, character lists, or world rules [internal/entry/tui/panels.go:127-141]().

### TUI Entity Mapping
Title: TUI Viewport to Code Entity Mapping
```mermaid
graph TD
    subgraph "Model [internal/entry/tui/model.go]"
        M["Model struct"] --> VP_E["eventsVP (viewport.Model)"]
        M --> VP_S["streamVP (viewport.Model)"]
        M --> VP_D["detailVP (viewport.Model)"]
        M --> VP_ST["stateVP (viewport.Model)"]
    end

    subgraph "Rendering Functions [internal/entry/tui/panels.go]"
        VP_E --> RE["renderEventContent()"]
        VP_S --> RS["renderStreamContent()"]
        VP_D --> RD["renderDetailContent()"]
        VP_ST --> RST["renderStateContent()"]
    end

    subgraph "Data Sources [internal/host/events.go]"
        RE -- "events []Event" --> SNAP["UISnapshot"]
        RS -- "streamRounds" --> SNAP
        RD -- "Outline / Characters" --> SNAP
        RST -- "Agents / Usage" --> SNAP
    end
```
**Sources:** [internal/entry/tui/panels.go:104-141](), [internal/host/events.go:50-121](), [internal/entry/tui/panels_sidebar.go:14-107]()

## Adaptive Outline Rendering

The **Detail Pane** (Right Sidebar) employs adaptive rendering logic based on the project's complexity. It renders the story outline in two modes determined by the `outlineGridThreshold` (20 chapters) [internal/entry/tui/panels_outline.go:15-23]().

1.  **List Mode (`renderOutlineList`):** Used for short-form novels (< 20 chapters). It features vertical chapter numbers and an "InProgress" (进行中) badge for the current chapter [internal/entry/tui/panels_outline.go:26-54]().
2.  **Grid Mode (`renderOutlineGrid`):** Used for long-form or layered novels. It uses a column-first layout (up to 4 columns) to maximize horizontal space, displaying status markers: Completed (●), In-Progress (▸), and Unstarted (○) [internal/entry/tui/panels_outline.go:60-112]().

If the project uses `Layered` planning, the pane also renders a `Compass` section indicating the "Endgame Direction" (终局方向) and "Next Volume" (下一卷) hints [internal/entry/tui/panels_outline.go:163-187]().

**Sources:** [internal/entry/tui/panels_outline.go:15-112](), [internal/entry/tui/panels_outline.go:163-187]()

## Streaming and 60FPS Flush

To maintain performance during high-speed LLM generation, the TUI uses a "dirty flag" buffering strategy to prevent excessive re-renders.

### The `streamDirty` Mechanism
The `observer` in the Host layer extracts content from tool arguments and thinking blocks [internal/host/observer.go:82-87](). As deltas arrive, the TUI model appends them to a buffer and sets a `streamDirty` flag. A tick loop (approx. 60FPS) flushes this buffer to the viewport only when the flag is true.

### Thinking Block Rendering
The UI renders "thinking" content (LLM reasoning) differently from "draft" content. 
- **Thinking Blocks:** Handled by `handleThinkingProgress` [internal/host/observer_tools.go:87]().
- **ThinkingSep:** A visual separator is used to demarcate reasoning from the generated novel text, ensuring the user can distinguish between the agent's internal logic and the output artifacts.

Title: Stream Data Flow
```mermaid
sequenceDiagram
    participant O as observer [internal/host/observer.go]
    participant M as TUI Model
    participant V as Stream Viewport

    O->>M: ProgressToolDelta / ProgressThinking
    Note over M: Update stream buffer
    Note over M: Set streamDirty = true
    
    loop 60FPS Tick
        M->>M: Check streamDirty
        alt isDirty == true
            M->>V: SetContent(renderStreamContent)
            M->>M: Reset streamDirty = false
        end
    end
```
**Sources:** [internal/host/observer.go:78-88](), [internal/host/observer_tools.go:19-22](), [internal/host/observer_tools.go:86-87]()

## The Warm Lipgloss Theme

The TUI uses a custom "warm book-like" color palette designed for long writing sessions, implemented via `lipgloss.AdaptiveColor` to support both Light and Dark terminal backgrounds [internal/entry/tui/theme.go:5-27]().

| Category | Color (Light/Dark) | Purpose |
| :--- | :--- | :--- |
| `colorAccent` | #b8860b / #e5b449 | Headings, highlights, and primary UI elements. |
| `colorAccent2`| #3d7a42 / #5fb8a3 | Architect agent markers and user intervention tags. |
| `colorRunning`| #6f8641 / #b5d075 | Active "RUNNING" status and successful tool execution. |
| `colorDim`    | #8a7e6b / #8a8175 | Borders, secondary metadata, and muted text. |
| `bodyTextColor`| #3d3529 / NoColor | Main narrative text and standard UI labels. |

**Sources:** [internal/entry/tui/theme.go:29-41](), [internal/entry/tui/theme.go:87-127]()

## Welcome Screen (renderWelcome)

When the application starts without an active project, it renders a specialized welcome screen [internal/entry/tui/panels.go:144-247]().

### Characteristics of the Welcome Screen:
-   **Feature Highlights:** Displays key capabilities like Multi-agent collaboration, Breakpoint recovery, and Real-time intervention [internal/entry/tui/panels.go:166-182]().
-   **Interactive Examples:** Provides prompt examples (e.g., "Write a 12-chapter urban mystery") to guide the user [internal/entry/tui/panels.go:192-203]().
-   **Import Hints:** If a project was interrupted during a multi-stage import, a recovery hint is displayed prominently [internal/entry/tui/panels.go:224-231]().
-   **Mode Indicator:** Shows whether the app is in "Quick Start" or "Co-Creation" mode, switchable via Tab [internal/entry/tui/panels.go:187-190]().

**Sources:** [internal/entry/tui/panels.go:144-247](), [internal/entry/tui/app.go:40-44]()

---

# Page: TUI Input and Commands

# TUI Input and Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/load.go
- internal/entry/startup/quick.go
- internal/entry/tui/command_help.go
- internal/entry/tui/command_palette.go
- internal/entry/tui/commands.go
- internal/entry/tui/input.go
- internal/entry/tui/model.go
- internal/entry/tui/model_update.go
- internal/entry/tui/panels_test.go
- internal/entry/tui/startup_test.go
- internal/store/summaries.go

</details>



The `ainovel-cli` TUI provides a sophisticated interaction layer that bridges the user's terminal to the underlying **Host Runtime**. It supports a rich command system, real-time feedback, and safety mechanisms for input handling.

## Overview

The TUI is built using the **Bubble Tea** (Model-View-Update) framework. Input handling is centralized in the `Model.Update` loop [internal/entry/tui/model_update.go:20-45](), which distinguishes between raw text input for the story and structured commands prefixed with `/`.

### Key Input Features
*   **Command Palette**: Real-time fuzzy searching and completion for slash commands [internal/entry/tui/command_palette.go:97-119]().
*   **Input History**: Navigation of previous entries via `KeyUp`/`KeyDown` [internal/entry/tui/model_update.go:234-251]().
*   **Bracketed Paste Defense**: A throttle mechanism that treats rapid `KeyEnter` events (interval < 50ms) as paste fragments, replacing them with spaces to prevent accidental command execution [internal/entry/tui/model_update.go:227-232]().
*   **Mouse Reporting Toggle**: `Ctrl+R` allows users to toggle terminal mouse reporting (`tea.DisableMouse` vs `tea.EnableMouseCellMotion`) to facilitate native text selection and copying [internal/entry/tui/model_update.go:110-121]().

## Command System Implementation

Commands are defined using the `slashCommandSpec` struct, which encapsulates metadata, execution logic, and state requirements [internal/entry/tui/commands.go:14-24]().

### Command Registry and Parsing
The system uses a central registry to manage available commands. Parsing occurs by identifying the `/` prefix and splitting the input into a command name and arguments [internal/entry/tui/commands.go:31-41]().

| Field | Description |
| :--- | :--- |
| `Name` | The primary identifier (e.g., `diag`). |
| `Aliases` | Alternative names (e.g., `plan` for `cocreate`) [internal/entry/tui/commands.go:229-229](). |
| `NeedsIdle` | If true, the command cannot run while the Host is actively generating [internal/entry/tui/commands.go:22-22](). |
| `AutoExecute` | Determines if the command executes immediately upon selection from the palette [internal/entry/tui/commands.go:20-20](). |

### Command Palette (Fuzzy Search)
As the user types a `/` prefix, the TUI calculates scores for all registered commands based on name, alias, and description matches [internal/entry/tui/command_palette.go:23-51]().

**Command Search Data Flow**
```mermaid
graph TD
    User["User Input"] -->|"/di"| Parser["parseSlashCommand"]
    Parser -->|Query: 'di'| Scorer["scoreCommandItem"]
    Scorer -->|Fuzzy Match| Registry["commandRegistryInstance"]
    Registry -->|Sorted Results| Palette["renderCommandPalette"]
    Palette -->|View| Terminal["Terminal Output"]
    
    subgraph "Scoring Logic [internal/entry/tui/command_palette.go]"
        Exact["Exact Name: 1200"]
        Alias["Alias Match: 1100"]
        Prefix["Prefix Match: 900"]
        Desc["Desc Match: 420"]
    end
```
Sources: `[internal/entry/tui/command_palette.go:23-51]()`, `[internal/entry/tui/commands.go:31-41]()`, `[internal/entry/tui/command_palette.go:97-119]()`

## Core Command Implementations

### 1. Diagnostics (`/diag`)
Triggers the diagnostic engine to analyze the current project's health. It opens a modal report view and executes background analysis [internal/entry/tui/commands.go:110-121]().
*   **Implementation**: Creates a `newReportState` and issues a `loadReport` command to the runtime [internal/entry/tui/commands.go:116-119]().

### 2. Style Simulation (`/simulate`)
Scans the `./simulate` directory to generate a style profile. This involves extracting linguistic patterns via LLM and merging them into the project's style profile [internal/entry/tui/commands.go:240-252]().
*   **NeedsIdle**: This command requires the runtime to be idle [internal/entry/tui/commands.go:244-244]().

### 3. Model Configuration (`/model` and `/config`)
*   **`/model`**: Interactive UI to hot-swap models for specific roles (e.g., changing the `Writer` model) [internal/entry/tui/commands.go:70-91]().
*   **`/config`**: Advanced configuration for Providers and context window overrides [internal/entry/tui/commands.go:93-108]().

### 4. Import/Export
*   **`/import`**: Semantic import of external novels. It supports resuming interrupted imports and natural language "guides" for chapter splitting [internal/entry/tui/commands.go:189-208]().
*   **`/export`**: Renders completed chapters into formatted outputs.

### 5. Writing Control
*   **`/next`**: In manual review mode, releases the next chapter for generation [internal/entry/tui/commands.go:146-165]().
*   **`/reopen`**: Resumes a finished book to add new volumes or arcs [internal/entry/tui/commands.go:211-226]().

## Headless Mode

The headless mode provides a non-interactive execution path. It bypasses the Bubble Tea TUI and consumes events directly from the `host.Host` channels.

### Headless Execution Flow
```mermaid
sequenceDiagram
    participant CLI as Main Entry
    participant HL as headless.Run
    participant H as host.Host
    participant S as Store

    CLI->>HL: Options (Prompt, Stdin/Out)
    HL->>H: New(cfg, bundle)
    HL->>H: StartPrepared(prompt) OR Resume()
    
    loop Event Loop
        H-->>HL: <-Events()
        HL->>HL: writeEvent(stderr, ev)
        H-->>HL: <-Stream()
        HL->>HL: io.WriteString(stdout, delta)
    end
    
    H-->>HL: <-Done()
    HL->>S: diag.Export() (Auto-Diagnostics)
    HL->>CLI: Return error/nil
```
Sources: `[internal/entry/tui/model.go:54-54]()`, `[internal/entry/tui/model_update.go:40-42]()`

## Input Rendering and Metadata

The bottom input box (`renderInputBox`) displays the active prompt alongside real-time metadata about the session state in a unified status bar [internal/entry/tui/input.go:82-112]().

**Status Bar Metadata (`renderStatusBar`):**
*   **Model/Provider**: Current model identity with context window and thinking level (e.g., `test-model(200K,med)`) [internal/entry/tui/panels_test.go:60-72]().
*   **Tokens**: Cumulative input (`↑`) and output (`↓`) token counts.
*   **Cost**: Total USD spent vs the budget limit (e.g., `$0.31/$5.00`).
*   **Savings**: Estimated USD saved via caching or optimizations.
*   **Path**: The project output directory [internal/entry/tui/panels_test.go:71-71]().

### Input Highlighting
The TUI performs real-time highlighting of the command token (the first word if it starts with `/`) while preserving the terminal's native cursor and ANSI attributes [internal/entry/tui/input.go:15-29]().

| Feature | Key/Command | File Pointer |
| :--- | :--- | :--- |
| Clear Input | `Ctrl+U` | [internal/entry/tui/model_update.go:194-201]() |
| Clear Panels | `Ctrl+L` | [internal/entry/tui/model_update.go:191-193]() |
| Abort Runtime | `Esc` | [internal/entry/tui/model_update.go:181-184]() |
| Multiline Input | `Alt+Enter` | [internal/entry/tui/model.go:123-123]() |

Sources: `[internal/entry/tui/input.go:82-112]()`, `[internal/entry/tui/panels_test.go:60-76]()`, `[internal/entry/tui/model_update.go:172-233]()`, `[internal/entry/tui/command_palette.go:82-95]()`

---

# Page: Co-Creation Mode

# Co-Creation Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/entry/startup/cocreate.go
- internal/entry/tui/cocreate.go
- internal/host/cocreate.go
- internal/host/cocreate_stage.go
- internal/host/cocreate_stage_test.go

</details>



Co-Creation Mode is a specialized interaction layer designed to bridge the gap between vague user intent and the highly structured instructions required by the writing engine. It utilizes a conversational interface where the LLM acts as a planning assistant rather than a writer, helping the user refine the story's direction before or during the writing process.

### Purpose and Scope
Co-Creation Mode serves two primary use cases:
1.  **Cold-Start Co-Creation**: Starting a new project by clarifying high-level themes, characters, and plot points through dialogue until a comprehensive "Creation Directive" is formed [internal/host/cocreate.go:15-16]().
2.  **Stage Co-Creation**: Pausing an active writing session to re-evaluate the next arc or volume based on the current state of the story [internal/host/cocreate.go:29-35]().

---

### Lifecycle and Transitions

Co-Creation is integrated into the `Host` lifecycle as a mutually exclusive state. When active, the `cocreating` flag is set to `true`, blocking other operations like `ImportFrom`, `StartPrepared`, or `Resume` [internal/host/cocreate_stage_test.go:159-179]().

#### Lifecycle Diagram: TUI to Host
The following diagram illustrates how the TUI triggers co-creation transitions within the `internal/host/host.go` runtime and how the `cocreateState` in the TUI interacts with the `Host`.

```mermaid
sequenceDiagram
    participant U as User (internal/entry/tui)
    participant H as Host (internal/host/host.go)
    participant S as Store (internal/store/store.go)
    participant L as LLM (Co-Create Agent)

    U->>H: PauseForCoCreate() [internal/host/cocreate_stage.go]
    H->>H: Set cocreating = true
    Note over H: Blocks Start/Resume/Import via acquireExclusive()
    
    rect rgb(240, 240, 240)
    Note right of H: Co-Creation Loop
    H->>S: buildStoryStateSummary(Store)
    S-->>H: Story State (Progress, Compass, Summaries)
    H->>L: coCreateStream(sysPrompt + Summary)
    L-->>U: XML Response (reply, draft, ready, suggestions)
    end

    U->>H: ResumeFromCoCreate(final_draft)
    H->>H: Set cocreating = false
    H->>H: Continue(final_draft)
```
**Sources:** [internal/host/cocreate_stage_test.go:17-36](), [internal/host/cocreate_stage.go:10-14](), [internal/entry/tui/cocreate.go:113-119](), [internal/host/cocreate_stage_test.go:93-140]()

---

### The XML Protocol

To ensure robust parsing and structured data flow, the Co-Creation assistant must respond using a strict XML protocol. This allows the UI to separate natural conversation from the underlying markdown draft and UI suggestions [internal/host/cocreate.go:18-27]().

| Tag | Purpose | UI Treatment |
| :--- | :--- | :--- |
| `<reply>` | Natural language response to the user. | Displayed in the left conversation panel [internal/entry/tui/cocreate.go:237](). |
| `<draft>` | The cumulative Markdown directive/brief. | Rendered in the right "Creation Directive" panel [internal/entry/tui/cocreate.go:275](). |
| `<ready>` | Boolean (`true`/`false`) indicating if info is sufficient. | Enables the "Start Writing" (Ctrl+S) action [internal/entry/tui/cocreate.go:54-58](). |
| `<suggestions>` | 1-3 short strings of suggested user inputs. | Rendered as clickable/selectable pills above the input box [internal/entry/tui/cocreate.go:258-262](). |

**Implementation Details:**
- **Streaming**: The `coCreateStream` function handles partial XML parsing during the stream to provide a "Reply Preview" while the model is still generating the draft [internal/host/cocreate.go:147-152]().
- **Fallback**: If the LLM fails to provide tags, the entire response is treated as a `<reply>` to prevent UI crashes [internal/host/cocreate.go:219-222]().
- **Logging**: Every round is logged to `meta/sessions/cocreate.jsonl` via `sessions.LogCoCreate` for debugging [internal/host/cocreate.go:112-132]().

**Sources:** [internal/host/cocreate.go:71-85](), [internal/host/cocreate.go:50-69](), [internal/entry/tui/cocreate.go:237-278]()

---

### Story State Summary Assembly

In **Stage Co-Creation**, the system must inform the LLM about the "current state of the world" so that suggestions remain consistent with already written chapters. The `buildStoryStateSummary` function aggregates high-level metadata from the `Store` [internal/host/cocreate_stage.go:14-116]().

| Data Source | Extracted Entities | Logic |
| :--- | :--- | :--- |
| `ProgressStore` | Book name, chapter count, word count, current volume/arc. | Provides basic context of where the story is [internal/host/cocreate_stage.go:32-50](). |
| `OutlineStore` | `StoryCompass` (Ending direction, scale, open threads). | Informs the LLM of the long-term plan [internal/host/cocreate_stage.go:52-64](). |
| `SummariesStore` | Most recent Volume Summary. | Gives a narrative recap of the immediate past [internal/host/cocreate_stage.go:67-72](). |
| `CharactersStore` | Names and roles of "Core" or "Important" characters. | Limits to top 8 characters to save context [internal/host/cocreate_stage.go:75-95](). |
| `WorldStore` | Active foreshadowing entries. | Lists up to 6 unresolved plot points [internal/host/cocreate_stage.go:98-109](). |

**Sources:** [internal/host/cocreate_stage.go:14-116](), [internal/host/cocreate_stage_test.go:193-226]()

---

### Split-View Modal UI

The TUI implements a dual-column layout for Co-Creation, defined in `internal/entry/tui/cocreate.go`.

#### UI Component Architecture
The layout is split approximately 58/42 between the conversation and the directive draft [internal/entry/tui/cocreate.go:224-235]().

```mermaid
graph TD
    subgraph "Co-Creation Modal UI [internal/entry/tui/cocreate.go]"
        direction LR
        subgraph "Left Column (Conversation)"
            A["convVP (viewport.Model)"] --> B["renderCoCreateSuggestions"]
            B --> C["inputBox (Textarea)"]
        end
        subgraph "Right Column (Draft)"
            D["promptVP (viewport.Model)"]
        end
    end
    
    A ---|"internal/entry/tui/cocreate.go:79"| LeftContainer
    D ---|"internal/entry/tui/cocreate.go:80"| RightContainer
    C ---|"internal/entry/tui/cocreate.go:250-256"| InputLogic
```

**Key UI Behaviors:**
- **Focus Toggling**: Users can use `Tab` to switch `focusPrompt` between the `convVP` (left) and `promptVP` (right) to scroll through long drafts [internal/entry/tui/cocreate.go:83-86]().
- **Streaming State**: The `cocreateState` tracks `awaiting` (spinner active) and `convFollow` (auto-scroll to bottom as AI speaks) [internal/entry/tui/cocreate.go:71-86]().
- **Suggestions**: Pressing number keys calls `appendSuggestion` to inject suggestions from the `<suggestions>` tag directly into the textarea [internal/entry/tui/cocreate.go:162-186]().

**Sources:** [internal/entry/tui/cocreate.go:71-102](), [internal/entry/tui/cocreate.go:224-280]()

---

### Implementation Classes

#### `CoCreateSession`
Located in `internal/entry/startup/cocreate.go`, this struct manages the non-UI state of the co-creation process, including message history and the accumulated draft [internal/entry/startup/cocreate.go:11-18]().
- `ApplyReply(host.CoCreateReply)`: Updates the session with a parsed LLM response, ensuring the `<draft>` is preserved even if a later turn fails to include it (downward compatibility) [internal/entry/startup/cocreate.go:35-60]().
- `ApplyDelta(kind, text)`: Receives streaming chunks for both "thinking" and "reply" channels [internal/entry/startup/cocreate.go:78-89]().
- `BuildPrompt()`: Finalizes the co-creation and produces the final Markdown string for the writing engine [internal/entry/startup/cocreate.go:137-142]().

#### `cocreateState`
Located in `internal/entry/tui/cocreate.go`, this struct bridges the TUI `viewport.Model` components with the underlying `CoCreateSession` [internal/entry/tui/cocreate.go:71-86](). It manages UI-specific flags like `convFollow` and `focusPrompt` [internal/entry/tui/cocreate.go:81-85]().

**Sources:** [internal/entry/startup/cocreate.go:11-60](), [internal/host/cocreate.go:212-228](), [internal/entry/tui/cocreate.go:71-102]()

---

# Page: Import, Export, and Simulation

# Import, Export, and Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/prompts/simulation-merge.md
- assets/prompts/simulation-source.md
- docs/import-pipeline.md
- internal/entry/tui/export.go
- internal/entry/tui/import.go
- internal/host/exp/epub.go
- internal/host/exp/epub_test.go
- internal/host/exp/exporter.go
- internal/host/exp/exporter_test.go
- internal/host/exp/txt.go
- internal/host/exp/txt_test.go
- internal/host/exp/types.go
- internal/host/imp/runner.go
- internal/host/imp/runner_test.go
- internal/host/sim/import.go
- internal/host/sim/runner.go

</details>



This section covers the three horizontal capabilities of `ainovel-cli` that operate outside the primary writing loop. These features allow users to bring existing content into the engine, package completed works for distribution, and refine the AI's writing style through imitation.

```mermaid
graph TD
    subgraph "External Files"
        RawTXT["Raw .txt Novel"]
        RefFiles["Style Reference .txt"]
    end

    subgraph "ainovel-cli Horizontal Layer"
        direction TB
        Importer["internal/host/imp.Run"]
        Exporter["internal/host/exp.Run"]
        Simulator["/simulate Command"]
    end

    subgraph "Code Entity Space (Store)"
        ProgressStore["ProgressStore"]
        DraftsStore["DraftsStore"]
        SimStore["SimulationStore"]
        Foundation["Foundation (Outline/Chars)"]
    end

    RawTXT -->|"/import"| Importer
    Importer -->|Publish Foundation| Foundation
    Importer -->|CommitChapter| DraftsStore
    Importer -->|MarkChapterComplete| ProgressStore

    DraftsStore --> Exporter
    ProgressStore --> Exporter
    Exporter -->|"/export"| FinalBook["Final .txt / .epub"]

    RefFiles -->|scanSources| Simulator
    Simulator -->|SHA256 Fingerprint| SimStore
    SimStore -->|Style Injection| WriterAgent["Writer Agent"]

    %% Sources: [internal/host/imp/runner.go:154-183](), [internal/host/exp/exporter.go:22-58](), [internal/entry/tui/import.go:17-37]()
```

## 7.1 Novel Import
The Import system allows users to migrate existing novels into the `ainovel-cli` ecosystem. Unlike a simple file copy, it is a **multi-stage semantic compilation pipeline** [docs/import-pipeline.md:11-14]() that uses LLMs to reconstruct narrative metadata from raw text.

*   **Semantic Segmentation**: Instead of fragile regex, it uses LLM-based boundary identification to detect chapters, volumes, and front-matter, ensuring full text coverage without silent loss [docs/import-pipeline.md:18-20]().
*   **LLM-Based Foundation**: The engine performs "reverse-engineering" to extract the premise, characters, and world rules using the `import-foundation.md` and `import-chapter-analyzer.md` prompts [internal/host/imp/runner.go:28-33]().
*   **Four-Stage Pipeline**: The process flows through `Ingesting` (file snapshot), `Segmenting` (boundary detection), `Analyzing` (fact extraction), and `Synthesizing` (foundation assembly) [internal/entry/tui/import.go:66-98]().
*   **TUI Modal**: Progress is tracked via a dedicated TUI modal that supports user confirmation (`y`) for high-risk semantic boundaries [internal/entry/tui/import.go:178-182]().

For details, see [Novel Import](#7.1).

## 7.2 Novel Export
The Export system assembles completed chapters into a reader-ready format. It operates as a synchronous pipeline that sanitizes internal drafting artifacts into a clean presentation.

| Feature | Description | Code Entity |
| :--- | :--- | :--- |
| **Format Support** | Supports plain TXT and standard EPUB 3 containers. | `exp.Format` [internal/host/exp/types.go:14-19]() |
| **Sanitization** | Removes internal ATX headers (e.g., `# 第 1 章`) to prevent title duplication. | `stripChapterTitleHeader` [internal/host/exp/txt.go:70-79]() |
| **Volume Injection** | Injects volume headers (e.g., `第 1 卷 起源`) for projects with layered outlines. | `renderTXT` [internal/host/exp/txt.go:113-120]() |
| **Atomic Persistence** | Uses a temp-and-rename pattern to ensure file integrity. | `atomicWrite` [internal/host/exp/exporter.go:176-203]() |

For details, see [Novel Export](#7.2).

## 7.3 Style Simulation
Style Simulation allows the engine to imitate specific writing styles by analyzing reference texts, triggered via the `/simulate` command.

*   **Incremental Scanning**: The system traverses reference directories, using SHA256 fingerprints to avoid re-processing unchanged files.
*   **Style Extraction**: Uses the `simulation-source.md` prompt to extract linguistic patterns, pacing, and descriptive habits into a structured profile.
*   **Profile Merging**: When multiple sources are provided, the engine uses `simulation-merge.md` to create a cohesive style guide.
*   **Persistence**: Profiles are stored in the `SimulationStore`, which the `Writer` agent references during chapter drafting.

For details, see [Style Simulation](#7.3).

## Data Flow: From Raw Text to Engine State

The following diagram bridges the gap between external "Natural Language" files and the internal "Code Entities" managed by the `Host`.

```mermaid
sequenceDiagram
    participant User
    participant TUI as internal/entry/tui
    participant Host as internal/host/host.go
    participant Imp as internal/host/imp/runner.go
    participant Store as internal/store/store.go

    User->>TUI: Execute /import <path>
    TUI->>Host: ImportFrom(ctx, opts)
    Host->>Imp: Run(ctx, deps, opts)
    activate Imp
    Note over Imp: Stage: Ingesting & Segmenting
    Imp->>Imp: Analyze boundaries (LLM)
    Imp-->>TUI: Send Event (AwaitingConfirmation)
    User->>TUI: Press 'y' (AcceptSegmentation)
    Imp->>Imp: Analyze Chapters & Synthesize Foundation
    Imp->>Store: Publish Foundation & Chapters
    Imp-->>TUI: Send Event{StageDone}
    deactivate Imp
    TUI->>User: Display "Import Complete"
    
    %% Sources: [internal/host/imp/runner.go:154-183](), [internal/entry/tui/import.go:178-190](), [docs/import-pipeline.md:192-202]()
```

**Sources:**
- `internal/host/imp/runner.go:1-183`
- `internal/host/exp/exporter.go:1-157`
- `internal/host/exp/types.go:1-58`
- `internal/entry/tui/import.go:1-202`
- `internal/host/exp/txt.go:1-137`
- `docs/import-pipeline.md:1-206`

---

# Page: Novel Import

# Novel Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/prompts/import-segment.md
- assets/prompts/import-synthesize.md
- docs/import-pipeline.md
- internal/entry/tui/import.go
- internal/entry/tui/import_test.go
- internal/host/imp/analyze.go
- internal/host/imp/analyze_test.go
- internal/host/imp/call.go
- internal/host/imp/call_test.go
- internal/host/imp/runner.go
- internal/host/imp/runner_test.go
- internal/host/imp/segment.go
- internal/host/imp/segment_test.go
- internal/host/imp/state.go
- internal/host/imp/state_test.go
- internal/host/imp/synthesize.go
- internal/host/imp/synthesize_test.go
- internal/host/imp/types.go
- internal/host/imp/workspace.go

</details>



The Novel Import system is a multi-stage **semantic compilation pipeline** designed to ingest external text files (TXT/MD) and reverse-engineer them into a structured `ainovel-cli` project. Unlike simple regex-based tools, it uses LLMs to understand narrative boundaries, extract characters, and synthesize a book's "Foundation" (premise, world rules, and compass) so that the AI can seamlessly continue writing the work.

## Overview of Import Pipeline

The import process is orchestrated by `imp.Runner` [internal/host/imp/runner.go:185-192](). It operates on a dedicated **Workspace** (`meta/import/`) to ensure that project state is only updated after successful validation, preventing corruption from partial imports [docs/import-pipeline.md:12-14]().

### The Five Import Actions
1.  **Ingest (`ActionIngest`)**: Decodes source text, normalizes line endings, and creates a workspace snapshot [internal/host/imp/state.go:15-15]().
2.  **Segment (`ActionSegment`)**: LLM-driven boundary identification to split text into chapters, groups, and front/back matter [internal/host/imp/state.go:16-16]().
3.  **Analyze (`ActionAnalyze`)**: A per-chapter loop (processed in batches) to extract plot facts, character developments, and world-state updates [internal/host/imp/state.go:18-18]().
4.  **Synthesize (`ActionSynthesize`)**: LLM aggregates per-chapter facts into a global `BookSynthesis` (Foundation) [internal/host/imp/state.go:19-19]().
5.  **Publish (`ActionPublish`)**: Final atomic persistence of Foundation and chapters to the formal `store.Store` [internal/host/imp/state.go:21-21]().

### Data Flow and Architecture

```mermaid
graph TD
    Source["External TXT/MD"] --> Ingest["imp.Ingest()"]
    Ingest --> Workspace["meta/import/ (Workspace)"]
    
    subgraph "Semantic Pipeline"
        Workspace --> Segment["ActionSegment (LLM)"]
        Segment --> Confirm{"User Confirmation"}
        Confirm --> Analyze["ActionAnalyze (LLM Batch)"]
        Analyze --> Synthesize["ActionSynthesize (LLM)"]
    end
    
    Synthesize --> Publish["ActionPublish"]
    Publish --> Store["store.Store (Formal Project)"]

    subgraph "Code Entities"
        Runner["imp.runner"]
        WorkspaceObj["imp.Workspace"]
        NextAction["imp.NextAction()"]
    end

    Runner -- "Drives" --> NextAction
    NextAction -- "Checks" --> WorkspaceObj
```
**Sources:** [internal/host/imp/runner.go:154-183](), [internal/host/imp/state.go:40-62](), [docs/import-pipeline.md:112-128]()

---

## 1. Workspace and State Persistence

The system uses a "Fact-based Recovery" model. It does not store a "current stage" variable; instead, `imp.NextAction` inspects the workspace for specific artifacts and determines the next step based on what is missing or invalid [internal/host/imp/state.go:40-62]().

### Artifact Integrity
Every semantic product is stored as an `Artifact[T]`, which includes an `InputDigest` [internal/host/imp/workspace.go:25-29]().
- **InputDigest**: A SHA256 hash of all inputs (source text, user guidance, prompt versions) used to generate the artifact [internal/host/imp/state.go:78-79]().
- **Invalidation**: If a user changes the `--guide` or the source file, the `InputDigest` will mismatch, naturally triggering a re-run of that stage and all downstream stages [internal/host/imp/state.go:107-109]().

### Core Workspace Files
| File | Purpose |
| :--- | :--- |
| `manifest.json` | Source metadata (encoding, original SHA256) [internal/host/imp/workspace.go:33-41](). |
| `intent.json` | User-provided flags like `--yes` or `--continue` [internal/host/imp/workspace.go:44-49](). |
| `source.txt` | The normalized UTF-8 snapshot of the source text [internal/host/imp/workspace.go:55-55](). |
| `segmentation.json` | The LLM-identified chapter/volume boundaries [internal/host/imp/workspace.go:57-57](). |
| `analyses/` | Directory containing JSON artifacts for each chapter's facts [internal/host/imp/workspace.go:61-61](). |

**Sources:** [internal/host/imp/workspace.go:1-65](), [internal/host/imp/state.go:1-80]()

---

## 2. LLM-Driven Segmentation

Segmentation is performed by the `ActionSegment` step, using the `import-segment.md` prompt. Unlike static regex, this allows the system to handle non-standard titles and mixed layouts.

### Boundary Identification
The LLM returns `BoundaryDecision` objects identifying `unit_id` (line numbers) and `kind` (chapter, group, front_matter, back_matter) [internal/host/imp/segment.go:13-21]().

### Code-Side Validation (The "Go Guard")
While the LLM identifies boundaries, the Go runtime enforces structural invariants in `resolveSegmentation` [internal/host/imp/segment.go:67-196]():
- **Full Coverage**: Every non-empty byte of the source must belong to a span. If the LLM misses the start, Go injects a `front_matter` span [internal/host/imp/segment.go:124-128]().
- **Empty Chapter Handling**: If a chapter title is found but the body is empty (e.g., "Locked Chapter" placeholders), it is merged into the previous span to prevent writing failures [internal/host/imp/segment.go:160-169]().
- **Ordering**: LLM-returned boundaries are sorted by byte position to fix any model-induced hallucinations in sequence [internal/host/imp/segment.go:104-104]().

**Sources:** [internal/host/imp/segment.go:1-200](), [assets/prompts/import-segment.md:1-27]()

---

## 3. TUI Import Modal and User Interaction

The TUI provides a modal view (`importState`) to track the pipeline's progress in real-time.

### TUI Lifecycle
- **Modal Entry**: Triggered by the `/import` command. It initializes a `viewport` for logs and a progress bar [internal/entry/tui/import.go:58-72]().
- **Event Streaming**: The `imp.Runner` sends `Event` objects through a channel. The TUI appends these to `s.history` [internal/entry/tui/import.go:74-94]().
- **Coalescing**: To keep the UI clean, consecutive retry attempts with the same `Key` update the same line in the log instead of flooding it [internal/entry/tui/import.go:85-87]().

### Confirmation Gate
For safety, the import pauses at `StageAwaitingConfirmation` unless `--yes` (AutoConfirm) is used.
- **Notes**: If the Go validation logic had to make "best-guess" fixes (like merging empty chapters), it records `Notes`.
- **User Action**: The TUI displays these notes and requires a `y` keypress (`AcceptSegmentation`) to proceed [internal/entry/tui/import.go:178-181](), [internal/host/imp/runner_test.go:180-193]().

```mermaid
sequenceDiagram
    participant U as User
    participant T as TUI (Model)
    participant R as imp.Runner
    participant W as Workspace

    U->>T: "/import book.txt --guide='Split at Vol markers'"
    T->>R: Run(ctx, deps, opts)
    R->>W: Write source.txt & guidance.txt
    R->>R: LLM Segmenting...
    R-->>T: Event (StageAwaitingConfirmation)
    T->>U: Display Chapter List + Notes
    U->>T: Press 'y'
    T->>R: AcceptSegmentation = true
    R->>W: Write confirmation.json
    R->>R: Proceed to ActionAnalyze
```

**Sources:** [internal/entry/tui/import.go:17-100](), [internal/entry/tui/import.go:171-202](), [internal/host/imp/types.go:11-20]()

---

## 4. Analysis and Synthesis

### Batch Analysis
`ActionAnalyze` processes chapters in batches to optimize token usage while maintaining narrative continuity. It uses `import-chapter-analyzer.md` to extract:
- **Plot Summary** and **Key Events**.
- **Character Appearances** and **World State Changes**.
- **Foreshadowing**: Links new events to existing plot threads [internal/host/imp/analyze.go]().

### Global Synthesis
`ActionSynthesize` uses `import-synthesize.md` to aggregate all chapter analyses into a `BookSynthesis`. This includes:
- **Premise** and **Main Characters**.
- **World Rules**.
- **Story Compass**: Determining if the story is "Open" (ongoing) or "Closed" (finished) [internal/host/imp/synthesize.go]().
- **Uncertain State**: If the LLM cannot determine the story status, the import pauses for the user to specify `--story=open|closed` [internal/host/imp/state.go:57-58]().

**Sources:** [internal/host/imp/state.go:27-62](), [docs/import-pipeline.md:207-226](), [internal/host/imp/runner.go:119-122]()

---

# Page: Novel Export

# Novel Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/entry/tui/export.go
- internal/host/exp/epub.go
- internal/host/exp/epub_test.go
- internal/host/exp/exporter.go
- internal/host/exp/exporter_test.go
- internal/host/exp/txt.go
- internal/host/exp/txt_test.go
- internal/host/exp/types.go

</details>



The Novel Export system is a horizontal capability in `ainovel-cli` responsible for transforming internal project artifacts (completed chapters, outlines, and volume structures) into reader-facing formats. It operates as a pure local I/O pipeline, independent of LLM services, and is designed to run concurrently with the main writing loop [internal/host/exp/types.go:1-7]().

## Pipeline Overview

The export process is encapsulated in the `exp.Run` function [internal/host/exp/exporter.go:22](). It follows a strictly defined sequence of operations to resolve chapter ranges, fetch content, and render the final document.

### 1. Resolution and Validation
- **Format Inference**: If no format is specified, it is inferred from the file extension via `inferFormat` (defaulting to `.txt`) [internal/host/exp/exporter.go:30-36](), [internal/host/exp/exporter.go:160-172]().
- **Progress Loading**: The system loads `ProgressStore` to identify `CompletedChapters` [internal/host/exp/exporter.go:41-47]().
- **Range Resolution**: The `From` and `To` options are resolved against the project's maximum chapter count [internal/host/exp/exporter.go:65-75]().
- **Content Retrieval**: The system fetches chapter bodies from `DraftsStore` via `LoadChapterText`. If a chapter is marked complete in progress but missing or empty on the filesystem, an error is returned to maintain data integrity [internal/host/exp/exporter.go:90-99]().

### 2. Structural Indexing
The system builds two primary indices to guide rendering:
- **Title Index**: A mapping of chapter numbers to their titles. It first pulls from `OutlineStore` [internal/host/exp/txt.go:14-22]() and then overrides with the actual committed titles from `SummariesStore` for completed chapters [internal/host/exp/exporter.go:121-129]().
- **Location Index**: If the project uses a layered outline, `buildLocations` maps chapters to their parent Volumes to facilitate header injection [internal/host/exp/txt.go:36-57]().

### 3. Sanitization (`stripChapterTitleHeader`)
To prevent redundant titles in the final output (since the exporter generates its own headers), the system sanitizes the start of every chapter body using `stripChapterTitleHeader` [internal/host/exp/txt.go:70-79](). It strips:
- Markdown headers matching the pattern `# 第N章` via `chapterHeaderRe` [internal/host/exp/txt.go:60]().
- ATX headers (`# Title`) where the text exactly matches the chapter title stored in the metadata [internal/host/exp/txt.go:81-90]().

### 4. Persistence (`atomicWrite`)
Exports use an `atomicWrite` pattern to prevent file corruption, similar to the main store's I/O but capable of writing outside the project directory [internal/host/exp/exporter.go:176-203]():
1. Create a `.tmp-*` file in the target directory [internal/host/exp/exporter.go:180]().
2. Write data and call `Sync()` to flush buffers to disk [internal/host/exp/exporter.go:195]().
3. Use `os.Rename` for an atomic swap to the final path [internal/host/exp/exporter.go:202]().

Sources: [internal/host/exp/exporter.go:22-203](), [internal/host/exp/txt.go:1-137]()

---

## Data Flow and Architecture

The following diagram illustrates how the `exp.Run` pipeline interacts with the `Store` layer and the `Options` provided by the user.

**Novel Export Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        OP["exp.Options"]
        DP["exp.Deps"]
    end

    subgraph "Code Entity Space: exp.Run Pipeline"
        direction TB
        LOAD["Store.Progress.Load()"]
        RES["Range Resolution"]
        FETCH["Store.Drafts.LoadChapterText()"]
        IDX["buildTitleIndex() / buildLocations()"]
        STRIP["stripChapterTitleHeader()"]
        RENDER{"Format Switch"}
        TXT["renderTXT()"]
        EPUB["renderEPUB()"]
        WRITE["atomicWrite()"]
    end

    OP --> RES
    DP --> LOAD
    LOAD --> RES
    RES --> FETCH
    FETCH --> STRIP
    IDX --> RENDER
    STRIP --> RENDER
    RENDER -->|FormatTXT| TXT
    RENDER -->|FormatEPUB| EPUB
    TXT --> WRITE
    EPUB --> WRITE
    WRITE --> RESULT["exp.Result"]
```
Sources: [internal/host/exp/exporter.go:22-157](), [internal/host/exp/txt.go:14-57](), [internal/host/exp/types.go:26-57]()

---

## Export Formats

### TXT (Plain Text)
The `renderTXT` function produces a clean, readable file. It excludes "backstage" metadata like the project `premise` (creation blueprint) and `arc` boundaries, focusing only on the reader experience [internal/host/exp/types.go:23-25]().

- **Volume Headers**: Injected using a double-line separator at the start of the first chapter of a volume [internal/host/exp/txt.go:115-119]().
- **Chapter Headers**: Formatted as `第 N 章  Title` [internal/host/exp/txt.go:122-127]().

### EPUB (Standard eBook)
The `renderEPUB` function assembles a standard EPUB 3 container (Zip + XHTML) [internal/host/exp/epub.go:15-84]().

| Component | Logic / Implementation |
| :--- | :--- |
| **Mimetype** | Must be the first entry in the ZIP and uncompressed (`zip.Store`) [internal/host/exp/epub.go:37-46](). |
| **Container** | `META-INF/container.xml` points to the OPF package [internal/host/exp/epub.go:107-113](). |
| **Manifest** | `OEBPS/content.opf` lists all XHTML chapters, metadata, and the spine order [internal/host/exp/epub.go:234-242](). |
| **Navigation** | `OEBPS/nav.xhtml` provides the EPUB 3 navigation TOC [internal/host/exp/epub.go:194-230](). |
| **Chapters** | Each chapter is an `.xhtml` file. Paragraphs are split by `splitParagraphs` and HTML-escaped [internal/host/exp/epub.go:124-152](). |
| **Styling** | `OEBPS/style.css` provides minimal serif typography and 2em text indents [internal/host/exp/epub.go:115-120](). |

Sources: [internal/host/exp/epub.go:1-242](), [internal/host/exp/txt.go:96-137]()

---

## TUI Integration

The `/export` command in the Terminal User Interface bridges user input to the `exp` package. It uses `startExport` to parse arguments and returns a `tea.Cmd` to execute the export in a background goroutine [internal/entry/tui/export.go:26-35]().

**Command to Code Mapping**
```mermaid
sequenceDiagram
    participant U as User (TUI)
    participant C as startExport (tui/export.go)
    participant H as host.Host.Export (host.go)
    participant R as exp.Run (exp/exporter.go)
    participant S as Store

    U->>C: "/export out.epub from=1 to=10 --overwrite"
    C->>C: parseExportArgs()
    C->>H: Invoke Export Method
    H->>R: Run(ctx, deps, opts)
    R->>S: Load Progress/Book/Drafts
    S-->>R: Artifact Data
    R->>R: renderEPUB() / renderTXT()
    R->>R: atomicWrite()
    R-->>U: exportDoneMsg (Result)
```
Sources: [internal/entry/tui/export.go:26-75](), [internal/host/exp/exporter.go:22-157]()

### Result and Skipped Chapters
The `exp.Result` struct summarizes the outcome [internal/host/exp/types.go:48-57](). If a user requests a range (e.g., `from=1 to=100`) but the novel is only partially completed, the system does not fail. It exports the available chapters and populates `Result.Skipped` with the missing chapter numbers [internal/host/exp/exporter.go:78-84](). The TUI then uses `formatExportSuccess` to display a summary to the user [internal/entry/tui/export.go:78-85]().

Sources:
- [internal/host/exp/exporter.go:22-203]()
- [internal/host/exp/types.go:1-57]()
- [internal/host/exp/txt.go:1-137]()
- [internal/host/exp/epub.go:1-242]()
- [internal/entry/tui/export.go:1-111]()

---

# Page: Style Simulation

# Style Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/prompts/simulation-merge.md
- assets/prompts/simulation-source.md
- internal/domain/simulation.go
- internal/domain/simulation_test.go
- internal/entry/tui/commands_simulation_test.go
- internal/host/sim/import.go
- internal/host/sim/import_test.go
- internal/host/sim/runner.go
- internal/host/sim/runner_test.go
- internal/host/sim/scanner.go
- internal/store/simulation.go
- internal/utils/textenc.go

</details>



The Style Simulation system allows `ainovel-cli` to extract structural, rhythmic, and stylistic patterns from a directory of reference texts. Unlike simple prompt engineering, this subsystem performs a multi-stage analysis: scanning a corpus, fingerprinting files for incremental updates, generating per-file reports via LLM, and synthesizing a unified **Style Profile**. This profile is then used to guide the creative agents (Coordinator, Architect, Writer, Editor) to maintain a specific "voice" throughout the project.

## Overview and Implementation

The simulation logic is triggered by the `/simulate` TUI command, which invokes the `sim.Run` pipeline [internal/host/sim/runner.go:19-21](). The process is managed outside the main writing loop; commands like `simulate` and `importsim` require the Host to be in an idle state [internal/entry/tui/commands_simulation_test.go:11-18]().

### Data Flow Architecture

The system transitions from raw files to a structured JSON profile through four distinct stages:

1.  **Scan**: Traverses the `simulate/` directory to identify `.txt`, `.md`, and `.markdown` files [internal/host/sim/scanner.go:41-50](), [internal/host/sim/scanner.go:90-97]().
2.  **Fingerprint**: Generates SHA256 hashes to detect changes and avoid redundant LLM calls [internal/host/sim/scanner.go:64-70]().
3.  **Analyze**: Uses `simulation-source.md` to extract "Writing Techniques" from individual files [assets/prompts/simulation-source.md:1-6]().
4.  **Synthesis**: Uses `simulation-merge.md` to combine individual reports into a global `SimulationSynthesis` [internal/host/sim/runner.go:113-122]().

### Code-to-Logic Mapping
The following diagram bridges the high-level simulation concepts to the Go entities that implement them.

**Style Simulation Entity Map**
```mermaid
graph TD
    subgraph "Filesystem Space"
        DIR["sourceDir (simulate/)"]
        RAW["Raw Text Files (.txt, .md)"]
    end

    subgraph "Code Entity Space (internal/host/sim)"
        SCAN["scanSources()"]
        ANAL["AnalyzeSource()"]
        MERGE["MergeSynthesis()"]
        RUN["Run() Pipeline"]
    end

    subgraph "Domain & Store (internal/domain)"
        PROF["SimulationProfile"]
        CORP["SimulationCorpusManifest"]
        REPT["SimulationSourceReport"]
        SSTORE["SimulationStore"]
    end

    DIR --> SCAN
    SCAN -->|scannedSource| ANAL
    ANAL -->|LLM + simulation-source.md| REPT
    REPT --> MERGE
    MERGE -->|LLM + simulation-merge.md| PROF
    PROF --> SSTORE
    RUN -.-> SCAN
    RUN -.-> ANAL
    RUN -.-> MERGE
```
Sources: [internal/host/sim/runner.go:37-86](), [internal/host/sim/scanner.go:24-40](), [internal/domain/simulation.go:15-22]()

---

## Core Components

### 1. Directory Traversal and Fingerprinting
The `scanSources` function performs a recursive walk of the provided directory [internal/host/sim/scanner.go:41-47](). For every supported file, it calculates a **Fingerprint**, which is a combination of the relative path and the SHA256 hash [internal/domain/simulation.go:130-132]().

*   **Encoding Handling**: The system uses `utils.DecodeText` to automatically detect and convert GBK/GB18030 encoded files to UTF-8 before analysis [internal/utils/textenc.go:14-21](). This prevents "garbage" input from polluting the style profile [internal/host/sim/scanner.go:75-77]().
*   **Deduplication**: The `pendingSources` function compares the current filesystem state against the `SimulationStore`. Only new or modified files (detected via fingerprint mismatch) are sent to the LLM [internal/host/sim/runner.go:150-166]().

### 2. Style Extraction (Analysis)
Individual files are processed by `AnalyzeSource`. The system sends the text to the LLM using the `simulation-source.md` system prompt [internal/host/sim/runner.go:92-101]().

*   **Prompt Strategy**: The prompt explicitly forbids "copy-pasting" or "summarizing the plot." Instead, it forces the LLM to identify "Reusable Techniques" and "Pacing Notes" [assets/prompts/simulation-source.md:1-6]().
*   **Structured Output**: Results are captured via `llmcontract.Execute` into the `SimulationSourceReport` struct [internal/host/sim/runner.go:125-148]().

### 3. SimulationStore and Persistence
The results are persisted in `meta/simulation_profile.json` via the `SimulationStore` [internal/store/simulation.go:13-35]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `Corpus` | `Manifest` | List of all files scanned with their SHA256 fingerprints [internal/domain/simulation.go:24-27](). |
| `SourceReports` | `[]Report` | Individual analysis results for every file in the corpus [internal/domain/simulation.go:38-53](). |
| `Synthesis` | `Synthesis` | The final "distilled" style profile used by agents [internal/domain/simulation.go:55-63](). |

**Incremental Update Logic**
```mermaid
sequenceDiagram
    participant U as User (/simulate)
    participant H as sim.Run
    participant S as SimulationStore
    participant L as LLM (Provider)

    U->>H: Start Simulation (dir)
    H->>S: Load() existing Profile
    H->>H: scanSources() + Fingerprint
    H->>H: Compare Fingerprints (pendingSources)
    loop For each pending source
        H->>L: AnalyzeSource(content)
        L-->>H: SimulationSourceReport (JSON)
    end
    H->>L: MergeSynthesis(all reports)
    L-->>H: SimulationSynthesis
    H->>S: Save(updated Profile)
    S-->>U: Done (X new, Y total)
```
Sources: [internal/host/sim/runner.go:49-88](), [internal/domain/simulation.go:130-132]()

---

## Data Structures

### SimulationProfile
The root container for all simulation data. It maintains a `Version` string (`simulation_profile.v1`) to ensure backward compatibility [internal/domain/simulation.go:10-22]().

### SimulationSynthesis
This is the "active" part of the profile injected into agent prompts. It is divided into several specialized dimensions:
*   **Style**: Narrative voice, sentence rhythm, prose texture, and perspective [internal/domain/simulation.go:65-72]().
*   **Lexicon**: Common words, signature phrases, and transition words [internal/domain/simulation.go:74-80]().
*   **RoleGuidance**: Specific instructions tailored for the Architect, Writer, and Editor agents [internal/domain/simulation.go:110-114]().

### CompactProfile
To save context window space, the `CompactSimulationProfile` function generates a reduced version of the profile [internal/domain/simulation.go:166-189](). It limits the number of source files listed (`maxCompactSimulationSourceFiles = 20`) and caps the number of items in style arrays (`maxCompactSimulationItems = 12`) [internal/domain/simulation.go:11-13]().

### Profile Import
The system supports merging existing profiles via the `/importsim` command. `ImportProfile` validates the schema and merges by fingerprint, skipping duplicates and updating the `Synthesis` using a nearest-wins strategy [internal/host/sim/import.go:16-49](), [internal/host/sim/import.go:79-135]().

Sources: [internal/domain/simulation.go:9-128](), [internal/domain/simulation.go:166-189](), [internal/host/sim/import.go:79-135]()

---

# Page: Rules Engine

# Rules Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/README.md
- assets/testdata/writer-golden.md
- docs/user-rules-runtime.md
- internal/arbiter/arbiter.go
- internal/diag/rules_flow.go
- internal/domain/review.go
- internal/domain/review_test.go
- internal/host/arbiter_model.go
- internal/host/arbiter_model_test.go
- internal/rules/loader.go
- internal/rules/loader_test.go
- internal/rules/types.go
- internal/store/chapter_records.go
- internal/tools/commit_validation.go
- internal/userrules/normalize.go
- internal/userrules/normalize_test.go

</details>



The Rules Engine is the system responsible for defining, loading, and enforcing both mechanical and semantic constraints on the narrative generation process. It operates as a "Policy" layer [internal/rules/types.go:1-12](), ensuring that the output aligns with user preferences, genre standards, and quality baselines.

## Three-Tier Hierarchy

The system employs a "nearest-wins" merge strategy across three distinct layers. This allows users to set global defaults while overriding them for specific projects.

| Layer | Path | Priority | Purpose |
| :--- | :--- | :--- | :--- |
| **Runtime** | `AddRuntimeRule` | Highest | User interventions during a run ("From now on..."). |
| **Project** | `./.ainovel/rules/*.md` | High | Book-specific rules and settings. |
| **Global** | `~/.ainovel/rules/*.md` | Medium | Reusable user preferences across all projects. |
| **Default** | `SystemDefaults()` | Lowest | Built-in anti-AI-tone baselines and mechanical defaults. |

Sources: [internal/rules/loader.go:64-65](), [internal/rules/types.go:17-34](), [docs/user-rules-runtime.md:208-220]()

### Loading and Merging Flow
The `rules.LoadOptions` defines the source directories [internal/rules/loader.go:11-17](). The `RawFileSources` function scans these directories for `.md` files, merging them by filename lexicographical order [internal/rules/loader.go:59-60]().

Title: Rule Normalization and Merging Sequence
```mermaid
sequenceDiagram
    participant H as Host
    participant N as userrules.Normalizer
    participant S as userrules.Service
    participant M as rules.Snapshot (Go)

    H->>S: PrepareUserRules(prompt, options)
    S->>N: Normalize(Source, Text)
    Note over N: LLM extracts Structured + Preferences
    N-->>S: Candidate{Structured, Preferences}
    
    S->>M: Merge(SystemDefaults, Candidates...)
    Note over M: Nearest-wins for Structured fields
    M-->>S: Final user_rules.json
    S->>H: Ready
```
Sources: [internal/rules/loader.go:86-100](), [docs/user-rules-runtime.md:7-19](), [internal/userrules/normalize.go:20-40]()

## Mechanical vs. Semantic Rules

The engine distinguishes between "Mechanical" rules (enforced by code) and "Semantic" rules (interpreted by the LLM).

### 1. Mechanical Rules (`Structured`)
These are strictly checked by the system during the `commit_chapter` tool execution. They are stored in the `structured` field of the rules snapshot [internal/rules/types.go:39-44]().

*   **`forbidden_chars`**: Triggers a `SeverityError` if specific characters appear [internal/rules/types.go:57-64]().
*   **`forbidden_phrases`**: Literal substring matching for banned AI clichés, also a `SeverityError` [internal/rules/types.go:58-64]().
*   **`fatigue_words`**: A map of `word -> threshold`. If a word appears more than the threshold, it triggers a `SeverityWarning` [internal/rules/types.go:43-64]().

### 2. Semantic Rules (`Preferences`)
These are qualitative rules (e.g., "protagonist should be cold and detached") that cannot be mechanically counted. They are passed as natural language to the `working_memory.user_rules.preferences` field for the **Writer** and **Editor** agents to follow [assets/testdata/writer-golden.md:56-62]().

Sources: [internal/rules/types.go:39-78](), [docs/user-rules-runtime.md:165-182](), [assets/testdata/writer-golden.md:52-55]()

## Violation Reporting at Commit Time

When the `Writer` calls `commit_chapter`, the tool executes mechanical validation. Violations are returned as `Violation` facts [internal/rules/types.go:72-78]().

Title: Rule Enforcement in Commit Pipeline
```mermaid
graph TD
    subgraph "Code Entity Space"
        CC["tools.CommitChapterTool"]
        US["userrules.Service"]
        RC["domain.ReviewEntry"]
    end

    subgraph "Natural Language Space"
        D["Draft Content"]
        V["Violation Facts"]
        ED["Editor Review Verdict"]
    end

    D --> CC
    CC -- "Check against structured rules" --> US
    US -- "Return []Violation" --> CC
    CC -- "Inject violations into episodic_memory" --> RC
    RC -- "LLM decides if violations require rewrite" --> ED
```
Sources: [internal/rules/types.go:67-71](), [internal/tools/commit_validation.go:10-15](), [assets/testdata/writer-golden.md:60-62]()

### Fatigue Words Deduplication
The `fatigue_words` logic uses a threshold-based counter. During the `Merge` phase, if multiple sources define the same word, the higher priority source (e.g., Project over Global) overrides the value [docs/user-rules-runtime.md:224-225](). In the `commit_chapter` phase, the actual count is compared against this limit to produce a `Violation` [internal/rules/types.go:72-78]().

## Semantic Normalization (Normalizer)

Because user rules are written in "plain language" [internal/rules/loader.go:46-56](), the system uses an `arbiter` called the `Normalizer` to convert Markdown/Text into the `Structured` schema [internal/userrules/normalize.go:20-25]().

*   **Conservative Elevation**: The LLM is instructed to only move rules to `Structured` if they are unambiguous and threshold-based. Vague requests like "use fewer metaphors" remain in `Preferences` [docs/user-rules-runtime.md:165-175]().
*   **Feedback Self-Healing**: If the LLM produces invalid JSON or violates the schema, the `llmcontract.Execute` wrapper provides the error back to the model for a correction attempt [internal/userrules/normalize_test.go:165-200]().
*   **Degraded Mode**: If normalization fails completely (e.g., network error or repeated bad JSON), the source is treated as raw text in `Preferences` with a `status: degraded` flag to ensure the writing process is not blocked [docs/user-rules-runtime.md:184-192]().

Sources: [internal/userrules/normalize.go:20-40](), [internal/arbiter/arbiter.go:32-57](), [docs/user-rules-runtime.md:131-163]()

---

# Page: Diagnostics and Observability

# Diagnostics and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/evaluation-system.md
- docs/observability.md
- docs/refactor-flow-driven.md
- internal/diag/diag.go
- internal/diag/export.go
- internal/diag/export_test.go
- internal/diag/planner.go
- internal/diag/planner_test.go
- internal/diag/redact.go
- internal/diag/rules_context.go
- internal/diag/rules_planning.go
- internal/diag/rules_quality.go
- internal/diag/runtime.go
- internal/diag/runtime_rules.go
- internal/diag/runtime_rules_test.go
- internal/diag/snapshot.go
- internal/diag/types.go
- internal/entry/tui/app.go
- internal/entry/tui/panels_activity.go
- internal/entry/tui/report.go
- internal/eval/case.go
- internal/eval/case_test.go
- internal/eval/collect.go
- internal/eval/collect_test.go
- internal/eval/eval.go
- internal/eval/eval_test.go
- internal/eval/grade.go
- internal/eval/grade_test.go
- internal/eval/report.go
- internal/eval/report_test.go
- internal/host/observer.go
- internal/host/observer_events.go
- internal/host/observer_stream.go
- internal/host/observer_test.go
- internal/host/observer_tools.go

</details>



Diagnostics and Observability in `ainovel-cli` provide a multi-layered framework for monitoring agent health, detecting behavioral loops, and auditing narrative consistency. The system adheres to the **Observer Discipline** principle: diagnostics should observe and report but never intervene in the Host's control flow [internal/diag/runtime_rules.go:16-18]().

## 1. The /diag Command and Analysis Pipeline

The `/diag` command triggers a full scan of the project's state and runtime logs. It builds a `Snapshot` of all persisted artifacts and runs them through a suite of `RuleFunc` detectors [internal/diag/diag.go:52-55]().

### Data Flow: From Store to Report
The pipeline follows a functional transformation: `Store` → `Snapshot` → `Report`.

1.  **Snapshot Loading**: `diag.Load` reads all JSON artifacts (Progress, Compass, Characters, etc.) from the `Store` into a read-only `Snapshot` [internal/diag/snapshot.go:37-42](). It distinguishes between "missing data" and "read errors" using the `LoadErrors` slice [internal/diag/snapshot.go:32-33]().
2.  **Rule Execution**: A collection of `allRules` (categorized into Flow, Quality, Planning, and Context) iterates over the snapshot [internal/diag/diag.go:27-50]().
3.  **Finding Aggregation**: Each rule returns a list of `Finding` objects containing severity levels (Critical, Warning, Info) and evidence [internal/diag/diag.go:56-71]().
4.  **Action Planning**: The `Report` includes a list of `Actions` (e.g., `AutoNone`, `AutoPause`) derived from the findings to suggest corrective measures [internal/diag/diag.go:77]().

### Diagnostic Pipeline Architecture
Title: Diagnostic Pipeline Data Flow
```mermaid
graph LR
    subgraph "Persistence Layer"
        A["Store"] --> B["meta/*.json"]
        A --> C["meta/sessions/*.jsonl"]
    end

    subgraph "internal/diag"
        B --> D["Load()"]
        D --> E["Snapshot"]
        E --> F["Analyze()"]
        G["allRules[]"] --> F
        F --> H["Report"]
    end

    subgraph "User Interface"
        H --> I["TUI /diag View"]
        H --> J["diag-export.md"]
    end
```
Sources: [internal/diag/diag.go:51-78](), [internal/diag/snapshot.go:37-42]()

---

## 2. Runtime Observability and Capture

While `Analyze` focuses on creative artifacts, `CaptureRuntime` focuses on the mechanical health of the LLM interactions. It extracts signals from session logs and the internal `checkpoints.jsonl` [internal/diag/runtime.go:80-87]().

### Key Metrics Collected
*   **StuckStep**: Detected by counting consecutive identical `scope.step` entries in the checkpoint log [internal/diag/runtime.go:90-108]().
*   **Repeats**: Aggregates tool calls and errors within a `repeatWindow` (last 150 events) to identify "Death Loops" without being triggered by long-running normal operations [internal/diag/runtime.go:21-25]().
*   **DupContent**: Tracks SHA256 hashes of generated text to detect if the model is repeating the same prose [internal/diag/runtime.go:213-230]().
*   **LogKinds**: Scans structural signals like `stream_idle` or `stop_guard` [internal/diag/runtime.go:259-260]().

### Runtime Signal Extraction
Title: Runtime Signal Extraction (Code Entity Space)
```mermaid
graph TD
    subgraph "internal/store"
        ST["Store"]
        CP["CheckpointStore"]
        SS["SessionStore"]
    end

    subgraph "internal/diag"
        CR["CaptureRuntime()"]
        RC["RuntimeCapture (Struct)"]
        AC["analyzeCheckpoints()"]
        CS["captureSessions()"]
        CL["captureLog()"]
    end

    ST --> CP
    ST --> SS
    CP --> AC
    SS --> CS
    CS --> RC
    AC --> RC
    CL --> RC
    RC --> RD["Diagnose()"]
```
Sources: [internal/diag/runtime.go:80-87](), [internal/diag/runtime.go:33-48]()

---

## 3. Behavioral Skeleton Redaction

To facilitate issue reporting without leaking private story content, the system uses a **Behavioral Skeleton** pipeline. It projects `agentcore.Message` objects into `SkelEvent` structures [internal/diag/redact.go:15-26]().

### Redaction Logic (`projectValue`)
The `projectValue` function [internal/diag/redact.go:104-131]() determines what to keep:
*   **Retained**: Structural tokens (numbers, booleans, or short ASCII identifiers like `"premise"`, `"writer"`, or `"7"`) [internal/diag/redact.go:118-122]().
*   **Redacted**: Any string containing Chinese characters, spaces, or exceeding 32 characters is replaced with `<redacted len=... sha=...>` [internal/diag/redact.go:123-130]().
*   **Hashed**: All text blocks are converted to short SHA256 fingerprints to allow loop detection while maintaining privacy [internal/diag/redact.go:155-159]().

Sources: [internal/diag/redact.go:104-131](), [internal/diag/redact.go:15-26]()

---

## 4. Runtime Rule Detectors

Three primary detectors monitor the `RuntimeCapture` for critical failures. These follow the "Observer Discipline" and never produce `Actions`, only `Findings` with `AutoNone` level [internal/diag/runtime_rules.go:16-19]().

| Detector | Rule ID | Threshold | Purpose |
| :--- | :--- | :--- | :--- |
| **RepeatedToolError** | `repeatedErrors` | 8 repeats | Detects when a model provides invalid arguments (e.g., string instead of int) or tool contract violations [internal/diag/runtime_rules.go:50-83](). |
| **StuckStep** | `stuckStep` | 8 repeats | Detects when the `CheckpointStore` fails to advance past a specific step, indicating a logic hang [internal/diag/runtime_rules.go:86-105](). |
| **StreamIdleStorm** | `streamIdleStorm`| 3 events | Detects frequent watchdog kills due to upstream providers not sending tokens (common with "Reasoning" models) [internal/diag/runtime_rules.go:108-124](). |

Sources: [internal/diag/runtime_rules.go:11-14](), [internal/diag/runtime_rules.go:21-25]()

---

## 5. The diag-export.md Format

The system automatically generates a `meta/diag-export.md` file whenever `/diag` is run or a headless run completes [internal/diag/export.go:15-21](). This file is designed for GitHub Issue reporting.

### Export Structure
1.  **Environment**: OS, Arch, Phase, Flow, and Model/Provider mappings [internal/diag/export.go:46-58]().
2.  **Runtime Findings**: Categorized errors (Critical/Warning) from the detectors [internal/diag/export.go:61-76]().
3.  **Raw Signals**: Aggregated repeat counts and log error distributions [internal/diag/export.go:79-119]().
4.  **Skeleton Tail**: The last 80 messages formatted as one-line behavioral summaries (e.g., `[coordinator/assistant] subagent{target: writer}`) [internal/diag/export.go:122-132](), [internal/diag/export.go:145-158]().
5.  **Redaction Audit**: Self-check count of redacted blocks to ensure zero prose leakage [internal/diag/export.go:135-139]().

Sources: [internal/diag/export.go:38-142](), [internal/diag/runtime.go:21-23]()

---

## 6. Host Observer and Event Streaming

The `observer` struct is the primary interface for TUI and logging updates [internal/host/observer.go:65](). It transforms low-level `agentcore.Event` signals into UI-friendly `Event` objects.

### Observer Logic
*   **Event Classification**: The `errorKind` function maps error messages to stable labels like `tool_validation`, `overloaded`, or `network` for filtering [internal/host/observer.go:23-45]().
*   **State Tracking**: The observer maintains `agentState` for all active agents, including turn counts and context window utilization snapshots [internal/host/observer.go:98-106]().
*   **Incremental Thinking**: Tracks thinking blocks via `lastThinkingByAgent` to emit only deltas to the TUI [internal/host/observer.go:79](), [internal/host/observer_events.go:41-58]().
*   **Tool Extraction**: Uses `agentExtractor` to selectively pull specific fields (like chapter content) from tool argument streams to display in the TUI stream panel [internal/host/observer.go:92-96](), [internal/host/observer_stream.go:13-64]().

### Event Flow (Code Entity Space)
Title: Host Observer Event Flow
```mermaid
graph TD
    subgraph "agentcore (Engine)"
        E["Event"]
        P["ProgressPayload"]
    end

    subgraph "internal/host"
        OBS["observer"]
        HTU["handleToolUpdate()"]
        HSD["handleSubagentDelta()"]
        PE["persistEvent()"]
        EV["Event (internal/host/types.go)"]
    end

    subgraph "Output"
        TUI["TUI Model"]
        RQ["RuntimeQueue (Store)"]
    end

    E --> HTU
    P --> HSD
    HTU --> EV
    HSD --> EV
    EV --> TUI
    EV --> PE
    PE --> RQ
```
Sources: [internal/host/observer.go:65-88](), [internal/host/observer_tools.go:14-154](), [internal/host/observer_stream.go:13-64]()

---

## 7. Diagnostic Thresholds

The diagnostic system uses calibrated thresholds to identify creative and mechanical anomalies [internal/diag/diag.go:12-24]().

| Metric | Threshold | Rule Implementation |
| :--- | :--- | :--- |
| **ChronicLowDimension** | < 70 score | `ChronicLowDimension` [internal/diag/diag.go:35]() |
| **ExcessiveRewrites** | > 50% rate | `ExcessiveRewrites` [internal/diag/diag.go:39]() |
| **CompassDrift** | > 15 chapters | `CompassDrift` [internal/diag/diag.go:43]() |
| **WordCountAnomaly** | < 40% or > 250% | `WordCountAnomaly` [internal/diag/diag.go:40]() |
| **HookWeakChain** | < 75 score (3+ ch) | `HookWeakChain` [internal/diag/diag.go:37]() |

Sources: [internal/diag/diag.go:12-24](), [internal/diag/diag.go:27-50]()

---

# Page: Assets and Reference Materials

# Assets and Reference Materials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/README.md
- assets/load.go
- assets/references/chapter-guide.md
- assets/references/chapter-template.md
- assets/references/quality-checklist.md
- assets/testdata/writer-golden.md
- docs/user-rules-runtime.md
- internal/entry/startup/quick.go
- internal/entry/tui/commands.go
- internal/entry/tui/panels_test.go
- internal/entry/tui/startup_test.go
- internal/store/summaries.go

</details>



The `assets/` bundle provides the static "knowledge base" and "instruction set" that fuels the creative process of `ainovel-cli`. Unlike the code in `internal/`, which defines the mechanical flow and tool execution, the assets define the aesthetic standards, genre-specific logic, and the core identity of the AI agents.

## Asset Bundle Architecture

The system uses Go's `embed` package to compile static files directly into the binary, ensuring portability [assets/load.go:15-26](). The `assets.Bundle` struct serves as the central registry for these resources [assets/load.go:48-53]().

### The Five Asset Directories

| Directory | Content Type | Primary Consumer | Loading Mechanism |
|:---|:---|:---|:---|
| `prompts/` | System prompts for agents (Writer, Editor, Architect) and task-specific runners (Import, Simulation). | `agents.BuildCoordinator` | `load.go:loadPrompts()` |
| `references/` | Genre-agnostic writing knowledge (templates, guides, checklists). | `tools.ContextTool` | `load.go:loadReferences()` |
| `rules/` | (Deprecated/Internal) Mechanical defaults like fatigue words and forbidden phrases. | `rules.SystemDefaults()` | `internal/rules/snapshot.go` |
| `styles/` | Genre-specific stylistic instructions (e.g., `wuxia.md`). | `Writer` Agent | `load.go:loadStyles()` |
| `references/genres/` | Specialized knowledge for specific genres (e.g., `style-references.md`, `arc-templates.md`). | `Writer` / `Editor` | `load.go:loadReferences()` |

**Sources:** [assets/README.md:5-11](), [assets/load.go:25-45](), [assets/load.go:138-174]()

---

## Loading and Consumption Flow

Assets are loaded via `assets.Load(style, opts)` [assets/load.go:79-86](). The system implements a three-tier override strategy for stylistic assets: **Built-in < Global (~/.ainovel/style) < Project-specific (outputDir/style)** [assets/load.go:109-121]().

### Data Flow Diagram: From Assets to LLM Context

This diagram illustrates how static assets are transformed into dynamic prompt segments.

"Asset-to-Context Mapping"
```mermaid
graph TD
    subgraph "Embedded Filesystem (embed.FS)"
        P["prompts/*.md"]
        R["references/*.md"]
        S["styles/*.md"]
        G["references/genres/"]
    end

    subgraph "Code Entity Space"
        LB["assets.Load(style, LoadOptions)"]
        BW["assets.BuildWriterPrompt"]
        TC["internal/tools/novel_context.go"]
    end

    subgraph "Natural Language Space (LLM Prompt)"
        SP["System Prompt ({{VOICE}} injected)"]
        RP["reference_pack (XML Envelope)"]
    end

    P --> LB
    S --> LB
    LB -- "Prompts.Writer" --> BW
    LB -- "Bundle.Voice (Merged)" --> BW
    BW -- "Replace {{VOICE}}" --> SP

    LB -- "Bundle.References" --> TC
    R --> LB
    G --> LB
    TC -- "Assemble reference_pack" --> RP
```
**Sources:** [assets/load.go:79-101](), [assets/load.go:156-174](), [assets/README.md:7-9]()

---

## The Five-Question Decision Guide

When adding new content, developers use this guide to determine placement:

1.  **Must this process be guaranteed?** → Code constraints (e.g., `internal/flow/router.go`, Tool Guards) [assets/README.md:15]().
2.  **Is this a decision/routing criterion?** → `internal/flow/router.go` for mechanical flow; `prompts/arbiter-*.md` for semantic judgment [assets/README.md:16]().
3.  **Is this an aesthetic or execution standard for a role?** → `prompts/<role>.md` [assets/README.md:17]().
4.  **Is this a mechanically enumerable rule?** → `internal/rules/snapshot.go` (SystemDefaults) or user rules in `.ainovel/rules/*.md` [assets/README.md:18]().
5.  **Is this writing knowledge or reference material?** → `references/` (requires updating `tools.References` and `load.go`) [assets/README.md:19]().

**Sources:** [assets/README.md:13-20]()

---

## Genre-Specific Reference Materials

When a `style` is configured (e.g., `fantasy`), the system loads specialized materials from `references/genres/<style>/` [assets/load.go:156-163]().

### Style References and Arc Templates
These are injected into the `reference_pack` to guide the model's creative output:
*   **Style References**: Genre-specific "Dos and Don'ts" (e.g., tone, pacing expectations) [assets/load.go:158-160]().
*   **Arc Templates**: Structural blueprints for narrative arcs (e.g., cultivation stages for Xuanhuan) [assets/load.go:161-163]().

**Sources:** [assets/load.go:156-172](), [assets/README.md:9]()

---

## Anti-AI-Tone Reference

The `anti-ai-tone.md` reference is a critical asset used by both the `Writer` and `Editor`. It defines semantic patterns that distinguish human-like writing from common LLM outputs.

### AI-Tone Detection Framework
The `Writer` is instructed to avoid these patterns, while the `Editor` uses them as review criteria:
*   **Structure**: Avoiding repetitive triple parallelism or "Life Lesson" chapter endings [assets/testdata/writer-golden.md:52-53]().
*   **Diction**: Filtering out "fatigue words" and vague connectors like "To some extent" or "Furthermore" [assets/references/quality-checklist.md:178-181]().
*   **Dialogue**: Ensuring distinct character voices rather than homogenized, polite AI speech [assets/references/quality-checklist.md:88-91]().

**Sources:** [assets/load.go:154](), [assets/testdata/writer-golden.md:52-54](), [assets/references/quality-checklist.md:178-191]()

---

## Implementation Details: Prompt Assembly

The `Writer` prompt is unique because it dynamically merges the protocol template with the `Voice` layer.

### Prompt Construction Process
1.  **Protocol Loading**: The base `writer.md` contains the `{{VOICE}}` placeholder [assets/load.go:31]().
2.  **Voice Merging**: The system merges built-in writing standards with global and project-level `voice.md` overrides [assets/load.go:109-121]().
3.  **Simulation Guidance**: If a style simulation is active, `WithSimulationGuidance` appends the extracted style profile to the end of the prompt [assets/load.go:198-200]().
4.  **Final Assembly**: `BuildWriterPrompt` performs the string replacement and appends the genre-specific `style` instructions [assets/load.go:95-101]().

"Natural Language to Code Association"
```mermaid
graph LR
    subgraph "Files (Natural Language Space)"
        W["prompts/writer.md"]
        V["voice.md"]
        S["styles/wuxia.md"]
    end

    subgraph "Entities (Code Space)"
        BP["assets.BuildWriterPrompt"]
        WS["agents.BuildCoordinator"]
        NC["internal/tools/novel_context.go"]
    end

    W -- "writerPrompt" --> BP
    V -- "voice" --> BP
    S -- "style" --> BP
    BP -- "assembled system prompt" --> WS
    WS -- "Injects references via" --> NC
```
**Sources:** [assets/load.go:95-101](), [assets/load.go:198-200](), [assets/testdata/writer-golden.md:52-58]()

---

# Page: Infrastructure and CI/CD

# Infrastructure and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .github/scripts/gen-changelog.sh
- .github/workflows/docker.yml
- .github/workflows/release.yml
- .goreleaser.yml
- Dockerfile
- docker-compose.yml
- evals/cases/smoke/architect_long.json
- evals/cases/smoke/architect_short.json
- evals/cases/smoke/writer_first_chapter.json
- internal/models/gen_models.go
- internal/models/models_generated.go
- internal/models/pricing.go
- internal/version/info.go
- internal/version/info_test.go
- internal/version/update.go
- internal/version/update_test.go

</details>



The `ainovel-cli` infrastructure is designed for cross-platform distribution, automated release cycles, and containerized deployment. It utilizes a modern Go toolchain, GitHub Actions for orchestration, and AI-summarized changelogs to maintain transparency for end-users.

## Release Pipeline

The release process is triggered by Git tags following the `v*` pattern [.github/workflows/release.yml:4-6](). The workflow automates binary compilation, changelog generation, and GitHub Release asset uploading.

### GitHub Actions Workflow
The `Release` workflow executes on `ubuntu-latest` and requires `contents: write` permissions to publish artifacts [.github/workflows/release.yml:8-13]().

1.  **Environment Setup**: Checks out the full history (`fetch-depth: 0`) and sets up a stable Go environment [.github/workflows/release.yml:15-23]().
2.  **AI Changelog Generation**: Executes `.github/scripts/gen-changelog.sh` to transform raw Git commits into user-friendly Markdown [.github/workflows/release.yml:25-30]().
3.  **GoReleaser**: Invokes the `goreleaser-action` to build binaries and create the release [.github/workflows/release.yml:32-41]().

### GoReleaser Configuration
The build process is managed by `.goreleaser.yml`, which targets multiple operating systems and architectures.

| Feature | Implementation Detail |
| :--- | :--- |
| **Platforms** | Linux, Darwin (macOS), Windows [.goreleaser.yml:19-22]() |
| **Architectures** | amd64 (x86_64), arm64 [.goreleaser.yml:23-25]() |
| **Build Flags** | `CGO_ENABLED=0`, stripped symbols (`-s -w`), version injection via `ldflags` [.goreleaser.yml:12-18]() |
| **Archives** | `tar.gz` for Unix, `zip` for Windows [.goreleaser.yml:31-36]() |

**Release Flow Diagram**
This diagram bridges the CI/CD configuration to the actual execution steps in the GitHub Actions environment.

```mermaid
graph TD
    subgraph "GitHub_Actions [release.yml]"
        "Push_Tag [v*]" --> "Checkout_Repo [actions/checkout]"
        "Checkout_Repo" --> "Gen_Changelog [gen-changelog.sh]"
        "Gen_Changelog" --> "Run_GoReleaser [goreleaser-action]"
    end

    subgraph "GoReleaser_Process [.goreleaser.yml]"
        "Run_GoReleaser" --> "Go_Mod_Tidy [hooks]"
        "Go_Mod_Tidy" --> "Build_Binaries [builds]"
        "Build_Binaries" --> "Archive_Assets [archives]"
        "Archive_Assets" --> "Calc_Checksums [checksum]"
        "Calc_Checksums" --> "Publish_GitHub [release]"
    end

    "Publish_GitHub" --> "GitHub_Release_Page"
```
Sources: [.github/workflows/release.yml:1-41](), [.goreleaser.yml:1-75]()

---

## AI Changelog Generation

The `gen-changelog.sh` script utilizes LLMs (Gemini, Anthropic, or OpenAI) to summarize technical commits into readable release notes [.github/scripts/gen-changelog.sh:1-9]().

### Summary Logic
- **Range Detection**: Automatically determines the range between the current tag and the previous tag [.github/scripts/gen-changelog.sh:11-20]().
- **Prompt Engineering**: The script provides a system prompt that instructs the AI to group changes into "New Features", "Bug Fixes", "Performance", and "Refactoring", while removing conventional commit prefixes like `feat:` or `fix:` [.github/scripts/gen-changelog.sh:30-42]().
- **API Fallback**: It attempts to use `GEMINI_API_KEY` first, followed by `ANTHROPIC_API_KEY`, then `OPENAI_API_KEY`. If no keys are present, it falls back to a raw commit list [.github/scripts/gen-changelog.sh:60-90]().

Sources: [.github/scripts/gen-changelog.sh:1-90]()

---

## Model Metadata Infrastructure

The system maintains a dynamic registry of LLM models and their pricing using a two-tier generation and refresh strategy.

### Build-time Generation
The `gen_models.go` script is used with `go generate` to pull a baseline of models from the OpenRouter API and generate `models_generated.go` [internal/models/gen_models.go:3-5]().
- **Stale Filtering**: Models older than 730 days (e.g., GPT-3.5, Llama 2) are excluded to reduce binary size and noise [internal/models/gen_models.go:25]().
- **Normalization**: OpenRouter vendor prefixes are mapped to internal provider names (e.g., `google` -> `gemini`) [internal/models/gen_models.go:29-42]().

### Runtime Refresh
The `StartPricingRefresh` function manages a background goroutine to update model pricing and context windows without restarting the application [internal/models/pricing.go:74-89]().
- **Caching**: Results are cached in `models-cache.json` with a 24-hour TTL [internal/models/pricing.go:18-20]().
- **Atomic Persistence**: Cache writes use a temporary file and `os.Rename` to prevent corruption during crashes [internal/models/pricing.go:122-136]().

Sources: [internal/models/gen_models.go:1-219](), [internal/models/pricing.go:1-227](), [internal/models/models_generated.go:1-48]()

---

## Self-Update Mechanism

The `Update` function in `internal/version/update.go` allows the binary to update itself on Unix-like systems [internal/version/update.go:44-47]().

1.  **Asset Selection**: The system detects the current `GOOS` and `GOARCH` to select the correct `.tar.gz` archive from GitHub [internal/version/update.go:166-186]().
2.  **Checksum Verification**: It downloads `ainovel-cli_checksums.txt` and verifies the SHA256 hash of the downloaded package before extraction [internal/version/update.go:218-250]().
3.  **Atomic Replacement**: The `replaceCurrentExecutable` function moves the new binary into place, ensuring the update is atomic [internal/version/update.go:99-103]().

Sources: [internal/version/update.go:1-250](), [internal/version/update_test.go:1-142]()

---

## Docker and Containerization

The project provides a multi-platform Docker environment for headless execution.

### Dockerfile
The `Dockerfile` uses a multi-stage build to minimize the final image size:
- **Builder Stage**: Uses `golang:1.25` with `CGO_ENABLED=0` to create a static binary [Dockerfile:1-18]().
- **Final Stage**: Uses `alpine:3.22` with `ca-certificates` and `tzdata` installed [Dockerfile:20-24]().
- **Entrypoint**: Directly executes `ainovel-cli` [Dockerfile:30]().

### Deployment
A `docker-compose.yml` is provided for local execution, mounting a `config` directory to `/root/.ainovel` and a `workspace` directory for novel data [docker-compose.yml:1-10]().

**Container and Build Entity Mapping**
This diagram bridges the source files to the containerized artifacts.

```mermaid
graph TD
    subgraph "Source_Files"
        "DF [Dockerfile]"
        "DC [docker-compose.yml]"
        "DI [.dockerignore]"
    end

    subgraph "Build_Steps"
        "DF" --> "Stage_Builder [golang:1.25]"
        "Stage_Builder" -- "go build" --> "Binary [ainovel-cli]"
        "Binary" --> "Stage_Final [alpine:3.22]"
    end

    subgraph "CI_Deployment [.github/workflows/docker.yml]"
        "Push_Tag" --> "Setup_Buildx"
        "Setup_Buildx" --> "Push_GHCR [ghcr.io/voocel/ainovel-cli]"
    end

    "Stage_Final" --> "Push_GHCR"
    "DC" -- "mounts" --> "Workspace [/workspace]"
```
Sources: [Dockerfile:1-30](), [docker-compose.yml:1-10](), [.github/workflows/docker.yml:1-43]()

---

## Automated Smoke Testing

The `evals/cases/smoke/` directory contains JSON-defined test cases used to verify the stability of the agent toolchain.

- **`architect_short.json`**: Verifies that the Architect can generate a premise, characters, and outline, then transition to the writing phase [evals/cases/smoke/architect_short.json:1-18]().
- **`writer_first_chapter.json`**: Ensures the Writer agent can complete a full `plan` -> `draft` -> `commit` cycle for a single chapter [evals/cases/smoke/writer_first_chapter.json:1-18]().

Sources: [evals/cases/smoke/architect_short.json:1-18](), [evals/cases/smoke/writer_first_chapter.json:1-18]()

---

# Page: Glossary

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