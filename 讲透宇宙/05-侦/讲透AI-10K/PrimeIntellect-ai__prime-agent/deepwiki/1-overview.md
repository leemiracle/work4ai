<!-- source: DeepWiki mcp.deepwiki.com · repo PrimeIntellect-ai/prime-agent · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-prepare.yml](.github/workflows/release-prepare.yml)
- [.github/workflows/windows-runtime-triage.yml](.github/workflows/windows-runtime-triage.yml)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/pa-cli/tests/installer_platform_map.rs](crates/pa-cli/tests/installer_platform_map.rs)
- [crates/pa-cli/tests/release_workflow.rs](crates/pa-cli/tests/release_workflow.rs)
- [crates/pa-core/Cargo.toml](crates/pa-core/Cargo.toml)
- [crates/pa-daemon/Cargo.toml](crates/pa-daemon/Cargo.toml)
- [crates/pa-tui/Cargo.toml](crates/pa-tui/Cargo.toml)
- [install.ps1](install.ps1)
- [scripts/release/fold_changelog.py](scripts/release/fold_changelog.py)
- [scripts/release/test_windows_channel_fallback.ps1](scripts/release/test_windows_channel_fallback.ps1)
- [scripts/release/test_windows_install.ps1](scripts/release/test_windows_install.ps1)

</details>



Prime Agent is an open-source coding and research agent designed for general-purpose, long-running, and complex tasks [README.md:36-40](). It operates as a self-improving system that combines a persistent Python control environment with durable state management, allowing it to handle workloads that span multiple turns or terminal sessions [README.md:59-68]().

## Purpose and Scope

This parent wiki page provides a high-level introduction to Prime Agent, outlining its core architectural abstractions, the Rust workspace layout (`pa-cli`, `pa-core`, `pa-daemon`, `pa-tui`, `pa-ai`, `pa-agent`, `pa-types`, `pa-models`, `pa-telemetry`), the Python `prime-agent-runtime`, and built-in skills [README.md:36-68](), [Cargo.toml:1-14](). 

