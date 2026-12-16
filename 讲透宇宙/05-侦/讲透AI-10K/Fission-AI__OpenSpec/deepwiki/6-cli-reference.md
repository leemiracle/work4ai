<!-- source: DeepWiki mcp.deepwiki.com · repo Fission-AI/OpenSpec · page 6 CLI Reference · fetched 2026-11-19 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/reference/cli.md](docs-lab/reference/cli.md)
- [docs/cli.md](docs/cli.md)
- [docs/commands.md](docs/commands.md)
- [docs/how-commands-work.md](docs/how-commands-work.md)
- [docs/supported-tools.md](docs/supported-tools.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [openspec/specs/cli-version/spec.md](openspec/specs/cli-version/spec.md)
- [src/cli/index.ts](src/cli/index.ts)
- [src/core/completions/command-registry.ts](src/core/completions/command-registry.ts)
- [src/core/version-check.ts](src/core/version-check.ts)
- [test/cli-e2e/basic.test.ts](test/cli-e2e/basic.test.ts)
- [test/core/version-check.test.ts](test/core/version-check.test.ts)

</details>



This page provides a high-level reference for the OpenSpec command-line interface (`openspec`), covering command structure, global options, registration patterns, and execution flow. For detailed documentation of individual commands and their options, see the subpages listed in the command reference table below.

For information about the OPSX workflow commands that AI agents invoke (`/opsx:*`), see [OPSX Workflow System](#3). This page focuses on the underlying CLI commands that implement those workflows.

---

## CLI Architecture

The OpenSpec CLI is built on the `commander` library (`Command` in `src/cli/index.ts:1-150`) and implements a hierarchical command structure with hooks for telemetry, error handling, and global option processing. It maintains a centralized command registry (`COMMAND_REGISTRY` in `src/core/completions/command-registry.ts:3-15`) for parity between CLI implementation and shell completion metadata.

**CLI Architecture: Command Registration and Execution Pipeline**

```mermaid
graph TB
    Entry["bin/openspec.js"]
    ProgramSetup["Command() in src/cli/index.ts:71-150"]
    GlobalHooks["program.hook() hooks in src/cli/index.ts:151-169"]
    CommandReg["program.command() registration in src/cli/index.ts:179-241"]
    
    subgraph "Setup Subsystems"
        Init["InitCommand in src/core/init.ts"]
        Update["UpdateCommand in src/core/update.ts"]
    end
    
    subgraph "Browsing Subsystems"
        List["ListCommand in src/core/list.ts"]
        View["ViewCommand in src/core/view.ts"]
        Show["ShowCommand in src/commands/show.ts"]
    end
    
    subgraph "Change Management"
        Validate["ValidateCommand in src/commands/validate.ts"]
        Archive["ArchiveCommand in src/core/archive.ts"]
    end

    subgraph "Store and Workspace System"
        Store["registerStoreCommand in src/commands/store.ts"]
        Context["registerContextCommand in src/commands/context.ts"]
        Workset["registerWorksetCommand in src/commands/workset.ts"]
        Doctor["registerDoctorCommand in src/commands/doctor.ts"]
    end
    
    subgraph "Configuration Subsystems"
        Spec["registerSpecCommand in src/commands/spec.ts"]
        Config["registerConfigCommand in src/commands/config.ts"]
        Schema["registerSchemaCommand in src/commands/schema.ts"]
    end
    
    subgraph "Workflow Functions"
        Status["statusCommand in src/commands/workflow/index.ts"]
        Instructions["instructionsCommand in src/commands/workflow/index.ts"]
        NewChange["newChangeCommand in src/commands/workflow/index.ts"]
    end
    
    subgraph "Utilities"
        Completion["CompletionCommand in src/commands/completion.ts"]
        Feedback["FeedbackCommand in src/commands/feedback.ts"]
    end
    
    subgraph "Execution Pipeline"
        PreHook["program.hook('preAction') in src/cli/index.ts:151-164"]
        ActionHandler["command.action(async) handlers"]
        PostHook["program.hook('postAction') in src/cli/index.ts:167-169"]
    end
    
    Entry --> ProgramSetup
    ProgramSetup --> GlobalHooks
    GlobalHooks --> CommandReg
    
    CommandReg --> Init
    CommandReg --> Update
    CommandReg --> List
    CommandReg --> View
    CommandReg --> Show
    CommandReg --> Validate
    CommandReg --> Archive
    CommandReg --> Store
    CommandReg --> Context
    CommandReg --> Workset
    CommandReg --> Doctor
    CommandReg --> Spec
    CommandReg --> Config
    CommandReg --> Schema
    CommandReg --> Status
    CommandReg --> Instructions
    CommandReg --> NewChange
    CommandReg --> Completion
    CommandReg --> Feedback
    
    Init --> PreHook
    Update --> PreHook
    List --> PreHook
    View --> PreHook
    Show --> PreHook
    Validate --> PreHook
    Archive --> PreHook
    Store --> PreHook
    Context --> PreHook
    Workset --> PreHook
    Doctor --> PreHook
    Spec --> PreHook
    Config --> PreHook
    Schema --> PreHook
    Status --> PreHook
    Instructions --> PreHook
    NewChange --> PreHook
    Completion --> PreHook
    Feedback --> PreHook
    
    PreHook --> ActionHandler
    ActionHandler --> PostHook
```

Sources: `[src/cli/index.ts:1-170]()`, `[src/core/completions/command-registry.ts:3-15]()`

---

## Command Organization

OpenSpec commands are organized into logical groups reflecting their responsibilities. Metadata for shell completion and help generation is centralized in `COMMAND_REGISTRY` (`[src/core/completions/command-registry.ts:3-254]()`).

**Command Map: Natural Language Intent to Code Entity Space**

```mermaid
graph LR
    UserIntent["User Intent & Command"]
    CLICommand["CLI Command Parser"]
    CodeHandler["Code Entity & Module"]

    UserIntent1["Initialize project (openspec init)"] --> CLICommand1["Command('init')"]
    CLICommand1 --> CodeHandler1["InitCommand in src/core/init.ts"]

    UserIntent2["Check status (openspec status)"] --> CLICommand2["Command('status')"]
    CLICommand2 --> CodeHandler2["statusCommand in src/commands/workflow/index.ts"]

    UserIntent3["Finish work (openspec archive)"] --> CLICommand3["Command('archive')"]
    CLICommand3 --> CodeHandler3["ArchiveCommand in src/core/archive.ts"]

    UserIntent4["Manage stores (openspec store)"] --> CLICommand4["Command('store')"]
    CLICommand4 --> CodeHandler4["registerStoreCommand in src/commands/store.ts"]
```

Sources: `[src/cli/index.ts:179-241]()`, `[src/core/completions/command-registry.ts:3-254]()`

---

## Global Options

Global options apply to all commands and are processed early in the execution pipeline to enable consistent behavior across modules (`[src/cli/index.ts:147-154]()`).

| Option           | Description                           | Implementation Detail                             |
|------------------|-------------------------------------|-------------------------------------------------|
| `--version`, `-V` | Show the OpenSpec version            | Set via `program.version(version)` `[src/cli/index.ts:147-150]()` |
| `--no-color`     | Disable color output                  | Sets `process.env.NO_COLOR = '1'` `[src/cli/index.ts:153-154]()` |
| `--help`, `-h`   | Display help message                 | Built into Commander.js `[src/cli/index.ts:71-74]()` |
| `--store <id>`   | Target a specific registered store  | Resolved with `resolveRootForCommand` `[src/cli/index.ts:30-41]()` |

Sources: `[src/cli/index.ts:147-154]()`, `[src/core/completions/shared-flags.ts]()`

---

## Command Execution Flow

OpenSpec runs commands with telemetry and output formatting hooks. Pre-action hooks set environment variables and record telemetry; post-action hooks perform shutdown tasks (`[src/cli/index.ts:151-169]()`).

**Hook Execution Pipeline**

```mermaid
graph TB
    Entry["Command invoked"]
    PreHook["program.hook('preAction') in src/cli/index.ts:151-164"]
    
    subgraph "preAction Tasks"
        ColorCheck["Detect --no-color option"]
        SetEnv["Set NO_COLOR environment variable"]
        TelemetryNotice["maybeShowTelemetryNotice() in src/telemetry/index.ts"]
        TrackCommand["trackCommand() in src/telemetry/index.ts"]
    end
    
    ActionExec["Execute command action async handler"]
    
    PostHook["program.hook('postAction') in src/cli/index.ts:167-169"]
    Shutdown["telemetry.shutdown()"]
    
    Entry --> PreHook
    PreHook --> ColorCheck
    ColorCheck --> SetEnv
    SetEnv --> TelemetryNotice
    TelemetryNotice --> TrackCommand
    TrackCommand --> ActionExec
    ActionExec --> PostHook
    PostHook --> Shutdown
```

Sources: `[src/cli/index.ts:151-169]()`

---

## Command Reference Table

This table lists primary OpenSpec CLI commands with brief descriptions and links to their detailed child pages.

| Command          | Purpose                                | Documentation Page             |
|------------------|--------------------------------------|-------------------------------|
| `init`           | Initialize OpenSpec in a project.    | [init Command](#6.1)           |
| `update`         | Refresh AI tool skill and command files. | [update Command](#6.2)      |
| `list`           | List changes or specs.                | [list and view Commands](#6.3)|
| `view`           | Show an interactive dashboard.       | [list and view Commands](#6.3)|
| `show`           | Display change or spec details.       | [show Command](#6.4)           |
| `validate`       | Validate specs and changes.           | [validate Command](#6.5)       |
| `archive`        | Archive completed changes.             | [archive Command](#6.6)        |
| `store`          | Manage standalone OpenSpec repos.    | [Store Commands](#9.2)         |
| `workset`        | Manage personal working views.        | [Personal Worksets](#9.5)      |
| `context`        | Assemble the working context.         | [context and doctor Commands](#9.4) |
| `doctor`         | Show health diagnostics of the repo. | [context and doctor Commands](#9.4) |
| `config`         | Manage global OpenSpec configuration.| [config and feedback Commands](#6.8) |
| `schema`         | Schema management (init, fork, validate, etc). | [schema Command](#6.7)   |
| `feedback`       | Submit feedback via GitHub issues.    | [config and feedback Commands](#6.8) |
| `completion`     | Shell completion scripts management.  | [completion Command](#6.9)     |
| `status`         | Query artifact build status.           | [status and instructions Commands](#6.10) |
| `instructions`   | Show instructions for artifacts.       | [status and instructions Commands](#6.10) |
| `new change`     | Create new change directory scaffold. | [status and instructions Commands](#6.10) |
| `change`         | (Deprecated) Legacy noun-form commands.| [Legacy change Command](#6.11) |

Sources: `[src/cli/index.ts:179-500]()`, `[src/core/completions/command-registry.ts:3-254]()`

---

## Implementation Patterns

OpenSpec utilizes two primary implementation patterns for CLI commands:

### 1. Class-based Commands

Core commands are implemented as classes encapsulating state and modular execution logic (`InitCommand` in `[src/core/init.ts:10-120]()`, `ListCommand` in `src/core/list.ts`, `ArchiveCommand` in `src/core/archive.ts`, `ValidateCommand` in `src/commands/validate.ts`, `ShowCommand` in `src/commands/show.ts`, and `UpdateCommand` in `src/core/update.ts`).

### 2. Workflow Commands (Function-based)

Commands designed for AI agent interaction and workflow orchestration (`statusCommand`, `instructionsCommand`, `newChangeCommand` in `[src/commands/workflow/index.ts:5-26]()`) are implemented as standalone asynchronous functions returning structured objects suited for JSON consumption.

Sources: `[src/core/init.ts:10-120]()`, `[src/cli/index.ts:179-240]()`, `[src/commands/workflow/index.ts:5-26]()`

---

## Error Handling and Exit Codes

OpenSpec enforces structured error handling through `failWithError` (`[src/cli/index.ts:43-70]()`). Errors caught in command execution yield human-friendly terminal logs or single structured JSON objects when `--json` is enabled.

Sources: `[src/cli/index.ts:43-70]()`

---

## Non-Interactive Mode

Several commands support non-interactive execution for CI/CD pipelines or automated agentic workflows, accepting flags such as `--tools <list>` for `init` or `--yes` / `--json` for `archive` and `validate` (`[src/core/completions/command-registry.ts:3-254]()`).

Sources: `[src/cli/index.ts:43-60]()`, `[src/core/completions/command-registry.ts:3-254]()`

---

## Child Pages for Command Details

For in-depth documentation of each command's options, usage examples, output formats, and edge cases, see the following child pages:

- [init Command](#6.1) — Document openspec init: tool detection, interactive/non-interactive modes, profile selection, extend mode, legacy cleanup, skill generation
- [update Command](#6.2) — Document openspec update: refreshing instruction files, smart update detection, profile drift resolution, pruning, --force
- [list and view Commands](#6.3) — Document openspec list and openspec view (interactive dashboard), output formats, and use cases
- [show Command](#6.4) — Document openspec show: unified display for changes and specs, type detection, JSON mode, filtering flags
- [validate Command](#6.5) — Document openspec validate: single/bulk modes, interactive selection, strict mode, concurrency, JSON output, findings report
- [archive Command](#6.6) — Document openspec archive: validation gates, task checks, delta application, semantic merging, date-prefixed archiving, flags
- [schema Command](#6.7) — Document openspec schema: init, fork, validate, which, list, show, export, and experimental status
- [config and feedback Commands](#6.8) — Document openspec config subcommands for global configuration and openspec feedback for GitHub issues
- [completion Command](#6.9) — Document openspec completion: shell completion generation for bash/zsh/fish/powershell, install/uninstall, COMMAND_REGISTRY metadata
- [status and instructions Commands](#6.10) — Document openspec status and openspec instructions (template + context + rules), JSON output, and --change/--schema flags
- [Legacy change Command](#6.11) — Document deprecated openspec change subcommands, migration path to verb-first commands, and deprecation warnings
- [version and install Commands](#6.12) — Document openspec version (--check, JSON output, version-check cache) and the install-standalone command for self-installing the standalone binary

Sources: `[src/cli/index.ts:1-170]()`, `[src/core/completions/command-registry.ts:3-254]()`, `[docs/cli.md]()`

---

