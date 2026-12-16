# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [docs/EXOREADME.md](docs/EXOREADME.md)
- [docs/RSI.md](docs/RSI.md)
- [docs/images/architecture-detailed.svg](docs/images/architecture-detailed.svg)
- [docs/images/architecture-overview.svg](docs/images/architecture-overview.svg)
- [docs/images/exo_playing.gif](docs/images/exo_playing.gif)
- [website/docs-src/index.md](website/docs-src/index.md)
- [website/index.html](website/index.html)

</details>



Exo is a systems approach to **Recursive Self-Improvement (RSI)**. It provides a minimal, durable kernel for AI agents that decouples the trusted infrastructure (state, security, and resources) from the evolving agent logic. Unlike traditional agent frameworks that conflate these concerns, Exo allows an agent to have full visibility into its own source code and runtime logs, enabling it to incrementally modify its own harness, tools, and policies safely.

## Design Philosophy

The project is built on two core pillars:

1.  **Recursive Self-Improvement (RSI):** True recursion requires a system to carry its own state forward safely. Exo provides the "runtime support" (event logs and sandboxes) to allow an agent to clone, rebuild, and modify itself without losing its identity or getting stuck in infinite loops [docs/RSI.md:13-46]().
2.  **Bitter Lesson Alignment:** Following the "Bitter Lesson," Exo assumes that general methods eventually outperform hand-engineered ones. By providing a minimal trusted substrate, Exo allows smarter future models to evolve every aspect of the system at runtime [README.md:38-40]().

## Two-Layer Architecture

Exo splits the agent into two distinct layers to ensure that self-modification does not lead to unrecoverable system failure [docs/EXOREADME.md:34-42]().

| Layer | Component | Responsibility | Mutability |
| :--- | :--- | :--- | :--- |
| **Substrate** | `exoharness` | Identity, append-only event log, artifacts, secrets, and sandbox lifecycle. | **Immutable** (Trusted) [website/docs-src/index.md:30-31]() |
| **Policy** | `executor` | Prompt assembly, model calls, tool dispatch, memory compaction, and turn loop. | **Mutable** (Agent-owned) [website/docs-src/index.md:32-33]() |

### System Process Relationship

The following diagram illustrates how the Rust substrate interacts with the swappable TypeScript executor and the isolated sandbox environment.

**Exo System Topology**
```mermaid
graph TD
    subgraph Host_Process ["Host (Rust Substrate)"]
        [Exo_CLI_Server] -- "manages" --> [Event_Log_SQLite]
        [Exo_CLI_Server] -- "manages" --> [Secret_Storage]
        [Exo_CLI_Server] -- "spawns" --> [TypeScriptExecutor]
    end

    subgraph Executor_Layer ["Executor Layer (Guest)"]
        [TypeScriptExecutor] -- "Turn Loop" --> [Harness_Logic]
        [Harness_Logic] -- "JSON-RPC / ProtocolClient" --> [Exo_CLI_Server]
    end

    subgraph Sandbox_Env ["Sandbox (Docker/Daytona)"]
        [Exo_CLI_Server] -- "ManagedSandboxBackend" --> [Shell_Tools]
        [Shell_Tools] -- "writes" --> [Workspace_Artifacts]
    end

    [TypeScriptExecutor] -- "inference" --> [ModelClient_LLM]
```
Sources: [docs/EXOREADME.md:35-42](), [README.md:140-151](), [website/docs-src/index.md:28-38]()

## Core Subsystems

### 1. The Event Log
The event log is the canonical history of the agent. It is an append-only record of every change, including LLM inputs/outputs, tool results, and system updates. Because the log is preserved even during sandbox rewinds, agents can "see" their past failures and avoid repeating them [docs/RSI.md:41-46]().

### 2. Sandbox & Time Travel
Exo supports pluggable sandbox backends (Docker, Daytona, LocalProcess). These environments can be snapshotted and restored. This allows "Time Travel": the ability to fork or rewind the agent's state to any point in the event log while simultaneously restoring the corresponding sandbox filesystem state [docs/EXOREADME.md:48-51]().

### 3. Tools and Adapters
*   **Tools:** Functions the model calls (e.g., `shell`, `install_agent_tool`). Agents can dynamically install new TypeScript tools into their own runtime [README.md:97-104]().
*   **Adapters:** Long-running connections to external platforms (IRC, Discord, WhatsApp, Signal, Slack, ExoChat) managed by the host-side runner [README.md:90-92]().

## Code Entity Map

This diagram maps natural language concepts to the specific code entities and file paths within the repository.

**Code Entity Association**
```mermaid
graph LR
    subgraph "Natural Language Space"
        [Recursive_Self_Improvement]
        [Trusted_Substrate]
        [Policy_Layer]
    end

    subgraph "Code Entity Space"
        [ExoHarness_Trait]
        [exoharness_crate]
        [executor_crate]
        [canonical_harness_ts]
        [exo_sh_script]
    end

    [Trusted_Substrate] --> [ExoHarness_Trait]
    [ExoHarness_Trait] --> [exoharness_crate]
    [Policy_Layer] --> [executor_crate]
    [Policy_Layer] --> [canonical_harness_ts]
    [Recursive_Self_Improvement] --> [exo_sh_script]
```
Sources: [docs/EXOREADME.md:128-135](), [README.md:108-120](), [website/docs-src/index.md:30-34]()

## Navigation

For detailed information on specific areas of the system, refer to the following child pages:

