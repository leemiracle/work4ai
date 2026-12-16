<!-- source: DeepWiki mcp.deepwiki.com · repo Narcooo/inkos · page 4 CLI Reference · fetched 2026-11-12 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/commands/audit.ts
- packages/cli/src/commands/book.ts
- packages/cli/src/commands/daemon.ts
- packages/cli/src/commands/draft.ts
- packages/cli/src/commands/export.ts
- packages/cli/src/commands/import.ts
- packages/cli/src/commands/radar.ts
- packages/cli/src/commands/review.ts
- packages/cli/src/commands/revise.ts
- packages/cli/src/commands/status.ts
- packages/cli/src/commands/style.ts
- packages/cli/src/commands/write.ts
- packages/cli/src/index.ts
- packages/cli/src/utils.ts
- packages/core/src/__tests__/scheduler.test.ts
- packages/core/src/pipeline/scheduler.ts

</details>



This document provides a comprehensive reference for the InkOS command-line interface. It covers the CLI architecture, command organization patterns, shared utilities, and common flags used across all commands. InkOS uses a modular command structure built on [Commander.js](https://github.com/tj/commander.js/), delegating execution to the `@actalk/inkos-core` engine via the `PipelineRunner` and `StateManager`.

For detailed documentation of individual commands, see the following child pages:
- [CLI Command Overview](#4.1) — List all CLI commands with brief descriptions and usage patterns.
- [Project Management Commands](#4.2) — Document `init`, `config`, and `doctor` diagnostic tools.
- [Book Management Commands](#4.3) — Document `book` creation, `import`, and `consolidate` for long books.
- [Writing Commands](#4.4) — Document `write next`, `write rewrite`, `draft`, `plan`, `compose`, and `revise`.
- [Review Workflow Commands](#4.5) — Document `review` approval and snapshot/rollback mechanics.
- [Utility Commands](#4.6) — Document `status`, `export`, `analytics`, and `eval`.
- [Advanced Features](#4.7) — Document `agent` mode, `daemon` (up/down), `radar`, and `interact`.

## CLI Architecture

The CLI entry point [packages/cli/src/index.ts:1-6]() invokes `runProgram()`, which initializes the command hierarchy. Commands are implemented as separate modules that utilize `resolveBookId` and `loadConfig` to establish context before calling core logic [packages/cli/src/utils.ts:34-40](), [packages/cli/src/utils.ts:174-202]().

**CLI Command Hierarchy and Registration**

```mermaid
graph TB
    subgraph "Entry & Orchestration"
        Entry["index.ts<br/>runProgram()"]
        Program["program.ts<br/>createProgram()"]
    end
    
    subgraph "Command Modules"
        Init["init.ts<br/>initCommand"]
        Config["config.ts<br/>configCommand"]
        Book["book.ts<br/>bookCommand"]
        Write["write.ts<br/>writeCommand"]
        Import["import.ts<br/>importCommand"]
        Review["review.ts<br/>reviewCommand"]
        Daemon["daemon.ts<br/>up/down"]
        Style["style.ts<br/>analyze/import"]
    end
    
    Entry --> Program
    Program --> Init & Config & Book & Write & Import & Review & Daemon & Style
```

Sources: [packages/cli/src/index.ts:1-6](), [packages/cli/src/commands/book.ts:16-19](), [packages/cli/src/commands/write.ts:9-10](), [packages/cli/src/commands/daemon.ts:10-103]()

**Natural Language to Code Mapping**

```mermaid
graph LR
    subgraph "CLI Command"
        WriteNext["'inkos write next'"]
        Approve["'inkos review approve'"]
        Analyze["'inkos style analyze'"]
    end

    subgraph "Core Entity"
        Pipeline["PipelineRunner<br/>(inkos-core)"]
        State["StateManager<br/>(inkos-core)"]
        StyleUtil["analyzeStyle<br/>(inkos-core)"]
    end

    subgraph "Persistence"
        ChapterFile["chapters/0001_Title.md"]
        Index["chapter_index.json"]
        Profile["style_profile.json"]
    end

    WriteNext -->|calls| Pipeline
    Approve -->|updates| State
    Analyze -->|calls| StyleUtil
    
    Pipeline -->|generates| ChapterFile
    State -->|updates status| Index
    StyleUtil -->|produces| Profile
```

Sources: [packages/cli/src/commands/write.ts:45-45](), [packages/cli/src/commands/review.ts:118-130](), [packages/cli/src/commands/style.ts:19-19]()

## Command Organization

InkOS commands are categorized by their role in the novel production lifecycle:

| Category | Commands | Purpose |
|----------|----------|---------|
| **Project Mgmt** | `init`, `config`, `doctor` | Setup workspace and LLM providers. |
| **Book Mgmt** | `book`, `import`, `style` | Create books, import chapters/canon, or analyze style [packages/cli/src/commands/book.ts:16](), [packages/cli/src/commands/import.ts:15](). |
| **Writing** | `write`, `draft`, `plan`, `revise` | Execute the agentic writing pipeline or manual revisions [packages/cli/src/commands/write.ts:9](), [packages/cli/src/commands/revise.ts:5](). |
| **Review** | `review`, `audit` | List, approve, or reject chapters for state commitment [packages/cli/src/commands/review.ts:5](). |
| **Autonomous** | `up`, `down` | Manage the background `Scheduler` daemon for auto-writing [packages/cli/src/commands/daemon.ts:10-103](). |
| **Utility** | `status`, `export` | Inspect project health or export to TXT/MD/EPUB [packages/cli/src/commands/status.ts:5](), [packages/cli/src/commands/export.ts:6](). |

Sources: [packages/cli/src/commands/book.ts:16-158](), [packages/cli/src/commands/write.ts:9-86](), [packages/cli/src/commands/daemon.ts:10-121](), [packages/cli/src/commands/import.ts:15-158](), [packages/cli/src/commands/revise.ts:5-58]()

## Common Patterns

### Context Resolution
Most commands require a book context. The `resolveBookId` utility automatically detects the book if only one exists in the project root, or validates the provided ID [packages/cli/src/utils.ts:174-202](). Commands can also resolve creative context from strings, files, or `stdin` [packages/cli/src/utils.ts:10-28]().

### Configuration & LLM Overrides
Commands load the project configuration via `loadConfig`, which merges global settings, project `inkos.json`, and environment variables [packages/cli/src/utils.ts:34-40](). Users can override LLM settings on any command using flags like `--service`, `--model`, or `--base-url` [packages/cli/src/utils.ts:66-106]().

### Structured Output (`--json`)
For integration with external tools (e.g., OpenClaw, web dashboards), nearly all commands support a `--json` flag to output machine-readable data instead of formatted console logs [packages/cli/src/commands/write.ts:73-75](), [packages/cli/src/commands/status.ts:127-129]().

### State Snapshots & Workflow
The `review approve` and `review reject` commands manage narrative continuity by committing or rolling back state snapshots [packages/cli/src/commands/review.ts:108-206](). `reject` triggers a rollback to a previous chapter's end-state [packages/cli/src/commands/review.ts:194-206](). Batch operations like `approve-all` are also supported [packages/cli/src/commands/review.ts:148-185]().

## Background Execution (Daemon)
The `up` command starts a `Scheduler` that runs autonomous write cycles and radar scans based on cron patterns defined in `inkos.json` [packages/cli/src/commands/daemon.ts:43-63](). It tracks a PID file (`inkos.pid`) to prevent duplicate instances [packages/cli/src/commands/daemon.ts:8-37](). The scheduler manages quality gates, cooldowns, and daily chapter caps [packages/core/src/pipeline/scheduler.ts:145-171]().

---

For detailed documentation on specific command groups, refer to the child pages listed at the top of this reference.

Sources: [packages/cli/src/utils.ts:1-202](), [packages/cli/src/commands/write.ts:1-174](), [packages/cli/src/commands/review.ts:1-206](), [packages/cli/src/commands/daemon.ts:1-121](), [packages/core/src/pipeline/scheduler.ts:10-171]()

---

