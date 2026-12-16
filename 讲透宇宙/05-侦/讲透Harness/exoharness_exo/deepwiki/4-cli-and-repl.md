<!-- source: DeepWiki mcp.deepwiki.com · repo exoharness/exo · page 4 CLI and REPL · fetched 2026-11-13 -->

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