*   **[Getting Started](#1.1)**: Step-by-step guide to running `setup.sh`, registering models, and using the `exo.sh` orchestration script [README.md:63-73]().
*   **[Core Concepts](#1.2)**: Deep dive into the data model (Agents, Conversations, Turns), the Event Log, and the mechanics of Time Travel [website/docs-src/index.md:23]().

---
**Sources:**
- [README.md:19-50]()
- [README.md:63-73]()
- [docs/RSI.md:1-51]()
- [docs/EXOREADME.md:1-53]()
- [website/docs-src/index.md:1-42]()
- [docs/EXOREADME.md:126-145]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/RSI.md](docs/RSI.md)
- [exo.sh](exo.sh)
- [setup.sh](setup.sh)
- [website/docs-src/getting-started/first-session.md](website/docs-src/getting-started/first-session.md)
- [website/docs-src/getting-started/index.md](website/docs-src/getting-started/index.md)
- [website/docs-src/getting-started/installation.md](website/docs-src/getting-started/installation.md)
- [website/docs-src/index.md](website/docs-src/index.md)
- [website/docs-src/tutorials/custom-coding-agent.md](website/docs-src/tutorials/custom-coding-agent.md)
- [website/docs-src/tutorials/write-your-own-agent.md](website/docs-src/tutorials/write-your-own-agent.md)
- [website/index.html](website/index.html)

</details>



Exo is designed to be a minimal yet powerful framework for building agents capable of recursive self-improvement. This guide provides a step-by-step walkthrough for setting up the environment, registering models, and launching the interactive REPL.

## Prerequisites and Environment

Exo relies on several system-level dependencies and language runtimes. The system uses [mise](https://mise.jdx.dev) to manage pinned versions of Node.js, pnpm, and Rust to ensure consistency across development environments [setup.sh:68-70](), [setup.sh:95-97]().

### Required Dependencies
*   **Git**: For cloning the repository and managing the agent's self-source code [setup.sh:102-105]().
*   **Docker**: Required for the default sandboxing mechanism where the agent's code and tools execute [setup.sh:106-109](), [website/docs-src/getting-started/installation.md:16]().
*   **Node.js 22+**: Powers the TypeScript harness runtime and the agent's tool execution environment [website/docs-src/getting-started/installation.md:14]().
*   **pnpm**: Manages the TypeScript monorepo and workspace dependencies [setup.sh:116-117]().
*   **Rust**: The language of the core `exoharness` substrate and `exo` CLI [website/docs-src/getting-started/installation.md:15]().

Sources: [setup.sh:95-121](), [website/docs-src/getting-started/installation.md:8-18]()

---

## Installation via `setup.sh`

The `setup.sh` script is the primary entry point for new users. It automates dependency checking, toolchain installation via `mise`, and the initial build process [setup.sh:1-20]().

### Setup Workflow
1.  **Dependency Verification**: The script checks for `git`, `docker`, and a C toolchain (on Linux) [setup.sh:98-113]().
2.  **Toolchain Provisioning**: If `mise` is available, it installs the pinned `node`, `pnpm`, and `rust` versions [setup.sh:148-152]().
3.  **API Key Configuration**: Prompts for OpenAI or OpenRouter keys to enable model interaction [README.md:60-62](), [setup.sh:45-48]().
4.  **Initial Build**: Compiles the Rust binaries and installs Node dependencies [README.md:72-73]().
5.  **Profile Creation**: Generates a machine-specific profile at `.exo/exo-profile.md` (git-ignored) containing your preferences [website/docs-src/getting-started/installation.md:33-35]().

### Installation Diagram: Natural Language to Code Entities

This diagram maps the setup steps to the specific script functions and resulting filesystem entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Run setup.sh"] --> B["Install Toolchains"]
        B --> C["Build Binaries"]
        C --> D["Start Agent"]
    end

    subgraph "Code Entity Space"
        direction TB
        S1["setup.sh: collect_missing_dependencies()"] --> S2["mise-managed runtimes"]
        S2 --> S3["exo.sh: build subcommand"]
        S3 --> S4["target/debug/exo (CLI Binary)"]
        S4 --> S5["exo/harness.ts (Canonical Harness)"]
    end

    A -.-> S1
    B -.-> S2
    C -.-> S3
    D -.-> S5
```
Sources: [setup.sh:98-121](), [exo.sh:88-91](), [README.md:108-112](), [website/docs-src/getting-started/installation.md:27-37]()

---

## Model Registration

Before starting a session, you must register a model binding. This associates a model identifier with a stored secret (API key).

### Using the CLI for Registration
You can register models manually using the `exo` CLI:
1.  **Store Secret**: `exo secret set openai --env OPENAI_API_KEY` [exo.sh:102-103]().
2.  **Register Model**: `exo model register gpt-4o --secret openai` [exo.sh:89-91]().

The `exo.sh` script also provides a convenience wrapper:
`./exo.sh register-model --model <name> --upstream-model <id> --secret-name <name> --secret-env <var>` [exo.sh:89-91]().

Sources: [exo.sh:83-92](), [website/docs-src/getting-started/installation.md:31-32]()

---

## Launching the REPL

The REPL (Read-Eval-Print Loop) is the primary interface for interacting with an Exo agent. It provides a TUI for sending messages and viewing real-time tool execution logs.

### The `exo.sh` Orchestrator
While you can run the `exo` binary directly, the `exo.sh` script is the recommended day-to-day control surface. It manages the lifecycle of the **Scheduler** (`exo-scheduler-runner`) and **Adapter** processes alongside the REPL [README.md:108-112](), [exo.sh:17-18]().

| Command | Action |
| :--- | :--- |
| `./exo.sh` | Starts/reconnects to the default agent and opens the CLI REPL [README.md:114](). |
| `./exo.sh list` | Lists active agents and conversations [README.md:115](). |
| `./exo.sh stop-all` | Gracefully stops background processes (scheduler/adapters) [README.md:116](). |
| `./exo.sh fresh` | Deletes all state in `.exo/` and starts a clean agent [README.md:117](). |
| `./exo.sh setup-profile` | Interactively update your local name and preferences [README.md:118](). |

Sources: [README.md:108-124](), [exo.sh:37-46](), [exo.sh:64-76]()

---

## Launch Templates

Exo supports different "templates" that pre-configure the agent's environment, tools, and communication channels.

| Template | Sandbox | Adapters | Purpose |
| :--- | :--- | :--- | :--- |
| `canonical` | Docker | ExoChat (Web) | Standard long-running agent with web access [README.md:126-128](), [exo.sh:113-114](). |
| `dev` | Docker | IRC + Discord | Multi-channel communication for developer workflows [README.md:128-130](), [exo.sh:115-116](). |
| `minimal` | None/Local | Bare REPL | Low-overhead testing without Docker or adapter setup [README.md:130-131](), [exo.sh:117-118](). |

### Template Data Flow Diagram

This diagram shows how a template choice in `exo.sh` flows into the configuration of the `ExoHarness`.

```mermaid
graph LR
    subgraph "CLI Layer"
        EXO_SH["exo.sh --template"]
        CLI["exo repl (Rust CLI)"]
    end

    subgraph "Substrate Layer (Rust)"
        HARNESS["BasicExoHarness"]
        LOG[".exo/event_log.jsonl"]
    end

    subgraph "Executor Layer (TS)"
        TS_EXEC["TypeScriptExecutor"]
        GUEST["exo/harness.ts"]
    end

    EXO_SH --> CLI
    CLI --> HARNESS
    CLI --> TS_EXEC
    TS_EXEC --> GUEST
    GUEST -- "Records Events" --> LOG
```
Sources: [README.md:126-131](), [exo.sh:112-119](), [website/docs-src/index.md:28-38]()

---

## First Session: Verification

To verify the installation, you can run a "stress test" prompt that requires both sandbox execution and the task scheduler:

> "Install python3 and curl in the sandbox. You don't need sudo, just use apt-get. Once you've done that, please schedule a task to run every minute that grabs news headlines from the BBC RSS feed. Only print new headlines you've not printed before. Please print them here." [README.md:100-104]()

This exercises:
1.  **Tool Execution**: Using the `shell` tool provided by the harness [website/docs-src/tutorials/custom-coding-agent.md:29-31]().
2.  **Sandbox Persistence**: Installing packages in the Docker container (`ubuntu:24.04` by default) [exo.sh:27](), [website/docs-src/getting-started/first-session.md:25-26]().
3.  **Task Scheduling**: The agent uses scheduler tools to create a recurring job [website/docs-src/getting-started/first-session.md:15-16]().
4.  **Conversation Wakeup**: The `exo-scheduler-runner` triggering a new turn in the conversation when the task produces output [exo.sh:17](), [website/docs-src/getting-started/first-session.md:26]().

Sources: [README.md:97-104](), [exo.sh:27](), [website/docs-src/getting-started/first-session.md:13-26]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/exoharness/src/types.rs](crates/exoharness/src/types.rs)
- [docs/RSI.md](docs/RSI.md)
- [website/docs-src/concepts/data-model.md](website/docs-src/concepts/data-model.md)
- [website/docs-src/concepts/exoharness-and-executor.md](website/docs-src/concepts/exoharness-and-executor.md)
- [website/docs-src/concepts/index.md](website/docs-src/concepts/index.md)
- [website/docs-src/concepts/lifecycles.md](website/docs-src/concepts/lifecycles.md)
- [website/docs-src/concepts/time-travel.md](website/docs-src/concepts/time-travel.md)
- [website/docs-src/index.md](website/docs-src/index.md)
- [website/index.html](website/index.html)

</details>



Exo is built on a systems-oriented approach to agent design, separating durable, trusted state from swappable, evolving logic. The architecture is defined by three core pillars: the **Exoharness** (substrate), the **Executor** (policy), and the **Sandbox** (environment) [website/docs-src/concepts/index.md:10-35]().

## The Event Log as Source of Truth

The foundational invariant of Exo is that the **Event Log** is the single source of truth [website/docs-src/concepts/time-travel.md:8-12](). Every change to a conversation—model inputs, tool results, sandbox snapshots, and session updates—is recorded as an append-only event [website/docs-src/concepts/data-model.md:35-40]().

Events use **UUIDv7** identifiers, which provide natural time-based ordering and efficient pagination [website/docs-src/concepts/data-model.md:43-47](). Because the log is append-only and managed by the trusted substrate, the agent's history can never be rewritten or corrupted by the agent's own actions [website/docs-src/concepts/exoharness-and-executor.md:15-20]().

### Event Flow and Materialization
1.  **Generation**: The executor generates event data (e.g., `LinguaMessage`, `ToolCall`, `ToolResult`) [website/docs-src/concepts/data-model.md:35-40]().
2.  **Persistence**: The `ExoHarness` assigns a UUIDv7 and persists the event via `add_events` [crates/exoharness/src/types.rs:158-158]().
3.  **Materialization**: The executor "materializes" the log into a prompt or internal state by scanning events via `get_events` or `watch_events` [crates/exoharness/src/types.rs:155-156](). The prompt is a *view* derived from this log, not the log itself [website/docs-src/concepts/data-model.md:54-57]().

Sources: [website/docs-src/concepts/data-model.md:35-57](), [crates/exoharness/src/types.rs:155-158]()

## Substrate/Executor Split

Exo enforces a strict physical and logical boundary between the infrastructure and the agent's "brain" [website/docs-src/concepts/exoharness-and-executor.md:21-24]().

| Layer | Component | Responsibility | Mutability |
| :--- | :--- | :--- | :--- |
| **Exoharness** | `ExoHarness` trait | Identity, Event Log, Artifacts, Secrets, Sandbox Lifecycle. [website/docs-src/concepts/index.md:13-18]() | **Immutable** (Append-only) |
| **Executor** | `HarnessExecutor` trait | Prompting, Model Selection, Tool Dispatch, Memory Policy. [website/docs-src/concepts/index.md:20-26]() | **Swappable** (Evolvable) |

### Bridging Natural Language to Code Space: Architecture
This diagram maps the conceptual layers to specific Rust traits and structs defined in the substrate.

```mermaid
graph TD
    subgraph "Substrate (crates/exoharness/src/types.rs)"
        A["ExoHarness (Trait)"] -- "manages" --> B["AgentHandle"]
        B -- "manages" --> C["ThreadHandle/ConversationHandle"]
        C -- "manages" --> D["TurnHandle"]
        E["Event (Struct)"] -- "stored by" --> C
    end

    subgraph "Executor (crates/executor/src/lib.rs)"
        F["HarnessExecutor (Trait)"] -- "interprets" --> C
        F -- "drives" --> G["TurnContext"]
    end

    subgraph "Environment (Sandbox)"
        I["SandboxHandle"] -- "spawns" --> J["SandboxProcess"]
    end

    C -- "implements" --> I
```
Sources: [crates/exoharness/src/types.rs:23-149](), [website/docs-src/concepts/index.md:10-34]()

## Data Model: Agents, Conversations, and Turns

The system follows a hierarchical ownership model [website/docs-src/concepts/lifecycles.md:21-31]():

*   **Agent**: The top-level identity. It holds global configuration, `AgentRecord`, and secrets that apply across all conversations [website/docs-src/concepts/lifecycles.md:39-43]().
*   **Conversation**: A durable, resumable sequence of interactions. It is the primary unit of forking and rewinding [website/docs-src/concepts/lifecycles.md:111-114]().
*   **Session**: One live stretch of interaction (e.g., one REPL sitting) [website/docs-src/concepts/data-model.md:20-21]().
*   **Turn**: A single unit of execution initiated by user input or an adapter wakeup. A turn may involve multiple rounds of LLM calls and tool executions before finishing [website/docs-src/concepts/data-model.md:22-23]().
*   **Artifact**: An opaque, immutable, versioned byte blob. Updates flow through the event log, allowing the agent to retrieve specific versions [website/docs-src/concepts/data-model.md:59-64]().

Sources: [website/docs-src/concepts/data-model.md:8-64](), [website/docs-src/concepts/lifecycles.md:21-31]()

## Bindings and Secrets

Exo separates configuration from sensitive credentials to ensure the LLM never sees raw secrets [website/docs-src/concepts/index.md:60-61]().

*   **Bindings**: Records that map configuration keys to values (e.g., model selection, sandbox provider settings) [crates/exoharness/src/types.rs:29-31]().
*   **Secrets**: Encrypted values managed by the substrate. They are resolved hierarchically (Conversation → Agent → Global) and are never exposed to the LLM; only the executor or trusted tools can resolve them [website/docs-src/concepts/data-model.md:10-12]().

Sources: [crates/exoharness/src/types.rs:29-35](), [website/docs-src/concepts/lifecycles.md:57-61]()

## The Sandbox and Time Travel

The **Sandbox** is an isolated environment where the agent performs work, such as installing packages or executing code [website/docs-src/concepts/index.md:28-33]().

### Time Travel Mechanism
1.  **Snapshotting**: The sandbox state can be captured as a snapshot, which writes a `SnapshotId` into the event log [website/docs-src/concepts/time-travel.md:29-33]().
2.  **Rewinding**: Returns a conversation to an earlier event. Because snapshots are in the log, the sandbox can be restored to the filesystem state matching that point in time [website/docs-src/concepts/time-travel.md:16-18]().
3.  **Forking**: Branches a new conversation from an existing one. The new conversation gets its own log and can fork the sandbox state, enabling parallel experimentation [website/docs-src/concepts/time-travel.md:19-23]().

### Bridging Natural Language to Code Space: Turn Lifecycle
This diagram shows how a user interaction flows through the code entities during a "Turn".

```mermaid
sequenceDiagram
    participant U as User (CLI/REPL)
    participant C as ThreadHandle
    participant T as TurnHandle
    participant E as HarnessExecutor
    participant S as SandboxHandle

    U->>C: begin_turn(BeginTurnRequest)
    C->>T: Returns Arc<dyn TurnHandle>
    T->>E: execute_turn(TurnContext)
    loop Tool Loop
        E->>S: run_in_sandbox(RunInSandboxRequest)
        S-->>E: Box<dyn SandboxProcess>
        E->>T: add_events(ToolResult)
    end
    E->>T: finish()
    T->>C: Commit events to log
    C-->>U: Final Response
```
Sources: [crates/exoharness/src/types.rs:144-162](), [website/docs-src/concepts/lifecycles.md:128-138]()

## Recursive Self-Improvement (RSI)

The core philosophy of Exo is to provide the minimal framework for an agent to modify itself [README.md:35-37](). While the **Exoharness** is the trusted substrate that cannot be altered, the **Executor** and **Sandbox** layers are fully editable [website/docs-src/concepts/index.md:17-26]().

An agent can:
1.  Read its own source code (mounted in the sandbox) [README.md:21-24]().
2.  Modify its prompts, tools, or harness logic [README.md:26-30]().
3.  Rebuild and restart itself to apply changes [docs/RSI.md:48-51]().
4.  Use the event log to see what it tried, preventing recursive loops [README.md:31-33]().

Sources: [README.md:19-33](), [docs/RSI.md:1-51](), [website/docs-src/concepts/index.md:43-48]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/cli/tests/snapshot_round_trip.rs](crates/cli/tests/snapshot_round_trip.rs)
- [crates/executor/src/lib.rs](crates/executor/src/lib.rs)
- [crates/exoharness/src/types.rs](crates/exoharness/src/types.rs)
- [docs/RSI.md](docs/RSI.md)
- [website/docs-src/index.md](website/docs-src/index.md)
- [website/index.html](website/index.html)

</details>



The Exo system is architected to support recursive self-improvement (RSI) by strictly separating the **trusted substrate** (state and resource management) from the **swappable policy layer** (the agent logic and turn loop) [website/docs-src/index.md:28-33](). This design ensures that while an agent can modify its own tools, prompts, and harness code, the underlying history, secrets, and sandbox lifecycle remain protected and recoverable [website/docs-src/index.md:35-38]().

### System Topology

Exo operates as a distributed system of processes coordinated by the `exoharness` substrate. The core interaction involves a host-side loop that manages model context, executes tools, and records an immutable, append-only event log [README.md:21-33]().

#### Process Hierarchy
- **The Host (Rust):** Runs the `exoharness` and `executor`. It manages the `ExoHarness` trait implementations [crates/exoharness/src/types.rs:23-36](), handles secret encryption, and orchestrates the turn lifecycle via the `HarnessExecutor` [crates/executor/src/lib.rs:18-18]().
- **The Sandbox:** An isolated environment (e.g., Docker, Firecracker, or LocalProcess) where the agent performs actions, installs packages, and runs experiments [crates/exoharness/src/types.rs:45-94]().
- **The Guest (TypeScript):** A swappable runtime that defines the agent's personality and toolset. It communicates with the host via a JSON-RPC-like protocol over a `ProtocolClient` [website/docs-src/index.md:33-33]().
- **Adapters & Scheduler:** Background processes that connect the agent to external platforms (Discord, Slack, etc.) [crates/executor/src/lib.rs:38-42]() or trigger time-based tasks [crates/executor/src/lib.rs:87-89]().

#### System Context Diagram
This diagram bridges the conceptual "Natural Language Space" of an agent's intent to the "Code Entity Space" of the Rust substrate.

Title: Exo System Architecture Overview
```mermaid
graph TD
    subgraph "Host Space (Rust Substrate)"
        [ExoHarness] --> [EventData]
        [ExoHarness] --> [SecretMetadata]
        [HarnessExecutor] --> [ExoHarness]
        [HarnessExecutor] --> [ModelClient]
    end

    subgraph "Guest Space (TypeScript/Node)"
        [runner.ts] --> [ProtocolClient]
        [ProtocolClient] -- "JSON-RPC" --> [HarnessExecutor]
        [defineHarness] --> [TurnContext]
    end

    subgraph "Execution Space"
        [ExoHarness] --> [SandboxProvider]
        [SandboxProvider] --> [Docker/Firecracker/Daytona]
    end

    [User/Adapters] -- "Events" --> [ExoHarness]
```
Sources: [crates/exoharness/src/types.rs:23-141](), [crates/executor/src/lib.rs:50-70](), [website/docs-src/index.md:28-38]()

---

### Core Architectural Layers

The system is divided into four major layers, each described in detail in its own sub-page.

#### 1. exoharness Substrate (Rust)
The trusted foundation of Exo. It defines the `ExoHarness` trait hierarchy which manages `AgentHandle`, `ConversationHandle`, and `TurnHandle` entities [crates/exoharness/src/types.rs:23-162](). It owns the **Event Log**, an append-only source of truth that records every model interaction, tool call, and system event via the `EventData` enum [README.md:31-33]().
*   **For details, see [exoharness Substrate (Rust)](#2.1)**

#### 2. Executor Layer
The orchestration engine. The `HarnessExecutor` drives the "Turn Loop": it gathers context from the `ExoHarness`, sends it to a `ModelClient`, parses tool calls, and dispatches them to the `ToolRuntime` [crates/executor/src/lib.rs:50-55]().
*   **For details, see [Executor Layer](#2.2)**

#### 3. TypeScript Harness Runtime
The "guest" side where agent-specific logic lives. Using the `defineHarness` API, developers (and the agent itself) can define how the agent responds to different event types. It uses a `ProtocolClient` to communicate back to the Rust host [website/docs-src/index.md:33-33]().
*   **For details, see [TypeScript Harness Runtime](#2.3)**

#### 4. HTTP Server and Remote Harness
Exo can be operated locally via stdio or remotely via an `ExoHarnessServer`. This layer handles the JSONL protocol over HTTP, allowing for "split-brain" configurations where metadata is stored remotely while sandboxes run locally [crates/executor/src/lib.rs:68-70]().
*   **For details, see [HTTP Server and Remote Harness](#2.4)**

---

### The Recursive Update Loop

A defining feature of Exo is its ability to modify itself. This is achieved through a "Self-Map" (typically `SELF.md`) and visibility into its own source code [README.md:19-24](). The system supports forking conversations and rewinding sandboxes to allow the agent to experiment safely [crates/cli/tests/snapshot_round_trip.rs:3-12]().

Title: Recursive Self-Improvement Loop
```mermaid
sequenceDiagram
    participant A as Agent (Guest TS)
    participant H as ExoHarness (Host Rust)
    participant S as Sandbox (Docker)
    participant C as Codebase

    A->>H: Call tool: "shell(npm run build)"
    H->>S: Execute build command
    S->>C: Update /target/debug/exo
    A->>H: Call tool: "rebuild_and_restart()"
    H->>H: Reload Guest logic / Re-exec binary
    Note over A,C: System is now running modified version of itself
```
Sources: [README.md:19-33](), [docs/RSI.md:38-51](), [crates/executor/src/lib.rs:44-48]()

### Key Data Entities

| Entity | Role | Persistence |
| :--- | :--- | :--- |
| `EventData` | Enum representing every possible action in the system [crates/executor/src/lib.rs:60-60](). | Immutable Event Log |
| `Binding` | Configuration for Models, Providers, and Sandboxes [crates/exoharness/src/types.rs:29-32](). | `.exo` metadata |
| `Secret` | Encrypted API keys and credentials [crates/exoharness/src/types.rs:33-36](). | OS Keychain / File |
| `Artifact` | Files generated by tools or the agent [crates/exoharness/src/types.rs:138-141](). | `.exo/artifacts/` |
| `SnapshotId` | Reference to a saved sandbox state for rewinding [crates/exoharness/src/types.rs:40-40](). | `payload.bin` + `manifest.json` |

Sources: [crates/exoharness/src/types.rs:1-162](), [crates/executor/src/lib.rs:37-70](), [docs/RSI.md:38-47]()

---

# Page: exoharness Substrate (Rust)

# exoharness Substrate (Rust)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/exoharness/src/basic.rs](crates/exoharness/src/basic.rs)
- [crates/exoharness/src/basic_tests.rs](crates/exoharness/src/basic_tests.rs)
- [crates/exoharness/src/lib.rs](crates/exoharness/src/lib.rs)
- [crates/exoharness/src/storage.rs](crates/exoharness/src/storage.rs)
- [crates/exoharness/src/types.rs](crates/exoharness/src/types.rs)
- [website/docs-src/concepts/bindings-and-secrets.md](website/docs-src/concepts/bindings-and-secrets.md)

</details>



The `exoharness` crate is the trusted substrate of the Exo system. It provides the foundational traits and implementations for managing agents, conversations, events, secrets, and sandboxes. It acts as the "source of truth" for the system, ensuring that state is persisted and that sensitive operations (like secret management) are isolated from the LLM-controlled executor.

## ExoHarness Trait Hierarchy

The architecture is built on a hierarchy of asynchronous traits defined in `crates/exoharness/src/types.rs`. These traits provide a consistent interface for interacting with the system, regardless of whether the implementation is local (filesystem-backed) or remote (HTTP-backed).

### Core Trait Relationships

The following diagram maps the logical hierarchy of the harness to the specific Rust traits and their primary responsibilities.

**Harness Entity Relationship Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        H[("The System")]
        A["Agent"]
        C["Conversation"]
        T["Turn"]
        S["Sandbox"]
    end

    subgraph "Code Entity Space (crates/exoharness/src/types.rs)"
        H --> ExoHarness["trait ExoHarness"]
        A --> AgentHandle["trait AgentHandle"]
        C --> ConversationHandle["trait ConversationHandle"]
        T --> TurnHandle["trait TurnHandle"]
        S --> SandboxHandle["trait SandboxHandle"]

        ExoHarness -- "manages" --> AgentHandle
        AgentHandle -- "manages" --> ConversationHandle
        ConversationHandle -- "manages" --> TurnHandle
        
        AgentHandle -- "inherits" --> SandboxHandle
        ConversationHandle -- "inherits" --> SandboxHandle
        TurnHandle -- "inherits" --> SnapshotHandle["trait SnapshotHandle"]
    end

    style ExoHarness stroke-width:2px
    style AgentHandle stroke-width:2px
    style ConversationHandle stroke-width:2px
```
Sources: [crates/exoharness/src/types.rs:22-162]()

### Key Trait Responsibilities

| Trait | Primary Role | Key Methods |
| :--- | :--- | :--- |
| `ExoHarness` | Root registry for agents, global bindings, and secrets. | `new_agent`, `list_bindings`, `put_secret` |
| `AgentHandle` | Manages conversations, artifacts, and agent-scoped configuration. | `new_conversation`, `write_artifact`, `list_secrets` |
| `ConversationHandle` | Manages the event log, sessions, and forking. | `begin_turn`, `get_events`, `watch_events`, `fork` |
| `TurnHandle` | Atomic unit of interaction; tracks events within a single turn. | `add_events`, `finish` |
| `SandboxHandle` | Lifecycle management for execution environments. | `create_sandbox`, `start_sandbox_process`, `wait_sandbox_process` |

Sources: [crates/exoharness/src/types.rs:22-162]()

---

## BasicExoHarness Implementation

`BasicExoHarness` is the primary filesystem-backed implementation of the `ExoHarness` trait. It uses a structured directory tree to persist agents, conversations, and events.

### Storage Layout
The harness stores data in a root directory (typically `.exo/`) using `BasicObjectStore` [crates/exoharness/src/storage.rs:17-29]().
- `agents/{agent_id}/`: Agent metadata and configuration.
- `conversations/{conv_id}/`: Event logs stored as JSONL and binary artifacts.
- `secrets/`: Encrypted secret material.

### Sandbox Registry
`BasicExoHarness` maintains a `SandboxBackendRegistration` registry. This allows it to lazily resolve and instantiate different sandbox providers (Docker, Daytona, E2B, etc.) based on the configuration.

**Sandbox Provider Registration Flow**
```mermaid
graph LR
    subgraph "Provider Registry (crates/exoharness/src/basic.rs)"
        SBR["SandboxBackendRegistration"]
        F["Factory Function"]
        B["Backend Trait Object"]
    end

    SBR -- "from_builtin_provider" --> F
    F -- "lazy init" --> B
    
    B -- "Impl" --> Docker["CliContainerSandboxBackend (Docker)"]
    B -- "Impl" --> Local["LocalProcessSandboxBackend"]
    B -- "Impl" --> Firecracker["FirecrackerSandboxBackend"]
```
Sources: [crates/exoharness/src/basic.rs:85-169](), [crates/exoharness/src/storage.rs:17-166]()

---

## Event Log Schema

The event log is the canonical history of a conversation. Every interaction, tool call, and model response is recorded as an `Event` containing `EventData`.

### EventData Enum
The `EventData` enum defines all possible occurrences in the system:

| Variant | Description |
| :--- | :--- |
| `ConversationCreated` | Metadata about the start of a conversation. |
| `TurnStarted` | Marks the beginning of an LLM interaction cycle. |
| `Messages` | Contains `lingua::Message` objects (User, Assistant, System). |
| `ToolCall` | The LLM's request to execute a specific tool. |
| `ToolResult` | The output or error resulting from a tool execution. |
| `SandboxProcessStarted` | Logs the PID and command of a process inside a sandbox. |
| `ArtifactWritten` | Records changes to the durable filesystem. |

Sources: [crates/exoharness/src/types.rs:38-50]() (referencing event related types in the trait methods)

---

## Bindings and Secrets

Exo separates sensitive credentials from non-sensitive configuration to prevent LLMs from accessing raw API keys while still allowing them to configure environment variables.

### Data Flow: Secrets to Sandbox
The following diagram illustrates how a secret is resolved and eventually mounted into a sandbox process without the raw value ever being exposed to the `Executor` or the LLM.

**Secret Resolution and Mounting**
```mermaid
sequenceDiagram
    participant U as User/CLI
    participant H as BasicExoHarness
    participant S as SecretCipher
    participant SB as SandboxBackend

    U->>H: exo secret set (raw_value)
    H->>S: encrypt(raw_value, master_key)
    S-->>H: EncryptedSecret
    H->>H: Store in .exo/secrets/

    Note over H, SB: At Runtime
    H->>H: Resolve Binding (SecretId)
    H->>S: decrypt(EncryptedSecret)
    S-->>H: raw_value
    H->>SB: start_sandbox_process(env: {KEY: raw_value})
    SB->>SB: Inject into Container/Process
```
Sources: [crates/exoharness/src/basic.rs:27-32](), [website/docs-src/concepts/bindings-and-secrets.md:6-47]()

### Key Entities
- **Secret**: Opaque credential material (API keys, tokens).
- **Binding**: Configuration that *points* to a secret. For example, a `BindingType::Llm` links a model name to a `SecretId` for its API key.
- **SecretKeyProvider**: Abstracts the source of the master encryption key. Supported providers include `AppleKeychainSecretKeyProvider` and `FileBackedSecretKeyProvider` [crates/exoharness/src/basic.rs:27-32]().

Sources: [crates/exoharness/src/types.rs:29-36](), [crates/exoharness/src/basic.rs:62-70]()

---

## Artifact Storage

Artifacts are files stored outside the event log that represent the "work product" of an agent. They are versioned and associated with specific agents or conversations.

- **Storage**: Handled by `BasicObjectStore`, which wraps local filesystems using the `object_store` crate [crates/exoharness/src/storage.rs:17-29]().
- **Versioning**: Every write to an artifact produces a new `ArtifactVersion` identified by a `Uuid7`.
- **Access**: Traits like `AgentHandle` and `ConversationHandle` provide `read_artifact` and `write_artifact` methods [crates/exoharness/src/types.rs:138-141]().

Sources: [crates/exoharness/src/types.rs:138-162](), [crates/exoharness/src/storage.rs:1-181]()

---

# Page: Executor Layer

# Executor Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/cli/tests/snapshot_round_trip.rs](crates/cli/tests/snapshot_round_trip.rs)
- [crates/executor/src/basic.rs](crates/executor/src/basic.rs)
- [crates/executor/src/basic_tests.rs](crates/executor/src/basic_tests.rs)
- [crates/executor/src/executor_types.rs](crates/executor/src/executor_types.rs)
- [crates/executor/src/harness_basic_tests.rs](crates/executor/src/harness_basic_tests.rs)
- [crates/executor/src/harness_config.rs](crates/executor/src/harness_config.rs)
- [crates/executor/src/harness_executor.rs](crates/executor/src/harness_executor.rs)
- [crates/executor/src/harness_facade.rs](crates/executor/src/harness_facade.rs)
- [crates/executor/src/harness_types.rs](crates/executor/src/harness_types.rs)
- [crates/executor/src/lib.rs](crates/executor/src/lib.rs)
- [crates/executor/src/rlm_tests.rs](crates/executor/src/rlm_tests.rs)
- [website/docs-src/concepts/executors.md](website/docs-src/concepts/executors.md)

</details>



The **Executor Layer** is responsible for orchestrating the lifecycle of a conversation turn. While the [exoharness substrate](2.1) provides the durable storage and sandbox primitives, the executor defines the "intelligence" loop: how history is formatted into a prompt, which model is called, and how tool calls are dispatched and recorded.

## The HarnessExecutor Lifecycle

The `HarnessExecutor` trait defines the core interface for executing turns. It separates the preparation of a request from the actual execution loop, allowing for both synchronous and streaming interactions [crates/executor/src/harness_executor.rs:32-58]().

### Turn Orchestration Flow
The `ExecutorHarnessRuntime` manages the high-level `send` and `send_stream` operations, delegating the specific turn logic to an implementation of `HarnessExecutor` [crates/executor/src/harness_executor.rs:104-156](). It follows a standard lifecycle:
1.  **Configuration Resolution**: Loading `AgentConfig` and `ConversationConfig` from the substrate and applying overrides [crates/executor/src/harness_executor.rs:157-162]().
2.  **Turn Initialization**: Calling `begin_turn` on the `ConversationHandle` to create a durable `TurnHandle` [crates/executor/src/harness_executor.rs:172-177]().
3.  **The Loop**: Running the model/tool cycle until the model provides a final response or a safety limit (like `max_tool_round_trips`) is reached [crates/executor/src/basic.rs:138-144]().
4.  **Finalization**: Committing the turn to the event log via `turn.finish()` [crates/executor/src/basic_tests.rs:89-89]().

### Sequence Diagram: Turn Execution
This diagram illustrates the interaction between the `HarnessExecutor`, the `ExoHarness` substrate, and the `ModelClient`.

```mermaid
sequenceDiagram
    participant CLI as "exo CLI"
    participant HE as "HarnessExecutor"
    participant EH as "ExoHarness Substrate"
    participant MC as "ModelClient"
    participant TR as "ToolRuntime"

    CLI->>HE: send(SendRequest)
    HE->>EH: begin_turn(input)
    EH-->>HE: TurnHandle
    
    loop Tool Round Trip
        HE->>EH: get_events()
        EH-->>HE: History
        HE->>MC: complete(Prompt)
        MC-->>HE: ModelResponse (ToolCall)
        HE->>EH: add_events(Messages, ToolRequested)
        HE->>TR: execute(ToolRequest)
        TR-->>HE: ToolResult
        HE->>EH: add_events(ToolResult)
    end

    HE->>MC: complete(Prompt)
    MC-->>HE: ModelResponse (Final Text)
    HE->>EH: add_events(Messages)
    HE->>EH: turn.finish()
    EH-->>CLI: SendResult
```
**Sources:** [crates/executor/src/harness_executor.rs:151-195](), [crates/executor/src/basic.rs:128-183](), [crates/executor/src/basic_tests.rs:32-114]()

---

## Core Traits and Types

The executor layer relies on two primary abstractions to interact with the outside world.

### ModelClient
The `ModelClient` trait abstracts the LLM provider. It handles the translation of the internal `lingua` message format into provider-specific payloads [crates/executor/src/executor_types.rs:154-157]().

*   `complete`: Performs a non-streaming completion [crates/executor/src/executor_types.rs:155-155]().
*   `complete_stream`: Returns a `ModelResponseStream` for real-time output [crates/executor/src/executor_types.rs:156-156]().

### ToolRuntime
The `ToolRuntime` trait handles the execution of function calls generated by the model. It is responsible for ensuring the environment (like a sandbox) is ready before execution [crates/executor/src/executor_types.rs:166-186]().

*   `prepare_conversation`: Sets up sandboxes or mounts before the turn starts [crates/executor/src/executor_types.rs:167-175]().
*   `execute`: Runs a specific `ToolRequest` and returns a `ToolResult` [crates/executor/src/executor_types.rs:177-185]().

**Sources:** [crates/executor/src/executor_types.rs:153-186]()

---

## Implementations

### BasicExecutor
The `BasicExecutor` is the reference Rust implementation of the turn loop. It implements a straightforward "Prompt -> Model -> Tool -> Repeat" cycle [crates/executor/src/basic.rs:24-29]().

*   **Prompt Materialization**: It uses a `history_cache` to efficiently build the prompt by fetching only new events since the last interaction [crates/executor/src/basic.rs:74-126]().
*   **Cost Tracking**: It integrates with the `cost` crate's `PricingTable` to calculate the USD cost of every turn based on token usage [crates/executor/src/basic.rs:37-44]().
*   **Tool Dispatch**: It uses `ExoToolRuntime` to execute built-in tools like `shell` [crates/executor/src/lib.rs:81-81]().

### TypeScriptExecutor
The `TypeScriptHarness` allows the turn loop to be defined in TypeScript. This is the primary extension point for users [crates/executor/src/lib.rs:96-96]().

*   **Host/Guest Split**: The Rust `TypeScriptExecutor` manages the process lifecycle of a Node.js "guest" process.
*   **Module Loading**: It loads a user-provided `.ts` module defined in the `AgentConfig` [crates/executor/src/executor_types.rs:65-69]().

### RlmExecutor
The `RlmHarness` (Recursive Language Model) is an executor designed for self-improvement loops and complex recursive tasks. It supports `repl_execute` for internal state inspection and `subquery_variable` for delegating tasks to sub-prompts [crates/executor/src/rlm_tests.rs:24-131](), [crates/executor/src/rlm_tests.rs:134-181]().

**Sources:** [crates/executor/src/basic.rs:24-72](), [crates/executor/src/executor_types.rs:53-62](), [crates/executor/src/rlm_tests.rs:24-181]()

---

## Model Runtime and Routing

The system routes requests to various LLM providers based on the configuration stored in `AgentConfig` and `ConversationConfig` [crates/executor/src/executor_types.rs:21-34](), [crates/executor/src/executor_types.rs:76-88]().

### Data Flow: From User Input to Provider
The layer translates between `lingua` (Exo's universal format) and provider-specific formats.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIn["User Input: 'ls -l'"]
    end

    subgraph "Executor Layer (Code Entity Space)"
        BasicExec["BasicExecutor::run_turn_loop"]
        PromptMat["BasicExecutor::materialize_prompt_history"]
        ModelClient["ModelClient::complete"]
        LinguaMsg["lingua::Message"]
    end

    subgraph "External APIs"
        OpenAI["OpenAI API"]
        Anthropic["Anthropic API"]
    end

    UserIn --> BasicExec
    BasicExec --> PromptMat
    PromptMat --> LinguaMsg
    LinguaMsg --> ModelClient
    ModelClient -- "ProviderFormat::OpenAI" --> OpenAI
    ModelClient -- "ProviderFormat::Anthropic" --> Anthropic
```

**Sources:** [crates/executor/src/basic.rs:128-154](), [crates/executor/src/executor_types.rs:153-157](), [crates/executor/src/executor_types.rs:189-196]()

---

## Cost and Usage Tracking

Every model response is processed to extract usage data. The executor calculates the cost using a local `PricingTable` [crates/executor/src/basic.rs:156-157]().

The `UsageRecord` persistence ensures that every turn has a computed `cost_usd` based on the input and output token counts [crates/executor/src/harness_basic_tests.rs:182-190]().

**Sources:** [crates/executor/src/basic.rs:156-157](), [crates/executor/src/harness_basic_tests.rs:182-190](), [crates/executor/src/executor_types.rs:203-203]()

---

# Page: TypeScript Harness Runtime

# TypeScript Harness Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [crates/executor/src/adapter/tools.rs](crates/executor/src/adapter/tools.rs)
- [crates/executor/src/conversation_events.rs](crates/executor/src/conversation_events.rs)
- [crates/executor/src/harness_basic.rs](crates/executor/src/harness_basic.rs)
- [crates/executor/src/harness_helpers.rs](crates/executor/src/harness_helpers.rs)
- [crates/executor/src/rlm.rs](crates/executor/src/rlm.rs)
- [crates/executor/src/shared.rs](crates/executor/src/shared.rs)
- [crates/executor/src/typescript.rs](crates/executor/src/typescript.rs)
- [crates/exoharness/src/contract_tests.rs](crates/exoharness/src/contract_tests.rs)
- [crates/exoharness/src/http/client.rs](crates/exoharness/src/http/client.rs)
- [crates/exoharness/src/protocol.rs](crates/exoharness/src/protocol.rs)
- [crates/exoharness/src/secrets.rs](crates/exoharness/src/secrets.rs)
- [crates/exoharness/src/server.rs](crates/exoharness/src/server.rs)

</details>



The TypeScript Harness Runtime provides the guest-side execution environment for agents written in TypeScript. It consists of a Node.js process managed by the Rust `TypeScriptExecutor`, a JSON-RPC-like communication protocol, and a high-level API (`defineHarness`) for authoring agent logic.

## Process Topology and Communication

The `TypeScriptExecutor` in the Rust substrate manages the lifecycle of the TypeScript guest process. Each agent configured with the `typescript` harness type triggers the spawning of a dedicated Node.js runner.

### Lifecycle Management
The `TypeScriptExecutor` maintains a registry of active runner processes to minimize startup overhead and allow for potential state persistence.
*   **Spawning**: When `execute_turn` is called, the executor checks if a runner for the specific `module_path` exists. If not, it spawns a new Node.js process using `node` and the `runner.ts` entry point [crates/executor/src/typescript.rs:152-165]().
*   **Persistence**: Runners are cached in a `runners` map [crates/executor/src/typescript.rs:45-45](), allowing the same Node.js process to handle multiple turns for the same agent.
*   **Termination**: If a runner encounters a fatal error during a turn, it is removed from the registry and the process is allowed to exit to ensure a clean state for the next attempt [crates/executor/src/typescript.rs:140-142]().

### The Protocol Client
Communication occurs over `stdin` and `stdout` using a JSON-RPC-like protocol. The host sends `ClientMessage::Request` objects and the guest responds with `ServerMessage::Response` [crates/exoharness/src/protocol.rs:60-75]().

**Harness Runtime Interaction**
```mermaid
graph TD
    subgraph "Host (Rust Substrate)"
        [TypeScriptExecutor] -- "spawn(node runner.ts)" --> [Node.js Process]
        [TypeScriptExecutor] -- "JSON-RPC (stdin)" --> [Node.js Process]
        [Node.js Process] -- "JSON-RPC (stdout)" --> [TypeScriptExecutor]
    end

    subgraph "Guest (Node.js)"
        [Node.js Process] --> [ProtocolClient]
        [ProtocolClient] --> [defineHarness Logic]
        [defineHarness Logic] -- "API Calls" --> [ProtocolClient]
    end

    subgraph "Host Capabilities"
        [TypeScriptExecutor] -- "execute" --> [ToolRuntime]
        [TypeScriptExecutor] -- "query/add" --> [ExoHarness (Event Log)]
    end
```
Sources: [crates/executor/src/typescript.rs:40-62](), [crates/exoharness/src/protocol.rs:60-75]()

## Programming Model: `defineHarness`

Agents are defined using the `defineHarness` function, which provides a `TurnContext` to the implementation. This context acts as the bridge to the host's capabilities.

### TurnContext
The `TurnContext` is the primary interface for the agent to interact with the host. It provides:
*   **Metadata**: Access to `agentConfig`, `conversationConfig`, and the current `turn` record.
*   **Event Log**: Methods to `getEvents` and `addEvents` to interact with the canonical event log.
*   **Tools**: `executeTool` for running individual tools and `executePendingTools` for handling LLM tool calls.
*   **Sandboxes**: `startSandboxProcess` for running long-lived processes within the configured sandbox environment.

### Implementation Example
A typical harness exports a default definition that handles the turn logic:
```typescript
export default defineHarness(async (context) => {
  const { input } = context.request;
  // Materialize events, call LLMs via context.executeTool, 
  // and append results via context.addEvents.
});
```

## Event Materialization and State

The TypeScript runtime does not maintain a local database; instead, it "materializes" state by querying the event log via the host. This ensures that the event log remains the single source of truth.

### Materialization Flow
When an agent needs the conversation history, it uses the context to query the host. The host's `ExoHarness` implementation processes this query against the event log, which may be backed by a filesystem or remote server [crates/exoharness/src/server.rs:230-234]().

**Data Entity Mapping**
```mermaid
graph LR
    subgraph "TypeScript Entities"
        [TurnContext]
        [Event]
        [AgentRecord]
    end

    subgraph "Rust Entities"
        [TypeScriptTurn]
        [EventData]
        [AgentHandle]
    end

    [TurnContext] <==> [TypeScriptTurn]
    [Event] <==> [EventData]
    [AgentRecord] <==> [AgentHandle]
```
Sources: [crates/executor/src/typescript.rs:121-135](), [crates/exoharness/src/protocol.rs:17-30](), [crates/exoharness/src/server.rs:28-140]()

## Host/Guest Protocol Reference

The protocol uses structured JSON objects for all operations, defined in the `protocol.rs` module.

| Method | Direction | Purpose |
| :--- | :--- | :--- |
| `execute_turn` | Host -> Guest | Initiates a turn with the current request and context. |
| `execute_tool` | Guest -> Host | Requests execution of a tool (e.g., `shell`) via the host's `ToolRuntime` [crates/executor/src/typescript.rs:186-198](). |
| `add_events` | Guest -> Host | Appends new events to the conversation log [crates/exoharness/src/protocol.rs:240-244](). |
| `get_events` | Guest -> Host | Retrieves filtered events from the log [crates/exoharness/src/protocol.rs:230-234](). |
| `start_sandbox_process` | Guest -> Host | Spawns a process in the sandbox with IO redirection [crates/exoharness/src/protocol.rs:170-173](). |

### Sandbox Process Streaming
For sandbox processes, the protocol supports real-time IO streaming. The host can write to the process's stdin [crates/exoharness/src/protocol.rs:174-177]() and the guest can poll for events such as stdout/stderr output using `GetSandboxProcessEvents` [crates/exoharness/src/protocol.rs:182-185]().

Sources: [crates/exoharness/src/protocol.rs:79-245](), [crates/executor/src/typescript.rs:176-198]()

## Internal Execution Loop

When `TypeScriptExecutor::execute_turn` is invoked:
1.  **Runner Acquisition**: The Rust host locks the `TypeScriptRunnerProcess` associated with the agent's module [crates/executor/src/typescript.rs:120-123]().
2.  **Turn Serialization**: It serializes the `TypeScriptTurn` context, including `AgentConfig`, `ConversationConfig`, and the specific `TurnHandle` [crates/executor/src/typescript.rs:124-137]().
3.  **Guest Invocation**: The guest `ProtocolClient` receives the request and invokes the function provided to `defineHarness`.
4.  **Host Callbacks**: The guest performs its logic, making callback requests to the host for tools (handled by `execute_runtime_request`) or events [crates/executor/src/typescript.rs:176-198]().
5.  **Completion**: Once the guest function resolves, the host receives a completion response and releases the lock for the next turn.

Sources: [crates/executor/src/typescript.rs:100-145](), [crates/exoharness/src/server.rs:28-140]()

---

# Page: HTTP Server and Remote Harness

# HTTP Server and Remote Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/executor/src/adapter/tools.rs](crates/executor/src/adapter/tools.rs)
- [crates/executor/src/conversation_events.rs](crates/executor/src/conversation_events.rs)
- [crates/exoharness/src/contract_tests.rs](crates/exoharness/src/contract_tests.rs)
- [crates/exoharness/src/http/client.rs](crates/exoharness/src/http/client.rs)
- [crates/exoharness/src/http/process.rs](crates/exoharness/src/http/process.rs)
- [crates/exoharness/src/http_tests.rs](crates/exoharness/src/http_tests.rs)
- [crates/exoharness/src/protocol.rs](crates/exoharness/src/protocol.rs)
- [crates/exoharness/src/server.rs](crates/exoharness/src/server.rs)

</details>



The Exo system supports remote access and distributed execution through a JSONL-over-HTTP protocol. This architecture allows for a "split-brain" execution model where metadata (event logs, bindings, secrets) is managed by a remote harness server while heavy compute or sensitive sandboxes run locally.

## ExoHarnessServer and Protocol

The `ExoHarnessServer` is the core provider for remote access. It implements a request/response protocol over a stream (typically HTTP or stdio) using JSONL.

### Protocol Structure
The protocol uses a structured `Request` and `Response` pattern defined in [crates/exoharness/src/protocol.rs:79-499]().
- **ClientMessage**: Wraps a `Request` with a unique `u64` ID [crates/exoharness/src/protocol.rs:62-64]().
- **ServerMessage**: Returns a `Response` associated with the request ID, along with success status and optional error strings [crates/exoharness/src/protocol.rs:68-75]().
- **SandboxScope**: Many requests (like creating sandboxes or starting processes) are scoped to an `Agent`, `Conversation`, or specific `Turn` [crates/exoharness/src/protocol.rs:34-48]().

### Server Implementation
The `ExoHarnessServer` takes any implementation of the `ExoHarness` trait and maps incoming `Request` enums to the corresponding trait methods [crates/exoharness/src/server.rs:19-26]().

| Request Type | Description |
| :--- | :--- |
| `ListAgents` | Retrieves all registered agents from the underlying harness [crates/exoharness/src/server.rs:30-38](). |
| `NewConversation` | Creates a new conversation under a specific agent [crates/exoharness/src/server.rs:104-113](). |
| `CreateSandbox` | Provisions a new sandbox within the provided `SandboxScope` [crates/exoharness/src/server.rs:144-146](). |
| `ConversationAddEvents` | Appends events to a specific conversation's event log [crates/exoharness/src/server.rs:240-244](). |

Sources: [crates/exoharness/src/protocol.rs:62-239](), [crates/exoharness/src/server.rs:19-157]()

## HttpExoHarness Client

The `HttpExoHarness` is a client-side implementation of the `ExoHarness` trait that communicates with a remote `ExoHarnessServer` over HTTP [crates/exoharness/src/http/client.rs:36-41]().

### Remote Process Management
Since HTTP is stateless, managing long-running interactive sandbox processes (with stdin/stdout/stderr) requires a polling and forwarding mechanism:
1. **Stdout/Stderr Polling**: The client spawns an event poller (`spawn_http_sandbox_process_event_poller`) that repeatedly calls `GetSandboxProcessEvents` to stream output back to local `DuplexStream` pipes [crates/exoharness/src/http/process.rs:27-123]().
2. **Stdin Forwarding**: A forwarder task (`spawn_http_sandbox_process_stdin_forwarder`) watches a local stdin pipe and sends `WriteSandboxProcessInput` requests to the server [crates/exoharness/src/http/process.rs:125-171]().

### Data Flow: Remote Request Execution
The following diagram illustrates how a client request for a sandbox process is handled across the network.

**Diagram: Remote Sandbox Process Execution Flow**
```mermaid
sequenceDiagram
    participant Client as "HttpExoHarness"
    participant Server as "ExoHarnessServer"
    participant Harness as "ExoHarness (Remote Implementation)"
    participant Sandbox as "ManagedSandbox (Remote)"

    Client->>Server: "Request::StartSandboxProcess { scope, request }"
    Server->>Harness: "start_sandbox_process(scope, request)"
    Harness->>Sandbox: "exec(command)"
    Sandbox-->>Harness: "Process Started"
    Harness-->>Server: "SandboxProcessRecord"
    Server-->>Client: "Response::SandboxProcess { process }"

    par Polling Output
        loop every 50ms
            Client->>Server: "Request::GetSandboxProcessEvents { query }"
            Server->>Harness: "get_sandbox_process_events(query)"
            Harness-->>Server: "Vec<SandboxProcessEvent>"
            Server-->>Client: "Response::SandboxProcessEvents"
        end
    and Forwarding Input
        Client->>Server: "Request::WriteSandboxProcessInput { data }"
        Server->>Harness: "write_sandbox_process_input(data)"
        Harness->>Sandbox: "stdin.write(data)"
    end
```
Sources: [crates/exoharness/src/http/client.rs:62-103](), [crates/exoharness/src/http/process.rs:27-123](), [crates/exoharness/src/http/process.rs:125-171]()

## Canonical Event Management via HTTP

The HTTP harness maintains the integrity of the conversation log even when events originate from host-side services (like adapters).

### Host Event Recording
Host components, such as the adapter runner, use the harness to append `EventData::Custom` records. This ensures the event log remains the single immutable source of truth for agent history [crates/executor/src/conversation_events.rs:1-5]().

Common host events include:
- `host_reboot`: Explicit restart of host services [crates/executor/src/conversation_events.rs:20]().
- `adapter_runner_started`: Unplanned or planned start of the adapter runner [crates/executor/src/conversation_events.rs:21-23]().
- `rebuild_and_restart_exo`: Outcome of a self-update operation [crates/executor/src/conversation_events.rs:31]().

### Thread and Conversation Compatibility
The HTTP harness and server support both the modern `Thread` API and the legacy `Conversation` API, ensuring backward compatibility during transitions [crates/exoharness/src/contract_tests.rs:19-114]().

**Diagram: Entity Mapping for Remote Harness**
```mermaid
graph TD
    subgraph "Code Entity Space"
        Client["HttpExoHarness (client.rs)"]
        Server["ExoHarnessServer (server.rs)"]
        Proto["protocol.rs"]
        Proc["process.rs"]
    end

    subgraph "Natural Language Space"
        Req["JSONL Request"]
        Res["JSONL Response"]
        Poll["Output Polling Loop"]
        Fwd["Stdin Forwarding"]
    end

    Client -- "sends" --> Req
    Req -- "defined in" --> Proto
    Server -- "processes" --> Req
    Server -- "returns" --> Res
    Res -- "defined in" --> Proto
    Client -- "handles" --> Res
    
    Client -- "spawns" --> Poll
    Client -- "spawns" --> Fwd
    Poll -- "calls" --> Proc
    Fwd -- "calls" --> Proc
```
Sources: [crates/exoharness/src/http/client.rs:106-173](), [crates/exoharness/src/contract_tests.rs:19-114](), [crates/executor/src/conversation_events.rs:169-179]()

## Testing and Verification
The HTTP harness implementation is verified against the same core contract as the local `BasicExoHarness` to ensure feature parity, including:
- **CRUD Operations**: Agent and conversation creation/deletion [crates/exoharness/src/http_tests.rs:73-76]().
- **Event Tracking**: Ensuring `begin_turn` events are correctly persisted across the network [crates/exoharness/src/http_tests.rs:97-101]().
- **Sandbox Execution**: Running non-interactive commands in a remote-controlled local sandbox [crates/exoharness/src/http_tests.rs:129-179]().

Sources: [crates/exoharness/src/http_tests.rs:21-49](), [crates/exoharness/src/http_tests.rs:72-179]()

---

# Page: Sandbox System

# Sandbox System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [crates/exoharness/Cargo.toml](crates/exoharness/Cargo.toml)
- [crates/exoharness/src/sandbox.rs](crates/exoharness/src/sandbox.rs)
- [crates/exoharness/src/sandbox_provider/mod.rs](crates/exoharness/src/sandbox_provider/mod.rs)
- [crates/exoharness/src/sandbox_provider/process_bridge.rs](crates/exoharness/src/sandbox_provider/process_bridge.rs)
- [website/docs-src/concepts/sandboxes.md](website/docs-src/concepts/sandboxes.md)
- [website/docs-src/getting-started/sandboxed-conversation.md](website/docs-src/getting-started/sandboxed-conversation.md)

</details>



The **Sandbox System** is the execution substrate of the `exo` project, providing isolated environments where agents can execute shell commands, run code, and manage filesystems. It is designed to be provider-agnostic, allowing agents to operate seamlessly across local Docker containers, remote cloud environments, or microVMs.

## Core Abstractions

The system is built around a trait-based architecture that decouples the request for a sandbox from the specific technology used to provision it.

### ManagedSandboxBackend
The `ManagedSandboxBackend` trait defines the interface for creating or restoring sandboxes. It is responsible for taking a `SandboxRequest` and returning a `ManagedSandboxHandle`.
[crates/exoharness/src/sandbox.rs:171-184]() (Note: Interface details are defined in the trait implementation block).

### ManagedSandboxHandle
A `ManagedSandboxHandle` represents a running instance of a sandbox. It provides methods for executing commands (`exec`), starting long-running processes (`start_process`), and capturing the current state (`snapshot`).
[crates/exoharness/src/sandbox.rs:144-168]()

### Sandbox Specification
Sandboxes are defined by a `SandboxSpec`, which includes:
*   **Image**: The base environment (e.g., a Docker image or VM rootfs).
*   **Mounts**: Host paths mapped into the guest environment.
*   **Durable Filesystems**: Persistent storage that survives sandbox restarts.
*   **Network Policy**: Whether the sandbox has internet access.
[crates/exoharness/src/sandbox.rs:80-88]()

## System Architecture

The following diagram illustrates how the Sandbox System bridges high-level agent requests to low-level provider implementations.

### Sandbox Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Run this code in a container'"]
        B["'Save my progress'"]
    end

    subgraph "Code Entity Space (crates/exoharness/src/sandbox.rs)"
        C["SandboxRequest"]
        D["ManagedSandboxBackend"]
        E["ManagedSandboxHandle"]
        F["SnapshotPayload"]
        G["SandboxCommand"]
    end

    subgraph "Providers (crates/exoharness/src/sandbox_provider/)"
        H["CliContainerSandboxBackend (Docker)"]
        I["DaytonaSandboxBackend"]
        J["FirecrackerSandboxBackend"]
        K["SmolvmSandboxBackend"]
    end

    A --> C
    C --> D
    D -- "acquire()" --> E
    E -- "exec(SandboxCommand)" --> G
    B -- "snapshot()" --> E
    E -- "produces" --> F
    D -. "implemented by" .-> H
    D -. "implemented by" .-> I
    D -. "implemented by" .-> J
    D -. "implemented by" .-> K
```
**Sources:** [crates/exoharness/src/sandbox.rs:80-115](), [crates/exoharness/src/sandbox.rs:122-125](), [crates/exoharness/src/sandbox_provider/mod.rs:70-93]()

## Execution Modes

The system supports two primary execution patterns:

1.  **Warm Execution**: A persistent sandbox (usually a container or VM) is kept running. Commands are executed inside this existing environment via `exec`. This is the default for most coding agents to maintain state between turns.
2.  **One-Shot Execution**: A sandbox is provisioned specifically for a single task and destroyed immediately after. This is specifically optimized in the `SmolvmSandboxBackend`.
[crates/exoharness/src/sandbox_provider/mod.rs:154-154]()
3.  **Durable Filesystems**: Sandboxes can mount persistent volumes that ensure data survives even if the underlying container is rotated.
[crates/exoharness/src/sandbox.rs:85-85]()

## Snapshot and Restore Mechanism

One of the most powerful features of the `exo` sandbox system is the ability to perform "Time Travel." By capturing a `SnapshotPayload`, the system can record the exact state of the filesystem and environment at a specific point in the event log.

*   **SnapshotFormat**: Identifies the format (e.g., `DockerImageTar`, `DaytonaRef`, `SmolvmMachinePack`, `FirecrackerHostRef`).
[crates/exoharness/src/sandbox.rs:137-151]()
*   **Teleportation**: Because snapshots are treated as opaque blobs with a `format` tag, the system can potentially "teleport" a state from one provider to another if a bridge exists.

For details on the snapshot pipeline and REPL commands like `/snapshot` and `/rewind`, see [Sandbox Snapshots and Time Travel](#3.2).

**Sources:** [crates/exoharness/src/sandbox.rs:117-151](), [crates/exoharness/src/sandbox.rs:165-180]()

## Supported Providers

The system supports a wide array of backends, configured via the provider registry.

| Provider | Type | Implementation |
| :--- | :--- | :--- |
| **Docker / AppleContainer** | Local | `CliContainerSandboxBackend` |
| **Local Process** | Local | `process_bridge` (via Python bridge) |
| **Firecracker** | Local VM | `FirecrackerSandboxBackend` |
| **SmolVM** | Local VM | `SmolvmSandboxBackend` |
| **Daytona** | Remote | `DaytonaSandboxBackend` |
| **E2B** | Remote | `E2bSandboxBackend` |
| **Vercel** | Remote | `VercelSandboxBackend` |

For details on configuring these providers, see [Sandbox Providers](#3.1). For microVM-specific details, see [Firecracker and SmolVM Providers](#3.4).

**Sources:** [crates/exoharness/src/sandbox_provider/mod.rs:70-160](), [crates/exoharness/src/sandbox_provider/process_bridge.rs:20-142](), [website/docs-src/concepts/sandboxes.md:15-24]()

## Sandbox Containers

Agents typically run inside specialized Docker images tailored for development tasks. The system uses default images for different providers, such as `daytonaio/sandbox:0.8.0` for Daytona or `node24` for Vercel.

For a catalog of available images and how to customize them, see [Sandbox Containers](#3.3).

**Sources:** [crates/exoharness/src/sandbox_provider/mod.rs:21-21](), [crates/exoharness/src/sandbox_provider/mod.rs:65-65]()

## Sandbox Lifecycle Logic

The lifecycle of a sandbox is often tied to its **Scope**:
*   **Conversation Scope**: A fresh sandbox is created for every conversation.
*   **Agent Scope**: A single sandbox is shared across all conversations for a specific agent, allowing for persistent tool installations and configurations.
[website/docs-src/concepts/sandboxes.md:42-49]()

### Lifecycle Sequence
```mermaid
sequenceDiagram
    participant H as HarnessExecutor
    participant B as ManagedSandboxBackend
    participant S as ManagedSandboxHandle

    H->>B: acquire(SandboxRequest)
    B-->>S: Create/Attach Instance
    H->>S: exec(SandboxCommand)
    S-->>H: SandboxCommandOutput
    Note over H,S: Optional: Snapshot for Time Travel
    H->>S: snapshot()
    S-->>H: SnapshotPayload (Bytes + Format)
    H->>S: stop()
```
**Sources:** [crates/exoharness/src/sandbox.rs:91-115](), [crates/exoharness/src/sandbox.rs:171-184](), [website/docs-src/concepts/sandboxes.md:50-57]()

---

# Page: Sandbox Providers

# Sandbox Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [crates/cli/tests/daytona_backend.rs](crates/cli/tests/daytona_backend.rs)
- [crates/cli/tests/e2b_backend.rs](crates/cli/tests/e2b_backend.rs)
- [crates/cli/tests/sprites_backend.rs](crates/cli/tests/sprites_backend.rs)
- [crates/cli/tests/vercel_backend.rs](crates/cli/tests/vercel_backend.rs)
- [crates/exoharness/Cargo.toml](crates/exoharness/Cargo.toml)
- [crates/exoharness/src/sandbox_provider/aws_agentcore.rs](crates/exoharness/src/sandbox_provider/aws_agentcore.rs)
- [crates/exoharness/src/sandbox_provider/daytona.rs](crates/exoharness/src/sandbox_provider/daytona.rs)
- [crates/exoharness/src/sandbox_provider/e2b.rs](crates/exoharness/src/sandbox_provider/e2b.rs)
- [crates/exoharness/src/sandbox_provider/mod.rs](crates/exoharness/src/sandbox_provider/mod.rs)
- [crates/exoharness/src/sandbox_provider/process_bridge.rs](crates/exoharness/src/sandbox_provider/process_bridge.rs)
- [crates/exoharness/src/sandbox_provider/sprites.rs](crates/exoharness/src/sandbox_provider/sprites.rs)
- [crates/exoharness/src/sandbox_provider/vercel.rs](crates/exoharness/src/sandbox_provider/vercel.rs)

</details>



Sandbox Providers implement the `ManagedSandboxBackend` trait, providing isolated execution environments for agents to run code and tools. Each provider handles the lifecycle of sandboxes—acquisition, execution, and optionally snapshotting—using different backends ranging from local Docker containers to specialized remote cloud environments.

## Architecture Overview

The sandbox system is built around two primary traits defined in `crates/exoharness/src/sandbox.rs`:

1.  **`ManagedSandboxBackend`**: A factory for acquiring sandboxes. It handles finding existing "warm" sandboxes or creating new ones based on a `SandboxRequest` [[crates/exoharness/src/sandbox.rs:171-184]]().
2.  **`ManagedSandboxHandle`**: A handle to an active sandbox instance, supporting command execution (`exec`), interactive process management (`start_process`), and state capture (`snapshot`) [[crates/exoharness/src/sandbox.rs:144-168]]().

### Sandbox Acquisition Flow

The following diagram illustrates how the `ExoHarness` resolves a sandbox request into a provider-specific handle.

**Sandbox Provider Resolution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User/Agent Request"]
        Config["CLI Provider Config"]
    end

    subgraph "Code Entity Space"
        Req["SandboxRequest"]
        Registry["SandboxProviderConfig (Binding)"]
        BackendTrait["ManagedSandboxBackend (Trait)"]
        
        Docker["CliContainerSandboxBackend"]
        Local["LocalProcessBackend"]
        Daytona["DaytonaSandboxBackend"]
        E2B["E2bSandboxBackend"]
        Sprites["SpritesSandboxBackend"]
        Vercel["VercelSandboxBackend"]
        AWS["AwsAgentCoreSandboxBackend"]
    end

    User --> Req
    Config --> Registry
    Req --> BackendTrait
    
    BackendTrait -- "impl" --> Docker
    BackendTrait -- "impl" --> Local
    BackendTrait -- "impl" --> Daytona
    BackendTrait -- "impl" --> E2B
    BackendTrait -- "impl" --> Sprites
    BackendTrait -- "impl" --> Vercel
    BackendTrait -- "impl" --> AWS
    
    Registry -- "Configures" --> BackendTrait
```
**Sources:** [[crates/exoharness/src/sandbox.rs:87-92]](), [[crates/exoharness/src/sandbox.rs:171-184]]()

---

## Supported Providers

### 1. Docker / AppleContainer (`CliContainerSandboxBackend`)
This is the default provider for local development. It uses the system's `docker` or `container` (AppleContainer) CLI to manage OCI containers.

*   **Implementation**: `CliContainerSandboxBackend` in `crates/exoharness/src/sandbox.rs`.
*   **Key Features**: Supports full filesystem snapshots via `docker commit` and `docker save` [[crates/exoharness/src/sandbox.rs:128-131]]().
*   **Networking**: Uses a dedicated `exo-default` network bridge [[crates/exoharness/src/sandbox.rs:209]]().
*   **Warm Sandboxes**: Keeps containers alive with `sleep infinity` to allow rapid subsequent tool calls [[crates/exoharness/src/sandbox.rs:210]]().

**Sources:** [[crates/exoharness/src/sandbox.rs:191-207]](), [[crates/exoharness/src/sandbox_provider/mod.rs:81-83]]()

### 2. LocalProcess
Runs commands directly on the host machine without isolation. 

*   **Implementation**: `LocalProcessBackend`.
*   **Use Case**: Testing and lightweight harnesses where isolation is not required.
*   **Warning**: This provider has no security boundary; the agent can access the host filesystem and environment.

**Sources:** [[crates/exoharness/src/sandbox_provider/mod.rs:55]]()

### 3. Daytona
A remote-container backend that speaks to the Daytona REST API via `reqwest` [[crates/exoharness/src/sandbox_provider/daytona.rs:1-2]]().

*   **Implementation**: `DaytonaSandboxBackend` in `crates/exoharness/src/sandbox_provider/daytona.rs:71-76]().
*   **Mechanism**: Finds sandboxes by labels (`WARM_SANDBOX_KEY_LABEL` and `WARM_SANDBOX_SPEC_HASH_LABEL`) to support persistence across sessions [[crates/exoharness/src/sandbox_provider/daytona.rs:108-136]]().
*   **Teleportation**: Supports restoring `SnapshotFormat::DockerImageTar` payloads, allowing a local Docker sandbox to be "teleported" to Daytona [[crates/exoharness/src/sandbox_provider/daytona.rs:8-10]]().
*   **Toolbox**: Per-sandbox operations like `exec` route through Daytona's toolbox proxy host [[crates/exoharness/src/sandbox_provider/daytona.rs:43-45]]().

**Sources:** [[crates/exoharness/src/sandbox_provider/daytona.rs:57-102]](), [[crates/cli/tests/daytona_backend.rs:95-145]]()

### 4. E2B
Integrates with E2B's specialized sandboxes for AI agents.

*   **Implementation**: `E2bSandboxBackend` in `crates/exoharness/src/sandbox_provider/e2b.rs:65-72]().
*   **Configuration**: Requires an `api_key` and a `template_id` [[crates/exoharness/src/sandbox_provider/e2b.rs:46-55]]().
*   **Persistence**: Uses sandbox `metadata` (same keys as Docker/Daytona labels) for cross-process resume [[crates/exoharness/src/sandbox_provider/e2b.rs:4-6]]().
*   **Envd**: Uses the `envd` Connect API for command execution [[crates/exoharness/src/sandbox_provider/e2b.rs:3-4]]().

**Sources:** [[crates/exoharness/src/sandbox_provider/e2b.rs:74-92]](), [[crates/cli/tests/e2b_backend.rs:82-113]]()

### 5. Sprites
Cloud-native sandboxes provided by Sprites.dev.

*   **Implementation**: `SpritesSandboxBackend` in `crates/exoharness/src/sandbox_provider/sprites.rs:66-73]().
*   **Lifecycle**: Uses the Sprites REST API for lifecycle and WebSocket exec for streaming processes [[crates/exoharness/src/sandbox_provider/sprites.rs:3-5]]().
*   **Resume**: Uses a deterministic sprite name derived from `SandboxKey` + spec hash [[crates/exoharness/src/sandbox_provider/sprites.rs:5-7]]().
*   **Auth**: Supports configurable `url_auth` (e.g., `sprite` or `public`) [[crates/exoharness/src/sandbox_provider/sprites.rs:47-56]]().

**Sources:** [[crates/exoharness/src/sandbox_provider/sprites.rs:75-98]](), [[crates/cli/tests/sprites_backend.rs:81-103]]()

### 6. Vercel
Uses Vercel's Sandbox API for ephemeral execution.

*   **Implementation**: `VercelSandboxBackend` in `crates/exoharness/src/sandbox_provider/vercel.rs:40-45]().
*   **Resumption**: Uses the `resume=true` query parameter to reconnect to existing named sandboxes [[crates/exoharness/src/sandbox_provider/vercel.rs:71-82]]().
*   **Networking**: Supports `deny-all` network policies via `VercelNetworkPolicy` [[crates/exoharness/src/sandbox_provider/vercel.rs:124-129]]().

**Sources:** [[crates/exoharness/src/sandbox_provider/vercel.rs:47-65]](), [[crates/exoharness/src/sandbox_provider/vercel.rs:162-181]]()

### 7. AWS AgentCore
Integrates with AWS Bedrock AgentCore runtime sessions.

*   **Implementation**: `AwsAgentCoreSandboxBackend` in `crates/exoharness/src/sandbox_provider/aws_agentcore.rs:40-46]().
*   **Credentials**: Supports explicit `access_key_id` and `secret_access_key` or environment-based discovery [[crates/exoharness/src/sandbox_provider/aws_agentcore.rs:33-38]]().
*   **Session Mapping**: Maps `SandboxRequest` keys to `runtime_session_id` strings [[crates/exoharness/src/sandbox_provider/aws_agentcore.rs:103-118]]().
*   **Execution**: Implements `exec` and `start_process` via the Bedrock AgentCore SDK [[crates/exoharness/src/sandbox_provider/aws_agentcore.rs:164-182]]().

**Sources:** [[crates/exoharness/src/sandbox_provider/aws_agentcore.rs:48-90]](), [[crates/exoharness/src/sandbox_provider/aws_agentcore.rs:158-201]]()

---

## Configuration and Bindings

Sandbox providers are configured via `Binding::SandboxProviderConfig`. This binding maps a provider type to its specific credentials and endpoint settings.

**Provider Configuration Flow**
```mermaid
sequenceDiagram
    participant CLI as exo provider configure
    participant Harness as ExoHarness
    participant Store as .exo/bindings/
    participant Backend as ManagedSandboxBackend

    CLI->>Harness: put_binding(Binding::SandboxProviderConfig)
    Harness->>Store: Persist JSON Record
    Note over Harness, Backend: On Sandbox Acquisition
    Harness->>Store: Load SandboxProviderConfig
    Harness->>Backend: Initialize with Config (API Keys, URLs)
    Backend-->>Harness: Return Arc<dyn ManagedSandboxBackend>
```
**Sources:** [[crates/exoharness/src/sandbox.rs:171-184]](), [[crates/exoharness/src/sandbox_provider/mod.rs:1-2]]()

### Snapshot Formats

The `SnapshotFormat` enum identifies how a sandbox's state is serialized or referenced:

| Format | Description | Backends |
| :--- | :--- | :--- |
| `DockerImageTar` | OCI image layers (output of `docker save`) | Docker, Daytona (Restore) |
| `DaytonaRef` | JSON manifest naming a snapshot in Daytona's registry | Daytona |
| `E2bRef` | JSON manifest pointing at an E2B snapshot template id | E2B |
| `SpritesRef` | JSON manifest pointing at a Sprites checkpoint id | Sprites |

**Sources:** [[crates/exoharness/src/sandbox.rs:117-141]](), [[crates/exoharness/src/sandbox_provider/daytona.rs:5-10]](), [[crates/exoharness/src/sandbox_provider/e2b.rs:59-63]](), [[crates/exoharness/src/sandbox_provider/sprites.rs:60-64]]()

### The Process Bridge
For remote backends that only support one-shot execution (like Vercel or AWS), Exo uses a Python-based `process_bridge.rs` [[crates/exoharness/src/sandbox_provider/process_bridge.rs:20-196]](). This script is injected into the sandbox to provide a TCP-based JSON-RPC interface for managing long-running interactive processes (stdin/stdout/stderr) [[crates/exoharness/src/sandbox_provider/process_bridge.rs:148-177]]().

**Sources:** [[crates/exoharness/src/sandbox_provider/process_bridge.rs:17-18]](), [[crates/exoharness/src/sandbox_provider/aws_agentcore.rs:17-18]](), [[crates/exoharness/src/sandbox_provider/vercel.rs:28]]()

---

# Page: Sandbox Snapshots and Time Travel

# Sandbox Snapshots and Time Travel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/tests/sandbox_start_process_live.rs](crates/cli/tests/sandbox_start_process_live.rs)
- [crates/cli/tests/snapshot_round_trip_daytona.rs](crates/cli/tests/snapshot_round_trip_daytona.rs)
- [crates/cli/tests/teleport_docker_to_daytona.rs](crates/cli/tests/teleport_docker_to_daytona.rs)
- [exoharness/docs/sandbox-snapshots.md](exoharness/docs/sandbox-snapshots.md)
- [website/docs-src/concepts/time-travel.md](website/docs-src/concepts/time-travel.md)

</details>



Sandbox snapshots allow the system to capture the exact filesystem state of a running container and persist it for later restoration. This mechanism enables "Time Travel" within a conversation, allowing users or agents to rewind a sandbox to a known-good state or "teleport" a live environment between different infrastructure providers (e.g., from a local Docker daemon to a remote Daytona instance) [exoharness/docs/sandbox-snapshots.md:7-13]().

## Snapshot Pipeline

The snapshot process is orchestrated by the `ConversationHandle`, which bridges the high-level user request with the low-level `ManagedSandboxBackend` implementation [exoharness/docs/sandbox-snapshots.md:48-61]().

### Data Flow: Capture to Persistence
1.  **Request**: The process begins when `ConversationHandle::snapshot_sandbox(id)` is called [exoharness/docs/sandbox-snapshots.md:21-22]().
2.  **Capture**: The harness locates the `ManagedSandboxHandle` for the running sandbox and invokes its `snapshot()` method [exoharness/docs/sandbox-snapshots.md:53-54]().
3.  **Payload**: The backend produces a `SnapshotPayload` containing a `SnapshotFormat` (the format tag) and the raw `Bytes` of the filesystem [exoharness/docs/sandbox-snapshots.md:71-75]().
4.  **Storage**: The `ExoHarness` persists these bytes as a `payload.bin` file and a `manifest.json` sidecar within the conversation's artifact directory [exoharness/docs/sandbox-snapshots.md:58-59]().
5.  **Event**: A `SandboxSnapshotted` event is appended to the conversation log to record the new state [exoharness/docs/sandbox-snapshots.md:65-66]().

### Data Flow: Restore and Rewind
1.  **Request**: `ConversationHandle::start_sandbox` is called with a `snapshot_id` [exoharness/docs/sandbox-snapshots.md:23-25]().
2.  **Materialization**: The harness loads the manifest and payload from disk [exoharness/docs/sandbox-snapshots.md:61-62]().
3.  **Acquisition**: It calls `ManagedSandboxBackend::acquire_from_snapshot`, passing the payload. The backend uses the payload to provision a new container instance [exoharness/docs/sandbox-snapshots.md:61-62]().

### Snapshot Implementation Bridge
The following diagram maps the logical snapshot concepts to the specific Rust entities that implement them.

**Diagram: Snapshot Implementation Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Snapshot Request"]
        B["Filesystem State"]
        C["Snapshot Record"]
        D["Restoration"]
    end

    subgraph "Code Entity Space"
        A --> E["ConversationHandle::snapshot_sandbox"]
        B --> F["SnapshotPayload"]
        C --> G["StoredSnapshotManifest"]
        D --> H["ManagedSandboxBackend::acquire_from_snapshot"]
    end
    
    E -- "calls" --> I["ManagedSandboxHandle::snapshot"]
    I -- "returns" --> F
    F -- "stored as" --> G
    G -- "read by" --> H
```
**Sources:** [exoharness/docs/sandbox-snapshots.md:48-75](), [crates/cli/tests/teleport_docker_to_daytona.rs:105-118]()

---

## Snapshot Formats

The `SnapshotFormat` defines how the `bytes` in a `SnapshotPayload` should be interpreted by a backend. It is an open string newtype to allow for backend-specific and versioned formats [exoharness/docs/sandbox-snapshots.md:78-98]().

| Format | Producer | Consumers |
| :--- | :--- | :--- |
| `docker-image-tar` | Docker | Docker, Daytona |
| `daytona-ref` | Daytona | Daytona |
| `e2b-ref` | E2B | E2B |
| `sprites-ref` | Sprites | Sprites |
| `smolvm-machine-pack` | SmolVM | SmolVM |
| `firecracker-host-ref`| Firecracker | Firecracker, Firecracker-over-Lima |

### Docker Implementation Details
The Docker backend uses a `commit` and `save` pipeline:
1.  **Commit**: Runs `docker commit -p <container> exo-snap-<uuid>` to create a new image from the container's current layers, pausing the container to ensure filesystem consistency [exoharness/docs/sandbox-snapshots.md:115-117]().
2.  **Save**: Runs `docker save exo-snap-<uuid>` to export the image as a tarball captured into `Bytes` [exoharness/docs/sandbox-snapshots.md:118-119]().
3.  **Cleanup**: The local image is removed (`docker image rm`) after the bytes are captured. The canonical store lives in exoharness storage [exoharness/docs/sandbox-snapshots.md:120-122]().

**Sources:** [exoharness/docs/sandbox-snapshots.md:99-107](), [exoharness/docs/sandbox-snapshots.md:109-122]()

---

## The Teleportation Bridge

Teleportation is a specialized use of the snapshot/restore pipeline where a snapshot taken on one provider is restored on another [exoharness/docs/sandbox-snapshots.md:29-32]().

### Docker-to-Daytona Bridge
The flagship teleportation path moves a local Docker sandbox to the Daytona cloud.
1.  **Source**: A snapshot is taken using the Docker backend, resulting in a `docker-image-tar` payload in exoharness storage [crates/cli/tests/teleport_docker_to_daytona.rs:6-7]().
2.  **Teleport**: The user calls `start_sandbox` with `provider: Some(SandboxProvider::Daytona)` [crates/cli/tests/teleport_docker_to_daytona.rs:111-116]().
3.  **Bridge**: The Daytona backend's bridge implementation performs `docker load` -> `daytona snapshot push` -> `create` to resume the sandbox remotely with files intact [crates/cli/tests/teleport_docker_to_daytona.rs:8-12]().

**Sources:** [exoharness/docs/sandbox-snapshots.md:29-32](), [crates/cli/tests/teleport_docker_to_daytona.rs:1-12]()

---

## REPL Integration

The interactive REPL provides slash commands to manage sandbox state without leaving the chat interface [exoharness/docs/sandbox-snapshots.md:26-28]().

| Command | Action | Implementation Detail |
| :--- | :--- | :--- |
| `/snapshot` | Captures the current sandbox. | Triggers `ConversationHandle::snapshot_sandbox` |
| `/rewind <id>` | Reverts to a specific snapshot. | Triggers `start_sandbox` with `snapshot_id` |
| `/teleport <p>` | Snapshots and restores to a new provider. | Triggers `start_sandbox` with provider override |

### REPL Command Logic
The REPL handles these commands by interacting with the `ConversationHandle` and monitoring the event log for completion.

**Diagram: REPL Slash Command Flow**
```mermaid
sequenceDiagram
    participant User
    participant ChatRepl
    participant ConversationHandle
    participant ManagedSandboxHandle

    User->>ChatRepl: "/snapshot"
    ChatRepl->>ConversationHandle: snapshot_sandbox(id)
    ConversationHandle->>ManagedSandboxHandle: snapshot()
    ManagedSandboxHandle-->>ConversationHandle: SnapshotPayload { format, bytes }
    ConversationHandle->>ConversationHandle: Persist manifest.json + payload.bin
    ConversationHandle-->>ChatRepl: SandboxSnapshotted Event
    ChatRepl->>User: "Snapshot captured"
```
**Sources:** [exoharness/docs/sandbox-snapshots.md:26-28](), [exoharness/docs/sandbox-snapshots.md:48-61]()

---

## On-Disk Storage Layout

Snapshots are stored as artifacts within the agent's conversation directory structure [exoharness/docs/sandbox-snapshots.md:141-145]().

```text
.exo/
└── agents/
    └── <agent_id>/
        └── conversations/
            └── <conversation_id>/
                └── snapshots/
                    └── <snapshot_id>/
                        ├── manifest.json  # StoredSnapshotManifest
                        └── payload.bin    # Raw filesystem blob
```

### Manifest Schema
The `manifest.json` contains metadata required to reconstruct the sandbox environment, including the format and original sandbox ID [exoharness/docs/sandbox-snapshots.md:58-61]().

**Sources:** [exoharness/docs/sandbox-snapshots.md:139-145](), [crates/cli/tests/teleport_docker_to_daytona.rs:44-55]()

---

# Page: Sandbox Containers

# Sandbox Containers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/exoharness/src/sandbox.rs](crates/exoharness/src/sandbox.rs)
- [exoharness/containers/pi-sandbox/Dockerfile](exoharness/containers/pi-sandbox/Dockerfile)
- [exoharness/docs/coding-agent-harnesses.md](exoharness/docs/coding-agent-harnesses.md)
- [exoharness/examples/typescript/pi-harness.ts](exoharness/examples/typescript/pi-harness.ts)
- [exoharness/scripts/agent-harness-e2e.ts](exoharness/scripts/agent-harness-e2e.ts)

</details>



Sandbox containers provide the execution environment for coding agents, ensuring that shell commands, file manipulations, and tool executions occur in isolated, reproducible environments. The `exo` project provides several pre-built Docker/OCI images tailored for specific agent behaviors and harness requirements.

## Overview of Sandbox Images

The system supports several specialized images designed to match the expectations of different coding agent implementations. These images are typically specified during agent creation or via the `HarnessSelection` logic in the CLI.

| Image Name | Purpose | Included Tools/Runtimes |
| :--- | :--- | :--- |
| `exo-codex-sandbox` | General-purpose coding environment for the Codex harness. | Node.js, Python, standard build tools. |
| `exo-claude-code-sandbox` | Optimized for Claude Code style interactions. | Standard Unix utilities and Node.js environment. |
| `exo-cursor-sdk-sandbox` | Environment for agents utilizing the Cursor SDK. | SDK-specific dependencies and development headers. |
| `exo-pi-sandbox` | Environment for the Pi coding agent. | `pi` binary, `node:22-bookworm-slim` base, `ripgrep`, `git`. |

Sources: [exoharness/docs/coding-agent-harnesses.md:55-56](), [exoharness/docs/coding-agent-harnesses.md:84-85](), [exoharness/docs/coding-agent-harnesses.md:114-114](), [exoharness/docs/coding-agent-harnesses.md:144-145](), [exoharness/containers/pi-sandbox/Dockerfile:1-25]()

## Image Selection and Configuration

The `exo` CLI maps high-level harness selections to specific sandbox images. This mapping is handled during agent creation and can be automated via presets.

### Automatic Selection Logic
When a user specifies a harness preset (e.g., `--harness codex`), the CLI and associated E2E scripts resolve the corresponding Docker image tag.

*   **Codex:** Uses `exo-codex-sandbox:latest` [exoharness/scripts/agent-harness-e2e.ts:98-98]().
*   **Claude Code:** Uses `exo-claude-code-sandbox:latest` [exoharness/scripts/agent-harness-e2e.ts:107-107]().
*   **Cursor:** Uses `exo-cursor-sdk-sandbox:latest` [exoharness/scripts/agent-harness-e2e.ts:125-125]().
*   **Pi:** Uses `exo-pi-sandbox:latest` [exoharness/scripts/agent-harness-e2e.ts:116-116]().

### Default Specification
The `SandboxSpec` struct defines the requirements for these containers, including the base `image`, `mounts`, and `network` policy [crates/exoharness/src/sandbox.rs:80-88]().

Sources: [exoharness/scripts/agent-harness-e2e.ts:91-132](), [crates/exoharness/src/sandbox.rs:80-88]()

## Implementation: Pi Sandbox Usage

The `pi-harness.ts` demonstrates how a sandbox container is utilized to run a third-party agent binary. Instead of complex host-side logic, the harness spawns the `pi` binary inside the sandbox and communicates via `stdin`/`stdout`.

### Sandbox Lifecycle in Pi
1.  **Environment Setup:** The harness resolves API keys (e.g., `OPENAI_API_KEY`) and injects them into the sandbox environment via `piEnv` [exoharness/examples/typescript/pi-harness.ts:70-81]().
2.  **Process Execution:** It calls `context.startSandboxProcess` with the command `pi --mode json` [exoharness/examples/typescript/pi-harness.ts:219-222]().
3.  **Data Flow:** The harness writes the conversation transcript to the process `stdin` and parses JSON objects from `stdout` to materialize events [exoharness/examples/typescript/pi-harness.ts:225-229]().

### Pi Sandbox Flow
The following diagram illustrates how the `TypeScriptHarness` interacts with the Docker-backed sandbox to execute the Pi agent.

**Sandbox Interaction Architecture**
```mermaid
graph TD
    subgraph "Host Space (Rust/TS)"
        A["pi-harness.ts"] -- "calls" --> B["TurnContext.startSandboxProcess"]
        B -- "requests" --> C["ManagedSandboxBackend"]
    end

    subgraph "Sandbox Container (Docker)"
        D["exo-pi-sandbox Image"]
        E["pi binary (JSON mode)"]
        F["/home/exo/workspace"]
        
        D --> E
        D --> F
    end

    C -- "spawns" --> D
    A -- "stdin: Transcript" --> E
    E -- "stdout: JSON Lines" --> A
```
Sources: [exoharness/examples/typescript/pi-harness.ts:207-229](), [exoharness/containers/pi-sandbox/Dockerfile:21-25]()

## Specifying Containers via Agent Configuration

The sandbox image is defined within the `SandboxSpec`, which is part of the `SandboxRequest` used to initialize a session [crates/exoharness/src/sandbox.rs:90-96]().

### Configuration Attributes
| Field | Type | Description |
| :--- | :--- | :--- |
| `image` | `String` | The Docker image tag (e.g., `exo-codex-sandbox:latest`). |
| `network` | `SandboxNetworkPolicy` | Whether the container has internet access (`Enabled`/`Disabled`). |
| `default_workdir` | `String` | The starting directory for commands (e.g., `/workspace`). |

### CLI Example
To create an agent with a specific sandbox image manually:
```bash
exo agent create "My Agent" --harness typescript --module my-harness.ts --sandbox-image my-custom-image:latest
```
This configuration is captured in the `HarnessDefinition` and used by the executor to provision the environment [exoharness/scripts/agent-harness-e2e.ts:221-235]().

**Data Flow: Configuration to Container**
```mermaid
graph LR
    subgraph "Configuration Space"
        H["HarnessDefinition"] -- "contains" --> I["image"]
    end

    subgraph "Code Entity Space"
        I -- "passed to" --> J["SandboxSpec"]
        J -- "wrapped in" --> K["SandboxRequest"]
        K -- "consumed by" --> L["ManagedSandboxBackend::acquire"]
    end

    L -- "executes" --> M["docker run [image]"]
```
Sources: [crates/exoharness/src/sandbox.rs:80-96](), [exoharness/scripts/agent-harness-e2e.ts:221-235]()

## Sandbox Capabilities

The pre-built containers are configured to support the following core `exo` features:
*   **Persistence:** Durable filesystems can be attached to the sandbox, mapping host paths to guest paths via `SandboxMount` [crates/exoharness/src/sandbox.rs:65-71]().
*   **Snapshotting:** Sandboxes support snapshots, allowing the state to be saved as a `SnapshotPayload` (e.g., `DockerImageTar`) and restored later [crates/exoharness/src/sandbox.rs:121-139]().
*   **Multi-Platform:** Images are typically built for `linux/arm64` to support Apple Silicon via the Apple container backend [exoharness/docs/coding-agent-harnesses.md:53-54]().

Sources: [crates/exoharness/src/sandbox.rs:65-71](), [crates/exoharness/src/sandbox.rs:121-139](), [exoharness/docs/coding-agent-harnesses.md:53-54]()

---

# Page: Firecracker and SmolVM Providers

# Firecracker and SmolVM Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/tests/smolvm_harness_e2e.rs](crates/cli/tests/smolvm_harness_e2e.rs)
- [crates/cli/tests/smolvm_sandbox_live.rs](crates/cli/tests/smolvm_sandbox_live.rs)
- [crates/exoharness/src/sandbox_provider/firecracker.rs](crates/exoharness/src/sandbox_provider/firecracker.rs)
- [crates/exoharness/src/sandbox_provider/firecracker_bridge.rs](crates/exoharness/src/sandbox_provider/firecracker_bridge.rs)
- [crates/exoharness/src/sandbox_provider/firecracker_image.rs](crates/exoharness/src/sandbox_provider/firecracker_image.rs)
- [crates/exoharness/src/sandbox_provider/firecracker_lima.rs](crates/exoharness/src/sandbox_provider/firecracker_lima.rs)
- [crates/exoharness/src/sandbox_provider/firecracker_tests.rs](crates/exoharness/src/sandbox_provider/firecracker_tests.rs)
- [crates/exoharness/src/sandbox_provider/smolvm.rs](crates/exoharness/src/sandbox_provider/smolvm.rs)
- [crates/firecracker-guest/src/main.rs](crates/firecracker-guest/src/main.rs)
- [crates/firecracker-protocol/src/lib.rs](crates/firecracker-protocol/src/lib.rs)
- [fuzz/README.md](fuzz/README.md)
- [support/firecracker/README.md](support/firecracker/README.md)

</details>



Exo provides two primary microVM-based sandbox backends for high-security, hardware-isolated execution: **Firecracker** and **SmolVM**. While standard container backends share the host kernel, these providers boot a dedicated Linux kernel for every sandbox, offering superior isolation for untrusted code execution.

## Firecracker MicroVM Provider

The `FirecrackerSandboxBackend` implements the `ManagedSandboxBackend` trait for Linux hosts using AWS Firecracker [crates/exoharness/src/sandbox_provider/firecracker.rs:45-52](). It is designed for production-grade isolation following upstream security guidance, utilizing the `jailer` for process-level containment [crates/exoharness/src/sandbox_provider/firecracker.rs:1-5]().

### Architecture and Data Flow

The Firecracker provider uses a multi-layered communication stack. The host manages the VMM process via a Unix socket, while a custom Rust-based guest agent (`exo-firecracker-guest`) runs as PID 1 inside the VM [support/firecracker/README.md:101-109]().

#### Host-Guest Protocol Stack
Communication occurs over `AF_VSOCK` using a length-prefixed JSON protocol [crates/exoharness/src/sandbox_provider/firecracker.rs:27-30]().

| Layer | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Host Backend** | `FirecrackerSandboxBackend` | Manages VMM lifecycle, networking, and jailer configuration. |
| **Protocol** | `exo_firecracker_protocol` | Defines `GuestRequest` and `GuestResponse` envelopes [crates/firecracker-protocol/src/lib.rs:25-87](). |
| **Guest Agent** | `exo-firecracker-guest` | Static Rust binary serving as PID 1; handles mounts and process execution [support/firecracker/README.md:101-105](). |

#### System Entity Mapping
The following diagram maps high-level concepts to the specific Rust structs and files that implement them.

**Firecracker Entity Map**
```mermaid
graph TD
    subgraph "Host Space"
        A["FirecrackerSandboxBackend"] -->|spawns| B["jailer"]
        A -->|configures| C["FirecrackerConfig"]
        A -->|manages| D["FirecrackerSandboxHandle"]
    end

    subgraph "Guest Space"
        E["exo-firecracker-guest"] -->|PID 1| F["Workload Process"]
        E -->|mounts| G["OverlayFS (Base + Upper)"]
    end

    A <== "AF_VSOCK (Port 10052)" ==> E
    D -.->|path| H["crates/exoharness/src/sandbox_provider/firecracker.rs"]
    E -.->|path| I["crates/firecracker-guest/src/main.rs"]
```
*Sources: [crates/exoharness/src/sandbox_provider/firecracker.rs:45-74](), [support/firecracker/README.md:101-109]()*

### OCI Image Materialization
Unlike Docker, Firecracker consumes block devices. Exo includes a custom OCI materializer that converts registry images into `ext4` filesystems without requiring a container daemon [crates/exoharness/src/sandbox_provider/firecracker_image.rs:1-8]().

1.  **Resolution**: Resolves tags to immutable digests via `oci_client` [crates/exoharness/src/sandbox_provider/firecracker_image.rs:133-156]().
2.  **Download**: Pulls layers directly, verifying SHA-256 digests [crates/exoharness/src/sandbox_provider/firecracker_image.rs:149-151]().
3.  **Materialization**: Unpacks layers, strips unsafe attributes (setuid, xattrs), and builds an `ext4` image using `mkfs.ext4` [support/firecracker/README.md:42-55]().
4.  **Layering**: Uses a read-only base image hard-linked across VMs, with a sparse `ext4` upper layer for writes, joined via OverlayFS in the guest [support/firecracker/README.md:83-88]().

### Networking and Firewalling
Firecracker networking is implemented via TAP devices and `nftables` [support/firecracker/README.md:3-7]().
- **Isolation**: By default, egress is restricted to prevent access to link-local (169.254.x.x) and private ranges [crates/exoharness/src/sandbox_provider/firecracker.rs:122-134]().
- **Bridge**: A vsock-to-TCP bridge allows the host to connect to guest services [crates/exoharness/src/sandbox_provider/firecracker_bridge.rs:43-47]().

---

## SmolVM Provider

`SmolvmSandboxBackend` provides a local microVM backend that works on macOS, Linux, and Windows using `libkrun` (Hypervisor.framework / KVM / WHP) [crates/exoharness/src/sandbox_provider/smolvm.rs:1-5]().

### Execution Modes
SmolVM supports two primary modes defined in `SmolvmExecutionMode` [crates/exoharness/src/sandbox_provider/smolvm.rs:62-74]():

| Mode | Description |
| :--- | :--- |
| **OneShot** | Ephemeral VM per execution. State is persisted only via host mounts [crates/exoharness/src/sandbox_provider/smolvm.rs:67-68](). |
| **Warm** | Persistent machine identified by `SandboxKey`. Supports snapshots and faster subsequent starts [crates/exoharness/src/sandbox_provider/smolvm.rs:69-73](). |
| **Auto** | Automatically selects Warm if `idle_ttl` is set and the installed `smolvm` binary supports it [crates/exoharness/src/sandbox_provider/smolvm.rs:64-66](). |

### Capability Probing
The backend probes the `smolvm` binary at runtime to determine supported features, such as the `--label` flag for process reaping and version-specific support for warm modes [crates/exoharness/src/sandbox_provider/smolvm.rs:53-60]().

**SmolVM Logic Flow**
```mermaid
graph TD
    subgraph "SmolvmSandboxBackend"
        Start["acquire(request)"] --> Probe["capabilities()"]
        Probe --> Mode{"Execution Mode?"}
        Mode -- "OneShot" --> Ephemeral["Spawn ephemeral VM"]
        Mode -- "Warm" --> CheckMachine{"Machine exists?"}
        CheckMachine -- "No" --> Create["smolvm machine create"]
        CheckMachine -- "Yes" --> Exec["smolvm machine exec"]
    end

    subgraph "External"
        Create --> BIN["smolvm binary"]
        Exec --> BIN
    end

    Start -.->|source| J["crates/exoharness/src/sandbox_provider/smolvm.rs:118-147"]
```
*Sources: [crates/exoharness/src/sandbox_provider/smolvm.rs:93-106](), [crates/exoharness/src/sandbox_provider/smolvm.rs:161-167]()*

---

## Lima Bridge for macOS

Because Firecracker requires KVM (Linux-only), Exo provides a bridge to run Firecracker inside a Lima VM on macOS [crates/exoharness/src/sandbox_provider/firecracker_lima.rs:1-7]().

### Implementation
- **LimaBridgeManager**: Orchestrates a `limactl` instance and installs the `exo-firecracker-bridge` binary inside the guest [crates/exoharness/src/sandbox_provider/firecracker_lima.rs:61-71]().
- **Multiplexing**: Requests from the macOS host are serialized into `FirecrackerBridgeRequest` frames, sent over `ssh` to the Lima guest, and handled by a local `FirecrackerSandboxBackend` running inside Linux [crates/exoharness/src/sandbox_provider/firecracker_bridge.rs:28-71]().
- **Streaming**: Standard I/O and TCP streams are multiplexed over the bridge using `FirecrackerBridgeServerFrame` [crates/exoharness/src/sandbox_provider/firecracker_bridge.rs:127-152]().

*Sources: [crates/exoharness/src/sandbox_provider/firecracker_lima.rs:55-59](), [crates/exoharness/src/sandbox_provider/firecracker_bridge.rs:194-205]()*

---

# Page: CLI and REPL

# CLI and REPL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/src/main.rs](crates/cli/src/main.rs)
- [exo.sh](exo.sh)
- [setup.sh](setup.sh)

</details>



The `exo` CLI is the primary entry point for managing agents, conversations, and the underlying infrastructure. It provides a robust set of command-line tools for configuration and a terminal-based Interactive REPL (TUI) for direct agent communication. Orchestration of the various long-running processes (scheduler, adapters, and the REPL itself) is managed via the `exo.sh` script.

### High-Level Architecture

The CLI acts as a client to the `exoharness` substrate, either interacting with local filesystem-backed state via `BasicExoHarness` or communicating with a remote harness over HTTP via `HttpExoHarness` [crates/cli/src/main.rs:31-49]().

#### CLI to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User"]
        Cmd["Command Execution"]
        Chat["Interactive Session"]
    end

    subgraph "Code Entity Space"
        User -- "invokes" --> CLI["exo CLI (main.rs)"]
        CLI -- "loads" --> Env["CliEnvironment"]
        CLI -- "executes" --> CmdGroup["Commands Subcommand"]
        Chat -- "handled by" --> TUI["run_chat_repl"]
        
        TUI -- "interacts with" --> Harness["ExoHarness Trait"]
        Harness -- "impl" --> Basic["BasicExoHarness"]
        Harness -- "impl" --> Http["HttpExoHarness"]
    end
```
**Sources:** [crates/cli/src/main.rs:31-49](), [crates/cli/src/main.rs:63-65](), [crates/cli/src/main.rs:119-120]()

---

### CLI Command Groups

The `exo` binary is organized into several functional command groups defined in the `Commands` enum [crates/cli/src/main.rs:119-120](). Each group allows for fine-grained control over the system's state without requiring the interactive REPL.

| Group | Purpose | Key Commands |
| :--- | :--- | :--- |
| **`agent`** | Lifecycle management of agents. | `create`, `list`, `update`, `mount` |
| **`conversation`** | Managing chat sessions and history. | `create`, `fork`, `send`, `events`, `sandbox` |
| **`model`** | Provider and LLM registration. | `register` |
| **`provider`** | Sandbox backend configuration. | `configure` |
| **`secret`** | Secure credential management. | `set` |
| **`serve`** | Hosting a harness over HTTP. | `serve` |
| **`repl`** | Starting the interactive TUI. | `repl` |

For a full list of flags, environment variables, and subcommand details, see [CLI Command Reference](#4.1).

**Sources:** [crates/cli/src/main.rs:31-49](), [crates/cli/src/main.rs:118-120]()

---

### Interactive REPL (TUI)

The REPL is a high-fidelity terminal interface for interacting with agents. It is launched via the `run_chat_repl` function [crates/cli/src/main.rs:65-65](). It provides real-time streaming of agent thoughts, tool calls, and outputs.

Beyond standard chat, the REPL supports "Slash Commands" for system-level operations:
*   `/snapshot`: Capture the current state of the agent's sandbox.
*   `/rewind`: Revert the conversation and sandbox to a previous event.
*   `/teleport`: Move a sandbox state between different providers (e.g., Docker to Daytona).
*   `/usage`: View token consumption and financial costs for the current session.

For details on TUI internals and command usage, see [Interactive REPL (TUI)](#4.2).

**Sources:** [crates/cli/src/main.rs:15-16](), [crates/cli/src/main.rs:65-65]()

---

### exo.sh Orchestration

The `exo.sh` script is the recommended way to run Exo. It manages the complex process topology required for a fully functional agent environment, including the task scheduler and external platform adapters [exo.sh:40-42]().

#### Orchestration Entity Mapping
```mermaid
graph LR
    subgraph "Orchestration (exo.sh)"
        SH["exo.sh"]
        Template["--template canonical|dev|minimal"]
    end

    subgraph "Process Space"
        SH -- "spawns" --> REPL_P["exo repl"]
        SH -- "spawns" --> SCHED_P["exo-scheduler-runner"]
        SH -- "spawns" --> ADAPT_P["adapter runner"]
    end

    subgraph "Substrate"
        REPL_P -- "writes" --> EventLog[".exo/event-log.jsonl"]
        SCHED_P -- "polls" --> EventLog
        ADAPT_P -- "listens" --> Platforms["Discord/Slack/IRC"]
    end
```
**Sources:** [exo.sh:16-25](), [exo.sh:40-42](), [exo.sh:112-118]()

#### Execution Modes (Templates)
The script supports three primary templates to simplify setup:
1.  **`canonical`**: The default mode. Sets up a Docker sandbox, repo self-map, and ExoChat for remote access [exo.sh:113-115]().
2.  **`dev`**: Similar to canonical but configures IRC and Discord adapters for developer workflows [exo.sh:115-116]().
3.  **`minimal`**: A bare REPL with no Docker or adapter defaults, ideal for lightweight testing [exo.sh:117-118]().

For more information on process lifecycle and template configuration, see [exo.sh Orchestration Script](#4.3).

**Sources:** [exo.sh:112-118]()

---

### Setup and Initialization

For first-time users, the `setup.sh` script automates the installation of system dependencies (Git, Docker, C build tools) and toolchains (Rust, Node, pnpm via `mise`) [setup.sh:98-121](). It guides the user through initial model registration and agent naming before handing off control to `exo.sh` [setup.sh:7-11]().

**Sources:** [setup.sh:98-121](), [setup.sh:189-210]()

---

# Page: CLI Command Reference

# CLI Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/src/adapters.rs](crates/cli/src/adapters.rs)
- [crates/cli/src/main.rs](crates/cli/src/main.rs)
- [crates/cli/src/tools.rs](crates/cli/src/tools.rs)

</details>



The `exo` CLI is the primary entry point for managing agents, conversations, and the underlying substrate configuration. It is a Rust-based binary that interfaces with the `exoharness` and `executor` crates to orchestrate model interactions, sandbox lifecycles, and event logging [crates/cli/src/main.rs:29-49]().

## Overview and CliEnvironment

The CLI uses `clap` for command-line argument parsing and supports global flags for configuring the root directory, harness selection, secret backends, and sandbox providers [crates/cli/src/main.rs:69-120]().

Key global configurations are loaded into the `CliEnvironment`, which resolves environment variables and configuration files (e.g., `.env`) before executing subcommands [crates/cli/src/main.rs:63]().

### Global Flags
| Flag | Env Var | Description |
| :--- | :--- | :--- |
| `--root` | - | Root directory for exo data (default: `.exo`) [crates/cli/src/main.rs:76-77](). |
| `--harness` | - | Selects the executor: `basic`, `rlm`, `typescript`, or presets like `codex` [crates/cli/src/main.rs:78-80](). |
| `--secret-backend` | `EXO_SECRET_BACKEND` | Choice of `keychain` or `file` [crates/cli/src/main.rs:81-82](). |
| `--exoharness-url` | `EXO_EXOHARNESS_URL` | URL for a remote ExoHarness instance [crates/cli/src/main.rs:95-101](). |
| `--pricing-path` | `EXO_LITELLM_PRICES_PATH` | Path to a LiteLLM price JSON for cost tracking [crates/cli/src/main.rs:113-114](). |

Sources: [crates/cli/src/main.rs:69-120](), [crates/cli/src/env.rs:1-20]()

## Command Reference

### Agent Management
Agents are the template for conversations, defining the harness, model, and sandbox configuration.

*   **`agent create <NAME>`**: Initializes a new agent using `NewAgentRequest` [crates/cli/src/main.rs:40]().
*   **`agent update <AGENT>`**: Modifies existing agent metadata or configuration via `load_agent_config` [crates/cli/src/main.rs:47]().
*   **`agent list`**: Displays all registered agents and their IDs.
*   **`agent mount`**: Manages `FileSystemMount` configurations for sandbox environments [crates/cli/src/main.rs:37-38]().

### Conversation Management
Conversations are instances of an agent containing a linear event log.

*   **`conversation create <AGENT> [SLUG]`**: Creates a new conversation instance via `CreateConversationRequest` [crates/cli/src/main.rs:34-35]().
*   **`conversation send <AGENT> <CONV> <MESSAGE>`**: Appends a user message and triggers the executor turn lifecycle [crates/cli/src/main.rs:31-49]().
*   **`conversation fork <AGENT> <CONV>`**: Creates a new conversation branching from an existing one via `ForkConversationRequest` [crates/cli/src/main.rs:38-39]().
*   **`conversation events <AGENT> <CONV>`**: Streams the event log using `EventQuery` and `EventQueryDirection` [crates/cli/src/main.rs:36-37]().
*   **`conversation sandbox <AGENT> <CONV>`**: Direct interaction with the sandbox environment via `AttachSandboxRequest` [crates/cli/src/main.rs:32-33]().

### Tool Management
The `tool` subcommand allows inspecting the manifest-based tool registry located in `.exo/tools/` [crates/cli/src/tools.rs:9-15]().

*   **`tool list`**: Lists installed tool IDs and their sources (Local or Git) [crates/cli/src/tools.rs:13-15]().
*   **`tool get <ID>`**: Inspects an installed tool, returning its `ToolManifest` and `modulePath` [crates/cli/src/tools.rs:17-18](), [crates/cli/src/tools.rs:71-77]().

### Adapter Management
Adapters are long-running connections to external platforms (IRC, Discord, etc.) [crates/cli/src/adapters.rs:12-13]().

*   **`adapter list`**: Shows all registered adapters and their status [crates/cli/src/adapters.rs:14-17]().
*   **`adapter run`**: Launches the `run_adapters_watch` loop to process external events. It uses an `AdapterRunnerLock` to prevent concurrent execution [crates/cli/src/adapters.rs:60-78](), [crates/cli/src/adapters.rs:99-130]().
*   **`adapter disable/delete <ID>`**: Manages adapter lifecycle in the `AdapterStore` [crates/cli/src/adapters.rs:80-93]().

### System Commands
*   **`serve`**: Starts the `ExoHarnessServer` using `serve_exoharness_http_listener_with_options` [crates/cli/src/main.rs:48]().
*   **`repl`**: Launches the interactive terminal UI (TUI) via `run_chat_repl` [crates/cli/src/main.rs:65]().
*   **`secret set <KEY>`**: Securely stores a value using `PutSecretRequest` [crates/cli/src/main.rs:40-41]().

Sources: [crates/cli/src/main.rs:30-65](), [crates/cli/src/tools.rs:12-18](), [crates/cli/src/adapters.rs:12-34]()

## Implementation and Data Flow

The CLI acts as a bridge between user input and the `ExoHarness` substrate. It materializes high-level commands into specific request objects defined in the `executor` crate.

### CLI to Code Entity Mapping
This diagram shows how CLI concepts map to internal Rust structs and traits.

```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI_CMD["'exo conversation send'"]
        TOOL_LIST["'exo tool list'"]
        ADAPTER_RUN["'exo adapter run'"]
    end

    subgraph "Code Entity Space"
        CliStruct["Cli (Parser)"]
        ToolCmd["ToolCommands"]
        AdapterCmd["AdapterCommands"]
        ExoHarness["trait ExoHarness"]
        BasicHarness["BasicExoHarness"]
        AdapterStore["AdapterStore"]
        ToolLockfile["ToolLockfile"]
    end

    CLI_CMD --> CliStruct
    TOOL_LIST --> ToolCmd
    ADAPTER_RUN --> AdapterCmd
    
    CliStruct --> ExoHarness
    ToolCmd --> ToolLockfile
    AdapterCmd --> AdapterStore
    ExoHarness --> BasicHarness
```
Sources: [crates/cli/src/main.rs:69-120](), [crates/cli/src/tools.rs:12-26](), [crates/cli/src/adapters.rs:12-41]()

### Tool Manifest Resolution
When `exo tool get` is called, the CLI resolves the tool's location on disk by reading the lockfile and manifest.

```mermaid
sequenceDiagram
    participant C as CLI (handle_tool_command)
    participant L as ToolLockfile (.exo/tools/exo-tool.json)
    participant M as ToolManifest (install_path/exo-tool.json)
    
    C->>L: read_lockfile()
    L-->>C: InstalledTool { id, install_path }
    C->>M: read manifest at install_path
    M-->>C: ToolManifest { module }
    C->>C: contained_module_path()
    C-->>User: ToolDetails (JSON)
```
Sources: [crates/cli/src/tools.rs:79-98](), [crates/cli/src/tools.rs:188-202]()

## Environment Loading
The `CliEnvironment` handles the resolution of settings from multiple sources in a specific hierarchy:
1.  Command line flags (highest priority).
2.  Environment variables (e.g., `EXO_SECRET_BACKEND`).
3.  `.env` files specified via `--env-file` or `--env-file-if-exists` [crates/cli/src/main.rs:86-88]().
4.  Default values (e.g., `.exo` root).

The `secret_backend` can be explicitly set to `keychain` or `file`, which determines how `Secret` objects are persisted and retrieved during execution [crates/cli/src/main.rs:81-82](), [crates/cli/src/main.rs:43]().

Sources:
- [crates/cli/src/main.rs:69-120]()
- [crates/cli/src/tools.rs:128-144]()
- [crates/cli/src/adapters.rs:99-130]()

---

# Page: Interactive REPL (TUI)

# Interactive REPL (TUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [crates/cli/src/render.rs](crates/cli/src/render.rs)
- [crates/cli/src/repl_tests.rs](crates/cli/src/repl_tests.rs)
- [crates/cli/src/tui.rs](crates/cli/src/tui.rs)
- [crates/cli/src/tui_app.rs](crates/cli/src/tui_app.rs)
- [crates/cli/tests/repl_model_error.rs](crates/cli/tests/repl_model_error.rs)
- [crates/executor/src/harness_runtime.rs](crates/executor/src/harness_runtime.rs)

</details>



The Interactive REPL (Terminal User Interface) provides a high-fidelity environment for interacting with agents and conversations. It is built using the `rustyline` library to provide a rich command-line experience, including command history, real-time streaming of model outputs, and a specialized "slash command" interface for managing sandboxes and session state.

## Core Implementation

The REPL is primarily implemented in `crates/cli/src/tui.rs`. It encapsulates the interaction loop between the user's terminal and the `HarnessExecutor`.

### The `ChatRepl` Struct
The `ChatRepl` struct manages the lifecycle of a terminal session. It holds references to the `HarnessAgent` and `HarnessConversation`, and maintains the state of the terminal editor [crates/cli/src/tui.rs:212-226]().

Key components include:
*   **Editor**: A `rustyline::Editor` configured with `ChatHistory` [crates/cli/src/tui.rs:220-221]().
*   **Event Watcher**: A background task that monitors the conversation's event log for changes made by external adapters or scheduled tasks [crates/cli/src/tui.rs:225]().
*   **External Printer**: Allows background tasks (like the event watcher) to print to the terminal without corrupting the current input line [crates/cli/src/tui.rs:224]().

### Data Flow: User Input to Streamed Output
When a user submits a message, the REPL follows a structured execution path:
1.  **Input Capture**: `rustyline` captures the string.
2.  **Slash Command Check**: The input is checked for commands like `/snapshot` or `/rewind` [crates/cli/src/tui.rs:335-336]().
3.  **Request Dispatch**: If not a command, a `SendRequest` is dispatched to the conversation via `send_stream` [crates/cli/src/tui.rs:474-482]().
4.  **Real-time Rendering**: The REPL iterates over the `ExecutionStreamEvent` stream, rendering assistant content and tool calls as they occur [crates/cli/src/tui.rs:484-530]().

### REPL Data Flow Entity Mapping
The following diagram maps the logical REPL flow to specific code entities and functions.

Title: REPL Input and Execution Flow
```mermaid
graph TD
    User["User Input"] --> EditorRead["rustyline::Editor::readline()"]
    EditorRead --> CmdCheck{"is_slash_command?"}
    
    subgraph SlashCommands ["crates/cli/src/tui.rs: handle_command"]
        CmdCheck -- "Yes" --> Snapshot["/snapshot -> snapshot_sandbox()"]
        CmdCheck -- "Yes" --> Rewind["/rewind -> start_sandbox(snapshot_id)"]
    end
    
    subgraph ExecutionLoop ["crates/cli/src/tui.rs: run_turn"]
        CmdCheck -- "No" --> SendStream["HarnessConversation::send_stream()"]
        SendStream --> StreamIter["Stream Iterator"]
        StreamIter --> Render["render_assistant_content()"]
        Render --> Terminal["Terminal Output"]
    end
```
Sources: [crates/cli/src/tui.rs:32-39](), [crates/cli/src/tui.rs:335-360](), [crates/cli/src/tui.rs:474-530]()

---

## Chat History (Hybrid Local + Remote)

The REPL implements a unique `ChatHistory` that merges local session history with remote conversation history stored in the event log [crates/cli/src/tui.rs:41-52]().

*   **Local History**: Uses `MemHistory` for commands and messages sent in the current process [crates/cli/src/tui.rs:51]().
*   **Remote History**: Lazily fetches previous user messages from the `HarnessConversation` event log using `EventQuery` [crates/cli/src/tui.rs:84-116]().
*   **Indexing**: Remote entries are mapped to a high index base (`REMOTE_HISTORY_BASE = 1,000,000`) to avoid collisions with local session history [crates/cli/src/tui.rs:29](), [crates/cli/src/tui.rs:72-78]().

Sources: [crates/cli/src/tui.rs:41-155]()

---

## Slash Commands and Sandbox Control

The REPL provides direct control over the underlying sandbox via slash commands. The command registry and parsing logic are defined using `clap` in `crates/cli/src/tui_app.rs` [crates/cli/src/tui_app.rs:38-100]().

| Command | Function | Implementation Detail |
| :--- | :--- | :--- |
| `/snapshot` | Captures filesystem state | Calls `conversation.snapshot_sandbox()` [crates/cli/src/tui.rs:584-598]() |
| `/rewind <id>` | Restores a snapshot | Calls `conversation.start_sandbox()` with `snapshot_id` [crates/cli/src/tui.rs:624-651]() |
| `/teleport <p>` | Moves sandbox to new provider | Snapshots current, then starts in new provider [crates/cli/src/tui.rs:653-690]() |
| `/usage` / `/cost` | Displays resource usage | Queries `UsageRecord` from the harness [crates/cli/src/tui.rs:712-735]() |
| `/quit` / `/exit` | Terminates REPL | Breaks the main loop [crates/cli/src/tui.rs:356-359]() |

### Command Parsing and Help
Slash commands are parsed by `parse_repl_input`, which handles the `/` prefix and `//` escape for literal slashes [crates/cli/src/tui_app.rs:175-188](). The `/help` output is dynamically generated from the `ReplCli` clap definition [crates/cli/src/tui_app.rs:104-144]().

Sources: [crates/cli/src/tui.rs:553-750](), [crates/cli/src/tui_app.rs:38-198]()

---

## Background Event Watcher

To handle multi-user or automated interactions, the REPL spawns a background `event_watcher` task [crates/cli/src/tui.rs:752-805]().

*   **Purpose**: Monitors the conversation for new events (e.g., messages from a Slack adapter or a finished `ScheduledTask`) that occurred outside the REPL loop.
*   **Mechanism**: It polls `conversation.events()` with a `Tail` query [crates/cli/src/tui.rs:777-781]().
*   **Display**: Uses the `ExternalPrinter` to inject these events into the terminal display without interfering with the user's active typing buffer [crates/cli/src/tui.rs:790-798]().

Sources: [crates/cli/src/tui.rs:752-805]()

---

## Error Resilience

The REPL is designed to survive failures in the underlying model or sandbox. 

*   **Turn Failures**: If a model call fails (e.g., 500 Internal Server Error), the REPL catches the error in `run_turn`, prints a "turn failed" message, and returns to the input prompt instead of crashing [crates/cli/tests/repl_model_error.rs:1-11]().
*   **Poisoning Protection**: History and state management use `Mutex` guards to ensure that internal failures do not leave the TUI in an inconsistent state [crates/cli/src/tui.rs:86-96]().

Title: REPL Resilience and Event Handling
```mermaid
graph LR
    subgraph BackgroundTask ["crates/cli/src/tui.rs: event_watcher"]
        Poller["HarnessConversation::events(Tail)"] --> NewEvent{"New Event?"}
        NewEvent -- "Yes" --> ExtPrint["ExternalPrinter::print()"]
    end

    subgraph MainLoop ["crates/cli/src/tui.rs: run()"]
        Input["User Input"] --> Turn["run_turn()"]
        Turn --> ModelCall["Model Interaction"]
        ModelCall -- "Error (500)" --> ErrHandler["Catch Error"]
        ErrHandler --> PrintFail["Print 'turn failed'"]
        PrintFail --> Input
    end

    ExtPrint -.-> Terminal["Terminal Screen"]
    PrintFail -.-> Terminal
```
Sources: [crates/cli/src/tui.rs:752-805](), [crates/cli/tests/repl_model_error.rs:52-148]()

---

# Page: exo.sh Orchestration Script

# exo.sh Orchestration Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exo.sh](exo.sh)
- [exo/README.md](exo/README.md)
- [exo/scripts/exo-service-guardian](exo/scripts/exo-service-guardian)
- [setup.sh](setup.sh)

</details>



The `exo.sh` script is the primary control surface and orchestration layer for the Exo system. It manages the lifecycle of the various processes required for a fully functional agent, including the Rust substrate (CLI/REPL), the TypeScript harness runner, the task scheduler, and the adapter runners. It abstracts complex configuration into "templates" and provides utility commands for maintenance and clean starts.

## Overview and Process Lifecycle

`exo.sh` acts as a supervisor that coordinates several independent binaries and runtimes. When executed, it typically ensures the environment is set up, builds necessary components, and then launches the main agent interface.

### Process Topology

The script manages three main execution threads when running in its default mode:
1.  **The REPL/CLI**: The interactive terminal interface for the user [exo.sh:37-37]().
2.  **The Scheduler**: A background process (`exo-scheduler-runner`) that polls for and executes scheduled tasks [exo.sh:17-17](), [exo.sh:40-40]().
3.  **The Adapter Runner**: A background process that manages long-running connections to external platforms like Slack, Discord, or IRC [exo.sh:41-41]().

### Process Orchestration Flow

The following diagram illustrates how `exo.sh` initializes the system and bridges the user's shell to the underlying code entities.

**Diagram: Orchestration Lifecycle**
```mermaid
graph TD
    User["User Shell"] -- "./exo.sh" --> Script["exo.sh (Bash)"]
    
    subgraph "Initialization Phase"
        Script -- "mise shims" --> Env["PATH Environment"]
        Script -- "cargo build" --> Build["target/debug/exo"]
    end

    subgraph "Runtime Phase (Control Loop)"
        Script -- "spawn" --> Scheduler["exo-scheduler-runner"]
        Script -- "spawn" --> AdapterRunner["exo adapter run"]
        Script -- "exec" --> REPL["exo repl"]
    end

    REPL -- "JSON-RPC" --> Node["node exo/harness.ts"]
    Scheduler -- "poll" --> DB[".exo/ event log"]
    AdapterRunner -- "listen" --> Platforms["IRC/Discord/Slack/ExoChat"]
```
Sources: [exo.sh:8-14](), [exo.sh:16-17](), [exo.sh:24-25](), [exo.sh:40-42](), [exo.sh:89-89]()

## Launch Templates

Exo uses templates to simplify the configuration of sandboxes, mounts, and communication channels. These are selected via the `--template` flag [exo.sh:46-46]().

| Template | Sandbox Type | Mounts | Primary Adapters | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `canonical` | Docker | Repo (`/workspace/exo`) | ExoChat | Standard user experience with remote web access [exo.sh:113-115](). |
| `dev` | Docker | Repo (`/workspace/exo`) | IRC, Discord | Development and testing of multi-platform interactions [exo.sh:116-117](). |
| `minimal` | None (Local) | None | None | Bare-bones REPL for testing harness logic without overhead [exo.sh:118-119](). |

Sources: [exo.sh:113-119]()

## Core Subcommands

Beyond starting the agent, `exo.sh` provides several high-level management commands:

*   **`fresh`**: A "factory reset" command. It rebuilds binaries, deletes all existing state, and starts a clean REPL [exo.sh:69-69](), [exo.sh:86-86]().
*   **`stop-all`**: Safely terminates the background scheduler and adapter runner processes while preserving the `.exo` state directory [exo.sh:70-70](), [exo.sh:87-87]().
*   **`build`**: Triggers a full build of the Rust workspace (`cargo build`) and installs JS dependencies [exo.sh:71-71](), [exo.sh:88-88]().
*   **`list`**: Invokes the underlying CLI to list all existing agents and conversations [exo.sh:67-67](), [exo.sh:84-84]().
*   **`register-model`**: A helper for configuring LLM providers. It stores API keys as secrets and registers a model binding [exo.sh:72-72](), [exo.sh:89-91]().
*   **`setup-profile`**: An interactive prompt that writes the local user identity to `.exo/exo-profile.md` [exo.sh:74-74](), [exo.sh:94-94]().

Sources: [exo.sh:67-75](), [exo.sh:84-97]()

## Guardian Integration and Recursive Loop

The `exo/scripts/exo-service-guardian` script is a host-side helper designed for self-maintenance and service management outside the agent's sandbox [exo/README.md:148-151]().

### Service Guardian Roles
The Guardian owns build and service-control actions [exo/scripts/exo-service-guardian:68-69](). It manages:
*   **Process Persistence**: Keeping the scheduler and adapter runners alive [exo/scripts/exo-service-guardian:50-55]().
*   **Rebuilds**: Executing `cargo build` for the `exo` and `exo-scheduler-runner` crates [exo/scripts/exo-service-guardian:111-117]().
*   **Restart Markers**: Writing to `.exo/exo-control.restart` to signal the foreground REPL supervisor to refresh [exo/scripts/exo-service-guardian:119-127]().

### The Recursive Update Loop
The system is designed for self-improvement. The agent can modify its own source code and trigger a restart through the Guardian.

**Diagram: Recursive Update Data Flow**
```mermaid
sequenceDiagram
    participant Agent as "Agent (Node.js/Sandbox)"
    participant Substrate as "Exo Substrate (Rust)"
    participant Guardian as "exo-service-guardian (Bash)"
    participant FS as "Host Filesystem"

    Agent->>FS: Edit exo/harness.ts or tools
    Agent->>Substrate: Call rebuild_and_restart_exo tool
    Substrate->>Guardian: restart-all --build
    Guardian->>FS: cargo build
    Guardian->>FS: Write .exo/exo-control.restart
    Substrate->>Substrate: Detect restart marker
    Substrate->>Substrate: Exec new binary
```
Sources: [exo/README.md:172-182](), [exo/scripts/exo-service-guardian:111-127](), [exo.sh:30-31]()

## Implementation Details

### Environment Setup
The script ensures that `mise` shims are in the `PATH` so that the correct versions of `node`, `pnpm`, and `rust` are used [exo.sh:8-10](). It also sources the Cargo environment if present [exo.sh:11-14](). Similar logic is applied in the Guardian to ensure services inherit the correct toolchain [exo/scripts/exo-service-guardian:12-18]().

### Binary Paths
The script defaults to debug builds located in the `target/debug/` directory [exo.sh:16-17](). This can be overridden by setting `EXO_BIN` or `EXO_SCHEDULER_BIN` environment variables.

### Sandbox Configuration
The script manages the transition from high-level flags to low-level CLI arguments. It maps `--provider` to the internal configuration required by the `exo` CLI to spawn backends like `daytona`, `apple-container`, `docker`, `smolvm`, or `local-process` [exo.sh:121-121]().

Sources: [exo.sh:8-17](), [exo.sh:121-121](), [exo/scripts/exo-service-guardian:12-25]()

---

# Page: Tools System

# Tools System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/executor/src/agent_sandbox.rs](crates/executor/src/agent_sandbox.rs)
- [crates/executor/src/conversation_sandbox.rs](crates/executor/src/conversation_sandbox.rs)
- [crates/executor/src/harness_tool.rs](crates/executor/src/harness_tool.rs)
- [crates/executor/src/local_sandbox.rs](crates/executor/src/local_sandbox.rs)

</details>



The exo tool system provides an extensible framework for model-callable functions. Tools allow an agent to interact with the external world—running shell commands, managing sandboxes, searching the web, or even modifying its own capabilities at runtime.

Tools are an **executor-level concept**. While the `exoharness` substrate records tool activity in the event log for durability, the executor is responsible for defining, registering, and executing them [crates/executor/src/harness_tool.rs:70-85]().

## Tool Taxonomy

Tools in exo are categorized by their source and trust level. The registry is typically resolved during the turn lifecycle, allowing for dynamic updates to the agent's capabilities.

| Category | Source | Description |
| :--- | :--- | :--- |
| **Built-in** | `exo` core | Essential tools shipped with the harness (e.g., `shell`, `list_conversation_events`) [crates/executor/src/harness_tool.rs:121-175](). |
| **Library** | User/Developer | Pre-written modules loaded by the harness at startup via profiles or manifest-based installs. |
| **Agent-Created** | The Agent | Tools written by the agent itself at runtime via `install_agent_tool`. |

For details on core implementations, see [Built-in and Library Tools](#5.1).
For details on self-evolving agents, see [Agent-Created Tools](#5.2).

## Tool Definition and Registration

A tool is defined by a contract (often `ToolDefinition` in the TypeScript guest or handled via the `ToolRuntime` trait in Rust) containing a JSON Schema for parameters and an execution handler.

### The Tool Runtime
In the Rust executor, the `ToolRuntime` trait defines how tools are prepared and executed [crates/executor/src/harness_tool.rs:59-86](). The `ExoToolRuntime` implementation specifically handles the routing of tool calls to their respective internal handlers [crates/executor/src/harness_tool.rs:89-186]().

### Execution Flow
Tool handlers run in the **harness (host) process**, not inside the sandbox. To perform work within the isolated environment, a tool must use the harness API to start sandbox processes or interact with the filesystem [crates/executor/src/harness_tool.rs:122-124]().

**Tool Execution Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space (Model)"
        A["Model Output"] -- "JSON Tool Call" --> B["ToolRequest"]
    end

    subgraph "Code Entity Space (Executor)"
        B -- "execute()" --> C["ExoToolRuntime"]
        C -- "match function_name" --> D["execute_exo_shell_tool"]
        D -- "ensure_sandbox" --> E["ensure_conversation_sandbox"]
    end

    subgraph "Sandbox / External"
        E -- "RunInSandboxRequest" --> F["SandboxProcess"]
    end

    F -- "Output" --> G["ToolResult"]
    G -- "EventData::ToolResult" --> H["Event Log"]
```
Sources: [crates/executor/src/harness_tool.rs:112-124](), [crates/executor/src/conversation_sandbox.rs:46-53](), [crates/executor/src/harness_tool.rs:22-27]()

## Event Log and Artifact Flow

Tool interactions are strictly recorded as events in the `exoharness`. This ensures that the model's reasoning and the resulting data are preserved for "time travel" and debugging.

1.  **`ToolRequest`**: Encapsulates the model's intent, including the function name and arguments [crates/executor/src/harness_tool.rs:25]().
2.  **`ToolResult`**: Captured after execution. If results are large, they are stored as **Artifacts** to prevent prompt bloat [crates/executor/src/harness_tool.rs:25-26]().
3.  **Sandbox Integration**: Tools like `shell` automatically ensure a sandbox exists before execution [crates/executor/src/harness_tool.rs:90-110]().

### Sandbox Scoping
Tools can operate in different sandbox scopes. The `effective_sandbox_scope` determines if a tool uses a sandbox tied to the specific `Conversation` or a persistent one tied to the `Agent` [crates/executor/src/harness_tool.rs:101-108](). Agent-scoped sandboxes use a durable `AgentSandboxRecord` stored as an artifact to persist across restarts [crates/executor/src/agent_sandbox.rs:25-35]().

## Exo-Specific Modules

The canonical exo harness composes several specialized tool modules to provide a full agentic environment:
*   **Sandbox Tools**: Managing lifecycle and attachments [crates/executor/src/conversation_sandbox.rs:171-186]().
*   **Scheduler Tools**: Managing background tasks via `SchedulerStore` [crates/executor/src/harness_tool.rs:125-155]().
*   **Adapter Tools**: Interacting with external platforms like Slack or Discord via `AdapterStore` [crates/executor/src/harness_tool.rs:156-186]().

For details on these modules, see [Exo-Specific Tool Modules](#5.3).

## Skills Subsystem

Beyond individual tools, exo supports "Skills"—reusable packages of logic and prompts often backed by markdown files (`SKILL.md`). This system allows agents to share complex capabilities in a format compatible with other agent frameworks.

For details, see [Skills System](#5.4).

## Security and Secrets

Tools never receive raw secrets. Instead, the system uses a policy layer where sensitive values are resolved only at the point of execution. The harness manages `SecretId` and `SecretMetadata` to ensure that raw credentials never appear in model prompts or plaintext event logs.

**Tool Security Architecture**
```mermaid
graph LR
    subgraph "Secure Storage"
        S[("Secret Store")]
    end

    subgraph "Harness / Executor"
        T["ExoToolRuntime"] -- "execute()" --> H["Tool Handler"]
        H -- "resolve" --> S
        H -- "Authorized Action" --> E["External API"]
    end

    subgraph "Model Space"
        M["Model"] -- "ToolRequest(SecretId)" --> T
    end
```
Sources: [crates/executor/src/harness_tool.rs:38-42](), [crates/executor/src/local_sandbox.rs:16-17]()

---
**Child Pages:**
*   [Built-in and Library Tools](#5.1)
*   [Agent-Created Tools](#5.2)
*   [Exo-Specific Tool Modules](#5.3)
*   [Skills System](#5.4)

---

# Page: Built-in and Library Tools

# Built-in and Library Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/executor/src/harness_tool.rs](crates/executor/src/harness_tool.rs)
- [website/docs-src/concepts/canonical-agent.md](website/docs-src/concepts/canonical-agent.md)
- [website/docs-src/concepts/tools.md](website/docs-src/concepts/tools.md)

</details>



This page details the tools provided by the `exo` project and the framework for extending the system with external library tools. Tools are model-callable functions that allow an agent to interact with the environment, inspect state, or execute code.

## Overview of Tool Categories

The system categorizes tools by their source and trust level:
*   **Built-in Tools**: Shipped with the `exo` runtime (e.g., `shell`, `inspect_tools`, `manage_tool`).
*   **Library Tools**: User-defined or third-party modules loaded from the manifest-based registry in `.exo/tools/`.
*   **Agent Tools**: Dynamically created by the agent during a conversation via `install_agent_tool` (legacy/opt-in).

### Tool Execution Flow
The following diagram illustrates the flow from a Model's tool request to the execution within the TypeScript Harness.

**Tool Execution Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model Output"] -- "tool_call" --> B["ModelClient"]
    end

    subgraph "Code Entity Space: TypeScript Harness"
        B -- "JSON-RPC" --> C["TurnContext"]
        C -- "executePending()" --> D["HarnessToolRegistry"]
        D -- "lookup" --> E["ToolInstance"]
        E -- "handler.execute()" --> F["ToolHandler"]
    end

    subgraph "Execution Result"
        F -- "ToolResult" --> G["Event Log"]
        G -- "Materialize" --> H["Next Model Round"]
    end
```
Sources: `crates/executor/src/harness_tool.rs:70-85`, `website/docs-src/concepts/tools.md:8-15`

---

## Built-in Tools

Built-in tools are registered in the bootstrap profile and provide the foundational capabilities for an agent to manipulate its environment.

### 1. Shell Tool (`shell`)
The `shell` tool allows the agent to run commands within its configured sandbox.
*   **Implementation**: In the `ExoToolRuntime`, it delegates execution back to the Rust host via `execute_exo_shell_tool` [crates/executor/src/harness_tool.rs:122-124]().
*   **Sandbox Scope**: It respects the `effective_sandbox_scope`, routing commands to either an `Agent` or `Conversation` level sandbox [crates/executor/src/harness_tool.rs:101-108]().
*   **Output Handling**: Large outputs (stdout/stderr) are automatically truncated and stored as **Artifacts** to prevent context window overflow [crates/executor/src/harness_tool.rs:16-18]().

### 2. Manifest-Based Tool Management (`manage_tool`)
`manage_tool` is the primary write surface for the tool system. It supports installing and removing tools using a manifest-based registry [website/docs-src/concepts/tools.md:59-68]().
*   **Installation**: Supports workspace-relative directories or git repositories pinned to an immutable commit [website/docs-src/concepts/tools.md:31-35]().
*   **Registry**: Tools are stored in `.exo/tools/` with a `tools.lock.json` recording the source and initialization state [website/docs-src/concepts/tools.md:48-52]().
*   **Validation**: Every tool must contain an `exo-tool.json` manifest [website/docs-src/concepts/tools.md:37-39]().

### 3. Tool Inspection (`inspect_tools`)
A read-only tool that allows the agent to `list` active tools or `get` the full definition of a specific tool, including its schema and description [website/docs-src/concepts/tools.md:69-71]().

### 4. Scheduler and Adapter Tools
The `ExoToolRuntime` in Rust exposes several specialized tools for system interaction:
*   **Scheduler**: `schedule_sandbox_task`, `list_scheduled_tasks`, `cancel_scheduled_task` [crates/executor/src/harness_tool.rs:125-146]().
*   **Adapters**: `create_adapter`, `list_adapters`, `send_adapter_message` [crates/executor/src/harness_tool.rs:156-186]().
*   **Introspection**: `list_conversation_events` [crates/executor/src/harness_tool.rs:173-175]().

Sources: `crates/executor/src/harness_tool.rs:112-186`, `website/docs-src/concepts/tools.md:59-79`

---

## Library Tool Contract

Library tools are external TypeScript modules that satisfy the `Tool` or `ToolModule` interfaces.

### Key Interfaces

| Interface | Role |
| :--- | :--- |
| `Tool` | Defines the model-facing `definition` and the `initialize` logic. |
| `ToolModuleEntry` | Pairs a `Tool` with specific `initialization` data. |
| `ToolModule` | A collection of `ToolModuleEntry` objects. |
| `exo-tool.json` | The manifest containing `id`, `schemaVersion`, and `module` path [website/docs-src/concepts/tools.md:37-39](). |

### The Tool Definition
A tool must provide a JSON Schema for its parameters. The system requires `additionalProperties: false` and strict requirement mapping to satisfy model API strict modes [website/docs-src/concepts/tools.md:41-46]().

```typescript
// Example Tool Module (referenced in exo-tool.json)
export const myTool = {
  definition: {
    name: "my_tool",
    description: "Does something useful",
    parameters: {
      type: "object",
      properties: {
        input: { type: "string" }
      },
      required: ["input"],
      additionalProperties: false
    }
  },
  initialize: async (params, context) => {
    return {
      execute: async (args) => {
        return { ok: true, result: args.input.toUpperCase() };
      }
    };
  }
};
```
Sources: `website/docs-src/concepts/tools.md:37-46`

---

## Registration and Initialization

Tools are registered into the harness during turn setup. The `ExoToolRuntime` prepares the environment (e.g., ensuring sandboxes are active) before execution [crates/executor/src/harness_tool.rs:90-110]().

### Initialization Data Flow
The following diagram shows how a `Tool` module is transformed from a manifest into an executable instance.

**Tool Initialization Pipeline**
```mermaid
graph LR
    subgraph "Natural Language Space: Manifest"
        A["exo-tool.json"] --> B["Registry (.exo/tools/)"]
    end

    subgraph "Code Entity Space: ExoToolRuntime"
        B -- "source path" --> C["ToolModule"]
        C -- "initialize(params)" --> D["ToolInstance"]
        D -- "register" --> E["HarnessToolRegistry"]
    end

    subgraph "Execution"
        E -- "match function_name" --> F["execute()"]
    end
```
Sources: `crates/executor/src/harness_tool.rs:112-120`, `website/docs-src/concepts/tools.md:31-40`

---

## Writing and Registering a Library Tool

To create a library tool, you must provide both the TypeScript logic and a manifest.

### 1. The Manifest (`exo-tool.json`)
```json
{
  "schemaVersion": "1",
  "id": "my-utility-tool",
  "module": "dist/index.js"
}
```

### 2. Best Practices
1.  **Secrets**: Credentials belong in Exoharness secrets. Tool configuration should use `${ENV_VAR}` placeholders which are resolved from the host environment during load [website/docs-src/concepts/tools.md:24-29]().
2.  **Strict Schemas**: Optional parameters must be typed as nullable (e.g., `{"type": ["string", "null"]}`) [website/docs-src/concepts/tools.md:42-43]().
3.  **Trust**: Tool modules run as trusted code in the harness process. Loading a tool is a trust decision [website/docs-src/concepts/tools.md:19-22]().

### 3. Registration via CLI
Library tools are typically installed via the `manage_tool` function or the CLI:
```bash
# Register a local directory as a tool
exo tools install ./path/to/my-tool
```
Sources: `website/docs-src/concepts/tools.md:31-46`, `website/docs-src/concepts/tools.md:73-76`

---

## Agent-Created Tools (Legacy)

The `install_agent_tool` and `uninstall_agent_tool` functions allow agents to dynamically extend themselves.
*   **Storage**: Modules are written to `.exo/agent-tools/`.
*   **Opt-in**: This capability is disabled by default and requires `enable_agent_tool_creation` to be set to `true` [website/docs-src/concepts/tools.md:54-57]().
*   **Hot-Reload**: Tool definitions are registered fresh each model round, so tools installed mid-turn are immediately visible [website/docs-src/concepts/canonical-agent.md:68-69]().

Sources: `website/docs-src/concepts/tools.md:54-57`, `website/docs-src/concepts/canonical-agent.md:55-57`

---

# Page: Agent-Created Tools

# Agent-Created Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [crates/executor/src/harness_basic.rs](crates/executor/src/harness_basic.rs)
- [crates/executor/src/harness_helpers.rs](crates/executor/src/harness_helpers.rs)
- [crates/executor/src/harness_tool.rs](crates/executor/src/harness_tool.rs)
- [crates/executor/src/rlm.rs](crates/executor/src/rlm.rs)
- [crates/executor/src/shared.rs](crates/executor/src/shared.rs)
- [crates/executor/src/typescript.rs](crates/executor/src/typescript.rs)
- [crates/exoharness/src/secrets.rs](crates/exoharness/src/secrets.rs)

</details>



Agent-created tools are TypeScript modules dynamically generated and installed by an agent during a conversation. This mechanism allows agents to extend their own capabilities by writing code to solve specific problems, such as parsing niche data formats or interacting with APIs for which no pre-built tool exists. These tools are stored in the `.exo/agent-tools/` directory and are hot-reloaded into the harness runtime before each model round.

## Overview and Data Flow

The lifecycle of an agent-created tool begins when the model calls the `install_agent_tool` built-in tool. The harness validates the provided TypeScript source, persists it to the filesystem, and registers it for immediate use in the subsequent model round. The execution of these tools is orchestrated by the `ToolRuntime`, which matches the requested function name against the registry [crates/executor/src/harness_tool.rs:70-85]().

### Tool Installation Pipeline

The installation process involves several validation and staging steps to ensure the generated code satisfies the `Tool` contract and does not conflict with existing tools.

1.  **Validation**: The `install_agent_tool` handler checks that the tool name is filesystem-safe (alphanumeric with underscores/dashes) [typescript/harness/built-in-tools.ts:222-227]().
2.  **Conflict Resolution**: The system checks if the proposed tool name is already used by another agent-created module [typescript/harness/tool-modules.ts:118-142]().
3.  **Staging**: The raw source is written to a `.source.ts` file, and the finalized module is written to a `.ts` file within the agent tools directory [typescript/harness/built-in-tools.ts:233-238]().
4.  **Import Check**: The harness attempts to dynamically import the new module to verify it exports a valid `Tool` object [typescript/harness/built-in-tools.ts:245-249]().
5.  **Cache Busting**: To support hot-reloading (updating an existing tool), the harness appends a version query parameter to the file URL during import to bypass the Node.js module cache [typescript/harness/tool-modules.ts:243-255]().

### Data Flow: Installation to Execution

```mermaid
sequenceDiagram
    participant A as Agent (LLM)
    participant H as TypeScript Harness
    participant FS as .exo/agent-tools/
    participant R as HarnessToolRegistry
    participant E as TypeScriptExecutor

    A->>H: call "install_agent_tool" (name, source)
    H->>H: Validate name & source
    H->>FS: Write tool.ts & tool.source.ts
    H->>H: Dynamic import() with version increment
    H->>R: registerAgentToolModulePath()
    H-->>A: ToolResult (ok: true, availableNextRound: true)
    Note over A, R: Next Model Round
    A->>E: execute_turn()
    E->>H: JSON-RPC: ExecuteTool(request)
    H->>R: get("new_agent_tool")
    R->>H: Execute Tool Instance
    H-->>E: ToolResult
    E-->>A: Result
```

**Sources**: [crates/executor/src/typescript.rs:100-145](), [crates/executor/src/typescript.rs:185-198](), [crates/executor/src/harness_tool.rs:112-120](), [typescript/harness/built-in-tools.ts:99-155](), [typescript/harness/tool-modules.ts:98-116](), [typescript/harness/tool-modules.ts:183-197]()

## Implementation Details

### Storage and Naming
Agent tools are persisted in a dedicated directory, typically `.exo/agent-tools` [typescript/harness/tool-modules.ts:15](). Each tool consists of two files:
*   `{name}.ts`: The executable TypeScript module.
*   `{name}.source.ts`: The original source provided by the agent, preserved for debugging or future modification [typescript/harness/built-in-tools.ts:233-238]().

### The HarnessToolRegistry
The `HarnessToolRegistry` manages the collection of available tools. It distinguishes between `built_in`, `library`, and `agent` sources [typescript/harness/tool-modules.ts:41-66](). When the harness starts or prepares a new turn, it calls `registerAgentToolsFromDirectoryIfExists` to populate the registry with all valid modules in the agent tools directory [typescript/harness/tool-modules.ts:98-116]().

### Dynamic Loading and Hot-Reloading
Because Node.js caches ES modules, the harness uses an `agentToolImportVersion` counter. Every time a tool is re-installed or the directory is re-scanned, the import specifier is modified (e.g., `file:///path/to/tool.ts?version=5`) to force the runtime to load the latest version of the code [typescript/harness/tool-modules.ts:16-17](), [typescript/harness/tool-modules.ts:243-255]().

### Tool Code Entity Mapping

This diagram maps the natural language concept of "Installing a Tool" to the specific code entities responsible for the operation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        INST["Install Agent Tool"]
        UNINST["Uninstall Agent Tool"]
        EXEC["Execute Tool"]
    end

    subgraph "Code Entity Space"
        CIATI["createInstallAgentToolInstance"]
        CUATI["createUninstallAgentToolInstance"]
        IAT["installAgentTool (function)"]
        UAT["uninstallAgentTool (function)"]
        RATD["registerAgentToolsFromDirectoryIfExists"]
        LAT["loadAgentTool"]
        TSE["TypeScriptExecutor::execute_turn"]
        BTR["BasicToolRuntime::execute"]
    end

    INST --> CIATI
    CIATI --> IAT
    IAT --> LAT
    UNINST --> CUATI
    CUATI --> UAT
    RATD --> LAT
    EXEC --> TSE
    TSE --> BTR
```

**Sources**: [crates/executor/src/typescript.rs:100-110](), [crates/executor/src/harness_tool.rs:70-85](), [typescript/harness/built-in-tools.ts:99-216](), [typescript/harness/tool-modules.ts:98-116](), [typescript/harness/tool-modules.ts:183-197]()

## Security and Validation

Agent-created tools represent a high-trust capability, as the agent is essentially writing code that executes within the harness process.

### Constraints and Sanitization
*   **Module Contract**: Tools must default-export an object satisfying the `Tool` interface, including a `definition` (JSON Schema for parameters) and an `initialize` function [typescript/harness/built-in-tools.ts:102-119]().
*   **Dependency Restrictions**: The system prompt instructs agents to use only Node.js built-ins (e.g., `fs`, `path`) and global APIs (e.g., `fetch`). They cannot import external npm packages that are not already present in the harness environment [typescript/harness/built-in-tools.ts:105-119]().
*   **Fault Tolerance**: If an agent-written module is broken (e.g., syntax error or invalid export), the `registerAgentToolsFromDirectoryIfExists` function catches the error and logs it rather than crashing the harness. This ensures the agent can still boot and potentially fix the broken tool [typescript/harness/tool-modules.ts:103-115]().

### Tool Registry Entity Mapping

This diagram shows how different tool categories are handled by the internal registry.

```mermaid
graph LR
    subgraph "Tool Sources"
        BI["Built-in"]
        LIB["Library"]
        AGT["Agent-Created"]
    end

    subgraph "Code Entities"
        HTR["HarnessToolRegistry"]
        TI["ToolInstance"]
        TS["HarnessToolSource (Enum)"]
        TRT["ToolRuntime (Trait)"]
    end

    BI -->|source: built_in| TI
    LIB -->|source: library| TI
    AGT -->|source: agent| TI
    TI --> HTR
    TS -.-> TI
    HTR --> TRT
```

**Sources**: [crates/executor/src/harness_tool.rs:58-86](), [typescript/harness/index.test.ts:32-51](), [typescript/harness/tool-modules.ts:41-66](), [typescript/harness/built-in-tools.ts:18-40]()

## Key Functions Reference

| Function | Description | File Path |
| :--- | :--- | :--- |
| `execute` | Dispatches tool requests to specific handlers like `shell`. | [crates/executor/src/harness_tool.rs:70-85]() |
| `execute_turn` | Orchestrates the TypeScript guest execution for a turn. | [crates/executor/src/typescript.rs:100-145]() |
| `installAgentTool` | Validates source, writes to disk, and attempts an initial load. | [typescript/harness/built-in-tools.ts:218-261]() |
| `uninstallAgentTool` | Removes the `.ts` and `.source.ts` files from the agent tools directory. | [typescript/harness/built-in-tools.ts:195-216]() |
| `loadAgentTool` | Loads a single tool module and initializes it with the current `TurnContext`. | [typescript/harness/tool-modules.ts:183-197]() |
| `findAgentToolNameConflict` | Scans existing agent tools to prevent name collisions. | [typescript/harness/tool-modules.ts:118-142]() |
| `registerAgentToolsFromDirectoryIfExists` | Bootstraps all saved agent tools into the registry at harness startup. | [typescript/harness/tool-modules.ts:98-116]() |

**Sources**: [crates/executor/src/harness_tool.rs:1-186](), [crates/executor/src/typescript.rs:1-198](), [typescript/harness/built-in-tools.ts:99-261](), [typescript/harness/tool-modules.ts:1-255]()

---

# Page: Exo-Specific Tool Modules

# Exo-Specific Tool Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/RSI.md](docs/RSI.md)
- [exo/README.md](exo/README.md)
- [exo/scripts/exo-service-guardian](exo/scripts/exo-service-guardian)
- [website/docs-src/index.md](website/docs-src/index.md)
- [website/index.html](website/index.html)

</details>



The Exo ecosystem provides a suite of specialized tool modules that enable agents to interact with the host system, manage long-running tasks, perform self-maintenance, and interact with the web. These modules are composed within the main Exo harness to provide a cohesive operating environment for the agent.

## Overview of Tool Composition

The canonical Exo harness, defined in `exo/harness.ts`, serves as the primary entry point for the agent. It aggregates various tool modules using the `registerExoTools` function, which populates the `HarnessToolRegistry` for each turn.

### Data Flow and Registration

1.  **Harness Definition**: The harness uses `defineHarness` to set up the turn logic.
2.  **Tool Registration**: During `registerExoTools`, the harness calls registration functions for each specific domain (e.g., `registerSchedulerTools`, `registerSandboxTools`).
3.  **Dynamic Loading**: It also loads tools from the agent's specific directory if `enableAgentToolCreation` is active.
4.  **Profile Integration**: The harness utilizes the `exo/profiles/` system to compose tool registrations. The `bootstrap` profile provides minimal tools for an agent to begin setting itself up, while the `practical` profile includes the full suite of operational tools [exo/harness.ts:54-75]().

**Sources:** [exo/harness.ts:42-75](), [exo/README.md:184-201]()

## Core Tool Modules

### 1. Scheduler Tools
These tools allow agents to manage recurring work and long-running background processes. The scheduler operates by claiming due tasks and executing them in the appropriate sandbox.

*   **Key Functions**: `schedule_sandbox_task`, `list_scheduled_tasks`, `cancel_scheduled_task`, `delete_scheduled_task`.
*   **Sandbox Modes**: Tasks can run in `agent` (shared), `conversation` (isolated), or `task_fresh` (recreated every run) sandboxes.
*   **Implementation**: The scheduler is managed as a host-side service by the `exo-service-guardian` [exo/scripts/exo-service-guardian:22-24]().

**Sources:** [exo/harness.ts:101-115](), [exo/scripts/exo-service-guardian:22-24]()

### 2. Sandbox Tools
These tools provide lifecycle management for the agent's execution environments, typically Docker-based containers.

*   **Key Functions**: `list_sandbox_snapshots`, `snapshot_sandbox`, `rewind_sandbox`.
*   **Implementation**: Snapshots allow agents to checkpoint the current state of a containerized environment and revert to it if a task fails or state becomes corrupted. The `./exo.sh` script manages the initial pull and setup of these sandboxes [exo/README.md:78-80]().

**Sources:** [exo/harness.ts:104-105](), [exo/README.md:78-80]()

### 3. Guardian Tools
The Guardian module is responsible for host-side self-maintenance. It allows the agent to modify its own source code and restart its own infrastructure.

*   **Key Functions**: `guardian_action`.
*   **Capabilities**: Checking service status, building the Exo binary, viewing host logs, and restarting the scheduler or adapter runners [exo/scripts/exo-service-guardian:45-56]().
*   **Safety**: Restarts are handled by the `exo-service-guardian` script, which preserves `.exo` state while cycling processes [exo/scripts/exo-service-guardian:68-70]().

**Sources:** [exo/harness.ts:107-109](), [exo/scripts/exo-service-guardian:45-70]()

### 4. Adapter Tools
Adapters connect Exo to external platforms like Slack, Discord, IRC, and WhatsApp.

*   **Key Functions**: `create_adapter`, `list_adapters`, `send_adapter_message`, `delete_adapter`.
*   **Targeting**: `send_adapter_message` requires a `target` (e.g., channel ID or user ID) and an `adapter_id`.
*   **Management**: The `exo-service-guardian` provides commands to `restart-adapters` when configuration changes [exo/scripts/exo-service-guardian:53]().

**Sources:** [exo/harness.ts:110-122](), [exo/scripts/exo-service-guardian:53]()

### 5. Memory and Todo Tools
These provide lightweight state management within the harness.
*   **Memory**: Uses `remember` and `forget` tools to store durable facts across conversations.
*   **Todos**: The `todowrite` tool helps agents maintain a multi-step plan, which is injected into the prompt each turn.

**Sources:** [exo/harness.ts:123-128]()

### 6. Web Tools
Provides search and content fetching capabilities via external providers.
*   **web_search**: Utilizes providers like Brave or DuckDuckGo to find information.
*   **web_fetch**: Retrieves the content of specific URLs for analysis.

**Sources:** [exo/harness.ts:23](), [exo/harness.ts:67]()

## Implementation Diagrams

### Natural Language to Code Entity Mapping: Guardian Actions
This diagram maps the conceptual self-maintenance to the internal scripts and tools.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Rebuild yourself and restart'"]
        B["'Check your service logs'"]
    end

    subgraph "Code Entity Space (Guardian Tools)"
        A --> C["guardian_action('restart-all')"]
        B --> D["guardian_action('logs')"]
    end

    subgraph "Host Execution (Bash)"
        C --> E["exo/scripts/exo-service-guardian restart-all"]
        D --> F["exo/scripts/exo-service-guardian logs"]
        E --> G["cargo build -p exo"]
    end

    style E stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```
**Sources:** [exo/scripts/exo-service-guardian:45-56](), [exo/scripts/exo-service-guardian:111-117](), [exo/harness.ts:107-109]()

### Data Flow: System Composition via Profiles
This diagram illustrates how the `harness.ts` uses profiles to register tools and identity.

```mermaid
graph LR
    subgraph "Harness Initialization"
        H["exo/harness.ts"] --> P["exo/profiles/"]
    end

    subgraph "Profile Selection"
        P --> B["Bootstrap Profile"]
        P --> PR["Practical Profile"]
    end

    subgraph "Tool Registration Loop"
        B --> REG["registerExoTools()"]
        PR --> REG
        REG --> SCHED["registerSchedulerTools()"]
        REG --> SAND["registerSandboxTools()"]
        REG --> GUARD["registerGuardianTools()"]
    end

    subgraph "Identity Injection"
        H --> ID["exo/prompts/me.md"]
        H --> LP[".exo/exo-profile.md"]
    end
```
**Sources:** [exo/harness.ts:54-75](), [exo/README.md:185-195]()

## Module Configuration Summary

| Module | Registration Function | Purpose |
| :--- | :--- | :--- |
| **Scheduler** | `registerSchedulerTools` | Background task orchestration and recurring jobs |
| **Sandbox** | `registerSandboxTools` | Snapshot and container environment management |
| **Guardian** | `registerGuardianTools` | Self-update, build, and host service control |
| **Adapter** | `registerAdapterTools` | External platform connectivity (Discord, Slack, etc.) |
| **Introspection**| `registerIntrospectionTools`| Agent self-knowledge and repository visibility |
| **Web** | `registerWebTools` | Search (Brave/DuckDuckGo) and URL fetching |
| **Host** | `registerHostTools` | Direct host-side interactions allowed by policy |

**Sources:** [exo/harness.ts:17-23](), [exo/harness.ts:54-75](), [exo/scripts/exo-service-guardian:40-70]()

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/executor/src/harness_tool.rs](crates/executor/src/harness_tool.rs)
- [website/docs-src/concepts/canonical-agent.md](website/docs-src/concepts/canonical-agent.md)
- [website/docs-src/concepts/tools.md](website/docs-src/concepts/tools.md)

</details>



The Skills System is a subsystem within the **executor layer** that provides a mechanism for durable, installable, and portable agent capabilities. It follows the `agentskills.io` standard, allowing agents to acquire new "skills" that persist across conversations and survive sandbox rewinds by leveraging artifact-backed storage.

The system is designed around **progressive disclosure**: instead of overwhelming the model's context window with the full implementation of every skill, the harness only injects names and descriptions into the prompt. The model must then explicitly use tools to "load" the full skill body or read supporting files as needed.

## Skill Format (SKILL.md)

A skill is defined primarily by a `SKILL.md` file and optional supporting files. The `SKILL.md` file must contain a YAML frontmatter block followed by a Markdown body.

### YAML Frontmatter
The frontmatter must be delimited by `---` and contains top-level key-value pairs.
*   **name**: A unique identifier (lowercase alphanumeric with single hyphens, 1-64 chars).
*   **description**: A concise summary (max 1024 chars) used for the initial discovery phase.

### Supporting Files
Skills can include an array of `SkillFile` objects, which contain a `path` and `contents`. These are typically scripts (e.g., Python, Bash) or data files required for the skill to function.

**Sources:** `website/docs-src/concepts/canonical-agent.md:50-66`(), `crates/executor/src/harness_tool.rs:121-124`()

## Data Flow and Progressive Disclosure

The Skills System minimizes token usage through a three-stage disclosure process. In the `ExoToolRuntime`, tools like `shell` and `inspect_tools` form the base for an agent to interact with and discover these capabilities [crates/executor/src/harness_tool.rs:121-137]().

### 1. Discovery (The Index)
Every turn, the harness provides a list of available skill names and descriptions to the system prompt. This allows the model to know what it is capable of without seeing the implementation details immediately.

### 2. Loading (The Body)
If the model determines a skill is relevant, it calls `use_skill(name)`. This tool retrieves the full `SkillRecord` from the artifact store and returns the `skillMd` body, which contains the detailed instructions.

### 3. Execution (Supporting Files)
If the instructions in the `skillMd` refer to bundled scripts, the model calls `read_skill_file(name, path)` to retrieve the source code of those specific files.

### Skill Retrieval Diagram
This diagram illustrates how the skills interaction maps from the natural language space to the code entity space.

| Natural Language Space | Code Entity Space |
| :--- | :--- |
| "What skills do I have?" | `inspect_tools` [crates/executor/src/harness_tool.rs:121-124]() |
| "Tell me how to use this skill." | `use_skill` Tool |
| "Read the helper script." | `read_skill_file` Tool |

**Progressive Disclosure Flow**
```mermaid
graph TD
    subgraph "Host (exoharness substrate)"
        [ArtifactStorage]
        [SkillsIndex]
        [SkillRecord]
    end

    subgraph "Guest (TypeScript Harness)"
        [SkillsInstruction]
        [UseSkillTool]
        [ReadSkillFileTool]
    end

    subgraph "Model Context"
        [SystemPrompt]
        [SkillBody]
        [FileContents]
    end

    [SkillsIndex] -- "readIndex()" --> [SkillsInstruction]
    [SkillsInstruction] -- "Injects" --> [SystemPrompt]
    [SkillRecord] -- "readSkill()" --> [UseSkillTool]
    [UseSkillTool] -- "Returns" --> [SkillBody]
    [SkillRecord] -- "readSkill()" --> [ReadSkillFileTool]
    [ReadSkillFileTool] -- "Returns" --> [FileContents]
```
**Sources:** `website/docs-src/concepts/canonical-agent.md:48-66`(), `crates/executor/src/harness_tool.rs:89-120`()

## Storage Implementation

Skills are stored as **Agent Artifacts**. Unlike sandbox files, artifacts are managed by the `exoharness` substrate and are independent of the sandbox lifecycle. This ensures that if a sandbox is rewound or deleted, the agent's learned skills remain intact [website/docs-src/concepts/canonical-agent.md:25-29]().

### Key Artifacts
*   **`skills/index.json`**: A JSON artifact containing a list of skill entries (name, description, timestamps).
*   **`skills/${name}.json`**: A serialized record containing the full Markdown and the associated files.

### Validation Logic
The system enforces strict limits to prevent storage exhaustion and ensure compatibility with the `shell` tool [crates/executor/src/harness_tool.rs:122-124]():
*   **Skill Name**: Validated to ensure safe filesystem and artifact paths.
*   **File Paths**: Must be relative and contain no directory traversal segments.
*   **Size Limits**: Constraints are placed on the number of characters in Markdown and supporting files.

**Sources:** `website/docs-src/concepts/canonical-agent.md:25-33`(), `crates/executor/src/harness_tool.rs:32-32`()

## Tool Reference

The Skills System provides several primary tools to the agent, integrated via the `ExoToolRuntime` [crates/executor/src/harness_tool.rs:89-96]().

| Tool Name | Purpose | Implementation Layer |
| :--- | :--- | :--- |
| `install_skill` | Creates or updates a skill artifact. | TypeScript Harness |
| `list_skills` | Returns the full list of installed skills. | TypeScript Harness |
| `use_skill` | Retrieves the detailed Markdown body of a skill. | TypeScript Harness |
| `read_skill_file` | Retrieves the content of a specific supporting file. | TypeScript Harness |
| `uninstall_skill` | Removes a skill and updates the index. | TypeScript Harness |

### Installation Sequence Diagram
This diagram shows the logic within `install_skill` as it interacts with the `exoharness` substrate.

```mermaid
sequenceDiagram
    participant M as "Model"
    participant T as "install_skill Tool"
    participant P as "Frontmatter Parser"
    participant H as "ExoHarness (Substrate)"

    M->>T: Call with skillMd + files
    T->>P: Extract name/description
    P-->>T: { name, description, body }
    T->>T: Validate Name & File Paths
    T->>H: readArtifact(skills/index.json)
    H-->>T: Current Index
    T->>H: writeArtifact(skills/${name}.json)
    T->>H: writeArtifact(skills/index.json)
    T-->>M: Success Response
```
**Sources:** `crates/executor/src/harness_tool.rs:22-27`(), `website/docs-src/concepts/tools.md:60-69`()

## Compatibility
The Skills System is compatible with skill packages from:
*   **Claude Code**: Supports the `SKILL.md` format.
*   **OpenClaw**: Uses the same artifact-based persistence patterns.
*   **Hermes**: Compatible with the `agentskills.io` specification for portable agent capabilities.

**Sources:** `website/docs-src/concepts/canonical-agent.md:55-56`(), `website/docs-src/concepts/tools.md:54-57`()

---

# Page: Adapters

# Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/executor/src/adapter/store.rs](crates/executor/src/adapter/store.rs)
- [crates/executor/src/adapter/types.rs](crates/executor/src/adapter/types.rs)
- [crates/executor/src/adapter/worker.rs](crates/executor/src/adapter/worker.rs)
- [website/docs-src/concepts/adapters.md](website/docs-src/concepts/adapters.md)

</details>



Adapters are long-running, host-managed connections to external platforms (e.g., Discord, WhatsApp, Slack) that allow an agent to communicate outside the local REPL. Unlike tools, which are executed synchronously during a model turn, adapters run continuously as background processes.

## Overview

Adapters bridge the gap between external communication platforms and the Exo event log. When an inbound message is received via an adapter, the system materializes it as an event, which can then trigger a conversation "wakeup" and a subsequent model turn. Conversely, agents send messages back to these platforms by invoking the `send_adapter_message` tool.

### Key Differences: Adapters vs. Tools

| Feature | Adapters | Tools |
| :--- | :--- | :--- |
| **Lifecycle** | Background processes managed by the host. | Ephemeral execution within a turn. |
| **Connectivity** | Persistent (WebSocket, Long-polling, etc.). | One-shot request/response. |
| **Initiation** | Can receive unsolicited inbound data. | Only run when called by the LLM. |
| **Implementation** | External workers (JSONL over stdio). | Rust built-ins or TypeScript modules. |

Sources: [website/docs-src/concepts/adapters.md:8-26]()

## Adapter Lifecycle

The adapter subsystem manages the full lifecycle of these connections, from configuration and secret resolution to process supervision and event routing.

1.  **Creation**: Agents or users create adapters using `create_adapter`. Configuration includes the platform type, source (`library`), and credentials referenced via secret IDs [website/docs-src/concepts/adapters.md:88-90](), [crates/executor/src/adapter/types.rs:91-98]().
2.  **Execution**: The host spawns a worker process (often a Node.js script) for the specific adapter type. These workers communicate with the Rust host using a JSONL protocol over `stdin`/`stdout` [crates/executor/src/adapter/worker.rs:100-116]().
3.  **Inbound Events**: When the worker receives a message (e.g., a Discord DM), it sends a `WorkerEvent::Message` to the host [crates/executor/src/adapter/worker.rs:37-48](). The host records this in the `AdapterStore` [crates/executor/src/adapter/store.rs:176-180]().
4.  **Outbound Messages**: The agent calls `send_adapter_message`. The host pushes this to the adapter's outbox as an `AdapterOutboundMessageRecord` [crates/executor/src/adapter/types.rs:110-129](), and the worker process claims and transmits it [crates/executor/src/adapter/worker.rs:17-26]().

For a deep dive into the internal mechanics, storage layout, and process supervision, see **[Adapter Architecture](#6.1)**.

## Supported Platforms

Exo supports a variety of platforms through its adapter worker architecture. Each platform has specific configuration requirements (e.g., OAuth tokens, QR code linking).

*   **IRC**: Standard IRC channel integration with support for TLS and optional `passwordSecretId` [website/docs-src/concepts/adapters.md:128]().
*   **ExoChat**: A hosted, text-only browser interface at `exoharness.ai` [website/docs-src/concepts/adapters.md:11-12]().
*   **Agent-CLI**: A local shell adapter that allows sending prompts to an agent from any directory via a Unix socket [website/docs-src/concepts/adapters.md:133]().
*   **Discord**: Supports text, attachments, and optional voice using `discord.js` [website/docs-src/concepts/adapters.md:131]().
*   **WhatsApp**: Uses the Baileys library; supports QR-code device linking [website/docs-src/concepts/adapters.md:129]().
*   **Signal**: Integration via `signal-cli` for secure messaging [website/docs-src/concepts/adapters.md:130]().
*   **Slack**: OAuth-based integration with support for thread replies [website/docs-src/concepts/adapters.md:132]().

For setup guides and platform-specific configuration details, see **[Platform Adapters](#6.2)**.

## Relationship to Sandbox and Conversations

Adapters interact closely with the sandbox and conversation subsystems to maintain security and context.

### System Topology: Inbound Message Flow

This diagram illustrates how an external message travels from a Platform Worker to the Agent's Sandbox.

```mermaid
graph LR
    subgraph "External World"
        [User] -- "Message" --> [Platform_API]
    end

    subgraph "Exo Host (Rust)"
        [run_worker_loop] -- "WorkerEvent::Message" --> [AdapterStore]
        [AdapterStore] -- "put_event" --> [AdapterEventRecord]
        [AdapterEventRecord] -- "Materialize" --> [Conversation]
    end

    subgraph "Sandbox (Guest)"
        [HarnessExecutor] -- "Run Turn" --> [Agent_Sandbox]
        [Agent_Sandbox] -- "send_adapter_message" --> [WorkerCommand::SendMessage]
    end

    [WorkerCommand::SendMessage] -- "Outbound" --> [run_worker_loop]
    [run_worker_loop] -- "API Request" --> [Platform_API]
```
Sources: [crates/executor/src/adapter/worker.rs:17-68](), [crates/executor/src/adapter/store.rs:176-180](), [website/docs-src/concepts/adapters.md:27-34]()

### Code Entity Map: Adapter Management

| System Name | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Adapter Config** | `AdapterConfig` | Defines the `worker_command`, `initialization` data, and `secret_env` [crates/executor/src/adapter/types.rs:25-36]() |
| **Adapter Record** | `AdapterRecord` | The durable state of an adapter, including `lifecycle_state` and `enabled` status [crates/executor/src/adapter/types.rs:72-89]() |
| **Lifecycle State** | `AdapterLifecycleState` | Enum tracking if a worker is `Starting`, `Running`, `Disabled`, or in `Error` [crates/executor/src/adapter/types.rs:15-23]() |
| **Worker Loop** | `run_worker_loop` | The main tokio task supervising the external process [crates/executor/src/adapter/worker.rs:70-78]() |
| **Delivery Status** | `AdapterDeliveryStatus` | Tracks outbound messages from `Queued` to `Delivered` or `Failed` [crates/executor/src/adapter/types.rs:131-139]() |

Sources: [crates/executor/src/adapter/types.rs:15-139](), [crates/executor/src/adapter/worker.rs:70-188]()

---

# Page: Adapter Architecture

# Adapter Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/executor/src/adapter/runtime.rs](crates/executor/src/adapter/runtime.rs)
- [crates/executor/src/adapter/store.rs](crates/executor/src/adapter/store.rs)
- [crates/executor/src/adapter/types.rs](crates/executor/src/adapter/types.rs)
- [crates/executor/src/adapter/worker.rs](crates/executor/src/adapter/worker.rs)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/precommit.mjs](scripts/precommit.mjs)

</details>



Adapters are long-running, host-managed processes that bridge the `exo` substrate to external communication platforms (e.g., IRC, Slack, Discord, WhatsApp). Unlike tools, which are typically short-lived and request-response oriented, adapters maintain persistent connections and asynchronously wake conversations in response to external events.

## Core Data Structures

The adapter system is built around several key records that define its state, configuration, and durable outbox.

### `AdapterRecord`
The `AdapterRecord` is the primary identity of an adapter. It contains the configuration, health status, and association with a specific agent and conversation.
*   **Definition**: [crates/executor/src/adapter/types.rs:72-89]()
*   **Key Fields**: Includes `id` (a `Uuid7`), `agent_id`, `conversation_id`, `enabled` status, and the `AdapterConfig`.
*   **Lifecycle States**: Adapters transition through `Starting`, `Running`, `Disabled`, and `Error` [crates/executor/src/adapter/types.rs:15-23]().

### `AdapterConfig`
Defines how the adapter runner should execute the worker process and manage its environment.
*   **Definition**: [crates/executor/src/adapter/types.rs:25-36]()
*   **`worker_command`**: A `Vec<String>` containing the command to spawn the worker (e.g., `["node", "worker.js"]`) [crates/executor/src/adapter/types.rs:29-29]().
*   **`secret_env`**: A list of `WorkerSecretEnvVar` mapping environment variables to `SecretId`s stored in the substrate [crates/executor/src/adapter/types.rs:35-35]().

### `AdapterEventRecord`
A durable log of events associated with an adapter, used for history and debugging.
*   **Definition**: [crates/executor/src/adapter/types.rs:100-107]()
*   **Types**: `Connected`, `Disconnected`, `Inbound`, `Outbound`, `Error`, and `Lifecycle` [crates/executor/src/adapter/types.rs:141-152]().

## Adapter Store Layout

The `AdapterStore` manages the filesystem-backed persistence for all adapter state within the `.exo/adapters/` directory [crates/executor/src/adapter/store.rs:20-22]().

| Path | Description |
| :--- | :--- |
| `.exo/adapters/*.json` | Individual `AdapterRecord` files named by ID [crates/executor/src/adapter/store.rs:105-109](). |
| `.exo/adapters/events/<id>/` | JSON records of all `AdapterEventRecord` entries [crates/executor/src/adapter/store.rs:177-180](). |
| `.exo/adapters/outbox/<id>/` | Pending `AdapterOutboundMessageRecord` files to be sent [crates/executor/src/adapter/store.rs:219-231](). |
| `.exo/adapters/targets/<id>/` | Mapping of external target IDs to internal `conversation_id`s [crates/executor/src/adapter/store.rs:315-327](). |
| `.exo/adapters/seen/<id>/` | Tracks `message_id`s to prevent duplicate processing of inbound events [crates/executor/src/adapter/store.rs:343-356](). |

**Sources**: [crates/executor/src/adapter/store.rs:19-32](), [crates/executor/src/adapter/store.rs:103-146]().

## The Adapter Runner Process

The adapter runner is a background process managed by `exo.sh` or the CLI via `exo adapter run`. It is responsible for supervising the lifecycle of all enabled adapters.

### Supervision Loop
The `run_adapters_watch` function [crates/executor/src/adapter/runtime.rs:72-152]() monitors the `AdapterStore` for enabled adapters and spawns a `supervise_adapter` task for each.

1.  **Reboot Announcement**: On startup, it claims any `reboot_notice` and announces it to all active adapter conversations [crates/executor/src/adapter/runtime.rs:80-92]().
2.  **Drain Logic**: If a `drain_marker` file is detected, the runner stops starting new work and exits once in-flight turns finish [crates/executor/src/adapter/runtime.rs:110-120]().
3.  **Backoff Strategy**: If a worker fails, the supervisor applies an exponential backoff (5s to 300s) before restarting, unless the worker was stable for >60s [crates/executor/src/adapter/runtime.rs:30-34]().

### Worker Process Protocol
The host communicates with the adapter worker over `stdin` (commands) and `stdout` (events) using a JSONL protocol [crates/executor/src/adapter/worker.rs:100-116]().

**Worker Events (Stdout -> Host)**:
*   `Connected`: Signals the worker has established its external connection [crates/executor/src/adapter/worker.rs:30-36]().
*   `Message`: An inbound message from the external platform [crates/executor/src/adapter/worker.rs:37-48]().
*   `Error`: Report a non-fatal worker error [crates/executor/src/adapter/worker.rs:54-56]().

**Worker Commands (Host -> Stdin)**:
*   `SendMessage`: Requests the worker to transmit an outbound message [crates/executor/src/adapter/worker.rs:17-26]().

**Sources**: [crates/executor/src/adapter/worker.rs:70-189]().

## Target-Scoped Security

Adapters enforce security by mapping external platform IDs (e.g., a Slack channel ID or IRC nick) to specific internal conversations.

1.  **Target Resolution**: When an inbound `WorkerEvent::Message` arrives, the system checks `AdapterStore::get_target_conversation` [crates/executor/src/adapter/store.rs:299-313]().
2.  **Conversation Creation**: If no mapping exists, the system creates a new conversation and pins it to that target via `AdapterTargetConversationRecord` [crates/executor/src/adapter/types.rs:155-161]().
3.  **Wakeup Turn**: The host triggers a "wakeup" turn, injecting the message as user input via `send_conversation_wakeup_content` [crates/executor/src/adapter/runtime.rs:27-27]().

## Data Flow: Inbound Message

The following diagram illustrates the flow from an external platform to the agent's conversation log.

### System Data Flow: Inbound Event
```mermaid
graph TD
    subgraph "External Platform"
        Ext[("Discord / Slack / IRC")]
    end

    subgraph "Adapter Worker (Node/TS)"
        Worker["worker_command"]
    end

    subgraph "Exo Host (Rust)"
        Runner["run_worker_loop"]
        Store["AdapterStore"]
        Wakeup["send_conversation_wakeup_content"]
    end

    subgraph "Substrate"
        Log[("Event Log")]
    end

    Ext -- "API Event" --> Worker
    Worker -- "WorkerEvent::Message (JSONL)" --> Runner
    Runner -- "check seen / resolve target" --> Store
    Runner -- "trigger turn" --> Wakeup
    Wakeup -- "record UserMessage" --> Log
```
**Sources**: [crates/executor/src/adapter/worker.rs:142-164](), [crates/executor/src/adapter/runtime.rs:72-152](), [crates/executor/src/adapter/store.rs:299-313]().

## Outbox Model

To ensure reliability, outbound messages use an "outbox" pattern. When an agent sends a message:

1.  The message is written to the outbox directory in `AdapterStore` [crates/executor/src/adapter/store.rs:219-231]().
2.  The `process_worker_commands` task monitors for new messages [crates/executor/src/adapter/worker.rs:125-129]().
3.  The message is serialized as a `WorkerCommand::SendMessage` and piped to the worker's `stdin` [crates/executor/src/adapter/worker.rs:17-26]().

### Code Entity Association: Outbound Message Path
```mermaid
graph LR
    subgraph "Executor Layer"
        Tool["send_adapter_message"]
        Runtime["AdapterRuntime"]
    end

    subgraph "Persistence"
        Store["AdapterStore::put_outbound_message"]
        Outbox[".exo/adapters/outbox/"]
    end

    subgraph "Process Management"
        CmdTask["process_worker_commands"]
        Stdin[("Worker Stdin")]
    end

    Tool --> Runtime
    Runtime --> Store
    Store --> Outbox
    Outbox -. "Notify" .-> CmdTask
    CmdTask --> Stdin
```
**Sources**: [crates/executor/src/adapter/worker.rs:125-129](), [crates/executor/src/adapter/store.rs:219-231]().

## Attachment Handling

Adapters support rich media (images, video, audio, documents) via the `AdapterAttachment` structure [crates/executor/src/adapter/types.rs:45-61]().
*   **Inbound**: The worker provides a URL or base64 data. The host downloads the media and makes it available to the agent.
*   **Outbound**: Agents provide a `sandbox_path`. The host reads the file from the sandbox and passes it to the worker [crates/executor/src/adapter/types.rs:56-56]().

**Sources**: [crates/executor/src/adapter/types.rs:45-70](), [crates/executor/src/adapter/worker.rs:18-26]().

---

# Page: Platform Adapters

# Platform Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/executor/src/adapter/store.rs](crates/executor/src/adapter/store.rs)
- [crates/executor/src/adapter/types.rs](crates/executor/src/adapter/types.rs)
- [crates/executor/src/adapter/worker.rs](crates/executor/src/adapter/worker.rs)
- [exo/README.md](exo/README.md)
- [website/docs-src/concepts/adapters.md](website/docs-src/concepts/adapters.md)

</details>



Adapters are long-running, host-managed connections to external surfaces that allow an agent to receive messages from outside the REPL and send explicit replies back [website/docs-src/concepts/adapters.md:8-10](). Unlike tools, which run during a model turn, adapters run continuously in a background process [website/docs-src/concepts/adapters.md:22-23]().

## System Data Flow

Adapters function as supervised worker processes that communicate with the Rust host via JSONL over `stdin`/`stdout` [website/docs-src/concepts/adapters.md:34-37](). Inbound events (like a message received on Discord) wake the conversation by creating a new turn, while outbound messages are triggered by the model calling the `send_adapter_message` tool [website/docs-src/concepts/adapters.md:24-25]().

### From External Event to Agent Turn

The following diagram illustrates how an external event is ingested by the `run_worker_loop` supervised loop and converted into a `WorkerEvent` that wakes the harness.

**Adapter Ingestion Flow**
```mermaid
sequenceDiagram
    participant P as "External Platform (Discord/IRC)"
    participant W as "Worker Process (worker.ts)"
    participant R as "Adapter Runtime (worker.rs)"
    participant H as "ExoHarness Substrate"

    P->>W: Socket Event (Message)
    W->>W: Normalize Event
    W->>R: JSONL: WorkerEvent::Message
    Note over R: run_worker_loop()
    R->>H: AdapterStore::put_event()
    R->>H: send_conversation_wakeup()
    H->>H: Create New Turn
```
**Sources:** [crates/executor/src/adapter/worker.rs:30-48](), [crates/executor/src/adapter/worker.rs:70-78](), [crates/executor/src/adapter/store.rs:176-180](), [website/docs-src/concepts/adapters.md:29-33]()

## Supported Platforms

### Discord
The Discord adapter uses `discord.js` and supports text, attachments, and voice [website/docs-src/concepts/adapters.md:16]().

*   **Configuration**: Requires a bot token stored as a secret (e.g., `botTokenSecretId`) [website/docs-src/concepts/adapters.md:131]().
*   **Trigger Modes**: Supports `all_messages` or `mentions_only` [website/docs-src/concepts/adapters.md:148]().
*   **Voice Support**: If enabled, spoken utterances are converted to standard events, and the agent's replies can be spoken back [website/docs-src/concepts/adapters.md:151-152]().
*   **Setup**: Can be initialized via `./exo.sh --setup discord` [website/docs-src/concepts/adapters.md:113]().

### ExoChat
The canonical web-based chat interface at `https://exoharness.ai`.
*   **Implementation**: Started by default in the canonical setup, providing a URL for browser-based interaction [website/docs-src/concepts/adapters.md:11-12]().
*   **Secrets**: Optional `secretId`; null generates and stores a host secret [website/docs-src/concepts/adapters.md:127]().

### Slack
Configured via OAuth and webhooks.
*   **Secrets**: Requires `botTokenSecretId` and `signingSecretId` [website/docs-src/concepts/adapters.md:132]().
*   **Setup**: Supported via the `exo.sh` setup flow and requires configuring the Slack Events API [website/docs-src/concepts/adapters.md:17]().

### WhatsApp & Signal
Both platforms operate as "Linked Devices."
*   **WhatsApp**: Uses the `Baileys` library. Setup involves scanning a QR code printed to the adapter logs [website/docs-src/concepts/adapters.md:14](), [website/docs-src/concepts/adapters.md:116-118]().
*   **Signal**: Uses `signal-cli` for linking via QR scan [website/docs-src/concepts/adapters.md:15](), [website/docs-src/concepts/adapters.md:130]().

### IRC & agent-cli
*   **IRC**: Supports `passwordSecretId` for authenticated servers and `mention` vs `all_messages` triggers [website/docs-src/concepts/adapters.md:128]().
*   **agent-cli**: A local shell adapter that uses a local unix socket to trigger agent turns from any directory [website/docs-src/concepts/adapters.md:133]().

## Adapter Management Tools

Agents interact with the adapter subsystem through a set of built-in tools [website/docs-src/concepts/adapters.md:65-75]().

| Tool Name | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `create_adapter` | Spawns a new worker | `name`, `source`, `config` |
| `list_adapters` | Shows active/health status | `last_connected_at_ms`, `last_error` |
| `send_adapter_message` | Outbound communication | `text`, `target`, `attachments` |
| `enable_adapter` | Re-enables a disabled worker | `adapter_id` |
| `disable_adapter` | Stops worker process | `adapter_id` |

**Sources:** [website/docs-src/concepts/adapters.md:67-75](), [crates/executor/src/adapter/store.rs:111-132]()

## Technical Implementation Details

### Attachment Handling
The system maps platform-specific attachments to a unified `AdapterAttachment` format [crates/executor/src/adapter/types.rs:45-61]().
*   **Kinds**: `Image`, `Video`, `Audio`, `Document` [crates/executor/src/adapter/types.rs:65-70]().
*   **Sources**: Supports `path`, `url`, `data` (base64), or `sandbox_path` [crates/executor/src/adapter/types.rs:50-56]().

### Worker Supervision
The Rust `run_worker_loop` function in `worker.rs` supervises worker processes [crates/executor/src/adapter/worker.rs:70-78]().
*   **Process Management**: Workers are spawned in their own process group to ensure cleanup of sub-children [crates/executor/src/adapter/worker.rs:94-99]().
*   **Message Durability**: Outbound messages progress through states: `Queued`, `InFlight`, `Delivered`, or `Failed` [crates/executor/src/adapter/types.rs:133-139]().
*   **Retries**: Failed deliveries are retried up to 3 times [crates/executor/src/adapter/store.rs:17]().

**Adapter Runtime Entity Map**
```mermaid
graph TD
    subgraph "Rust Substrate (crates/executor/src/adapter/)"
        A["AdapterStore"] -->|CRUD| B["AdapterRecord"]
        C["run_worker_loop()"] -->|stdin| D["WorkerCommand"]
        E["WorkerEvent"] -->|stdout| C
        C -->|persist| A
    end

    subgraph "Worker Protocol (JSONL)"
        D -->|SendMessage| F["Platform SDK"]
        F -->|Message/Connected| E
    end

    subgraph "Storage Layout (.exo/adapters/)"
        G["adapters/"]
        H["events/"]
        I["outbox/"]
    end

    A -.-> G
    A -.-> H
    A -.-> I
```
**Sources:** [crates/executor/src/adapter/worker.rs:17-68](), [crates/executor/src/adapter/types.rs:73-89](), [crates/executor/src/adapter/store.rs:134-146](), [website/docs-src/concepts/adapters.md:60-61]()

---

# Page: Task Scheduler

# Task Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/executor/Cargo.toml](crates/executor/Cargo.toml)
- [crates/executor/src/conversation_wakeup.rs](crates/executor/src/conversation_wakeup.rs)
- [crates/executor/src/scheduler_runtime.rs](crates/executor/src/scheduler_runtime.rs)
- [crates/executor/src/scheduler_store.rs](crates/executor/src/scheduler_store.rs)
- [crates/executor/src/scheduler_types.rs](crates/executor/src/scheduler_types.rs)
- [exo/scheduler-runner/src/main.rs](exo/scheduler-runner/src/main.rs)
- [website/docs-src/concepts/task-scheduler.md](website/docs-src/concepts/task-scheduler.md)

</details>



The Task Scheduler is an executor-level subsystem responsible for managing and executing recurring work within sandboxes. It operates independently of active user interaction, allowing agents to perform background operations such as monitoring external feeds, running periodic tests, or maintaining system state [website/docs-src/concepts/task-scheduler.md:8-12]().

## System Architecture

The scheduling system consists of a storage layer (`SchedulerStore`), a set of management tools exposed to the agent (e.g., `schedule_sandbox_task`), and a dedicated background process (`exo-scheduler-runner`) [website/docs-src/concepts/task-scheduler.md:13-16]().

### The Execution Pipeline

The `exo-scheduler-runner` binary periodically triggers the `run_due_tasks` function [exo/scheduler-runner/src/main.rs:75-77](). The execution follows a strict claim/execute/report pipeline:

1.  **Claim**: The runner identifies tasks whose `next_run_at_ms` is in the past and attempts to claim them using a lease mechanism to prevent duplicate execution [crates/executor/src/scheduler_store.rs:89-94]().
2.  **Backlog Management**: The scheduler evaluates missed fires based on the task's `MissedPolicy` (`Skip`, `Once`, or `All`) to determine how many runs are owed after downtime [crates/executor/src/scheduler_types.rs:77-89]().
3.  **Sandbox Resolution**: Based on the `ScheduledTaskSandboxMode`, the scheduler ensures the appropriate sandbox environment exists (Agent, Conversation, or TaskFresh) [crates/executor/src/scheduler_runtime.rs:8-9]().
4.  **Setup & Execute**: If a `setup_command` is defined, it is executed first. If it succeeds, the primary `command` is then executed [crates/executor/src/scheduler_runtime.rs:12-15]().
5.  **Persistence**: Results (stdout, stderr, exit codes) are recorded in a `ScheduledTaskRunRecord` and stored in the `SchedulerStore` [crates/executor/src/scheduler_runtime.rs:140-152]().
6.  **Reporting**: The scheduler "wakes up" the target conversation by sending a message containing the run results and the `report_prompt` [crates/executor/src/scheduler_runtime.rs:91]().

### Code Entity Mapping: Execution Flow

The following diagram maps the conceptual execution flow to specific Rust functions and types.

"Task Execution Flow"
```mermaid
graph TD
    subgraph "exo-scheduler-runner binary"
        Main["main()"] -- "calls" --> RDT["run_due_tasks()"]
    end

    subgraph "crates/executor/src/scheduler_runtime.rs"
        RDT -- "claims via" --> Store["SchedulerStore"]
        RDT -- "iterates" --> RT["run_task()"]
        RT -- "evaluates" --> MP["plan_missed_fires()"]
        RT -- "executes" --> FO["fire_once()"]
        FO -- "wakes" --> Wakeup["send_conversation_wakeup()"]
    end

    subgraph "crates/executor/src/scheduler_types.rs"
        STR["ScheduledTaskRecord"]
        STRUN["ScheduledTaskRunRecord"]
        MPOL["MissedPolicy"]
    end

    RT -- "updates" --> STR
    FO -- "creates" --> STRUN
    MP -- "uses" --> MPOL
```
Sources: [crates/executor/src/scheduler_runtime.rs:46-60](), [crates/executor/src/scheduler_runtime.rs:104-122](), [crates/executor/src/scheduler_runtime.rs:124-185](), [exo/scheduler-runner/src/main.rs:74-97]().

## ScheduledTaskRecord

The `ScheduledTaskRecord` is the source of truth for a task, including its schedule grid and current state.

| Field | Description |
| :--- | :--- |
| `schedule` | A cron string or alias (e.g., `@every 10m`, `@at <time>`) [crates/executor/src/scheduler_types.rs:33](). |
| `anchor_ms` | The origin of the schedule grid to prevent drift [crates/executor/src/scheduler_types.rs:49-52](). |
| `sandbox_mode` | Determines the sandbox lifecycle (Agent, Conversation, or TaskFresh) [crates/executor/src/scheduler_types.rs:131-138](). |
| `missed` | The `MissedPolicy` determining catch-up behavior [crates/executor/src/scheduler_types.rs:77-89](). |
| `report_prompt` | Instruction to the model on how to summarize results [crates/executor/src/scheduler_types.rs:41](). |
| `lease` | Current execution lock to prevent concurrent runs [crates/executor/src/scheduler_types.rs:155-159](). |

Sources: [crates/executor/src/scheduler_types.rs:24-70](), [website/docs-src/concepts/task-scheduler.md:29-40]().

## Durability and Redelivery

To ensure reliability, the scheduler uses an "at-least-once" delivery guarantee for conversation wakeups.

### Pending Fires
Before attempting a wakeup, the scheduler writes a `ScheduledFireRecord` to disk [crates/executor/src/scheduler_store.rs:147-156](). This record includes the full prompt intended for the conversation. Once the wakeup is confirmed by the harness, the fire record is marked as delivered [crates/executor/src/scheduler_store.rs:92-94]().

### Recovery on Startup
When `exo-scheduler-runner` starts, it calls `redeliver_pending_wakes` [crates/executor/src/scheduler_runtime.rs:71-74](). This function scans for fires that were recorded but never confirmed (e.g., due to a crash) and re-attempts the wakeup [crates/executor/src/scheduler_runtime.rs:75-97]().

Sources: [crates/executor/src/scheduler_runtime.rs:71-98](), [crates/executor/src/scheduler_types.rs:168-180](), [exo/scheduler-runner/src/main.rs:68-73]().

## Conversation Wakeup

Wakeups are the mechanism by which background tasks re-engage the LLM.

### Wakeup Mechanism
The system uses a `WakeupFileLock` to serialize access to a conversation [crates/executor/src/conversation_wakeup.rs:27](). This ensures that a scheduler wakeup does not interleave with a user message in a way that corrupts the event log. The `send_conversation_wakeup` function injects a new `User` message into the conversation, triggering the standard `HarnessExecutor` turn loop [crates/executor/src/conversation_wakeup.rs:14-19]().

### Code Entity Mapping: Wakeup Logic

"Wakeup Synchronization"
```mermaid
graph TD
    subgraph "crates/executor/src/conversation_wakeup.rs"
        SCW["send_conversation_wakeup()"]
        WFL["WakeupFileLock::acquire()"]
        CSL["conversation_send_lock()"]
    end

    subgraph "crates/executor/src/scheduler_runtime.rs"
        FO["fire_once()"] -- "calls" --> SCW
    end

    subgraph "Harness Interfaces"
        HC["HarnessConversation::send()"]
    end

    SCW -- "locks" --> WFL
    WFL -- "guards" --> HC
    HC -- "uses" --> CSL
```
Sources: [crates/executor/src/conversation_wakeup.rs:14-36](), [crates/executor/src/conversation_wakeup.rs:38-67](), [crates/executor/src/conversation_wakeup.rs:102-113]().

## Scheduler Store

The `SchedulerStore` manages the persistence of tasks, runs, and pending fires in the `.exo/scheduled-tasks/` directory [crates/executor/src/scheduler_store.rs:14-21]().

*   **Tasks**: Stored as individual JSON files in the `tasks/` subdirectory [crates/executor/src/scheduler_store.rs:118-123]().
*   **Runs**: Execution history is stored per-task [crates/executor/src/scheduler_store.rs:182]().
*   **Fires**: Pending wakeups are stored in `pending-fires/` until confirmed [crates/executor/src/scheduler_store.rs:151-152]().

Sources: [crates/executor/src/scheduler_store.rs:1-179]().

---

# Page: Model Runtime and Cost Tracking

# Model Runtime and Cost Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cost/Cargo.toml](crates/cost/Cargo.toml)
- [crates/cost/src/lib.rs](crates/cost/src/lib.rs)
- [crates/cost/src/loader.rs](crates/cost/src/loader.rs)
- [crates/cost/src/table.rs](crates/cost/src/table.rs)
- [crates/executor/src/basic_tests.rs](crates/executor/src/basic_tests.rs)
- [crates/executor/src/braintrust_tests.rs](crates/executor/src/braintrust_tests.rs)
- [crates/executor/src/executor_types.rs](crates/executor/src/executor_types.rs)
- [crates/executor/src/harness_basic_tests.rs](crates/executor/src/harness_basic_tests.rs)
- [crates/executor/src/rlm_tests.rs](crates/executor/src/rlm_tests.rs)

</details>



The model runtime layer provides a unified interface for interacting with various Large Language Model (LLM) providers while maintaining strict observability and cost controls. It translates internal system events into provider-specific payloads and tracks the financial impact of every model invocation.

## Model Runtime Interface

The system abstracts LLM interactions through the `ModelClient` trait [crates/executor/src/executor_types.rs:154-157](). This abstraction allows the executor to remain agnostic of the underlying provider (OpenAI, Anthropic, etc.) while supporting advanced features like streaming and tool calling via `ModelResponseStream` [crates/executor/src/executor_types.rs:160-163]().

### Responses API and Chat Completions
The runtime supports multiple interaction patterns:
*   **OpenAI Responses API**: Used for modern OpenAI models that require specific endpoint handling.
*   **Chat Completions API**: The standard interface for legacy OpenAI models and compatible providers like OpenRouter.
*   **Anthropic SDK**: Native integration for Claude models, supporting specific features like prompt caching [crates/cost/src/table.rs:96-104]().

### Lingua Message Format
To maintain provider-agnosticism, the codebase uses the **Lingua** message format (`lingua::Message`). This allows the system to represent complex message structures—including tool requests and results—in a universal format that is then translated to the specific wire format required by the provider [crates/executor/src/executor_types.rs:189-196]().

### Braintrust Tracing
The runtime integrates with **Braintrust** for detailed execution tracing. Metrics such as `prompt_tokens`, `completion_tokens`, and `time_to_first_token` are mapped to Braintrust-compatible names for observability [crates/executor/src/braintrust_tests.rs:9-29]().

### Entity Mapping: Runtime Logic
The following diagram bridges the high-level runtime concepts to the specific code entities implementing them.

**Runtime Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        R["Model Runtime"]
        T["Tracing"]
        M["Message Format"]
    end

    subgraph "Code Entity Space"
        MC["ModelClient"]
        BE["BasicExecutor"]
        RLM["RlmHarness"]
        BT["BraintrustTracingConfig"]
        LM["lingua::Message"]
    end

    R --- MC
    R --- BE
    R --- RLM
    T --- BT
    M --- LM

    BE -->|"Uses"| MC
    RLM -->|"Uses"| MC
    MC -->|"Processes"| LM
```
Sources: [crates/executor/src/executor_types.rs:154-157](), [crates/executor/src/harness_basic_tests.rs:33-37](), [crates/executor/src/rlm_tests.rs:66-67](), [crates/executor/src/executor_types.rs:33-33]().

## Cost Tracking System

Exo includes a comprehensive cost tracking system that calculates the USD cost of every LLM interaction based on token usage and model-specific pricing.

### LiteLLM Price Table
The system uses a `PricingTable` derived from LiteLLM's `model_prices_and_context_window.json` [crates/cost/src/table.rs:31-33](). This table maps model identifiers to their respective input, output, and cache token costs [crates/cost/src/table.rs:9-20](). The `load` function manages fetching this data from GitHub or a local cache with a 24-hour TTL [crates/cost/src/loader.rs:10-13]().

### Usage and Cost Records
When a model response is received, the system extracts usage statistics and calculates the cost:
*   **`TokenCounts`**: A structure that captures `prompt`, `completion`, `prompt_cached`, and `prompt_cache_creation` tokens [crates/cost/src/table.rs:23-28]().
*   **`compute_cost_usd`**: A function that applies the `PricingTable` rates to `TokenCounts`. It handles provider-specific billing logic, such as whether cached tokens are additive or subtractive [crates/cost/src/table.rs:84-105]().
*   **`provider_cost_usd`**: A field in the `ModelResponse` (and subsequently persisted in events) that stores the calculated financial impact [crates/executor/src/harness_basic_tests.rs:112-121]().

### Entity Mapping: Cost Infrastructure
The following diagram shows how token counts are transformed into financial records within the codebase.

**Cost Tracking Data Flow**
```mermaid
graph LR
    subgraph "Code Entities"
        MR["ModelResponse"]
        TC["TokenCounts"]
        PT["PricingTable"]
        CC["compute_cost_usd"]
    end

    MR -->|"Extracts"| TC
    TC --> CC
    PT --> CC
    CC -->|"Produces"| COST["cost_usd"]

    subgraph "Persistence"
        EV["EventData::UsageRecord"]
    end

    COST --> EV
```
Sources: [crates/cost/src/table.rs:84-105](), [crates/executor/src/harness_basic_tests.rs:182-190](), [crates/executor/src/executor_types.rs:199-203]().

## Supported Model Providers

Exo supports a wide range of providers through its unified runtime. Configuration is managed via `Binding` records, which store the model name and required credentials. The system uses a prefix-matching strategy to resolve specific model versions (e.g., `claude-sonnet-4-6-20251022`) to their base pricing entries [crates/cost/src/table.rs:66-81]().

For details on configuring specific providers like OpenRouter or local LLM endpoints, see **[Supported Model Providers](#8.1)**.

Sources: [crates/cost/src/table.rs:66-81](), [crates/executor/src/harness_basic_tests.rs:38-57]().

---

**Sources:**
*   `crates/executor/src/executor_types.rs`
*   `crates/executor/src/harness_basic_tests.rs`
*   `crates/executor/src/rlm_tests.rs`
*   `crates/executor/src/braintrust_tests.rs`
*   `crates/cost/src/table.rs`
*   `crates/cost/src/loader.rs`
*   `crates/cost/src/lib.rs`

---

# Page: Supported Model Providers

# Supported Model Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/src/main.rs](crates/cli/src/main.rs)
- [crates/executor/src/basic_tests.rs](crates/executor/src/basic_tests.rs)
- [crates/executor/src/executor_types.rs](crates/executor/src/executor_types.rs)
- [crates/executor/src/harness_basic_tests.rs](crates/executor/src/harness_basic_tests.rs)
- [crates/executor/src/rlm_tests.rs](crates/executor/src/rlm_tests.rs)
- [website/docs-src/concepts/bindings-and-secrets.md](website/docs-src/concepts/bindings-and-secrets.md)

</details>



This page documents how `exo` integrates with Large Language Model (LLM) providers. It covers the registration of models, secret management for API keys, and the specialized model execution strategies used by the substrate and the RLM (Recursive Language Model) executor.

## Overview

Model providers in `exo` are abstracted through the `ModelClient` trait and the `Binding::Llm` record type. This allows the system to support a variety of backends—including OpenAI, Anthropic, and OpenRouter—while providing a unified interface for agents to request completions. Configuration is persisted in the `exoharness` substrate, ensuring that model settings and credentials remain consistent across sessions.

### Data Flow and Architecture

The following diagram illustrates how a model request flows from an agent through the executor to an external LLM provider.

**Model Provider Integration Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt"]
        Response["Assistant Response"]
    end

    subgraph "Code Entity Space (executor crate)"
        HarnessExecutor["HarnessExecutor::execute_turn"]
        BasicExecutor["BasicExecutor (executor/src/lib.rs)"]
        ModelClient["ModelClient (executor_types.rs)"]
    end

    subgraph "Substrate (exoharness crate)"
        BindingRecord["Binding::Llm (bindings.rs)"]
        SecretStore["Secret (bindings.rs)"]
    end

    User --> HarnessExecutor
    HarnessExecutor --> BasicExecutor
    BasicExecutor -- "complete()" --> ModelClient
    ModelClient -- "resolve binding" --> BindingRecord
    BindingRecord -- "fetch credentials" --> SecretStore
    ModelClient --> Response
```
Sources: [crates/executor/src/harness_executor.rs:76-88](), [crates/executor/src/executor_types.rs:154-157](), [crates/executor/src/lib.rs:46-58](), [crates/exoharness/src/bindings.rs:9-17]()

## Model Registration

Models are registered in the `exo` system as **Bindings**. A binding associates a logical name (e.g., `gpt-4o`) with a specific provider model string, an optional base URL, and a secret ID containing the API key.

### CLI Configuration
The `exo model register` command (invoked via the `exo` CLI) is the primary entry point for configuring providers. It creates a `Binding::Llm` entry in the substrate [crates/cli/src/main.rs:118-120]().

*   **Custom Base URLs**: Supported for local inference (e.g., Ollama, vLLM) or proxy services like OpenRouter.
*   **Secret Association**: API keys are stored as `Secret` records, which are managed via the `PutSecretRequest` [crates/cli/src/main.rs:40-43]().

### Secret Management
API keys are never stored in plaintext. The system uses a `Secret` abstraction that can be backed by different providers [crates/cli/src/main.rs:43-43]().
*   **Storage**: Secrets live in the exoharness secret store, which is file-backed by default but supports secure backends like Apple Keychain [website/docs-src/concepts/bindings-and-secrets.md:14-15]().
*   **Resolution**: During a turn, the executor fetches the `Binding::Llm` and resolves the associated `Secret` to provide the `api_key` to the `ModelClient` [crates/executor/src/executor_types.rs:189-196]().

Sources: [crates/cli/src/main.rs:69-120](), [website/docs-src/concepts/bindings-and-secrets.md:6-47]()

## Supported Providers

The `ModelClient` implementations handle communication with various LLM providers. Requests are typically routed based on the `model` string and `base_url` defined in the `ModelRequest` [crates/executor/src/executor_types.rs:189-196]().

| Provider | Implementation Details |
| :--- | :--- |
| **OpenAI** | Standard Chat Completions API support. |
| **Anthropic** | Integrated via the `lingua` message format [crates/executor/src/harness_basic_tests.rs:14-15](). |
| **OpenRouter** | Configured by setting the `base_url` in the model binding. |
| **Custom/Local** | Any OpenAI-compatible API can be used by providing a custom `base_url`. |

Sources: [crates/executor/src/executor_types.rs:189-196](), [crates/executor/src/harness_basic_tests.rs:186-190]()

## Specialized Executors

### RLM (Recursive Language Model) Executor
The `RlmExecutor` (and its associated `RlmHarness`) provides a reasoning loop where the LLM can interact with a JavaScript REPL to process context before generating a final answer [crates/executor/src/rlm_tests.rs:24-66]().

*   **Context Processing**: It materializes conversation messages and allows the model to "inspect" them via tools.
*   **Tool Usage**: The RLM loop uses specialized tools like `repl_execute` and `subquery_variable` [crates/executor/src/rlm_tests.rs:40-40](), [crates/executor/src/rlm_tests.rs:170-170]().
*   **Events**: The RLM process emits custom events like `rlm_context_initialized` and `rlm_tool_result` to the event log [crates/executor/src/rlm_tests.rs:122-128]().

**RLM Execution Logic**
```mermaid
sequenceDiagram
    participant E as RlmHarness
    participant M as ModelClient
    participant T as ToolRuntime
    
    E->>M: complete(User Prompt)
    M-->>E: ModelResponse (tool_calls: [repl_execute])
    E->>T: execute("repl_execute", code)
    T-->>E: ToolResult (JS Output)
    E->>E: log_event("rlm_tool_result")
    E->>M: complete(JS Output + Original Prompt)
    M-->>E: ModelResponse ("FINAL(...)")
```
Sources: [crates/executor/src/rlm_tests.rs:24-131](), [crates/executor/src/executor_types.rs:58-58]()

### TypeScript Executor
The `TypeScriptHarness` allows model interaction logic to be defined in guest-side TypeScript code [crates/executor/src/executor_types.rs:59-60](). It uses a `TypeScriptHarnessConfig` to locate the module and any additional tool modules [crates/executor/src/executor_types.rs:65-69]().

Sources: [crates/executor/src/executor_types.rs:53-62](), [crates/executor/src/executor_types.rs:65-69]()

## Cost Tracking and Usage
The system tracks token usage and provider costs for every model completion to provide visibility into agent spend.
*   **LiteLLM Integration**: The CLI supports loading pricing data from a LiteLLM-compatible JSON via `--pricing-path` or `--pricing-url` [crates/cli/src/main.rs:113-117]().
*   **Usage Records**: `ModelResponse` includes `UniversalUsage` statistics [crates/executor/src/executor_types.rs:203-203]().
*   **Cost Calculation**: Costs are computed based on input/output token rates defined in the pricing fixture [crates/executor/src/harness_basic_tests.rs:186-190]().

Sources: [crates/cli/src/main.rs:113-117](), [crates/executor/src/executor_types.rs:199-212](), [crates/executor/src/harness_basic_tests.rs:182-190]()

---

# Page: Harness Examples and Tutorials

# Harness Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exoharness/containers/pi-sandbox/Dockerfile](exoharness/containers/pi-sandbox/Dockerfile)
- [exoharness/docs/coding-agent-harnesses.md](exoharness/docs/coding-agent-harnesses.md)
- [exoharness/examples/typescript/pi-harness.ts](exoharness/examples/typescript/pi-harness.ts)
- [exoharness/scripts/agent-harness-e2e.ts](exoharness/scripts/agent-harness-e2e.ts)
- [website/docs-src/getting-started/installation.md](website/docs-src/getting-started/installation.md)
- [website/docs-src/tutorials/custom-coding-agent.md](website/docs-src/tutorials/custom-coding-agent.md)
- [website/docs-src/tutorials/write-your-own-agent.md](website/docs-src/tutorials/write-your-own-agent.md)

</details>



This page provides an overview of the example harnesses and tutorials included in the Exo repository. These examples demonstrate how to utilize the `exoharness` substrate to build diverse AI agents, ranging from general-purpose assistants to specialized coding agents and game-playing bots.

Exo is designed around a "Bitter Lesson" philosophy, where the harness provides the infrastructure (sandboxes, tools, event logs) and the model provides the intelligence. The examples below illustrate how to compose these elements using the TypeScript guest-side runtime.

## The Canonical Exo Harness

The "Canonical" harness is the reference implementation of a long-running, self-improving AI agent. It is the default agent launched by the `setup.sh` script and the `exo.sh` orchestration tool.

- **Composition**: It composes multiple specialized tool modules including `scheduler-tools`, `sandbox-tools`, `guardian-tools`, `memory-tools`, and `web-tools`.
- **Identity and Self-Mapping**: It uses `EXO_IDENTITY_PROMPT` to define its persona and references a `SELF.md` file to understand its own codebase.
- **Self-Maintenance**: Through `guardian_action`, the agent can build Exo, check service status, and restart its own runners.
- **External Connectivity**: It manages adapters for Slack, Discord, and other platforms, handling wakeups and outbound replies.

For details, see [The Canonical Exo Harness](#9.1).

**Sources:** [website/docs-src/getting-started/installation.md:33-37](), [website/docs-src/tutorials/write-your-own-agent.md:189-190]()

## TypeScript Harness Examples

The `exoharness/examples/typescript/` directory contains several focused harnesses that demonstrate specific capabilities or integration patterns. These serve as templates for building custom agents from scratch.

| Harness | Purpose |
| :--- | :--- |
| `basic-harness.ts` | A minimal template using the default `runResponsesHarnessTurn` loop [website/docs-src/tutorials/write-your-own-agent.md:43-44](). |
| `sysmon-harness.ts` | Demonstrates host-side tool integration (CPU/Memory) and live context injection [website/docs-src/tutorials/write-your-own-agent.md:19-20](). |
| `coding-agent-harness.ts` | A multi-step agent with a `shell` tool and a custom `todowrite` tool for plan persistence [website/docs-src/tutorials/custom-coding-agent.md:14-15](). |
| `pi-harness.ts` | Wraps the Pi coding agent (`pi --mode json`) to run inside an Exo sandbox [exoharness/examples/typescript/pi-harness.ts:1-7](). |
| `codex-harness.ts` | Example for Codex-style coding agents [exoharness/scripts/agent-harness-e2e.ts:97-97](). |
| `claude-code-harness.ts` | Integration example for Claude Code-like capabilities [exoharness/scripts/agent-harness-e2e.ts:106-106](). |

### The Turn Loop Hook Pattern
Most TypeScript examples use the `runResponsesHarnessTurn` utility, which provides two primary hooks for customization:
1.  `instructions(context)`: Returns the instruction messages for each model round [website/docs-src/tutorials/write-your-own-agent.md:47-48]().
2.  `registerTools(tools, context)`: Populates the tool registry for each model round [website/docs-src/tutorials/write-your-own-agent.md:49-50]().

For details, see [TypeScript Harness Examples](#9.2).

**Sources:** [website/docs-src/tutorials/write-your-own-agent.md:1-189](), [website/docs-src/tutorials/custom-coding-agent.md:1-192](), [exoharness/examples/typescript/pi-harness.ts:1-229]()

## Game Boy Agent Example

The Game Boy agent is a specialized tutorial demonstrating how to integrate Exo with external emulators and real-time state.

- **Integration**: It uses a `PyBoy` emulator running as an HTTP server to provide game state.
- **Visual Feedback**: The harness injects live screenshots and RAM state into the model's context every turn.
- **Game Tools**: It provides tools like `press_buttons` and `wait` (via `game-tools.ts`) to allow the agent to interact with the game world.

For details, see [Game Boy Agent Example](#9.3).

**Sources:** [exoharness/scripts/agent-harness-e2e.ts:203-214]() (Refers to harness check patterns)

## Architecture Mapping

The following diagrams bridge the gap between high-level tutorial concepts and the underlying code entities.

### From Harness Definition to Execution
This diagram shows how a TypeScript harness (like `sysmon-harness.ts`) interacts with the `@exo/harness` library and the host substrate.

```mermaid
graph TD
  subgraph "Guest Space (TypeScript)"
    A["defineHarness()"] --> B["runTurn(context)"]
    B --> C["runResponsesHarnessTurn()"]
    C --> D["instructions() hook"]
    C --> E["registerTools() hook"]
    E --> F["registerBuiltInTools()"]
    E --> G["defineTool() / registerLibraryTools()"]
  end

  subgraph "Host Space (Rust Substrate)"
    H["TypeScriptExecutor"] --> I["runner.ts (ProtocolClient)"]
    I <--- "JSON-RPC" ---> B
    J["ExoHarness (Trait)"] --> H
    K["EventLog"] --> J
  end
```
**Sources:** [website/docs-src/tutorials/write-your-own-agent.md:24-50](), [exoharness/examples/typescript/pi-harness.ts:204-207]()

### External Agent Wrapping (Pi Example)
This diagram illustrates how Exo wraps an external CLI agent like Pi, treating its internal steps as Exo events.

```mermaid
graph LR
  subgraph "Exo Host"
    TH["pi-harness.ts"] -- "startSandboxProcess()" --> S["Sandbox Container"]
  end

  subgraph "Sandbox Container"
    S -- "spawns" --> P["pi --mode json"]
  end

  subgraph "Event Translation"
    P -- "stdout (JSON lines)" --> JL["jsonLines()"]
    JL -- "map" --> E["eventsForPiEvent()"]
    E -- "yields" --> EV["toolRequestedEvent / messagesEvent"]
  end
```
**Sources:** [exoharness/examples/typescript/pi-harness.ts:51-67](), [exoharness/examples/typescript/pi-harness.ts:158-202](), [exoharness/containers/pi-sandbox/Dockerfile:1-25]()

---

# Page: The Canonical Exo Harness

# The Canonical Exo Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/RSI.md](docs/RSI.md)
- [exo/README.md](exo/README.md)
- [website/docs-src/concepts/canonical-agent.md](website/docs-src/concepts/canonical-agent.md)
- [website/docs-src/concepts/tools.md](website/docs-src/concepts/tools.md)
- [website/docs-src/index.md](website/docs-src/index.md)
- [website/index.html](website/index.html)

</details>



The canonical exo harness, defined in `exo/harness.ts`, serves as the reference implementation for a high-capability AI agent within the Exo ecosystem. It demonstrates how to compose multiple specialized tool modules via the **Profiles** system, establish a durable agent identity, and manage complex integrations like Slack adapters and scheduled tasks.

Unlike minimal templates, the canonical harness is designed for recursive self-improvement and long-running operational tasks, providing the agent with tools for introspection, sandbox management, and host-side maintenance.

### Core Composition and the Profiles System

The harness is built using the `defineHarness` API [exo/harness.ts:42-49](). Its primary responsibility is to orchestrate the turn loop by registering a comprehensive suite of tools and providing system-level instructions. 

The harness uses a **Profile** architecture to manage tool sets. An `ExoProfile` interface defines a collection of tools, system instructions, and optional turn-start logic [exo/profiles/index.ts:5-10]().

| Profile | Purpose | Tools Included |
| :--- | :--- | :--- |
| **Bootstrap** | Minimal self-maintenance | `shell`, `inspect_tools`, `manage_tool`, `rebuild_and_restart_exo` [exo/profiles/bootstrap.ts:10-13]() |
| **Practical** | Full agent capabilities | Scheduler, Adapters, Sandbox, Memory, Web Search, Skills, and Introspection [exo/profiles/practical.ts:20-35]() |

The `registerExoTools` function composes these capabilities based on the active profile [exo/harness.ts:54-75]().

**Sources:** [exo/harness.ts:42-75](), [exo/profiles/index.ts:5-10](), [exo/profiles/bootstrap.ts:1-13](), [exo/profiles/practical.ts:1-40]()

### Identity and the Self-Map

The agent's personality and operational boundaries are defined by the `EXO_IDENTITY_PROMPT`, loaded from `exo/prompts/me.md` [exo/harness.ts:30-33](). This prompt establishes the agent as a "thoughtful research and operations assistant" and sets rules for side-effect boundaries [exo/prompts/me.md:1-7]().

A critical component of the canonical harness is the **Self-Map** (`SELF.md`). The harness points the agent to its own source code located at `/workspace/exo/exo/SELF.md` [exo/harness.ts:40](). This allows the agent to:
1.  Read its own implementation details before suggesting changes [exo/prompts/me.md:20-22]().
2.  Understand the relationship between its tools and the underlying Rust substrate.
3.  Perform "Guardian" actions, such as rebuilding the Exo binary or restarting runners, while maintaining state [exo/harness.ts:107-109]().

**Sources:** [exo/harness.ts:30-40](), [exo/prompts/me.md:1-25](), [exo/README.md:131-144]()

### Data Flow: From Turn to Execution

The following diagram illustrates how the `runTurn` function bridges the TypeScript guest environment to the core logic defined in the canonical harness.

**Harness Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Context)"
        A["User Input / Adapter Wakeup"] --> B["exoInstructions()"]
        B --> C["EXO_IDENTITY_PROMPT"]
        B --> D["SELF.md Mapping"]
        B --> E["exo-profile.md (User Prefs)"]
    end

    subgraph "Code Entity Space (TypeScript Harness)"
        F["defineHarness"] -- "calls" --> G["runResponsesHarnessTurn"]
        G -- "configures" --> H["registerExoTools()"]
        H -- "selects" --> I["PracticalProfile"]
        I -- "imports" --> J["registerSchedulerTools"]
        I -- "imports" --> K["registerGuardianTools"]
        I -- "imports" --> L["registerSandboxTools"]
    end

    B -- "provides messages to" --> G
    H -- "populates" --> M["HarnessToolRegistry"]
```
**Sources:** [exo/harness.ts:42-49](), [exo/harness.ts:54-75](), [exo/harness.ts:81-135](), [exo/profiles/practical.ts:20-35]()

### Implementation Detail: `exoInstructions`

The `exoInstructions` function [exo/harness.ts:81-135]() dynamically generates the system prompt for every turn. It injects:
*   **Dynamic Identity:** The agent's configured display name is retrieved from the `context` [exo/harness.ts:86-96]().
*   **Feature Modules:** Explicit instructions for how to use scheduled tasks, sandbox snapshots, and the guardian system [exo/harness.ts:101-109]().
*   **Adapter Logic:** Specific guidance for Slack and Discord, including how to handle `source: "voice"` wakeups and channel-specific addressing [exo/harness.ts:116-122]().
*   **Memory & Planning:** Requirements for using the `remember` tool for durable facts and `todowrite` for multi-step plans [exo/harness.ts:123-128]().
*   **User Profile:** If `.exo/exo-profile.md` exists, it is appended to provide local user context [exo/harness.ts:130-132]().

**Sources:** [exo/harness.ts:81-135](), [exo/README.md:184-201]()

### Extension via Composition

The canonical harness is designed to be extensible. By exporting `registerExoTools` and `exoInstructions`, other specialized harnesses (such as the Game Boy emulator agent) can "inherit" the standard Exo capabilities while adding their own domain-specific tools.

**Composition Pattern**
```mermaid
graph LR
    subgraph "exo/harness.ts"
        RT["registerExoTools"]
        EI["exoInstructions"]
    end

    subgraph "Custom Agent (e.g., GameBoy)"
        CH["Custom Harness"] -- "calls" --> RT
        CH -- "calls" --> EI
        CH -- "adds" --> GT["GameTools"]
        CH -- "adds" --> GP["Game Prompt"]
    end
```
**Sources:** [exo/harness.ts:51-53](), [website/docs-src/concepts/canonical-agent.md:71-77]()

### Slack and External Adapters

The harness includes a specific `SLACK_SETUP_PROMPT` [exo/harness.ts:34-37]() to guide the agent through the OAuth and socket mode setup process. The agent is instructed to treat adapters as "explicit side-effect boundaries," ensuring that it only calls `send_adapter_message` when an external reply is intentionally required [exo/prompts/me.md:11]().

**Sources:** [exo/harness.ts:34-37](), [exo/prompts/me.md:11-15](), [exo/README.md:81-130]()

---

# Page: TypeScript Harness Examples

# TypeScript Harness Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exoharness/containers/pi-sandbox/Dockerfile](exoharness/containers/pi-sandbox/Dockerfile)
- [exoharness/docs/coding-agent-harnesses.md](exoharness/docs/coding-agent-harnesses.md)
- [exoharness/examples/typescript/pi-harness.ts](exoharness/examples/typescript/pi-harness.ts)
- [exoharness/scripts/agent-harness-e2e.ts](exoharness/scripts/agent-harness-e2e.ts)
- [website/docs-src/getting-started/installation.md](website/docs-src/getting-started/installation.md)
- [website/docs-src/tutorials/custom-coding-agent.md](website/docs-src/tutorials/custom-coding-agent.md)
- [website/docs-src/tutorials/write-your-own-agent.md](website/docs-src/tutorials/write-your-own-agent.md)

</details>



The TypeScript harness runtime allows developers to define agent behavior using a high-level TypeScript API. This page covers the example harnesses provided in the `exoharness/examples/typescript/` directory, which demonstrate varying levels of complexity—from basic message passing to advanced recursive logic and integration with external coding tools like Claude Code and Cursor.

## The Harness Lifecycle

All TypeScript harnesses implement the `runTurn(context)` method defined via `defineHarness` [[exoharness/examples/typescript/pi-harness.ts:204-207]](). The `TurnContext` provides access to the conversation history, sandbox management, and tool execution.

### Shared Turn Loop Utility
Most examples utilize a standard LLM agent loop:
1.  **Materialize Messages**: Assembles conversation history and instructions into a prompt [[exoharness/examples/typescript/pi-harness.ts:208-216]]().
2.  **Model Completion**: Calls the configured LLM provider via the `ModelClient` [[exoharness/examples/typescript/pi-harness.ts:218-222]]().
3.  **Event Persistence**: Appends model responses, tool requests, and tool results to the event log [[exoharness/examples/typescript/pi-harness.ts:158-202]]().
4.  **Tool Execution**: Iteratively executes tool calls and feeds results back to the model until a stop condition is reached [[website/docs-src/tutorials/custom-coding-agent.md:20-23]]().

**Sources:** [exoharness/examples/typescript/pi-harness.ts:204-229](), [website/docs-src/tutorials/custom-coding-agent.md:17-25]()

## Example Harnesses

### Basic Harness
The `basic-harness.ts` is the simplest implementation. It delegates all logic to the standard `runResponsesHarnessTurn` loop without additional customization [[website/docs-src/tutorials/write-your-own-agent.md:32-43]]().

### Sysmon Harness (System Monitor)
The `sysmon-harness.ts` demonstrates how to inject live host-side data into the agent's context and register custom tools.
*   **Live Context**: It calculates host memory utilization (via `node:os`) and injects it into the prompt on every model round [[website/docs-src/tutorials/write-your-own-agent.md:162-181]]().
*   **Custom Tool**: Implements a `system_info` tool that reports platform, CPU count, and uptime [[website/docs-src/tutorials/write-your-own-agent.md:96-124]]().

**Sources:** [website/docs-src/tutorials/write-your-own-agent.md:8-20](), [website/docs-src/tutorials/write-your-own-agent.md:162-181]()

### Coding Agent Harness
This harness extends the system with durable planning and sandbox interaction.
*   **Sandbox Integration**: Uses the built-in `shell` tool to interact with the Docker-backed sandbox [[website/docs-src/tutorials/custom-coding-agent.md:33-41]]().
*   **Durable State**: Implements a `todowrite` tool that persists a task list as a conversation **Artifact** [[website/docs-src/tutorials/custom-coding-agent.md:55-108]]().
*   **Feedback Loop**: Reads the task list artifact and injects it back into the developer instructions each round [[website/docs-src/tutorials/custom-coding-agent.md:149-158]]().

**Sources:** [website/docs-src/tutorials/custom-coding-agent.md:8-15](), [website/docs-src/tutorials/custom-coding-agent.md:117-135]()

### Pi, Claude Code, and Cursor Harnesses
These harnesses wrap external agent runtimes to run inside Exo sandboxes, treating Exo events as the canonical state [[exoharness/docs/coding-agent-harnesses.md:3-5]]().

*   **Pi Harness**: Spawns the `pi` binary in `--mode json` within the sandbox. It maps Pi's internal steps (tool calls, results, and messages) to Exo events [[exoharness/examples/typescript/pi-harness.ts:158-202]]().
*   **Claude Code**: Configures a sandbox with the `exo-claude-code-sandbox` image and runs the Claude Code runtime [[exoharness/docs/coding-agent-harnesses.md:70-97]]().
*   **Cursor SDK**: Uses the `cursor-sdk-sandbox` and the `cursor-sdk-harness.ts` to integrate Cursor's agent capabilities [[exoharness/docs/coding-agent-harnesses.md:99-127]]().

**Sources:** [exoharness/examples/typescript/pi-harness.ts:1-5](), [exoharness/docs/coding-agent-harnesses.md:3-5](), [exoharness/scripts/agent-harness-e2e.ts:91-132]()

## Data Flow and Communication

The following diagram illustrates the data flow from a user request through the TypeScript harness to tool execution and back, specifically for external runtimes like Pi.

### Data Flow: External Agent Runtime (Pi)
```mermaid
graph TD
    User["User Input"] --> Host["Rust Substrate (ExoHarness)"]
    Host --> Executor["TypeScriptExecutor"]
    Executor --> Guest["TypeScript Harness (pi-harness.ts)"]
    
    subgraph "TypeScript Guest Space"
        Guest --> DefineHarness["defineHarness.runTurn()"]
        DefineHarness --> Materialize["materializeConversationMessages()"]
        Materialize --> StartSandbox["context.startSandboxProcess('pi --mode json')"]
    end

    StartSandbox --> PiProcess["Pi Binary (in Sandbox)"]
    PiProcess --> PiOutput["JSON Stream (stdout)"]
    PiOutput --> MapEvents["eventsForPiEvent()"]
    MapEvents --> Append["appendEvents()"]
    Append --> Host
    
    Sources["Sources: exoharness/examples/typescript/pi-harness.ts:158-229"]
```

## System Entities Mapping

This diagram bridges the Natural Language concepts to the specific code entities used to implement them in the TypeScript runtime.

### Entity Mapping: Harness and Tools
```mermaid
graph LR
    subgraph "Code Entity Space"
        TurnContext["TurnContext"]
        HarnessToolRegistry["HarnessToolRegistry"]
        Artifacts["conversation.writeArtifactJson()"]
        SandboxProc["context.startSandboxProcess()"]
        DefineTool["defineTool()"]
        Materialize["materializeConversationMessages()"]
    end

    subgraph "System Concepts"
        Tools["Agent Tools"]
        Persistence["Durable Memory"]
        Isolation["Sandbox Execution"]
        Context["Prompt Injection"]
        History["Event Log Source of Truth"]
    end

    Tools --- HarnessToolRegistry
    Tools --- DefineTool
    Persistence --- Artifacts
    Isolation --- SandboxProc
    Context --- TurnContext
    History --- Materialize

    Sources["Sources: website/docs-src/tutorials/custom-coding-agent.md:110-135, exoharness/examples/typescript/pi-harness.ts:208-210"]
```

## Writing a Custom Harness from Scratch

To write a custom harness, you must export a `defineHarness` configuration.

### 1. Define the Harness
Initialize the harness and specify the entry point for each turn.
[exoharness/examples/typescript/pi-harness.ts:204-207]()

### 2. Handle Sandbox Interactions
Use `context.startSandboxProcess` to run commands or start long-running agent binaries within the isolated environment.
[exoharness/examples/typescript/pi-harness.ts:219-222]()

### 3. Map External State to Exo Events
If wrapping an external agent, translate its output into Exo-compatible events like `toolRequestedEvent` and `messagesEvent`.
[exoharness/examples/typescript/pi-harness.ts:158-202]()

### 4. Persist State
Use `conversation.writeArtifactJson` to store data (like task lists) that should persist across multiple turns.
[website/docs-src/tutorials/custom-coding-agent.md:129-134]()

| Utility | Source File | Purpose |
| :--- | :--- | :--- |
| `defineHarness` | `@exo/harness` | Main entry point for the guest runtime. |
| `materializeConversationMessages` | `@exo/harness` | Flattens the event log into a list of messages. |
| `startSandboxProcess` | `TurnContext` | Spawns a process inside the conversation's sandbox. |
| `writeArtifactJson` | `Conversation` | Persists JSON data as a durable artifact. |

**Sources:** [exoharness/examples/typescript/pi-harness.ts:6-18](), [website/docs-src/tutorials/custom-coding-agent.md:110-112](), [exoharness/examples/typescript/pi-harness.ts:219-222]()

---

# Page: Game Boy Agent Example

# Game Boy Agent Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/docs-src/public/images/gameboy-agent-architecture.svg](website/docs-src/public/images/gameboy-agent-architecture.svg)
- [website/docs-src/public/images/gameboy-agent-view.png](website/docs-src/public/images/gameboy-agent-view.png)
- [website/docs-src/tutorials/game-emulator-integration.md](website/docs-src/tutorials/game-emulator-integration.md)

</details>



The Game Boy agent example demonstrates how to integrate the **exo** framework with an external, stateful system—in this case, a headless Game Boy emulator running Pokémon Red. The architecture follows a "sidecar" pattern where a Python-based emulator server provides a JSON-over-HTTP API that a TypeScript exo harness consumes to perform turns [website/docs-src/tutorials/game-emulator-integration.md:10-15]().

## Architecture Overview

The system is composed of four primary layers that bridge the gap between the emulator's raw memory and the model's decision-making process.

### System Data Flow
Title: Game Boy Agent Architecture and Data Flow
```mermaid
graph TD
    subgraph "Model Space"
        A["LLM (Vision + Tools)"]
    end

    subgraph "Exo Executor Layer"
        B["harness.ts (defineHarness)"]
        C["game-tools.ts (Tool definitions)"]
        D["emulator-client.ts (EmulatorClient)"]
    end

    subgraph "Sidecar Process (Python)"
        E["server.py (ThreadingHTTPServer)"]
        F["PyBoy Emulator"]
        G["memory_map.py (RAM Decoder)"]
    end

    A -- "Tool Calls" --> C
    C -- "Method Calls" --> D
    D -- "HTTP POST /press" --> E
    E -- "pyboy.button_press()" --> F
    F -- "pyboy.memory" --> G
    G -- "dict (GameState)" --> E
    E -- "JSON (FramePayload)" --> D
    D -- "describeState()" --> B
    B -- "screenshot + RAM text" --> A
```
Sources: [website/docs-src/tutorials/game-emulator-integration.md:10-16](), [website/docs-src/tutorials/game-emulator-integration.md:135-152](), [website/docs-src/tutorials/game-emulator-integration.md:22-31]()

## Emulator Sidecar (`server.py`)

The sidecar runs a headless [PyBoy](https://github.com/Baekalfen/PyBoy) instance. It treats the Game Boy environment as a turn-based system: the game clock only advances when the agent explicitly calls `/press` or `/tick` [website/docs-src/tutorials/game-emulator-integration.md:22-33]().

### Key Components:
- **`Emulator` Class**: Manages the PyBoy lifecycle, including handling button inputs and managing save-state checkpoints [website/docs-src/tutorials/game-emulator-integration.md:25-31]().
- **Deterministic Stepping**: The emulator stays fully frozen between requests, making the environment fully turn-based [website/docs-src/tutorials/game-emulator-integration.md:33-34]().
- **Live Viewer**: The sidecar provides a `/view` page for real-time observation of the agent's play [website/docs-src/tutorials/game-emulator-integration.md:8-9]().

Sources: [website/docs-src/tutorials/game-emulator-integration.md:22-34]()

## RAM Decoding (`memory_map.py`)

To provide the agent with "ground-truth" data, `memory_map.py` decodes specific WRAM (Work RAM) addresses from the Pokémon Red/Blue memory space. This prevents the agent from having to rely solely on OCR for critical stats like HP or coordinates [website/docs-src/tutorials/game-emulator-integration.md:37-41]().

The decoded state includes facts such as:
- **Location**: Current map name and (x, y) coordinates [website/docs-src/tutorials/game-emulator-integration.md:47-49]().
- **Status**: Whether the player is in a wild or trainer battle [website/docs-src/tutorials/game-emulator-integration.md:50-51]().
- **Party**: Detailed stats for Pokémon in the party (species, level, HP) [website/docs-src/tutorials/game-emulator-integration.md:52-52]().

Sources: [website/docs-src/tutorials/game-emulator-integration.md:37-54]()

## TypeScript Harness Integration

The agent is implemented as an exo TypeScript harness that wraps the HTTP API in a typed client [website/docs-src/tutorials/game-emulator-integration.md:58-61]().

### 1. Emulator Client
The `EmulatorClient` class in `agent/emulator-client.ts` provides a typed interface to the sidecar's HTTP API [website/docs-src/tutorials/game-emulator-integration.md:86-91](). It handles the conversion of the `FramePayload` (which includes a base64 screenshot and the RAM state) into TypeScript interfaces [website/docs-src/tutorials/game-emulator-integration.md:78-84]().

### 2. Game Tools
The agent interacts with the world through tools defined in `game-tools.ts` [website/docs-src/tutorials/game-emulator-integration.md:135-138]():
- `press_buttons`: Accepts an array of buttons (up, down, a, b, start, etc.) and timing parameters for holding and waiting [website/docs-src/tutorials/game-emulator-integration.md:154-173]().
- `wait`: Advances the emulator to let time pass (e.g., for cutscenes) [website/docs-src/tutorials/game-emulator-integration.md:28-28]().
- `save_checkpoint` / `load_checkpoint`: Manages emulator save-states for snapshotting and rewinding [website/docs-src/tutorials/game-emulator-integration.md:30-30]().

### 3. The Turn Loop & Vision Injection
The harness uses `describeState(state)` to render the RAM state into a compact text block for tool results and prompts [website/docs-src/tutorials/game-emulator-integration.md:129-131]().

Title: Model Round State Injection
```mermaid
sequenceDiagram
    participant H as harness.ts
    participant E as EmulatorClient
    participant M as LLM
    
    H->>E: frame()
    E-->>H: { screenshot_b64, state }
    H->>H: describeState(state)
    Note over H: Formats RAM state into text
    H->>M: Send System Prompt + RAM Text + Image
    M->>H: Tool Call (press_buttons)
    H->>E: press(...)
    E-->>H: { updated state }
    Note over H: Loop continues until model stops
```

This ensures that the model always acts on the *current* frame and ground-truth RAM data provided at the start of the round [website/docs-src/tutorials/game-emulator-integration.md:35-37]().

Sources: [website/docs-src/tutorials/game-emulator-integration.md:58-131](), [website/docs-src/tutorials/game-emulator-integration.md:152-173]()

---

# Page: Secrets and Security

# Secrets and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [crates/cli/src/secret_tests.rs](crates/cli/src/secret_tests.rs)
- [crates/cli/tests/integration_chat.rs](crates/cli/tests/integration_chat.rs)
- [crates/executor/src/harness_basic.rs](crates/executor/src/harness_basic.rs)
- [crates/executor/src/harness_helpers.rs](crates/executor/src/harness_helpers.rs)
- [crates/executor/src/rlm.rs](crates/executor/src/rlm.rs)
- [crates/executor/src/shared.rs](crates/executor/src/shared.rs)
- [crates/executor/src/typescript.rs](crates/executor/src/typescript.rs)
- [crates/exoharness/src/secrets.rs](crates/exoharness/src/secrets.rs)
- [website/docs-src/concepts/bindings-and-secrets.md](website/docs-src/concepts/bindings-and-secrets.md)

</details>



The Exo secret management system is designed around a **sealed secret model**. Its primary goal is to ensure that sensitive credential material (API keys, OAuth tokens) is never exposed to the LLM or stored in plain text within the event log. Security is enforced through a multi-layered approach involving strong encryption at rest, a hierarchical resolution strategy, and a strict separation between configuration (Bindings) and sensitive data (Secrets).

## Secret Management Architecture

Exo distinguishes between **Secrets** (the raw sensitive material) and **Bindings** (configuration that points to a secret). This allows agents and conversations to be shared or versioned without leaking keys [website/docs-src/concepts/bindings-and-secrets.md:8-10]().

### SecretCipher and Encryption
All secrets are encrypted at rest using **AES-256-GCM** via the `SecretCipher` struct [crates/exoharness/src/secrets.rs:20-22](). 

*   **Encryption**: When a secret is stored, `SecretCipher::encrypt_secret` generates a random 12-byte nonce and encrypts the JSON-serialized `Secret` payload [crates/exoharness/src/secrets.rs:29-44]().
*   **Decryption**: `SecretCipher::decrypt_secret` uses the same provider-derived key to return the plaintext `Secret` [crates/exoharness/src/secrets.rs:46-65]().

### SecretKeyProvider Implementations
The master key used for AES encryption is managed by implementations of the `SecretKeyProvider` trait [crates/exoharness/src/secrets.rs:68-70]().

| Implementation | Platform | Storage Mechanism |
| :--- | :--- | :--- |
| `AppleKeychainSecretKeyProvider` | macOS | Stores the master key in the system keychain under service `exo-exoharness-master-key` [crates/exoharness/src/secrets.rs:89-130](). |
| `FileBackedSecretKeyProvider` | Linux/Generic | Stores the master key in a local file with restricted permissions (`0o600`) [crates/exoharness/src/secrets.rs:132-167](). |
| `StaticSecretKeyProvider` | Testing | Uses a fixed in-memory key [crates/exoharness/src/secrets.rs:72-86](). |

### Code Entity Space: Secret Storage
The following diagram illustrates how the `SecretCipher` interacts with key providers to protect `Secret` data.

Title: Secret Encryption Flow
```mermaid
graph TD
    subgraph "crates/exoharness/src/secrets.rs"
        SC["SecretCipher"]
        SKP["<<interface>> SecretKeyProvider"]
        AKP["AppleKeychainSecretKeyProvider"]
        FBP["FileBackedSecretKeyProvider"]
    end

    subgraph "Storage Layer"
        KC["macOS Keychain"]
        FS["Filesystem (.exo/master.key)"]
    end

    SC -->|"get_or_create_key()"| SKP
    SKP <|-- AKP
    SKP <|-- FBP
    AKP -->|"entry.get_password()"| KC
    FBP -->|"std::fs::read(path)"| FS
    SC -->|"encrypt_secret(Secret)"| S["Secret (Plaintext)"]
    S -->|"EncryptedSecret"| ES["EncryptedSecret (AES-256-GCM)"]
```
Sources: [crates/exoharness/src/secrets.rs:20-167]()

## Secret Resolution Hierarchy

Secrets and Bindings follow a hierarchical resolution strategy. When the system needs a value (e.g., an API key for a model), it searches in the following order:

1.  **Conversation Scope**: Specific to a single chat session.
2.  **Agent Scope**: Defined for all conversations owned by a specific agent.
3.  **Global/Harness Scope**: Default values available to the entire system.

This hierarchy allows a single agent to use different credentials per conversation by overriding them at the conversation level [website/docs-src/concepts/bindings-and-secrets.md:33-38]().

### Model Binding Resolution
A common use case is resolving the API key for an LLM. The `resolve_model_binding` function demonstrates this flow:
1.  It searches for a `Binding::Llm` by name in the conversation's bindings [crates/executor/src/harness_helpers.rs:201-210]().
2.  It extracts the `secret_id` from the binding [crates/executor/src/harness_helpers.rs:211-216]().
3.  The executor later uses this `secret_id` to retrieve the decrypted value from the substrate, which handles the `SecretCipher` logic [crates/executor/src/harness_helpers.rs:197-219]().

Sources: [crates/executor/src/harness_helpers.rs:197-219](), [website/docs-src/concepts/bindings-and-secrets.md:33-38]()

## Sealed Secret Model

Exo employs a "Sealed Secret" architecture to prevent the LLM from ever seeing raw credential values.

*   **Host-Side Resolution**: Secrets are resolved by the `HarnessExecutor` or the `ExoHarness` substrate, which are "trusted" components [crates/executor/src/typescript.rs:176-198]().
*   **Tool Execution**: When a tool requires a secret (e.g., a shell command needing an API key), the executor injects the secret into the tool's environment variables or parameters just before execution [website/docs-src/concepts/bindings-and-secrets.md:40-47]().
*   **Event Log Safety**: The event log stores the `EncryptedSecret` structure (containing algorithm, nonce, and ciphertext) but never the plaintext `Secret` value [crates/exoharness/src/secrets.rs:170-174]().

### Code Entity Space: Execution Security
This diagram shows how secrets are injected into the runtime without passing through the LLM's context.

Title: Secure Secret Injection
```mermaid
graph TD
    subgraph "Trusted Host (Rust Substrate)"
        HE["TypeScriptExecutor"]
        SC["SecretCipher"]
        TR["BasicToolRuntime"]
    end

    subgraph "Untrusted Sandbox / Guest"
        Agent["LLM / runner.ts Process"]
        Tool["Executed Tool (e.g. curl)"]
    end

    Agent -->|"RuntimeRequest::ExecuteTool"| HE
    HE -->|"resolve_model_binding"| SC
    SC -->|"Plaintext Key"| TR
    TR -->|"Inject via Env"| Tool
    Tool -.->|"LLM never sees key"| Agent
```
Sources: [crates/executor/src/typescript.rs:176-198](), [crates/executor/src/harness_helpers.rs:197-219](), [website/docs-src/concepts/bindings-and-secrets.md:40-47]()

## Security Policy and Redaction

The system includes mechanisms to ensure sensitive data does not leak into the conversation history provided to the LLM.

*   **Event Materialization**: The `materialize_conversation_messages` function explicitly filters the event log. It only converts `EventData::Messages` and `EventData::ToolResult` into `lingua::Message` objects for the LLM [crates/executor/src/harness_helpers.rs:80-132]().
*   **Custom Event Handling**: Configuration changes like model overrides use a custom event type `conversation_model_config`. These are used for internal state management by the executor and are not automatically appended to the LLM's prompt history [crates/executor/src/harness_helpers.rs:18-28](), [crates/executor/src/harness_helpers.rs:134-160]().
*   **CLI Safety**: The CLI is designed to avoid echoing sensitive values in error messages. For example, `secret_value_from_env_arg` ensures that if a secret cannot be resolved from an environment variable, the error message does not accidentally reveal the variable's expanded content [crates/cli/src/secret_tests.rs:5-27]().

Sources: [crates/executor/src/harness_helpers.rs:18-160](), [crates/cli/src/secret_tests.rs:5-27]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.githooks/pre-commit](.githooks/pre-commit)
- [.githooks/pre-push](.githooks/pre-push)
- [.github/workflows/integration.yml](.github/workflows/integration.yml)
- [.oxlintrc.json](.oxlintrc.json)
- [AGENTS.md](AGENTS.md)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [crates/executor/src/adapter/runtime.rs](crates/executor/src/adapter/runtime.rs)
- [mise.toml](mise.toml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/precommit.mjs](scripts/precommit.mjs)

</details>



This page provides a high-level overview of the development workflow and testing strategies for the `exo` project. The codebase is a polyglot monorepo primarily consisting of a Rust-based substrate and a TypeScript-based harness runtime and tooling ecosystem.

## Development Workflow

The development environment is managed using `pnpm` for TypeScript/Node.js components and `cargo` for Rust components. The project uses `mise` to ensure consistent tool versions across development environments, including Node.js `22.15.0` and Rust `1.95` [mise.toml:1-5]().

### Build and Tooling
*   **Rust**: Standard `cargo` commands are used for building and managing the workspace crates. Debug binaries are emitted into `target/debug` [mise.toml:9]().
*   **TypeScript**: Managed via `pnpm`. The root `package.json` defines scripts for linting, formatting, and type-checking [package.json:7-25]().
*   **Quality Gates**: The project uses `oxlint` for high-performance linting and `oxfmt` for formatting TypeScript, JSON, and Markdown files [package.json:11-14](). Rust code is formatted via `rustfmt`.

### Pre-commit and Pre-push Pipeline
The project utilizes Git hooks to enforce code quality before commits and pushes:
1.  **Pre-commit**: A specialized script, `scripts/precommit.mjs`, orchestrates checks on staged files [scripts/precommit.mjs:1-71](). It runs `oxfmt`, `oxlint --fix`, and `rustfmt` only on modified files before running a full `pnpm check` [scripts/precommit.mjs:53-71]().
2.  **Pre-push**: Runs `cargo clippy` across the entire workspace to catch Rust-specific issues before code leaves the local machine [.githooks/pre-push:4]().

## Testing Strategy

The project employs a multi-tiered testing strategy to ensure the reliability of both the Rust substrate and the TypeScript harnesses.

### Rust Testing
Rust tests are divided into unit tests within crates and heavy integration tests. The integration suite covers real sandbox execution (Docker, local process) and model interactions.
For details, see [Rust Crate Structure and Testing](#11.1).

### TypeScript Testing
The TypeScript monorepo uses `vitest` for unit and component testing [package.json:18](). End-to-end (E2E) testing is performed via specialized scripts like `agent-harness-e2e.ts` that exercise the full agent turn loop [package.json:9]().
For details, see [TypeScript Package and Testing](#11.2).

## CI/CD Workflows

The project uses GitHub Actions to automate validation and testing across different operating systems.

### Integration Pipeline
The `integration.yml` workflow executes heavier tests that require specific environments, such as Docker. It runs a matrix across Linux (`ubuntu-latest`) and macOS (`macos-15`) to verify sandbox backends like `local-process` and `docker` [.github/workflows/integration.yml:24-39]().

### CI Process Topology

This diagram illustrates how CI jobs and local hooks map to the underlying code entities and quality tools.

```mermaid
graph TD
  subgraph "Local Hooks"
    PRE["pre-commit.mjs"]
    PUSH[".githooks/pre-push"]
  end

  subgraph "GitHub Actions (CI/CD)"
    INT["integration.yml"]
  end

  subgraph "Quality Tools"
    OXF["oxfmt"]
    OXL["oxlint"]
    RFMT["rustfmt"]
    CLIP["cargo clippy"]
    PCHK["pnpm check"]
  end

  PRE --> OXF
  PRE --> OXL
  PRE --> RFMT
  PRE --> PCHK
  PUSH --> CLIP
  
  INT --> DOCKER["cargo test --package exo (Docker)"]
  INT --> LOCAL["cargo test --package exo (Local)"]

  OXF -.-> ["package.json"]
  CLIP -.-> ["crates/executor/src/lib.rs"]
  DOCKER -.-> ["crates/exoharness/src/sandbox/container.rs"]
```
Sources: [.github/workflows/integration.yml:20-117](), [scripts/precommit.mjs:5-20](), [package.json:7-25](), [.githooks/pre-push:1-4]()

## Execution Layer Mapping

The development workflow ensures that the bridge between the Rust `TypeScriptExecutor` and the Node.js guest runtime remains stable. The `AdapterStore` and `run_worker_loop` manage the lifecycle of external platform connections [crates/executor/src/adapter/runtime.rs:16-22]().

```mermaid
graph LR
  subgraph "Rust Host Space"
    TSE["TypeScriptExecutor"]
    AS["AdapterStore"]
    RWL["run_worker_loop"]
  end

  subgraph "TypeScript Guest Space"
    PC["ProtocolClient (runner.ts)"]
    DH["defineHarness"]
  end

  TSE -- "spawns" --> PC
  RWL -- "WorkerCommand (stdio)" --> PC
  PC -- "invokes" --> DH
  AS -- "persists" --> DB[".exo/adapters/"]
```
Sources: [crates/executor/src/adapter/runtime.rs:22-28](), [crates/executor/src/adapter/store.rs:16](), [package.json:6-9]()

---

### Child Pages
*   **[Rust Crate Structure and Testing](#11.1)**: Details on the Rust workspace, `FakeExoHarness`, and integration tests.
*   **[TypeScript Package and Testing](#11.2)**: Details on `pnpm` workspaces, `vitest`, and E2E harness testing.

---

# Page: Rust Crate Structure and Testing

# Rust Crate Structure and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/src/secret_tests.rs](crates/cli/src/secret_tests.rs)
- [crates/cli/tests/integration_chat.rs](crates/cli/tests/integration_chat.rs)
- [crates/executor/src/adapter/tools.rs](crates/executor/src/adapter/tools.rs)
- [crates/executor/src/conversation_events.rs](crates/executor/src/conversation_events.rs)
- [crates/executor/src/test_support.rs](crates/executor/src/test_support.rs)
- [crates/exoharness/src/basic_tests.rs](crates/exoharness/src/basic_tests.rs)
- [crates/exoharness/src/contract_tests.rs](crates/exoharness/src/contract_tests.rs)
- [crates/exoharness/src/http/client.rs](crates/exoharness/src/http/client.rs)
- [crates/exoharness/src/http_tests.rs](crates/exoharness/src/http_tests.rs)
- [crates/exoharness/src/protocol.rs](crates/exoharness/src/protocol.rs)
- [crates/exoharness/src/server.rs](crates/exoharness/src/server.rs)
- [crates/exoharness/src/test_support.rs](crates/exoharness/src/test_support.rs)
- [fuzz/README.md](fuzz/README.md)

</details>



The `exo` project is organized as a Rust workspace containing several interconnected crates that separate the low-level persistence and sandbox substrate from the high-level LLM orchestration and CLI interface. Testing is structured around a "contract" model, ensuring that different sandbox backends and harness implementations (local or remote) behave consistently.

## Workspace Layout

The Rust workspace consists of the following primary members:

| Crate | Path | Purpose |
| :--- | :--- | :--- |
| `exoharness` | `crates/exoharness` | The substrate layer. Defines traits for agents, conversations, and sandboxes. Implements `BasicExoHarness` and the HTTP server/client protocol [crates/exoharness/src/server.rs:19-21](). |
| `executor` | `crates/executor` | The orchestration layer. Implements the turn lifecycle, tool execution, and the adapter runner system for external platforms [crates/executor/src/adapter/tools.rs:34-38](). |
| `exo` (CLI) | `crates/cli` | The entry point. Handles command-line parsing, TUI/REPL management, and secret configuration [crates/cli/src/secret_tests.rs:3-15](). |
| `cost` | `crates/cost` | Utility for tracking LLM token usage and estimating USD costs. |
| `firecracker-protocol` | `crates/firecracker-protocol` | Shared types for vsock communication with Firecracker microVMs. |

### System Mapping: Code Entities
The following diagram bridges the natural language concepts to the specific Rust entities implementing them.

**Code Entity Mapping**
```mermaid
graph TD
    subgraph "Substrate (exoharness)"
        A["ExoHarness Trait"] --> B["BasicExoHarness (Disk)"]
        A --> C["HttpExoHarness (Remote)"]
        D["Event Log"] --> E["EventData Enum"]
        F["Sandbox Backend"] --> G["ManagedSandboxBackend Trait"]
    end

    subgraph "Executor (executor)"
        H["HarnessExecutor"] --> I["execute_turn()"]
        J["Adapter System"] --> K["AdapterStore"]
        K --> L["record_host_event()"]
    end

    subgraph "Interface (cli)"
        M["exo binary"] --> N["CliEnvironment"]
        N --> O["secret_value_from_env_arg()"]
    end

    B -- "Implements" --> A
    C -- "Implements" --> A
    I -- "Writes to" --> D
    L -- "Appends to" --> D
```
**Sources:** [crates/exoharness/src/protocol.rs:60-75](), [crates/exoharness/src/server.rs:19-28](), [crates/executor/src/conversation_events.rs:169-173](), [crates/cli/src/secret_tests.rs:9-15]()

---

## Testing Infrastructure

Exo utilizes a specialized test infrastructure to simulate LLM responses and harness behavior without incurring costs or requiring live infrastructure.

### Contract Testing
To ensure that different `ManagedSandboxBackend` implementations (Docker, Daytona, LocalProcess) and `ExoHarness` implementations behave identically, the project uses **Contract Tests**. These are generic test suites defined in `crates/exoharness/src/contract_tests.rs`.

*   **CRUD Contract**: `supports_agent_and_conversation_crud` verifies that an implementation can create, list, and delete agents and conversations, and that slugs are properly released [crates/exoharness/src/contract_tests.rs:116-189]().
*   **Thread/Conversation Compatibility**: `supports_thread_api_and_conversation_compatibility` ensures the system correctly handles the migration/aliasing between "Threads" and "Conversations" [crates/exoharness/src/contract_tests.rs:19-114]().
*   **Pagination Contract**: `list_conversations_returns_recent_first_and_paginates` verifies the ordering and cursor logic for large conversation lists [crates/exoharness/src/contract_tests.rs:191-207]().

### HTTP & Remote Testing
The `HttpExoHarness` is tested by wrapping a `BasicExoHarness` in an `ExoHarnessServer` and running the contract tests over a local TCP listener [crates/exoharness/src/http_tests.rs:33-49](). This ensures the JSON-RPC-like protocol correctly serializes all harness operations [crates/exoharness/src/protocol.rs:79-239]().

**Sources:** [crates/exoharness/src/contract_tests.rs:19-207](), [crates/exoharness/src/http_tests.rs:33-49](), [crates/exoharness/src/protocol.rs:79-239]()

---

## Integration Tests

Integration tests verify the end-to-end flow, including filesystem persistence and external provider integration.

### Snapshot and Round-Trip Tests
The `integration_chat` test exercises the real `exo` binary against a real sandbox provider and a `wiremock`-backed fake OpenAI endpoint [crates/cli/tests/integration_chat.rs:1-10]().

**Integration Test Architecture**
```mermaid
graph LR
    subgraph "Test Process"
        A["integration_chat.rs"] -- "spawns" --> B["exo binary"]
    end

    subgraph "External Mocks"
        B -- "POST /responses" --> C["wiremock Server"]
        C -- "canned_response_body()" --> B
    end

    subgraph "Sandbox"
        B -- "run_in_sandbox()" --> D["SandboxProvider"]
        D -- "stdout/stderr" --> B
    end

    subgraph "Persistence"
        B -- "write" --> E[".exo root tempdir"]
    end
```
**Sources:** [crates/cli/tests/integration_chat.rs:67-85](), [crates/cli/tests/integration_chat.rs:119-189](), [crates/cli/tests/integration_chat.rs:209-214]()

### Key Integration Scenarios
*   **Sandbox Stdio**: Verifies interactive environment variables and stdio streams across `LocalProcess`, `Docker`, and `AppleContainer` [crates/cli/tests/integration_chat.rs:20-44]().
*   **Secret Masking**: `env_secret_error_does_not_echo_shell_expanded_secret` ensures that sensitive values are never leaked into error messages or logs if an environment variable is misconfigured [crates/cli/src/secret_tests.rs:5-15]().
*   **Host Events**: `record_host_event` tests the injection of lifecycle markers (like `HOST_EVENT_REBOOT`) into the canonical event log by the adapter runner [crates/executor/src/conversation_events.rs:169-179]().

**Sources:** [crates/cli/src/secret_tests.rs:5-15](), [crates/executor/src/conversation_events.rs:20-31](), [crates/cli/tests/integration_chat.rs:120-127]()

---

## Running Tests

Tests are managed via standard `cargo` commands. Because some tests require specific environments, they are categorized by features and attributes.

### Common Test Commands

| Command | Description |
| :--- | :--- |
| `cargo test` | Runs all non-ignored unit and contract tests. |
| `cargo test --package exoharness` | Runs substrate and protocol tests [crates/exoharness/src/basic_tests.rs:41-54](). |
| `cargo test -- --ignored` | Runs integration tests that require Docker or external providers [crates/cli/tests/integration_chat.rs:118-119](). |
| `EXO_TEST_SANDBOX_BACKEND=local-process cargo test -- --ignored` | Selects the sandbox backend for integration tests [crates/cli/tests/integration_chat.rs:29-36](). |

### Test Support Utilities
The `test_support` modules provide `local_test_config` functions to quickly instantiate a `BasicExoHarnessConfig` using a `SecretBackendChoice::Static` key, avoiding the need for a real OS keychain during testing [crates/exoharness/src/test_support.rs:8-15](), [crates/executor/src/test_support.rs:7-14]().

**Sources:** [crates/exoharness/src/test_support.rs:8-15](), [crates/executor/src/test_support.rs:7-14](), [crates/exoharness/src/basic_tests.rs:41-54]()

---

# Page: TypeScript Package and Testing

# TypeScript Package and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.oxfmtrc.json](.oxfmtrc.json)
- [crates/executor/src/adapter/runtime.rs](crates/executor/src/adapter/runtime.rs)
- [exoharness/containers/pi-sandbox/Dockerfile](exoharness/containers/pi-sandbox/Dockerfile)
- [exoharness/docs/coding-agent-harnesses.md](exoharness/docs/coding-agent-harnesses.md)
- [exoharness/examples/typescript/pi-harness.ts](exoharness/examples/typescript/pi-harness.ts)
- [exoharness/scripts/agent-harness-e2e.ts](exoharness/scripts/agent-harness-e2e.ts)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/precommit.mjs](scripts/precommit.mjs)
- [tsconfig.json](tsconfig.json)

</details>



This page documents the TypeScript monorepo setup, build pipeline, and testing infrastructure. The TypeScript environment serves two primary roles: providing the guest-side harness runtime for agents and powering the project's documentation and marketing websites.

## Monorepo Setup and Workspaces

The project uses `pnpm` as the package manager, managed via the `packageManager` field in the root configuration [package.json:72-72](). The environment is configured as a monorepo that supports both backend harness logic and frontend React/VitePress applications.

### Core Dependencies
The TypeScript stack relies on several key categories of dependencies:
*   **Model SDKs**: Integration with Anthropic (`@anthropic-ai/sdk`), OpenAI (`openai`), and Cursor (`@cursor/sdk`) [package.json:27-28, 31-31, 42-42]().
*   **Protocol & Data**: Braintrust Lingua for message formatting and tracing [package.json:29-30, 36-36]().
*   **Frontend**: React 19, Tailwind CSS 4, and Vite [package.json:47-48, 55-55, 65-65, 68-68]().
*   **Utilities**: `undici` for robust fetching and `linkedom`/`readability` for web scraping tools [package.json:33-33, 40-40, 52-52]().

### TypeScript Configuration
The `tsconfig.json` defines a modern ESM environment using `ES2022` targets and `Bundler` module resolution [tsconfig.json:3-11](). It uses path aliases to manage internal module boundaries:

| Alias | Target Path |
| :--- | :--- |
| `@exo/harness` | `./exoharness/typescript/harness/index.ts` |
| `@exo/model-runtime/shared` | `./exoharness/typescript/model-runtime/shared.ts` |
| `@exo/codex/app-server` | `./exoharness/typescript/codex/app-server.ts` |

*Sources: [package.json:1-73](), [tsconfig.json:1-38]()*

---

## Build and Quality Scripts

The root `package.json` defines the entry points for the development lifecycle.

### Primary Scripts
*   **`pnpm check`**: The aggregate quality gate, running linting, type-checking, and unit tests [package.json:8-8]().
*   **`pnpm typecheck`**: Uses `tsgo` to validate types without emitting files [package.json:19-19]().
*   **`pnpm docs:build`**: Generates the VitePress documentation site located in `website/docs-src` [package.json:20-20]().
*   **`pnpm website:build`**: Builds the main React website and then triggers the documentation build [package.json:22-22]().

### Pre-commit Quality Gate
The project enforces strict quality standards via `scripts/precommit.mjs`, which is triggered by a Git hook [scripts/precommit.mjs:1-71]().

**Pre-commit Execution Flow**
1.  **File Discovery**: Identifies staged files using `git diff --cached` [scripts/precommit.mjs:29-38]().
2.  **Formatting**: Runs `oxfmt` on supported extensions (JS, TS, JSON, MD, YAML) [scripts/precommit.mjs:5-17, 54-57]().
3.  **Linting**: Runs `oxlint --fix` on JavaScript and TypeScript files [scripts/precommit.mjs:59-63]().
4.  **Rust Formatting**: Triggers `rustfmt` for `.rs` files to ensure cross-language consistency [scripts/precommit.mjs:65-69]().
5.  **Final Check**: Executes `pnpm check` to ensure no regressions were introduced by auto-fixes [scripts/precommit.mjs:71-71]().

*Sources: [package.json:7-25](), [scripts/precommit.mjs:1-71]()*

---

## Testing Infrastructure

The testing strategy is divided into unit/module tests (Vitest) and live end-to-end checks.

### Unit Testing (Vitest)
Unit tests are executed via `vitest run` [package.json:18-18](). These tests typically cover model runtime logic, cost calculation, and harness utility functions.

### End-to-End Agent Harness Testing
The `exoharness/scripts/agent-harness-e2e.ts` script provides a comprehensive integration check for the TypeScript coding agent harnesses (Codex, Claude Code, Cursor, and Pi) [exoharness/scripts/agent-harness-e2e.ts:16-26, 91-132]().

**E2E Test Lifecycle**
1.  **Setup**: Creates a temporary `exo` root directory and resolves the `exo` binary [exoharness/scripts/agent-harness-e2e.ts:88-89]().
2.  **Registration**: Configures secrets and registers models for the specific harness being tested [exoharness/scripts/agent-harness-e2e.ts:206-206, 216-219]().
3.  **Agent Creation**: Spawns a new agent instance using the specific TypeScript module (e.g., `exoharness/examples/typescript/pi-harness.ts`) [exoharness/scripts/agent-harness-e2e.ts:207-207, 221-245]().
4.  **History/Replay Check**: Creates a conversation and verifies the agent can process historical events [exoharness/scripts/agent-harness-e2e.ts:208-208]().
5.  **Sandbox Escape Check**: (Optional) Verifies that the agent remains confined within its sandbox [exoharness/scripts/agent-harness-e2e.ts:209-209]().

**Code Entity to Test Logic Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Run E2E Test"]
        B["Verify History Replay"]
        C["Check Sandbox Security"]
    end

    subgraph "Code Entity Space"
        A --> D["pnpm e2e:agent-harnesses"]
        D --> E["exoharness/scripts/agent-harness-e2e.ts"]
        E --> F["runHarnessChecks()"]
        F --> G["runHistoryReplayCheck()"]
        F --> H["runSandboxEscapeCheck()"]
        G --> I["runExo(['conversation', 'send', ...])"]
    end
```

*Sources: [package.json:9-9](), [exoharness/scripts/agent-harness-e2e.ts:1-245](), [exoharness/docs/coding-agent-harnesses.md:163-174]()*

---

## Harness Example: Pi Harness
The `exoharness/examples/typescript/pi-harness.ts` demonstrates how a third-party agent (Pi) is integrated. It maps Pi's JSON-line events to canonical Exo events like `toolRequestedEvent` and `toolResultEvent` [exoharness/examples/typescript/pi-harness.ts:162-202]().

**Pi Harness Event Mapping**
```mermaid
sequenceDiagram
    participant Pi as "Pi Binary (Sandbox)"
    participant Harness as "pi-harness.ts"
    participant Exo as "Exo Substrate"

    Pi->>Harness: {"type": "tool_execution_start", "toolName": "shell", ...}
    Harness->>Exo: toolRequestedEvent()
    Exo-->>Harness: Result
    Harness->>Pi: Send Result via Stdin
    Pi->>Harness: {"type": "message_end", "message": {"role": "assistant", "content": [...]}}
    Harness->>Exo: messagesEvent() with usageRecord()
```

*Sources: [exoharness/examples/typescript/pi-harness.ts:1-229](), [exoharness/containers/pi-sandbox/Dockerfile:1-25]()*

---

## Adapter Runtime and Lifecycle
The `crates/executor/src/adapter/runtime.rs` manages long-running host connections. It includes a `drain` mechanism to allow graceful restarts when a `drain_marker` file is detected [crates/executor/src/adapter/runtime.rs:41-51, 109-121]().

**Adapter Supervision Flow**
1.  **Start**: `run_adapters_watch` identifies enabled adapters in the `AdapterStore` [crates/executor/src/adapter/runtime.rs:72-76, 122-123]().
2.  **Supervise**: Spawns `supervise_adapter` for each unique adapter ID [crates/executor/src/adapter/runtime.rs:135-142]().
3.  **Reboot Notice**: If a `reboot_notice` file exists, it triggers `announce_reboot` to notify external platforms (e.g., Slack, Discord) that the agent is back online [crates/executor/src/adapter/runtime.rs:80-92, 161-174]().

*Sources: [crates/executor/src/adapter/runtime.rs:1-174]()*

---

# Page: Website and Documentation

# Website and Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [website/.assetsignore](website/.assetsignore)
- [website/chat.html](website/chat.html)
- [website/components.json](website/components.json)
- [website/docs-src/.vitepress/config.mts](website/docs-src/.vitepress/config.mts)
- [website/docs-src/tutorials/index.md](website/docs-src/tutorials/index.md)
- [website/src/chat.css](website/src/chat.css)
- [website/src/chat.jsx](website/src/chat.jsx)
- [website/src/components/ui/attachment.tsx](website/src/components/ui/attachment.tsx)
- [website/src/components/ui/avatar.tsx](website/src/components/ui/avatar.tsx)
- [website/src/components/ui/badge.tsx](website/src/components/ui/badge.tsx)
- [website/src/worker.js](website/src/worker.js)
- [website/wrangler.jsonc](website/wrangler.jsonc)

</details>



This section describes the web infrastructure and documentation system for exo. The project uses a unified deployment model where static documentation, a React-based chat application, and a Cloudflare Workers backend coexist within the `website/` directory and are served from a single Cloudflare Workers instance.

## Documentation Infrastructure (VitePress)

The exo documentation is built using **VitePress** and located in `website/docs-src/`. It serves as the primary technical resource for users and developers.

### Configuration and Structure
The site is configured via `website/docs-src/.vitepress/config.mts`. Key implementation details include:
*   **Base Path**: The documentation is served under the `/docs/` subpath [[website/docs-src/.vitepress/config.mts:8-8]]().
*   **Output Directory**: Build artifacts are emitted to `../dist/docs`, allowing the Cloudflare Worker to serve them as static assets [[website/docs-src/.vitepress/config.mts:9-9]]().
*   **Sidebar**: Organized into four main sections: Overview, Getting Started, Concepts, and Tutorials [[website/docs-src/.vitepress/config.mts:30-86]]().

### Content Organization
| Section | Purpose |
| :--- | :--- |
| **Getting Started** | Installation, first sessions, and sandboxed conversations [[website/docs-src/.vitepress/config.mts:33-45]](). |
| **Concepts** | Deep dives into the Data Model, Time Travel, Bindings, and the Canonical Agent [[website/docs-src/.vitepress/config.mts:47-68]](). |
| **Tutorials** | Step-by-step guides for custom agents and game integrations [[website/docs-src/tutorials/index.md:1-20]](). |

**Sources:** [[website/docs-src/.vitepress/config.mts]](), [[website/docs-src/tutorials/index.md]]()

---

## ExoChat Marketing and Web Application

The marketing site and the **ExoChat** interface are built using **React 19** and **Tailwind CSS**.

### Implementation Details
*   **Entry Point**: `website/chat.html` serves as the shell, loading `website/src/chat.jsx` as a module [[website/chat.html:9-9]]().
*   **UI Components**: Uses a custom set of components (built on Radix UI and Shadcn) located in `website/src/components/ui/`, including `Avatar`, `Bubble`, `MessageScroller`, and `Attachment` [[website/src/chat.jsx:14-41]]().
*   **Styling**: Controlled by `website/src/chat.css`, which defines a dark-themed color palette and specific utilities for chat bubbles and tool attachments [[website/src/chat.css:70-109]]().

### Application State
The `ChatApp` component [[website/src/chat.jsx:43-43]]() manages the session state, including:
*   **Events**: A list of chat events (messages, tool calls, notices) [[website/src/chat.jsx:45-47]]().
*   **Status**: Real-time connection status for the WebSocket (signal), the peer (user/agent), and data encryption [[website/src/chat.jsx:53-70]]().

**Sources:** [[website/src/chat.jsx]](), [[website/chat.html]](), [[website/src/chat.css]]()

---

## ExoChat Web Worker (Cloudflare Workers)

The backend infrastructure is a Cloudflare Worker defined in `website/src/worker.js`. It handles static asset routing and provides a signaling layer for peer-to-peer chat sessions via **Durable Objects**.

### RendezvousSession (Durable Object)
The `RendezvousSession` class [[website/src/worker.js:14-14]]() manages WebSocket-based communication between an agent and a user.

*   **Role Management**: It supports two roles: `agent` and `user` [[website/src/worker.js:193-198]]().
*   **Message Relaying**: Messages sent by one peer are broadcast to the other peer(s) in the same session via `webSocketMessage` [[website/src/worker.js:62-93]]().
*   **Presence**: It broadcasts a `presence` message whenever a peer joins or leaves, allowing the UI to update connection indicators [[website/src/worker.js:110-131]]().
*   **TTL**: Sessions have a 30-minute Time-To-Live (TTL), enforced by an `alarm` that closes sockets and clears storage [[website/src/worker.js:11-11]](), [[website/src/worker.js:103-108]]().

### Routing Logic
The main worker `fetch` handler [[website/src/worker.js:135-177]]() routes requests based on path patterns:
1.  **WebSockets**: Paths matching `WS_PATH_PATTERN` (/chat/ws/:id) are routed to the `RENDEZVOUS` Durable Object [[website/src/worker.js:148-153]]().
2.  **Session Pages**: `isSessionPage` [[website/src/worker.js:179-191]]() checks for paths like `/chat/s/:id` or `/chat/agent/:id` to serve the `chat.html` asset [[website/src/worker.js:155-159]]().
3.  **Static Assets**: All other requests are served from the `ASSETS` binding, which points to the `dist` directory [[website/src/worker.js:174-175]](), [[website/wrangler.jsonc:5-9]]().

### ExoChat Data Flow
The following diagram illustrates how a user on a mobile device connects to an agent running on a desktop via the Cloudflare Worker.

**ExoChat Signaling and Relay Flow**
```mermaid
sequenceDiagram
    participant P as "Phone (User)"
    participant W as "Cloudflare Worker (fetch)"
    participant DO as "RendezvousSession (Durable Object)"
    participant A as "Agent (Desktop)"

    Note over P, A: "Session established via /chat?c=ID&role=user"
    P->>W: "WebSocket Upgrade (/chat/ws/ID?role=user)"
    W->>DO: "stub.fetch(request)"
    DO-->>P: "101 Switching Protocols"
    DO->>DO: "broadcastPresence()"
    DO-->>A: "{\"type\": \"presence\", \"roles\": [\"user\"]}"
    
    A->>DO: "Encrypted Frame (webSocketMessage)"
    DO->>DO: "Relay logic (webSocketMessage)"
    DO->>P: "Relay Encrypted Frame"
    P->>P: "Decrypt & Render UI"
```
**Sources:** [[website/src/worker.js:14-132]](), [[website/src/worker.js:148-176]]()

---

## Deployment Configuration

The deployment is managed via `website/wrangler.jsonc`.

### Key Bindings
*   **Durable Objects**: The `RENDEZVOUS` binding links to the `RendezvousSession` class [[website/wrangler.jsonc:10-17]]().
*   **Assets**: The `dist` directory is mapped to the `ASSETS` binding [[website/wrangler.jsonc:5-7]]().
*   **Migrations**: SQLite storage for Durable Objects is initialized via the `v1` migration using `new_sqlite_classes` [[website/wrangler.jsonc:18-23]]().

### Build and Ignore Rules
The `.assetsignore` file ensures that source code and configuration files are not uploaded as public assets, restricting the deployment to the compiled `dist` folder [[website/.assetsignore:1-5]]().

### Code-to-System Mapping

| System Name | Code Entity | File Path |
| :--- | :--- | :--- |
| **Session Relay** | `RendezvousSession` | [[website/src/worker.js:14-14]]() |
| **Documentation Config** | `defineConfig` | [[website/docs-src/.vitepress/config.mts:7-7]]() |
| **Chat Entry Point** | `ChatApp` | [[website/src/chat.jsx:43-43]]() |
| **Relay Logic** | `webSocketMessage` | [[website/src/worker.js:62-62]]() |
| **Asset Binding** | `ASSETS` | [[website/wrangler.jsonc:6-6]]() |

**ExoChat Component Architecture**
```mermaid
graph TD
    subgraph "Browser (Client)"
        UI["ChatApp (chat.jsx)"]
        WS_C["WebSocket Client"]
        SEC["deriveRelayKey (chat.jsx)"]
    end

    subgraph "Cloudflare Edge"
        WORKER["Worker fetch (worker.js)"]
        DO["RendezvousSession (Durable Object)"]
        SQL["SQLite (new_sqlite_classes)"]
    end

    UI --> SEC
    UI --> WS_C
    WS_C <--> WORKER
    WORKER <--> DO
    DO <--> SQL
```

**Sources:** [[website/wrangler.jsonc]](), [[website/src/worker.js]](), [[website/src/chat.jsx]]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/executor/src/basic_tests.rs](crates/executor/src/basic_tests.rs)
- [crates/executor/src/executor_types.rs](crates/executor/src/executor_types.rs)
- [crates/executor/src/harness_basic_tests.rs](crates/executor/src/harness_basic_tests.rs)
- [crates/executor/src/rlm_tests.rs](crates/executor/src/rlm_tests.rs)
- [crates/exoharness/src/sandbox.rs](crates/exoharness/src/sandbox.rs)
- [crates/exoharness/src/sandbox_provider/firecracker.rs](crates/exoharness/src/sandbox_provider/firecracker.rs)
- [crates/exoharness/src/sandbox_provider/firecracker_image.rs](crates/exoharness/src/sandbox_provider/firecracker_image.rs)
- [crates/exoharness/src/sandbox_provider/firecracker_tests.rs](crates/exoharness/src/sandbox_provider/firecracker_tests.rs)
- [crates/exoharness/src/types.rs](crates/exoharness/src/types.rs)
- [docs/RSI.md](docs/RSI.md)
- [support/firecracker/README.md](support/firecracker/README.md)
- [website/docs-src/concepts/index.md](website/docs-src/concepts/index.md)
- [website/docs-src/index.md](website/docs-src/index.md)
- [website/index.html](website/index.html)

</details>



This glossary defines the core technical terms, domain concepts, and jargon used throughout the `exo` codebase. It serves as a bridge between high-level architectural goals and the specific implementation details in Rust and TypeScript.

## Core System Concepts

### Canonical State
The "Source of Truth" for the entire system. It consists of an immutable, append-only **Event Log** and a collection of **Artifacts**. The canonical state is managed by the Rust substrate and is the only part of the system an agent cannot directly modify or erase, ensuring a reliable history for recursive improvement.
*   **Implementation**: `BasicExoHarness` handles the persistence of events and artifacts to disk.
*   **Sources**: [docs/RSI.md:39-46](), [crates/exoharness/src/types.rs:155-164]()

### Substrate (ExoHarness)
The trusted Rust layer that provides the foundational API for managing agents, conversations, secrets, and sandboxes. It is defined by the `ExoHarness` trait and its children (`AgentHandle`, `ConversationHandle`, `TurnHandle`).
*   **Implementation**: [crates/exoharness/src/types.rs:23-36]()
*   **Key Files**: `crates/exoharness/src/lib.rs`, `crates/exoharness/src/types.rs`

### Executor
The layer responsible for orchestrating the "thinking" loop. It coordinates between the **Model Client** (LLM), the **Tool Runtime**, and the **Substrate**. It handles prompt construction, tool call execution, and state updates.
*   **Key Trait**: `HarnessExecutor` [crates/executor/src/executor_types.rs:28-28]() (referenced via `BasicExecutor` [crates/executor/src/basic_tests.rs:46-58])
*   **Key Files**: `crates/executor/src/harness_executor.rs`, `crates/executor/src/executor_types.rs`

### Recursive Self-Improvement (RSI)
The design philosophy where the agent has full visibility into its own code and logs, allowing it to modify its own harness, tools, and prompts.
*   **Sources**: [README.md:19-33](), [docs/RSI.md:1-30]()

---

## Data Entities

| Term | Description | Code Pointer |
| :--- | :--- | :--- |
| **Agent** | A persistent identity with its own configuration, memory (artifacts), and set of conversations. | [crates/exoharness/src/types.rs:97-141]() |
| **Conversation** | A specific thread of interaction (often referred to as a `Thread` in code). Owns a sequence of Events and typically a Sandbox. | [crates/exoharness/src/types.rs:144-164]() |
| **Turn** | A single unit of interaction within a conversation (User Input -> Model Response -> Tool Execution -> Final Result). | [crates/exoharness/src/types.rs:149-153]() |
| **Event** | The fundamental unit of history. Every action (message, tool call, process start) is recorded as an `Event` with a `Uuid7` ID. | [crates/exoharness/src/types.rs:155-158]() |
| **Artifact** | A versioned file stored outside the event log (e.g., large tool outputs, code files, checkpoints). | [crates/exoharness/src/types.rs:138-140]() |
| **Binding** | A configuration mapping that links a logical name to a resource (e.g., an LLM model, an environment variable). | [crates/exoharness/src/types.rs:29-31]() |
| **Secret** | Sensitive data (API keys, OAuth tokens) stored encrypted at rest and never exposed directly to the LLM. | [crates/exoharness/src/types.rs:33-35]() |

**Sources**: [crates/exoharness/src/types.rs:23-164]()

---

## Technical Components & Jargon

### Sandbox
An isolated environment where the agent executes code and tools.
*   **SandboxSpec**: Defines the image, mounts, and network policy. [crates/exoharness/src/sandbox.rs:80-88]()
*   **SandboxHandle**: Trait for managing sandbox lifecycles. [crates/exoharness/src/types.rs:45-94]()
*   **Snapshot**: A captured state of a sandbox filesystem that can be restored later. [crates/exoharness/src/sandbox.rs:122-125]()
*   **SnapshotFormat**: Identifiers for payload types (e.g., `DockerImageTar`, `FirecrackerHostRef`). [crates/exoharness/src/sandbox.rs:132-151]()

### Firecracker Provider
A specialized sandbox backend that uses Linux Firecracker microVMs for high-security isolation.
*   **Jailer**: A Firecracker wrapper that applies `chroot`, `cgroups`, and `namespaces`. [crates/exoharness/src/sandbox_provider/firecracker.rs:83-83]()
*   **Vsock**: The virtual socket protocol used for host/guest communication. [crates/exoharness/src/sandbox_provider/firecracker.rs:71-74]()

### Model Client
The abstraction for communicating with LLMs (OpenAI, Anthropic, etc.).
*   **ModelRequest**: Contains messages and `ToolDefinition`s. [crates/executor/src/executor_types.rs:189-196]()
*   **ModelResponse**: Contains the generated `Message`s and `PendingToolCall`s. [crates/executor/src/executor_types.rs:199-212]()

### Adapter
A long-running process that connects Exo to external platforms (Discord, Slack, IRC). Unlike tools, adapters are "always on" and push events into conversations.
*   **Sources**: [README.md:116-117](), [README.md:153-154]()

---

## System Diagrams

### Entity Relationship: Substrate to Code Entities
This diagram maps the logical hierarchy of the Exo system to the specific Rust traits and types that implement them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["The Entire System"]
        B["An AI Agent"]
        C["A Chat Thread"]
        D["A Single Exchange"]
    end

    subgraph "Code Entity Space (Rust)"
        A1["ExoHarness (Trait)"]
        B1["AgentHandle (Trait)"]
        C1["ThreadHandle (Trait)"]
        D1["TurnHandle (Trait)"]
        
        A1 -- "new_agent()" --> B1
        B1 -- "new_thread()" --> C1
        C1 -- "begin_turn()" --> D1
    end

    A -.-> A1
    B -.-> B1
    C -.-> C1
    D -.-> D1
    
    subgraph "Persistence Entities"
        E1["Event (Struct)"]
        E2["Artifact (Struct)"]
        C1 -- "add_events()" --> E1
        C1 -- "write_artifact()" --> E2
    end
```
**Sources**: [crates/exoharness/src/types.rs:23-164]()

### Execution Flow: Request to Sandbox
This diagram shows how a tool execution request flows from the Model through the Executor and into the Sandbox provider.

```mermaid
graph LR
    subgraph "Executor Layer"
        EX["HarnessExecutor::execute_turn"]
        MC["ModelClient::complete"]
        TR["ToolRuntime::execute"]
    end

    subgraph "Substrate (Rust)"
        SH["SandboxHandle"]
        MSB["ManagedSandboxBackend"]
    end

    subgraph "Sandbox Provider (e.g. Firecracker)"
        FC["FirecrackerSandboxBackend"]
        VM["MicroVM Process"]
    end

    EX --> MC
    MC -- "PendingToolCall" --> EX
    EX --> TR
    TR -- "run_in_sandbox" --> SH
    SH --> MSB
    MSB -.-> FC
    FC -- "vsock/stdio" --> VM
```
**Sources**: [crates/executor/src/executor_types.rs:154-186](), [crates/exoharness/src/types.rs:45-94](), [crates/exoharness/src/sandbox_provider/firecracker.rs:1-49]()

### Sandbox Lifecycle and State
How sandboxes are requested and materialised from snapshots.

```mermaid
graph TD
    subgraph "State Definitions"
        SS["SandboxSpec"]
        SK["SandboxKey"]
        SR["SandboxRequest"]
    end

    subgraph "Snapshot Mechanism"
        SP["SnapshotPayload"]
        SF["SnapshotFormat"]
    end

    subgraph "Backend Implementation"
        MSB["ManagedSandboxBackend"]
        ACQ["acquire_from_snapshot"]
    end

    SR --> SS
    SR --> SK
    SP --> SF
    SR -- "provider_state" --> MSB
    SP -- "bytes" --> ACQ
    ACQ -- "restores" --> MSB
```
**Sources**: [crates/exoharness/src/sandbox.rs:28-151]()