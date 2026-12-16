<!-- source: DeepWiki mcp.deepwiki.com · repo openinterpreter/openinterpreter · page 2 CLI and User Interfaces · fetched 2026-11-19 -->

# CLI and User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelignore](.bazelignore)
- [codex-cli/scripts/init_firewall.sh](codex-cli/scripts/init_firewall.sh)
- [codex-cli/scripts/run_in_container.sh](codex-cli/scripts/run_in_container.sh)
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
- [codex-rs/cli/tests/features.rs](codex-rs/cli/tests/features.rs)
- [codex-rs/core/Cargo.toml](codex-rs/core/Cargo.toml)
- [codex-rs/core/src/lib.rs](codex-rs/core/src/lib.rs)
- [codex-rs/core/src/state/service.rs](codex-rs/core/src/state/service.rs)
- [codex-rs/exec/Cargo.toml](codex-rs/exec/Cargo.toml)
- [codex-rs/exec/src/cli.rs](codex-rs/exec/src/cli.rs)
- [codex-rs/exec/src/cli_tests.rs](codex-rs/exec/src/cli_tests.rs)
- [codex-rs/exec/src/event_processor.rs](codex-rs/exec/src/event_processor.rs)
- [codex-rs/exec/src/lib.rs](codex-rs/exec/src/lib.rs)
- [codex-rs/exec/src/main.rs](codex-rs/exec/src/main.rs)
- [codex-rs/exec/tests/suite/auth_env.rs](codex-rs/exec/tests/suite/auth_env.rs)
- [codex-rs/exec/tests/suite/resume.rs](codex-rs/exec/tests/suite/resume.rs)
- [codex-rs/mcp-server/Cargo.toml](codex-rs/mcp-server/Cargo.toml)
- [codex-rs/mcp-server/src/main.rs](codex-rs/mcp-server/src/main.rs)
- [codex-rs/tui/Cargo.toml](codex-rs/tui/Cargo.toml)
- [codex-rs/tui/src/cli.rs](codex-rs/tui/src/cli.rs)
- [codex-rs/tui/src/lib.rs](codex-rs/tui/src/lib.rs)
- [codex-rs/tui/src/main.rs](codex-rs/tui/src/main.rs)
- [codex-rs/utils/cargo-bin/Cargo.toml](codex-rs/utils/cargo-bin/Cargo.toml)
- [codex-rs/utils/cargo-bin/src/lib.rs](codex-rs/utils/cargo-bin/src/lib.rs)

</details>





This page provides an overview of the user-facing entry points for Open Interpreter. The codebase provides three primary modes of interaction: a comprehensive **Multitool CLI**, an interactive **Terminal User Interface (TUI)**, and a non-interactive **Exec Mode** for automation and structured output.

## Interface Architecture Overview

The user interfaces are built on top of the `codex-core` library and communicate with the agent logic either via direct in-process calls or through the `app-server` protocol.

The following diagram maps the relationship between user-facing commands and the internal code entities that handle them:

**Interface Entry Point Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Create a react app'"]
    end

    subgraph "CLI Entry Point (codex-rs/cli)"
        CLI["MultitoolCli (main.rs)"]
        Sub["Subcommand Enum"]
    end

    subgraph "User Interface Space"
        TUI["Interactive TUI (codex-tui)"]
        Exec["Exec Mode (codex-exec)"]
    end

    subgraph "Core Entity Space"
        TM["ThreadManager (codex-core)"]
        AS["AppServerClient (app-server-client)"]
    end

    UserPrompt --> CLI
    CLI --> Sub
    Sub -- "None / Default" --> TUI
    Sub -- "exec / review" --> Exec
    
    TUI --> AS
    Exec --> AS
    AS --> TM
