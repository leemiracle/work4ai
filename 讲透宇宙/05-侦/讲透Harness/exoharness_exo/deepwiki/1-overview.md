<!-- source: DeepWiki mcp.deepwiki.com · repo exoharness/exo · page 1 Overview · fetched 2026-11-13 -->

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

