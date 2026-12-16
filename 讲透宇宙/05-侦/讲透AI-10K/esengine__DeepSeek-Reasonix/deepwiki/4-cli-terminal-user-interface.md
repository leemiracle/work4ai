<!-- source: DeepWiki mcp.deepwiki.com · repo esengine/DeepSeek-Reasonix · page 4 CLI & Terminal User Interface · fetched 2026-11-19 -->

# CLI & Terminal User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CLI.md](docs/CLI.md)
- [docs/CLI.zh-CN.md](docs/CLI.zh-CN.md)
- [docs/CONFIG_PATHS.md](docs/CONFIG_PATHS.md)
- [internal/assembly/boot/effect_default_posture_test.go](internal/assembly/boot/effect_default_posture_test.go)
- [internal/frontend/cli/cli.go](internal/frontend/cli/cli.go)
- [internal/frontend/cli/cli_flags_test.go](internal/frontend/cli/cli_flags_test.go)
- [internal/frontend/cli/run_flags.go](internal/frontend/cli/run_flags.go)
- [internal/frontend/cli/run_output.go](internal/frontend/cli/run_output.go)
- [internal/frontend/cli/run_sink.go](internal/frontend/cli/run_sink.go)
- [internal/frontend/cli/run_stream_contract_test.go](internal/frontend/cli/run_stream_contract_test.go)
- [internal/frontend/cli/run_untrusted_folder_test.go](internal/frontend/cli/run_untrusted_folder_test.go)
- [internal/frontend/cli/run_verdict.go](internal/frontend/cli/run_verdict.go)
- [internal/frontend/cli/run_verdict_test.go](internal/frontend/cli/run_verdict_test.go)
- [internal/frontend/cli/shell_completion.go](internal/frontend/cli/shell_completion.go)
- [internal/frontend/cli/tui_command.go](internal/frontend/cli/tui_command.go)
- [internal/frontend/cli/tui_flags.go](internal/frontend/cli/tui_flags.go)
- [internal/safety/permission/verdict_test.go](internal/safety/permission/verdict_test.go)

</details>



The CLI and Terminal User Interface (TUI) serve as the primary interactive entry points for the Reasonix Go kernel. The system is designed to be **config-driven**, where providers, tools, and UI behaviors are resolved from configuration files rather than being hardcoded [internal/frontend/cli/cli.go:1-211](). This enables flexible routing of commands and layered UI modes, including a fully interactive Bubbletea-based chat interface [internal/frontend/cli/tui_command.go:29-37]().

This page provides a high-level architectural overview of command routing, the Bubbletea TUI model, completion systems, and rendering layers. For deeper technical details, refer to the child pages:

