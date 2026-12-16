<!-- source: DeepWiki mcp.deepwiki.com · repo jarrodwatts/claude-hud · page 1 Home · fetched 2026-11-19 -->

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [RELEASING.md](RELEASING.md)
- [commands/configure.md](commands/configure.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/config.ts](src/config.ts)
- [tests/config.test.js](tests/config.test.js)
- [tests/render.test.js](tests/render.test.js)

</details>



## Purpose and Scope

This wiki documents the `claude-hud` codebase, a real-time statusline plugin for Claude Code that displays context usage, active tools, running agents, todo progress, and advanced session metrics. This page provides a high-level overview of the system architecture, core components, configuration patterns, and data flow pipelines.

For detailed installation procedures and platform setup, see [Installation and Setup](#1.1). For getting started quickly and understanding the HUD output layout, see [Quick Start Guide](#1.2). For deep architectural dives, see [Architecture](#2).

Sources: [README.md:1-128](), [CHANGELOG.md:1-28]()

## What is claude-hud?

`claude-hud` is a Claude Code plugin that renders a multi-line heads-up display (HUD) directly in the terminal statusline using Claude Code's native statusline API [README.md:115](). It executes on every session update (debounced or triggered by interactions) and outputs formatted text to `stdout` [README.md:118]().

| Feature | Description | Data Source |
|---------|-------------|-------------|
| **Context Health** | Visual progress bar showing context window usage with dynamic color thresholds | `stdin` JSON model context data [README.md:99]() |
| **Tool Activity** | Running and completed tool operations with targets, invocation counts, and shortcut formatting | `transcript.jsonl` parsing [README.md:106]() |
| **Agent Tracking** | Active subagent status with type, resolved model, description, and elapsed time | `transcript.jsonl` parsing [README.md:107]() |
| **Todo Progress** | Task completion tracking with in-progress item indicators | `transcript.jsonl` parsing [README.md:108]() |
| **Configuration & Costs** | Counts for `CLAUDE.md`, rules, MCP servers, and cumulative daily cost tracking | File system scanning & stdin cost records [CHANGELOG.md:8]() |

**Key Architectural Properties:**
- **Stateless Execution**: Each invocation reads fresh input streams, transcripts, and configuration files.
- **Performance Safeguards**: Designed to execute efficiently within terminal update constraints, caching deterministic outputs where applicable.
- **Flexible Configuration**: Supports shared global settings at `~/.claude/plugins/claude-hud/config.json` layered with per-directory overrides in `$CLAUDE_CONFIG_DIR/claude-hud.json` [README.md:156]().
- **Native Data Integration**: Consumes precise token metrics directly from Claude Code rather than estimation [README.md:123]().

Sources: [README.md:82-127](), [src/config.ts:1-25](), [CHANGELOG.md:8-27]()

## System Architecture Overview

### Plugin Execution Model

```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Space"]
        CC["Claude Code Terminal Session"]
        UserAction["User Interaction / Message / Compact"]
    end

    subgraph CodeEntity["Code Entity Space"]
        EntryPoint["dist/index.js / src/index.ts"]
        StdinReader["readStdin() src/stdin.ts"]
        TranscriptParser["parseTranscript() src/transcript.ts"]
        ConfigLoader["loadConfig() src/config.ts"]
        ContextBuilder["RenderContext construction src/types.ts"]
        Renderer["render() src/render/index.ts"]
    end

    CC -->|Spawns process & pipes JSON| EntryPoint
    UserAction --> CC
    EntryPoint --> StdinReader
    EntryPoint --> TranscriptParser
    EntryPoint --> ConfigLoader
    StdinReader --> ContextBuilder
    TranscriptParser --> ContextBuilder
    ConfigLoader --> ContextBuilder
    ContextBuilder --> Renderer
    Renderer -->|Writes formatted lines| Stdout["stdout statusline"]
    Stdout --> CC

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

**Execution Flow:**
1. Claude Code invokes the plugin via Node.js, piping session state JSON into `process.stdin` [README.md:118]().
2. The main entry point (`src/index.ts`) reads stdin, locates and parses the session's `transcript.jsonl`, and loads configuration files [src/config.ts:4]().
3. Data is aggregated into a strongly typed `RenderContext` [tests/render.test.js:46-90]().
4. The rendering engine evaluates layouts (`compact` or `expanded`) and writes the final status lines to `stdout` [src/config.ts:15]().

Sources: [src/index.ts:1-70](), [src/config.ts:4-15](), [README.md:117-127]()

### Data Flow Pipeline

```mermaid
graph TB
    subgraph DataSources["Data Sources"]
        StdinStream["Stdin JSON<br/>stdin.ts"]
        TranscriptFile["Transcript JSONL<br/>transcript.ts"]
        ConfigDisk["Config Files<br/>config.ts / config-reader.ts"]
        GitRepo["Git / Jujutsu VCS<br/>vcs-status abstraction"]
    end

    subgraph Aggregation["Aggregation Layer"]
        RC["RenderContext<br/>src/types.ts"]
    end

    subgraph RenderingModules["Rendering Modules"]
        SessionLine["renderSessionLine()<br/>render/session-line.ts"]
        ToolsLine["renderToolsLine()<br/>render/tools-line.ts"]
        AgentsLine["renderAgentsLine()<br/>render/agents-line.ts"]
        TodosLine["renderTodosLine()<br/>render/todos-line.ts"]
    end

    subgraph TerminalOutput["Terminal Output"]
        StdoutStream["process.stdout"]
    end

    StdinStream --> RC
    TranscriptFile --> RC
    ConfigDisk --> RC
    GitRepo --> RC

    RC --> SessionLine
    RC --> ToolsLine
    RC --> AgentsLine
    RC --> TodosLine

    SessionLine --> StdoutStream
    ToolsLine --> StdoutStream
    AgentsLine --> StdoutStream
    TodosLine --> StdoutStream

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

**Pipeline Stages:**
1. **Acquisition**: Ingests raw JSON streams, reads transactional logs (`transcript.jsonl`), scans local directories, and queries VCS status [README.md:117]().
2. **Aggregation**: Combines all parsed metrics into the centralized `RenderContext` data structure [tests/render.test.js:46-90]().
3. **Rendering**: Dispatches data to modular line renderers responsible for formatting badges, progress bars, and activity logs [tests/render.test.js:11-26]().
4. **Output**: Emits finalized ANSI-styled strings to terminal `stdout` [tests/render.test.js:103-113]().

Sources: [tests/render.test.js:11-90](), [README.md:117-127]()

## Core Components

### Configuration System

The configuration architecture manages global user settings (`~/.claude/plugins/claude-hud/config.json`) and layers optional project/directory-specific overrides (`$CLAUDE_CONFIG_DIR/claude-hud.json`) [README.md:156](). It validates schema boundaries, enforces file size caps, protects against prototype pollution, and sanitizes display strings [CHANGELOG.md:26]().

Sources: [src/config.ts:1-25](), [CHANGELOG.md:22-27](), [tests/config.test.js:4-12]()

### Rendering Subsystem

The rendering engine supports two primary layout modes via `lineLayout`:
- **Compact**: Renders essential metrics (model badge, context bar, git status, and core usage) on a single unified line [README.md:98]().
- **Expanded**: Distributes elements across dedicated semantic lines (tools activity, running agents, todo progress, memory, and custom metrics) governed by `elementOrder` and `display.mergeGroups` [src/config.ts:55-68]().

Sources: [src/config.ts:15-68](), [README.md:96-109](), [tests/render.test.js:68-90]()

## Plugin Configuration and Installation

Installing and setting up the HUD requires adding the marketplace plugin and running the setup command inside a Claude Code session [README.md:18-64]().

**Installation and Setup Steps:**
1. Add marketplace: `/plugin marketplace add jarrodwatts/claude-hud` [README.md:18]()
2. Install plugin: `/plugin install claude-hud` [README.md:41]()
3. Run setup: `/claude-hud:setup` [README.md:64]()
4. Configure options: `/claude-hud:configure` [README.md:135]()

For detailed platform-specific wiring, troubleshooting EXDEV errors on Linux, or PowerShell ESM launchers on Windows, see [Installation and Setup](#1.1).

Sources: [README.md:12-78](), [commands/configure.md:1-10]()

## Development Quick Reference

Contributors can build, test, and verify the codebase using standard npm scripts defined in `package.json` [package.json:14-21]().

| Command | Description | Source |
|---------|-------------|--------|
| `npm run build` | Clean distribution directory and compile TypeScript via `tsc` | [package.json:15]() |
| `npm run dev` | Run TypeScript compiler in watch mode | [package.json:16]() |
| `npm test` | Build and execute test suite using Node.js test runner | [package.json:17]() |
| `npm run test:coverage` | Generate test coverage report using `c8` | [package.json:18]() |
| `npm run test:stdin` | Pipe sample stdin JSON into compiled entry point for local preview | [package.json:20]() |

Sources: [package.json:13-21]()

## Child Pages

- [Installation and Setup](#1.1) — Detailed instructions for installing the plugin, executing `/claude-hud:setup`, platform-specific statusline wiring (macOS/Linux/Windows PowerShell ESM launcher), backups, and rollback procedures.
- [Quick Start Guide](#1.2) — Getting started quickly, exploring what the HUD displays by default, understanding layout presets, and configuring common display options.

Sources: [README.md:1-179](), [CHANGELOG.md:1-30]()

---