For detailed guides and deep dives, refer to the child pages:
- **[Getting Started](#1.1)** — Installation via `install.sh`/`install-rust.sh` and `install.ps1`, Homebrew packaging, first run, CLI usage modes (interactive, print, RPC, ACP), onboarding and login [README.md:43-115](), [install.ps1:1-45]().
- **[Workspace and Crate Structure](#1.2)** — The Cargo workspace: role and dependencies of each crate, shared `pa-types` protocol definitions, vendored `crossterm`, build conventions from `AGENTS.md` [AGENTS.md:29-58](), [Cargo.toml:1-40]().
- **[Contributing and Development Workflow](#1.3)** — `CONTRIBUTING.md`, vouch/trust gating, `.changes` changelog fragments, `Makefile` targets, local dev commands and code style rules [AGENTS.md:1-116]().

Sources: [README.md:36-115](), [Cargo.toml:1-14](), [AGENTS.md:1-58](), [install.ps1:1-45]()

---

## Core Abstractions

Prime Agent is built around two primary conceptual pillars:

### Recursive Language Model (RLM)
The **RLM** model treats the Large Language Model (LLM) context as a variable space ("prompt-as-a-variable") and recursive subagents as programmatic function calls [README.md:38](). 
*   **Subagents:** Agents can spawn child agents using `rlm.spawn(...)` for parallel or background work [README.md:62]().
*   **Persistent REPL:** The agent operates within a persistent Python REPL where file operations, shell commands, and tool use are handled through code [README.md:61]().

### Continual Harness
The **Continual Harness** serves as a durable storage layer for supplemental prompts, memories, skill descriptions, and reusable subagent specifications [README.md:39]().
*   **Refinement:** The `/refine` command allows the agent to review its trajectory and apply evidence-backed updates to its harness state without modifying the immutable base system prompt [README.md:63]().
*   **Persistence:** Harness state outlives individual chat windows, allowing reusable operating patterns to be maintained across sessions [README.md:59]().

Sources: [README.md:38-63]()

---

## Code Entity Mapping

The following diagrams bridge the gap between high-level concepts and the actual code entities within the repository.

### System Topology: Natural Language to Code Entities
This diagram maps the logical layers of the agent to the specific crates and modules that implement them.

```mermaid
graph TD
    subgraph "UserInterfaceSpace"
        UI["TerminalUI/CLI"]:::UserInterface --- pa_tui["pa-tui crate"]:::CodeEntity
        UI --- pa_cli["pa-cli crate"]:::CodeEntity
    end

    subgraph "OrchestrationSpace"
        AgentSession["AgentSession"]:::Concept --- pa_core["pa-core crate"]:::CodeEntity
        Daemon["BackgroundService"]:::Concept --- pa_daemon["pa-daemon crate"]:::CodeEntity
    end

    subgraph "ExecutionSpace"
        RLM_Subagent["RLMSubagent"]:::Concept --- prime_agent_runtime["prime-agent-runtime"]:::CodeEntity
        LLM_Provider["LLMProvider"]:::Concept --- pa_ai["pa-ai crate"]:::CodeEntity
    end

    pa_cli --> pa_daemon
    pa_tui --> pa_daemon
    pa_daemon --> pa_core
    pa_core --> prime_agent_runtime
    pa_core --> pa_ai

    classDef Concept stroke-dasharray: 5 5;
    classDef CodeEntity font-family:monospace;
```
Sources: [README.md:36-40](), [Cargo.toml:1-14]()

### Rust Workspace Crate Relationships
This diagram illustrates the internal dependency structure of the Rust workspace crates and the Python runtime components.

```mermaid
graph LR
    subgraph "RustWorkspace"
        pa_cli["pa-cli"]:::CodeEntity
        pa_tui["pa-tui"]:::CodeEntity
        pa_daemon["pa-daemon"]:::CodeEntity
        pa_core["pa-core"]:::CodeEntity
        pa_ai["pa-ai"]:::CodeEntity
        pa_agent["pa-agent"]:::CodeEntity
        pa_types["pa-types"]:::CodeEntity
        pa_models["pa-models"]:::CodeEntity
        pa_telemetry["pa-telemetry"]:::CodeEntity
    end

    subgraph "ExternalRuntime"
        prime_agent_runtime["prime-agent-runtime"]:::CodeEntity
    end

    pa_cli --> pa_daemon
    pa_cli --> pa_types
    pa_tui --> pa_daemon
    pa_tui --> pa_types
    pa_daemon --> pa_core
    pa_daemon --> pa_types
    pa_core --> pa_ai
    pa_core --> pa_agent
    pa_core --> pa_types
    pa_core --> pa_models
    pa_core --> pa_telemetry
    pa_ai --> pa_types
    pa_ai --> pa_models
    pa_agent --> pa_types
    pa_models --> pa_types
    pa_telemetry --> pa_types

    pa_core -.-> prime_agent_runtime

    classDef CodeEntity font-family:monospace;
```
Sources: [AGENTS.md:28-31](), [Cargo.toml:1-14]()

---

## Rust Workspace and Crate Structure

The Prime Agent codebase is organized as a Rust workspace with crates prefixed by `pa-` [AGENTS.md:28](), plus the Python `prime-agent-runtime` package and built-in skills library [README.md:61-64]().

| Crate / Module | Role |
| :--- | :--- |
| `pa-cli` | Command-line interface handling argument parsing, client-daemon connection, and execution modes (interactive, print, RPC, ACP) [Cargo.toml:12](). |
| `pa-core` | Core session engine logic: system prompt assembly, model resolution, prompt execution, and RLM recursion host seam [crates/pa-core/Cargo.toml:1-7](). |
| `pa-daemon` | Supervisor daemon process managing worker processes, session lifecycles, routing, registries, and leases [crates/pa-daemon/Cargo.toml:1-7](). |
| `pa-tui` | Terminal user interface crate for interactive sessions, agents dashboard, markdown geometry, and input handling [Cargo.toml:11](). |
| `pa-ai` | Unified LLM abstraction layer supporting SSE streaming, provider retries, and usage/cost accounting [Cargo.toml:6](). |
| `pa-agent` | Agent-specific logic and shared behavioral definitions [Cargo.toml:8](). |
| `pa-types` | Shared data structures, protocol definitions, and common types across the workspace [Cargo.toml:5](). |
| `pa-models` | Bundled model catalog (`models_generated.rs`), model resolution, and context window scoping [Cargo.toml:7](). |
| `pa-telemetry` | Background telemetry collection, agent trace upload, and daily statistics reporting [Cargo.toml:4](). |
| `prime-agent-runtime` | Python control environment package installed into the IPython kernel providing the `rlm` and `agent_message` modules. |
| `skills/` | Directory of executable Python packages and skill descriptions used by the Continual Harness [README.md:39-64](). |

For details on each crate's dependencies, architectural non-goals, and build conventions, see [Workspace and Crate Structure](#1.2) and [Contributing and Development Workflow](#1.3).

Sources: [AGENTS.md:28-58](), [Cargo.toml:1-40](), [crates/pa-core/Cargo.toml:1-7](), [crates/pa-daemon/Cargo.toml:1-7]()

---