- [CLI Commands](#4.1) — All CLI entry points and routing in `Run()` [internal/frontend/cli/cli.go:47-51]().
- [Chat TUI (Bubbletea)](#4.2) — Bubbletea program model, update loop, input handling, and state management [internal/frontend/cli/tui_command.go:123-137]().
- [Autocomplete, Slash Commands & i18n](#4.3) — TUI completion engines, slash catalog, and internationalization [internal/frontend/cli/shell_completion.go:1-35]().
- [Terminal Rendering & Theme](#4.4) — Markdown rendering, diff views, and theme utilities for the terminal [internal/frontend/cli/cli.go:103]().

---

## CLI Command Hierarchy

The CLI entry point is the function `Run` (and its variant `RunWithBuildInfo`) which takes command-line arguments and the build version, and routes control based on the provided subcommand [internal/frontend/cli/cli.go:47-55](). It uses `spf13/pflag` and the built-in `flag` package to parse flags [internal/frontend/cli/cli.go:12-38](). Early initialization includes configuration loading and language detection so command output respects user locale preferences [internal/frontend/cli/cli.go:62-77]().

The routing dispatches commands such as `run`, `serve`, `tui/chat`, `setup`, `acp`, `mcp`, `plugin`, `subagent`, `doctor`, `task`, `remote`, `upgrade`, and session catalog commands [internal/frontend/cli/cli.go:90-156](). Each case invokes a dedicated runner function or module, or falls back to usage instructions for unrecognized commands [internal/frontend/cli/cli.go:159-163]().

### CLI Subcommand Routing & Initialization Bridge

```mermaid
graph TD
    UserInput[""User Input / CLI Args""] -->|""invokes""| CLIRun[""cli.Run(args []string, version string)""]
    CLIRun --> ChatTUI[""Interactive TUI/Chat: runTUI(rest, version)""]
    CLIRun --> AgentRun[""Agent Run: runAgent(rest, version)""]
    CLIRun --> ServeHub[""Serve Hub: runServe(rest, version)""]
    CLIRun --> Setup[""Configuration Setup: setupConfig(rest)""]
    CLIRun --> ACP[""ACP Protocol: acpCommand(rest, version)""]
    CLIRun --> MCP[""MCP Server: mcpCommand(rest)""]
    CLIRun --> Plugin[""Plugin CLI: pluginCommand(rest)""]
    CLIRun --> Subagent[""Sub-agent Runner: subagentCommand(rest)""]
    CLIRun --> Doctor[""Doctor Command: doctorCommand(rest, version)""]
    CLIRun --> Task[""Task Command: taskCommand(rest)""]
    CLIRun --> Remote[""Remote Command: remoteCommand(rest, version)""]
    CLIRun --> Upgrade[""Upgrade Command: upgradeCommand(rest, version)""]
    CLIRun --> SessionCatalog[""Session / Catalog Commands""]
```

For details, see [CLI Commands](#4.1).

Sources: `[internal/frontend/cli/cli.go:47-165]()`, `[docs/CLI.md:1-147]()`, `[docs/CLI.zh-CN.md:1-215]()`

---

## Bubbletea TUI Architecture

Reasonix’s interactive terminal UI uses the Bubbletea framework to implement a reactive model-view-update pattern [internal/frontend/cli/tui_command.go:123-137](). The core Bubbletea program manages the conversation transcript, user input text composer, completion menus, approval selections, and auxiliary panels [internal/frontend/cli/tui_command.go:123-137](). It manages streaming event updates from the Reasonix kernel asynchronously via a broadcaster hub and local client connection [internal/frontend/cli/tui_command.go:84-124]().

### Key Bubbletea TUI Data Flow and State Architecture

```mermaid
graph LR
    NLSpace[""Natural Language Space: LLM Output Stream""] --> EventDTO[""Kernel Event DTO: event.Event struct""]
    EventDTO --> TUIIngest[""chatTUI.ingestEvent(e event.Event)""]
    TUIIngest -->|""Residues reasoning""| ReasoningBuilder[""chatTUI.reasoning *strings.Builder""]
    TUIIngest -->|""Accumulated answer""| PendingBuilder[""chatTUI.pending *strings.Builder""]
    ReasoningBuilder & PendingBuilder -->|""On turn complete""| TranscriptCommit[""chatTUI.commitPending() commits to Transcript""]
    TranscriptCommit --> UIUpdate[""Bubbletea model refreshes views""]
    UIUpdate --> User[""Terminal screen & input composer""]
```

The TUI supports both a full-screen alternate terminal screen mode and an inline terminal scrollback mode suitable for limited environments [internal/frontend/cli/tui_command.go:130](). Incoming kernel events update partial streams of thoughts, answers, or tool results before final commitment [internal/frontend/cli/tui_command.go:89-137]().

For details, see [Chat TUI (Bubbletea)](#4.2).

Sources: `[internal/frontend/cli/tui_command.go:29-144]`, `[docs/CLI.md:22-42]()`

---

## Autocomplete, Slash Commands & i18n

Reasonix provides an integrated completion engine that offers:

- Slash commands with argument catalogs and fuzzy matching [internal/frontend/cli/shell_completion.go:36-77]().
- Structured prompt argument completions for files, tasks, and MCP resources [internal/frontend/cli/shell_completion.go:48-85]().
- `@-references` resolving to files or MCP entities.
- Internationalization of user-facing UI strings across locales with drift-guard tests ensuring catalog completeness [internal/frontend/cli/cli.go:64-77]().

For details, see [Autocomplete, Slash Commands & i18n](#4.3).

Sources: `[internal/frontend/cli/shell_completion.go:1-143]()`, `[docs/CONFIG_PATHS.md:85-86]()`

---

## Terminal Rendering & Theme

Rendering for the terminal UI is performed by a multi-layer pipeline that converts kernel-provided markdown, diffs, and tool output into enriched terminal blocks [internal/frontend/cli/cli.go:102-104](). Key features include:

- Markdown node rendering with cached wrap widths [internal/frontend/cli/run_sink.go:41-48]().
- Diff views with colorized line diffs, plus support for external diff formatters like `delta` [docs/CLI.md:142-145]().
- Status lines presenting live turn tokens, model name, and execution effort modes [docs/CLI.md:29-32]().
- Theme configuration loaded from global settings and applied to TTY outputs [internal/frontend/cli/cli.go:100-104]().

For details, see [Terminal Rendering & Theme](#4.4).

Sources: `[internal/frontend/cli/cli.go:100-104]()`, `[internal/frontend/cli/run_sink.go:35-53]()`, `[docs/CLI.md:141-152]()`

---

## Child Pages

This page is a high-level parent overview for the CLI & TUI subsystem. More detailed coverage is available in the following child pages:

| Child Page | Description |
|---|---|
| [CLI Commands](#4.1) | CLI subcommand routing, flags, output modes, completions, trusted-folder gating, and session resume. |
| [Chat TUI (Bubbletea)](#4.2) | Bubbletea terminal UI program model, update loop, input, modal pickers, vi mode, and MCP panel. |
| [Autocomplete, Slash Commands & i18n](#4.3) | TUI completion engine internals, slash command catalog, @-references, and i18n catalog management. |
| [Terminal Rendering & Theme](#4.4) | Internal terminal markdown renderer, diff formatter, theme tokens, CJK width handling, and text policy. |

---

# Summary Diagrams Bridging Natural Language - Code Entity Space

### 1. CLI Command Flow Bridge

```mermaid
graph TD
    CLIArgs[""CLI Args from User""] --> RunFunc[""cli.Run(args, version)""]
    RunFunc --> |""Routes""| Subcommands{""Subcommand?"}
    Subcommands --> |""'' (empty)""| TUIStart[""runTUI(rest, version) → Bubbletea TUI start""]
    Subcommands --> |""run""| AgentRun[""runAgent(rest, version)""]
    Subcommands --> |""serve""| ServeRun[""runServe(rest, version)""]
    Subcommands --> |""setup""| SetupCfg[""setupConfig(rest)""]
    Subcommands --> |""acp""| ACPRun[""acpCommand(rest, version)""]
    Subcommands --> |""plugin""| PluginRun[""pluginCommand(rest)""]
    Subcommands --> |""doctor""| DoctorRun[""doctorCommand(rest, version)""]
    Subcommands --> |""upgrade""| UpgradeRun[""upgradeCommand(rest, version)""]
```

### 2. TUI Event & Input Processing Flow

```mermaid
graph LR
    KernelEvents[""Kernel emits event.Event DTOs""] --> TUIIngest[""chatTUI.ingestEvent(event.Event)""]
    TUIIngest --> ReasoningState[""In-progress reasoning (strings.Builder)""]
    TUIIngest --> AnswerState[""In-progress answer (strings.Builder)""]
    ReasoningState & AnswerState --> TurnComplete[""On turn complete → commitPending()""]
    TurnComplete --> TranscriptStore[""Update Transcript (chatTUI.Transcript)""]
    TranscriptStore --> BubbleTeaModel[""Bubbletea Model state (model struct)""]
    BubbleTeaModel --> UserDisplay[""Terminal display (viewport, composer)""]
    UserInput[""User keyboard input""] --> BubbleTeaModel
    BubbleTeaModel --> KernelSubmit[""client.Submit(ctx, user text)""]
```

Sources:
- `[internal/frontend/cli/cli.go:47-165]()`
- `[internal/frontend/cli/tui_command.go:29-144]()`
- `[internal/frontend/cli/shell_completion.go:1-143]()`
- `[internal/frontend/cli/run_sink.go:35-74]()`
- `[docs/CLI.md:1-147]()`

---

