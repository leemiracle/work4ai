<!-- source: DeepWiki mcp.deepwiki.com · repo aaif-goose/goose · page 7 CLI (`goose-cli`) · fetched 2026-11-13 -->

# CLI (`goose-cli`)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/goose-cli/src/commands/mod.rs](crates/goose-cli/src/commands/mod.rs)
- [crates/goose-cli/src/commands/session.rs](crates/goose-cli/src/commands/session.rs)
- [crates/goose-cli/src/lib.rs](crates/goose-cli/src/lib.rs)
- [crates/goose-cli/src/logging.rs](crates/goose-cli/src/logging.rs)
- [crates/goose-cli/src/main.rs](crates/goose-cli/src/main.rs)
- [crates/goose/src/logging.rs](crates/goose/src/logging.rs)
- [crates/goose/src/session/chat_history_search.rs](crates/goose/src/session/chat_history_search.rs)
- [crates/goose/src/session/diagnostics.rs](crates/goose/src/session/diagnostics.rs)
- [crates/goose/src/session/mod.rs](crates/goose/src/session/mod.rs)
- [crates/goose/src/session/session_manager.rs](crates/goose/src/session/session_manager.rs)

</details>



The `goose-cli` binary provides a comprehensive terminal-based interface for interacting with the Goose AI agent. It supports both an **interactive REPL** (Read-Eval-Print Loop) session for conversational AI workflows and a **non-interactive mode** for running single-shot commands, recipes, or automation tasks directly from the terminal.

Leveraging the `clap` crate, the CLI features a modular command structure with rich argument parsing [crates/goose-cli/src/cli.rs:1-187](). For logging initialization and execution flow, it coordinates via main entry points [crates/goose-cli/src/main.rs:1-35]() and structured logging configuration [crates/goose-cli/src/logging.rs:1-29]().

---

## Command Structure

The `goose` CLI is designed around a root command and multiple subcommands that organize different functionalities. These include session management, configuration, MCP/ACP server control, recipe processing, scheduling, plugin management, and more. Each command typically has its own handler function invoked from the CLI parser.

### Core Execution Commands

- **`goose session`**: The primary command to launch an interactive REPL session for live conversational interaction with Goose. This REPL handles input, output, command history, slash commands, and output rendering.
- **`goose run`**: Runs a single instruction, prompt, or recipe non-interactively and outputs the result. Input can come from a command-line string, a file, or standard input.
- **`goose configure`**: Manages global CLI configuration such as providers, models, and telemetry consent settings.

### Management and Utility Commands

- **`goose mcp` and `goose acp`**: Commands to run or connect to Model Context Protocol (MCP) and Agent Client Protocol (ACP) servers respectively, enabling extension hosting and remote control functionality.
- **`goose recipe`**: Commands to list, validate, open, and execute Goose Recipes—YAML-defined automation workflows.
- **`goose schedule`**: Manage scheduled task automation leveraging a cron-style scheduling system [crates/goose-cli/src/commands/schedule.rs]().
- **`goose session` subcommands**: List, remove, and rename saved chat sessions [crates/goose-cli/src/commands/session.rs:99-168]().
- **`goose plugin`**: Manage and update plugins.
- Additional commands cover skills listing, roaming, project management, gateway control, and update operations [crates/goose-cli/src/commands/mod.rs:1-22]().

