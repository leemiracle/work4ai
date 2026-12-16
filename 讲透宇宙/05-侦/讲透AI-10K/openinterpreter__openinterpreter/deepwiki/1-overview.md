<!-- source: DeepWiki mcp.deepwiki.com · repo openinterpreter/openinterpreter · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [codex-rs/BUILD.bazel](codex-rs/BUILD.bazel)
- [codex-rs/Cargo.lock](codex-rs/Cargo.lock)
- [codex-rs/Cargo.toml](codex-rs/Cargo.toml)
- [codex-rs/README.md](codex-rs/README.md)
- [codex-rs/app-server/Cargo.toml](codex-rs/app-server/Cargo.toml)
- [codex-rs/app-server/src/main.rs](codex-rs/app-server/src/main.rs)
- [codex-rs/app-server/src/transport.rs](codex-rs/app-server/src/transport.rs)
- [codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs](codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs)
- [codex-rs/cli/Cargo.toml](codex-rs/cli/Cargo.toml)
- [codex-rs/cli/src/debug_sandbox.rs](codex-rs/cli/src/debug_sandbox.rs)
- [codex-rs/cli/src/lib.rs](codex-rs/cli/src/lib.rs)
- [codex-rs/cli/src/main.rs](codex-rs/cli/src/main.rs)
- [codex-rs/core/Cargo.toml](codex-rs/core/Cargo.toml)
- [codex-rs/core/src/lib.rs](codex-rs/core/src/lib.rs)
- [codex-rs/core/src/state/service.rs](codex-rs/core/src/state/service.rs)
- [codex-rs/exec/Cargo.toml](codex-rs/exec/Cargo.toml)
- [codex-rs/exec/src/event_processor.rs](codex-rs/exec/src/event_processor.rs)
- [codex-rs/exec/src/main.rs](codex-rs/exec/src/main.rs)
- [codex-rs/mcp-server/Cargo.toml](codex-rs/mcp-server/Cargo.toml)
- [codex-rs/mcp-server/src/main.rs](codex-rs/mcp-server/src/main.rs)
- [codex-rs/tui/Cargo.toml](codex-rs/tui/Cargo.toml)
- [codex-rs/tui/src/lib.rs](codex-rs/tui/src/lib.rs)
- [codex-rs/tui/src/main.rs](codex-rs/tui/src/main.rs)
- [codex-rs/tui/src/snapshots/codex_tui__markdown_render__markdown_render_tests__mixed_url_markdown_wraps_prose_without_splitting_words_snapshot.snap](codex-rs/tui/src/snapshots/codex_tui__markdown_render__markdown_render_tests__mixed_url_markdown_wraps_prose_without_splitting_words_snapshot.snap)
- [docs.json](docs.json)
- [docs/authentication.md](docs/authentication.md)
- [docs/cli-reference.md](docs/cli-reference.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/deepseek.md](docs/deepseek.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/harness.md](docs/harness.md)
- [docs/install.md](docs/install.md)
- [docs/kimi-k3.md](docs/kimi-k3.md)
- [docs/license.md](docs/license.md)
- [docs/models.md](docs/models.md)
- [docs/open-source-fund.md](docs/open-source-fund.md)
- [docs/providers.md](docs/providers.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/sandbox.md](docs/sandbox.md)
- [docs/windows.md](docs/windows.md)
- [docs/zai-glm.md](docs/zai-glm.md)
- [justfile](justfile)
- [tools/argument-comment-lint/README.md](tools/argument-comment-lint/README.md)
- [tools/argument-comment-lint/lint_aspect.bzl](tools/argument-comment-lint/lint_aspect.bzl)
- [tools/argument-comment-lint/run-prebuilt-linter.py](tools/argument-comment-lint/run-prebuilt-linter.py)
- [tools/argument-comment-lint/run.py](tools/argument-comment-lint/run.py)
- [tools/argument-comment-lint/src/bin/argument-comment-lint.rs](tools/argument-comment-lint/src/bin/argument-comment-lint.rs)
- [tools/argument-comment-lint/test_wrapper_common.py](tools/argument-comment-lint/test_wrapper_common.py)
- [tools/argument-comment-lint/wrapper_common.py](tools/argument-comment-lint/wrapper_common.py)

</details>



Open Interpreter is a high-level coding agent designed to run complex technical tasks by executing code locally on your machine. Originally a fork of **OpenAI Codex**, this implementation focuses on emulating advanced agent harnesses to achieve high performance even with low-cost models. It provides a robust, local-first environment for AI-driven automation, software engineering, and system administration.

## System Architecture

Open Interpreter is built primarily in **Rust** for performance, safety, and cross-platform sandboxing capabilities. The architecture is split between a powerful core library and multiple user-facing interfaces.

### From Natural Language to Code Execution
The following diagram illustrates how a user's natural language request flows through the system's major code entities to result in a tool execution (like a shell command).