```
Sources: [codex-rs/cli/src/main.rs:74-101](), [codex-rs/core/src/lib.rs:129-130](), [codex-rs/exec/src/lib.rs:19-21]()

---

## Multitool CLI (`codex` / `interpreter`) {#2.1}

The `MultitoolCli` is the primary binary entry point defined in [codex-rs/cli/src/main.rs](). It uses `clap` for argument parsing and dispatches to various specialized subcommands or defaults to the interactive TUI.

*   **Subcommand Dispatch**: The `Subcommand` enum handles routing to specialized modules like `McpCli`, `PluginCli`, and `ExecCli` [codex-rs/cli/src/main.rs:126-218]().
*   **Configuration Overrides**: Global flags like `--model` or `--dangerously-bypass-approvals-and-sandbox` are captured via `CliConfigOverrides` and injected into the core configuration [codex-rs/cli/src/main.rs:111]().
*   **Feature Management**: The `Features` subcommand allows users to inspect and toggle experimental flags defined in the `codex-features` crate [codex-rs/cli/src/main.rs:216]().

For details, see [Multitool CLI (`codex` / `interpreter`)](#2.1).

Sources: [codex-rs/cli/src/main.rs:74-218](), [codex-rs/cli/Cargo.toml:19-51]()

---

## Interactive TUI {#2.2}

The TUI provides a rich, conversational environment for human-AI collaboration. It is implemented in the `codex-tui` crate and utilizes `ratatui` for terminal rendering.

*   **Conversation Surface**: Manages the rendering of `HistoryCell` items, markdown streaming, and syntax highlighting [codex-rs/tui/src/lib.rs:127]().
*   **Input Management**: The `ChatComposer` and `TextArea` handle multi-line user input, slash commands, and file mentions. These are part of the `bottom_pane` and `chatwidget` modules [codex-rs/tui/src/lib.rs:98](), [codex-rs/tui/src/lib.rs:100]().
*   **State Management**: The TUI can run an embedded `app-server` in-process or connect to a remote daemon to manage agent state [codex-rs/tui/src/lib.rs:25-31]().

For details, see [Interactive TUI](#2.2).

Sources: [codex-rs/tui/src/lib.rs:1-18](), [codex-rs/tui/Cargo.toml:1-172](), [codex-rs/tui/src/lib.rs:98](), [codex-rs/tui/src/lib.rs:100]()

---

## Non-Interactive Exec Mode {#2.3}

Exec mode (`interpreter exec`) is designed for non-interactive use-cases, such as CI/CD pipelines, scripts, or one-off tasks where a terminal UI is not required.

*   **Event Processing**: Unlike the TUI, `codex-exec` uses `EventProcessor` implementations to handle agent output. This includes `EventProcessorWithHumanOutput` for readable terminal logs and `EventProcessorWithJsonOutput` for structured JSONL streams [codex-rs/exec/src/lib.rs:107-110]().
*   **Structured Output**: Supports the `--output-schema` flag to enforce specific JSON response formats from the model [codex-rs/exec/src/cli.rs:52-54]().
*   **Session Resumption**: Allows continuing previous conversations non-interactively via the `resume` subcommand [codex-rs/exec/src/cli.rs:167-169]().

**Exec Mode Data Flow**
```mermaid
graph LR
    subgraph "CLI Layer"
        CLI_Exec["ExecCli (cli.rs)"]
    end

    subgraph "Orchestration"
        Main["run_main (lib.rs)"]
    end

    subgraph "Output Handlers"
        Human["EventProcessorWithHumanOutput"]
        JSONL["EventProcessorWithJsonOutput"]
    end

    CLI_Exec --> Main
    Main --> Human
    Main --> JSONL
    JSONL --> STDOUT[("STDOUT (JSONL)")]
    Human --> STDERR[("STDERR (Logs)")]
```
Sources: [codex-rs/exec/src/lib.rs:107-110](), [codex-rs/exec/src/cli.rs:14-105]()

For details, see [Non-Interactive Exec Mode](#2.3).

Sources: [codex-rs/exec/src/lib.rs:1-162](), [codex-rs/exec/src/cli.rs:9-105]()

---

