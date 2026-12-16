<!-- source: DeepWiki mcp.deepwiki.com · repo exoharness/exo · page 13 Glossary · fetched 2026-11-13 -->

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