```mermaid
graph TD
    User["User Input"] --> CLI["MultitoolCli (cli/src/main.rs)"]
    CLI --> TUI["TuiCli (tui/src/lib.rs)"]
    TUI --> TM["ThreadManager (core/src/lib.rs)"]
    TM --> CT["CodexThread (core/src/lib.rs)"]
    CT --> MC["ModelClient (core/src/lib.rs)"]
    MC --> LLM["LLM Provider (OpenAI/Anthropic/etc.)"]
    LLM --> TR["ToolRegistry (core/src/lib.rs)"]
    TR --> SE["Shell Tool (core/src/lib.rs)"]
    SE --> Sandbox["Sandboxing (core/src/lib.rs)"]
```
Sources: [codex-rs/cli/src/main.rs:109-124](), [codex-rs/core/src/lib.rs:123-125](), [codex-rs/core/src/lib.rs:28-30](), [codex-rs/core/src/lib.rs:190-191](), [codex-rs/core/src/lib.rs:154-154](), [codex-rs/core/src/lib.rs:146-146](), [codex-rs/core/src/lib.rs:93-93]()

### Major Subsystems
The system is composed of several interlocking layers:

| Layer | Component | Description |
| :--- | :--- | :--- |
| **Interface** | `MultitoolCli` | The primary entry point supporting interactive TUI, `exec`, `mcp`, and `acp` modes. [codex-rs/cli/src/main.rs:109-124]() |
| **Orchestration** | `ThreadManager` | Manages the lifecycle of conversation threads, including persistence and forking. [codex-rs/core/src/lib.rs:123-125]() |
| **Agent Logic** | `CodexThread` | Handles the loop of sending prompts, receiving tool calls, and managing context. [codex-rs/core/src/lib.rs:28-30]() |
| **Execution** | `ToolRegistry` | Dispatches actions to built-in tools (Shell, MCP, Skills). [codex-rs/core/src/lib.rs:154-154]() |
| **Security** | `Sandboxing` | Enforces permissions and restricts code execution via OS-native features. [codex-rs/core/src/lib.rs:93-93]() |

Sources: [codex-rs/cli/src/main.rs:127-217](), [codex-rs/core/src/lib.rs:123-125](), [codex-rs/core/src/lib.rs:28-30](), [codex-rs/core/src/lib.rs:93-93]()

## Monorepo Layout

The project is organized as a monorepo containing the Rust core, multiple SDKs, and various utility packages.

- **`codex-rs/`**: The primary Rust workspace defined in the root `Cargo.toml`. [codex-rs/Cargo.toml:1-132]()
  - **`core/`**: Business logic, thread management, and LLM client. [codex-rs/core/Cargo.toml:4-4]()
  - **`cli/`**: The `codex` / `interpreter` multitool binary. [codex-rs/cli/Cargo.toml:2-2]()
  - **`tui/`**: The terminal user interface built with `ratatui`. [codex-rs/tui/Cargo.toml:2-2]()
  - **`exec/`**: Headless execution logic for automation. [codex-rs/Cargo.toml:48-48]()
  - **`app-server/`**: A JSON-RPC daemon that allows external apps to control the agent. [codex-rs/Cargo.toml:12-12]()
- **`sdk/`**: Contains the official TypeScript and Python SDKs for building applications on top of Open Interpreter.

For a deep dive into the build systems (Cargo, Bazel, pnpm) and Nix integration, see **[Repository Layout and Build System](#1.2)**.

## Core Concepts

### Harness Emulation
Open Interpreter uses different "harnesses" to adapt its behavior to specific models (e.g., `native`, `claude-code`, `kimi-code`). These harnesses define the system prompts and interaction patterns that best leverage a model's capabilities. [README.md:45-66]()

### Local-First State
All session data, logs, and configuration are stored locally under `~/.openinterpreter`. The system uses a SQLite backend via `codex-state` for persistence and rollout files for session resumes. [README.md:93-93](), [codex-rs/cli/src/main.rs:31-32]()

### Security & Sandboxing
Code execution is governed by an execution policy and enforced through platform-specific sandboxes, such as `Bubblewrap` and `Landlock` on Linux, or `Seatbelt` on macOS. [README.md:88-88](), [codex-rs/core/src/lib.rs:58-59]()

### Entity Mapping: Interface to Core
This diagram maps the high-level CLI commands to the internal Rust modules that handle them.

```mermaid
graph LR
    subgraph "CLI Entry (cli/src/main.rs)"
        Exec["Subcommand::Exec"]
        Mcp["Subcommand::Mcp"]
        AppSrv["Subcommand::AppServer"]
        Tui["Default Interactive"]
    end

    subgraph "Core Logic (codex-rs/)"
        Exec --> EX["codex-exec"]
        Mcp --> MCP["codex-mcp"]
        AppSrv --> AS["codex-app-server"]
        Tui --> TUI["codex-tui"]
    end
```
Sources: [codex-rs/cli/src/main.rs:127-217](), [codex-rs/Cargo.toml:1-132]()

## Child Pages

- **[Getting Started](#1.1)**: Installation via shell scripts, choosing providers, and your first interactive session.
- **[Repository Layout and Build System](#1.2)**: Detailed explanation of the monorepo structure, Bazel/Cargo workspaces, and Nix flakes.

Sources: [README.md:29-43](), [codex-rs/Cargo.toml:1-132](), [justfile:1-198]()

---