For full CLI commands, arguments, flags, and examples, see the dedicated [CLI Commands Reference](#7.2) page.

---

## Architecture: From CLI Command to Agent Interaction

The CLI binary serves as the user-facing frontend that orchestrates the Goose agent runtime. The main flow for command execution—especially interactive session creation—happens as follows:

1. **CLI Parsing**  
   The `Cli` struct models the root command and subcommands via `clap` [crates/goose-cli/src/cli.rs:69-74]().
   
2. **Session Construction**  
   When starting a session (`goose session`), the `build_session` function initializes all components including the session context, model provider, and active extensions [crates/goose-cli/src/session/builder.rs:22-119]().

3. **Agent Instantiation**  
   `Agent` from the core `goose` crate is created with configuration and extension context [crates/goose/src/agents/agent.rs:185-200]().

4. **Session REPL Launch**  
   The `CliSession` wraps the agent with terminal I/O, input handling, and output rendering into an interactive prompt loop [crates/goose-cli/src/session/mod.rs:200-213]().

### CLI Component and Code Mapping Diagram

```mermaid
graph TD
    UserTerminal["User Terminal"]
    CliParser["cli() in crates/goose-cli/src/cli.rs"]
    SessionBuilder["build_session() in crates/goose-cli/src/session/builder.rs"]
    ExtensionManager["ExtensionManager in crates/goose/src/agents/extension_manager.rs"]
    AgentCore["Agent in crates/goose/src/agents/agent.rs"]
    CliSessionREPL["CliSession in crates/goose-cli/src/session/mod.rs"]

    UserTerminal -->|Invoke command| CliParser
    CliParser -->|Load config & extensions| SessionBuilder
    SessionBuilder -->|Manage extensions| ExtensionManager
    SessionBuilder -->|Create agent| AgentCore
    AgentCore -->|Send events and listen| CliSessionREPL
    CliSessionREPL -->|Render output| UserTerminal
```

Sources: [crates/goose-cli/src/cli.rs:1-187](), [crates/goose-cli/src/session/builder.rs:22-119](), [crates/goose/src/agents/agent.rs:185-200](), [crates/goose-cli/src/session/mod.rs:200-213]()

---

## Interactive Session & REPL

The interactive `goose session` command launches a REPL with advanced input and output features:

- **Input Handling**: Supports command history, line editing, multiline input, and tab completion through a custom completer implementation.
- **Slash Commands**: Special commands starting with `/` like `/plan`, `/mode`, or `/extension` allow quick meta-actions or configuration changes during a session.
- **Output Rendering**: Responses are streamed and rendered using a markdown formatter with syntax highlighting via `bat` integration, supporting rich terminal display.
- **Thinking Indicators**: While waiting for LLM responses, a spinner provides user feedback of ongoing processing.
- **Editor Integration**: Optionally invoke external editors from the REPL for complex input editing.

These features ensure a productive terminal experience, combining conversational AI workflows with interactive tooling.

For details, see [Interactive Session & REPL](#7.1).

---

## Logging and Telemetry

At startup, `goose-cli` configures structured logging via `setup_logging` [crates/goose-cli/src/logging.rs:10-29]() with adjustable verbosity and output formats backed by the shared logging infrastructure [crates/goose/src/logging.rs:1-46](). Logging is initialized early in the main routine [crates/goose-cli/src/main.rs:19-22](), helping track internal state, requests, and diagnostics.

The CLI optionally integrates telemetry for usage analytics and crash reporting, with consent management handled via configuration [crates/goose-cli/src/cli.rs:19-20]().

Sources: [crates/goose-cli/src/logging.rs:1-29](), [crates/goose-cli/src/main.rs:19-22](), [crates/goose/src/logging.rs:1-46]()

---

## Extension & Plugin Integration

The CLI permits dynamic extension integration to enhance Goose capabilities:

- **`--with-extension`**: Attach stdio-based MCP extensions to the session.
- **`--with-builtin`**: Load built-in extensions such as developer tools.
- **`--with-streamable-http-extension`**: Add HTTP stream based MCP extensions with configurable timeouts.

The `ExtensionManager` orchestrates extension lifecycles, tool registration, and communication between Goose's `Agent` and external MCP servers or builtin tools [crates/goose/src/agents/extension_manager.rs:192-200]().

### Extension Interaction Diagram

```mermaid
graph LR
    subgraph "goose-cli process"
        Session["CliSession in crates/goose-cli/src/session/mod.rs"]
        Agent["Agent in crates/goose/src/agents/agent.rs"]
        ExtManager["ExtensionManager in crates/goose/src/agents/extension_manager.rs"]
    end
    subgraph "External MCP Servers"
        ExtensionServer["McpClient in crates/mcp-client/src/lib.rs"]
    end

    Agent -->|List tools| ExtManager
    ExtManager -->|Tool call request| ExtensionServer
    ExtensionServer -->|Tool call response| ExtManager
    ExtManager -->|Tool result| Agent
    Agent -->|Agent event| Session
```

Sources: [crates/goose-cli/src/cli.rs:143-213](), [crates/goose/src/agents/extension_manager.rs:192-200](), [crates/goose/src/agents/agent.rs:185-200]()

---

## Key Commands Overview

Below are pivotal commands frequently used in `goose-cli`:

| Command               | Description                                      |
|-----------------------|--------------------------------------------------|
| `goose session`       | Start interactive REPL session                   |
| `goose run`           | Run instruction or recipe non-interactively      |
| `goose configure`     | Manage global settings, providers, and telemetry |
| `goose recipe`        | Manage and run recipes                           |
| `goose schedule`      | Manage scheduled task automation                 |
| `goose session list`  | List saved sessions                              |
| `goose session remove`| Remove selected saved sessions                   |
| `goose session rename`| Rename a saved session                           |
| `goose plugin`        | Manage plugins and updates                       |
| `goose mcp`           | Run or interact with MCP servers                 |
| `goose acp serve`     | Run the ACP server for remote agent access       |

For the complete list with flags and examples, see [CLI Commands Reference](#7.2).

---

## Sub-pages

This page provides the high-level context for the `goose-cli` binary. Detailed technical documentation is available in the following child pages:

- **[Interactive Session & REPL](#7.1)** — In-depth exploration of the interactive REPL: input handling, slash commands, output rendering, command completion, editor integration, and session builder internals.
- **[CLI Commands Reference](#7.2)** — Exhaustive reference for all CLI commands, arguments, options, flags, and usage examples.

---

Sources:  
[crates/goose-cli/src/cli.rs:1-187](),  
[crates/goose-cli/src/session/builder.rs:22-119](),  
[crates/goose/src/agents/agent.rs:185-200](),  
[crates/goose-cli/src/session/mod.rs:200-213](),  
[crates/goose/src/agents/extension_manager.rs:192-200](),  
[crates/goose-cli/src/logging.rs:1-29](),  
[crates/goose-cli/src/main.rs:19-22]()

---

