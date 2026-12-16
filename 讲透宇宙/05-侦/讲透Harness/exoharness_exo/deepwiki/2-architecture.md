<!-- source: DeepWiki mcp.deepwiki.com · repo exoharness/exo · page 2 Architecture · fetched 2026-11-13 -->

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

