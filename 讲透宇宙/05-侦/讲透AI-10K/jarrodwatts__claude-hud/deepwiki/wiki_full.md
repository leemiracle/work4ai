# Page: Home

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.README.md](CLAUDE.README.md)
- [CLAUDE.md](CLAUDE.md)
- [RELEASING.md](RELEASING.md)
- [commands/setup.md](commands/setup.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [tests/setup-command.test.js](tests/setup-command.test.js)

</details>



This page provides detailed instructions for installing `claude-hud` as a statusline plugin in Claude Code. It covers prerequisites, the three-step installation process, configuration details, platform-specific workarounds, and verification procedures.

For information about using the HUD after installation, see [Quick Start Guide](). For development and local testing setup, see [Development Setup](). For technical details about how the plugin integrates with Claude Code's runtime, see [Plugin Lifecycle]().

---

## Purpose and Scope

This document covers the end-user installation workflow for `claude-hud`. The installation process consists of three commands executed within Claude Code, followed by automatic configuration of the statusline. While the plugin becomes active immediately on many platforms, a restart of Claude Code is recommended to ensure the new `statusLine` configuration is fully loaded [CLAUDE.README.md:28-29]().

**Sources:** [CLAUDE.README.md:1-88]()

---

## Prerequisites

The following requirements must be met before installation:

| Requirement | Minimum Version | Purpose |
|------------|----------------|---------|
| Claude Code | v1.0.80+ | Provides statusline API and plugin system [CLAUDE.README.md:114]() |
| Node.js | 18.0.0+ | Primary runtime for executing the plugin [package.json:29-31]() |
| Bun (alternative) | Latest | Supported on macOS/Linux for improved performance [commands/setup.md:125-128]() |

Verify your Claude Code installation with:

```bash
claude --version
```

**Sources:** [CLAUDE.README.md:113-117](), [package.json:29-31](), [commands/setup.md:125-128]()

---

## Installation Steps

### Diagram: Installation Command Flow

```mermaid
sequenceDiagram
    participant User
    participant ClaudeCode["Claude Code CLI"]
    participant Marketplace["Plugin Marketplace"]
    participant FileSystem["~/.claude/"]
    participant SettingsJSON["settings.json"]
    
    Note over User,SettingsJSON: Step 1: Register Marketplace
    User->>ClaudeCode: "/plugin marketplace add jarrodwatts/claude-hud"
    ClaudeCode->>Marketplace: Register marketplace URL
    Marketplace-->>ClaudeCode: Marketplace registered
    
    Note over User,SettingsJSON: Step 2: Install Plugin Files
    User->>ClaudeCode: "/plugin install claude-hud"
    ClaudeCode->>Marketplace: Fetch plugin files
    Marketplace->>FileSystem: Download to plugins/cache/
    FileSystem-->>ClaudeCode: Installation complete
    Note over FileSystem: Path: ~/.claude/plugins/cache/{marketplace_id}/claude-hud/{version}/
    
    Note over User,SettingsJSON: Step 3: Configure Statusline
    User->>ClaudeCode: "/claude-hud:setup"
    ClaudeCode->>SettingsJSON: Write statusLine configuration
    Note over SettingsJSON: Adds dynamic resolution command:<br/>bash -c 'cols=... export COLUMNS=... node ...'
    SettingsJSON-->>ClaudeCode: Configuration written
    ClaudeCode->>User: HUD active after reload/restart
```

**Sources:** [CLAUDE.README.md:8-29](), [commands/setup.md:98-180]()

---

### Step 1: Add Marketplace

Execute the following command in Claude Code:

```
/plugin marketplace add jarrodwatts/claude-hud
```

This registers the `claude-hud` marketplace repository. The marketplace metadata is defined in [.claude-plugin/marketplace.json:1-20](), identifying the owner and plugin source.

**Sources:** [CLAUDE.README.md:49-52](), [.claude-plugin/marketplace.json:1-20]()

---

### Step 2: Install Plugin

Execute the following command in Claude Code:

```
/plugin install claude-hud
```

#### Platform-Specific Notes
*   **Linux (EXDEV Error):** If `/tmp` is a separate filesystem (tmpfs), installation may fail with `EXDEV: cross-device link not permitted`. This typically affects older Claude Code versions. The workaround is to set `TMPDIR` before launching Claude Code [commands/setup.md:83-93]():
    ```bash
    mkdir -p ~/.cache/tmp && TMPDIR=~/.cache/tmp claude /plugin install claude-hud
    ```
*   **Ghost Installations:** If installation fails or the HUD doesn't appear, use the detection logic in [commands/setup.md:8-43]() to check for orphaned cache files or stale registry entries in `installed_plugins.json`. Cleanup commands are provided in [commands/setup.md:51-78]().

**Sources:** [CLAUDE.README.md:55-58](), [commands/setup.md:8-96]()

---

### Step 3: Configure Statusline

Execute the following command in Claude Code:

```
/claude-hud:setup
```

This command (defined in [commands/setup.md]()) detects your platform, shell, and available runtimes to generate a `statusLine` command for `~/.claude/settings.json`. 

*   **Windows:** Requires Node.js LTS [commands/setup.md:138-140]().
*   **macOS/Linux:** Prefers `bun` for performance, falling back to `node` [commands/setup.md:125-128]().

**Sources:** [CLAUDE.README.md:69-72](), [commands/setup.md:98-150]()

---

## Configuration Analysis

### Dynamic Path and Width Resolution

The setup command generates a complex shell string to handle versioning and terminal dimensions.

**Logic Breakdown:**
1.  **Version Selection:** Uses `ls -d` and `sort` to find the highest numeric version in the plugin cache [commands/setup.md:117-120]().
2.  **Width Detection:** Executes `stty size` to get terminal columns, exporting `COLUMNS` (minus 4 for Claude Code padding) so the HUD can calculate line wrapping [commands/setup.md:153-157]().
3.  **Environment Isolation:** When using `bun`, it adds `--env-file /dev/null` to prevent the HUD from accidentally loading the user's project `.env` files [commands/setup.md:159-162]().

**Sources:** [commands/setup.md:117-162]()

---

### Diagram: Configuration File Relationships

```mermaid
graph TB
    subgraph ClaudeConfigDir["~/.claude/ (or $CLAUDE_CONFIG_DIR)"]
        SettingsJSON["settings.json"]
        PluginRegistry["plugins/installed_plugins.json"]
        
        subgraph PluginCache["plugins/cache/{marketplace_id}/claude-hud/{version}/"]
            DistDir["dist/"]
            IndexJS["dist/index.js<br/>(Main Executable)"]
            SrcDir["src/index.ts<br/>(Bun Source)"]
            Manifest[".claude-plugin/plugin.json"]
        end
    end
    
    SettingsJSON -->|"statusLine.command"| IndexJS
    SettingsJSON -->|"statusLine.command"| SrcDir
    PluginRegistry -->|"tracks"| PluginCache
    Manifest -->|"defines"| PluginCache
    
    Note1["Setup detects Bun vs Node<br/>and sets path to src/ vs dist/"]
    SettingsJSON -.-> Note1
```

**Sources:** [commands/setup.md:117-150](), [CLAUDE.md:135-143]()

---

## Verification

After installation, reload plugins (`/reload-plugins`) and ideally restart Claude Code.

### Expected Initial Display
The HUD renders based on `RenderContext` data provided via stdin. A basic 2-line display is the default [CLAUDE.md:113-115]():

```
[Opus] │ my-project git:(main*)
Context █████░░░░░ 45% │ Usage ██░░░░░░░░ 25% (1h 30m / 5h)
```

**Sources:** [CLAUDE.md:113-115]()

---

## Runtime Invocation Pipeline

Claude Code invokes the configured command approximately every 300ms [CLAUDE.md:28]().

```mermaid
graph LR
    CC["Claude Code<br/>(Main Process)"]
    Stdin["stdin JSON<br/>(model, tokens, paths)"]
    HUD["claude-hud<br/>(Subprocess)"]
    Transcript["transcript.jsonl<br/>(tools, agents)"]
    Stdout["stdout ANSI<br/>(rendered lines)"]
    
    CC -->|"1. Spawns"| HUD
    CC -->|"2. Pipes"| Stdin
    Stdin --> HUD
    HUD -->|"3. Reads"| Transcript
    HUD -->|"4. Returns"| Stdout
    Stdout --> CC
```

**Sources:** [CLAUDE.md:23-32]()

---

## Troubleshooting

| Issue | Cause | Action |
|-------|-------|--------|
| `EXDEV` Error | Cross-device link on Linux | Set `TMPDIR` [commands/setup.md:83-93]() |
| No JS Runtime | Node.js missing on Windows | `winget install OpenJS.NodeJS.LTS` [commands/setup.md:138-140]() |
| Ghost Install | Orphaned cache/registry | Run cleanup commands in [commands/setup.md:51-78]() |
| `stty size` failure | Terminal issues | The setup command silences `stty size` errors [tests/setup-command.test.js:5-9](). The HUD will fall back to a default width. |

**Sources:** [commands/setup.md:8-94](), [tests/setup-command.test.js:5-9]()

---

## Updates

Updates are handled via `/plugin update claude-hud`. Because the `statusLine` command uses dynamic version resolution (`ls -d ... | sort ... | tail -1`), the HUD automatically switches to the new version on the next Claude Code start without re-running setup [commands/setup.md:117-120](), [CLAUDE.md:141-143]().

**Sources:** [commands/setup.md:117-120](), [CLAUDE.md:141-143]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [commands/configure.md](commands/configure.md)
- [src/config.ts](src/config.ts)
- [tests/config.test.js](tests/config.test.js)
- [tests/render.test.js](tests/render.test.js)

</details>



This page provides a technical overview of what `claude-hud` displays, how its execution pipeline processes input, and common usage patterns for monitoring Claude Code sessions. For initial installation instructions, see [Installation and Setup](1.1). For comprehensive architecture details, see [Architecture](2).

**Scope**: This page covers the HUD display formats (compact vs expanded layouts), component breakdown, context health calculation, activity tracking, and configuration options.

---

## 1. What the HUD Displays

The HUD renders real-time status information below your input in Claude Code [README.md:3](). Depending on the configured `lineLayout` in `src/config.ts`, it operates in either `compact` (single line) or `expanded` (multi-line) mode [src/config.ts:15-16]().

**Default (2-Line Expanded) Layout**:
```
[Opus] │ my-project git:(main*)
Context █████░░░░░ 45% │ Usage ██░░░░░░░░ 25% (1h 30m / 5h)
```
[README.md:96-100]()

**Optional Activity Lines**:
```
◐ Edit: auth.ts | ✓ Read ×3 | ✓ Grep ×2        ← Tools activity
◐ explore [haiku]: Finding auth code (2m 15s)    ← Agent status
▸ Fix authentication bug (2/5)                   ← Todo progress
```
[README.md:104-109]()

The diagram below maps user-facing HUD elements to their corresponding code implementation entities.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ModelDisp["Model Badge [Opus]"]
        ContextDisp["Context Health Bar"]
        ToolDisp["Tools Activity ◐ Edit"]
        AgentDisp["Agent Status ◐ explore"]
    end

    subgraph "CodeEntitySpace"
        SessionLine["renderSessionLine()<br/>src/render/session-line.ts"]
        UsageLine["renderUsageLine()<br/>src/render/lines/usage.ts"]
        ToolsLine["renderToolsLine()<br/>src/render/tools-line.ts"]
        AgentsLine["renderAgentsLine()<br/>src/render/agents-line.ts"]
    end

    ModelDisp --> SessionLine
    ContextDisp --> UsageLine
    ToolDisp --> ToolsLine
    AgentDisp --> AgentsLine
```

**Sources**: [README.md:82-110](), [src/config.ts:15-18](), [tests/render.test.js:11-20]()

---

## 2. Data Flow and Invocation Pipeline

Claude Code invokes the plugin via its native statusline API [README.md:113-115]() approximately every 300ms [README.md:116-128](). The plugin ingests JSON data via `stdin` and parses append-only transcripts to construct the `RenderContext`.

```mermaid
graph LR
    subgraph "ClaudeCodeEnvironment"
        Stdin["stdin JSON Stream"]
        Transcript["transcript.jsonl"]
    end

    subgraph "PluginRuntime"
        Index["src/index.ts"]
        Render["render()<br/>src/render/index.ts"]
        Ctx["RenderContext"]
    end

    Stdin -->|"Pipes JSON"| Index
    Transcript -->|"Parsed by"| Index
    Index --> Ctx
    Ctx --> Render
    Render -->|"stdout"| Stdin
```

**Sources**: [README.md:113-128](), [tests/render.test.js:103-113](), [src/config.ts:1-10]()

---

## 3. Identity, Project, and Session Line

The first line of the HUD (rendered via `renderIdentityLine` and session renderers) consolidates core session identifiers [tests/render.test.js:11-21]().

### Component Breakdown

| Component | Code Reference | Description |
|-----------|----------------|-------------|
| `[Opus]` | `display.showModel` [src/config.ts:192-192]() | Active model name from the `stdin` payload [tests/render.test.js:48-49](). |
| `my-project` | `pathLevels` [src/config.ts:54-54]() | Project directory name configured at depth levels 1–3 or `full` [src/config.ts:54-54](). |
| `git:(main*)` | `gitStatus.enabled` [src/config.ts:177-177]() | Version control branch and dirty state indicator [tests/render.test.js:73-73](). |

**Sources**: [tests/render.test.js:11-26](), [src/config.ts:54-75](), [src/config.ts:177-195]()

---

## 4. Context Health and Usage Tracking

Context window consumption and quota limits are evaluated continuously to provide visual warnings.

```mermaid
graph TD
    subgraph "ThresholdEvaluation"
        Check["getContextPercent()"]
        Green["getContextColor() -> GREEN<br/>(< warningThreshold)"]
        Yellow["getContextColor() -> YELLOW<br/>(>= warningThreshold)"]
        Red["getContextColor() -> RED<br/>(>= criticalThreshold)"]
    end

    Check --> Green
    Check --> Yellow
    Check --> Red
```

- **Autocompact Buffer**: Calculates buffered usage percentages using `AUTOCOMPACT_BUFFER_PERCENT` to anticipate Claude Code cleanup cycles [tests/render.test.js:160-168]().
- **Token Breakdown**: Automatically appends detailed input and cache token statistics when usage crosses critical limits [tests/render.test.js:160-168]().

**Sources**: [tests/render.test.js:27-28](), [tests/render.test.js:160-168](), [src/render/colors.ts:1-20]()

---

## 5. Activity Lines (Tools, Agents, and Todos)

Dynamic activity lines reflect real-time execution states parsed from session transcripts.

- **Tools (`renderToolsLine`)**: Displays running tools with a spinner (`◐`) and completed tools with checkmarks (`✓`) and execution counters [tests/render.test.js:15-15]().
- **Agents (`renderAgentsLine`)**: Renders subagent execution states, target models, and active durations [tests/render.test.js:12-17]().
- **Todos (`renderTodosLine`)**: Tracks active task progress ratios and status descriptors [tests/render.test.js:18-18]().

**Sources**: [tests/render.test.js:11-25](), [src/config.ts:128-142]()

---

## 6. Basic Usage Patterns and Common Options

### Presets and Configuration
Users can configure the HUD interactively via `/claude-hud:configure` [README.md:130-136]() or by editing `~/.claude/plugins/claude-hud/config.json` directly [README.md:155-161]().

- **Full Preset**: Enables all telemetry elements (tools, agents, todos, git status, usage, duration) [README.md:148-150]().
- **Essential Preset**: Restricts output to activity lines and version control status [README.md:149-150]().
- **Minimal Preset**: Displays core telemetry only (model badge and context bar) [README.md:150-150]().

**Sources**: [README.md:130-179](), [commands/configure.md:42-126]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.README.md](CLAUDE.README.md)
- [CLAUDE.md](CLAUDE.md)
- [commands/setup.md](commands/setup.md)
- [src/index.ts](src/index.ts)
- [tests/index.test.js](tests/index.test.js)
- [tests/setup-command.test.js](tests/setup-command.test.js)

</details>



## Purpose and Scope

This document describes the high-level system architecture of `claude-hud`, explaining how the plugin integrates with Claude Code and how data flows through the system. It focuses on the overall structural design, major components, and integration patterns.

For detailed information about specific subsystems:
- Plugin invocation and lifecycle mechanics: see [Plugin Lifecycle](#2.1)
- Detailed data flow and transformation logic: see [Data Flow Pipeline](#2.2)
- The central data aggregation structure: see [RenderContext](#2.3)
- Input data sources and parsers: see [Data Sources](#3)
- Output rendering system: see [Rendering System](#4)

**Sources:** [CLAUDE.README.md:109-122](), [CLAUDE.md:19-33]()

---

## System Overview

`claude-hud` operates as a **statusline plugin** within the Claude Code environment. Claude Code invokes the plugin approximately every 300 milliseconds, providing input via `stdin` and displaying the plugin's `stdout` output in the terminal's statusline area.

### High-Level System Integration
```mermaid
graph TB
    CC["Claude Code Host Environment"]
    Plugin["claude-hud Process<br/>node dist/index.js"]
    Terminal["Terminal Statusline Display"]
    
    FS_Transcript["File System<br/>transcript.jsonl"]
    FS_Config["File System<br/>~/.claude/settings.json<br/>{cwd}/CLAUDE.md"]
    
    CC -->|"Spawns ~300ms<br/>Pipes JSON to stdin"| Plugin
    Plugin -->|"Reads"| FS_Transcript
    Plugin -->|"Scans"| FS_Config
    Plugin -->|"Writes to stdout"| CC
    CC -->|"Displays"| Terminal
    
    CC -.->|"Writes events"| FS_Transcript
```

**Integration Pattern**: The plugin follows a **stateless request-response model**. Each invocation is independent, with no state carried between executions. All required data is re-read from external sources on every invocation.

**Sources:** [CLAUDE.README.md:109-122](), [CLAUDE.md:28-32]()

---

## Three-Phase Architecture

The plugin's execution follows a strict three-phase pipeline on every invocation managed by the `main` function in [src/index.ts:81-262]().

### Phase 1: Data Acquisition

Three independent data sources are read to populate the system state:

| Data Source | Purpose | Functions | File Location |
|------------|---------|-----------|---------------|
| **stdin JSON** | Model info, context usage, rate limits | `readStdin()` | [src/stdin.ts]() |
| **Transcript JSONL** | Tool usage, agent activity, todo items | `parseTranscript()` | [src/transcript.ts]() |
| **Config Files** | CLAUDE.md, rules, MCPs, hooks counts | `countConfigs()` | [src/config-reader.ts]() |

```mermaid
graph LR
    subgraph "Phase 1: Data Acquisition"
        Stdin["stdin JSON<br/>(Claude Code Pipe)"]
        Transcript["transcript.jsonl<br/>(JSONL File)"]
        Configs["Config Files<br/>(Project & User)"]
        
        Parser1["readStdin()<br/>src/stdin.ts"]
        Parser2["parseTranscript()<br/>src/transcript.ts"]
        Parser3["countConfigs()<br/>src/config-reader.ts"]
        
        Stdin --> Parser1
        Transcript --> Parser2
        Configs --> Parser3
        
        Parser1 --> Output1["StdinData"]
        Parser2 --> Output2["TranscriptData"]
        Parser3 --> Output3["ConfigCounts"]
    end
```

**Sources:** [src/index.ts:111-136](), [CLAUDE.md:34-59](), [CLAUDE.README.md:124-150]()

### Phase 2: Processing

All acquired data is aggregated into a single unified `RenderContext` data structure. This phase also handles supplemental data like Git status, memory usage, and effort level resolution.

```mermaid
graph TB
    StdinData["StdinData<br/>model, context_window,<br/>rate_limits, cwd"]
    TranscriptData["TranscriptData<br/>tools[], agents[],<br/>todos[], sessionStart"]
    
    Aggregator["main()<br/>src/index.ts:111-259"]
    
    Effort["resolveEffortLevel()<br/>src/effort.ts"]
    Mem["getMemoryUsage()<br/>src/memory.ts"]
    
    RC["RenderContext<br/>src/types.ts:122-139"]
    
    StdinData --> Aggregator
    TranscriptData --> Aggregator
    Effort --> Aggregator
    Mem --> Aggregator
    Aggregator --> RC
```

The `RenderContext` interface serves as the single source of truth for all rendering operations.

**Sources:** [src/index.ts:111-259](), [src/types.ts:16-17](), [src/index.ts:12](), [src/index.ts:10]()

### Phase 3: Rendering

The rendering coordinator conditionally generates output lines based on the configuration and data availability.

```mermaid
graph TB
    RC["RenderContext"]
    Coordinator["render()<br/>src/render/index.ts"]
    
    L1["Session Line<br/>session-line.ts"]
    L2["Tools Line<br/>tools-line.ts"]
    L3["Agents Line<br/>agents-line.ts"]
    L4["Todos Line<br/>todos-line.ts"]
    
    RC --> Coordinator
    Coordinator -->|"Always"| L1
    Coordinator -->|"If showTools"| L2
    Coordinator -->|"If showAgents"| L3
    Coordinator -->|"If showTodos"| L4
    
    L1 --> Output["stdout<br/>Multi-line ANSI Output"]
    L2 --> Output
    L3 --> Output
    L4 --> Output
```

**Conditional Rendering Logic**: Only the session info line is typically always rendered. Additional lines appear based on user configuration and the presence of active tools, agents, or todos.

**Sources:** [src/index.ts:41](), [CLAUDE.md:111-122]()

---

## Component Architecture

The codebase is organized into distinct functional modules:

```mermaid
graph TB
    subgraph "Entry Point"
        Index["src/index.ts<br/>main()"]
    end
    
    subgraph "Data Acquisition"
        Stdin["src/stdin.ts<br/>readStdin()"]
        Transcript["src/transcript.ts<br/>parseTranscript()"]
        ConfigReader["src/config-reader.ts<br/>countConfigs()"]
        Git["src/git.ts<br/>getGitStatus()"]
    end
    
    subgraph "Data Model"
        Types["src/types.ts<br/>RenderContext<br/>StdinData<br/>TranscriptData"]
    end
    
    subgraph "Rendering"
        RenderIndex["src/render/index.ts<br/>render()"]
        Lines["src/render/lines/*.ts<br/>Line-specific logic"]
        Colors["src/render/colors.ts<br/>ANSI helpers"]
    end
    
    Index --> Stdin
    Index --> Transcript
    Index --> ConfigReader
    Index --> RenderIndex
    
    Stdin --> Types
    Transcript --> Types
    RenderIndex --> Lines
    Lines --> Colors
```

### Module Responsibilities

| Module | Responsibilities |
|--------|------------------|
| **src/index.ts** | Entry point, orchestrates data flow, handles dependency injection [src/index.ts:81-109]() |
| **src/stdin.ts** | Parses JSON from Claude Code `stdin`, extracts model and context [src/index.ts:1]() |
| **src/transcript.ts** | Parses JSONL transcript file, tracks tool lifecycle and agent status [src/index.ts:2]() |
| **src/config-reader.ts** | Discovers and counts CLAUDE.md, rules, MCP servers, and hooks [src/index.ts:4]() |
| **src/types.ts** | Central repository for TypeScript interfaces and data shapes [src/index.ts:16-18]() |
| **src/render/index.ts** | Main render coordinator; manages multi-line output assembly [src/index.ts:3]() |

**Sources:** [src/index.ts:1-15]()

---

## Integration Patterns

### Invocation Model

Claude Code spawns `claude-hud` as a child process. The command configured in `settings.json` (usually via `/claude-hud:setup`) points to the plugin entry point.

```mermaid
sequenceDiagram
    participant CC as Claude Code
    participant HUD as claude-hud (Node/Bun)
    
    Note over CC: Every ~300ms
    CC->>HUD: Spawn Process
    CC->>HUD: Pipe StdinData (JSON)
    HUD->>HUD: main() Execution
    HUD->>HUD: Render output lines
    HUD->>CC: Write Stdout (ANSI)
    HUD-->>CC: Process Exit
```

**Sources:** [CLAUDE.README.md:109-122](), [commands/setup.md:151-161]()

### Data Exchange Protocol

**Input (stdin)**: A JSON object containing `model`, `context_window`, `rate_limits`, and `transcript_path` [src/types.ts:4-46]().

**Output (stdout)**: Plain text with ANSI escape codes. Each line is separated by a newline character. Claude Code captures this output and renders it as the statusline.

**Sources:** [src/index.ts:41](), [src/types.ts:122-139]()

---

## Architectural Characteristics

### Stateless Operation
The plugin maintains **no state** between invocations. Each execution reads all data fresh from the environment. This ensures that the HUD is always in sync with the current file system and Claude Code state without needing complex cache invalidation.

**Sources:** [CLAUDE.README.md:110-113](), [CLAUDE.md:28-32]()

### Performance Considerations
Because the plugin runs every ~300ms, performance is critical. 
- **Transcript Parsing**: The plugin uses a line-by-line JSONL parser to avoid loading large transcript files into memory [src/index.ts:127]().
- **Config Caching**: Configuration counts are gathered efficiently from the `cwd` and parent directories [src/index.ts:134-135]().
- **Runtime Choice**: On macOS/Linux, `bun` is preferred over `node` for faster startup times [commands/setup.md:120-123]().

**Sources:** [commands/setup.md:119-127](), [src/index.ts:127](), [src/index.ts:134-135]()

### Error Handling
The system is designed to be resilient. If `stdin` is unavailable (e.g., during setup verification), the plugin displays an initialization message rather than crashing [src/index.ts:114-124](). Errors in individual data sources (like a missing transcript file) are caught locally to allow the rest of the HUD to render [tests/index.test.js:128-139]().

**Sources:** [src/index.ts:114-124](), [tests/index.test.js:128-139]()

---

# Page: Plugin Lifecycle

# Plugin Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/index.d.ts](dist/index.d.ts)
- [dist/index.d.ts.map](dist/index.d.ts.map)
- [dist/index.js](dist/index.js)
- [dist/index.js.map](dist/index.js.map)
- [src/debug.ts](src/debug.ts)
- [src/index.ts](src/index.ts)
- [tests/env-disable.test.js](tests/env-disable.test.js)
- [tests/index.test.js](tests/index.test.js)

</details>



## Purpose and Scope

This document details the execution lifecycle of the `claude-hud` plugin, starting from its invocation by Claude Code through its event-driven refresh loop. It covers the entrypoint implementation in `src/index.ts` (`main()` and compiled artifacts in `dist/index.js`), environment-based disabling via `CLAUDE_HUD_DISABLE`, debug mode control via `src/debug.ts`, version control resolution (`resolveVcsStatus`), and error handling boundaries.

---

## Invocation and Entrypoint

Claude Code invokes the plugin periodically (approximately every 300ms) by spawning a Node.js or Bun process that executes the compiled entrypoint (`dist/index.js`), which maps back to `src/index.ts` [src/index.ts:81-109](). Each invocation is a stateless, independent execution cycle that reads session data from standard input (`stdin`) and prints rendered status lines to standard output (`stdout`).

**Diagram: Runtime Invocation & Code Entity Flow**

This diagram bridges natural language execution concepts to the exact functions and types defined in `src/index.ts`.

```mermaid
graph TB
    subgraph "Host Environment"
        CC["Claude Code Host"]
        API["statusLine API"]
    end

    subgraph "Process Boundary"
        Entry["dist/index.js Entrypoint"]
        Main["main(overrides) [src/index.ts:81-180]"]
    end

    subgraph "Dependency Injection & Resolution"
        Deps["MainDeps Interface [src/index.ts:24-44]"]
        Stdin["readStdin() [src/stdin.ts]"]
        Trans["parseTranscript() [src/transcript.ts]"]
        Conf["countConfigs() [src/config-reader.ts]"]
        VCS["resolveVcsStatus() [src/index.ts:65-79]"]
    end

    subgraph "Rendering Stage"
        Ctx["RenderContext [src/types.ts]"]
        Render["render() [src/render/index.ts]"]
    end

    CC -->|"Spawn + Pipe Stdin JSON"| Entry
    Entry --> Main
    Main --> Deps
    Main --> Stdin
    Stdin -->|"StdinData"| Main
    Main --> Trans
    Main --> Conf
    Main --> VCS
    Trans -->|"TranscriptData"| Ctx
    VCS -->|"GitStatus / JjStatus"| Ctx
    Main --> Ctx
    Ctx --> Render
    Render -->|"ANSI Escape Sequences"| API
    API --> CC
```

Sources: [src/index.ts:24-180](), [src/types.ts]()

---

## Environment-Based Disabling and Debug Mode

### Disabling the HUD

Users can bypass the HUD for a specific session without modifying their `settings.json` statusline configuration by setting the `CLAUDE_HUD_DISABLE` environment variable [src/index.ts:46-59]().

The function `isHudDisabled(env)` checks this variable [src/index.ts:53-59]()):
*   Unset or empty string returns `false` (HUD enabled) [src/index.ts:55-57]().
*   Explicit negative values (`0`, `false`, `off`, `no`, case-insensitive) return `false` [src/index.ts:58]().
*   Any affirmative value (`1`, `true`, `yes`, `on`, whitespace-padded variants) returns `true`, causing `main()` to exit immediately without reading `stdin` or executing subprocesses [src/index.ts:82-86](), [tests/env-disable.test.js:14-47]().

### Debug Mode Logging

Namespaced diagnostic logging is governed by `src/debug.ts`. When `DEBUG=claude-hud` or `DEBUG=*` is present in `process.env`, `createDebug(namespace)` returns a logger that writes prefixed error messages to `console.error` [src/debug.ts:4-16]().

**Diagram: Environment Flag Evaluation Flow**

```mermaid
sequenceDiagram
    participant Process as "Node Process"
    participant Main as "main() [src/index.ts:81]"
    participant Check as "isHudDisabled() [src/index.ts:53]"
    participant Debug as "createDebug() [src/debug.ts:10]"

    Process->>Main: Invoke entrypoint
    Main->>Check: Evaluate CLAUde_HUD_DISABLE
    alt Affirmative Value (e.g. "1", "true")
        Check-->>Main: true
        Main->>Process: Exit 0 (Print Nothing)
    else Negative or Unset (e.g. "0", "")
        Check-->>Main: false
        Main->>Debug: Initialize logger if DEBUG=*
        Main->>Main: Proceed with readStdin()
    end
```

Sources: [src/index.ts:53-86](), [src/debug.ts:4-16](), [tests/env-disable.test.js:14-65]()

---

## Runtime Execution Flow (`main()`)

The `main()` function handles dependency wiring through the `MainDeps` type, allowing unit tests to inject stubs for file system operations, processes, and time [src/index.ts:24-109]().

### Execution Steps in `main()`

1.  **Check Disable Flag**: Invokes `isHudDisabled()` [src/index.ts:82]().
2.  **Stdin Ingestion**: Calls `deps.readStdin()` [src/index.ts:112](). If `stdin` is null (such as during setup verification), it prints a locale-aware initialization message and returns [src/index.ts:114-124]().
3.  **Transcript Parsing & Context Fallback**: Parses the JSONL transcript via `deps.parseTranscript(transcriptPath)` and applies token window fallbacks via `deps.applyContextWindowFallback(...)` [src/index.ts:126-132]().
4.  **Configuration & VCS Discovery**: Counts project configuration files using `deps.countConfigs(stdin.cwd)` [src/index.ts:134-135](), loads user settings via `deps.loadConfig()` [src/index.ts:137](), and resolves version control status via `resolveVcsStatus()` [src/index.ts:139]().
5.  **Usage & Memory Resolution**: Resolves rate limits from `stdin` or external snapshots [src/index.ts:141-179]() and fetches optional metrics like auth info [dist/index.js:151](), effort levels [dist/index.js:145](), and memory usage [dist/index.js:148]().
6.  **Rendering**: Passes the aggregated `RenderContext` to `deps.render(ctx)` [dist/index.js:203]().

### Version Control Resolution (`resolveVcsStatus`)

The function `resolveVcsStatus()` determines whether to query Jujutsu (`jj`) or Git [src/index.ts:65-79]():
*   If `config.jjStatus.enabled` is true and `deps.isJjRepo(cwd)` detects a `.jj` marker, it attempts `deps.getJjStatus(cwd)` [src/index.ts:71-74]().
*   If Jujutsu checks fail or are disabled, it falls back to `deps.getGitStatus(cwd)` when `config.gitStatus.enabled` is true [src/index.ts:75-77]().

Sources: [src/index.ts:24-180](), [tests/index.test.js:128-210]()

---

## Plugin Manifests and Caching Strategy

The plugin relies on caching layers to ensure low latency across frequent event-driven statusline updates:
*   **Transcript Caching**: `parseTranscript` uses line-offset indexing and version-tagged caches to avoid re-parsing unchanged JSONL transcript segments [src/transcript.ts]().
*   **Context and Auth Caching**: Secure local caches store rate limit snapshots and derived authentication tokens to minimize disk I/O and external network calls.
*   **Package Layout**: Compiled artifacts reside in `dist/index.js`, referenced directly by Claude Code's plugin manager and dynamic shell wrappers [commands/setup.md:153-163]().

Sources: [src/index.ts](), [commands/setup.md:153-163]()

---

## Error Isolation and Exception Boundaries

To prevent statusline crashes from disrupting the user's terminal experience, `main()` wraps its core logic in a `try...catch` block [src/index.ts:111-180]().

If any dependency throws an exception, it is caught and formatted as an error message prefixed with `[claude-hud] Error:` and printed to `stdout` [src/index.ts:180-185](), [tests/index.test.js:128-152](). Non-Error throws are normalized to `"Unknown error"` [tests/index.test.js:141-152]().

Sources: [src/index.ts:111-180](), [tests/index.test.js:128-152]()

---

# Page: Data Flow Pipeline

# Data Flow Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/index.ts](src/index.ts)
- [src/render/index.ts](src/render/index.ts)
- [src/render/lines/index.ts](src/render/lines/index.ts)
- [src/render/width.ts](src/render/width.ts)
- [src/utils/terminal.ts](src/utils/terminal.ts)
- [tests/index.test.js](tests/index.test.js)
- [tests/render-width.test.js](tests/render-width.test.js)
- [tests/terminal.test.js](tests/terminal.test.js)

</details>



## Purpose and Scope

This document details the end-to-end data flow pipeline in `claude-hud`, tracing execution from external inputs (`stdin`, transcript JSONL logs, Git/Jujutsu version control, configuration files, and usage snapshots) through ingestion and aggregation (`RenderContext`), concluding with terminal-width-aware rendering via `src/index.ts` [src/index.ts:81-180]() and `src/render/index.ts` [src/render/index.ts:1-214](). 

The pipeline operates statelessly on a ~300ms event-driven invocation cycle, executing fresh data acquisition and rendering on each tick unless disabled by environment flags [src/index.ts:53-86]().

Sources: [src/index.ts:53-180](), [src/render/index.ts:1-214]()

---

## Pipeline Architecture Overview

The execution flow within `main()` follows a strict sequential pipeline divided into acquisition, transformation, aggregation, and rendering phases.

### Diagram: End-to-End Pipeline & Code Entity Mapping

```mermaid
graph TD
    subgraph "Invocation Layer"
        CC["Claude Code Process"]
        Main["main(overrides)<br/>src/index.ts:81"]
        CheckDisable["isHudDisabled()<br/>src/index.ts:53"]
    end

    subgraph "Acquisition Layer"
        Stdin["readStdin()<br/>src/index.ts:112"]
        Transcript["parseTranscript()<br/>src/index.ts:127"]
        Configs["countConfigs()<br/>src/index.ts:134"]
        ConfigLoad["loadConfig()<br/>src/index.ts:137"]
        Vcs["resolveVcsStatus()<br/>src/index.ts:65"]
        Usage["getUsageFromStdin / External<br/>src/index.ts:144"]
    end

    subgraph "Aggregation & Fallback Layer"
        Fallback["applyContextWindowFallback()<br/>src/index.ts:129"]
        Context["RenderContext Construction"]
    end

    subgraph "Rendering Layer"
        RenderEngine["render(ctx)<br/>src/render/index.ts"]
        WidthCheck["getTerminalWidth()<br/>src/utils/terminal.ts:19"]
        Truncate["truncateToWidth()<br/>src/render/index.ts:183"]
        Output["console.log()<br/>stdout"]
    end

    CC -->|"Spawns ~300ms"| Main
    Main --> CheckDisable
    CheckDisable -->|"Enabled"| Stdin
    Stdin --> Transcript
    Stdin --> Configs
    Stdin --> ConfigLoad
    ConfigLoad --> Vcs
    Stdin --> Usage
    
    Transcript --> Fallback
    Fallback --> Context
    Configs --> Context
    Vcs --> Context
    Usage --> Context
    ConfigLoad --> Context

    Context --> RenderEngine
    RenderEngine --> WidthCheck
    WidthCheck --> Truncate
    Truncate --> Output
```

Sources: [src/index.ts:53-180](), [src/render/index.ts:1-214](), [src/utils/terminal.ts:19-47]()

---

## Data Acquisition & Source Resolution

The acquisition phase fetches raw state from standard input, file systems, and version control repositories. 

### Stdin and VCS Resolution

1. **Stdin Ingestion**: `readStdin()` parses incoming JSON payloads containing model metadata, context window usage, and the session `transcript_path` [src/index.ts:112-126](). If stdin is absent (e.g., during setup verification), `main()` falls back to initialization prompts [src/index.ts:114-124]().
2. **VCS Status Resolution**: `resolveVcsStatus()` evaluates whether to query Jujutsu (`isJjRepo` and `config.jjStatus.enabled`) or fall back to Git (`config.gitStatus.enabled`) based on working directory markers [src/index.ts:65-79]().
3. **Usage Data Merging**: Usage statistics are read via `getUsageFromStdin()` and optionally synchronized with external usage snapshots (`getUsageFromExternalSnapshot` / `writeExternalUsageSnapshot`) to populate weekly limits and model-scoped windows [src/index.ts:141-179]().

### Diagram: VCS & Stdin Resolution Flow

```mermaid
graph TD
    Start["main()<br/>src/index.ts:81"]
    ReadStdin["readStdin()<br/>src/index.ts:112"]
    HasStdin{"stdin valid?"}
    ResolveVcs["resolveVcsStatus()<br/>src/index.ts:65"]
    CheckJj{"config.jjStatus.enabled<br/>&& isJjRepo(cwd)"}
    GetJj["getJjStatus(cwd)<br/>src/jj.ts"]
    CheckGit{"config.gitStatus.enabled"}
    GetGit["getGitStatus(cwd)<br/>src/git.ts"]
    ReadUsage["getUsageFromStdin()<br/>src/index.ts:144"]

    Start --> ReadStdin
    ReadStdin --> HasStdin
    HasStdin -->|"Yes"| ResolveVcs
    HasStdin -->|"No"| InitMode["Setup / Init Logging"]
    
    ResolveVcs --> CheckJj
    CheckJj -->|"Yes"| GetJj
    CheckJj -->|"No"| CheckGit
    GetJj --> ReadUsage
    
    CheckGit -->|"Yes"| GetGit
    CheckGit -->|"No"| ReadUsage
    GetGit --> ReadUsage
```

Sources: [src/index.ts:53-180](), [src/git.ts](), [src/jj.ts]()

---

## Aggregation and Context Assembly

Once all individual asynchronous sources resolve, their outputs are consolidated.

1. **Context Window Fallback**: `applyContextWindowFallback()` validates and corrects token consumption values against known model limitations and compaction boundaries retrieved from the transcript parser [src/index.ts:129-132]().
2. **Configuration Counting**: `countConfigs()` scans the workspace directory (`cwd`) for `CLAUDE.md`, rules, hooks, and MCP servers [src/index.ts:134-135]().
3. **Context Assembly**: All variables (`stdin`, `transcript`, config counts, `gitStatus`, `usageData`, session duration, etc.) are structured into the `RenderContext` object passed directly into the rendering subsystem [src/index.ts:181-262]().

Sources: [src/index.ts:129-180](), [src/config-reader.ts]()

---

## Rendering and Output Safeguards

The rendering system formats the aggregated `RenderContext` into a set of visual lines, adapting dynamically to terminal constraints and multi-byte character sets.

### Terminal Width and Cell Measurement

- **Width Discovery**: `getTerminalWidth()` determines the available column count by inspecting `process.stdout.columns`, `process.stderr.columns`, and the `COLUMNS` environment variable with safety clamping [src/utils/terminal.ts:19-34]().
- **Adaptive Bars**: `getAdaptiveBarWidth()` scales progress bar widths based on terminal column thresholds (wide $\ge 100$, medium $60-99$, narrow $<60$) [src/utils/terminal.ts:38-47]().
- **CJK and Ambiguous Widths**: `isCjkAmbiguousWide()` and `codePointCellWidth()` ensure East Asian ambiguous-width symbols (such as box-drawing characters and HUD glyphs) are correctly calculated as 2 cell units when running in CJK locales [src/render/width.ts:9-58]().

### Truncation and Hyperlink Safety

- **String Truncation**: `truncateToWidth()` slices lines to fit within terminal bounds while maintaining ANSI escape sequences and appending ellipses (`...`) when necessary [src/render/index.ts:183-194]().
- **Hyperlink Protection**: `closeOpenHyperlink()` inspects truncated substrings for unclosed OSC 8 hyperlinks (`\x1b]8;;url\x1b\\`), injecting an explicit close sequence before the truncation ellipsis to prevent terminal underline bleeding [src/render/index.ts:163-181]().

Sources: [src/render/index.ts:1-214](), [src/utils/terminal.ts:1-47](), [src/render/width.ts:1-58]()

---

# Page: RenderContext

# RenderContext

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/transcript.d.ts.map](dist/transcript.d.ts.map)
- [dist/transcript.js](dist/transcript.js)
- [dist/transcript.js.map](dist/transcript.js.map)
- [dist/types.d.ts](dist/types.d.ts)
- [dist/types.d.ts.map](dist/types.d.ts.map)
- [dist/types.js.map](dist/types.js.map)
- [src/transcript.ts](src/transcript.ts)
- [src/types.ts](src/types.ts)
- [tests/core.test.js](tests/core.test.js)

</details>



## Purpose and Scope

`RenderContext` is the central data aggregation structure in claude-hud. It serves as the single source of truth for all rendering operations by consolidating data from diverse sources: stdin JSON, transcript JSONL files, configuration files, git status, and system memory. This page documents the structure, construction, and usage of `RenderContext`.

For information about the data sources that feed into `RenderContext`, see [Data Sources](#3). For details on how renderers consume `RenderContext`, see [Rendering System](#4).

Sources: [src/types.ts:162-180](), [dist/types.d.ts:162-180]()

---

## Interface Definition

`RenderContext` is defined in [src/types.ts:162-180]() as a TypeScript interface. It has evolved into a comprehensive snapshot of the session state, incorporating authentication info, config metrics, and runtime flags:

```typescript
export interface RenderContext {
  stdin: StdinData;
  transcript: TranscriptData;
  claudeMdCount: number;
  rulesCount: number;
  mcpCount: number;
  hooksCount: number;
  sessionDuration: string;
  gitStatus: GitStatus | null;
  usageData: UsageData | null;
  memoryUsage: MemoryInfo | null;
  config: HudConfig;
  extraLabel: string | null;
  outputStyle?: string;
  claudeCodeVersion?: string;
  effortLevel?: string;
  effortSymbol?: string;
  authInfo?: AuthInfo | null;
}
```

Sources: [src/types.ts:162-180](), [dist/types.d.ts:162-180]()

---

## RenderContext as Central Hub

The following diagram illustrates how `RenderContext` bridges data sources (`readStdin`, `parseTranscript`, `countConfigs`, `getGitStatus`, `getUsageFromStdin`, `getMemoryUsage`) to rendering functions like `renderSessionLine` and `renderToolsLine`:

```mermaid
graph TB
    subgraph "DataSources" ["Data Sources"]
        "StdinData" ["StdinData<br/>(readStdin src/stdin.ts)"]
        "TranscriptData" ["TranscriptData<br/>(parseTranscript src/transcript.ts)"]
        "ConfigCounts" ["ConfigCounts<br/>(countConfigs src/config-reader.ts)"]
        "GitStatus" ["GitStatus<br/>(getGitStatus src/git.ts)"]
        "UsageData" ["UsageData<br/>(getUsageFromStdin src/stdin.ts)"]
        "MemoryInfo" ["MemoryInfo<br/>(getMemoryUsage src/memory.ts)"]
    end
    
    subgraph "Aggregation" ["Aggregation Layer"]
        "RenderContext" ["RenderContext<br/>━━━━━━━━━━━━<br/>stdin: StdinData<br/>transcript: TranscriptData<br/>gitStatus: GitStatus<br/>usageData: UsageData<br/>config: HudConfig<br/>authInfo: AuthInfo"]
    end
    
    subgraph "Renderers" ["Rendering Components"]
        "SessionLine" ["renderSessionLine<br/>src/render/session-line.ts"]
        "ToolsLine" ["renderToolsLine<br/>src/render/tools-line.ts"]
        "AgentsLine" ["renderAgentsLine<br/>src/render/agents-line.ts"]
        "TodosLine" ["renderTodosLine<br/>src/render/todos-line.ts"]
        "MemoryLine" ["renderMemoryLine<br/>src/render/memory-line.ts"]
    end
    
    "StdinData" --> "RenderContext"
    "TranscriptData" --> "RenderContext"
    "ConfigCounts" --> "RenderContext"
    "GitStatus" --> "RenderContext"
    "UsageData" --> "RenderContext"
    "MemoryInfo" --> "RenderContext"
    
    "RenderContext" --> "SessionLine"
    "RenderContext" --> "ToolsLine"
    "RenderContext" --> "AgentsLine"
    "RenderContext" --> "TodosLine"
    "RenderContext" --> "MemoryLine"
```

Sources: [src/types.ts:162-180](), [src/index.ts:116-133](), [src/render/session-line.ts:19]()

---

## Construction Pipeline

`RenderContext` is constructed in the `main` function [src/index.ts:116-133](). The construction follows a strict sequence where all asynchronous data sources are gathered before creating the context object:

```mermaid
sequenceDiagram
    participant "Main" as "main() [src/index.ts]"
    participant "Stdin" as "readStdin() [src/stdin.ts]"
    participant "Transcript" as "parseTranscript() [src/transcript.ts]"
    participant "ConfigReader" as "countConfigs() [src/config-reader.ts]"
    participant "Git" as "getGitStatus() [src/git.ts]"
    participant "RC" as "RenderContext"
    
    "Main"->>"Stdin": "await readStdin()"
    "Stdin"-->>"Main": "StdinData"
    
    "Main"->>"Transcript": "await parseTranscript(path)"
    "Transcript"-->>"Main": "TranscriptData"
    
    "Main"->>"ConfigReader": "await countConfigs(cwd)"
    "ConfigReader"-->>"Main": "{ counts, outputStyle }"
    
    "Main"->>"Git": "await getGitStatus(cwd)"
    "Git"-->>"Main": "GitStatus | null"
    
    "Main"->>"RC": "Assemble RenderContext object"
    Note over "RC": "Populate fields and authInfo"
    
    "Main"->>"Main": "render(ctx)"
```

Sources: [src/index.ts:38-142]()

---

## Field Breakdown

### stdin: StdinData
Authoritative session metadata from Claude Code.
- **`model`**: Contains `id` and `display_name` [src/types.ts:15-18]().
- **`context_window`**: Native token counts and percentages (v2.1.6+) [src/types.ts:19-32]().
- **`effort`**: Model reasoning effort (v2.1.115+) [src/types.ts:65]().

### transcript: TranscriptData
Parsed activity from the session JSONL file.
- **`tools`**: `ToolEntry[]` for active/completed tools [src/types.ts:153]().
- **`agents`**: `AgentEntry[]` for subagent status [src/types.ts:162]().
- **`sessionTokens`**: Aggregated token usage for the specific session [src/types.ts:178]().

### usageData: UsageData
Quota information (5h and 7d windows).
- **`fiveHour` / `sevenDay`**: Percentage values (0-100) [src/types.ts:93-97]().
- **Source**: Resolved from stdin or external snapshot sidecars [src/index.ts:92-95]().

### config: HudConfig
The user's local configuration from `config.json`, governing layout, colors, and visibility thresholds [src/config.ts:1-100]().

### authInfo: AuthInfo | null
Derived authentication detection state and secure cache metadata [src/auth.ts:1-50]().

Sources: [src/types.ts:5-66](), [src/types.ts:152-180](), [src/auth.ts:1-50]()

---

## Construction Code Flow

The following diagram maps the exact code entities involved in constructing `RenderContext`:

```mermaid
graph TB
    subgraph "MainLogic" ["main() - src/index.ts:38-142"]
        "L59" ["Line 59: stdin = await readStdin()"]
        "L74" ["Line 74: transcript = await parseTranscript()"]
        "L81" ["Line 81: countConfigs(stdin.cwd)"]
        "L86" ["Line 86: getGitStatus(stdin.cwd)"]
        "L92" ["Line 92: getUsageFromStdin(stdin)"]
        "L101" ["Line 101: formatSessionDuration()"]
        "L109" ["Line 109: resolveEffortLevel(stdin.effort)"]
        "L116" ["Line 116-133: ctx = { ... }"]
    end
    
    subgraph "Deps" ["Dependency Functions"]
        "RS" ["readStdin<br/>src/stdin.ts"]
        "PT" ["parseTranscript<br/>src/transcript.ts"]
        "CC" ["countConfigs<br/>src/config-reader.ts"]
        "GS" ["getGitStatus<br/>src/git.ts"]
        "REL" ["resolveEffortLevel<br/>src/effort.ts"]
    end
    
    "L59" --> "RS"
    "L74" --> "PT"
    "L81" --> "CC"
    "L86" --> "GS"
    "L109" --> "REL"
    "REL" --> "L116"
```

Sources: [src/index.ts:38-142](), [src/effort.ts:1-10]()

---

## Immutability and Statelessness

`RenderContext` is created fresh on every plugin invocation. The plugin does not maintain state between executions; each invocation:

1. Reads fresh data from stdin, transcript file, and config files [src/index.ts:59-82]().
2. Constructs a new `RenderContext` object [src/index.ts:116-133]().
3. Passes it to the rendering engine [src/index.ts:135]().

This stateless design ensures that the HUD always reflects the current state of Claude Code and the local environment without risk of stale data.

Sources: [src/index.ts:38-142](), [tests/core.test.js:43-150]()

---

## Render Consumption Pattern

All render functions follow a consistent pattern: they accept `RenderContext` as the sole parameter and extract only the fields they need:

| Function | Primary Fields Used | Source File |
|----------|---------------------|-------------|
| `renderSessionLine` | `stdin`, `gitStatus`, `usageData`, `sessionDuration`, `config` | [src/render/session-line.ts:19]() |
| `renderToolsLine` | `transcript.tools`, `config` | [src/render/tools-line.ts:1-50]() |
| `renderAgentsLine` | `transcript.agents`, `config` | [src/render/agents-line.ts:1-50]() |
| `renderTodosLine` | `transcript.todos`, `config` | [src/render/todos-line.ts:1-31]() |
| `renderMemoryLine` | `memoryUsage`, `config` | [src/render/memory-line.ts:1-50]() |

Sources: [src/render/session-line.ts:19](), [src/types.ts:162-180](), [tests/core.test.js:1-50]()

---

# Page: Caching and Performance

# Caching and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/speed-tracker.d.ts](dist/speed-tracker.d.ts)
- [dist/speed-tracker.d.ts.map](dist/speed-tracker.d.ts.map)
- [dist/speed-tracker.js](dist/speed-tracker.js)
- [dist/speed-tracker.js.map](dist/speed-tracker.js.map)
- [dist/transcript.d.ts](dist/transcript.d.ts)
- [dist/transcript.d.ts.map](dist/transcript.d.ts.map)
- [dist/transcript.js](dist/transcript.js)
- [dist/transcript.js.map](dist/transcript.js.map)
- [dist/types.d.ts](dist/types.d.ts)
- [dist/types.d.ts.map](dist/types.d.ts.map)
- [dist/types.js.map](dist/types.js.map)
- [src/config-reader.ts](src/config-reader.ts)
- [src/context-cache.ts](src/context-cache.ts)
- [src/external-usage.ts](src/external-usage.ts)
- [src/render/agents-line.ts](src/render/agents-line.ts)
- [src/render/colors.ts](src/render/colors.ts)
- [src/render/todos-line.ts](src/render/todos-line.ts)
- [src/speed-tracker.ts](src/speed-tracker.ts)
- [tests/context-cache.test.js](tests/context-cache.test.js)
- [tests/external-usage.test.js](tests/external-usage.test.js)
- [tests/speed-tracker.test.js](tests/speed-tracker.test.js)

</details>



## Purpose and Scope
This page details the caching and performance subsystems of `claude-hud`. Because the statusline HUD is invoked continuously by Claude Code during active sessions and token streaming, minimizing disk I/O, avoiding redundant transcript parsing, and guarding against runaway resource consumption are critical. We examine transcript cache versioning and invalidation, session-scoped context caching, token generation speed tracking, and terminal-poll performance safeguards.

---

## Transcript Cache Versioning and Invalidation
To prevent parsing multi-megabyte JSONL transcript files on every statusline refresh, the HUD maintains a serialized transcript cache. 

The cache system uses a strict versioning constant, `TRANSCRIPT_CACHE_VERSION`, defined in `dist/transcript.js:12` (and its source in `src/transcript.ts`). When the schema of parsed transcript fields (such as tools, token usage accumulation, or prompt-cache anchors) changes, bumping this version number instantly invalidates all legacy on-disk caches without requiring manual cleanup.

```
+-------------------------------------------------------------+
|               Natural Language / System Concept             |
+-------------------------------------------------------------+
                               |
                               v
+-------------------------------------------------------------+
| Code Entity Space:                                          |
| - getTranscriptCachePath(transcriptPath, homeDir)           |
| - TRANSCRIPT_CACHE_VERSION (dist/transcript.js:12)          |
| - accumulateMessageUsage() [dist/transcript.js:101-125]     |
+-------------------------------------------------------------+
```

### Invalidation Mechanics
1. **Path-Scoped Hashing**: Caches are keyed by taking a `sha256` hash of the absolute transcript path, ensuring concurrent sessions never collide (`src/transcript.ts`).
2. **Version Matching**: Stored cache payloads contain the metadata header reflecting the active `TRANSCRIPT_CACHE_VERSION`. Mismatches trigger a full re-parse of the underlying JSONL file.
3. **Atomic Writes**: Updated transcript states are written atomically via temporary files and renames to prevent partial reads during sudden statusline re-entrancy.

Sources: `dist/transcript.js:1-12`, `src/transcript.ts`

---

## Context Cache
The context cache subsystem (`src/context-cache.ts`) provides resilient fallback rendering when stdin context-window metrics are temporarily missing or unpopulated.

### Implementation and TTLs
Context snapshots are stored per-session under `~/.claude-hud/context-cache/`. To prevent thrashing the filesystem during rapid event-driven statusline refreshes, writes are throttled by `WRITE_TTL_MS`:

```typescript
const WRITE_TTL_MS = 3_000;
```
*Sources: `src/context-cache.ts:19`*

If an incoming render request arrives within 3 seconds of the last cache write for the same session, the write is bypassed entirely (`src/context-cache.ts:114-125`).

```
+-------------------------------------------------------------+
|                  Render Tick / Stdin Data                   |
+-------------------------------------------------------------+
                               |
                               v
          [src/context-cache.ts:shouldSkipWrite()]
                     /              \
         (Elapsed < 3s)            (Elapsed >= 3s)
                /                      \
               v                        v
        [Skip Disk Write]       [Write JSON Snapshot]
                                        |
                                        v
                               [sweepCacheDir()] (1% chance)
```

### Cache Sweep Strategy
To control long-term growth, `sweepCacheDir()` enforces bounds using size and age criteria (`src/context-cache.ts:173-208`):
* **Max Age (`MAX_CACHE_AGE_MS`)**: 7 days (`src/context-cache.ts:26`).
* **Max Entries (`MAX_CACHE_ENTRIES`)**: 100 files (`src/context-cache.ts:27`).
* **Probabilistic Sampling (`SWEEP_SAMPLE_RATE`)**: 1% (0.01) chance per write operation to avoid paying directory-scan costs on every tick (`src/context-cache.ts:28`).

Sources: `src/context-cache.ts:1-210`

---

## Speed Tracker
The speed tracker (`src/speed-tracker.ts`) calculates output token generation rates (tokens per second) during active streaming.

### Debouncing and Noise Reduction
Status lines can re-render many times per second while tokens stream. Computing a rate from sub-500ms windows amplifies measurement noise and produces spurious multi-thousand token/s readings (Issue #481). The speed tracker enforces a strict minimum delta time:

```typescript
const SPEED_WINDOW_MS = 2000;
const MIN_DELTA_MS = 500;
```
*Sources: `src/speed-tracker.ts:11-16`*

If elapsed time between calculations is less than `MIN_DELTA_MS`, rate calculation is skipped (`src/speed-tracker.ts:152-188`).

### Fallback File-Size Heuristic
When model providers or custom proxies omit `context_window.current_usage.output_tokens`, `getTranscriptSpeed()` estimates output speed by monitoring transcript file byte growth (`src/speed-tracker.ts:152-188`):
* Uses an approximate ratio of **4 bytes per token** (`BYTES_PER_TOKEN = 4`) (`src/speed-tracker.ts:23`).
* Scopes tracking to individual sessions via hashed transcript paths (`src/speed-tracker.ts:50-53`).

```
+-------------------------------------------------------------+
|                  Natural Language Space:                    |
|                Output Token Streaming Rate                  |
+-------------------------------------------------------------+
                               |
                               v
+-------------------------------------------------------------+
| Code Entity Space:                                          |
| - getOutputSpeed() [src/speed-tracker.ts:190]               |
| - getTranscriptSpeed() [src/speed-tracker.ts:152]           |
| - readFileSizeCache() / writeFileSizeCache()                |
+-------------------------------------------------------------+
```

Sources: `src/speed-tracker.ts:1-192`

---

## Terminal-Poll Performance Safeguards
To ensure the statusline rendering loop never introduces perceptible latency to the user's terminal experience, several structural safeguards are implemented across data sources:

1. **Throttled External Usage Writes**: External usage snapshots are throttled (`EXTERNAL_USAGE_WRITE_THROTTLE_MS = 30_000`ms) to prevent excessive writes to disk when mirroring usage stats (`src/external-usage.ts:12`).
2. **File Sentinel Validation**: Config readers use file stat sentinels (`mtimeMs` and `size`) to short-circuit directory traversals and JSON parsing when configuration files remain unchanged (`src/config-reader.ts:18-28`).
3. **Non-Blocking I/O Exceptions**: All cache reads and writes (`context-cache.ts`, `speed-tracker.ts`, `external-usage.ts`) wrap filesystem operations in `try/catch` blocks, falling back gracefully to default states rather than crashing the rendering pipeline.
4. **Strict POSIX Permissions**: Caches and private directories are created with restricted permissions (`0o700` for directories, `0o600` for files) via `fs.mkdirSync` and `fs.chmodSync` (`src/context-cache.ts:75-82`).

Sources: `src/config-reader.ts:1-209`, `src/context-cache.ts:70-167`, `src/external-usage.ts:1-239`

---

# Page: Data Sources

# Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config-reader.ts](src/config-reader.ts)
- [src/cost.ts](src/cost.ts)
- [src/external-usage.ts](src/external-usage.ts)
- [src/render/lines/cost.ts](src/render/lines/cost.ts)
- [src/speed-tracker.ts](src/speed-tracker.ts)
- [src/stdin.ts](src/stdin.ts)
- [tests/cost-coverage.test.js](tests/cost-coverage.test.js)
- [tests/external-usage.test.js](tests/external-usage.test.js)
- [tests/speed-tracker.test.js](tests/speed-tracker.test.js)
- [tests/stdin.test.js](tests/stdin.test.js)

</details>



## Purpose and Scope

This document provides a high-level overview of the data sources consumed by `claude-hud` to construct its real-time terminal status line. Because `claude-hud` operates as a stateless plugin invoked frequently by Claude Code [src/index.ts:17-130](), it must gather session metadata, stream state, historical transcripts, environment configurations, version control status, and supplementary runtime metrics on every execution. 

As a parent page, this document outlines the architecture of these inputs and links to dedicated child pages for deep technical dives into each subsystem:
- For stdin stream handling, context calculations, and model/provider resolution, see [Stdin Processing](#3.1).
- For JSONL transcript analysis, token accumulation, and agent/tool tracking, see [Transcript Parsing](#3.2).
- For configuration file discovery, MCP counting, and external usage sidecars, see [Configuration Files and External Usage](#3.3).
- For version control integration (Git and Jujutsu), see [Git and Jujutsu Status](#3.4).
- For derived authentication detection, Claude Code version checking, and custom commands, see [Auth, Version and Extra Commands](#3.5).

Sources: [src/index.ts:17-130](), [src/stdin.ts:28-144]()

---

## Overview of Data Inputs

The HUD relies on multiple independent, non-overlapping data streams to compose the unified [RenderContext](#2.3). Each input satisfies a distinct aspect of the active session state.

| Data Source | Primary Information | Authoritative For | Reader Implementation |
|-------------|---------------------|-------------------|-----------------------|
| **Stdin JSON** | Model ID, context window tokens, native percentage | Model identity, token usage | `readStdin()` [src/stdin.ts:28-144]() |
| **Transcript JSONL** | Tool usage, agent status, todos, session history | Runtime event logs | `parseTranscript()` |
| **Configuration Files** | `CLAUDE.md`, rules, MCP servers, hooks | Project & user setup | `countConfigs()` [src/config-reader.ts:70-93]() |
| **Git / Jujutsu** | Branch name, ahead/behind counts, diff stats | Version control state | VCS runner & worker |
| **Supplementary** | External usage limits, auth cache, version info | Sidecar metrics | `getUsageFromExternalSnapshot()` [src/external-usage.ts:46-92]() |

Sources: [src/stdin.ts:28-144](), [src/config-reader.ts:70-93](), [src/external-usage.ts:46-92]()

---

## Data Flow Architecture

The following diagram illustrates how raw inputs bridge from Natural Language Space into code entities within `main()` [src/index.ts:17-130]() to form the aggregated execution state.

```mermaid
graph TB
    subgraph "Natural Language Space"
        StdinStream["Stdin JSON Stream"] --> ReadStdin["readStdin() [src/stdin.ts:28-144]"]
        TranscriptFile["Transcript JSONL File"] --> ParseTranscript["parseTranscript()"]
        ConfigFiles["User/Project Config Files"] --> CountConfigs["countConfigs() [src/config-reader.ts:70-93]"]
        ExternalFile["External Usage Sidecar"] --> ReadExternal["getUsageFromExternalSnapshot() [src/external-usage.ts:46-92]"]
    end

    subgraph "Code Entity Space"
        ReadStdin --> StdinData["StdinData [src/types.ts]"]
        ParseTranscript --> TranscriptData["TranscriptData [src/types.ts]"]
        CountConfigs --> ConfigCounts["ConfigCounts [src/config-reader.ts:10-16]"]
        ReadExternal --> UsageData["UsageData [src/types.ts]"]
    end

    StdinData --> Main["main() [src/index.ts:17-130]"]
    TranscriptData --> Main
    ConfigCounts --> Main
    UsageData --> Main
    Main --> RenderContext["RenderContext [src/types.ts]"]
```

**Diagram: Data source ingestion pipeline**

Sources: [src/index.ts:17-130](), [src/stdin.ts:28-144](), [src/config-reader.ts:10-93](), [src/external-usage.ts:46-92]()

---

## Core Data Subsystems

### Stdin Processing
Claude Code pipes session state directly to the plugin via standard input as a JSON payload. The `readStdin()` function parses this input asynchronously with safeguards against hanging streams and payload size limits [src/stdin.ts:28-144](). Stdin is the sole source of truth for token usage, model configuration, and session working directory (`cwd`).
- For detailed stream handling, rate-limit windows, and effort levels, see [Stdin Processing](#3.1).

Sources: [src/stdin.ts:28-144]()

### Transcript Parsing
The JSONL transcript located via `stdin.transcript_path` logs every historical event in the session. `claude-hud` reads and caches this file to extract tool executions, active background agents, skills, MCP errors, and todo items [src/transcript.ts]().
- For parsing strategies, token aggregation, and prompt-cache anchors, see [Transcript Parsing](#3.2).

Sources: [src/transcript.ts]()

### Configuration Files and External Usage
Project rules, configuration files, and sidecar metrics are discovered via the `config-reader` module [src/config-reader.ts:1-529](). This subsystem recursively scans user directories and project roots to count `CLAUDE.md` files, rules directories, active MCP servers, and hooks [src/config-reader.ts:70-168](). External usage sidecars provide auxiliary rate-limit tracking [src/external-usage.ts:46-92]().
- For file counting rules and sidecar synchronization, see [Configuration Files and External Usage](#3.3).

Sources: [src/config-reader.ts:1-529](), [src/external-usage.ts:46-92]()

### Git and Jujutsu Status
Version control metrics are gathered to provide real-time repository feedback in the status line. The HUD supports both Git and Jujutsu (`jj`) repositories, reporting branch names, commit deltas (ahead/behind), and file modification statistics [src/vcs-status.ts]().
- For runner workers, diff stats, and VCS abstractions, see [Git and Jujutsu Status](#3.4).

Sources: [src/vcs-status.ts]()

### Auth, Version and Extra Commands
Additional runtime metadata is acquired through derived-auth checks, local CLI version detection, and custom command evaluation. These sources ensure the HUD can display authentication states, update prompts, and execute user-defined custom command sources [src/auth.ts]().
- For secure cache mechanics and custom command integration, see [Auth, Version and Extra Commands](#3.5).

Sources: [src/auth.ts]()

---

## Aggregated Data Structures

The ingestion pipeline unifies all disparate sources into the central `RenderContext` data structure. Renderers consume this unified object rather than reading individual files or streams directly.

```mermaid
classDiagram
    class StdinData {
        +string transcript_path
        +string cwd
        +ModelInfo model
        +ContextWindow context_window
    }
    
    class TranscriptData {
        +ToolEntry[] tools
        +AgentEntry[] agents
        +TodoItem[] todos
        +SessionTokenUsage sessionTokens
    }
    
    class ConfigCounts {
        +number claudeMdCount
        +number rulesCount
        +number mcpCount
        +number hooksCount
    }

    class UsageData {
        +number fiveHour
        +number sevenDay
        +Date fiveHourResetAt
        +Date sevenDayResetAt
    }
    
    class RenderContext {
        +StdinData stdin
        +TranscriptData transcript
        +ConfigCounts config
        +UsageData externalUsage
    }
    
    RenderContext --> StdinData
    RenderContext --> TranscriptData
    RenderContext --> ConfigCounts
    RenderContext --> UsageData
```

**Diagram: RenderContext entity relationships**

Sources: [src/index.ts:17-130](), [src/types.ts:1-200]()

---

# Page: Stdin Processing

# Stdin Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/stdin.d.ts](dist/stdin.d.ts)
- [dist/stdin.d.ts.map](dist/stdin.d.ts.map)
- [dist/stdin.js](dist/stdin.js)
- [dist/stdin.js.map](dist/stdin.js.map)
- [src/cost.ts](src/cost.ts)
- [src/effort.ts](src/effort.ts)
- [src/model-source.ts](src/model-source.ts)
- [src/render/lines/cost.ts](src/render/lines/cost.ts)
- [src/stdin.ts](src/stdin.ts)
- [tests/cost-coverage.test.js](tests/cost-coverage.test.js)
- [tests/effort.test.js](tests/effort.test.js)
- [tests/fixtures/transcript-ultracode.jsonl](tests/fixtures/transcript-ultracode.jsonl)
- [tests/stdin.test.js](tests/stdin.test.js)

</details>



## Purpose and Scope

This document describes how `claude-hud` processes JSON data received via `stdin` from Claude Code. Stdin provides authoritative session metadata including model information, context window usage, file paths, and working directory. This is one of three primary data sources used by the plugin—for transcript parsing see [3.2 Transcript Parsing](), and for configuration file discovery see [3.3 Configuration Files]().

The stdin processing system is implemented in [src/stdin.ts]() and [src/effort.ts](). It handles asynchronous reading of JSON streams, provider normalization (Bedrock, Vertex, Enterprise), effort level resolution, scoped rate-limit windows, and context window utilization calculations including native percentage support and autocompact buffer approximations.

**Sources:** [src/stdin.ts:1-241](), [src/effort.ts:1-89]()

---

## Data Flow Architecture

The following diagram bridges natural language concepts of stdin aggregation to the concrete code entities defined in `src/stdin.ts` and `src/effort.ts`:

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Concepts"]
        RawStream["Claude Code Stdin JSON Stream"]
        ModelResolution["Model & Provider Resolution"]
        ContextUsage["Context Utilization & Buffer"]
        EffortThinking["Thinking & Effort Level"]
        ScopedLimits["Model-Scoped Rate Limits"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        readStdin["readStdin(stream, options)<br/>src/stdin.ts:28-144"]
        resolveModelName["resolveModelName(stdin, transcript, modelSource)<br/>dist/stdin.d.ts:26"]
        getContextPercent["getContextPercent(stdin, autoCompactWindow)<br/>src/stdin.ts:173-193"]
        getBufferedPercent["getBufferedPercent(stdin, autoCompactWindow)<br/>src/stdin.ts:195-217"]
        resolveEffortLevel["resolveEffortLevel(stdinEffort, options)<br/>src/effort.ts:52-67"]
        parseScopedWindows["parseScopedWindows(modelScoped)<br/>dist/stdin.d.ts:39"]
    end

    RawStream -->|"Streams chunk buffers"| readStdin
    ModelResolution -->|"Extracts identifiers"| resolveModelName
    ContextUsage -->|"Calculates ratios"| getContextPercent
    ContextUsage -->|"Applies buffer"| getBufferedPercent
    EffortThinking -->|"Resolves symbols"| resolveEffortLevel
    ScopedLimits -->|"Parses windows"| parseScopedWindows
```

**Sources:** [src/stdin.ts:28-217](), [src/effort.ts:52-67]()

---

## Stdin JSON Structure

Claude Code provides a structured JSON object via stdin containing session metadata. The `StdinData` interface defines the expected schema:

| Field Path | Type | Description |
|------------|------|-------------|
| `model.id` | `string` | Internal model identifier |
| `model.display_name` | `string` | Human-readable model name (Opus, Sonnet, Haiku) |
| `context_window.context_window_size` | `number` | Maximum context size (e.g., 200,000 tokens) |
| `context_window.used_percentage` | `number` | **v2.1.6+** Native usage percentage from Claude Code |
| `context_window.current_usage.input_tokens` | `number` | Standard input tokens used |
| `context_window.current_usage.cache_creation_input_tokens` | `number` | Tokens used for cache creation |
| `context_window.current_usage.cache_read_input_tokens` | `number` | Tokens read from cache |
| `effort` | `string \| object` | **v2.1.115+** Effort level (e.g. "max" or `{ "level": "max" }`) |
| `rate_limits.model_scoped` | `unknown` | Model-scoped weekly usage windows |
| `transcript_path` | `string` | Absolute path to session transcript JSONL file |
| `cwd` | `string` | Current working directory |

**Sources:** [src/types.ts](), [src/stdin.ts:146-153](), [src/effort.ts:29-32]()

---

## Reading Stdin: `readStdin()` Function

The `readStdin()` function implements asynchronous reading with multiple safety guards and timeouts to handle the non-EOF nature of the Claude Code pipe.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Stream Event Lifecycle"]
        CheckTTY["Verify non-TTY process stream"]
        TimeoutGuard["First byte & idle timeouts"]
        BufferCheck["Max bytes safety limit (256KB)"]
        JSONParse["Incremental JSON parsing"]
    end

    subgraph CodeEntitySpace["Code Implementation"]
        isTTY["stream.isTTY<br/>src/stdin.ts:32-34"]
        setEncoding["stream.setEncoding('utf8')<br/>src/stdin.ts:41-45"]
        firstByteTimer["firstByteTimer (250ms)<br/>src/stdin.ts:36"]
        onData["onData(chunk)<br/>src/stdin.ts:102-122"]
        tryParse["tryParse()<br/>src/stdin.ts:78-90"]
        scheduleIdleParse["scheduleIdleParse()<br/>src/stdin.ts:92-100"]
    end

    CheckTTY -->|"Evaluates"| isTTY
    TimeoutGuard -->|"Sets up"| firstByteTimer
    BufferCheck -->|"Guards chunk size"| onData
    JSONParse -->|"Attempts parse"| tryParse
    onData -->|"Triggers delay"| scheduleIdleParse
```

**Implementation Details:**
1. **TTY Check** [src/stdin.ts:32-34](): Returns `null` if `stream.isTTY` is true to prevent blocking when run interactively.
2. **First Byte Timeout** [src/stdin.ts:36](): Defaults to 250ms (`DEFAULT_FIRST_BYTE_TIMEOUT_MS`). If no data arrives, resolves to `null`.
3. **Idle Timeout** [src/stdin.ts:37](): Defaults to 30ms (`DEFAULT_IDLE_TIMEOUT_MS`). Waits for brief stream silences to finalize parsing.
4. **Safety Limit** [src/stdin.ts:38](): Rejects payloads exceeding `DEFAULT_MAX_STDIN_BYTES` (256 KB) [src/stdin.ts:26]().

**Sources:** [src/stdin.ts:28-144]()

---

## Model and Provider Resolution

The plugin normalizes model identities and cloud providers across various execution backends:

- **Bedrock**: Identified via model ID prefixes or the `CLAUDE_CODE_USE_BEDROCK=1` environment variable [src/stdin.ts:233-239]().
- **Vertex AI**: Identified by the presence of `@` version separators in model IDs [src/stdin.ts:241-246]().
- **Enterprise Aliases**: Mapped via plan slugs such as `opusplan` or `sonnetplan`.

**Sources:** [src/stdin.ts:205-254]()

---

## Context Usage and Autocompact Buffer

### Native vs. Manual Calculation
For Claude Code **v2.1.6+**, the HUD prefers the native `used_percentage` field [src/stdin.ts:165-171]() to maintain parity with `/context`. If native data is unpopulated (`0`), it falls back to token ratios [src/stdin.ts:173-193]().

### The Autocompact Buffer Approximation
To account for Claude Code's internal autocompact thresholds, `getBufferedPercent()` applies a scaled buffer:
1. **Raw Ratio**: `totalTokens / context_window_size` [src/stdin.ts:195-217]().
2. **Scaling**: Scales linearly from 0% buffer at ≤5% usage to full buffer at ≥50% usage.
3. **Buffer Calculation**: Uses `AUTOCOMPACT_BUFFER_PERCENT` (16.5%) [src/stdin.ts:3]().

**Sources:** [src/stdin.ts:146-217](), [src/constants.ts:3]()

---

## Effort Level Resolution

The `resolveEffortLevel()` function determines session thinking/effort configuration [src/effort.ts:52-67]().

### Resolution Priority [src/effort.ts:39-44]():
1. **Stdin Object Schema**: Claude Code v2.1.115+ sends `{ level: "max" }` [src/effort.ts:41]().
2. **Stdin String Schema**: Direct string values like `"high"` [src/effort.ts:40]().

### Effort Mapping Table:
| Level | Symbol | Description |
|-------|--------|-------------|
| `low` | `○` | Low effort |
| `medium` | `◔` | Medium effort |
| `high` | `◑` | High effort |
| `xhigh` | `◕` | Extra high effort |
| `max` | `●` | Maximum effort |

**Sources:** [src/effort.ts:13-32](), [src/effort.ts:52-67]()

---

## Scoped Rate-Limit Windows

The `parseScopedWindows()` function parses `rate_limits.model_scoped` structures (such as model-scoped weekly windows for Fable or auxiliary models) [dist/stdin.d.ts:39](). Malformed entries are safely filtered, and both entry counts and string lengths are strictly bounded to protect against untrusted stdin payloads.

**Sources:** [dist/stdin.d.ts:33-40]()

---

# Page: Transcript Parsing

# Transcript Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/transcript.d.ts.map](dist/transcript.d.ts.map)
- [dist/transcript.js](dist/transcript.js)
- [dist/transcript.js.map](dist/transcript.js.map)
- [dist/types.d.ts](dist/types.d.ts)
- [dist/types.d.ts.map](dist/types.d.ts.map)
- [dist/types.js.map](dist/types.js.map)
- [src/transcript.ts](src/transcript.ts)
- [src/types.ts](src/types.ts)
- [tests/core.test.js](tests/core.test.js)

</details>



This page documents how `claude-hud` parses Claude Code's JSONL transcript files to extract real-time information about tool usage, agent activity, and todo items. The parsing system is responsible for reading the session transcript, matching tool invocations with their results, tracking subagent execution, and maintaining the current todo list.

For information about how transcript data is integrated with other data sources, see [Data Flow Pipeline](2.2). For information about how parsed transcript data is used in rendering, see [Rendering System](4).

---

## Overview

The transcript parser reads the `transcript.jsonl` file produced by Claude Code. This file contains a chronological log of interactions. The parser's primary responsibilities are:

1.  **Streaming JSONL parsing** - Reading the file line-by-line using `readline` and `fs.createReadStream` [src/transcript.ts:1-4]().
2.  **Caching** - Persisting parsed results to a local cache to avoid re-parsing large files on every tick [src/transcript.ts:167-170]().
3.  **Stateful matching** - Pairing `tool_use` blocks with their corresponding `tool_result` blocks by ID [src/transcript.ts:400-420]().
4.  **Token Accumulation** - Calculating session-wide token usage from assistant message metadata [src/transcript.ts:101-125]().
5.  **Agent & Todo extraction** - Identifying subagent execution from `Task` calls and maintaining the todo list from `TodoWrite` calls [src/transcript.ts:422-435]().
6.  **Prompt Cache Anchors** - Detecting when the prompt cache was last anchored and its TTL [src/transcript.ts:360-378]().
7.  **Ultracode and Advisor Detection** - Tracking the active ultracode state and the advisor model in use [src/transcript.ts:440-449]().

**Sources:** [src/transcript.ts:1-4](), [src/transcript.ts:101-125](), [src/transcript.ts:167-170](), [src/transcript.ts:360-378](), [src/transcript.ts:400-449](), [src/types.ts:68-91](), [src/types.ts:137-161]()

---

## Data Flow Architecture

The following diagram maps the flow from the physical transcript file to the code entities responsible for processing it.

**Diagram: Transcript Parsing Pipeline**

```mermaid
graph TD
    subgraph "Natural Language / File Space"
        TranscriptFile["transcript.jsonl"]
        CacheFile["transcript-cache/*.json"]
    end
    
    subgraph "Code Entity Space"
        ParseFunc["parseTranscript(path)"]
        CacheReader["readTranscriptCache()"]
        RL["readline.createInterface()"]
        ProcessEntry["processEntry() logic"]
        
        subgraph "State Objects"
            ToolMap["toolMap: Map<string, ToolEntry>"]
            AgentMap["agentMap: Map<string, AgentEntry>"]
            SessionTokens["sessionTokens: SessionTokenUsage"]
            McpServers["mcpServers: Set<string>"]
            McpErrors["mcpErrors: Set<string>"]
            Skills["skills: Set<string>"]
            Todos["todos: TodoItem[]"]
            PromptCacheState["promptCacheAnchorAt, promptCacheTtlSeconds"]
            UltracodeState["ultracodeActive"]
            AdvisorState["advisorModel"]
        end
    end
    
    TranscriptFile --> ParseFunc
    ParseFunc --> CacheReader
    CacheReader -- "Cache Hit" --> ParseFunc
    ParseFunc -- "Read Line by Line" --> RL
    RL -- "JSONL Entry" --> ProcessEntry
    
    ProcessEntry --> ToolMap
    ProcessEntry --> AgentMap
    ProcessEntry --> SessionTokens
    ProcessEntry --> McpServers
    ProcessEntry --> McpErrors
    ProcessEntry --> Skills
    ProcessEntry --> Todos
    ProcessEntry --> PromptCacheState
    ProcessEntry --> UltracodeState
    ProcessEntry --> AdvisorState
    
    ToolMap --> Result["TranscriptData"]
    AgentMap --> Result
    SessionTokens --> Result
    McpServers --> Result
    McpErrors --> Result
    Skills --> Result
    Todos --> Result
    PromptCacheState --> Result
    UltracodeState --> Result
    AdvisorState --> Result
    
    Result --> CacheWriter["writeTranscriptCache()"]
    CacheWriter --> CacheFile
```

**Sources:** [src/transcript.ts:1-4](), [src/transcript.ts:101-125](), [src/transcript.ts:167-170](), [src/transcript.ts:360-378](), [src/transcript.ts:400-449](), [src/types.ts:68-91](), [src/types.ts:137-161]()

---

## Caching Mechanism

To maintain high performance, `claude-hud` implements a caching layer. The cache is keyed by the SHA-256 hash of the absolute transcript path [src/transcript.ts:167-170]().

### Cache Validation
A cache entry is considered valid only if:
*   The `TRANSCRIPT_CACHE_VERSION` matches (currently `18`) [src/transcript.ts:12]().
*   The transcript file's modification time (`mtimeMs`) and file size (`size`) match the cached state [src/transcript.ts:171-174]().

### Serialization
Dates are serialized to ISO strings for storage and hydrated back into `Date` objects during deserialization [src/transcript.ts:95-124](), [src/transcript.ts:100-103]().

**Sources:** [src/transcript.ts:12](), [src/transcript.ts:95-124](), [src/transcript.ts:167-174]()

---

## Tool and Agent Matching

The parser maintains internal maps to track the lifecycle of tools and subagents.

### Tool State Machine
When a `tool_use` is encountered, it is added to the `toolMap` with a status of `running` [src/transcript.ts:400-420](). When a `tool_result` with a matching `tool_use_id` appears, the status is updated to `completed` or `error` [src/transcript.ts:400-420]().

### Agent Extraction
Subagents are identified when the tool name is exactly `"Task"` [src/transcript.ts:422-435](). Metadata such as `subagent_type`, `model`, and `description` are extracted from the tool input. The `toolUseResult.resolvedModel` field is used to determine the actual model used by the subagent [src/transcript.ts:60-66]().

**Diagram: Entity State Transitions**

```mermaid
stateDiagram-v2
    [*] --> Running: "tool_use" (Tool or Task)
    Running --> Completed: "tool_result" (is_error=false)
    Running --> Error: "tool_result" (is_error=true)
    
    note right of Running
        Tracked in `toolMap` or `agentMap`
        `startTime` = timestamp
    end note
    
    note right of Completed
        `endTime` = timestamp
        `status` = 'completed'
    end note
    
    note right of Error
        `endTime` = timestamp
        `status` = 'error'
    end note
```

**Sources:** [src/transcript.ts:60-66](), [src/transcript.ts:400-435](), [src/types.ts:68-86]()

---

## MCP Servers and Errors

The parser also tracks active MCP (Managed Code Project) servers and any errors reported by them.

*   **MCP Server Detection**: Tool names matching the `MCP_TOOL_NAME_PATTERN` (`/^mcp__(.+?)__(.+)$/`) are parsed to extract the server name [src/transcript.ts:13](). These server names are added to the `mcpServers` set [src/transcript.ts:400-420]().
*   **MCP Error Detection**: If a `tool_result` for an MCP tool has `is_error: true`, the corresponding server name is added to the `mcpErrors` set [src/transcript.ts:400-420]().

**Sources:** [src/transcript.ts:13](), [src/transcript.ts:400-420](), [src/types.ts:140-146]()

---

## Todo List Management

Todo items are managed through the `TodoWrite` tool. Unlike tools which are incremental, `TodoWrite` provides the entire state of the todo list.

1.  **Detection**: The parser looks for `tool_use` where `name === 'TodoWrite'` [src/transcript.ts:400-420]().
2.  **Replacement**: The existing `todos` array in `TranscriptData` is cleared, and the new list from `input.todos` is pushed in [src/transcript.ts:400-420]().
3.  **Rendering**: The `renderTodosLine` function uses this list to find the first `"in_progress"` item and calculate completion counts.

**Sources:** [src/transcript.ts:400-420](), [src/types.ts:88-91]()

---

## Token Usage Accumulation

The parser tracks session-wide token usage by monitoring `assistant` message types. The `accumulateMessageUsage` function is central to this process, ensuring that token counts are monotonically increasing and handling potential duplicate or out-of-order messages by storing the maximum observed values per message ID [src/transcript.ts:101-125]().

| Field | Source JSON Path | Code Entity |
| :---------------- | :------------------------------------ | :---------------------------------- |
| Input Tokens | `message.usage.input_tokens` | `sessionTokens.inputTokens` |
| Output Tokens | `message.usage.output_tokens` | `sessionTokens.outputTokens` |
| Cache Creation | `message.usage.cache_creation_input_tokens` | `sessionTokens.cacheCreationTokens` |
| Cache Read | `message.usage.cache_read_input_tokens` | `sessionTokens.cacheReadTokens` |

**Sources:** [src/transcript.ts:47-57](), [src/transcript.ts:101-125](), [src/types.ts:146-150]()

---

## Prompt Cache Anchors

The prompt cache clock is anchored to the start of the request that last read or wrote the main session's prompt cache. This is crucial for determining when the cached prompt will lapse.

*   **Detection**: The `promptCacheAnchorAt` is updated when an `assistant` message is processed, provided it's not a local-only user text and `isPromptCacheRequestStart` returns true [src/transcript.ts:360-378]().
*   **TTL Detection**: The `detectPromptCacheTtlSeconds` function determines the actual TTL used by a request (5 minutes or 1 hour) based on `cache_creation` counters in the message usage [src/transcript.ts:50-61](). If a request only reads the cache, the previously detected TTL is retained.

**Sources:** [src/transcript.ts:50-61](), [src/transcript.ts:68-90](), [src/transcript.ts:360-378](), [src/types.ts:151-154]()

---

## Ultracode and Advisor Detection

The parser also tracks specific session states related to advanced Claude Code features.

*   **Ultracode Detection**: The `ultracodeActive` flag is set based on `ultra_effort_enter` and `ultra_effort_exit` attachment types, or from `/effort` command output [src/transcript.ts:440-449]().
*   **Advisor Model**: The `advisorModel` is extracted from the top-level `advisorModel` field in `assistant` records, which is set after the `/advisor` command is used [src/transcript.ts:38-39](), [src/transcript.ts:440-449]().

**Sources:** [src/transcript.ts:38-39](), [src/transcript.ts:440-449](), [src/types.ts:158-159]()

---

## Implementation Details

### Target Extraction
The parser attempts to extract a "target" (like a file path or command) to provide context in the HUD.

```typescript
// Logic summary from src/transcript.ts
function extractTarget(name: string, input: any): string | undefined {
  switch (name) {
    case 'Read':
    case 'Write':
    case 'Edit':
      return input.file_path || input.path;
    case 'Bash':
      return input.command?.slice(0, 30); // Truncated for display
    // ... other tools
  }
}
```
[src/transcript.ts:460-480]()

### Result Limiting
To keep the HUD concise, the final `TranscriptData` object is sliced before being returned:
*   **Tools**: Last 20 entries [src/transcript.ts:500]().
*   **Agents**: Last 10 entries [src/transcript.ts:501]().

**Sources:** [src/transcript.ts:460-480](), [src/transcript.ts:500-501]()

---

# Page: Configuration Files and External Usage

# Configuration Files and External Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/claude-config-dir.d.ts](dist/claude-config-dir.d.ts)
- [dist/claude-config-dir.d.ts.map](dist/claude-config-dir.d.ts.map)
- [dist/claude-config-dir.js](dist/claude-config-dir.js)
- [dist/claude-config-dir.js.map](dist/claude-config-dir.js.map)
- [dist/config-reader.d.ts.map](dist/config-reader.d.ts.map)
- [dist/config-reader.js](dist/config-reader.js)
- [dist/config-reader.js.map](dist/config-reader.js.map)
- [dist/external-usage.d.ts.map](dist/external-usage.d.ts.map)
- [dist/external-usage.js](dist/external-usage.js)
- [dist/external-usage.js.map](dist/external-usage.js.map)
- [src/config-reader.ts](src/config-reader.ts)
- [src/external-usage.ts](src/external-usage.ts)
- [src/memory.ts](src/memory.ts)
- [src/speed-tracker.ts](src/speed-tracker.ts)
- [tests/external-usage.test.js](tests/external-usage.test.js)
- [tests/memory.test.js](tests/memory.test.js)
- [tests/speed-tracker.test.js](tests/speed-tracker.test.js)

</details>



## Purpose and Scope

This page documents how `claude-hud` discovers and counts configuration files from the Claude Code environment. Configuration files include `CLAUDE.md` files, rule definitions, MCP server configurations, and hooks. The system also supports an **External Usage** sidecar mechanism for tracking account-level usage limits. Additionally, this section covers how the HUD resolves the Claude configuration directory and estimates memory usage.

The counting logic scans both user-level and project-level locations to aggregate total configuration counts displayed in the session line. To maintain high performance during the ~300ms polling cycle, `claude-hud` implements a **sentinel-based caching system** that skips redundant filesystem walks when configuration directories remain unchanged.

---

## Configuration File Types

Claude-hud tracks four distinct categories of configuration:

| Category | Description | File Types | Display Label |
|----------|-------------|------------|---------------|
| **CLAUDE.md** | Context documentation files | `CLAUDE.md`, `CLAUDE.local.md` | "N CLAUDE.md" |
| **Rules** | Markdown rule files | `*.md` in `rules/` directories | "N rules" |
| **MCPs** | Model Context Protocol servers | `mcpServers` keys in JSON configs | "N MCPs" |
| **Hooks** | Command hooks | `hooks` keys in JSON configs | "N hooks" |

**Sources:** [src/config-reader.ts:10-16]()

---

## Configuration Discovery Architecture

The discovery process aggregates data from the **User Scope** (global) and **Project Scope** (workspace-specific).

### Claude Configuration Directory Resolution

The `getClaudeConfigDir()` function [dist/claude-config-dir.js:6-10]() determines the Claude configuration directory. It first checks the `CLAUDE_CONFIG_DIR` environment variable [dist/claude-config-dir.js:7](). If not set, it defaults to `~/.claude` [dist/claude-config-dir.js:8](). This directory is crucial as it houses global Claude settings and plugin data, including the HUD's own cache.

### Configuration Scope Hierarchy

```mermaid
graph TB
    subgraph UserScope["User Scope (Resolved Claude Config Dir)"]
        ClaudeConfigDir["CLAUDE_CONFIG_DIR or ~/.claude/"]
        UserClaudeMd["CLAUDE.md"]
        UserRules["rules/*.md"]
        UserSettings["settings.json"]
        UserClaudeJson["claude.json"]
        
        ClaudeConfigDir --> UserClaudeMd
        ClaudeConfigDir --> UserRules
        ClaudeConfigDir --> UserSettings
        UserSettings --> UserMcpServers["mcpServers object"]
        UserSettings --> UserHooks["hooks object"]
        UserClaudeJson --> UserMcpServersAlt["mcpServers (deduplicated)"]
    end
    
    subgraph ProjectScope["Project Scope (cwd/)"]
        Cwd["Current Working Directory"]
        CwdClaudeMd["CLAUDE.md"]
        CwdLocalMd["CLAUDE.local.md"]
        CwdClaudeDir[".claude/"]
        CwdClaudeDirMd[".claude/CLAUDE.md"]
        CwdRules[".claude/rules/*.md (recursive)"]
        CwdMcpJson[".mcp.json"]
        CwdSettings[".claude/settings.json"]
        CwdLocalSettings[".claude/settings.local.json"]
        
        Cwd --> CwdClaudeMd
        Cwd --> CwdLocalMd
        Cwd --> CwdClaudeDir
        Cwd --> CwdMcpJson
        CwdClaudeDir --> CwdClaudeDirMd
        CwdClaudeDir --> CwdRules
        CwdClaudeDir --> CwdSettings
        CwdClaudeDir --> CwdLocalSettings
        
        CwdMcpJson --> ProjectMcp["mcpServers"]
        CwdSettings --> ProjectMcpSettings["mcpServers"]
        CwdSettings --> ProjectHooks["hooks"]
    end
    
    subgraph Output["ConfigCounts"]
        ClaudeMdCount["claudeMdCount"]
        RulesCount["rulesCount"]
        McpCount["mcpCount"]
        HooksCount["hooksCount"]
    end

    UserClaudeMd -.->|+1| ClaudeMdCount
    CwdClaudeMd -.->|+1| ClaudeMdCount
    CwdLocalMd -.->|+1| ClaudeMdCount
    
    UserRules -.->|+count| RulesCount
    CwdRules -.->|+count| RulesCount
    
    UserMcpServers -.->|+count| McpCount
    UserMcpServersAlt -.->|+unique| McpCount
    ProjectMcp -.->|+count| McpCount
    ProjectMcpSettings -.->|+count| McpCount
    ProjectHooks -.->|+count| HooksCount
    UserHooks -.->|+count| HooksCount
```

**Sources:** [src/config-reader.ts:142-157](), [src/config-reader.ts:258-316](), [dist/claude-config-dir.js:6-10]()

---

## Caching and Sentinels

Because Claude Code invokes the plugin frequently, `claude-hud` uses a **Sentinel State** mechanism to avoid expensive recursive directory walks and JSON parsing when files haven't changed.

### Sentinel Mechanism

A sentinel is a record of a file or directory's `mtimeMs` (modification time) and `size`.

```mermaid
graph TD
    A[HUD Plugin Invocation] --> B{Is Config Cache Valid?};
    B -- "Yes (Sentinels Match)" --> C[Return Cached ConfigCounts];
    B -- "No (Sentinels Mismatch or No Cache)" --> D[Perform Full Config Scan];
    D --> E[Update Config Cache];
    E --> C;

    subgraph CacheValidation
        D1[getClaudeConfigDir()] --> D2[buildSentinelPaths(claudeConfigDir, cwd)];
        D2 --> D3[statSentinel(path) for each path];
        D3 --> D4[Create ConfigCacheKey with current sentinel states];
        D4 --> D5[Compare ConfigCacheKey with stored cache key];
    end

    subgraph CacheStorage
        F[getHudPluginDir(homeDir)] --> G[config-cache/];
        G --> H[Hashed Cache File (e.g., SHA256.json)];
    end

    D5 -- "Match" --> B;
    D5 -- "Mismatch" --> D;
```

1.  **`getClaudeConfigDir()`**: Resolves the base Claude configuration directory [src/claude-config-dir.ts:6]().
2.  **`buildSentinelPaths`**: Generates a list of all potential config file/directory paths to monitor [src/config-reader.ts:179-194](). This includes `CLAUDE.md`, `rules` directories, `settings.json`, and `claude.json` in both the Claude config directory and the current working directory.
3.  **`statSentinel`**: Collects the current filesystem state (`mtimeMs`, `size`, `realPath`) for a given path [src/config-reader.ts:204-216]().
4.  **`ConfigCacheKey`**: An object containing the `cwd`, `claudeConfigDir`, and a record of `SentinelState` for all monitored paths [src/config-reader.ts:24-28]().
5.  **`sentinelsMatch`**: Compares the current `ConfigCacheKey` against a cached version stored in `~/.claude/plugins/claude-hud/config-cache/` [src/config-reader.ts:233-255]().
6.  **`countConfigs`**: If sentinels match, it returns the cached `ConfigCounts`. Otherwise, it performs a full scan and updates the cache [src/config-reader.ts:258-316](). The cache file path is determined by `getConfigCachePath()` [src/config-reader.ts:198-202](), which uses a SHA256 hash of the `cwd` and `claudeConfigDir` to ensure uniqueness per session.

**Sources:** [src/config-reader.ts:18-32](), [src/config-reader.ts:179-194](), [src/config-reader.ts:204-216](), [src/config-reader.ts:233-255](), [src/config-reader.ts:258-316](), [src/config-reader.ts:198-202](), [src/claude-config-dir.ts:6]()

---

## Implementation Details

### MCP Server Counting and Deduplication
MCP servers are identified by their keys in `mcpServers` objects. To avoid double-counting servers defined in both global and local settings, `claude-hud` uses `Set` operations.

-   **`getMcpServerNames(filePath)`**: Returns a `Set<string>` of server keys from a given JSON file [src/config-reader.ts:38-50]().
-   **`getDisabledMcpServers(filePath, key)`**: Reads arrays of disabled MCP servers from config files, filtering for string values [src/config-reader.ts:52-67]().
-   **`countMcpServersInFile(filePath, excludeFrom)`**: Subtracts server names found in `excludeFrom` (e.g., disabled servers) before counting [src/config-reader.ts:69-78]().

### Rules Directory Scanning
The `countRulesInDir` function performs a recursive walk of rule directories, counting every file ending in `.md` [src/config-reader.ts:110-139](). It includes safeguards (`MAX_RULE_TREE_ENTRIES`, `MAX_RULE_TREE_DIRECTORIES`) to prevent excessive filesystem traversal [src/config-reader.ts:107-108](). Paths are normalized using `normalizePathForComparison()` [src/config-reader.ts:141-148]() to handle platform differences and symlinks.

### Hook Counting
Hooks are extracted from the `hooks` key in JSON configuration files. The system counts the number of keys in the hooks object using `countHooksInFile()` [src/config-reader.ts:80-91]().

**Sources:** [src/config-reader.ts:38-50](), [src/config-reader.ts:52-67](), [src/config-reader.ts:69-78](), [src/config-reader.ts:110-139](), [src/config-reader.ts:107-108](), [src/config-reader.ts:141-148](), [src/config-reader.ts:80-91]()

---

## External Usage Sidecar

Claude-hud supports tracking account-level usage (e.g., "5-hour" or "7-day" limits) via an external JSON snapshot. This is useful for users running custom scripts that monitor Anthropic API usage.

### Data Flow: `getUsageFromExternalSnapshot`

```mermaid
graph LR
    Config["HudConfig.display.externalUsagePath"]
    FS_Read["fs.readFileSync(snapshotPath)"]
    ParseJSON["JSON.parse(rawContent)"]
    ValidateSnapshot["parseScopedWindows(parsedContent)"]
    FreshnessCheck["Check UpdatedAt vs externalUsageFreshnessMs"]
    Result["UsageData { fiveHour, sevenDay, fiveHourResetAt, sevenDayResetAt }"]

    Config -- absolute path --> FS_Read
    FS_Read -- JSON string --> ParseJSON
    ParseJSON -- parsed object --> ValidateSnapshot
    ValidateSnapshot -- validated UsageData --> FreshnessCheck
    FreshnessCheck -- "Fresh & Valid" --> Result
    FreshnessCheck -- "Stale or Invalid" --> NullResult["null"]
```

**Implementation Details:**
-   **Path**: The path to the external usage snapshot file is configured via `config.display.externalUsagePath` [dist/external-usage.js:193](). It must be an absolute path [dist/external-usage.js:194]().
-   **Reading**: `getUsageFromExternalSnapshot()` [dist/external-usage.js:192-245]() reads the JSON file.
-   **Parsing and Validation**: The content is parsed and validated by `parseScopedWindows()` [dist/external-usage.js:200]() to extract `fiveHour` and `sevenDay` usage percentages and their reset times.
-   **Freshness**: Snapshots older than `config.display.externalUsageFreshnessMs` are ignored to prevent displaying stale data [dist/external-usage.js:202-204]().
-   **Normalization**: Percentages are rounded and clamped between 0-100 by `parseUsagePercent()` [src/external-usage.ts:18-23]().

### Data Flow: `writeExternalUsageSnapshot`

```mermaid
graph TD
    UsageDataInput["UsageData (from stdin)"]
    ConfigWritePath["HudConfig.display.externalUsageWritePath"]
    ResolvePath["resolveSnapshotWritePath(ConfigWritePath)"]
    SnapshotFromUsage["snapshotFromUsage(UsageDataInput, now)"]
    ShouldWrite["shouldWriteSnapshot(snapshotPath, newSnapshot, now)"]
    WriteTempFile["writeFileSync(tmpPath, JSON.stringify(snapshot))"]
    RenameFile["renameSync(tmpPath, snapshotPath)"]
    SetPermissions["chmodSync(snapshotPath, 0o600)"]
    Success["true"]
    Failure["false"]

    UsageDataInput --> SnapshotFromUsage
    ConfigWritePath --> ResolvePath
    ResolvePath -- valid absolute .json path --> ShouldWrite
    ResolvePath -- invalid path --> Failure
    SnapshotFromUsage --> ShouldWrite
    ShouldWrite -- "No (identical or throttled)" --> Failure
    ShouldWrite -- "Yes (different or stale)" --> WriteTempFile
    WriteTempFile --> RenameFile
    RenameFile --> SetPermissions
    SetPermissions --> Success
    WriteTempFile -- error --> CleanupTemp["rmSync(tmpPath)"]
    CleanupTemp --> Failure
```

**Implementation Details:**
-   **Path**: The target file path is specified by `config.display.externalUsageWritePath` [src/external-usage.ts:218](). It must be an absolute path ending in `.json` [src/external-usage.ts:200-202]().
-   **Throttling**: `writeExternalUsageSnapshot()` [src/external-usage.ts:217-245]() uses `EXTERNAL_USAGE_WRITE_THROTTLE_MS` (30 seconds) [src/external-usage.ts:12](). It only writes if the file doesn't exist, is older than the throttle, or if the content has changed [src/external-usage.ts:171-173]().
-   **Atomic Write**: It writes to a temporary file (`.tmp`) and then renames it to the final destination [src/external-usage.ts:235-237](). This ensures that the snapshot file is always valid and prevents corruption if the process is interrupted.
-   **Permissions**: The file is written with `0o600` permissions for security [src/external-usage.ts:234](), [src/external-usage.ts:238]().
-   **Data Structure**: The snapshot includes `updated_at`, `five_hour` (with `used_percentage` and `resets_at`), and `seven_day` (with `used_percentage` and `resets_at`) [src/external-usage.ts:94-105]().

**Sources:** [src/external-usage.ts:18-23](), [src/external-usage.ts:94-105](), [src/external-usage.ts:12](), [src/external-usage.ts:171-173](), [src/external-usage.ts:200-202](), [src/external-usage.ts:217-245](), [src/external-usage.ts:234](), [src/external-usage.ts:235-237](), [src/external-usage.ts:238](), [dist/external-usage.js:192-245](), [dist/external-usage.js:193](), [dist/external-usage.js:194](), [dist/external-usage.js:200]()

---

## Memory Usage

The HUD can display system memory usage, providing insights into the overall system load.

### `getMemoryUsage()` Function

The `getMemoryUsage()` function [src/memory.ts:81-104]() is responsible for collecting memory statistics. It returns a `Promise<MemoryInfo | null>`, where `MemoryInfo` includes `totalBytes`, `usedBytes`, `freeBytes`, and `usedPercent` [src/memory.ts:5-6]().

### Platform-Specific Implementations

The `readMemory` function, which `getMemoryUsage()` calls, is dynamically assigned based on the operating system [src/memory.ts:76-79]():

-   **macOS**: `readMacOSMemory()` [src/memory.ts:59-74]() executes the `/usr/bin/vm_stat` command [src/memory.ts:61]() and parses its output using `parseVmStat()` [src/memory.ts:11-26](). It calculates used memory from "active" and "wired" pages.
-   **Linux**: `readLinuxMemory()` [src/memory.ts:49-57]() reads `/proc/meminfo` [src/memory.ts:51]() and parses it with `parseLinuxMeminfo()` [src/memory.ts:28-42]() to extract `MemTotal` and `MemAvailable`.
-   **Other/Fallback**: `readDefaultMemory()` [src/memory.ts:44-47]() uses Node.js's built-in `os.totalmem()` and `os.freemem()` [src/memory.ts:45-46]().

### Formatting

The `formatBytes()` function [src/memory.ts:106-122]() converts byte counts into human-readable strings (e.g., "1.2 GB").

**Sources:** [src/memory.ts:5-6](), [src/memory.ts:11-26](), [src/memory.ts:28-42](), [src/memory.ts:44-47](), [src/memory.ts:49-57](), [src/memory.ts:59-74](), [src/memory.ts:76-79](), [src/memory.ts:81-104](), [src/memory.ts:106-122]()

---

## Performance Characteristics

| Operation | Complexity | Strategy |
|-----------|------------|----------|
| **Cache Check** | O(S) | Stat S sentinel paths (fast) |
| **CLAUDE.md** | O(1) | `fs.existsSync` |
| **Rules Scan** | O(N) | Recursive walk (only on cache miss, with limits) |
| **MCP/Hooks** | O(K) | JSON parse (only on cache miss) |
| **External Usage Read** | O(1) | `fs.readFileSync` (single file) |
| **External Usage Write** | O(1) | `fs.writeFileSync` (single file, throttled) |
| **Memory Usage** | O(1) | `os` module calls or `execFileSync` (fast system calls) |

**Sources:** [src/config-reader.ts:179-194](), [src/config-reader.ts:233-255](), [src/config-reader.ts:258-316](), [src/config-reader.ts:110-139](), [src/external-usage.ts:192-245](), [src/external-usage.ts:217-245](), [src/memory.ts:81-104]()

---

# Page: Git and Jujutsu Status

# Git and Jujutsu Status

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/git.d.ts](dist/git.d.ts)
- [dist/git.d.ts.map](dist/git.d.ts.map)
- [dist/git.js](dist/git.js)
- [dist/git.js.map](dist/git.js.map)
- [src/extra-cmd.ts](src/extra-cmd.ts)
- [src/git-runner.ts](src/git-runner.ts)
- [src/git.ts](src/git.ts)
- [src/jj.ts](src/jj.ts)
- [src/render/vcs-status.ts](src/render/vcs-status.ts)
- [src/windows-git-worker.ts](src/windows-git-worker.ts)
- [tests/extra-cmd.test.js](tests/extra-cmd.test.js)
- [tests/git-runner.test.js](tests/git-runner.test.js)
- [tests/git.test.js](tests/git.test.js)
- [tests/jj.test.js](tests/jj.test.js)

</details>



This page details how the Claude HUD collects and displays version control system (VCS) status information, specifically for Git and Jujutsu (jj) repositories. It covers the underlying mechanisms for executing VCS commands, parsing their output, and abstracting the status for rendering.

## VCS Data Collection Overview

The HUD integrates with Git and Jujutsu to provide real-time status updates in the statusline. This includes information such as the current branch, whether the repository is dirty, the number of commits ahead or behind the upstream, and file-level changes (additions, modifications, deletions). For Jujutsu, it also indicates conflicts.

The core logic for interacting with Git resides in `src/git.ts` [src/git.ts](), while Jujutsu interaction is handled by `src/jj.ts` [src/jj.ts](). Both leverage a common `GitCommandRunner` abstraction defined in `src/git-runner.ts` [src/git-runner.ts]() to execute VCS commands safely and efficiently.

### Git Status Data (`GitStatus`)

The `GitStatus` interface [src/git.ts:26-38]() defines the structure for collected Git information:
- `branch`: The current branch name or a detached HEAD identifier.
- `isDirty`: A boolean indicating if there are uncommitted changes.
- `ahead`: Number of commits the local branch is ahead of its upstream.
- `behind`: Number of commits the local branch is behind its upstream.
- `fileStats`: Optional detailed file statistics (modified, added, deleted, untracked files).
- `lineDiff`: Optional total line additions and deletions across all modified files.
- `branchUrl`: Optional URL to the branch on a platform like GitHub.
- `vcs`: Indicates which VCS produced the status (defaults to 'git' if undefined).
- `conflict`: For Jujutsu, indicates an unresolved conflict.

### Jujutsu Status Data

Jujutsu status is also represented by the `GitStatus` interface [src/git.ts:26-38](), with the `vcs` field set to `'jj'` and the `conflict` field used to indicate unresolved conflicts.

## Git Command Runner

The `GitCommandRunner` [src/git-runner.ts:14-17]() is an abstraction that allows the HUD to execute Git commands. It provides a `run` method to execute a command with arguments and a timeout, and a `close` method to clean up resources.

### Direct Git Runner

On non-Windows platforms, the `DirectGitRunner` [src/git-runner.ts:61-80]() directly executes Git commands using `node:child_process.execFile` [src/git-runner.ts:65](). It sets up a sanitized environment to prevent interactive prompts and optional locks [src/git-runner.ts:53-58]().

### Windows Git Worker

Due to potential issues with `execFile` on Windows (e.g., process tree management, long-running processes), a dedicated `WindowsGitRunner` [src/git-runner.ts:82-195]() is used. This runner spawns a separate worker process (`src/windows-git-worker.ts` [src/windows-git-worker.ts]()) that handles Git command execution. This worker process communicates with the main HUD process via IPC [src/git-runner.ts:98-99]().

#### Windows Git Worker Architecture

The `WindowsGitRunner` manages a child process that runs `windows-git-worker.js`. This worker process is responsible for:
1. Receiving `run` requests from the main process, including the command, arguments, CWD, and timeout [src/git-runner.ts:20-25]().
2. Spawning the actual `git.exe` process [src/windows-git-worker.ts:138-144]() and capturing its stdout.
3. Handling timeouts and maximum output buffer limits [src/windows-git-worker.ts:160-162]().
4. Sending back results (stdout or error) to the main process via IPC [src/windows-git-worker.ts:107-113]().
5. Gracefully shutting down or forcefully terminating Git processes and itself [src/windows-git-worker.ts:116-119]().

This architecture ensures that long-running or misbehaving Git commands on Windows do not block or crash the main HUD process.

```mermaid
graph TD
    A[Main HUD Process] -->|Requests Git Status| B(createGitRunner(cwd))
    B -->|Platform Check| C{Is Windows?}
    C -->|No| D[DirectGitRunner]
    C -->|Yes| E[WindowsGitRunner]
    D -->|execFile 'git'| F[Git Executable]
    E -->|Spawns Worker Process| G[windows-git-worker.js]
    G -->|IPC Messages (run, cancel, shutdown)| H[Git Executable]
    H -->|stdout/stderr| G
    G -->|IPC Messages (result)| E
    F -->|stdout/stderr| D
    D -->|GitStatus| A
    E -->|GitStatus| A
```
**Diagram: Git Command Execution Flow**
Sources: [src/git-runner.ts:209-213](), [src/git-runner.ts:61-80](), [src/git-runner.ts:82-195](), [src/windows-git-worker.ts:138-144](), [src/windows-git-worker.ts:107-113]()

## Git Status Retrieval (`src/git.ts`)

The `src/git.ts` module provides functions to retrieve Git-specific information.

### `getGitBranch(cwd?: string)`

This asynchronous function [src/git.ts:40-53]() returns the current branch name or a representation of a detached HEAD.
It uses `git rev-parse --abbrev-ref HEAD` [src/git.ts:147-150]() to get the branch name. If it's a detached HEAD, it attempts to find a tag using `git describe --tags --exact-match HEAD` [src/git.ts:157-160]() or falls back to a short commit SHA using `git rev-parse --short HEAD` [src/git.ts:167-170]().

### `getGitStatus(cwd?: string)`

This is the main function [src/git.ts:55-144]() for retrieving comprehensive Git status. It performs several Git commands:
1. **Branch Name**: Calls `resolveGitRef` [src/git.ts:62]() (which is used by `getGitBranch`) to get the current branch.
2. **Dirty State and File Stats**: Executes `git status --porcelain` [src/git.ts:70-73]() to determine if the repository is dirty and to parse file changes. The `parseFileStats` function [src/git.ts:192-211]() processes the porcelain output to count modified, added, deleted, and untracked files.
3. **Line Diffs**: If the repository is dirty, it runs `git diff --numstat HEAD` [src/git.ts:87-89]() to get line-level changes (additions/deletions) for each file and a total. The `parseNumstat` function [src/git.ts:250-269]() handles this output.
4. **Ahead/Behind Counts**: Uses `git rev-list --left-right --count @{upstream}...HEAD` [src/git.ts:105-107]() to determine how many commits the local branch is ahead or behind its upstream.
5. **GitHub Branch URL**: Attempts to construct a GitHub branch URL by parsing the `origin` remote URL [src/git.ts:121-132]().

```mermaid
graph TD
    A[getGitStatus(cwd)] --> B{createGitRunner(cwd)}
    B --> C[resolveGitRef(runner)]
    C --> D{git rev-parse --abbrev-ref HEAD}
    D --> E{git describe --tags --exact-match HEAD}
    E --> F{git rev-parse --short HEAD}
    F --> G[Branch Name]

    A --> H{git status --porcelain}
    H --> I[parseFileStats(output)]
    I --> J[isDirty, FileStats]

    J --> K{If isDirty: git diff --numstat HEAD}
    K --> L[parseNumstat(output)]
    L --> M[LineDiff, perFileDiff]
    M --> N[applyLineDiffsToFiles(FileStats, perFileDiff)]

    A --> O{git rev-list --left-right --count @{upstream}...HEAD}
    O --> P[Ahead/Behind Counts]

    A --> Q{git remote get-url origin}
    Q --> R[Build GitHub Branch URL]

    G & J & N & P & R --> S[Return GitStatus Object]
```
**Diagram: Git Status Data Flow**
Sources: [src/git.ts:55-144](), [src/git.ts:147-173](), [src/git.ts:192-211](), [src/git.ts:250-269](), [src/git.ts:271-280](), [src/git.ts:105-107](), [src/git.ts:121-132]()

## Jujutsu Status Retrieval (`src/jj.ts`)

The `src/jj.ts` module provides similar functionality for Jujutsu repositories.

### `getJjStatus(cwd?: string)`

This function [src/jj.ts:10-100]() retrieves Jujutsu status. It uses `jj log -r @ --template '...' --limit 1` [src/jj.ts:20-22]() to get the current commit's description and branch information. It also checks for conflicts using `jj diff --summary --color=never` [src/jj.ts:40-42]() and parses the output to determine if there are any unresolved conflicts.

The `getJjStatus` function returns a `GitStatus` object [src/git.ts:26-38]() with `vcs: 'jj'` and the `conflict` field populated.

## VCS Status Abstraction (`src/render/vcs-status.ts`)

The `src/render/vcs-status.ts` module provides the `getVcsDisplayState` function [src/render/vcs-status.ts:23-50]() which acts as an abstraction layer for rendering VCS status. It takes a `GitStatus` object (which can represent either Git or Jujutsu status) and the HUD configuration, then returns a `VcsDisplayState` object [src/render/vcs-status.ts:6-17]().

This function is crucial for:
- **VCS-specific Configuration**: It applies configuration settings (`gitStatus` or `jjStatus` from `HudConfig`) to determine which elements (e.g., dirty state, ahead/behind counts, file stats, conflicts) should be displayed based on the active VCS.
- **Sanitization**: It sanitizes the branch name using `sanitizeDisplayText` [src/render/vcs-status.ts:40]() to prevent terminal escape injection.
- **Unified Display State**: It provides a consistent interface (`VcsDisplayState`) for the rendering system, regardless of whether the underlying VCS is Git or Jujutsu. For example, `ahead` and `behind` counts are only included if `showAheadBehind` is enabled for Git, and `conflict` is only included if `showConflicts` is enabled for Jujutsu.

```mermaid
graph TD
    A[RenderContext] --> B{getVcsDisplayState(GitStatus, HudConfig)}
    B --> C{Check status.vcs}
    C -->|vcs = 'git'| D[Apply gitStatus config]
    C -->|vcs = 'jj'| E[Apply jjStatus config]
    D --> F[Filter/Transform GitStatus]
    E --> F
    F --> G[VcsDisplayState]
    G --> H[Rendering System]
```
**Diagram: VCS Display State Resolution**
Sources: [src/render/vcs-status.ts:23-50](), [src/render/vcs-status.ts:6-17](), [src/git.ts:26-38]()

---

# Page: Auth, Version and Extra Commands

# Auth, Version and Extra Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/extra-cmd.d.ts](dist/extra-cmd.d.ts)
- [dist/extra-cmd.d.ts.map](dist/extra-cmd.d.ts.map)
- [dist/extra-cmd.js](dist/extra-cmd.js)
- [dist/extra-cmd.js.map](dist/extra-cmd.js.map)
- [dist/version.d.ts](dist/version.d.ts)
- [dist/version.d.ts.map](dist/version.d.ts.map)
- [dist/version.js](dist/version.js)
- [dist/version.js.map](dist/version.js.map)
- [src/auth.ts](src/auth.ts)
- [src/extra-cmd.ts](src/extra-cmd.ts)
- [src/git.ts](src/git.ts)
- [src/version.ts](src/version.ts)
- [tests/auth.test.js](tests/auth.test.js)
- [tests/extra-cmd.test.js](tests/extra-cmd.test.js)
- [tests/git.test.js](tests/git.test.js)
- [tests/version.test.js](tests/version.test.js)

</details>



This page details the implementation of authentication detection, Claude Code versioning, and the execution of custom "extra commands" within the `claude-hud` plugin. It covers how the HUD securely identifies the user's authentication method, determines the version of the Claude Code CLI, and allows for user-defined commands to display custom information.

## Authentication Detection and Secure Cache

The HUD displays information about the user's Claude Code authentication method and user identity. This information is derived from the `claude.json` configuration file, which contains details about the `oauthAccount` if the user is logged in via OAuth, or it indicates if an API key is being used. To prevent performance overhead from repeatedly parsing `claude.json` and to ensure security, the derived authentication information is cached.

### Data Flow

1.  **`readAuthInfo()`**: This is the primary entry point for retrieving authentication information [src/auth.ts:200-201]().
2.  **Cache Check**: It first attempts to read from a secure disk cache [src/auth.ts:202-203]().
    *   If a valid, unexpired cache entry exists and matches the `claude.json` file's metadata (mtime, ctime, size, dev, ino), the cached `AuthInfo` is returned [src/auth.ts:204-219]().
3.  **`claude.json` Reading**: If the cache is invalid or missing, `readAuthInfo()` attempts to locate and read the `claude.json` file [src/auth.ts:220-230]().
    *   The path to `claude.json` is resolved using `getClaudeConfigJsonPath()` [src/auth.ts:220-220]().
    *   The file is read, and its metadata is captured [src/auth.ts:222-223]().
4.  **`deriveAuthInfo()`**: The content of `claude.json` is passed to `deriveAuthInfo()` for parsing [src/auth.ts:231-231]().
    *   This function first checks for the presence of `ANTHROPIC_API_KEY` in the environment variables [src/auth.ts:69-73](). If present, it takes precedence, and `API_KEY_AUTH_INFO` is returned.
    *   Otherwise, it parses the `oauthAccount` block from the `claude.json` content [src/auth.ts:75-83]().
    *   It extracts `organizationType` and `organizationRateLimitTier` to form the `method` string (e.g., "Claude Max 20x", "Claude Pro") [src/auth.ts:85-95]().
    *   The `user` is derived from `emailAddress` (local part) or `displayName` [src/auth.ts:97-98]().
    *   All extracted string values are sanitized using `sanitizeDisplayText()` to prevent terminal escape injection [src/auth.ts:29-31]().
5.  **Cache Writing**: The newly derived `AuthInfo` and the `claude.json` file's metadata are written to the secure disk cache [src/auth.ts:233-234]().

### Key Functions and Classes

*   `AuthInfo` interface: Defines the structure of the authentication data (`method` and `user`) [src/auth.ts:15-18]().
*   `deriveAuthInfo(claudeJson: unknown, env: NodeJS.ProcessEnv)`: A pure function that parses `claude.json` content and environment variables to produce `AuthInfo` [src/auth.ts:68-101]().
*   `readAuthInfo()`: The main asynchronous function to retrieve `AuthInfo`, incorporating caching logic [src/auth.ts:200-240]().
*   `AuthCacheEntry` interface: Describes the structure of the cached authentication data, including file metadata for cache invalidation [src/auth.ts:109-117]().
*   `readAuthCache(homeDir: string)`: Reads and validates the authentication cache from disk [src/auth.ts:136-174]().
*   `writeAuthCache(homeDir: string, entry: AuthCacheEntry)`: Writes the authentication data to a secure disk cache using a write-then-rename strategy to prevent data corruption [src/auth.ts:176-200]().
*   `sanitizeValue(value: string)`: Strips ANSI sequences and control characters from strings to prevent terminal injection [src/auth.ts:29-31]().

### Authentication Data Flow
```mermaid
graph TD
    A[HUD Plugin] --> B{readAuthInfo()};
    B --> C{Check Disk Cache};
    C -- Cache Hit & Valid --> D[Return Cached AuthInfo];
    C -- Cache Miss or Invalid --> E{Read claude.json};
    E -- File Content & Metadata --> F{deriveAuthInfo(claudeJson, process.env)};
    F -- ANTHROPIC_API_KEY present --> G[Return API_KEY_AUTH_INFO];
    F -- No API Key --> H[Parse oauthAccount];
    H -- Extract method & user --> I[Sanitize Values];
    I --> J[Return Derived AuthInfo];
    J --> K{Write to Disk Cache};
    K --> D;
    E -- File Not Found/Error --> L[Return EMPTY_AUTH_INFO];
    L --> D;

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#afa,stroke:#333,stroke-width:2px
    style E fill:#fcc,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#afa,stroke:#333,stroke-width:2px
    style H fill:#fcc,stroke:#333,stroke-width:2px
    style I fill:#fcc,stroke:#333,stroke-width:2px
    style J fill:#afa,stroke:#333,stroke-width:2px
    style K fill:#bbf,stroke:#333,stroke-width:2px
    style L fill:#afa,stroke:#333,stroke-width:2px
```
Sources: [src/auth.ts:15-240](), [tests/auth.test.js:25-79]()

## Claude Code Version Detection

The HUD needs to know the version of the Claude Code CLI to potentially adapt its behavior or display. This process involves executing the `claude --version` command and parsing its output. To optimize performance and avoid repeated external process calls, the version information is cached.

### Data Flow

1.  **`getClaudeCodeVersion()`**: This is the main function to retrieve the Claude Code version [src/version.ts:236-236]().
2.  **Disk Cache Check**: It first attempts to read a cached version from a file (`.claude-code-version-cache.json`) [src/version.ts:238-238]().
    *   If a valid cache entry exists and the resolved Claude binary's path and modification time (`mtimeMs`) match the cached metadata, the cached version is returned [src/version.ts:176-192]().
3.  **Binary Resolution**: If the cache is invalid or missing, the system attempts to resolve the `claude` binary's path.
    *   `resolveClaudeBinaryFromPath()`: Searches `process.env.PATH` for an executable named `claude` [src/version.ts:177-204]().
    *   `statResolvedBinary()`: Retrieves file metadata (path, `mtimeMs`) for the resolved binary [src/version.ts:73-89]().
4.  **Execute `claude --version`**: If no valid cache is found, the `claude --version` command is executed.
    *   `_getClaudeVersionInvocation()`: Determines the correct command and arguments to execute based on the platform (e.g., `cmd.exe /c "claude.cmd --version"` on Windows for `.cmd` files, or direct execution otherwise) [src/version.ts:216-234]().
    *   `execFileImpl()`: Executes the command with a timeout [src/version.ts:250-256]().
5.  **Parse Output**: The `stdout` from the command execution is passed to `_parseClaudeCodeVersion()` [src/version.ts:257-257]().
    *   `_parseClaudeCodeVersion()`: Extracts the version string using a regular expression (e.g., `2.1.81`, `2.2.0-beta.1+abc123`) [src/version.ts:206-214]().
6.  **Cache Writing**: The newly obtained version, along with the resolved binary's path and `mtimeMs`, is written to the disk cache [src/version.ts:260-264]().

### Key Functions and Classes

*   `getClaudeCodeVersion()`: The main asynchronous function to retrieve the Claude Code version, handling caching and execution [src/version.ts:236-265]().
*   `_parseClaudeCodeVersion(output: string)`: Parses the raw output of `claude --version` to extract the semantic version string [src/version.ts:206-214]().
*   `_getClaudeVersionInvocation(binaryPath: string, platform: NodeJS.Platform, windowsCmd: string)`: Constructs the appropriate command and arguments for executing `claude --version` based on the operating system and binary type [src/version.ts:216-234]().
*   `resolveClaudeBinaryFromPath()`: Locates the `claude` executable in the system's `PATH` environment variable [src/version.ts:177-204]().
*   `statResolvedBinary(binaryPath: string)`: Retrieves file system metadata (path, `mtimeMs`) for a given binary path [src/version.ts:73-89]().
*   `readVersionCache(homeDir: string)`: Reads and validates the version cache from disk [src/version.ts:91-114]().
*   `writeVersionCache(homeDir: string, cache: VersionCacheFile)`: Writes the version information to a secure disk cache [src/version.ts:116-138]().
*   `VersionCacheFile` type: Defines the structure of the cached version data, including binary path and `mtimeMs` for cache invalidation [src/version.ts:30-35]().

### Claude Code Version Detection Flow
```mermaid
graph TD
    A[HUD Plugin] --> B{getClaudeCodeVersion()};
    B --> C{Read Disk Cache};
    C -- Cache Hit & Valid --> D[Return Cached Version];
    C -- Cache Miss or Invalid --> E{Resolve Claude Binary Path};
    E -- Binary Path & mtimeMs --> F{Execute "claude --version"};
    F -- stdout --> G{_parseClaudeCodeVersion(output)};
    G -- Version String --> H[Return Version];
    H --> I{Write to Disk Cache};
    I --> D;
    E -- Binary Not Found/Error --> J[Return undefined];
    J --> D;
    F -- Execution Error/Timeout --> J;

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#afa,stroke:#333,stroke-width:2px
    style E fill:#fcc,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#fcc,stroke:#333,stroke-width:2px
    style H fill:#afa,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#afa,stroke:#333,stroke-width:2px
```
Sources: [src/version.ts:30-265](), [tests/version.test.js:32-80]()

## Extra Commands

The `claude-hud` plugin supports an `--extra-cmd` argument, allowing users to specify a custom shell command whose output will be displayed in the HUD. This feature is opt-in for security reasons and includes safeguards for output sanitization and length.

### Implementation Details

1.  **Enabling Extra Commands**: The `--extra-cmd` feature is disabled by default. It must be explicitly enabled by setting the environment variable `CLAUDE_HUD_ALLOW_EXTRA_CMD` to a truthy value (e.g., `1`, `true`, `yes`, `on`) [src/extra-cmd.ts:19-22](). This prevents arbitrary command execution without user consent.
2.  **Parsing the Argument**:
    *   `parseExtraCmdArg(argv: string[], env: NodeJS.ProcessEnv)`: This function scans `process.argv` for the `--extra-cmd` argument [src/extra-cmd.ts:36-77]().
    *   It supports both `--extra-cmd="command"` and `--extra-cmd "command"` syntaxes [src/extra-cmd.ts:43-73]().
    *   If `CLAUDE_HUD_ALLOW_EXTRA_CMD` is not enabled, a warning is logged, and `null` is returned [src/extra-cmd.ts:45-48]().
3.  **Executing the Command**:
    *   `runExtraCmd(cmd: string, timeout: number)`: This asynchronous function executes the provided command using `node:child_process.exec` [src/extra-cmd.ts:91-97]().
    *   It has a default timeout of 3 seconds (`TIMEOUT_MS`) and a maximum buffer size of 10KB (`MAX_BUFFER`) to prevent resource exhaustion [src/extra-cmd.ts:8-10]().
    *   **Security Note**: The `cmd` parameter is sourced directly from user-provided CLI arguments. Since the user controls their own shell, shell injection is not a concern here; it's intentional user input [src/extra-cmd.ts:87-90]().
4.  **Parsing and Sanitizing Output**:
    *   The command's `stdout` is processed.
    *   **JSON Output**: If the output is valid JSON with a `label` field (e.g., `{ "label": "My Custom Status" }`), that `label` is extracted [src/extra-cmd.ts:105-114]().
    *   **Plain Text Output**: If the output is not valid JSON, the last non-empty line of the `stdout` is used as the label [src/extra-cmd.ts:118-122](), via `summarizePlainOutput()` [src/extra-cmd.ts:147-154]().
    *   `sanitize(input: string)`: All extracted labels are passed through `sanitizeDisplayText()` to strip ANSI escape codes, control characters, and Bidi controls. This prevents malicious commands from injecting terminal escape sequences into the HUD [src/extra-cmd.ts:28-30]().
    *   The label is truncated to `MAX_LABEL_LENGTH` (50 characters) with an ellipsis if it's too long [src/extra-cmd.ts:129-131]().
5.  **Error Handling**: Command execution errors, timeouts, or empty/invalid output result in `null` being returned, preventing the HUD from displaying erroneous or stale information [src/extra-cmd.ts:134-144]().

### Key Functions

*   `isExtraCmdAllowed(env: NodeJS.ProcessEnv)`: Checks if the `CLAUDE_HUD_ALLOW_EXTRA_CMD` environment variable is set to enable the feature [src/extra-cmd.ts:19-22]().
*   `parseExtraCmdArg(argv: string[], env: NodeJS.ProcessEnv)`: Extracts the command string from `process.argv` [src/extra-cmd.ts:36-77]().
*   `runExtraCmd(cmd: string, timeout: number)`: Executes the shell command and processes its output [src/extra-cmd.ts:91-145]().
*   `sanitize(input: string)`: Cleans the command output to prevent terminal injection [src/extra-cmd.ts:28-30]().
*   `summarizePlainOutput(output: string)`: Extracts the last non-empty line from plain text output [src/extra-cmd.ts:147-154]().

Sources: [src/extra-cmd.ts:1-154](), [tests/extra-cmd.test.js:121-160]()

---

# Page: Rendering System

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/render/index.d.ts.map](dist/render/index.d.ts.map)
- [dist/render/index.js](dist/render/index.js)
- [dist/render/index.js.map](dist/render/index.js.map)
- [src/render/index.ts](src/render/index.ts)
- [src/render/lines/index.ts](src/render/lines/index.ts)
- [src/render/width.ts](src/render/width.ts)
- [src/utils/terminal.ts](src/utils/terminal.ts)
- [tests/render-width.test.js](tests/render-width.test.js)
- [tests/terminal.test.js](tests/terminal.test.js)

</details>



## Purpose and Scope

The rendering system transforms aggregated session data into formatted terminal output displayed in Claude Code's statusline. This system takes a `RenderContext` object containing all parsed data and produces up to four lines of ANSI-formatted text, each conditionally shown based on data availability.

This page covers the rendering architecture, coordinator pattern, and output formatting logic including terminal width handling. For detailed documentation of individual line renderers, see:
- [Session Line](#4.1) — The compact session line renderer: model badge, context bar, project/VCS, counts, usage, tokens, duration and cost segments plus first-line ordering.
- [Tools Line](#4.2) — Rendering running and completed tools, skills and MCP activity lines.
- [Agents Line](#4.3) — Agent/subagent status rendering: types, models, elapsed time, background agents.
- [Todos Line](#4.4) — Todo item rendering with progress tracking and status icons.
- [Colors and Formatting](#4.5) — ANSI colors, threshold-based color transitions, progress bars, status icons, color overrides, grapheme/CJK width measurement, truncation, wrapping and OSC 8 hyperlinks.
- [Project, Identity and Environment Lines](#4.6) — Project path formatting and added dirs, identity/model/advisor/auth segments, label alignment, environment counts and memory line.
- [Usage, Cost and Time Lines](#4.7) — Rate-limit/usage window rendering (5h, 7d, model-scoped), cost estimation and daily cost ledger, prompt-cache clock, session time and reset-time formatting.
- [Internationalization](#4.8) — The i18n subsystem: translation key types, en/zh-Hans/zh-Hant catalogs, language selection and CJK-aware rendering implications.

Sources: [src/render/index.ts:1-17](), [src/types.ts:49-57]()

---

## Rendering Architecture

The rendering system employs a **coordinator pattern** where a central orchestrator (`src/render/index.ts`) invokes individual line renderers based on data presence. Each line renderer is a pure function that accepts `RenderContext` and returns either a formatted string or `null`.

### Coordinator Pattern

```mermaid
graph TB
    RC["RenderContext<br/>(aggregated data)"]
    Coordinator["render()<br/>src/render/index.ts"]
    
    Session["renderSessionLine()<br/>src/render/session-line.ts"]
    Tools["renderToolsLine()<br/>src/render/tools-line.ts"]
    Agents["renderAgentsLine()<br/>src/render/agents-line.ts"]
    Todos["renderTodosLine()<br/>src/render/todos-line.ts"]
    Identity["renderIdentityLine()<br/>src/render/lines/identity.ts"]
    Project["renderProjectLine()<br/>src/render/lines/project.ts"]
    AddedDirs["renderAddedDirsLine()<br/>src/render/lines/added-dirs.ts"]
    GitFiles["renderGitFilesLine()<br/>src/render/lines/project.ts"]
    Environment["renderEnvironmentLine()<br/>src/render/lines/environment.ts"]
    PromptCache["renderPromptCacheLine()<br/>src/render/lines/prompt-cache.ts"]
    Usage["renderUsageLine()<br/>src/render/lines/usage.ts"]
    Memory["renderMemoryLine()<br/>src/render/lines/memory.ts"]
    SessionTokens["renderSessionTokensLine()<br/>src/render/lines/session-tokens.ts"]
    Compactions["renderCompactionsLine()<br/>src/render/lines/compactions.ts"]
    SessionTime["renderSessionTimeLine()<br/>src/render/lines/session-time.ts"]
    Skills["renderSkillsLine()<br/>src/render/skills-mcp-line.ts"]
    Mcp["renderMcpLine()<br/>src/render/skills-mcp-line.ts"]
    
    Stdout["stdout<br/>(multi-line output)"]
    
    RC --> Coordinator
    
    Coordinator -->|"always"| Session
    Coordinator -->|"if tools exist"| Tools
    Coordinator -->|"if agents active"| Agents
    Coordinator -->|"if todos exist"| Todos
    Coordinator -->|"various conditions"| Identity
    Coordinator -->|"various conditions"| Project
    Coordinator -->|"various conditions"| AddedDirs
    Coordinator -->|"various conditions"| GitFiles
    Coordinator -->|"various conditions"| Environment
    Coordinator -->|"various conditions"| PromptCache
    Coordinator -->|"various conditions"| Usage
    Coordinator -->|"various conditions"| Memory
    Coordinator -->|"various conditions"| SessionTokens
    Coordinator -->|"various conditions"| Compactions
    Coordinator -->|"various conditions"| SessionTime
    Coordinator -->|"various conditions"| Skills
    Coordinator -->|"various conditions"| Mcp
    
    Session & Tools & Agents & Todos & Identity & Project & AddedDirs & GitFiles & Environment & PromptCache & Usage & Memory & SessionTokens & Compactions & SessionTime & Skills & Mcp --> Stdout
    
    style Coordinator fill:#f9f9f9
    style RC fill:#f9f9f9
    style Stdout fill:#f9f9f9
```

**Diagram: Coordinator invokes line renderers conditionally**

The coordinator never maintains state between invocations. Each render cycle receives a fresh `RenderContext` and produces output deterministically.

Sources: [src/render/index.ts:4-21](), [dist/render/index.js:2-7]()

---

## Render Coordinator and Width Handling

The `render()` function in [src/render/index.ts]() serves as the entry point. Beyond orchestration, it handles terminal width constraints to ensure the statusline doesn't break terminal layouts.

### Terminal Width Logic
The system dynamically adapts its output width using `getTerminalWidth()` which checks `process.stdout.columns`, `process.stderr.columns`, and the `COLUMNS` environment variable in that order [src/utils/terminal.ts:19-33]().

*   **Adaptive Bars**: Progress bars scale based on width (10 cells for wide terminals, 6 for medium, 4 for narrow) [src/utils/terminal.ts:38-47]().
*   **Truncation**: The `truncateToWidth()` function uses a `GRAPHEME_SEGMENTER` to safely truncate strings containing emojis or wide characters without breaking ANSI codes [src/render/index.ts:147-157](). It also handles closing open OSC 8 hyperlinks to prevent terminal rendering issues [src/render/index.ts:129-145]().
*   **Wrapping**: The coordinator can split lines by separators (` | ` or ` │ `) and wrap them into multiple lines if the terminal is too narrow [src/render/index.ts:158-183]().

### Core Rendering Logic

```mermaid
graph LR
    Input["RenderContext"]
    
    subgraph "render() coordinator"
        Check1{"Always true"}
        Check2{"tools.length > 0"}
        Check3{"agents status<br/>=== 'running'"}
        Check4{"todos.length > 0"}
        
        Line1["renderSessionLine()"]
        Line2["renderToolsLine()"]
        Line3["renderAgentsLine()"]
        Line4["renderTodosLine()"]
        OtherLines["renderIdentityLine(), renderProjectLine(), etc."]
    end
    
    subgraph "Post-Processing"
        Width["getTerminalWidth()<br/>src/utils/terminal.ts"]
        Trunc["truncateToWidth()<br/>src/render/index.ts"]
        SplitWrap["splitLineBySeparators()<br/>splitWrapParts()<br/>src/render/index.ts"]
    end
    
    Output["console.log()"]
    
    Input --> Check1 & Check2 & Check3 & Check4
    Check1 --> Line1
    Check2 --> Line2
    Check3 --> Line3
    Check4 --> Line4
    
    Line1 & Line2 & Line3 & Line4 & OtherLines --> Width
    Width --> Trunc
    Trunc --> SplitWrap
    SplitWrap --> Output
```

**Diagram: Rendering pipeline from coordinator to terminal-aware output**

Sources: [src/render/index.ts:250-320](), [src/utils/terminal.ts:19-47](), [tests/render-width.test.js:125-170]()

---

## Conditional Line Rendering

The rendering system uses **progressive disclosure** to minimize visual clutter. Only Line 1 (session info) always appears; other lines conditionally render based on data availability.

### Rendering Conditions

| Line | Renderer Function | Condition | Purpose |
|------|------------------|-----------|---------|
| 1 | `renderSessionLine()` | Always shown | Baseline session metadata |
| 2 | `renderToolsLine()` | `transcript.tools.length > 0` | Tool activity tracking |
| 3 | `renderAgentsLine()` | Active agents exist (`status === 'running'`) | Subagent monitoring |
| 4 | `renderTodosLine()` | `transcript.todos.length > 0` | Task progress |
| N | `renderIdentityLine()`, etc. | Configured and data available | Various additional status elements |

### Line Renderer Signatures

Each line renderer is a pure function with no side effects. Renderers return `null` when they have no data to display, allowing the coordinator to omit empty lines.

Sources: [src/render/session-line.ts:19-100](), [src/render/tools-line.ts:1-20](), [src/render/agents-line.ts:1-20](), [src/render/todos-line.ts:1-20](), [src/render/lines/index.ts:1-11]()

---

## Data Flow Through Rendering

The rendering pipeline transforms structured data into ANSI-formatted terminal output through a series of pure function calls.

### End-to-End Data Flow

```mermaid
graph TB
    subgraph "Input: RenderContext"
        Stdin["stdin<br/>(StdinData)"]
        Transcript["transcript<br/>(TranscriptData)"]
        Configs["config counts"]
        Git["gitStatus"]
        UsageData["usageData"]
        MemoryInfo["memoryInfo"]
        Config["config"]
    end
    
    subgraph "Processing: Line Renderers"
        Session["renderSessionLine<br/>Uses: stdin, configs, git, usageData, config"]
        Tools["renderToolsLine<br/>Uses: transcript.tools"]
        Agents["renderAgentsLine<br/>Uses: transcript.agents"]
        Todos["renderTodosLine<br/>Uses: transcript.todos"]
        Identity["renderIdentityLine<br/>Uses: stdin, config"]
        Project["renderProjectLine<br/>Uses: stdin, git, config"]
        AddedDirs["renderAddedDirsLine<br/>Uses: stdin, config"]
        GitFiles["renderGitFilesLine<br/>Uses: git, config"]
        Environment["renderEnvironmentLine<br/>Uses: stdin, config"]
        PromptCache["renderPromptCacheLine<br/>Uses: stdin, config"]
        Usage["renderUsageLine<br/>Uses: usageData, config"]
        Memory["renderMemoryLine<br/>Uses: memoryInfo, config"]
        SessionTokens["renderSessionTokensLine<br/>Uses: stdin, config"]
        Compactions["renderCompactionsLine<br/>Uses: stdin, config"]
        SessionTime["renderSessionTimeLine<br/>Uses: sessionDuration, config"]
        Skills["renderSkillsLine<br/>Uses: transcript.skills"]
        Mcp["renderMcpLine<br/>Uses: transcript.mcp"]
    end
    
    subgraph "Utilities"
        Colors["colors.ts<br/>ANSI escape codes"]
        Terminal["terminal.ts<br/>Width detection"]
        Width["width.ts<br/>Grapheme/CJK width"]
        I18n["i18n/index.ts<br/>Translations"]
    end
    
    subgraph "Output: stdout"
        Line1["[Model] ██░░ 45% | project (branch*)"]
        Line2["◐ Edit: file.ts | ✓ Read ×3"]
        Line3["◐ explore [haiku]: Finding code (2m)"]
        Line4["▸ Fix bug (2/5)"]
    end
    
    Stdin --> Session & Identity & Project & AddedDirs & Environment & PromptCache & SessionTokens & Compactions
    Transcript --> Tools & Agents & Todos & Skills & Mcp
    Configs --> Session
    Git --> Session & Project & GitFiles
    UsageData --> Session & Usage
    MemoryInfo --> Memory
    Config --> Session & Identity & Project & AddedDirs & GitFiles & Environment & PromptCache & Usage & Memory & SessionTokens & Compactions & SessionTime & Skills & Mcp
    
    Session & Tools & Agents & Todos & Identity & Project & AddedDirs & GitFiles & Environment & PromptCache & Usage & Memory & SessionTokens & Compactions & SessionTime & Skills & Mcp -.->|uses| Colors
    Session & Tools & Agents & Todos & Identity & Project & AddedDirs & GitFiles & Environment & PromptCache & Usage & Memory & SessionTokens & Compactions & SessionTime & Skills & Mcp -.->|uses| Terminal
    Session & Tools & Agents & Todos & Identity & Project & AddedDirs & GitFiles & Environment & PromptCache & Usage & Memory & SessionTokens & Compactions & SessionTime & Skills & Mcp -.->|uses| Width
    Session & Tools & Agents & Todos & Identity & Project & AddedDirs & GitFiles & Environment & PromptCache & Usage & Memory & SessionTokens & Compactions & SessionTime & Skills & Mcp -.->|uses| I18n
    
    Session --> Line1
    Tools --> Line2
    Agents --> Line3
    Todos --> Line4
    Identity & Project & AddedDirs & GitFiles & Environment & PromptCache & Usage & Memory & SessionTokens & Compactions & SessionTime & Skills & Mcp --> Line1
```

**Diagram: Data flow from RenderContext through utilities to formatted output**

Sources: [src/render/index.ts:250-320](), [src/render/session-line.ts:1-130](), [src/render/colors.ts:1-20](), [src/render/lines/index.ts:1-11]()

---

## Shared Utilities and Formatting

The rendering system relies on shared utility functions to maintain consistent formatting and avoid code duplication.

### colors.ts Module
The [src/render/colors.ts]() module provides ANSI escape code utilities. It includes threshold-based color coding for context usage:
*   **Healthy**: Green bar and percentage.
*   **Warning**: Yellow bar/percentage (default threshold 70%).
*   **Critical**: Red bar/percentage (default threshold 85%), triggers token breakdown display [tests/render.test.js:132-139]().

### Formatters
*   **Model Names**: `formatModelName` handles model overrides and aliases [src/render/session-line.ts:20]().
*   **Context Bar**: `coloredBar` generates the visual progress bar based on adaptive widths [src/render/session-line.ts:38]().
*   **Git Status**: Renders branch names, dirty indicators, and file stats (modified, added, deleted, untracked) [src/render/session-line.ts:80-116]().

Sources: [src/render/colors.ts:1-100](), [src/render/session-line.ts:19-116](), [src/utils/terminal.ts:38-47]()

---

## Performance and Testing

The rendering system is designed for minimal computational overhead, as it executes frequently during active Claude Code sessions.

### Complexity and Efficiency
*   **Complexity**: Total rendering is $O(n)$, where $n$ is the number of active tools/agents/todos (capped by transcript parsing limits).
*   **Width Calculation**: Cached per render cycle to avoid redundant syscalls to the terminal.
*   **Safe Truncation**: Uses `Intl.Segmenter` to avoid slicing in the middle of multi-byte characters or emoji sequences [src/render/index.ts:31-33](). It also correctly handles CJK ambiguous width characters based on the detected language [src/render/width.ts:9-11]().

### Testing Strategy
The system is verified through:
*   **Width Tests**: Ensuring output wraps or truncates correctly on narrow terminals [tests/render-width.test.js:125-170]().
*   **Breakdown Tests**: Verifying that token breakdowns appear/disappear at correct context thresholds [tests/render.test.js:132-157]().
*   **Layout Tests**: Validating `compact` vs `multi-line` element ordering [tests/render.test.js:52-55]().

Sources: [src/render/index.ts:31-33](), [src/render/width.ts:9-11](), [tests/render-width.test.js:1-100](), [tests/render.test.js:132-157]()

---

# Page: Session Line

# Session Line

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/render/session-line.d.ts.map](dist/render/session-line.d.ts.map)
- [dist/render/session-line.js](dist/render/session-line.js)
- [dist/render/session-line.js.map](dist/render/session-line.js.map)
- [src/render/first-line-order.ts](src/render/first-line-order.ts)
- [src/render/lines/project.ts](src/render/lines/project.ts)
- [src/render/lines/usage.ts](src/render/lines/usage.ts)
- [src/render/session-line.ts](src/render/session-line.ts)
- [tests/scoped-usage.test.js](tests/scoped-usage.test.js)

</details>



## Purpose and Scope

The Session Line is the primary status display in the `claude-hud` plugin, rendering the first line of the HUD output. It is the core of the "compact" layout mode [src/render/session-line.ts:32-33](). Unlike conditional lines (Tools, Agents, Todos), the session line provides the persistent identity and resource state of the session: the active model, provider, context window visualization, project path, git status, configuration counts, and usage limits.

For information about the other rendering lines, see **Tools Line (4.2)**, **Agents Line (4.3)**, and **Todos Line (4.4)**. For details on color coding and ANSI formatting utilities, see **Colors and Formatting (4.5)**.

## Display Components

The session line orchestrates multiple data points into a single, information-dense string. The rendering sequence follows a specific order of precedence, which can be customized via the `firstLineOrder` configuration option [src/render/session-line.ts:22]().

| Component | Visibility | Example | Code Reference |
|-----------|------------|---------|----------------|
| **Model & Context** | Always | `[Sonnet | Bedrock] ████░░░░ 22%` | [src/render/session-line.ts:77-85]() |
| **Project & Git** | If `showProject` | `claude-hud git:(main*)` | [src/render/session-line.ts:88-143]() |
| **Session Name** | If `showSessionName` | `sparkling-water-123` | [src/render/session-line.ts:146-148]() |
| **Claude Code Version** | If `showClaudeCodeVersion` | `CC v1.2.3` | [src/render/session-line.ts:150-152]() |
| **Config Counts** | If `> environmentThreshold` | `1 CLAUDE.md 8 rules` | [src/render/session-line.ts:155-176]() |
| **Usage Limits** | If `showUsage` | `quota: 82% resets in 2h` | [src/render/session-line.ts:179-200]() |
| **Cost & Speed** | If `showCost`/`showSpeed` | `$0.05 12 t/s` | [src/render/session-line.ts:203-215]()
| **Auth** | If `showAuth` | `(auth: dev)` | [src/render/session-line.ts:217-220]()
| **Custom Line** | If `customLine` | `(custom text)` | [src/render/session-line.ts:67-70](), [src/render/session-line.ts:222-224]()

**Sources:** [src/render/session-line.ts:32-224](), [src/stdin.ts:3-5]()

## Data Flow and Dependencies

The session line receives its data via the `RenderContext` object [src/types.js:1](). This object is a unified state container populated by the main execution loop.

### Session Line Entity Mapping

The following diagram bridges the visual components to the underlying code entities and data structures.

```mermaid
graph LR
    subgraph "RenderContext (src/types.ts)"
        RC["RenderContext"]
        RC --> STDIN["stdin: StdinData"]
        RC --> TRANS["transcript: TranscriptData"]
        RC --> GIT["gitStatus: GitStatus"]
        RC --> USAGE["usageData: UsageData"]
        RC --> CONFIG["config: HudConfig"]
    end

    subgraph "Logic Entities"
        ModelRes["resolveModelName()\n(src/stdin.ts:3)"]
        ModelFmt["formatModelName()\n(src/stdin.ts:3)"]
        ContextPct["getContextPercent()\n(src/stdin.ts:3)"]
        BufferedPct["getBufferedPercent()\n(src/stdin.ts:3)"]
        VcsState["getVcsDisplayState()\n(src/render/vcs-status.ts:1)"]
        UsageRender["renderUsageLine()\n(src/render/lines/usage.ts:18)"]
        CostRender["renderCostEstimate()\n(src/render/lines/cost.ts:1)"]
        SpeedGet["getOutputSpeed()\n(src/speed-tracker.ts:4)"]
        AuthFmt["formatAuthSegment()\n(src/auth.ts:15)"]
        OrderParts["orderFirstLineParts()\n(src/render/first-line-order.ts:17)"]
    end

    STDIN --> ModelRes
    TRANS --> ModelRes
    CONFIG --> ModelRes
    ModelRes --> ModelFmt
    CONFIG --> ModelFmt
    ModelFmt --> ModelDisplay["formatModelDisplay()\n(src/render/model-display.ts:1)"]

    STDIN --> ContextPct
    STDIN --> BufferedPct
    CONFIG --> BufferedPct

    GIT --> VcsState
    CONFIG --> VcsState

    RC --> UsageRender
    RC --> CostRender
    RC --> SpeedGet
    RC --> AuthFmt

    ModelDisplay --> PartModel["FirstLinePart (model)"]
    ContextPct --> PartModel
    BufferedPct --> PartModel

    VcsState --> PartProject["FirstLinePart (project)"]
    STDIN --> PartProject["FirstLinePart (project)"]
    CONFIG --> PartProject["FirstLinePart (project)"]

    RC.claudeMdCount --> PartCounts["FirstLinePart (counts)"]
    RC.rulesCount --> PartCounts
    RC.mcpCount --> PartCounts
    RC.hooksCount --> PartCounts
    CONFIG --> PartCounts

    UsageRender --> PartUsage["FirstLinePart (usage)"]
    CostRender --> PartCost["FirstLinePart (cost)"]
    SpeedGet --> PartSpeed["FirstLinePart (speed)"]
    AuthFmt --> PartAuth["FirstLinePart (auth)"]

    PartModel & PartProject & PartCounts & PartUsage & PartCost & PartSpeed & PartAuth --> PartsArray["parts: FirstLinePart[]"]
    PartsArray --> OrderParts
    CONFIG --> OrderParts
    OrderParts --> FinalLine["stdout: Line 1"]
```

**Sources:**
[src/render/session-line.ts:32-224]()
[src/stdin.ts:3-5]()
[src/types.js:1]()
[src/render/vcs-status.ts:1]()
[src/render/lines/usage.ts:18]()
[src/render/lines/cost.ts:1]()
[src/speed-tracker.ts:4]()
[src/auth.ts:15]()
[src/render/model-display.ts:1]()
[src/render/first-line-order.ts:17]()

## Context Window Visualization

Context usage is visualized using a colored progress bar and a percentage. The system supports an "autocompact" mode to match Claude Code's internal resource management.

### Autocompact Buffer
The calculation of context usage often includes a buffer to account for tokens reserved by the system for compaction.

*   **Raw Percent:** Calculated directly from `current_usage` tokens via `getContextPercent()` [src/stdin.ts:3]().
*   **Buffered Percent:** Adds the autocompact overhead via `getBufferedPercent()` [src/stdin.ts:3]().
*   **Configuration:** Users can toggle this via `config.display.autocompactBuffer` ('enabled' or 'disabled') [src/render/session-line.ts:38-39]().

### Context Thresholds and Coloring
The bar color and text color transition based on configurable thresholds (defaulting to 70% for warning and 85% for critical) [src/render/session-line.ts:47-50](). The `coloredBar()` function [src/render/session-line.ts:52]() and `getContextColor()` function [src/render/session-line.ts:64]() apply these colors.

```mermaid
graph TD
    Start["renderSessionLine(ctx)"] --> GetPercent["getBufferedPercent(ctx.stdin) or getContextPercent(ctx.stdin)"]
    GetPercent --> PercentValue["percent"]
    
    PercentValue --> ContextColorFn["getContextColor(percent, colors, contextThresholds)"]
    PercentValue --> ColoredBarFn["coloredBar(percent, barWidth, colors, contextThresholds)"]
    
    ContextColorFn --> ContextValueDisplay["contextValueDisplay"]
    ColoredBarFn --> BarDisplay["bar"]
    
    ContextValueDisplay & BarDisplay --> ModelSegment["Model Segment (e.g., [Model] ████░░░░ 22%)"]
```

**Sources:**
[src/render/session-line.ts:36-54]()
[src/stdin.ts:3]()
[src/render/colors.ts:5]()

## Model and Provider Resolution

The model display string combines the model name, provider (if available), and reasoning effort levels.

1.  **Model Name:** Resolved via `resolveModelName()` which checks `display_name` then `id` [src/stdin.ts:3](). It can be further formatted by `formatModelName()` or overridden by user config [src/render/session-line.ts:33]().
2.  **Provider:** The system detects specific infrastructure providers like "Bedrock", "Vertex", or "Enterprise" from the model ID [src/stdin.ts:3]().
3.  **Effort Level:** If the model supports reasoning effort (e.g., `o1`, `o3`), the effort level and an optional symbol (like `🧠`) are appended by `formatModelDisplay()` [src/render/session-line.ts:73]().

**Sources:**
[src/render/session-line.ts:33]()
[src/stdin.ts:3]()
[src/render/model-display.ts:1]()

## Project and Git Integration

The session line displays the current working directory (CWD) and git status.

*   **Project Path:** The CWD is formatted by `formatProjectPath()` and truncated to a specific number of levels defined by `pathLevels` (default 1) [src/render/session-line.ts:91-92]().
*   **Git Status:** If enabled, `getVcsDisplayState()` [src/render/session-line.ts:96]() retrieves the branch name, dirty indicator (`*`), ahead/behind counts (`↑`/`↓`), and file statistics (`!modified`, `+added`, `✘deleted`, `?untracked`) [src/render/session-line.ts:103-126]().
*   **Overflow Handling:** The `branchOverflow` setting determines if the git branch name is truncated or allowed to wrap to the next line in the internal parts array [src/render/session-line.ts:97]().

**Sources:**
[src/render/session-line.ts:88-143]()
[src/render/project-path.ts:1]()
[src/render/vcs-status.ts:1]()

## Configuration and Usage Counts

The HUD scans for local configuration files and displays their counts to give the user visibility into what context is influencing the model.

*   **Config Counts:** Displays counts for `CLAUDE.md`, rules, MCP servers, and hooks [src/render/session-line.ts:155-176](). These are subject to an `environmentThreshold` filter to keep the UI clean in minimal environments [src/render/session-line.ts:160-162]().
*   **Usage Limits:** If `usageData` is present (from `externalUsagePath`), the `renderUsageLine()` function [src/render/session-line.ts:179]() displays the 5-hour or 7-day quota percentage, and model-scoped usage windows [src/render/lines/usage.ts:18-82](). If a limit is reached, it identifies the specific limit (e.g., "5h limit") and calculates the reset time [src/render/lines/usage.ts:84-98]().

**Sources:**
[src/render/session-line.ts:155-200]()
[src/render/lines/usage.ts:18-98]()
[src/types.js:1]()
[tests/scoped-usage.test.js:190-204]()

## Implementation Details

The `renderSessionLine` function is the entry point [src/render/session-line.ts:32](). It constructs an array of `FirstLinePart` objects [src/render/session-line.ts:54](), each containing `key` and `text` properties. These parts are then reordered according to the `firstLineOrder` configuration using `orderFirstLineParts()` [src/render/session-line.ts:22]().

### Key Functions
- `formatContextValue`: Formats the numeric context display as either a percentage, raw token count, or "remaining" tokens [src/utils/format.ts:14]().
- `formatModelName`: Applies user-defined formatting or overrides to the raw model string [src/stdin.ts:3]().
- `isLimitReached`: A utility used to determine if usage bars should switch to a "limit reached" state [src/types.js:2]().
- `orderFirstLineParts`: Reorders the segments of the first line based on user configuration [src/render/first-line-order.ts:17]().

**Sources:**
[src/render/session-line.ts:32-224]()
[src/stdin.ts:3]()
[src/types.js:2]()
[src/utils/format.ts:14]()
[src/render/first-line-order.ts:17]()

---

# Page: Tools Line

# Tools Line

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/render/tools-line.d.ts.map](dist/render/tools-line.d.ts.map)
- [dist/render/tools-line.js](dist/render/tools-line.js)
- [dist/render/tools-line.js.map](dist/render/tools-line.js.map)
- [src/render/lines/added-dirs.ts](src/render/lines/added-dirs.ts)
- [src/render/lines/session-tokens.ts](src/render/lines/session-tokens.ts)
- [src/render/skills-mcp-line.ts](src/render/skills-mcp-line.ts)
- [src/render/tools-line.ts](src/render/tools-line.ts)
- [tests/integration.test.js](tests/integration.test.js)

</details>



## Purpose and Scope

The Tools Line is a core component of the `claude-hud` statusline display, showing Claude Code's tool usage activity. This page documents how tool execution data is extracted from the transcript, aggregated into running and completed states, and rendered with appropriate formatting and truncation.

The Tools Line only renders when tools have been used in the session. If no tools exist, `renderToolsLine` returns `null` and the line is omitted from the final output.

**Sources:** [src/render/tools-line.ts:23-34]()

---

## Overview

The tools line provides real-time visibility into Claude Code's tool execution by categorizing tools into "running" and "completed" buckets:

| Display Type | Example | When Shown |
|--------------|---------|------------|
| **Running tools** | `◐ Edit: auth.ts` | Tools currently executing (up to 2 most recent) |
| **Completed tools** | `✓ Read ×3 | ✓ Grep ×2` | Aggregated counts of completed tools (top 4 by count) |

**Sources:** [src/render/tools-line.ts:28-31]()

---

## Data Flow Architecture

The data flow bridges the raw transcript file to the final rendered string.

```mermaid
graph TB
    subgraph "Transcript Source"
        JSONL["transcript.jsonl<br/>━━━━━━━━<br/>tool_use blocks<br/>tool_result blocks"]
    end
    
    subgraph "Parsing Layer"
        Parser["parseTranscript()<br/>src/transcript.ts"]
        
        ToolUse["tool_use block<br/>━━━━━━━━<br/>id, name, input<br/>timestamp"]
        
        ToolResult["tool_result block<br/>━━━━━━━━<br/>tool_use_id<br/>is_error"]
        
        Matching["Match tool_use to tool_result<br/>by ID"]
    end
    
    subgraph "Data Structures"
        ToolEntry["ToolEntry interface<br/>━━━━━━━━<br/>id: string<br/>name: string<br/>target?: string<br/>status: 'running' | 'completed' | 'error'<br/>startTime: Date<br/>endTime?: Date"]
        
        TranscriptData["TranscriptData.tools<br/>━━━━━━━━<br/>ToolEntry[]"]
    end
    
    subgraph "Aggregation"
        RenderCtx["RenderContext.transcript<br/>━━━━━━━━<br/>Contains all tool entries"]
    end
    
    subgraph "Rendering"
        Renderer["renderToolsLine()<br/>src/render/tools-line.ts"]
        
        FilterRunning["Filter status === 'running'<br/>Take last 2"]
        
        FilterCompleted["Filter status === 'completed' or 'error'<br/>Count by name<br/>Sort by count<br/>Take top N (toolsMaxVisible)"]
        
        Format["Format output<br/>━━━━━━━━<br/>Running: ◐ name: target<br/>Completed: ✓ name ×count"]
    end
    
    JSONL --> Parser
    Parser --> ToolUse
    Parser --> ToolResult
    ToolUse --> Matching
    ToolResult --> Matching
    Matching --> ToolEntry
    ToolEntry --> TranscriptData
    TranscriptData --> RenderCtx
    RenderCtx --> Renderer
    Renderer --> FilterRunning
    Renderer --> FilterCompleted
    FilterRunning --> Format
    FilterCompleted --> Format
    Format --> Output["stdout line"]
```

**Sources:** [src/render/tools-line.ts:23-73]()

---

## Tool Status Tracking

Tools transition through status states based on the presence of matching IDs in the transcript JSONL.

```mermaid
stateDiagram-v2
    [*] --> running: tool_use block found
    running --> completed: tool_result block matched<br/>(is_error: false)
    running --> error: tool_result block matched<br/>(is_error: true)
    completed --> [*]
    error --> [*]
    
    note right of running
        No matching tool_result yet
        Considered "in flight"
    end note
    
    note right of completed
        Matched tool_result exists
        Counted in aggregates
    end note
    
    note right of error
        Matched tool_result with is_error
        Still counted in aggregates
    end note
```

The logic differentiates between `completed` and `error` statuses, though both are aggregated together in the final counts displayed on the tools line. [src/render/tools-line.ts:39]()

**Sources:** [src/render/tools-line.ts:39]()

---

## Rendering Logic

The `renderToolsLine` function implements a two-phase rendering strategy to balance active status with historical context. [src/render/tools-line.ts:23-73]()

### Phase 1: Running Tools Display

The system identifies active tools by filtering for the `running` status. To prevent terminal overflow, it only processes the two most recent entries. [src/render/tools-line.ts:38-41]()

-   **Spinner**: A yellow `◐` icon indicates progress. [src/render/tools-line.ts:44]()
-   **Name**: The tool name is rendered in cyan. [src/render/tools-line.ts:44]()
-   **Target**: If the tool has a target (e.g., a file path), it is appended after a colon and truncated via `truncatePath`. [src/render/tools-line.ts:42-44]()

**Sources:** [src/render/tools-line.ts:38-45]()

### Phase 2: Completed Tools Aggregation

Completed tools (including those that ended in an error) are grouped by their name to show frequency. [src/render/tools-line.ts:39]()

1.  **Map Creation**: A `Map<string, number>` tracks occurrences of each tool name. [src/render/tools-line.ts:47-51]()
2.  **Sorting**: The map is converted to an array and sorted by count in descending order. [src/render/tools-line.ts:53-54]()
3.  **Truncation**: Only the top `toolsMaxVisible` (default 4) most frequent tools are displayed. [src/render/tools-line.ts:29-30](), [src/render/tools-line.ts:55-57]()
4.  **Formatting**: Each is prefixed with a green `✓` and followed by its count (e.g., `×3`). [src/render/tools-line.ts:59-60]()
5.  **Hidden Count**: If `toolsMaxVisible` is set and there are more completed tools than visible, a `+N more` label is added. [src/render/tools-line.ts:63-66]()

**Sources:** [src/render/tools-line.ts:29-30](), [src/render/tools-line.ts:39](), [src/render/tools-line.ts:47-66]()

---

## Tool Name Shortening

The `shortenToolName` function handles the display name for tools, especially for MCP (Multi-Codebase Project) tools, and truncates them if they exceed `toolNameMaxLength`. [src/render/tools-line.ts:7-21]()

```mermaid
graph TD
    InputName["name: string<br/>maxLen: number"]
    CheckMaxLen{maxLen === 0?}
    ReturnName["return name"]
    CheckMCPPattern{MCP_TOOL_NAME_PATTERN.test(name)?}
    ExtractMCPName["name.split('__').pop() ?? name"]
    UseOriginalName["name"]
    DisplayName["displayName"]
    CheckDisplayNameLen{displayName.length <= maxLen?}
    ReturnDisplayName["return displayName"]
    TruncateDisplayName["return `${displayName.slice(0, maxLen - 1)}…`"]

    InputName --> CheckMaxLen
    CheckMaxLen -- Yes --> ReturnName
    CheckMaxLen -- No --> CheckMCPPattern
    CheckMCPPattern -- Yes --> ExtractMCPName
    CheckMCPPattern -- No --> UseOriginalName
    ExtractMCPName --> DisplayName
    UseOriginalName --> DisplayName
    DisplayName --> CheckDisplayNameLen
    CheckDisplayNameLen -- Yes --> ReturnDisplayName
    CheckDisplayNameLen -- No --> TruncateDisplayName
```

The `MCP_TOOL_NAME_PATTERN` regex `^mcp__.+__.+$` is used to identify MCP-related tool names. For these, only the last segment after `__` is used as the display name. [src/render/tools-line.ts:5](), [src/render/tools-line.ts:13-15]()

**Sources:** [src/render/tools-line.ts:5](), [src/render/tools-line.ts:7-21]()

---

## Target Path Extraction and Truncation

The `truncatePath` function ensures that long file paths do not push the statusline off-screen. It normalizes Windows backslashes to forward slashes before processing. [src/render/tools-line.ts:75-90]()

```mermaid
graph TD
    Input["path string<br/>maxLen = 20"]
    Normalize["Replace '\\' with '/'"]
    Check{normalizedPath.length <= maxLen?}
    Return1["return normalizedPath"]
    Split["normalizedPath.split('/') → parts"]
    Pop["parts.pop() → filename"]
    CheckFile{filename.length >= maxLen?}
    TruncFile["return filename.slice(0, maxLen-3) + '...'"]
    Prepend["return '.../' + filename"]
    
    Input --> Normalize
    Normalize --> Check
    Check -->|Yes| Return1
    Check -->|No| Split
    Split --> Pop
    Pop --> CheckFile
    CheckFile -->|Yes| TruncFile
    CheckFile -->|No| Prepend
```

**Examples:**

| Original Path | Truncated Result |
|---------------|------------------|
| `auth.ts` | `auth.ts` |
| `/tmp/very/long/path/to/authentication.ts` | `.../authentication.ts` |
| `C:\Users\Project\VeryLongFileName.ts` | `VeryLongFileName...` |

**Sources:** [src/render/tools-line.ts:75-90]()

---

## Output Format Specification

### Combined Output Structure

The tools line joins all formatted parts using a pipe `|` separator. [src/render/tools-line.ts:72]()

```
◐ Edit: auth.ts | ✓ Read ×3 | ✓ Grep ×2
```

### Color Codes

The line utilizes the standard color palette defined in the rendering system. [src/render/tools-line.ts:2]()

| Element | Color Function | Purpose |
|---------|---------------|---------|
| Spinner `◐` | `yellow()` | Indicates in-progress state |
| Tool name (running) | `cyan()` | Highlights active tool |
| Target/count | `label()` | De-emphasizes secondary info (dim) |
| Checkmark `✓` | `green()` | Indicates completion |

**Sources:** [src/render/tools-line.ts:2](), [src/render/tools-line.ts:44](), [src/render/tools-line.ts:60]()

---

## Code Entity Map

### Primary Implementation

| Entity | Location | Role |
|--------|----------|------|
| `renderToolsLine` | [src/render/tools-line.ts:23-73]() | Entry point for tool line rendering |
| `shortenToolName` | [src/render/tools-line.ts:7-21]() | Logic for tool name shortening and MCP name extraction |
| `truncatePath` | [src/render/tools-line.ts:75-90]() | Logic for path shortening |
| `MCP_TOOL_NAME_PATTERN` | [src/render/tools-line.ts:5]() | Regex to identify MCP tool names |
| `ToolEntry` | [src/types.ts:15-25]() | Data interface for a single tool event |
| `TranscriptData` | [src/types.ts:30-40]() | Container for tools, agents, and todos |

### Test Coverage

| Test Suite | Location | Purpose |
|------------|----------|---------|
| `CLI renders expected output for a basic transcript` | [tests/integration.test.js:27-74]() | Validates tool line assembly in an integration test |
| `transcript-render.jsonl` | [tests/integration.test.js:29]() | Sample data for tool parsing |

**Sources:** [src/render/tools-line.ts:1-90](), [tests/integration.test.js:27-74]()

---

# Page: Agents Line

# Agents Line

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/render/agents-line.d.ts](dist/render/agents-line.d.ts)
- [dist/render/agents-line.d.ts.map](dist/render/agents-line.d.ts.map)
- [dist/render/agents-line.js](dist/render/agents-line.js)
- [dist/render/agents-line.js.map](dist/render/agents-line.js.map)
- [src/context-cache.ts](src/context-cache.ts)
- [src/render/agents-line.ts](src/render/agents-line.ts)
- [src/render/colors.ts](src/render/colors.ts)
- [src/render/todos-line.ts](src/render/todos-line.ts)
- [tests/context-cache.test.js](tests/context-cache.test.js)

</details>



## Purpose and Scope

The Agents Line is the third conditional line in the `claude-hud` statusline display, showing active and recently completed subagent activity. This document covers how agent data is extracted from the transcript, filtered, formatted, and rendered to stdout.

For information about the overall rendering architecture, see [Rendering System](4. Rendering System). For details on session information display, see [Session Line](4.1. Session Line). For tool activity tracking, see [Tools Line](4.2. Tools Line). For todo progress tracking, see [Todos Line](4.4. Todos Line).

---

## Overview

The Agents Line displays information about Claude Code subagents, which are autonomous tasks spawned during a session. It shows up to 3 agents simultaneously: currently running agents plus the 2 most recently completed agents [src/render/agents-line.ts:4-5](). The line only appears when at least one agent exists [src/render/agents-line.ts:57-59]().

**Rendered Output Format:**
```
◐ explore [haiku]: Finding auth code (2m 15s)
✓ open-source-librarian [sonnet]: Research React hooks patterns (2s)
```

| Component | Description | Source |
|-----------|-------------|--------|
| **Status Icon** | `◐` (yellow) for running, `✓` (green) for completed | [src/render/agents-line.ts:83-90]() |
| **Agent Type** | Type identifier (e.g., `explore`, `analyze`, `plan`) | [src/render/agents-line.ts:94-94]() |
| **Model** | Optional model identifier in brackets (e.g., `[haiku]`) | [src/render/agents-line.ts:95-95]() |
| **Description** | Task description, truncated to 40 characters | [src/render/agents-line.ts:98-98]() |
| **Elapsed Time** | Duration formatted as `<1s`, `Xs`, `Xm Ys`, or `Xh Ym` | [src/render/agents-line.ts:143-160]() |

Sources: [src/render/agents-line.ts:12-66]()

---

## Agent Data Extraction

Agent entries are extracted from the session transcript JSONL file. In the data flow, `AgentEntry` objects are populated into the `RenderContext`.

### Agent Data Flow Diagram

```mermaid
graph TB
    subgraph "Transcript JSONL (Data Source)"
        ToolUse["tool_use block<br/>name: 'Task'<br/>id: 'agent-1'<br/>input: {...}"]
        ToolResult["tool_result block<br/>tool_use_id: 'agent-1'"]
    end

    subgraph "src/transcript.ts (Logic)"
        Extractor["Extract Agent Info<br/>Extracts type, model, description"]
        Matcher["Match tool_use to tool_result<br/>by ID"]
        StatusCalc["Determine Agent Status<br/>'running' | 'completed'"]
    end

    subgraph "src/types.ts (Data Entity)"
        Agent["AgentEntry Interface<br/>━━━━━━━━<br/>id: string<br/>type: string<br/>model?: string<br/>description?: string<br/>status: 'running' | 'completed'<br/>startTime: Date<br/>endTime?: Date"]
    end

    subgraph "RenderContext (Aggregation)"
        TranscriptData["ctx.transcript.agents<br/>AgentEntry[]"]
    end

    ToolUse --> Extractor
    Extractor --> Matcher
    ToolResult --> Matcher
    Matcher --> StatusCalc
    StatusCalc --> Agent
    Agent --> TranscriptData
```

**Key Data Structures:**
- `AgentEntry`: Defined in `src/types.ts`, holds the state of a single subagent [src/render/agents-line.ts:1]().
- `RenderContext.transcript.agents`: The array of agent objects used for rendering [src/render/agents-line.ts:17]().

Sources: [src/render/agents-line.ts:1](), [src/render/agents-line.ts:17]()

---

## Rendering Logic

The `renderAgentsLine` function implements a multi-stage filtering and formatting process to select which agents to display.

### Agent Selection and Rendering Pipeline

```mermaid
graph TB
    Input["RenderContext<br/>ctx.transcript.agents"]

    FilterRunning["Filter Running Agents<br/>agents.filter(a => a.status === 'running')"]
    UniqueRunning["Deduplicate Running<br/>seen.add(agent.id)"]
    TakeLastRunning["takeLast(..., MAX_AGENTS_SHOWN)"]

    FilterCompleted["Filter Completed Agents<br/>agents.filter(a => a.status === 'completed')"]
    RetainCompleted["Retain for COMPLETED_RETENTION_MS"]
    UniqueCompleted["Deduplicate Completed<br/>seen.add(agent.id)"]
    CalculateCompletedSlots["Math.min(MAX_RECENT_COMPLETED, MAX_AGENTS_SHOWN - runningAgents.length)"]
    TakeLastCompleted["takeLast(..., completedSlots)"]

    Combine["Combine Arrays<br/>[...runningAgents, ...recentCompleted]"]

    CheckEmpty{"toShow.length === 0?"}
    ReturnNull["return null"]

    LoopFormat["For each agent in toShow:<br/>formatAgent(agent, colors, now)"]

    JoinLines["lines.join('\\n')"]
    Output["return string"]

    Input --> FilterRunning
    FilterRunning --> UniqueRunning
    UniqueRunning --> TakeLastRunning

    Input --> FilterCompleted
    FilterCompleted --> RetainCompleted
    RetainCompleted --> UniqueCompleted
    UniqueCompleted --> CalculateCompletedSlots
    CalculateCompletedSlots --> TakeLastCompleted

    TakeLastRunning --> Combine
    TakeLastCompleted --> Combine

    Combine --> CheckEmpty
    CheckEmpty -->|Yes| ReturnNull
    CheckEmpty -->|No| LoopFormat
    LoopFormat --> JoinLines
    JoinLines --> Output
```

**Priority Rules:**
1. **Running Agents**: Prioritized for display [src/render/agents-line.ts:29-35]().
2. **Completed Agents**: Only the last 2 completed agents are considered, and only if they completed within `COMPLETED_RETENTION_MS` (60 seconds) [src/render/agents-line.ts:4, 6, 37-53]().
3. **Display Limit**: A maximum of 3 agents are shown at once (`MAX_AGENTS_SHOWN`) [src/render/agents-line.ts:5, 27, 39]().
4. **Deduplication**: Ensures the same agent ID doesn't appear twice if state transitions are captured in the same buffer [src/render/agents-line.ts:21-26]().

Sources: [src/render/agents-line.ts:4-56]()

---

## Format Specification

### Agent Formatting Function

The `formatAgent` function constructs the display string for each agent, combining status, type, model, description, and elapsed time [src/render/agents-line.ts:92-101]().

```mermaid
graph LR
    AgentEntry["AgentEntry"]

    getStatusIcon["getStatusIcon(agent.status)<br/>running: yellow('◐')<br/>completed: green('✓')"]
    sanitizeAgentTextType["sanitizeAgentText(agent.type, AGENT_TYPE_MAX_LEN)"]
    magentaType["magenta(typeLabel)"]
    formatAgentModel["formatAgentModel(agent.model)"]
    labelModel["label(`[${modelLabel}]`, colors)"]
    sanitizeAgentTextDesc["sanitizeAgentText(agent.description, AGENT_DESCRIPTION_MAX_LEN)"]
    labelDesc["label(`: ${description}`, colors)"]
    formatElapsed["formatElapsed(agent, now)"]
    labelElapsed["label(`(${elapsed})`, colors)"]

    Concatenate["Template Literal<br/>`${statusIcon} ${type}${model ? ` ${model}` : ''}${desc} ${label(`(${elapsed})`, colors)}`"]
    FormattedString["Formatted Agent String"]

    AgentEntry --> getStatusIcon
    AgentEntry --> sanitizeAgentTextType
    sanitizeAgentTextType --> magentaType
    AgentEntry --> formatAgentModel
    formatAgentModel --> labelModel
    AgentEntry --> sanitizeAgentTextDesc
    sanitizeAgentTextDesc --> labelDesc
    AgentEntry --> formatElapsed
    formatElapsed --> labelElapsed

    getStatusIcon --> Concatenate
    magentaType --> Concatenate
    labelModel --> Concatenate
    labelDesc --> Concatenate
    labelElapsed --> Concatenate
    Concatenate --> FormattedString
```

**Format Template:**
`{statusIcon} {type}{model} {description} ({elapsed})` [src/render/agents-line.ts:101-101]()

**Color and Icon Mapping:**
- **Running**: `yellow('◐')` [src/render/agents-line.ts:86-86]()
- **Completed**: `green('✓')` [src/render/agents-line.ts:89-89]()
- **Type**: `magenta(typeLabel)` [src/render/agents-line.ts:95-95]()
- **Labels (Model/Desc/Time)**: Uses the `label` utility which applies `dim` formatting by default [src/render/colors.ts:104-105]().

Sources: [src/render/agents-line.ts:83-101](), [src/render/colors.ts:2, 104-105]()

---

## Text Truncation and Time Formatting

### Model Name Formatting
The `formatAgentModel` function compacts raw model IDs from the transcript into a statusline-friendly label. It removes prefixes like "claude-", bracketed context-window variants, and trailing release dates. For example, "claude-opus-4-8[1m]" becomes "opus-4.8". Short aliases like "opus" are returned unchanged [src/render/agents-line.ts:62-81]().

### Description Truncation
The `sanitizeAgentText` function limits description length to `AGENT_DESCRIPTION_MAX_LEN` (40 characters) to prevent terminal line overflow [src/render/agents-line.ts:8, 98, 103-106](). It also sanitizes the text using `sanitizeDisplayText` and trims whitespace.

### Elapsed Time Formatting
The `formatElapsed` function calculates duration based on `agent.startTime` and either `agent.endTime` (for completed agents) or `Date.now()` (for running agents) [src/render/agents-line.ts:108-111]().

| Duration | Format | Logic |
| :--- | :--- | :--- |
| < 1s | `"<1s"` | `ms < 1000` [src/render/agents-line.ts:113-113]() |
| < 1m | `"Xs"` | `Math.round(ms / 1000)` [src/render/agents-line.ts:115-115]() |
| < 1h | `"Xm Ys"` | `mins` and `secs` calculation [src/render/agents-line.ts:120-120]() |
| ≥ 1h | `"Xh Ym"` | `hours` and `remainingMins` calculation [src/render/agents-line.ts:123-124]() |

Sources: [src/render/agents-line.ts:8, 62-81, 98, 103-124]()

---

## Complete Example

### Rendered Output Comparison

| Scenario | Code Path | Visual Example |
| :--- | :--- | :--- |
| **Running Agent** | `status: 'running'` | `◐ explore [haiku]: Finding auth code (2m 15s)` |
| **Completed Agent** | `status: 'completed'` | `✓ analyze: Code review complete (5s)` |
| **No Agents** | `toShow.length === 0` | *(Line is not rendered)* |

### Integration in Main Render
The `renderAgentsLine` is called by the main `render` function. It returns a string containing one or more lines (joined by `\n`) or `null` if no agents are active/recent [src/render/agents-line.ts:12, 57-59]().

Sources: [src/render/agents-line.ts:12, 57-59]()

---

# Page: Todos Line

# Todos Line

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/render/todos-line.d.ts.map](dist/render/todos-line.d.ts.map)
- [dist/render/todos-line.js](dist/render/todos-line.js)
- [dist/render/todos-line.js.map](dist/render/todos-line.js.map)
- [src/context-cache.ts](src/context-cache.ts)
- [src/render/agents-line.ts](src/render/agents-line.ts)
- [src/render/colors.ts](src/render/colors.ts)
- [src/render/todos-line.ts](src/render/todos-line.ts)
- [tests/context-cache.test.js](tests/context-cache.test.js)

</details>



The Todos Line displays todo progress tracking extracted from the session transcript. It shows the current in-progress task or completion status, along with a progress counter. This line only appears when todos have been written to the session and at least one is either in progress or completed.

For general rendering system architecture, see [Rendering System](#4). For other conditional lines, see [Tools Line](#4.2) and [Agents Line](#4.3).

---

## Overview

The Todos Line is rendered by the `renderTodosLine` function in [src/render/todos-line.ts:4-22](). It is conditionally included in the HUD output based on the state of the `todos` array within the `RenderContext.transcript` object [src/render/todos-line.ts:5-8]().

**Conditional Rendering Rules:**
- Returns `null` when no todos exist in the transcript [src/render/todos-line.ts:7-9]().
- Returns `null` when all todos have status `pending` (not started) and none are completed [src/render/todos-line.ts:13-17]().
- Displays the first `in_progress` todo when one exists [src/render/todos-line.ts:10-10]().
- Displays "All todos complete" when all todos are `completed` and none are `in_progress` [src/render/todos-line.ts:14-16]().

Sources: [src/render/todos-line.ts:4-22]()

---

## Data Source and Extraction

### TodoItem Interface

Todos are represented by the `TodoItem` interface. While the interface is defined in the types system, its usage in the renderer expects the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `content` | `string` | The todo description text |
| `status` | `'pending' \| 'in_progress' \| 'completed'` | Current status of the todo |

The `RenderContext.transcript.todos` array contains these objects, which are extracted during transcript parsing.

### Transcript Parsing

Todos are extracted from the transcript JSONL file. The system looks for `TodoWrite` tool calls in the transcript.

**TodoWrite Tool Call Structure:**
```json
{
  "type": "tool_use",
  "id": "todo-1",
  "name": "TodoWrite",
  "input": {
    "todos": [
      {"content": "First task", "status": "completed"},
      {"content": "Second task", "status": "in_progress"}
    ]
  }
}
```

Each invocation of `TodoWrite` provides the current state of the entire todo list. The renderer uses the most recent state available in the `RenderContext` [src/render/todos-line.ts:5-5]().

Sources: [src/render/todos-line.ts:5-5]()

---

## Rendering Logic and Decision Tree

### Display Priority Logic

The `renderTodosLine` function implements a priority-based display strategy to determine what the user sees.

```mermaid
graph TD
    Start["renderTodosLine(ctx)"] --> HasTodos{"todos.length > 0?"}
    HasTodos -->|No| ReturnNull1["return null"]
    HasTodos -->|Yes| FindInProgress["todos.find(status === 'in_progress')"]
    
    FindInProgress --> InProgressExists{"inProgress found?"}
    InProgressExists -->|Yes| ShowInProgress["Display: ▸ content (completed/total)"]
    InProgressExists -->|No| CheckCompleted{"completed === total && total > 0?"}
    
    CheckCompleted -->|Yes| ShowComplete["Display: ✓ All todos complete (total/total)"]
    CheckCompleted -->|No| ReturnNull2["return null"]
    
    ShowInProgress --> TruncateContent{"content.length > 50?"}
    TruncateContent -->|Yes| Truncate["truncateString(inProgress.content, 50)"]
    TruncateContent -->|No| KeepContent["Use full content"]
    
    Truncate --> FormatOutput["Format final line"]
    KeepContent --> FormatOutput
    ShowComplete --> FormatOutput
    
    FormatOutput --> Output["Return formatted string"]
```

**Key Decision Points:**
1. **No Todos**: If the array is empty, the line is skipped [src/render/todos-line.ts:7-9]().
2. **In-Progress Found**: The first item with `in_progress` status is prioritized for display [src/render/todos-line.ts:10-10]().
3. **All Completed**: If no items are in progress but the completed count equals the total count (and total > 0), a success message is shown [src/render/todos-line.ts:14-16]().

Sources: [src/render/todos-line.ts:4-22](), [dist/render/todos-line.js:4-21]()

---

## Display Format Specification

### Visual Structure

The line is constructed using ANSI colors and status icons defined in the color utility [src/render/todos-line.ts:1-1]().

```mermaid
graph LR
    Icon["Status Icon (Yellow/Green)"] --> Separator1[" "]
    Separator1 --> Content["Todo Content"]
    Content --> Separator2[" "]
    Separator2 --> Counter["Progress Counter (Dim)"]
    
    subgraph Icons ["Icon Symbols"]
    InProgressIcon["'▸' (Yellow)"]
    CompleteIcon["'✓' (Green)"]
    end
    
    subgraph CounterCalc ["Counter Calculation"]
    Completed["completed = todos.filter(status === 'completed').length"]
    Total["total = todos.length"]
    end
```

### Format Examples

| Scenario | Output | Code Reference |
|----------|--------|----------------|
| In-progress todo | `▸ Fix authentication bug (2/5)` | [src/render/todos-line.ts:21-21]() |
| All completed | `✓ All todos complete (5/5)` | [src/render/todos-line.ts:15-15]() |
| Long content | `▸ This is a very long todo content that should... (1/2)` | [src/render/todos-line.ts:19-21]() |

### Symbol Reference

| Symbol | Meaning | Color |
|--------|---------|-------|
| `▸` | In progress | `yellow` [src/render/todos-line.ts:21-21]() |
| `✓` | Completed | `green` [src/render/todos-line.ts:15-15]() |
| `(x/y)` | Progress counter | `label` (dim) [src/render/todos-line.ts:20-20]() |

Sources: [src/render/todos-line.ts:1-22](), [dist/render/todos-line.js:1-21]()

---

## Content Truncation

To prevent the HUD from overflowing the terminal width, todo content is restricted to a maximum length.

**Truncation Rules [src/render/todos-line.ts:19-19]():**
- **Maximum Length**: 50 characters.
- **Truncation Marker**: `...`.
- **Logic**: The `truncateString` utility function is used. If the content length exceeds `maxLen`, it truncates the string and appends `...`.

```typescript
// From src/utils/truncate.ts
export function truncateString(str: string, maxLength: number): string {
  if (str.length <= maxLength) {
    return str;
  }
  return str.slice(0, maxLength - 3) + '...';
}
```

Sources: [src/render/todos-line.ts:19-19](), [src/utils/truncate.ts:1-6]()

---

## Code Entity Mapping

### Natural Language to Code Entity Space

```mermaid
graph TB
    subgraph UI ["HUD UI Elements"]
    UITodo["'▸ Add tests (1/2)'"]
    UIComplete["'✓ All todos complete'"]
    end

    subgraph Logic ["Code Entity Space (src/render/todos-line.ts)"]
    Function["renderTodosLine(ctx)"]
    Truncate["truncateString(content, 50)"]
    I18n["t('status.allTodosComplete')"]
    end

    subgraph Data ["Data Space (src/types.ts)"]
    Context["RenderContext"]
    Transcript["ctx.transcript"]
    Todos["transcript.todos"]
    TodoItem["TodoItem { content, status }"]
    end

    UITodo -.-> Function
    UIComplete -.-> I18n
    Function --> Truncate
    Function --> Context
    Context --> Transcript
    Transcript --> Todos
    Todos --> TodoItem
```

### Key Functions and Variables

| Entity | Type | Purpose |
|--------|------|---------|
| `renderTodosLine` | `Function` | Main entry point for Line 4 rendering [src/render/todos-line.ts:4-22](). |
| `inProgress` | `Variable` | Result of `.find()` for the active task [src/render/todos-line.ts:10-10](). |
| `completed` | `Variable` | Count of tasks with status `'completed'` [src/render/todos-line.ts:11-11](). |
| `t` | `Function` | Internationalization helper for status messages [src/render/todos-line.ts:2-2](). |
| `label` | `Function` | Color utility for dimmed text (progress counter) [src/render/colors.ts:103-105](). |
| `truncateString` | `Function` | Utility to shorten long strings [src/utils/truncate.ts:1-6](). |

Sources: [src/render/todos-line.ts:1-22](), [dist/render/todos-line.js:1-21](), [src/render/colors.ts:103-105](), [src/utils/truncate.ts:1-6]()

---

## Integration with Render Pipeline

The Todos line is the final standard line rendered by the system. It is called by the main render coordinator and its output is appended to the final HUD string if it returns a non-null value.

```mermaid
sequenceDiagram
    participant Render as render/index.js
    participant Todos as renderTodosLine
    participant I18n as i18n/index.js

    Render->>Todos: renderTodosLine(ctx)
    activate Todos
    Todos->>Todos: Filter transcript.todos
    alt All Complete
        Todos->>I18n: t("status.allTodosComplete")
        I18n-->>Todos: "All todos complete"
        Todos-->>Render: "✓ All todos complete (x/x)"
    else In Progress
        Todos->>Todos: truncateString(content, 50)
        Todos-->>Render: "▸ content (x/y)"
    else No Active/Complete
        Todos-->>Render: null
    end
    deactivate Todos
```

Sources: [src/render/todos-line.ts:4-22]()

---

# Page: Colors and Formatting

# Colors and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/render/colors.d.ts](dist/render/colors.d.ts)
- [dist/render/colors.d.ts.map](dist/render/colors.d.ts.map)
- [dist/render/colors.js](dist/render/colors.js)
- [dist/render/colors.js.map](dist/render/colors.js.map)
- [dist/render/width.d.ts](dist/render/width.d.ts)
- [dist/render/width.d.ts.map](dist/render/width.d.ts.map)
- [dist/render/width.js](dist/render/width.js)
- [dist/render/width.js.map](dist/render/width.js.map)
- [src/render/index.ts](src/render/index.ts)
- [src/render/lines/index.ts](src/render/lines/index.ts)
- [src/render/width.ts](src/render/width.ts)
- [src/utils/format.ts](src/utils/format.ts)
- [src/utils/hyperlinks.ts](src/utils/hyperlinks.ts)
- [src/utils/terminal.ts](src/utils/terminal.ts)
- [tests/render-width.test.js](tests/render-width.test.js)
- [tests/terminal.test.js](tests/terminal.test.js)

</details>



This page documents the ANSI color codes, status icons, and visual formatting utilities used throughout the `claude-hud` rendering system. These utilities provide consistent, threshold-based color coding, symbolic representations, and locale-aware alignment across all HUD lines.

---

## ANSI Color System

The `claude-hud` color system supports standard ANSI presets, 256-color (8-bit) indices, and TrueColor (24-bit) hex strings. The core logic resides in `src/render/colors.ts`, which provides a functional interface for applying styles and handling user-defined color overrides.

### Color Resolution Logic

When a renderer requests a color, the system first checks the `RenderContext` for user overrides defined in `config.json`. If no override exists, it falls back to a hardcoded default.

```mermaid
graph TD
    subgraph "Color Resolution (resolveAnsi)"
        input["HudColorValue | undefined"]
        fallback["Default ANSI Code"]
        
        checkDefined{"Is value defined?"}
        checkType{"Value Type?"}
        
        num["256-color index"]
        hex["Hex String (#rrggbb)"]
        named["Named Preset (e.g., 'cyan')"]
        
        ansiNum["ESC[38;5;{n}m"]
        ansiHex["ESC[38;2;{r};{g};{b}m"]
        ansiNamed["ANSI_BY_NAME mapping"]
    end

    input --> checkDefined
    checkDefined -- "No" --> fallback
    checkDefined -- "Yes" --> checkType
    
    checkType -- "number" --> num
    checkType -- "string (#)" --> hex
    checkType -- "string (name)" --> named
    
    num --> ansiNum
    hex --> ansiHex
    named --> ansiNamed
```

**Supported Color Formats:**
- **Named Presets:** `dim`, `red`, `green`, `yellow`, `magenta`, `cyan`, `brightBlue`, `brightMagenta`. [dist/render/colors.js:2-9]()
- **8-bit Color:** Numbers `0-255` (e.g., `208` for Claude Orange). [dist/render/colors.js:37-39]()
- **24-bit Color:** Hex strings (e.g., `#ff0000`). [dist/render/colors.js:30-32]()

Sources: [dist/render/colors.js:1-43](), [dist/render/colors.d.ts:1-25]()

---

## Threshold-Based Transitions

Visual elements like the context bar and usage limits change color dynamically based on percentage thresholds.

### Context Bar Thresholds
Used in the identity line to visualize context window pressure.

| Range | Default Color | Config Override | Meaning |
| :--- | :--- | :--- | :--- |
| < 70% | Green | `colors.context` | Healthy usage |
| 70% - 84% | Yellow | `colors.warning` | Approaching limit |
| ≥ 85% | Red | `colors.critical` | Critical usage / Compaction imminent |

Sources: [dist/render/colors.js:95-102]()

### Quota and Usage Thresholds
Used in the usage line to visualize Claude Code rate limits.

| Range | Default Color | Config Override | Meaning |
| :--- | :--- | :--- | :--- |
| < 75% | Bright Blue | `colors.usage` | Sufficient quota remaining |
| 75% - 89% | Bright Magenta | `colors.usageWarning` | Low quota |
| ≥ 90% | Red | `colors.critical` | Near limit / Limit reached |

Sources: [dist/render/colors.js:104-109]()

---

## Progress Bars and Alignment

The HUD implements custom progress bars and a label alignment system to ensure visual stability when the HUD expands into multiple lines.

### Progress Bar Implementation
The `coloredBar` and `quotaBar` functions generate visual bars using Unicode block characters (`█`) and shaded characters (`░`).

```mermaid
graph LR
    subgraph "Bar Generation (coloredBar / quotaBar)"
        perc["Percent (0-100)"]
        width["Width (default 10)"]
        
        calc["filled = round(perc/100 * width)<br/>empty = width - filled"]
        
        style["Get Threshold Color"]
        
        render["Color + '█'.repeat(filled) + DIM + '░'.repeat(empty) + RESET"]
    end
```

Sources: [dist/render/colors.js:111-130]()

### Locale-Aware Label Alignment
When `alignLabels` is enabled, labels like "Context", "Usage", and "Weekly" are right-padded to the width of the longest label in the current language. The system is CJK-aware, counting Chinese characters as 2 cells.

| Language | Label | Visual Width | Padded Output |
| :--- | :--- | :--- | :--- |
| English | Context | 7 | `Context` |
| English | Usage | 5 | `Usage  ` |
| Chinese | 上下文 | 6 | `上下文` |
| Chinese | 用量 | 4 | `用量  ` |

Sources: [src/render/index.ts:24](), [src/render/width.ts:9-11]()

---

## Grapheme and CJK Width Measurement

Accurate rendering in a terminal requires precise measurement of character widths, especially for Unicode characters, emojis, and CJK (Chinese, Japanese, Korean) scripts. The `claude-hud` uses `Intl.Segmenter` for grapheme clustering and custom logic to determine cell widths.

### Width Calculation Logic

```mermaid
graph TD
    subgraph "Grapheme Width Calculation"
        graphemeInput["Grapheme (string)"]
        ambiguousWideFlag["ambiguousWide (boolean)"]

        isControl{"Is Control Char?"} --> zeroWidth[0]
        isEmoji{"Is Extended_Pictographic?"} --> twoWidth[2]

        loopChars["For each char in grapheme"]
        isMark{"Is Mark, ZWJ, or Variation Selector?"} --> continueLoop[Continue]
        getCodePoint["Get codePointAt(0)"]

        isWide{"isWideCodePoint(codePoint)?"} --> twoWidth
        isAmbiguous{"ambiguousWide && isAmbiguousWideCodePoint(codePoint)?"} --> twoWidth
        defaultWidth[1]

        graphemeInput --> isControl
        isControl -- "No" --> isEmoji
        isEmoji -- "No" --> loopChars
        loopChars --> isMark
        isMark -- "No" --> getCodePoint
        getCodePoint --> isWide
        isWide -- "No" --> isAmbiguous
        isAmbiguous -- "No" --> defaultWidth

        result["Calculated Width"]
        zeroWidth --> result
        twoWidth --> result
        defaultWidth --> result
    end
```

The `graphemeWidth` function [src/render/index.ts:104-116]() calculates the visual width of a grapheme cluster.
- Control characters, combining marks, Zero Width Joiners (ZWJ), and variation selectors have zero width.
- Emojis and extended pictographic characters are treated as double-width.
- `isWideCodePoint` [src/render/width.ts:13-27]() identifies characters that are always wide (e.g., full-width CJK characters).
- `isAmbiguousWideCodePoint` [src/render/width.ts:34-47]() identifies characters whose width depends on the terminal's CJK mode (e.g., box drawing characters).
- The `ambiguousWide` flag is set based on `isCjkAmbiguousWide()` [src/render/width.ts:9-11](), which checks the configured language.

The `visualLength` function [src/render/index.ts:104-116]() iterates through ANSI tokens and graphemes to compute the total visual length of a string, ignoring ANSI escape codes.

Sources: [src/render/index.ts:28-116](), [src/render/width.ts:1-58](), [tests/render-width.test.js:82-89]()

---

## Truncation, Wrapping, and OSC 8 Hyperlinks

The rendering system handles line truncation, wrapping, and ensures proper termination of OSC 8 hyperlinks when text is cut.

### Truncation Logic

The `truncateToWidth` function [src/render/index.ts:183-194]() truncates a string to a specified visual width, appending an ellipsis (`...`) or dots (`.`) if necessary. It uses `sliceVisible` [src/render/index.ts:118-161]() to perform the actual slicing, which is aware of ANSI escape codes and grapheme clusters.

A critical aspect of truncation is handling OSC 8 hyperlinks. If a hyperlink is open when truncation occurs, `closeOpenHyperlink` [src/render/index.ts:173-181]() is called to emit the `\x1b]8;;\x1b\\` sequence, preventing the terminal from incorrectly rendering the rest of the line as part of the link.

### Line Wrapping

The `render` function [src/render/index.ts:350-352]() in `src/render/index.ts` is responsible for wrapping lines to the terminal width. It uses `getTerminalWidth` [src/utils/terminal.ts:19-34]() to determine the available columns, which can be sourced from `process.stdout.columns`, `process.stderr.columns`, or the `COLUMNS` environment variable.

The `splitLineBySeparators` [src/render/index.ts:196-220]() function helps in wrapping by splitting a line into segments based on separators like ` | ` or ` │ `. This allows for more intelligent wrapping that respects the logical structure of the HUD output.

The `tests/render-width.test.js` file contains tests for line wrapping behavior, including scenarios with long branch names and CJK characters, ensuring that all activity lines remain visible and fit the terminal width. [tests/render-width.test.js:125-171]()

Sources: [src/render/index.ts:28-220](), [src/utils/terminal.ts:19-34](), [tests/render-width.test.js:125-191]()

---

## Custom Label Feature (`--extra-cmd`)

The HUD supports an "Extra Command" feature that allows users to inject external data into the HUD via a shell command.

### Data Flow for Custom Labels

```mermaid
graph LR
    subgraph "CLI Argument"
        arg["--extra-cmd 'my-script.sh'"]
    end

    subgraph "src/extra-cmd.ts"
        parse["parseExtraCmdArg()"]
        exec["runExtraCmd()"]
        sanitize["sanitize()"]
    end

    subgraph "External Script"
        script["User Script"]
        json["{'label': 'My Status'}"]
    end

    arg --> parse
    parse --> exec
    exec --> script
    script --> json
    json --> sanitize
    sanitize --> HUD["Rendered in Session Line"]
```

**Security and Constraints:**
- **Sanitization:** All output is stripped of ANSI escapes, OSC sequences, and control characters to prevent terminal injection. [src/utils/format.ts:10-17]()
- **Limits:** Output is capped at 50 characters and has a 3-second execution timeout. [src/utils/format.ts:1-8]()
- **Format:** The command must return a JSON object with a `label` string field. [src/utils/format.ts:58]()

Sources: [src/utils/format.ts:1-17]()

---

## Formatting Reference Table

| Element | Logic / Utility | Default Style |
| :--- | :--- | :--- |
| **Model Name** | `model()` | Cyan |
| **Project Name** | `project()` | Yellow |
| **Git Info** | `git()`, `gitBranch()` | Magenta / Cyan |
| **Labels** | `label()`, `progressLabel()` | Dim |
| **Custom Line** | `custom()` | Claude Orange |
| **Critical Alerts** | `critical()` | Red + `⚠` Icon |
| **Token Counts** | `formatTokens()` | 1k = `1k`, 1M = `1.1M` |

Sources: [dist/render/colors.js:71-93]()

---

# Page: Project, Identity and Environment Lines

# Project, Identity and Environment Lines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/render/lines/project.d.ts.map](dist/render/lines/project.d.ts.map)
- [dist/render/lines/project.js](dist/render/lines/project.js)
- [dist/render/lines/project.js.map](dist/render/lines/project.js.map)
- [src/render/lines/advisor.ts](src/render/lines/advisor.ts)
- [src/render/lines/environment.ts](src/render/lines/environment.ts)
- [src/render/lines/identity.ts](src/render/lines/identity.ts)
- [src/render/lines/label-align.ts](src/render/lines/label-align.ts)
- [src/render/lines/memory.ts](src/render/lines/memory.ts)
- [src/render/model-display.ts](src/render/model-display.ts)
- [src/render/project-path.ts](src/render/project-path.ts)
- [tests/label-align.test.js](tests/label-align.test.js)

</details>



This page details the rendering of several key statusline components: the project path and added directories, identity-related segments (model, advisor, authentication), environment configuration counts, and memory usage. It covers how these elements are formatted, aligned, and integrated into the overall HUD display.

## Project Path and Added Directories

The project line displays information about the current working directory and any additional directories added to the workspace.

The project path is formatted by `formatProjectPath()` [src/render/project-path.ts:5-28]() which takes the current working directory (`cwd`) and a `pathLevels` configuration. `pathLevels` can be a number, indicating how many trailing path segments to show, or `'full'` to show the complete path. The path is sanitized using `sanitizeDisplayText()` [src/render/project-path.ts:2]().

Added directories, if present, are normalized by `normalizeAddedDirs()` [dist/render/lines/project.js:9]() and then truncated for display using `truncateBasename()` [dist/render/lines/project.js:9]() and `basenameOf()` [dist/render/lines/project.js:9](). A maximum of `MAX_RENDERED_ADDED_DIRS` [dist/render/lines/project.js:9]() are shown, with an overflow indicator if more exist. Each added directory is rendered as a dimmed hyperlink.

The `renderProjectLine()` function [dist/render/lines/project.js:26-224]() is responsible for orchestrating the display of the project path, added directories, and Git/Jujutsu status. It combines these parts based on configuration, including handling the `branchOverflow` setting for Git status.

```mermaid
graph TD
    A[RenderContext] --> B{renderProjectLine(ctx)}
    B --> C{display.showProject?}
    C -- Yes --> D[ctx.stdin.cwd]
    D --> E[formatProjectPath(cwd, pathLevels)]
    E --> F[projectColor(path)]
    F --> G[safeHyperlink(getFileHref(cwd), coloredProject)]
    G --> H[projectPart]

    B --> I{display.showAddedDirs?}
    I -- Yes --> J[ctx.stdin.workspace.added_dirs]
    J --> K[normalizeAddedDirs]
    K --> L{addedDirsLayout == 'inline'?}
    L -- Yes --> M[Truncate and format each dir]
    M --> N[Add overflow indicator if needed]
    N --> O[addedDirsPart]

    B --> P[getVcsDisplayState(ctx.gitStatus, ctx.config)]
    P --> Q{vcs exists?}
    Q -- Yes --> R[Format branch, ahead/behind, diff, conflict]
    R --> S[gitPart]

    H & O & S --> T{Combine projectWithDirs and gitPart}
    T -- branchOverflow == 'wrap' --> U[Push projectWithDirs, then gitPart]
    T -- Else --> V[Push combined string]
    T -- Only projectWithDirs --> W[Push projectWithDirs]
    T -- Only gitPart --> X[Push gitPart]

    U | V | W | X --> Y[parts array]
    Y --> Z[Order parts based on projectLineOrder]
    Z --> AA[Join parts into final line]
```
**Diagram: Project Line Rendering Flow**
Sources: [dist/render/lines/project.js:26-224](), [src/render/project-path.ts:5-28]()

## Identity Segments: Model, Advisor, Auth

These segments provide crucial information about the AI model being used, any active advisor, and the authentication status.

### Model Display

The model display is generated by `formatModelDisplay()` [src/render/model-display.ts:21-33](). It takes the resolved model name and the `RenderContext` as input.
- It includes an effort suffix (e.g., `(xhigh)`, `⚡`) based on `ctx.effortLevel` and the `effortFormat` configuration [src/render/model-display.ts:5-19]().
- It can optionally display the provider label, either automatically derived from `ctx.stdin` via `getProviderLabel()` [src/render/model-display.ts:3]() or from `display.providerName` [src/render/model-display.ts:26-27]().

The `renderProjectLine()` function [dist/render/lines/project.js:26-224]() calls `formatModelName()` [dist/render/lines/project.js:37]() and `resolveModelName()` [dist/render/lines/project.js:37]() to get the model name, then `formatModelDisplay()` [dist/render/lines/project.js:38]() to format it, and finally pushes it to the `parts` array.

### Advisor Line

The advisor line displays the currently active advisor model.
- `renderAdvisorLine()` [src/render/lines/advisor.ts:55-79]() is responsible for this.
- It checks `display.showAdvisor` and `display.advisorOverride` [src/render/lines/advisor.ts:61-62]().
- The raw advisor ID (from `ctx.transcript?.advisorModel` or the override) is prettified by `prettifyAdvisorId()` [src/render/lines/advisor.ts:24-43]() into a more human-readable format (e.g., "Opus 4.7").
- The text is sanitized and length-capped to `MAX_ADVISOR_DISPLAY_LEN` [src/render/lines/advisor.ts:10-11]() to prevent oversized displays.

### Authentication Segment

The authentication segment shows the status of derived authentication.
- `formatAuthSegment()` [dist/render/lines/project.js:12]() is called with `ctx.authInfo` and `display` configuration.
- If an authentication segment is returned, it's added to the `parts` array by `renderProjectLine()` [dist/render/lines/project.js:143-145]().

## Label Alignment

To ensure a clean and readable display, especially in expanded layouts, certain labels are aligned.
- `src/render/lines/label-align.ts` provides utilities for this.
- `PROGRESS_LABEL_KEYS` [src/render/lines/label-align.ts:8-13]() defines the labels that should be aligned, including "label.context", "label.usage", "label.weekly", and "label.approxRam".
- `plainTextWidth()` [src/render/lines/label-align.ts:27-39]() calculates the visual width of a string, accounting for CJK characters which count as 2 cells.
- `maxLabelWidth()` [src/render/lines/label-align.ts:42-52]() determines the maximum width among the `PROGRESS_LABEL_KEYS`.
- `paddedLabel()` [src/render/lines/label-align.ts:59-68]() right-pads a label with spaces to match the `maxLabelWidth()`, then wraps it with ANSI `label()` formatting.
- `progressLabel()` [src/render/lines/label-align.ts:70-79]() is the primary entry point, deciding whether to align based on `ProgressLabelInput` options.

```mermaid
graph TD
    A[ProgressLabelInput] --> B{progressLabel(key, colors, options)}
    B --> C{options.align is true?}
    C -- Yes --> D[paddedLabel(key, colors, options)]
    C -- No --> E[label(t(key), colors)]
    D --> F[t(key)]
    D --> G[maxLabelWidth(options.includeMemoryInWidth)]
    G --> H[plainTextWidth(t(key))]
    H --> I[Calculate padding]
    I --> J[Pad text]
    J --> K[label(paddedText, colors)]
    K --> L[Aligned Label String]
    E --> L
```
**Diagram: Label Alignment Flow**
Sources: [src/render/lines/label-align.ts:70-79](), [src/render/lines/label-align.ts:59-68](), [src/render/lines/label-align.ts:42-52](), [src/render/lines/label-align.ts:27-39]()

## Environment Counts

The environment line displays counts of configuration files and MCP (Managed Code Provider) servers, along with any MCP errors.
- `renderEnvironmentLine()` [src/render/lines/environment.ts:9-56]() is responsible for this.
- It checks `display.showConfigCounts` and `display.environmentThreshold` [src/render/lines/environment.ts:13-14]().
- It displays counts for `CLAUDE.md` files (`ctx.claudeMdCount`), rules (`ctx.rulesCount`), MCPs (`ctx.mcpCount`), and hooks (`ctx.hooksCount`) [src/render/lines/environment.ts:23-40]().
- If `display.showOutputStyle` is true, it also shows the `ctx.outputStyle` [src/render/lines/environment.ts:43-45]().
- MCP errors (`ctx.transcript?.mcpErrors`) are formatted by `formatMcpErrors()` [src/render/lines/environment.ts:59-67](), which lists up to `MAX_NAMED_MCP_ERRORS` [src/render/lines/environment.ts:7]() names and then an overflow count (e.g., "⚠ github, tenable +2").

## Memory Line

The memory line displays the approximate RAM usage.
- `renderMemoryLine()` [src/render/lines/memory.ts:10-43]() generates this line.
- It is only rendered in `expanded` line layouts and if `display.showMemoryUsage` is true [src/render/lines/memory.ts:17-22]().
- It uses `ctx.memoryUsage` to get `usedPercent`, `usedBytes`, and `totalBytes` [src/render/lines/memory.ts:25-26]().
- The label "Approx RAM" is rendered using `progressLabel()` [src/render/lines/memory.ts:29-33](), ensuring alignment with other progress bar labels.
- A `quotaBar()` [src/render/lines/memory.ts:36-40]() visually represents the usage percentage, and `formatBytes()` [src/render/lines/memory.ts:42]() formats the byte counts.

Sources: [src/render/lines/project.ts](), [src/render/lines/identity.ts](), [src/render/lines/environment.ts](), [src/render/lines/label-align.ts](), [src/render/lines/memory.ts](), [src/render/model-display.ts](), [src/render/project-path.ts](), [src/render/lines/advisor.ts]()

---

# Page: Usage, Cost and Time Lines

# Usage, Cost and Time Lines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/render/lines/usage.d.ts.map](dist/render/lines/usage.d.ts.map)
- [dist/render/lines/usage.js](dist/render/lines/usage.js)
- [dist/render/lines/usage.js.map](dist/render/lines/usage.js.map)
- [src/cost.ts](src/cost.ts)
- [src/daily-cost.ts](src/daily-cost.ts)
- [src/i18n/index.ts](src/i18n/index.ts)
- [src/render/format-reset-time.ts](src/render/format-reset-time.ts)
- [src/render/lines/cost.ts](src/render/lines/cost.ts)
- [src/render/lines/prompt-cache.ts](src/render/lines/prompt-cache.ts)
- [src/render/lines/session-time.ts](src/render/lines/session-time.ts)
- [src/stdin.ts](src/stdin.ts)
- [tests/cost-coverage.test.js](tests/cost-coverage.test.js)
- [tests/prompt-cache.test.js](tests/prompt-cache.test.js)
- [tests/session-time.test.js](tests/session-time.test.js)
- [tests/stdin.test.js](tests/stdin.test.js)

</details>



This page details how the Claude HUD renders usage windows, estimates costs, tracks daily spending, and formats various time-related information such as prompt-cache clocks and session durations. It covers the implementation of rate-limit displays (5-hour, 7-day, and model-scoped), cost calculations, and time formatting utilities.

## Usage Window Rendering

The HUD displays usage percentages for different rate-limit windows: a 5-hour window, a 7-day window, and model-scoped windows. These are derived from the `usageData` field within the `RenderContext` [src/types.ts]().

The primary function for rendering usage information is `renderUsageLine` [dist/render/lines/usage.js:10-160](). This function checks the `display.showUsage` configuration option [dist/render/lines/usage.js:13-15]() and the presence of `ctx.usageData` [dist/render/lines/usage.js:16-18](). It also uses `shouldHideUsage` [dist/render/lines/usage.js:19-21]() to determine if usage should be suppressed.

The usage line can be rendered in a compact or expanded format, controlled by `display.usageCompact` [dist/render/lines/usage.js:40]().

- **Compact Mode**: When `usageCompact` is true, the HUD displays a condensed view, showing only the 5-hour and 7-day windows if they exceed a certain threshold, or model-scoped windows. The `formatCompactWindowPart` function [dist/render/lines/usage.js:46-47]() is used for this.
- **Expanded Mode**: In expanded mode, `formatUsageWindowPart` [dist/render/lines/usage.js:131-143]() provides a more detailed view, potentially including a progress bar (`usageBarEnabled`) and reset times.

The `effectiveUsage` [dist/render/lines/usage.js:82]() is calculated as the maximum of the 5-hour, 7-day, and all scoped window percentages. If this effective usage is below `display.usageThreshold` [dist/render/lines/usage.js:79](), the usage line might be hidden unless a `balanceLabel` is present [dist/render/lines/usage.js:83-85]().

If a usage limit is reached (`isLimitReached(ctx.usageData)` [dist/render/lines/usage.js:64]()), a critical warning is displayed, along with the reset time [dist/render/lines/usage.js:65-77]().

### Scoped Usage Windows

Model-scoped usage windows are retrieved from `ctx.usageData.scopedWindows` [dist/render/lines/usage.js:25-26](). These windows are rendered similarly to the 5-hour and 7-day windows, with their labels and percentages. The `SCOPED_USAGE_MAX_WINDOWS` [src/stdin.ts:10]() and `SCOPED_USAGE_LABEL_MAX_LENGTH` [src/stdin.ts:11]() constants define limits for these windows.

### Usage Data Flow

```mermaid
graph TD
    A[Claude Code Stdin] --> B{readStdin(stream)}
    B --> C{StdinData.context_window.current_usage}
    C --> D[getTotalTokens(stdin)]
    C --> E[getNativePercent(stdin)]
    D & E --> F[getContextPercent(stdin, autoCompactWindow)]
    D & E --> G[getBufferedPercent(stdin, autoCompactWindow)]
    H[RenderContext.usageData] --> I{renderUsageLine(ctx)}
    I --> J{display.showUsage?}
    J -- No --> K[null]
    J -- Yes --> L{shouldHideUsage(ctx.stdin)?}
    L -- Yes --> K
    L -- No --> M{isLimitReached(ctx.usageData)?}
    M -- Yes --> N[Render Critical Limit Reached]
    M -- No --> O{effectiveUsage < threshold?}
    O -- Yes --> P[Render Balance Label or null]
    O -- No --> Q{usageCompact?}
    Q -- Yes --> R[Format Compact Windows]
    Q -- No --> S[Format Expanded Windows]
    R & S --> T[Append Scoped Suffix]
    N & T --> U[Final Usage Line]
```
Sources:
- [src/stdin.ts:10-11]()
- [dist/render/lines/usage.js:10-160]()
- [dist/render/lines/usage.js:13-15]()
- [dist/render/lines/usage.js:16-18]()
- [dist/render/lines/usage.js:19-21]()
- [dist/render/lines/usage.js:40]()
- [dist/render/lines/usage.js:46-47]()
- [dist/render/lines/usage.js:131-143]()
- [dist/render/lines/usage.js:82]()
- [dist/render/lines/usage.js:79]()
- [dist/render/lines/usage.js:83-85]()
- [dist/render/lines/usage.js:64]()
- [dist/render/lines/usage.js:65-77]()
- [dist/render/lines/usage.js:25-26]()

## Cost Estimation and Daily Cost Ledger

The HUD provides cost estimation for the current session and displays a daily cost ledger.

### Session Cost Estimation

Session cost estimation is handled by `resolveSessionCost` [src/cost.ts:161-183](). This function first attempts to retrieve a native cost from `stdin.cost?.total_cost_usd` via `getNativeCostUsd` [src/cost.ts:145-159](). If a native cost is available and valid, it is used. Otherwise, `estimateSessionCost` [src/cost.ts:101-143]() is called to calculate an estimated cost based on token usage and model pricing.

The `estimateSessionCost` function uses `MODEL_PRICING` [src/cost.ts:35-50]() to determine the cost per million tokens for various models. It normalizes model names using `normalizeModelName` [src/cost.ts:52-60]() and matches them against regular expressions. Special pricing for models like "Sonnet 5" during promotional periods is also considered [src/cost.ts:63-67](). The cost calculation involves `inputUsdPerMillion`, `outputUsdPerMillion`, and adjusted rates for cache creation and reads [src/cost.ts:127-133]().

The `renderCostEstimate` function [src/render/lines/cost.ts:7-34]() is responsible for rendering the cost line. It checks `display.showCost` [src/render/lines/cost.ts:12]() and `display.showRoutedCost` [src/render/lines/cost.ts:9]() to determine if costs should be displayed and if routed model costs (e.g., Bedrock, Vertex) should be allowed. The `formatUsd` function [src/cost.ts:185-193]() formats the monetary values.

### Daily Cost Ledger

The daily cost is retrieved using `getDailyCostUsd` [src/daily-cost.ts](). This function reads a daily cost ledger file (e.g., `daily-cost.json`) from the Claude Code configuration directory. It aggregates costs for the current day. The `renderCostEstimate` function [src/render/lines/cost.ts:22-27]() also checks `display.showDailyCost` [src/render/lines/cost.ts:22]() to display the daily cost.

```mermaid
graph TD
    A[RenderContext] --> B{renderCostEstimate(ctx)}
    B --> C{display.showCost?}
    C -- Yes --> D{resolveSessionCost(stdin, sessionTokens)}
    D -- Native Cost --> E[getNativeCostUsd(stdin)]
    D -- Estimated Cost --> F[estimateSessionCost(stdin, sessionTokens)]
    F --> G[MODEL_PRICING]
    G --> H[normalizeModelName(modelName)]
    E & F --> I[Format Session Cost]
    B --> J{display.showDailyCost?}
    J -- Yes --> K[getDailyCostUsd(stdin)]
    K --> L[Read daily-cost.json]
    L --> M[Aggregate daily costs]
    M --> N[Format Daily Cost]
    I & N --> O[Combine and Render Cost Line]
```
Sources:
- [src/cost.ts:161-183]()
- [src/cost.ts:145-159]()
- [src/cost.ts:101-143]()
- [src/cost.ts:35-50]()
- [src/cost.ts:52-60]()
- [src/cost.ts:63-67]()
- [src/cost.ts:127-133]()
- [src/render/lines/cost.ts:7-34]()
- [src/render/lines/cost.ts:12]()
- [src/render/lines/cost.ts:9]()
- [src/cost.ts:185-193]()
- [src/daily-cost.ts]()
- [src/render/lines/cost.ts:22-27]()
- [src/render/lines/cost.ts:22]()

## Prompt-Cache Clock

The prompt-cache clock indicates the expiry time of the current prompt cache. This is rendered by `renderPromptCacheLine` [src/render/lines/prompt-cache.ts:27-71]().

The function first checks `display.showPromptCache` [src/render/lines/prompt-cache.ts:28-30]() and the presence of `ctx.transcript.promptCacheAnchorAt` [src/render/lines/prompt-cache.ts:33-35](). The Time-To-Live (TTL) for the cache is determined by `ctx.transcript.promptCacheTtlSeconds` if it's a detected tier, otherwise it falls back to `display.promptCacheTtlSeconds` or `PROMPT_CACHE_DEFAULT_TTL_SECONDS` [src/render/lines/prompt-cache.ts:38-48]().

The `expiresAt` timestamp is calculated, and the remaining time determines the state: 'active', 'warning', or 'expired' [src/render/lines/prompt-cache.ts:50-56](). A warning state is triggered when the remaining time is less than `getPromptCacheWarningSeconds` [src/render/lines/prompt-cache.ts:8-9]().

Instead of a countdown, the HUD displays the absolute expiry time using `formatAbsoluteTime` [src/render/format-reset-time.ts:78-95](). This ensures the displayed time remains accurate even if the HUD rendering is stale [src/render/lines/prompt-cache.ts:58-61](). The `colorPromptCacheValue` function [src/render/lines/prompt-cache.ts:11-25]() applies appropriate colors based on the cache state.

Sources:
- [src/render/lines/prompt-cache.ts:27-71]()
- [src/render/lines/prompt-cache.ts:28-30]()
- [src/render/lines/prompt-cache.ts:33-35]()
- [src/render/lines/prompt-cache.ts:38-48]()
- [src/render/lines/prompt-cache.ts:50-56]()
- [src/render/lines/prompt-cache.ts:8-9]()
- [src/render/format-reset-time.ts:78-95]()
- [src/render/lines/prompt-cache.ts:58-61]()
- [src/render/lines/prompt-cache.ts:11-25]()

## Session Time and Reset-Time Formatting

The HUD displays session-related timestamps and formats reset times for usage windows.

### Session Time

The `renderSessionTimeLine` function [src/render/lines/session-time.ts]() renders information about the session start date and the last assistant response time. It checks `display.showSessionStartDate` and `display.showLastResponseAt` configuration options.

- **Session Start Date**: If `showSessionStartDate` is true and `ctx.transcript.sessionStart` is available, it formats and displays the session start date [tests/session-time.test.js:56-59]().
- **Last Response Time**: If `showLastResponseAt` is true and `ctx.transcript.lastAssistantResponseAt` is available, it displays the time elapsed since the last assistant response in a relative format (e.g., "5m ago") [tests/session-time.test.js:70-74]().

### Reset Time Formatting

Reset times for usage windows (5-hour, 7-day, and scoped) are formatted using `formatResetTime` [src/render/format-reset-time.ts:25-49](). This function takes a `resetAt` Date, a `mode` (`'relative'`, `'absolute'`, or `'both'`), and `WallClockOptions`.

- **Relative Mode**: `formatRelative` [src/render/format-reset-time.ts:51-68]() calculates the duration until reset (e.g., "2h 30m").
- **Absolute Mode**: `formatAbsoluteTime` [src/render/format-reset-time.ts:78-95]() renders the wall-clock time (e.g., "at 14:30"), adding a date component if the reset is on a different day.
- **Both Mode**: Combines both relative and absolute formats.

The `WallClockOptions` [src/render/format-reset-time.ts:6-9]() allow customization of the hour cycle (`hourCycle`) and whether to show seconds (`showSeconds`).

Sources:
- [src/render/lines/session-time.ts]()
- [tests/session-time.test.js:56-59]()
- [tests/session-time.test.js:70-74]()
- [src/render/format-reset-time.ts:25-49]()
- [src/render/format-reset-time.ts:51-68]()
- [src/render/format-reset-time.ts:78-95]()
- [src/render/format-reset-time.ts:6-9]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/i18n/en.js](dist/i18n/en.js)
- [dist/i18n/en.js.map](dist/i18n/en.js.map)
- [dist/i18n/types.d.ts](dist/i18n/types.d.ts)
- [dist/i18n/types.d.ts.map](dist/i18n/types.d.ts.map)
- [dist/i18n/zh-Hant.d.ts.map](dist/i18n/zh-Hant.d.ts.map)
- [dist/i18n/zh-Hant.js](dist/i18n/zh-Hant.js)
- [dist/i18n/zh-Hant.js.map](dist/i18n/zh-Hant.js.map)
- [src/i18n/en.ts](src/i18n/en.ts)
- [src/i18n/types.ts](src/i18n/types.ts)
- [src/i18n/zh-Hans.ts](src/i18n/zh-Hans.ts)
- [src/i18n/zh-Hant.ts](src/i18n/zh-Hant.ts)
- [tests/i18n.test.js](tests/i18n.test.js)

</details>



The `claude-hud` plugin includes an internationalization (i18n) subsystem to support multiple languages, primarily English and Chinese (Simplified and Traditional). This system manages translation keys, provides language catalogs, and handles language selection, with specific considerations for CJK (Chinese, Japanese, Korean) character rendering.

## Translation Key Types

Translation keys are defined in `src/i18n/types.ts` [src/i18n/types.ts:1-36] as a union type `MessageKey`. These keys are categorized into:
*   **Labels**: General labels for HUD elements (e.g., `label.context`, `label.usage`).
*   **Status**: Messages indicating status (e.g., `status.limitReached`, `status.allTodosComplete`).
*   **Format**: Keys for formatting strings, often containing placeholders (e.g., `format.absoluteTime`, `format.relativeTime`).
*   **Init**: Messages displayed during plugin initialization.

The `Messages` type is a `Record<MessageKey, string>` [src/i18n/types.ts:38], mapping each key to its translated string.

Sources:
*   [src/i18n/types.ts:1-38]()

## Language Catalogs

The plugin currently supports English, Simplified Chinese, and Traditional Chinese. Each language has its own catalog file:

*   **English (`en`)**: Defined in `src/i18n/en.ts` [src/i18n/en.ts:3-43] and exported as `en`.
*   **Simplified Chinese (`zh-Hans`)**: Defined in `src/i18n/zh-Hans.ts` [src/i18n/zh-Hans.ts:3-43] and exported as `zhHans`. The alias `zh` is also mapped to `zh-Hans` for convenience [tests/i18n.test.js:54-55]().
*   **Traditional Chinese (`zh-Hant`)**: Defined in `src/i18n/zh-Hant.ts` [src/i18n/zh-Hant.ts:3-43] and exported as `zhHant`. The alias `zh-TW` is also mapped to `zh-Hant` [tests/i18n.test.js:189-193]().

Each catalog is a JavaScript object where keys correspond to `MessageKey` and values are the translated strings. The `tests/i18n.test.js` [tests/i18n.test.js:186-187]() ensures that the Traditional Chinese locale defines every message key present in the English catalog, preventing missing translations.

Sources:
*   [src/i18n/en.ts:3-43]()
*   [src/i18n/zh-Hans.ts:3-43]()
*   [src/i18n/zh-Hant.ts:3-43]()
*   [tests/i18n.test.js:186-187]()
*   [tests/i18n.test.js:189-193]()
*   [tests/i18n.test.js:54-55]()

## Language Selection

The active language is managed by the `setLanguage` and `getLanguage` functions [tests/i18n.test.js:69-73](). The `t()` function is used to retrieve translated strings based on the currently set language [tests/i18n.test.js:44-50]().

The `HudConfig` includes a `language` property, which defaults to `"en"` if not specified [tests/i18n.test.js:76-78](). The `mergeConfig` function handles language validation, falling back to English for invalid language codes [tests/i18n.test.js:89-91]().

The `getCanonicalLanguage()` function resolves language aliases, mapping `"zh"` to `"zh-Hans"` [tests/i18n.test.js:118-121]() and `"zh-TW"` to `"zh-Hant"` [tests/i18n.test.js:197-200](). This ensures that translations are consistently loaded from the correct catalog files.

### Language Selection Flow

```mermaid
graph TD
    A[User Configures Language] --> B{Is language valid?};
    B -- Yes --> C[Set Language via setLanguage()];
    B -- No / Default --> D[Set Language to "en"];
    C --> E[getCanonicalLanguage() resolves aliases];
    D --> E;
    E --> F[Load corresponding language catalog];
    F --> G[t() function uses loaded catalog];
    G --> H[HUD Renders Translated Strings];
```

Sources:
*   [tests/i18n.test.js:44-50]()
*   [tests/i18n.test.js:69-73]()
*   [tests/i18n.test.js:76-78]()
*   [tests/i18n.test.js:89-91]()
*   [tests/i18n.test.js:118-121]()
*   [tests/i18n.test.js:197-200]()

## CJK-aware Rendering Implications

CJK languages (Chinese, Japanese, Korean) often use characters that occupy two character cells in fixed-width terminal fonts, unlike most Latin-script characters which occupy one. The `claude-hud` rendering system needs to account for this difference to ensure correct alignment and truncation.

The `isCjkLanguage()` function [tests/i18n.test.js:135-150]() determines if the currently active language is a CJK language. This information is crucial for rendering functions that calculate string widths and perform truncation, as they need to use a CJK-aware width calculation (e.g., `grapheme-splitter` or similar logic) to prevent visual glitches. For example, if a line is truncated without CJK awareness, a two-cell character might be cut in half, leading to a corrupted display.

```mermaid
graph TD
    A[Render HUD Element] --> B{Is current language CJK?};
    B -- Yes --> C[Use CJK-aware width calculation];
    B -- No --> D[Use standard width calculation];
    C --> E[Calculate string width];
    D --> E;
    E --> F[Perform truncation/padding based on calculated width];
    F --> G[Render element to terminal];
```

Sources:
*   [tests/i18n.test.js:135-150]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.github/workflows/build-dist.yml](.github/workflows/build-dist.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [RELEASING.md](RELEASING.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This page provides an overview of the development practices, workflow, and standards for contributing to claude-hud. It covers the fork-to-merge developer workflow, build system architecture, testing requirements, version management, and governance policies.

For detailed development environment setup instructions, see [Development Setup](#5.1). For comprehensive testing documentation, see [Testing Strategy](#5.2). For CI/CD pipeline details, see [CI/CD Pipeline](#5.3). For specific contribution guidelines and PR requirements, see [Contributing and Releasing](#5.4). For security policies and community standards, see [Security and Governance](#5.5).

---

## Developer Workflow

The claude-hud development workflow follows a standard fork-and-pull-request model with a critical security constraint: **contributors only modify files in `src/`** — the `dist/` directory is automatically compiled by CI after merge. This separation prevents malicious code injection through pre-compiled artifacts in pull requests.

**Developer Workflow Diagram**

```mermaid
graph TB
    Fork["Fork Repository"]
    Clone["Clone Fork Locally"]
    Branch["Create Feature Branch"]
    
    subgraph "Local Development"
        ModifySrc["Modify src/ Files Only<br/>❌ Do not touch dist/"]
        RunTests["npm ci<br/>npm test<br/>npm run build"]
        Commit["git commit"]
    end
    
    subgraph "Pull Request"
        OpenPR["Open PR to main"]
        CITests["ci.yml Workflow<br/>Test on Node 18.x & 20.x"]
        CodeReview["Code Review<br/>Source-only changes"]
    end
    
    subgraph "Post-Merge Automation"
        MergeToMain["Merge to main"]
        BuildWorkflow["build-dist.yml Workflow<br/>npm run build<br/>git add dist/ --force<br/>git commit -m 'build: compile dist/ [auto]'"]
        DistCommit["dist/ Compiled & Committed"]
    end
    
    Fork --> Clone
    Clone --> Branch
    Branch --> ModifySrc
    ModifySrc --> RunTests
    RunTests --> Commit
    Commit --> OpenPR
    
    OpenPR --> CITests
    CITests --> CodeReview
    CodeReview --> MergeToMain
    
    MergeToMain --> BuildWorkflow
    BuildWorkflow --> DistCommit
```

**Sources:** [CONTRIBUTING.md:1-46](), [.github/workflows/ci.yml:1-24](), [.github/workflows/build-dist.yml:1-42]()

### Fork and Clone

Start by forking the repository on GitHub and cloning your fork locally:

```bash
git clone https://github.com/YOUR_USERNAME/claude-hud.git
cd claude-hud
```

### Create Feature Branch

Create a descriptive branch for your changes:

```bash
git checkout -b fix-context-calculation
```

### Local Development Loop

Install dependencies and verify the build using scripts defined in `package.json` [package.json:13-20]():

```bash
npm ci
npm run build
npm test
```

Modify only files in the `src/` directory. The `dist/` directory is excluded from PRs via [.github/workflows/ci.yml:7-8]() which ignores `dist/**` changes in the CI trigger.

### Testing Before Submission

Run the full test suite locally before opening a PR using the test scripts [package.json:16-17]():

```bash
npm test           # Run all tests
npm run test:coverage  # Generate coverage report using c8
```

See [Testing Strategy](#5.2) for details on test categories and fixtures.

### Pull Request Submission

Open a pull request with:
- Clear description of the problem and solution
- Test evidence or explanation why tests aren't needed
- Only `src/` file modifications (no `dist/` changes) [CONTRIBUTING.md:32-34]()

The CI workflow ([.github/workflows/ci.yml:1-24]()) tests your changes on Node.js 18.x and 20.x [.github/workflows/ci.yml:15]().

**Sources:** [CONTRIBUTING.md:1-46](), [.github/workflows/ci.yml:1-24](), [package.json:13-20]()

---

## Build and Compilation

The build system transforms TypeScript source code in `src/` into executable JavaScript in `dist/` as specified by the `main` entry point [package.json:6](). The compilation process is automated by CI to ensure build integrity.

**Build Pipeline Diagram**

```mermaid
graph LR
    subgraph "Source Code"
        srcIndex["src/index.ts<br/>Entry point"]
        srcConstants["src/constants.ts<br/>System constants"]
    end
    
    subgraph "Build Configuration"
        tsconfig["tsconfig.json<br/>Compiler options"]
        packageJson["package.json<br/>Build scripts"]
    end
    
    subgraph "Build Process"
        tsc["tsc<br/>TypeScript Compiler"]
    end
    
    subgraph "Output Artifacts"
        distIndex["dist/index.js<br/>Executable"]
    end
    
    srcIndex --> tsc
    srcConstants --> tsc
    
    tsconfig --> tsc
    packageJson --> tsc
    
    tsc --> distIndex
```

**Sources:** [CONTRIBUTING.md:32-39](), [.github/workflows/build-dist.yml:29-42](), [package.json:6-15]()

### Build Command

The `npm run build` command executes the TypeScript compiler [package.json:14]():

```bash
npm run build  # Invokes tsc
```

### Build Verification

The build-dist workflow ([.github/workflows/build-dist.yml:33-34]()) verifies that the primary artifact exists after compilation:

```bash
test -f dist/index.js || exit 1
```

### Automated dist/ Commits

After merging a PR to `main`, the `build-dist.yml` workflow:

1. Compiles source: `npm run build` [.github/workflows/build-dist.yml:31]()
2. Force-adds dist: `git add dist/ --force` [.github/workflows/build-dist.yml:40]()
3. Commits with tag: `git commit -m "build: compile dist/ [auto]"` [.github/workflows/build-dist.yml:41]()
4. Pushes back to main

The `[auto]` tag in the commit message prevents infinite loops by causing the workflow to skip itself ([.github/workflows/build-dist.yml:17]()).

**Sources:** [.github/workflows/build-dist.yml:1-42](), [CONTRIBUTING.md:32-39]()

---

## Testing Requirements

All pull requests must pass the test suite on both Node.js 18.x and 20.x. The CI workflow ([.github/workflows/ci.yml:1-24]()) enforces this requirement.

| Test Category | Command | Purpose |
|---------------|---------|---------|
| Unit/Integration | `npm test` | Build and run Node.js native tests [package.json:16]() |
| Coverage | `npm run test:coverage` | Generate coverage with `c8` [package.json:17]() |
| Snapshots | `npm run test:update-snapshots` | Update golden-output fixtures [package.json:18]() |
| Stdin Smoke Test | `npm run test:stdin` | Verify rendering via piped JSON [package.json:19]() |

### Test Matrix

The CI workflow tests on multiple Node.js versions [.github/workflows/ci.yml:15]():

```yaml
strategy:
  matrix:
    node-version: [18.x, 20.x]
```

### Running Tests Locally

Execute tests before submitting a PR:

```bash
npm ci                    # Clean install dependencies
npm test                  # Run all tests
npm run test:coverage     # Generate coverage report
```

For detailed testing documentation including fixtures like `render-basic.txt` [tests/fixtures/expected/render-basic.txt:1-2](), see [Testing Strategy](#5.2).

**Sources:** [.github/workflows/ci.yml:1-24](), [CONTRIBUTING.md:13-23](), [package.json:13-20]()

---

## Version Management and Releases

Version numbers must be synchronized across three files to ensure consistent plugin identification. Releases are triggered by pushing git tags matching the pattern `v*.*.*`.

**Version Synchronization Diagram**

```mermaid
graph TB
    subgraph "Version Files"
        packageJson["package.json<br/>'version': '0.8.0'"]
        pluginJson[".claude-plugin/plugin.json<br/>'version': '0.8.0'"]
        marketJson[".claude-plugin/marketplace.json<br/>'version': '0.8.0'"]
    end
    
    subgraph "Release Process"
        UpdateVersions["1. Update version in all 3 files"]
        UpdateChangelog["2. Update CHANGELOG.md"]
        CommitMerge["3. Commit and merge to main"]
        CreateTag["4. Create git tag vX.Y.Z"]
    end
    
    subgraph "Automated Release"
        ReleaseWorkflow["release.yml Workflow<br/>npm run build<br/>npm test"]
        CreateRelease["Create GitHub Release<br/>Extract notes from CHANGELOG.md"]
    end
    
    UpdateVersions --> packageJson
    UpdateVersions --> pluginJson
    UpdateVersions --> marketJson
    
    UpdateChangelog --> CommitMerge
    CommitMerge --> CreateTag
    
    CreateTag --> ReleaseWorkflow
    ReleaseWorkflow --> CreateRelease
```

**Sources:** [CONTRIBUTING.md:48-76](), [.github/workflows/release.yml:1-25](), [package.json:3](), [.claude-plugin/plugin.json:4](), [.claude-plugin/marketplace.json:9]()

### Version File Synchronization

When releasing a new version, update the version number in these locations:

| File | Field | Current Value | Location |
|------|-------|---------------|----------|
| `package.json` | `"version"` | `0.8.0` | [package.json:3]() |
| `.claude-plugin/plugin.json` | `"version"` | `0.8.0` | [.claude-plugin/plugin.json:4]() |
| `.claude-plugin/marketplace.json` | `"version"` | `0.8.0` | [.claude-plugin/marketplace.json:9]() |

### Semantic Versioning

The project follows semantic versioning ([CONTRIBUTING.md:70-75]()):

- **PATCH** (0.0.x): Bug fixes, minor improvements
- **MINOR** (0.x.0): New features, non-breaking changes
- **MAJOR** (x.0.0): Breaking changes

### Release Workflow Trigger

The release workflow ([.github/workflows/release.yml:1-25]()) triggers on tags matching `v*.*.*`:

```yaml
on:
  push:
    tags:
      - "v*.*.*"
```

### How Users Receive Updates

Claude Code compares the installed version against the `version` field in `plugin.json` [.claude-plugin/plugin.json:4](). Users update via the `/plugin` interface [CONTRIBUTING.md:63-68]().

**Sources:** [CONTRIBUTING.md:48-76](), [.github/workflows/release.yml:1-25](), [CHANGELOG.md:1-13]()

---

## Security and Governance

The project maintains strict build security and follows standard community governance.

### Build Security Model

The separation of `src/` (developer-modified) and `dist/` (CI-compiled) prevents a critical attack vector: malicious contributors cannot inject pre-compiled code into pull requests [CONTRIBUTING.md:32-39](). Reviewers only inspect human-readable TypeScript source.

### Claude Code Integration

The repository includes a Claude Code GitHub Action ([.github/workflows/claude.yml:1-48]()) that allows the model to assist with issues and pull requests when tagged with `@claude` [.github/workflows/claude.yml:16-19](). It uses the `claude-opus-4-5-20251101` model [.github/workflows/claude.yml:47]().

### Code Style and Standards

The project optimizes for clarity and quick review ([CONTRIBUTING.md:25-29]()):

| Standard | Requirement |
|----------|-------------|
| Change Scope | Keep changes focused and small |
| Testing | Prefer tests for behavior changes |
| Dependencies | Avoid introducing dependencies unless necessary [package.json:31-35]() |
| File Modifications | Only modify `src/` files in PRs |

**Sources:** [CONTRIBUTING.md:13-29](), [.github/workflows/claude.yml:1-48](), [package.json:31-35]()

---

## Related Documentation

- [Development Setup](#5.1) - Local environment setup and build instructions
- [Testing Strategy](#5.2) - Test categories, fixtures, and snapshot updates
- [CI/CD Pipeline](#5.3) - Detailed workflow documentation
- [Contributing and Releasing](#5.4) - PR requirements and standards
- [Security and Governance](#5.5) - Security policy and code of conduct

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [RELEASING.md](RELEASING.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/clean-dist.mjs](scripts/clean-dist.mjs)
- [tests/build-output.test.js](tests/build-output.test.js)
- [tsconfig.json](tsconfig.json)

</details>



This page covers setting up a local development environment for contributing to `claude-hud`. It explains how to install dependencies, build the plugin from source, run tests, and understand the TypeScript compilation workflow.

## Prerequisites

The `claude-hud` plugin requires Node.js version 18.0.0 or higher.

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Node.js | ≥18.0.0 | Runtime environment [package.json:29]() |
| npm | (bundled) | Package manager |
| TypeScript | ^7.0.2 | Source language (dev dependency) [package.json:35]() |
| Git | Any modern | Version control |

Sources: [package.json:28-31](), [package.json:35]()

## Initial Setup

### Clone and Install

```bash
# Fork and clone the repository
git clone https://github.com/YOUR_USERNAME/claude-hud.git
cd claude-hud

# Install dependencies
npm install
```

### Development Dependencies

The plugin has zero production dependencies and uses only development dependencies for building and testing:

| Package | Version | Purpose |
|---------|---------|---------|
| `typescript` | ^7.0.2 | TypeScript compiler [package.json:35]() |
| `@types/node` | ^26.2.0 | Node.js type definitions [package.json:33]() |
| `c8` | ^11.0.0 | Code coverage tool [package.json:34]() |

Sources: [package.json:32-36](), [package-lock.json:11-15]()

## Development Workflow Diagram

This diagram bridges the "Natural Language Space" of development tasks to the "Code Entity Space" of npm scripts and file structures.

```mermaid
graph TD
    subgraph "Developer Machine"
        SrcFiles["src/*.ts<br/>TypeScript source files"]
        Tests["tests/*.test.js<br/>Test suites"]
        
        NPMbuild["npm run build<br/>tsc"]
        NPMdev["npm run dev<br/>tsc --watch"]
        NPMtest["npm test<br/>node --test"]
        NPMcoverage["npm run test:coverage<br/>c8 coverage report"]
        NPMtestStdin["npm run test:stdin<br/>Simulate Claude Code input"]
    end
    
    subgraph "Local Filesystem"
        NodeModules["node_modules/<br/>Installed packages"]
        DistDir["dist/<br/>Compiled output"]
        TSConfig["tsconfig.json<br/>Compiler options"]
        CleanDistScript["scripts/clean-dist.mjs<br/>Removes dist/"]
    end
    
    subgraph "Git Operations"
        GitAdd["git add src/<br/>Stage source changes"]
        GitIgnore[".gitignore<br/>Excludes dist/ and logs"]
    end
    
    SrcFiles --> NPMbuild
    SrcFiles --> NPMdev
    TSConfig --> NPMbuild
    CleanDistScript --> NPMbuild
    NPMbuild --> DistDir
    NPMdev --> DistDir
    
    Tests --> NPMtest
    DistDir --> NPMtest
    
    Tests --> NPMcoverage
    DistDir --> NPMcoverage
    
    NPMtestStdin --> DistDir
    
    SrcFiles --> GitAdd
    GitIgnore -.->|Filters| DistDir
    GitAdd --> GitIgnore
```

Sources: [package.json:13-20](), [tsconfig.json:1-19](), [.gitignore:1-59](), [scripts/clean-dist.mjs:1-7]()

## Building the Plugin

### TypeScript Compilation

The build process compiles TypeScript files from `src/` into JavaScript in `dist/`. The configuration in `tsconfig.json` targets `ES2022` with `NodeNext` module resolution [tsconfig.json:3-5]().

The `build` script first executes `scripts/clean-dist.mjs` to remove the existing `dist/` directory, ensuring a clean build [package.json:15](), [scripts/clean-dist.mjs:1-7](). This prevents orphaned compiled artifacts from previous builds [CHANGELOG.md:96-97]().

```bash
# Single build
npm run build

# Watch mode for active development
npm run dev
```

Sources: [package.json:14-16](), [tsconfig.json:1-16](), [scripts/clean-dist.mjs:1-7](), [CHANGELOG.md:96-97]()

### Build Output Structure

After running `npm run build`, the `dist/` directory is populated with compiled assets. This directory is gitignored [ .gitignore:7]() to ensure only source files are reviewed in PRs.

```
dist/
├── index.js              # Entry point [package.json:6]
├── index.d.ts            # Type declarations [tsconfig.json:13]
├── index.js.map          # Source maps [tsconfig.json:15]
└── ...                   # Compiled sub-modules
```

Sources: [package.json:6](), [tsconfig.json:7-15](), [.gitignore:7]()

## dist/ Directory Strategy

The repository maintains a specific strategy for the `dist/` folder: it is gitignored for developers but present on the `main` branch for production use. This is managed by a CI workflow that builds and commits `dist/` after each merge to `main`.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git/GitHub
    participant CI as CI (GitHub Actions)
    
    Note over Dev,Git: Development Phase
    Dev->>Dev: Edit src/*.ts
    Dev->>Dev: npm run build
    Note right of Dev: dist/ updated locally
    Dev->>Git: git push (src/ changes only)
    Note over Git: dist/ is gitignored
    
    Note over Git,CI: Merge Phase
    Git->>CI: Merge to main
    CI->>CI: npm ci
    CI->>CI: npm run build
    CI->>Git: Force commit dist/ [auto]
    Note over Git: Production dist/ updated
```

Sources: [.gitignore:5-7](), [package.json:15]()

## Running and Testing

### Basic Test Execution

The project uses the built-in Node.js test runner [package.json:17]().

```bash
# Build and run tests
npm test

# Run tests with coverage
npm run test:coverage

# Update snapshots if rendering changes
npm run test:update-snapshots
```

Sources: [package.json:17-19]()

### Stdin Smoke Test

A specific script exists to test the HUD with a mock JSON payload to simulate Claude Code's statusline input:

```bash
npm run test:stdin
```

This command pipes a JSON object containing `model`, `context_window`, and `transcript_path` into `node dist/index.js` [package.json:20](). This allows for quick verification of the plugin's output given a predefined input structure.

Sources: [package.json:20]()

## Debugging

The plugin includes a shared debug utility in `src/debug.ts`. You can enable verbose logging by setting the `DEBUG` environment variable [src/debug.ts:4]().

```bash
# Enable all HUD debug logs
DEBUG=claude-hud node dist/index.js

# Enable all debug logs
DEBUG=* node dist/index.js
```

The `createDebug` function allows namespacing logs (e.g., `[claude-hud:config]`) to isolate issues in specific subsystems [src/debug.ts:10-16]().

Sources: [src/debug.ts:1-16]()

## Local Integration with Claude Code

To test the plugin within the actual Claude Code environment:

1.  **Build the plugin**: `npm run build`
2.  **Locate the entry point**: The absolute path to `dist/index.js`.
3.  **Configure Claude Code**: Update your statusline command to point to your local build.

```bash
# Example manual test (MacOS/Linux)
echo '{"model":{"display_name":"Opus"}}' | node dist/index.js
```

Sources: [package.json:20]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TESTING.md](TESTING.md)
- [src/render/lines/added-dirs.ts](src/render/lines/added-dirs.ts)
- [src/render/lines/session-tokens.ts](src/render/lines/session-tokens.ts)
- [src/render/skills-mcp-line.ts](src/render/skills-mcp-line.ts)
- [src/render/tools-line.ts](src/render/tools-line.ts)
- [tests/fixtures/expected/render-basic.txt](tests/fixtures/expected/render-basic.txt)
- [tests/fixtures/transcript-basic.jsonl](tests/fixtures/transcript-basic.jsonl)
- [tests/fixtures/transcript-render.jsonl](tests/fixtures/transcript-render.jsonl)
- [tests/identity-coverage.test.js](tests/identity-coverage.test.js)
- [tests/integration.test.js](tests/integration.test.js)
- [tests/readme-options.test.js](tests/readme-options.test.js)
- [tests/session-tokens-coverage.test.js](tests/session-tokens-coverage.test.js)
- [tests/usage-coverage.test.js](tests/usage-coverage.test.js)

</details>



## Purpose and Scope

This page documents the comprehensive testing strategy for `claude-hud`, including unit tests, integration tests, and golden-output validation. It covers test organization, execution, fixtures, and contribution guidelines. The testing framework is built on the native Node.js test runner to minimize dependencies and ensure fast execution.

**Sources:** [TESTING.md:1-73](), [tests/usage-coverage.test.js:1-2](), [tests/integration.test.js:1-9]()

---

## Testing Philosophy

The testing strategy follows a three-tier approach optimized for a deterministic terminal application. Tests execute in under 5 seconds and serve as a reliable merge gate for pull requests. The philosophy emphasizes:

1.  **Deterministic validation** of core parsing and rendering logic.
2.  **Regression detection** through golden-output snapshots.
3.  **Fast feedback** to support frequent contributor runs.
4.  **Platform Neutrality** validating behavior across Linux, macOS, and Windows.

**Sources:** [TESTING.md:1-10](), [tests/identity-coverage.test.js:1-2]()

---

## Test Architecture Overview

```mermaid
graph TB
    subgraph "Test Layers"
        Unit["Unit Tests<br/>tests/usage-coverage.test.js<br/>tests/identity-coverage.test.js<br/>tests/session-tokens-coverage.test.js<br/>tests/readme-options.test.js"]
        Integration["Integration Tests<br/>tests/integration.test.js"]
        Golden["Golden-Output Tests<br/>tests/fixtures/expected/"]
    end
    
    subgraph "System Under Test"
        RenderUsageLine["render/lines/usage.js<br/>renderUsageLine"]
        RenderIdentityLine["render/lines/identity.js<br/>renderIdentityLine"]
        RenderSessionTokensLine["render/lines/session-tokens.js<br/>renderSessionTokensLine"]
        RenderAddedDirsLine["render/lines/added-dirs.js<br/>renderAddedDirsLine"]
        RenderSkillsLine["render/skills-mcp-line.ts<br/>renderSkillsLine"]
        RenderMcpLine["render/skills-mcp-line.ts<br/>renderMcpLine"]
        CLI["dist/index.js<br/>Full Pipeline"]
    end
    
    subgraph "Test Fixtures"
        BasicTranscript["transcript-basic.jsonl<br/>Minimal tool/agent data"]
        RenderTranscript["transcript-render.jsonl<br/>Complete rendering scenarios"]
        ExpectedOutput["expected/render-basic.txt<br/>Known good output"]
    end
    
    subgraph "CI Execution"
        CIWorkflow[".github/workflows/ci.yml<br/>npm run test:coverage"]
    end
    
    Unit -->|"Tests"| RenderUsageLine
    Unit -->|"Tests"| RenderIdentityLine
    Unit -->|"Tests"| RenderSessionTokensLine
    Unit -->|"Tests"| RenderAddedDirsLine
    Unit -->|"Tests"| RenderSkillsLine
    Unit -->|"Tests"| RenderMcpLine
    
    Integration -->|"Executes"| CLI
    Golden -->|"Validates"| CLI
    
    BasicTranscript -->|"Used by"| Unit
    RenderTranscript -->|"Used by"| Integration
    ExpectedOutput -->|"Compared by"| Integration
    
    Unit -->|"Runs in"| CIWorkflow
    Integration -->|"Runs in"| CIWorkflow
```

**Test Layer Responsibilities:**

| Layer | Files | Target | Validation Method |
| :--- | :--- | :--- | :--- |
| **Unit** | `usage-coverage.test.js`, `identity-coverage.test.js`, `session-tokens-coverage.test.js`, `readme-options.test.js` | Pure functions, logic, and OS-specific branch handling | Deterministic input/output assertions and mocks |
| **Integration** | `integration.test.js` | Full CLI pipeline | End-to-end stdin → stdout validation |
| **Golden-Output** | `expected/*.txt` | UI consistency | Snapshot comparison with ANSI stripping |

**Sources:** [TESTING.md:11-26](), [tests/usage-coverage.test.js:1-2](), [tests/integration.test.js:27-34]()

---

## Unit Tests: Core Logic

### Rendering Logic Tests

The `tests/usage-coverage.test.js`, `tests/identity-coverage.test.js`, and `tests/session-tokens-coverage.test.js` files validate output formatting functions using a shared `baseContext()` fixture. They test how the HUD responds to different configuration states and data inputs.

| Function | Test Coverage | Source |
| :--- | :--- | :--- |
| `renderUsageLine` | Thresholds, compact mode, balance labels, reset times | [tests/usage-coverage.test.js:63-181]() |
| `renderIdentityLine` | Context value modes (percent, tokens, both, remaining), token breakdown, autocompact buffer | [tests/identity-coverage.test.js:57-173]() |
| `renderSessionTokensLine` | Token formatting (k, M), cache token display, null conditions | [tests/session-tokens-coverage.test.js:57-151]() |
| `renderAddedDirsLine` | Truncation, normalization, hyperlink generation, overflow handling | [src/render/lines/added-dirs.ts:36-56]() |
| `renderSkillsLine` | Visibility toggle, name sanitization, truncation, overflow | [src/render/skills-mcp-line.ts:9-15]() |
| `renderMcpLine` | Visibility toggle, name sanitization, truncation, overflow | [src/render/skills-mcp-line.ts:17-23]() |

**Sources:** [tests/usage-coverage.test.js:63-181](), [tests/identity-coverage.test.js:57-173](), [tests/session-tokens-coverage.test.js:57-151](), [src/render/lines/added-dirs.ts:36-56](), [src/render/skills-mcp-line.ts:9-23]()

### Version Resolution and Cache

The `tests/version.test.js` validates the complex logic required to detect the installed version of Claude Code across different operating systems.

```mermaid
graph LR
    subgraph "tests/version.test.js"
        ParseTests["_parseClaudeCodeVersion<br/>SemVer + Suffixes"]
        InvocationTests["_getClaudeVersionInvocation<br/>OS-specific commands"]
        CacheTests["getClaudeCodeVersion<br/>Persistence & Invalidation"]
    end
    
    subgraph "src/version.ts"
        parse["_parseClaudeCodeVersion"]
        invoke["_getClaudeVersionInvocation"]
        cache["readVersionCache / writeVersionCache"]
    end
    
    ParseTests -->|"Tests"| parse
    InvocationTests -->|"Tests"| invoke
    CacheTests -->|"Tests"| cache
```

**Key Coverage:**
*   **Windows Support:** Validates that `.cmd` and `.bat` files are invoked via `cmd.exe /c` [tests/version.test.js:47-57]().
*   **Cache Invalidation:** Ensures the version is re-checked if the Claude binary's `mtime` changes [tests/version.test.js:178-195]().
*   **Prerelease Parsing:** Confirms SemVer strings like `2.2.0-beta.1+abc123` are correctly extracted [tests/version.test.js:32-37]().

**Sources:** [tests/version.test.js:32-57](), [src/version.ts:189-217]()

### Context Window Fallback

The `tests/context-cache.test.js` file validates the resilience mechanism that prevents the HUD from showing 0% context usage during Claude Code processing glitches.

*   **Suspicious Frame Detection:** Tests that frames with high total tokens but 0% usage trigger a cache lookup [tests/context-cache.test.js:72-113]().
*   **Cache TTL:** Validates that writes are throttled based on `WRITE_TTL_MS` (3000ms) [src/context-cache.ts:15-15]().
*   **Directory Sweeping:** Ensures the cache doesn't grow indefinitely by testing the `_sweepCacheForTests` function [tests/context-cache.test.js:10-11]().

**Sources:** [tests/context-cache.test.js:72-113](), [src/context-cache.ts:116-146]()

### Documentation Consistency Tests

The `tests/readme-options.test.js` ensures that documentation remains consistent with the codebase.

*   **README.zh.md Sync:** Verifies that all option keys present in `README.md` are also present in `README.zh.md` [tests/readme-options.test.js:13-17]().
*   **Specific Content Check:** Confirms that `README.zh.md` correctly states that `display.externalUsagePath` must be an absolute path [tests/readme-options.test.js:19-24]().

**Sources:** [tests/readme-options.test.js:13-24]()

---

## Integration Tests: End-to-End Validation

The `tests/integration.test.js` file validates the complete pipeline from stdin input to stdout output.

```mermaid
sequenceDiagram
    participant Test as integration.test.js
    participant CLI as dist/index.js
    participant Fixtures as tests/fixtures/
    participant Expected as expected/render-basic.txt
    
    Test->>Test: "Create stdin JSON with fixture path"
    Test->>CLI: "spawnSync('node', ['dist/index.js'])"
    CLI->>Fixtures: "Read transcript-render.jsonl"
    CLI->>CLI: "Process RenderContext"
    CLI->>Test: "Output rendered lines"
    Test->>Test: "stripAnsi(stdout)"
    Test->>Expected: "Compare with snapshot"
```

**Golden-Output Comparison:**
The integration test compares the stripped CLI output against a known good snapshot.
*   **ANSI Stripping:** Uses a regex to remove escape sequences for deterministic comparison [tests/integration.test.js:10-17]().
*   **Deterministic Environment:** Sets `LANG=C` and mocks the project directory structure to ensure output stability [tests/integration.test.js:36-58]().
*   **Added Directories:** Tests the rendering of `added_dirs` basenames on the project line, including scenarios with multiple directories, empty arrays, and `null` values [tests/integration.test.js:77-198]().

**Sources:** [tests/integration.test.js:10-75](), [tests/integration.test.js:77-198]()

---

## Test Fixtures

Fixtures are stored in `tests/fixtures/` and provide reproducible data states.

| Fixture | Purpose | Key Content |
| :--- | :--- | :--- |
| `transcript-basic.jsonl` | Unit test parsing | Minimal tool/agent events [tests/fixtures/transcript-basic.jsonl:1-6]() |
| `transcript-render.jsonl` | Integration tests | Diverse set of tools, agents, and todos for full rendering [tests/fixtures/transcript-render.jsonl:1-7]() |
| `expected/render-basic.txt` | Golden Output | The expected plain-text representation of the HUD [tests/fixtures/expected/render-basic.txt:1-2]() |

**Sources:** [tests/fixtures/transcript-basic.jsonl:1-6](), [tests/fixtures/transcript-render.jsonl:1-7](), [tests/fixtures/expected/render-basic.txt:1-2]()

---

## Test Execution

### Local Execution
Tests are executed using the native Node.js test runner.

*   **Run All Tests:** `npm test`
*   **Coverage:** `npm run test:coverage` (uses `c8` to instrument the code)
*   **Update Snapshots:** `UPDATE_SNAPSHOTS=1 npm test` [tests/integration.test.js:67-70]().

### CI Pipeline
The CI environment runs tests on every PR to ensure no regressions.
*   **Matrix:** Tests are run against Node.js 18.x and 20.x.
*   **Coverage Reporting:** Automated reporting of line and branch coverage.

**Sources:** [TESTING.md:39-67](), [tests/integration.test.js:67-70]()

---

## Snapshot Management

When rendering logic changes (e.g., adding a new icon or changing a color threshold), snapshots must be updated.

1.  Run `UPDATE_SNAPSHOTS=1 npm test`.
2.  Review the diff in `tests/fixtures/expected/`.
3.  Commit the updated snapshot along with the code change.

**Sources:** [tests/integration.test.js:67-71](), [TESTING.md:52-57]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/build-dist.yml](.github/workflows/build-dist.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MAINTAINERS.md](MAINTAINERS.md)

</details>



This document explains the GitHub Actions workflows that automate testing, building, and releasing `claude-hud`. The CI/CD pipeline implements a security-critical separation where developers only modify source files (`src/`) in pull requests, and automated workflows handle compilation of the `dist/` directory after merge.

For local development and testing setup, see [Development Setup](). For testing strategy and fixtures, see [Testing Strategy](). For contribution guidelines and release procedures, see [Contributing Guidelines]().

## Purpose and Scope

The `claude-hud` repository uses four GitHub Actions workflows to enforce code quality, automate builds, manage releases, and provide AI-assisted maintenance:

1.  **ci.yml** - Validates all changes through automated testing on multiple Node.js versions.
2.  **build-dist.yml** - Compiles TypeScript source to JavaScript distribution files and commits them to `main`.
3.  **release.yml** - Publishes GitHub releases with extracted changelog notes when version tags are created.
4.  **claude.yml** - Integrates `claude-code-action` for automated assistance on issues and pull requests.

This pipeline architecture prevents malicious code injection by excluding `dist/` changes from pull requests and regenerating compiled artifacts from trusted source code after merge.

Sources: [.github/workflows/ci.yml:1-24](), [.github/workflows/build-dist.yml:1-42](), [.github/workflows/release.yml:1-40](), [.github/workflows/claude.yml:1-48](), [CONTRIBUTING.md:32-39]()

## Workflow Architecture

The workflows operate at different stages of the development lifecycle and have distinct trigger conditions.

**Workflow Trigger Flow**

```mermaid
graph TB
    PR["Pull Request<br/>src/ changes only"]
    Main["Push to main<br/>(after PR merge)"]
    Tag["Git Tag<br/>v*.*.*"]
    Comment["Issue/PR Comment<br/>mentioning @claude"]
    
    CI["ci.yml<br/>Test validation"]
    Build["build-dist.yml<br/>Compile dist/"]
    Release["release.yml<br/>GitHub Release"]
    Claude["claude.yml<br/>Claude Code Action"]
    
    PR -->|"Triggers on PR"| CI
    Main -->|"Triggers on push"| CI
    Main -->|"Triggers on push<br/>(if no [auto] tag)"| Build
    Tag -->|"Triggers on tag"| Release
    Comment -->|"Triggers on @claude"| Claude
    
    CI -->|"Tests pass"| Merge["Merge to main"]
    Merge --> Main
    
    Build -->|"Compiles & commits"| AutoCommit["Commit with [auto] tag"]
    AutoCommit -->|"Pushes back to main"| Main
    
    Main -.->|"[auto] tag prevents loop"| Build
    
    Release -->|"Creates"| GHRelease["GitHub Release"]
```

Sources: [.github/workflows/ci.yml:3-8](), [.github/workflows/build-dist.yml:4-5](), [.github/workflows/release.yml:4-6](), [.github/workflows/claude.yml:4-11]()

## CI Workflow (ci.yml)

The `ci.yml` workflow runs on every pull request and push to `main` (except when `dist/` files are modified). It validates code quality by running the test suite across multiple Node.js versions.

**Workflow Configuration**

| Property | Value | Purpose |
|----------|-------|---------|
| **Name** | CI | Identifies workflow in Actions UI |
| **Triggers** | `pull_request`, `push` to `main` | Runs on all changes |
| **Path Ignore** | `dist/**` | Prevents running on automated dist/ commits |
| **Node Versions** | 18.x, 20.x | Tests across LTS versions |

**Workflow Steps**

```mermaid
graph LR
    Checkout["actions/checkout@v6<br/>Clone repository"]
    SetupNode["actions/setup-node@v6<br/>Install Node.js"]
    NPMInstall["npm ci<br/>Install dependencies"]
    Test["npm run test:coverage<br/>Run tests with coverage"]
    
    Checkout --> SetupNode
    SetupNode --> NPMInstall
    NPMInstall --> Test
    
    Test -->|"Success"| Pass["✓ Checks pass"]
    Test -->|"Failure"| Fail["✗ Block merge"]
```

The workflow executes these steps:

1.  **Checkout** - Uses `actions/checkout@v6` to clone the repository [github/workflows/ci.yml:17]().
2.  **Node Setup** - Uses `actions/setup-node@v6` with `cache: npm` for faster runs [github/workflows/ci.yml:18-21]().
3.  **Install Dependencies** - Runs `npm ci` to install exact versions from `package-lock.json` [github/workflows/ci.yml:22]().
4.  **Test with Coverage** - Executes `npm run test:coverage` which runs the test suite and calculates code coverage [github/workflows/ci.yml:23]().

Additionally, a dedicated job `windows-git` runs on `windows-latest` to specifically test Git integration on Windows, which often has platform-specific quirks [github/workflows/ci.yml:25-50](). This job builds the project and then executes `tests/git.test.js` and `tests/git-runner.test.js` using PowerShell [github/workflows/ci.yml:36-37](). It includes custom error handling to format test failures as GitHub Action error annotations [github/workflows/ci.yml:41-49]().

Sources: [.github/workflows/ci.yml:1-24](), [CONTRIBUTING.md:16-18]()

## Build Workflow (build-dist.yml)

The `build-dist.yml` workflow automatically compiles TypeScript source files to JavaScript and commits the results to the `dist/` directory. This ensures `dist/` always reflects trusted source code.

**Infinite Loop Prevention**

The workflow uses a critical condition to prevent infinite recursion:
`if: "!contains(github.event.head_commit.message, '[auto]')"` [.github/workflows/build-dist.yml:17](). This checks the commit message for the `[auto]` tag added by the bot.

**Build Process Details**

1.  **Checkout with Token** - Uses `secrets.GITHUB_TOKEN` to allow pushing back to the repository [github/workflows/build-dist.yml:22]().
2.  **Compile and Verify** - Runs `npm run build` and verifies `dist/index.js` exists [github/workflows/build-dist.yml:31-34]().
3.  **Automated Commit** - Configures git user as `github-actions[bot]` and force-adds the `dist/` directory [github/workflows/build-dist.yml:38-40]().
4.  **Conditional Push** - Only commits and pushes if there are actual changes in the staged `dist/` files [github/workflows/build-dist.yml:41-42]().

Sources: [.github/workflows/build-dist.yml:1-42](), [CONTRIBUTING.md:32-39]()

## Release Workflow (release.yml)

The `release.yml` workflow creates GitHub releases when semantic version tags (e.g., `v1.2.3`) are pushed.

**Release Note Extraction**

Unlike standard release actions, this workflow extracts specific version notes from `CHANGELOG.md` using `awk` [github/workflows/release.yml:25-36](). It searches for the header matching the tag version and stops at the next version header.

**Workflow Steps**

1.  **Validation** - Runs `npm run build`, `npm test`, and `npm run test:coverage` to ensure the tagged code is stable [github/workflows/release.yml:21-23]().
2.  **Note Generation** - Extracts the relevant section from `CHANGELOG.md` into `RELEASE_NOTES.md`.
3.  **GitHub Release** - Uses `softprops/action-gh-release@v2` with the extracted notes as the body [github/workflows/release.yml:38-41]().

Sources: [.github/workflows/release.yml:1-40](), [CONTRIBUTING.md:48-59]()

## Claude Code Integration (claude.yml)

The repository includes a `claude.yml` workflow that allows `claude-code` to interact directly with issues and pull requests when tagged with `@claude`.

**Permissions and Capabilities**

The workflow grants Claude specific permissions:
- `contents: read`, `pull-requests: read`, `issues: read` [github/workflows/claude.yml:22-24]()
- `actions: read` - This is crucial as it allows Claude to read CI results on PRs to help debug test failures [github/workflows/claude.yml:26,40-41]()

**Execution**

It uses `anthropics/claude-code-action@v1` with the `claude-opus-4-5-20251101` model [github/workflows/claude.yml:35,47](). This enables automated code reviews, PR descriptions, and issue triaging directly within the GitHub UI.

Sources: [.github/workflows/claude.yml:1-48]()

## Security Model: Source-Only PRs

The pipeline implements a strict security model to prevent malicious code injection via compiled artifacts.

**The Workflow Policy**

- Developers **must only** modify files in `src/` [CONTRIBUTING.md:48]().
- Pull Requests containing changes to `dist/` are discouraged or ignored by the CI validation [github/workflows/ci.yml:7-8]().
- After a PR is merged to `main`, the `build-dist` workflow regenerates `dist/` from the trusted source and commits it [CONTRIBUTING.md:33-39]().

**Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Source["TypeScript Source Code"]
        Compiled["Compiled Distribution"]
        Bot["Automated Bot User"]
        Security["Security Policy"]
    end

    subgraph "Code Entity Space"
        SrcDir["src/ directory"]
        DistDir["dist/ directory"]
        BotUser["github-actions[bot]"]
        AutoTag["[auto] commit tag"]
        BuildWF[".github/workflows/build-dist.yml"]
    end

    Source --- SrcDir
    Compiled --- DistDir
    Bot --- BotUser
    Security --- AutoTag
    Security --- BuildWF
```

Sources: [CONTRIBUTING.md:32-47](), [.github/workflows/build-dist.yml:38-41]()

## Version Management

Releasing a new version requires manual synchronization across three configuration files before tagging.

**Required File Updates**

| File Path | Purpose |
|-----------|---------|
| `package.json` | Node.js package versioning [CONTRIBUTING.md:66]() |
| `.claude-plugin/plugin.json` | Claude Code plugin versioning [CONTRIBUTING.md:67]() |
| `.claude-plugin/marketplace.json` | Marketplace listing versioning [CONTRIBUTING.md:68]() |

**Release Strategy**

1.  Update version numbers in the three files above.
2.  Update `CHANGELOG.md` with the new version header (e.g., `## [X.Y.Z]`).
3.  Commit and merge to `main`.
4.  Create a git tag `vX.Y.Z`.
5.  Push the tag to trigger `release.yml`.

Sources: [CONTRIBUTING.md:48-76](), [.github/workflows/release.yml:4-6]()

## Dependabot and CODEOWNERS

The repository uses Dependabot for automated dependency updates and `CODEOWNERS` to define responsibility for code sections.

**Dependabot Configuration**

Dependabot is configured to check for `npm` package updates weekly and will open up to 5 pull requests for these updates [github/dependabot.yml:1-7](). This helps keep dependencies secure and up-to-date.

**CODEOWNERS**

The `.github/CODEOWNERS` file specifies that `@jarrodwatts` is the owner for all files in the repository (`* @jarrodwatts`) [github/CODEOWNERS:1](). This ensures that pull requests affecting any part of the codebase require review from the designated owner.

Sources: [.github/dependabot.yml:1-7](), [.github/CODEOWNERS:1]()

---

# Page: Contributing and Releasing

# Contributing and Releasing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.github/workflows/build-dist.yml](.github/workflows/build-dist.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [RELEASING.md](RELEASING.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This page documents the contribution process for `claude-hud`, including PR requirements, version management, release procedures, and code standards. For local development environment setup, see [Development Setup](#5.1). For testing requirements, see [Testing Strategy](#5.2). For CI/CD automation details, see [CI/CD Pipeline](#5.3). For security policies and community standards, see [Security and Governance](#5.5).

---

## Contribution Workflow

The `claude-hud` repository uses a standard fork-and-pull-request model with automated CI/CD integration.

### Contribution Process Diagram

```mermaid
graph TB
    subgraph "Developer_Local"
        Fork["Fork Repository<br/>github.com/jarrodwatts/claude-hud"]
        Clone["git clone"]
        Branch["git checkout -b feature/my-change"]
        
        subgraph "Development"
            SrcChanges["Modify src/ files only"]
            Tests["npm test"]
            Build["npm run build<br/>(local verification)"]
        end
        
        Commit["git commit -m 'feat: description'"]
        Push["git push origin feature/my-change"]
    end
    
    subgraph "GitHub_Platform"
        PR["Open Pull Request"]
        
        subgraph "CI_Validation_ci.yml"
            CICheckout["actions/checkout@v6"]
            CINode["Node 18.x & 20.x matrix"]
            CICI["npm ci"]
            CITest["npm run test:coverage"]
        end
        
        Review["Code Review"]
        Merge["Merge to main"]
    end
    
    subgraph "Automated_Build_build-dist.yml"
        BuildTrigger["Push to main<br/>(if no [auto] tag)"]
        BuildCI["npm ci"]
        BuildTest["npm test"]
        BuildCompile["npm run build"]
        BuildCommit["git commit -m 'build: compile dist/ [auto]'"]
        BuildPush["git push"]
    end
    
    Fork --> Clone
    Clone --> Branch
    Branch --> SrcChanges
    SrcChanges --> Tests
    Tests --> Build
    Build --> Commit
    Commit --> Push
    Push --> PR
    
    PR --> CICheckout
    CICheckout --> CINode
    CINode --> CICI
    CICI --> CITest
    
    CITest -->|Pass| Review
    CITest -->|Fail| SrcChanges
    
    Review -->|Approved| Merge
    Review -->|Changes Requested| SrcChanges
    
    Merge --> BuildTrigger
    BuildTrigger --> BuildCI
    BuildCI --> BuildTest
    BuildTest --> BuildCompile
    BuildCompile --> BuildCommit
    BuildCommit --> BuildPush
```

**Sources:** [CONTRIBUTING.md:1-76](), [.github/workflows/ci.yml:1-24](), [.github/workflows/build-dist.yml:1-42]()

### Step-by-Step Instructions

| Step | Command | Description |
|------|---------|-------------|
| 1 | Fork and clone | Create your own fork of the repository |
| 2 | `npm ci` | Install exact dependencies from `package-lock.json` [CONTRIBUTING.md:30]() |
| 3 | `npm run build` | Verify local build works [CONTRIBUTING.md:31]() |
| 4 | `npm test` | Run test suite before making changes [CONTRIBUTING.md:32]() |
| 5 | Make changes | Modify files in `src/` directory only [CONTRIBUTING.md:47]() |
| 6 | `npm test` | Verify tests still pass [CONTRIBUTING.md:32]() |
| 7 | `npm run build` | Rebuild to catch compilation errors [CONTRIBUTING.md:31]() |
| 8 | Commit & push | Push to your fork |
| 9 | Open PR | Create pull request to `main` branch |

**Sources:** [CONTRIBUTING.md:20-33]()

---

## Code Standards

### File Modification Rules

**Critical Rule**: Pull requests should only modify files in the `src/` directory. Do not include changes to `dist/` in PRs. CI automatically builds and commits `dist/` after a PR is merged [CONTRIBUTING.md:47-49]().

```mermaid
graph LR
    subgraph "Developer_PR"
        SrcTS["src/**/*.ts<br/>TypeScript source"]
        TestsJS["tests/**/*.js<br/>Test files"]
        Docs["*.md<br/>Documentation"]
    end
    
    subgraph "CI-Only_Modifications"
        DistJS["dist/index.js"]
    end
    
    subgraph "Version_Files_Manual"
        PackageJSON["package.json<br/>version"]
        PluginJSON[".claude-plugin/plugin.json<br/>version"]
        MarketJSON[".claude-plugin/marketplace.json<br/>version"]
    end
    
    SrcTS -->|"✓ Include in PR"| PR["Pull Request"]
    TestsJS -->|"✓ Include in PR"| PR
    Docs -->|"✓ Include in PR"| PR
    
    DistJS -->|"✗ Do not include"| PR
    
    PackageJSON -->|"✓ Only for version bumps"| PR
    PluginJSON -->|"✓ Only for version bumps"| PR
    MarketJSON -->|"✓ Only for version bumps"| PR
    
    PR --> CI["CI Workflow"]
    CI -->|"Builds after merge"| DistJS
```

**Sources:** [CONTRIBUTING.md:47-55](), [.github/workflows/ci.yml:7-8]()

### Code Style Guidelines

| Guideline | Description |
|-----------|-------------|
| **Focus** | Keep changes focused and small [CONTRIBUTING.md:41]() |
| **Tests** | Prefer tests for behavior changes [CONTRIBUTING.md:42]() |
| **Dependencies** | Avoid introducing dependencies unless necessary [CONTRIBUTING.md:43]() |
| **Builds** | PRs should only modify `src/` — do not include `dist/` [CONTRIBUTING.md:47]() |

**Sources:** [CONTRIBUTING.md:41-43](), [CONTRIBUTING.md:47-55]()

---

## Build Process Security Model

The separation of `src/` and `dist/` ensures that compiled output is generated by a trusted environment (GitHub Actions) rather than potentially malicious or inconsistent local builds.

### Security Architecture Diagram

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant PR as Pull Request
    participant CI as ci.yml
    participant Main as main branch
    participant BuildCI as build-dist.yml
    participant Dist as dist/ directory
    
    Note over Dev,PR: PR Phase - Source Only
    Dev->>PR: Modify src/*.ts files
    Dev->>PR: Do NOT include dist/
    PR->>CI: Trigger on pull_request
    CI->>CI: npm ci
    CI->>CI: npm run test:coverage
    CI->>PR: Report status (pass/fail)
    
    Note over PR,Main: Review Phase
    PR->>Main: Merge (on approval)
    
    Note over Main,Dist: Build Phase - Automated
    Main->>BuildCI: Trigger on push to main
    BuildCI->>BuildCI: Check commit message
    
    alt Contains [auto]
        BuildCI->>BuildCI: Skip (prevent loop)
    else No [auto] tag
        BuildCI->>BuildCI: npm ci
        BuildCI->>BuildCI: npm test
        BuildCI->>BuildCI: npm run build
        BuildCI->>Dist: Generate dist/index.js
        BuildCI->>Main: git commit -m "build: compile dist/ [auto]"
        BuildCI->>Main: git push
    end
```

**Sources:** [CONTRIBUTING.md:47-55](), [.github/workflows/build-dist.yml:1-42]()

### Automation Logic

The `build-dist.yml` workflow uses a specific conditional to avoid infinite loops:
`if: "!contains(github.event.head_commit.message, '[auto]')"` [.github/workflows/build-dist.yml:17]().

This ensures that when the bot commits the new `dist/` folder back to the repository, it does not trigger a secondary build cycle [.github/workflows/build-dist.yml:36-42]().

---

## Pull Request Requirements

### Required Elements

| Requirement | Description |
|-------------|-------------|
| **Description** | Describe the problem and the fix [CONTRIBUTING.md:57]() |
| **Tests** | Include tests or explain why they are not needed [CONTRIBUTING.md:58]() |
| **Issue Link** | Link issues when relevant [CONTRIBUTING.md:59]() |
| **Source Only** | Only modify `src/` files — CI handles `dist/` automatically [CONTRIBUTING.md:60]() |

**Sources:** [CONTRIBUTING.md:56-60]()

### CI Validation Matrix

The `ci.yml` workflow tests across multiple Node versions to ensure compatibility [.github/workflows/ci.yml:14-15]():

```yaml
strategy:
  matrix:
    node-version: [18.x, 20.x]
```

Your PR must pass `npm run test:coverage` [.github/workflows/ci.yml:23]().

---

## Version Management

### Semantic Versioning Strategy

`claude-hud` uses semantic versioning (`MAJOR.MINOR.PATCH`) [CONTRIBUTING.md:86]():

| Version Component | When to Increment |
|-------------------|-------------------|
| **PATCH** (0.0.x) | Bug fixes, minor improvements [CONTRIBUTING.md:87]() |
| **MINOR** (0.x.0) | New features, non-breaking changes [CONTRIBUTING.md:88]() |
| **MAJOR** (x.0.0) | Breaking changes [CONTRIBUTING.md:89]() |

### Version Synchronization

When shipping a new version, the version number must be updated in three specific files [CONTRIBUTING.md:64-67]():

1. `package.json` -> `"version": "X.Y.Z"` [package.json:3]()
2. `.claude-plugin/plugin.json` -> `"version": "X.Y.Z"` [.claude-plugin/plugin.json:4]()
3. `.claude-plugin/marketplace.json` -> `"version": "X.Y.Z"` [.claude-plugin/marketplace.json:9]()

This synchronization is necessary because Claude Code compares the `version` field in `plugin.json` against the installed version to determine if an update is available [CONTRIBUTING.md:82]() and [RELEASING.md:12-13]().

---

## Release Process

### Release Workflow

```mermaid
graph TB
    subgraph "Preparation"
        V1["Update package.json"]
        V2["Update .claude-plugin/plugin.json"]
        V3["Update .claude-plugin/marketplace.json"]
        Log["Update CHANGELOG.md"]
    end
    
    subgraph "Git_Actions"
        Tag["git tag vX.Y.Z"]
        Push["git push --tags"]
    end
    
    subgraph "GitHub_Release_Workflow"
        RelCI["release.yml triggers"]
        Notes["Extract notes from CHANGELOG.md"]
        CreateRel["Create GitHub Release"]
    end
    
    V1 --> Log
    V2 --> Log
    V3 --> Log
    Log --> Tag
    Tag --> Push
    Push --> RelCI
    RelCI --> Notes
    Notes --> CreateRel
```

**Sources:** [CONTRIBUTING.md:62-71](), [RELEASING.md:1-28](), [.github/workflows/release.yml:1-40]()

### Release Automation (`release.yml`)

The release workflow triggers on tags matching `v*.*.*` [.github/workflows/release.yml:3-6](). It performs the following technical steps:
1. **Build and Test**: Runs `npm run build`, `npm test`, and `npm run test:coverage` to ensure release quality [.github/workflows/release.yml:21-23]().
2. **Note Extraction**: Uses `awk` to parse `CHANGELOG.md` and extract only the section relevant to the current version [.github/workflows/release.yml:24-36]().
3. **GitHub Release**: Uses `softprops/action-gh-release@v2` to create the official release with the extracted notes [.github/workflows/release.yml:37-40]().

---

## Claude Code Integration

The repository includes a `claude.yml` workflow that allows Claude Code to assist with issues and PRs directly on GitHub [.github/workflows/claude.yml:1-48]().

- **Triggers**: Triggered by comments or issue assignments containing `@claude` [.github/workflows/claude.yml:15-19]().
- **Permissions**: Claude is granted `actions: read` permissions so it can inspect CI results on PRs and provide context-aware debugging help [.github/workflows/claude.yml:26, 41]().

**Sources:** [.github/workflows/claude.yml:1-48]()

---

# Page: Security and Governance

# Security and Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [MAINTAINERS.md](MAINTAINERS.md)
- [SECURITY.md](SECURITY.md)
- [dist/config.d.ts](dist/config.d.ts)
- [dist/config.d.ts.map](dist/config.d.ts.map)
- [dist/config.js](dist/config.js)
- [dist/config.js.map](dist/config.js.map)

</details>



## Purpose and Scope

This document covers the security policies, vulnerability reporting procedures, community standards, and governance model for the `claude-hud` project. It defines how security issues are handled, how community interactions are governed, and the enforcement mechanisms in place to maintain project integrity. It also details hardening practices for configuration files.

For development workflow and contribution requirements, see [Contributing and Releasing](#5.4). For CI/CD security mechanisms, see [CI/CD Pipeline](#5.3).

---

## Security Policy

The `claude-hud` project implements a security policy that defines supported versions and vulnerability reporting procedures.

### Supported Versions

Security fixes are applied only to the latest release series. Older versions do not receive security backports. This policy is documented in [SECURITY.md:3-5]().

| Release Type | Security Support | Rationale |
|--------------|------------------|-----------|
| Latest release (main) | ✓ Full support | Active development branch |
| Tagged releases (v*.*.*) | ✓ Latest tag only | Simplified maintenance burden |
| Older tags | ✗ No support | Users should upgrade to latest |
| Development branches | ✗ No support | Not intended for production use |

**Sources:** [SECURITY.md:3-5]()

### Vulnerability Reporting Process

The project provides two primary channels for reporting vulnerabilities: GitHub's private advisory flow and direct email.

```mermaid
sequenceDiagram
    participant Reporter as "Security Reporter"
    participant GitHub as "GitHub Private Advisory"
    participant Email as "jarrodwttsyt@gmail.com"
    participant Maintainer as "Project Maintainer"
    participant Repo as "GitHub Repository"
    
    Note over Reporter,Maintainer: Private Reporting Phase
    alt GitHub Advisory Flow
        Reporter->>GitHub: "Submit Private Advisory" [SECURITY.md:9-10]
        GitHub->>Maintainer: "Notify of new advisory"
    else Direct Email
        Reporter->>Email: "Send vulnerability report" [.github/ISSUE_TEMPLATE/config.yml:4]
        Email->>Maintainer: "Receive report"
    end
    
    Note over Maintainer: Within 5 business days
    Maintainer->>Reporter: "Acknowledge receipt & provide timeline" [SECURITY.md:13]
    
    Note over Maintainer,Repo: Private Fix Phase
    Maintainer->>Maintainer: "Develop fix & verify"
    
    Note over Repo: Public Disclosure Phase
    Maintainer->>Repo: "Merge fix & Create release tag"
    Maintainer->>Reporter: "Notify resolution"
```

**Sources:** [SECURITY.md:7-13](), [.github/ISSUE_TEMPLATE/config.yml:3-5]()

### Required Information for Security Reports

Security reports must include:

1. **Clear description** of the vulnerability [SECURITY.md:12]().
2. **Reproduction steps** to demonstrate the issue [SECURITY.md:12]().
3. **Relevant logs or screenshots** [SECURITY.md:12]().

The maintainer commits to:
- **Acknowledgment** within 5 business days [SECURITY.md:13]().
- **Timeline provision** for a fix if applicable [SECURITY.md:13]().

**Email Contact:** `jarrodwttsyt@gmail.com` ([.github/ISSUE_TEMPLATE/config.yml:4]())
**Advisory URL:** [https://github.com/jarrodwatts/claude-hud/security/advisories/new](https://github.com/jarrodwatts/claude-hud/security/advisories/new) ([SECURITY.md:10]())

---

## Hardening Practices

The `claude-hud` plugin implements several hardening practices to ensure the integrity and security of its configuration and operation.

### Configuration File Bounds and Sanitization

Configuration files (`config.json` and `claude-hud.json`) are subject to strict validation and sanitization during loading to prevent malicious or malformed input from affecting the plugin's behavior.

The `loadConfig` function [dist/config.js:210-211]() and `mergeConfig` function [dist/config.js:260-261]() enforce these bounds.

#### Size and Nesting Limits

Configuration files are limited in size and nesting depth to prevent denial-of-service attacks or excessive memory consumption.
- **Maximum file size**: `MAX_CONFIG_FILE_BYTES` (64 KB) [dist/config.js:9]()
- **Maximum nesting depth**: `MAX_CONFIG_NESTING_DEPTH` (8 levels) [dist/config.js:10]()

The `checkConfigBounds` function [dist/config.js:213-230]() recursively checks the nesting depth of objects and arrays within the configuration. If these bounds are exceeded, the configuration is rejected, and a default configuration is used instead.

```mermaid
graph TD
    A[User provides config.json or claude-hud.json] --> B{loadConfig / mergeConfig};
    B --> C{Read file content};
    C --> D{Check file size < MAX_CONFIG_FILE_BYTES};
    D -- No --> E[Log error: "Config file too large"]
    D -- Yes --> F{Parse JSON};
    F --> G{checkConfigBounds(parsedConfig)};
    G -- Exceeds MAX_CONFIG_NESTING_DEPTH --> E
    G -- Contains UNSAFE_CONFIG_KEYS --> E
    G -- Valid --> H{Sanitize values};
    H --> I[Apply valid configuration];
    E --> J[Use DEFAULT_CONFIG];
```

**Sources:** [dist/config.js:9-10](), [dist/config.js:210-230](), [dist/config.js:260-261]()

#### Unsafe Key Filtering

The plugin explicitly filters out potentially unsafe JavaScript object keys like `__proto__`, `prototype`, and `constructor` to prevent prototype pollution attacks. These keys are defined in `UNSAFE_CONFIG_KEYS` [dist/config.js:11](). The `filterUnsafeKeys` function [dist/config.js:232-249]() removes any properties matching these names from the loaded configuration object.

```mermaid
graph TD
    A[Parsed Config Object] --> B{filterUnsafeKeys(obj)};
    B --> C{Iterate over object keys};
    C --> D{Is key in UNSAFE_CONFIG_KEYS?};
    D -- Yes --> E[Delete key from object];
    D -- No --> F{Recurse if value is object/array};
    E --> C;
    F --> C;
    C -- All keys checked --> G[Sanitized Config Object];
```

**Sources:** [dist/config.js:11](), [dist/config.js:232-249]()

#### Value Validation and Type Coercion

Configuration values are validated against expected types and ranges. For example, `pathLevels` [dist/config.js:170-172]() and `lineLayout` [dist/config.js:174-176]() have specific allowed string or number values. Numeric thresholds (e.g., `contextWarningThreshold`) are coerced to numbers and clamped to reasonable bounds. String values are sanitized using `sanitizeDisplayText` [dist/config.js:7]() to prevent terminal escape sequence injection.

The `sanitizeDisplayText` function [dist/config.js:251-258]() removes non-printable characters and limits string length to prevent terminal rendering issues or potential exploits.

```mermaid
graph TD
    A[Config Value] --> B{Validation Function (e.g., validatePathLevels)};
    B -- Invalid Type/Value --> C[Log warning, use default];
    B -- Valid Type/Value --> D{Is value a string?};
    D -- Yes --> E{sanitizeDisplayText(value)};
    E --> F[Cleaned String Value];
    D -- No --> G[Use value as-is];
    F --> H[Applied Config Value];
    G --> H;
```

**Sources:** [dist/config.js:7](), [dist/config.js:170-209](), [dist/config.js:251-258]()

### Symlink Protection

The plugin avoids following symlinks when reading configuration files to prevent path traversal vulnerabilities or reading unintended files. The `fs.readFileSync` calls are typically used with explicit paths derived from `os.homedir()` and `getHudPluginDir()` or `getClaudeConfigDir()` [dist/config.js:153-169](), which are designed to resolve to canonical paths.

**Sources:** [dist/config.js:153-169]()

---

## Code of Conduct

The project adopts the Contributor Covenant v2.1, establishing community standards for all participants.

### Governance Structure

```mermaid
graph TD
    subgraph "Standards [CODE_OF_CONDUCT.md]"
        Pledge["Pledge: Harassment-free experience"]
        Positive["Positive: Respectful, inclusive language"]
        Negative["Negative: Harassment, trolling, privacy leaks"]
    end
    
    subgraph "Enforcement [CODE_OF_CONDUCT.md]"
        Leaders["Community Leaders (Maintainers)"]
        Report["Report to: jarrodwttsyt@gmail.com"]
        Action["Enforcement Actions"]
    end
    
    Pledge --> Positive
    Positive --> Negative
    
    Leaders --> Action
    Report --> Leaders
    
    subgraph "Project Entities"
        PR["Pull Requests"]
        Issues["GitHub Issues"]
    end
    
    Action -.-> PR
    Action -.-> Issues
```

**Sources:** [CODE_OF_CONDUCT.md:1-31]()

### Positive Behavior Standards

The following behaviors contribute to a positive community environment ([CODE_OF_CONDUCT.md:9-14]()):

- Being respectful and considerate.
- Using welcoming and inclusive language.
- Accepting constructive feedback.
- Focusing on what is best for the community.

### Unacceptable Behaviors

The following behaviors are prohibited ([CODE_OF_CONDUCT.md:16-20]()):

- Harassment or discrimination.
- Trolling, insulting, or derogatory comments.
- Publishing others' private information without permission.

### Enforcement and Reporting

Community leaders are responsible for clarifying standards of acceptable behavior and may take appropriate action in response to unacceptable behavior [CODE_OF_CONDUCT.md:23-24](). Instances of abusive or harassing behavior should be reported to the maintainer at `jarrodwttsyt@gmail.com` [CODE_OF_CONDUCT.md:26]().

**Sources:** [CODE_OF_CONDUCT.md:22-26]()

---

## Maintainers and Issue Templates

### Maintainers

The project is currently maintained by Jarrod Watts, as listed in [MAINTAINERS.md:3](). The `CODEOWNERS` file also designates `@jarrodwatts` as the owner for all files in the repository [CODEOWNERS:1]().

```mermaid
graph TD
    A[Project: claude-hud] --> B[Maintainer: Jarrod Watts];
    B --> C[GitHub Profile: jarrodwatts];
    B --> D[CODEOWNERS: @jarrodwatts];
    B --> E[Email for Reports: jarrodwttsyt@gmail.com];
```

**Sources:** [MAINTAINERS.md:1-5](), [CODEOWNERS:1]()

### Issue Templates

The project uses GitHub Issue Templates to streamline bug reports, feature requests, and security vulnerability reporting.

- **Bug Report**: `bug_report.md` [bug_report.md:1-22]()
  - Fields include Summary, Steps to Reproduce, Expected Behavior, Actual Behavior, Environment details (OS, Node/Bun, Claude Code version), and Logs/Screenshots.
- **Feature Request**: `feature_request.md` [feature_request.md:1-16]()
  - Fields include Summary, Problem to Solve, Proposed Solution, Alternatives Considered, and Additional Context.
- **Security Report**: Configured via `config.yml` to direct users to email `jarrodwttsyt@gmail.com` for security reports [.github/ISSUE_TEMPLATE/config.yml:3-5](). This ensures private handling of sensitive information.
- **Pull Request Template**: `pull_request_template.md` [pull_request_template.md:1-11]()
  - Includes sections for Summary, Testing (with `npm test` and `npm run test:coverage` checkboxes), and a Checklist (tests updated, docs updated).

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.md:1-21](), [.github/ISSUE_TEMPLATE/feature_request.md:1-15](), [.github/ISSUE_TEMPLATE/config.yml:1-5](), [.github/pull_request_template.md:1-11]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [commands/configure.md](commands/configure.md)
- [dist/config.d.ts](dist/config.d.ts)
- [dist/config.d.ts.map](dist/config.d.ts.map)
- [dist/config.js](dist/config.js)
- [dist/config.js.map](dist/config.js.map)
- [src/config.ts](src/config.ts)
- [tests/config.test.js](tests/config.test.js)
- [tests/render.test.js](tests/render.test.js)

</details>



The Claude HUD plugin provides extensive configuration options to customize its display and behavior. This page offers a high-level overview of how the HUD's configuration system works, including its schema, default values, the loading and merging of configuration files, and the interactive `/claude-hud:configure` command. Detailed information on each of these aspects is provided in dedicated child pages.

## Configuration Schema and Options

The HUD's appearance and functionality are controlled by a `HudConfig` object, which defines various settings such as layout, element ordering, display flags, thresholds, and color schemes. This schema is rigorously defined in TypeScript, ensuring type safety and clarity. Key configurable aspects include:

*   **Layout**: `lineLayout` (`compact` or `expanded`), `elementOrder` for arranging display elements, and `projectLineOrder` for segments within the first line.
*   **Display Flags**: Numerous `display.show*` flags to toggle visibility of specific information like model name, project path, context bar, usage, tools, agents, and todos.
*   **Thresholds**: Customizable `contextWarningThreshold`, `contextCriticalThreshold`, `usageThreshold`, etc., which influence color changes based on resource usage.
*   **Version Control**: Settings for `gitStatus` and `jjStatus` to control how Git and Jujutsu repository information is displayed, including dirty state, ahead/behind counts, and file statistics.
*   **Colors and Formatting**: `colors` object for overriding default ANSI colors, and various formatting options like `modelFormat`, `effortFormat`, and `timeFormat`.

For a comprehensive reference of all available configuration options and their types, see [Config Schema and Options](#6.1).

Sources: [src/config.ts:168-214](), [dist/config.d.ts:77-166]()

## Loading, Validation, and Migration

The HUD configuration is loaded from `config.json` located within the plugin's directory (`~/.claude/plugins/claude-hud/config.json`). Additionally, a per-directory override file, `claude-hud.json`, can be placed directly in the active Claude Code configuration directory (e.g., `~/.claude/claude-hud.json`) to layer settings on top of the main configuration.

The loading process involves:
1.  **Secure File Reading**: Ensuring configuration files are read safely, with limits on file size (`MAX_CONFIG_FILE_BYTES`) and nesting depth (`MAX_CONFIG_NESTING_DEPTH`) to prevent malicious or malformed configurations from causing issues.
2.  **Unsafe Key Filtering**: Preventing prototype pollution by filtering out potentially dangerous keys like `__proto__`, `prototype`, and `constructor` during configuration merging.
3.  **Validation**: Each loaded configuration value is validated against its expected type and range to ensure consistency and prevent errors.
4.  **Merging**: The `mergeConfig` function combines the default configuration (`DEFAULT_CONFIG`) with the user's `config.json` and then applies any `claude-hud.json` overrides. This layering ensures that manual overrides take precedence while preserving defaults for unspecified settings.
5.  **Migration**: The system is designed to handle legacy schema versions, migrating older configurations to the current format to maintain backward compatibility.

For an in-depth look at the internal mechanisms of configuration loading, validation, and migration, refer to [Loading, Validation and Migration](#6.2).

### Configuration Loading and Merging Process

```mermaid
graph TD
    A["Start: HUD Plugin Initialization"] --> B["Get Claude Config Directory (CLAUDE_CONFIG_DIR or ~/.claude)"]
    B --> C["Determine Base Config Path (plugins/claude-hud/config.json)"]
    B --> D["Determine Override Config Path (claude-hud.json)"]
    C --> E["Load Base Config File"]
    D --> F["Load Override Config File (if exists)"]
    E --> G["Validate & Sanitize Base Config"]
    F --> H["Validate & Sanitize Override Config"]
    G --> I["Merge Base Config with DEFAULT_CONFIG"]
    H --> J["Merge Result with Override Config"]
    I --> J
    J --> K["Final HudConfig Object"]
    K --> L["HUD Renders with Final Config"]

    subgraph "Configuration Files"
        C -- "Path: ~/.claude/plugins/claude-hud/config.json" --> E
        D -- "Path: ~/.claude/claude-hud.json" --> F
    end

    subgraph "Validation & Security"
        E -- "MAX_CONFIG_FILE_BYTES, MAX_CONFIG_NESTING_DEPTH" --> G
        F -- "MAX_CONFIG_FILE_BYTES, MAX_CONFIG_NESTING_DEPTH" --> H
        G -- "UNSAFE_CONFIG_KEYS filtering" --> I
        H -- "UNSAFE_CONFIG_KEYS filtering" --> J
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [src/config.ts:1-11](), [src/config.ts:153-169](), [dist/config.js:1-11](), [dist/config.js:153-169](), [tests/config.test.js:4-17]()

## The `/claude-hud:configure` Command

The `/claude-hud:configure` command provides an interactive wizard within Claude Code to guide users through common configuration changes. This command simplifies customization by offering:

*   **Presets**: Users can choose from "Full", "Essential", or "Minimal" presets to quickly set up their HUD.
*   **Language Selection**: Easy switching between English, Simplified Chinese (`zh-Hans`), and Traditional Chinese (`zh-Hant`).
*   **Toggle Elements**: Interactive prompts to enable or disable various HUD elements like tools activity, agent status, todo progress, and Git status.
*   **Custom Line**: An option to add a custom phrase to the HUD.
*   **Preview**: The wizard allows users to preview changes before saving them.

A key feature of the `/claude-hud:configure` command is its ability to **preserve advanced manual settings**. When a user runs the command, it reads the existing configuration, allows changes to guided options, and then writes back the updated configuration while leaving advanced settings (such as `colors.*`, `pathLevels`, `maxWidth`, `elementOrder`, `projectLineOrder`, and various thresholds) untouched if they were manually set. This ensures that users can leverage the interactive wizard without losing their fine-tuned customizations.

For a detailed explanation of the interactive configuration flows and how it handles manual overrides, see [The /configure Command](#6.3).

Sources: [README.md:131-143](), [README.md:155-175](), [README.zh.md:130-142](), [README.zh.md:154-174](), [commands/configure.md:6-18]()

### Interactive Configuration Flow

```mermaid
graph TD
    A["User runs /claude-hud:configure"] --> B{"Config Exists?"}
    B -- "No (New User)" --> C["Flow A: New User"]
    B -- "Yes (Existing Config)" --> D["Flow B: Update Config"]

    subgraph "Flow A: New User"
        C --> C1["Q1: Choose Layout (Expanded/Compact)"]
        C1 --> C2["Q2: Choose Preset (Full/Essential/Minimal)"]
        C2 --> C3["Q3: Choose Language (English/简体中文/繁體中文)"]
        C3 --> C4["Q4: Disable Elements (based on preset)"]
        C4 --> C5["Q5: Enable Elements (based on preset)"]
        C5 --> C6["Q6: Add Custom Line (Optional)"]
        C6 --> E["Generate New Config"]
    end

    subgraph "Flow B: Update Config"
        D --> D1["Q1: Disable Elements (currently enabled)"]
        D1 --> D2["Q2: Enable Elements (currently disabled)"]
        D2 --> D3["Q3: Choose Git Style"]
        D3 --> D4["Q4: Choose Layout/Reset"]
        D4 --> D5["Q5: Choose Language"]
        D5 --> D6["Q6: Add Custom Line (Optional)"]
        D6 --> F["Merge Changes with Existing Config"]
    end

    E --> G["Preserve Advanced Manual Settings"]
    F --> G
    G --> H["Write Updated config.json"]
    H --> I["HUD Reloads with New Config"]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [commands/configure.md:42-136](), [commands/configure.md:140-157]()

---

# Page: Config Schema and Options

# Config Schema and Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [commands/configure.md](commands/configure.md)
- [dist/config.d.ts](dist/config.d.ts)
- [dist/config.d.ts.map](dist/config.d.ts.map)
- [dist/config.js](dist/config.js)
- [dist/config.js.map](dist/config.js.map)
- [src/config.ts](src/config.ts)
- [tests/config.test.js](tests/config.test.js)
- [tests/render.test.js](tests/render.test.js)

</details>



This page provides a detailed reference for the `HudConfig` schema, which defines all configurable options for the Claude HUD plugin. It covers the structure of the configuration, available options for layout, element ordering, display flags, thresholds, version control status, and color/formatting settings. Understanding this schema is crucial for advanced customization of the HUD's appearance and behavior.

The HUD configuration is managed through `config.json` files. There's a primary configuration file located at `~/.claude/plugins/claude-hud/config.json` [src/config.ts:154-156](), and an optional per-directory override file at `$CLAUDE_CONFIG_DIR/claude-hud.json` [src/config.ts:166-169](). The override file allows for project-specific customizations without altering the global settings.

## HudConfig Structure

The `HudConfig` interface [src/config.ts:168-214]() defines the top-level structure of the configuration. It includes properties for `language`, `lineLayout`, `pathLevels`, `elementOrder`, `projectLineOrder`, `gitStatus`, `jjStatus`, `display` options, and `colors`.

```typescript
export interface HudConfig {
  language: Language;
  lineLayout: LineLayoutType;
  showSeparators: boolean;
  pathLevels: PathLevels;
  maxWidth: number | null;
  forceMaxWidth: boolean;
  elementOrder: HudElement[];
  projectLineOrder: FirstLineSegment[];
  gitStatus: { /* ... */ };
  jjStatus: { /* ... */ };
  display: { /* ... */ };
  colors: HudColorOverrides;
}
```
Sources: [src/config.ts:168-214](), [dist/config.d.ts:77-168]()

### Default Configuration

The `DEFAULT_CONFIG` object [src/config.ts:47-152]() provides the baseline values for all configuration options. When a user's `config.json` does not specify a particular setting, the default value is used.

```typescript
export const DEFAULT_CONFIG = {
    language: 'en',
    lineLayout: 'expanded',
    showSeparators: false,
    pathLevels: 1,
    maxWidth: null,
    forceMaxWidth: false,
    elementOrder: [...DEFAULT_ELEMENT_ORDER],
    projectLineOrder: [...DEFAULT_PROJECT_LINE_ORDER],
    gitStatus: {
        enabled: true,
        showDirty: true,
        showAheadBehind: false,
        showFileStats: false,
        branchOverflow: 'truncate',
        pushWarningThreshold: 0,
        pushCriticalThreshold: 0,
    },
    jjStatus: {
        enabled: false,
        showDirty: true,
        showConflicts: true,
    },
    display: {
        showModel: true,
        showProject: true,
        showAddedDirs: true,
        addedDirsLayout: 'inline',
        showContextBar: true,
        contextValue: 'percent',
        showConfigCounts: false,
        showCost: false,
        showRoutedCost: false,
        showDailyCost: false,
        showDuration: false,
        showSpeed: false,
        showTokenBreakdown: true,
        showUsage: true,
        usageValue: 'percent',
        usageBarEnabled: true,
        showResetLabel: true,
        usageCompact: false,
        showModelScopedUsage: true,
        showTools: false,
        showSkills: false,
        showMcp: false,
        toolNameMaxLength: 0,
        toolsMaxVisible: 4,
        showAgents: false,
        showTodos: false,
        showSessionName: false,
        showAuth: false,
        showAuthUser: false,
        authUserLength: 8,
        showClaudeCodeVersion: false,
        showEffortLevel: false,
        effortFormat: 'full',
        showMemoryUsage: false,
        showPromptCache: false,
        promptCacheTtlSeconds: 300,
        showSessionTokens: false,
        showOutputStyle: false,
        showSessionStartDate: false,
        showLastResponseAt: false,
        showCompactions: false,
        mergeGroups: DEFAULT_MERGE_GROUPS.map(group => [...group]),
        rightAlign: [],
        autocompactBuffer: 'enabled',
        contextWarningThreshold: 70,
        contextCriticalThreshold: 85,
        usageThreshold: 0,
        sevenDayThreshold: 80,
        environmentThreshold: 0,
        externalUsagePath: '',
        externalUsageWritePath: '',
        externalUsageFreshnessMs: 300000,
        modelFormat: 'full',
        modelOverride: '',
        modelSource: 'stdin',
        showProvider: false,
        providerName: '',
        customLine: '',
        customLinePosition: 'last',
        timeFormat: 'relative',
        hourCycle: 'auto',
        showClockSeconds: false,
        showAdvisor: false,
        advisorOverride: '',
        autoCompactWindow: null,
    },
    colors: {
        context: 'green',
        usage: 'brightBlue',
        warning: 'yellow',
        usageWarning: 'brightMagenta',
        critical: 'red',
        model: 'cyan',
        project: 'yellow',
        git: 'magenta',
        gitBranch: 'cyan',
        label: 'dim',
        custom: 208,
        barFilled: '█',
        barEmpty: '░',
    },
};
```
Sources: [src/config.ts:47-152](), [dist/config.js:47-152]()

## Core Configuration Options

### `language`
Type: `Language` (`'en' | 'zh' | 'zh-Hans' | 'zh-Hant' | 'zh-TW'`)
Default: `'en'`
Description: Sets the language for HUD labels. `zh` or `zh-Hans` for Simplified Chinese, `zh-Hant` or `zh-TW` for Traditional Chinese.
Sources: [src/config.ts:169](), [dist/config.d.ts:78](), [README.md:177-179]()

### `lineLayout`
Type: `LineLayoutType` (`'compact' | 'expanded'`)
Default: `'expanded'`
Description: Determines the overall layout of the HUD. `'expanded'` uses multiple lines for different information, while `'compact'` attempts to fit everything on a single line.
Sources: [src/config.ts:15](), [src/config.ts:170](), [dist/config.d.ts:2](), [dist/config.d.ts:79](), [README.zh.md:165]()

### `showSeparators`
Type: `boolean`
Default: `false`
Description: When `lineLayout` is `'compact'`, this option adds separators between different HUD elements.
Sources: [src/config.ts:171](), [dist/config.d.ts:80]()

### `pathLevels`
Type: `PathLevels` (`1 | 2 | 3 | 'full'`)
Default: `1`
Description: Controls how many directory segments of the current working directory are shown in the project badge. `'full'` displays the entire absolute path.
Sources: [src/config.ts:54-57](), [src/config.ts:172](), [dist/config.d.ts:30-36](), [dist/config.d.ts:81](), [README.zh.md:166]()

### `maxWidth`
Type: `number | null`
Default: `null`
Description: An optional fallback width used only if terminal width detection fails.
Sources: [src/config.ts:173](), [dist/config.d.ts:82](), [README.zh.md:167]()

### `forceMaxWidth`
Type: `boolean`
Default: `false`
Description: If `maxWidth` is set, this forces the HUD to use `maxWidth` even if terminal width detection returns a smaller value.
Sources: [src/config.ts:174](), [dist/config.d.ts:83]()

## Element Ordering

### `elementOrder`
Type: `HudElement[]`
Default: `['project', 'addedDirs', 'context', 'usage', 'promptCache', 'memory', 'environment', 'tools', 'skills', 'mcp', 'agents', 'todos', 'sessionTime']`
Description: Defines the order of elements in expanded mode. Elements not listed are hidden.
Sources: [src/config.ts:55-68](), [src/config.ts:128-142](), [src/config.ts:175](), [dist/config.d.ts:37](), [dist/config.d.ts:84](), [README.zh.md:169]()

### `projectLineOrder`
Type: `FirstLineSegment[]`
Default: `[]`
Description: Optional ordering for segments within the first HUD line (identity/project line), applicable to both layouts. Visibility is still controlled by `display.show*` flags.
Sources: [src/config.ts:70-96](), [src/config.ts:148-163](), [src/config.ts:176](), [dist/config.d.ts:38-54](), [dist/config.d.ts:85](), [README.zh.md:170]()

#### Diagram: HudElement and FirstLineSegment Types

```mermaid
graph TD
    A[HudConfig] --> B[elementOrder: HudElement[]]
    A --> C[projectLineOrder: FirstLineSegment[]]

    subgraph "HudElement Types"
        HE1("project")
        HE2("addedDirs")
        HE3("context")
        HE4("usage")
        HE5("promptCache")
        HE6("memory")
        HE7("environment")
        HE8("tools")
        HE9("skills")
        HE10("mcp")
        HE11("agents")
        HE12("todos")
        HE13("sessionTime")
    end

    subgraph "FirstLineSegment Types"
        FLS1("model")
        FLS2("project")
        FLS3("advisor")
        FLS4("sessionName")
        FLS5("version")
        FLS6("extra")
        FLS7("duration")
        FLS8("cost")
        FLS9("speed")
        FLS10("auth")
    end

    B --> HE1
    B --> HE2
    B --> HE3
    B --> HE4
    B --> HE5
    B --> HE6
    B --> HE7
    B --> HE8
    B --> HE9
    B --> HE10
    B --> HE11
    B --> HE12
    B --> HE13

    C --> FLS1
    C --> FLS2
    C --> FLS3
    C --> FLS4
    C --> FLS5
    C --> FLS6
    C --> FLS7
    C --> FLS8
    C --> FLS9
    C --> FLS10
```
Sources: [src/config.ts:55-68](), [src/config.ts:70-96]()

## Version Control Status

### `gitStatus`
Object containing Git-specific display options.
Sources: [src/config.ts:177-185](), [dist/config.d.ts:86-93]()

| Option | Type | Default | Description |
|---|---|---|---|
| `enabled` | `boolean` | `true` | Show Git branch in HUD. |
| `showDirty` | `boolean` | `true` | Show `*` for uncommitted changes. |
| `showAheadBehind` | `boolean` | `false` | Show `↑N ↓N` for commits ahead/behind remote. |
| `showFileStats` | `boolean` | `false` | Show file change counts (`!M +A ✘D ?U`). |
| `branchOverflow` | `GitBranchOverflowMode` (`'truncate' | 'wrap'`) | `'truncate'` | Controls how long branch names are handled. |
| `pushWarningThreshold` | `number` | `0` | Ahead count warning color threshold (`0` disables). |
| `pushCriticalThreshold` | `number` | `0` | Ahead count critical color threshold (`0` disables). |
Sources: [src/config.ts:177-185](), [dist/config.d.ts:86-93](), [README.zh.md:173-178]()

### `jjStatus`
Object containing Jujutsu-specific display options.
Sources: [src/config.ts:186-190](), [dist/config.d.ts:94-98]()

| Option | Type | Default | Description |
|---|---|---|---|
| `enabled` | `boolean` | `false` | Explicitly enable Jujutsu (jj) status. If enabled and a `.jj` directory is found, the repo will show jj status instead of git. |
| `showDirty` | `boolean` | `true` | Show `*` if the jj working copy commit differs from its parent. |
| `showConflicts` | `boolean` | `true` | Show `!conflict` if the jj working copy commit has unresolved conflicts. |
Sources: [src/config.ts:186-190](), [dist/config.d.ts:94-98](), [README.zh.md:180-182]()

## Display Options (`display` object)

The `display` object [src/config.ts:191-214]() contains a wide range of boolean flags and specific settings to control the visibility and formatting of various HUD elements.

### General Display Flags

| Option | Type | Default | Description |
|---|---|---|---|
| `showModel` | `boolean` | `true` | Show the model name `[Opus]`. |
| `showProject` | `boolean` | `true` | Show the project path. |
| `showAddedDirs` | `boolean` | `true` | Show additional workspace directories from `/add-dir`. |
| `addedDirsLayout` | `AddedDirsLayout` (`'inline' | 'line'`) | `'inline'` | Layout for added directories: `inline` next to project, `line` on a separate line. |
| `showContextBar` | `boolean` | `true` | Show the visual context progress bar `████░░░░░░`. |
| `contextValue` | `ContextValueMode` (`'percent' | 'tokens' | 'remaining' | 'both'`) | `'percent'` | How context usage is displayed. |
| `showConfigCounts` | `boolean` | `false` | Show counts of `CLAUDE.md`, rules, etc. |
| `showCost` | `boolean` | `false` | Show session cost estimate. |
| `showRoutedCost` | `boolean` | `false` | Show cost for routed providers (e.g., Bedrock/Vertex), requires `showCost`. |
| `showDailyCost` | `boolean` | `false` | Accumulate and show today's cumulative spend across sessions. |
| `showDuration` | `boolean` | `false` | Show session duration. |
| `showSpeed` | `boolean` | `false` | Show output speed (tokens/second). |
| `showTokenBreakdown` | `boolean` | `true` | Show token breakdown (input, cache) when context is high. |
| `showUsage` | `boolean` | `true` | Show usage rate limits. |
| `usageValue` | `UsageValueMode` (`'percent' | 'remaining'`) | `'percent'` | How usage is displayed. |
| `usageBarEnabled` | `boolean` | `true` | Show visual usage bar. |
| `showResetLabel` | `boolean` | `true` | Show or hide the `resets in` prefix for usage. |
| `usageCompact` | `boolean` | `false` | Use a shorter format for usage (e.g., `5h: 25% (1h 30m)`). |
| `showModelScopedUsage` | `boolean` | `true` | Show per-model weekly usage windows. |
| `showTools` | `boolean` | `false` | Show active tools. |
| `showSkills` | `boolean` | `false` | Show active skills. |
| `showMcp` | `boolean` | `false` | Show MCP server status. |
| `toolNameMaxLength` | `number` | `0` | Maximum length for tool names. `0` means no limit. |
| `toolsMaxVisible` | `number` | `4` | Maximum number of tools to display. |
| `showAgents` | `boolean` | `false` | Show active agents. |
| `showTodos` | `boolean` | `false` | Show todo item progress. |
| `showSessionName` | `boolean` | `false` | Show session title from `/rename`. |
| `showAuth` | `boolean` | `false` | Show authentication method/account. |
| `showAuthUser` | `boolean` | `false` | Show authenticated user. |
| `authUserLength` | `number` | `8` | Maximum length for authenticated user display. |
| `showClaudeCodeVersion` | `boolean` | `false` | Show the running Claude Code version. |
| `showEffortLevel` | `boolean` | `false` | Show reasoning effort level (e.g., `◑ high`). |
| `effortFormat` | `EffortFormatMode` (`'full' | 'symbol' | 'text'`) | `'full'` | Format for displaying effort level. |
| `showMemoryUsage` | `boolean` | `false` | Show process memory footprint. |
| `showPromptCache` | `boolean` | `false` | Show prompt cache TTL countdown. |
| `promptCacheTtlSeconds` | `number` | `300` | Default TTL for prompt cache in seconds. |
| `showSessionTokens` | `boolean` | `false` | Show total session tokens. |
| `showOutputStyle` | `boolean` | `false` | Show current output style name. |
| `showSessionStartDate` | `boolean` | `false` | Show the session start date. |
| `showLastResponseAt` | `boolean` | `false` | Show the timestamp of the last assistant response. |
| `showCompactions` | `boolean` | `false` | Show compaction count after `/compact` or auto-compaction. |
| `autocompactBuffer` | `AutocompactBufferMode` (`'enabled' | 'disabled'`) | `'enabled'` | Controls whether the autocompact buffer is enabled. |
| `modelFormat` | `ModelFormatMode` (`'full' | 'compact' | 'short'`) | `'full'` | Controls how the model name is displayed. |
| `modelOverride` | `string` | `''` | Custom model name to display. |
| `modelSource` | `'auto' | 'stdin' | 'transcript'` | `'stdin'` | Controls the source for the model name. |
| `showProvider` | `boolean` | `false` | Show provider label before the model name. |
| `providerName` | `string` | `''` | Explicit provider label to use with `showProvider`. |
| `customLine` | `string` | `''` | A custom phrase to display in the HUD. |
| `customLinePosition` | `CustomLinePosition` (`'first' | 'last'`) | `'last'` | Position of the custom line. |
| `timeFormat` | `TimeFormatMode` (`'relative' | 'absolute' | 'both' | 'elapsed' | 'elapsedAndAbsolute'`) | `'relative'` | Format for displaying time. |
| `hourCycle` | `HourCycleMode` (`'auto' | 'h11' | 'h12' | 'h23' | 'h24'`) | `'auto'` | Hour cycle for wall-clock time display. |
| `showClockSeconds` | `boolean` | `false` | Show seconds in clock display. |
| `showAdvisor` | `boolean` | `false` | Show advisor model name. |
| `advisorOverride` | `string` | `''` | Custom advisor name to display. |
| `autoCompactWindow` | `number | null` | `null` | Custom window size for autocompaction. |
Sources: [src/config.ts:191-214](), [dist/config.d.ts:100-165]()

### Merge Groups and Alignment

#### `mergeGroups`
Type: `HudElement[][]`
Default: `[['context', 'usage']]`
Description: Groups of elements that should share a single line when adjacent in expanded mode. Set to `[]` to disable merging.
Sources: [src/config.ts:144-146](), [src/config.ts:212](), [dist/config.d.ts:75](), [dist/config.d.ts:142](), [README.zh.md:171]()

#### `rightAlign`
Type: `HudElement[]`
Default: `[]`
Description: Specifies elements within a merged group to be right-aligned. The first listed element in the merged group acts as the anchor for right-alignment.
Sources: [src/config.ts:213](), [dist/config.d.ts:143](), [README.zh.md:172]()

### Thresholds

| Option | Type | Default | Description |
|---|---|---|---|
| `contextWarningThreshold` | `number` | `70` | Context usage percentage at which a warning color is applied. |
| `contextCriticalThreshold` | `number` | `85` | Context usage percentage at which a critical color is applied. |
| `usageThreshold` | `number` | `0` | Usage percentage at which a warning color is applied (`0` disables). |
| `sevenDayThreshold` | `number` | `80` | 7-day usage percentage at which a warning color is applied. |
| `environmentThreshold` | `number` | `0` | Environment count threshold for warning color. |
Sources: [src/config.ts:215-219](), [dist/config.d.ts:145-149]()

### External Usage

| Option | Type | Default | Description |
|---|---|---|---|
| `externalUsagePath` | `string` | `''` | Path to an external usage snapshot file. |
| `externalUsageWritePath` | `string` | `''` | Path to write external usage data. |
| `externalUsageFreshnessMs` | `number` | `300000` | How old external usage data can be before being considered stale (in milliseconds). |
Sources: [src/config.ts:220-222](), [dist/config.d.ts:150-152]()

## Colors and Formatting (`colors` object)

The `colors` object [src/config.ts:112-126]() allows customization of the colors used for various HUD elements. Colors can be specified by name (e.g., `'green'`), 256-color index (0-255), or hex string (`#rrggbb`).

```typescript
export interface HudColorOverrides {
  context: HudColorValue;
  usage: HudColorValue;
  warning: HudColorValue;
  usageWarning: HudColorValue;
  critical: HudColorValue;
  model: HudColorValue;
  project: HudColorValue;
  git: HudColorValue;
  gitBranch: HudColorValue;
  label: HudColorValue;
  custom: HudColorValue;
  barFilled: string; // Character for filled part of progress bar
  barEmpty: string;  // Character for empty part of progress bar
}
```
Sources: [src/config.ts:99-110](), [src/config.ts:112-126](), [dist/config.d.ts:56-58](), [dist/config.d.ts:59-72]()

| Option | Type | Default | Description |
|---|---|---|---|
| `context` | `HudColorValue` | `'green'` | Color for context bar and values. |
| `usage` | `HudColorValue` | `'brightBlue'` | Color for usage bar and values. |
| `warning` | `HudColorValue` | `'yellow'` | General warning color. |
| `usageWarning` | `HudColorValue` | `'brightMagenta'` | Warning color specifically for usage. |
| `critical` | `HudColorValue` | `'red'` | Critical alert color. |
| `model` | `HudColorValue` | `'cyan'` | Color for model name. |
| `project` | `HudColorValue` | `'yellow'` | Color for project path. |
| `git` | `HudColorValue` | `'magenta'` | Color for general Git status. |
| `gitBranch` | `HudColorValue` | `'cyan'` | Color for Git branch name. |
| `label` | `HudColorValue` | `'dim'` | Color for labels and secondary text. |
| `custom` | `HudColorValue` | `208` | Color for custom line. |
| `barFilled` | `string` | `'█'` | Character used for the filled part of progress bars. |
| `barEmpty` | `string` | `'░'` | Character used for the empty part of progress bars. |
Sources: [src/config.ts:112-126](), [dist/config.d.ts:59-72]()

#### Diagram: Color Configuration Flow

```mermaid
graph TD
    A[User Input] --> B{config.json / claude-hud.json}
    B --> C[loadConfig()]
    C --> D[mergeConfig()]
    D --> E[DEFAULT_CONFIG]
    D --> F[HudConfig.colors]
    F --> G[HudColorOverrides]
    G --> H[HudColorValue]
    H --> I[Named Colors: "green", "red", etc.]
    H --> J[256-color Index: 0-255]
    H --> K[Hex String: "#RRGGBB"]
    F --> L[barFilled: "█"]
    F --> M[barEmpty: "░"]
    L --> N[Rendered Progress Bar]
    M --> N
    F --> O[getContextColor()]
    F --> P[getQuotaColor()]
    O --> Q[Rendered Context Bar]
    P --> R[Rendered Usage Bar]
```
Sources: [src/config.ts:112-126](), [src/config.ts:153-169](), [dist/config.js:153-169](), [tests/render.test.js:88]()

## Configuration Loading and Merging

The `loadConfig()` function [src/config.ts:400-402]() is responsible for reading the configuration files. It first loads the main `config.json` and then layers the `claude-hud.json` override on top. The `mergeConfig()` function [src/config.ts:404-406]() handles the merging process, ensuring that user-defined settings take precedence while falling back to `DEFAULT_CONFIG` for unspecified options. Validation functions like `validatePathLevels()` [src/config.ts:170-172]() and `validateLineLayout()` [src/config.ts:174-176]() ensure that configuration values adhere to their defined types and acceptable ranges.
Sources: [src/config.ts:170-172](), [src/config.ts:174-176](), [src/config.ts:400-402](), [src/config.ts:404-406]()

---

# Page: Loading, Validation and Migration

# Loading, Validation and Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [commands/configure.md](commands/configure.md)
- [dist/config.d.ts](dist/config.d.ts)
- [dist/config.d.ts.map](dist/config.d.ts.map)
- [dist/config.js](dist/config.js)
- [dist/config.js.map](dist/config.js.map)
- [src/config.ts](src/config.ts)
- [tests/config.test.js](tests/config.test.js)
- [tests/render.test.js](tests/render.test.js)

</details>



This page details the internal mechanisms for loading, validating, and merging configuration files within the Claude HUD plugin. It covers secure file reading practices, enforcement of size and nesting bounds, filtering of unsafe keys, the system for per-directory overrides, and how legacy configuration schemas are migrated.

## Configuration File Locations

The Claude HUD plugin uses two primary configuration files: a main configuration file and an optional override file.

*   **Main Configuration File**: This file, `config.json`, is located within the plugin's directory: `~/.claude/plugins/claude-hud/config.json` (or `$CLAUDE_CONFIG_DIR/plugins/claude-hud/config.json` if `CLAUDE_CONFIG_DIR` is set) [src/config.ts:154-156](). This is the primary configuration source and is typically managed by the `/claude-hud:configure` command.
*   **Override Configuration File**: This optional file, `claude-hud.json`, resides directly in the active Claude configuration directory: `~/.claude/claude-hud.json` (or `$CLAUDE_CONFIG_DIR/claude-hud.json`) [src/config.ts:166-169](). It allows users to specify settings that override the main `config.json` on a per-Claude-config-directory basis, which is useful when `plugins/` is symlinked to a shared location across multiple Claude Code instances [src/config.ts:160-165]().

The `getConfigPath()` function returns the path to the main configuration file [src/config.ts:153-156](), while `getConfigOverridePath()` returns the path to the override file [src/config.ts:166-169]().

Sources:
* [src/config.ts:153-169]()
* [tests/config.test.js:91-101]()

## Configuration Loading Process

The configuration loading process is handled by the `loadConfig()` function [src/config.ts:590-609](). It first attempts to read the main `config.json` file, then the `claude-hud.json` override file. If either file is not found, it proceeds without it. The contents of these files are then merged with the `DEFAULT_CONFIG` [src/config.ts:47-152]() using the `mergeConfig()` function [src/config.ts:611-757]().

### Secure File Reading

To prevent potential security vulnerabilities and ensure stability, the configuration loading process incorporates several safeguards:

*   **Size Limit**: Configuration files are limited to a maximum size of `MAX_CONFIG_FILE_BYTES` (64 KB) [src/config.ts:11](). Files exceeding this limit are ignored [src/config.ts:570-572]().
*   **Nesting Depth Limit**: The JSON parsing process enforces a maximum nesting depth of `MAX_CONFIG_NESTING_DEPTH` (8 levels) [src/config.ts:12](). This prevents excessively complex or malicious configurations from causing stack overflows or performance issues [src/config.ts:573-575]().
*   **Unsafe Key Filtering**: Keys like `__proto__`, `prototype`, and `constructor` are explicitly filtered out during the merge process to prevent prototype pollution attacks [src/config.ts:13](), [src/config.ts:620-622]().

### Data Flow: `loadConfig()`

The following diagram illustrates the data flow within the `loadConfig()` function:

```mermaid
graph TD
    A[Start loadConfig()] --> B{Get Main Config Path};
    B --> C[Read config.json];
    C --> D{File Exists?};
    D -- Yes --> E[Validate & Parse config.json];
    D -- No --> F[Use Empty Object for Main Config];
    E --> G{Get Override Config Path};
    F --> G;
    G --> H[Read claude-hud.json];
    H --> I{File Exists?};
    I -- Yes --> J[Validate & Parse claude-hud.json];
    I -- No --> K[Use Empty Object for Override Config];
    J --> L[Merge Main Config with Override];
    K --> L;
    L --> M[Merge with DEFAULT_CONFIG];
    M --> N[Apply Migrations];
    N --> O[Return Final HudConfig];
```

Sources:
* [src/config.ts:11-13]()
* [src/config.ts:47-152]()
* [src/config.ts:570-575]()
* [src/config.ts:590-609]()
* [src/config.ts:611-757]()
* [src/config.ts:620-622]()

## Configuration Merging and Validation

The `mergeConfig()` function [src/config.ts:611-757]() is responsible for combining the default configuration with user-provided settings and applying validation and migration logic.

### Merge Strategy

The `mergeConfig()` function performs a deep merge of configuration objects. When merging two objects, it iterates through the keys of the source object. If a key exists in both the target and source, and both values are objects, it recursively merges them. Otherwise, the source value overwrites the target value. This ensures that specific user settings override defaults without requiring the user to redefine the entire configuration. Arrays are replaced entirely, not merged [commands/configure.md:15-16]().

### Validation

After merging, the configuration undergoes validation to ensure that values conform to expected types and ranges. This is done through a series of `validate*` functions, such as `validatePathLevels()` [src/config.ts:170-172](), `validateLineLayout()` [src/config.ts:173-175](), `validateLanguage()` [src/config.ts:188-190](), and others. These functions check if the provided value is one of the allowed types or within a valid set of options. If a value is invalid, it is typically replaced with its default counterpart [src/config.ts:630-632]().

For example, `validatePathLevels()` ensures that `pathLevels` is either 1, 2, 3, or 'full' [src/config.ts:170-172](). Similarly, `validateModelFormat()` checks for 'full', 'compact', or 'short' [src/config.ts:191-193]().

### Unsafe Key Filtering

During the merge process, `UNSAFE_CONFIG_KEYS` (`__proto__`, `prototype`, `constructor`) are explicitly checked and filtered out to prevent prototype pollution [src/config.ts:620-622](). This is a critical security measure.

### Per-Directory Overrides

The `getConfigOverridePath()` mechanism allows for per-directory overrides [src/config.ts:166-169](). This is particularly useful for users who manage multiple Claude Code environments, potentially symlinking their `plugins/` directory to a shared location. By placing a `claude-hud.json` file in a specific Claude config directory, users can apply settings unique to that environment without affecting other instances [README.md:165-168]().

### Configuration Merge Flow

```mermaid
graph TD
    A[DEFAULT_CONFIG] --> B{User config.json};
    B --> C[Merge with DEFAULT_CONFIG];
    C --> D{User claude-hud.json (Override)};
    D --> E[Merge with Result of C];
    E --> F[Apply Migrations];
    F --> G[Validate Final Config];
    G --> H[Return Final HudConfig];

    subgraph Merge Logic
        C -- "Deep merge objects, replace arrays/scalars" --> C_detail[Recursive Merge];
        E -- "Deep merge objects, replace arrays/scalars" --> E_detail[Recursive Merge];
        C_detail --> C_filter[Filter UNSAFE_CONFIG_KEYS];
        E_detail --> E_filter[Filter UNSAFE_CONFIG_KEYS];
    end

    subgraph Validation
        G -- "Check pathLevels" --> G1[validatePathLevels()];
        G -- "Check lineLayout" --> G2[validateLineLayout()];
        G -- "Check language" --> G3[validateLanguage()];
        G -- "Check modelFormat" --> G4[validateModelFormat()];
        G -- "Check other display options" --> G5[validate*()];
    end
```

Sources:
* [README.md:165-168]()
* [src/config.ts:13]()
* [src/config.ts:47-152]()
* [src/config.ts:170-193]()
* [src/config.ts:611-757]()
* [src/config.ts:620-622]()
* [commands/configure.md:15-16]()
* [tests/config.test.js:26-89]()

## Legacy Schema Migration

The `mergeConfig()` function also handles migration of legacy configuration schemas to the current version [src/config.ts:740-756](). This ensures backward compatibility and a smooth upgrade experience for users.

For example, older configurations might have used `display.showGit` which has been replaced by `gitStatus.enabled`. The migration logic would detect the presence of `display.showGit` and translate it to the new `gitStatus.enabled` field [src/config.ts:740-742](). Similarly, `display.showJj` is migrated to `jjStatus.enabled` [src/config.ts:743-745]().

This migration logic is crucial for maintaining a consistent user experience as the configuration schema evolves.

Sources:
* [src/config.ts:740-756]()

---

# Page: The /configure Command

# The /configure Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.README.md](CLAUDE.README.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [commands/configure.md](commands/configure.md)
- [commands/setup.md](commands/setup.md)
- [src/config.ts](src/config.ts)
- [tests/config.test.js](tests/config.test.js)
- [tests/render.test.js](tests/render.test.js)
- [tests/setup-command.test.js](tests/setup-command.test.js)

</details>



The `/claude-hud:configure` command provides an interactive wizard for users to customize their Claude HUD display. Its primary purpose is to offer a user-friendly way to adjust common settings like layout, language, and visibility of various HUD elements, while intelligently preserving advanced manual configurations made directly in the `config.json` file.

## Interactive Configuration Flows

The `/configure` command orchestrates two distinct interactive flows based on whether a configuration file already exists:

1.  **Flow A: New User (no config)**: This flow is presented when no `config.json` file is found. It guides the user through initial setup questions, including layout, a preset selection, and language.
2.  **Flow B: Update Config (config exists)**: If a `config.json` file is present, this flow allows users to modify existing settings, focusing on enabling/disabling elements, adjusting Git display style, and changing language.

Both flows conclude with an optional question about adding a custom line to the HUD.

Sources: [commands/configure.md:43-49]()

### Flow A: New User Questions

For new users, the wizard asks a sequence of questions to establish a baseline configuration:

*   **Q1: Layout**: Users choose between "Expanded (Recommended)", "Compact", or "Compact + Separators".
*   **Q2: Preset**: Users select a starting configuration: "Full" (everything enabled), "Essential" (activity lines + Git status), or "Minimal" (model, context bar only).
*   **Q3: Language**: Users pick their preferred HUD label language: "English (Recommended)", "简体中文", or "繁體中文". This sets the `language` property to `en`, `zh-Hans`, or `zh-Hant` respectively.
*   **Q4: Turn Off**: Based on the chosen preset, users can disable specific elements that are enabled by default in that preset.
*   **Q5: Turn On**: Conversely, users can enable specific elements that are disabled by default in their chosen preset.
*   **Q6: Custom Line (optional)**: Users can add a custom phrase to display in the HUD.

Sources: [commands/configure.md:53-136]()

### Flow B: Update Config Questions

For existing users, the wizard focuses on modifying current settings:

*   **Q1: Turn Off**: Users can disable elements that are currently enabled.
*   **Q2: Turn On**: Users can enable elements that are currently disabled.
*   **Q3: Git Style**: This question allows users to adjust how Git status is displayed.
*   **Q4: Layout/Reset**: Users can change the overall layout or reset to a preset.
*   **Q5: Language**: Similar to Flow A, users can change the HUD label language.
*   **Q6: Custom Line (optional)**: Users can add or modify a custom phrase.

Sources: [commands/configure.md:140-157]()

## Preserving Advanced Manual Settings

A key feature of the `/configure` command is its ability to preserve advanced settings that are not part of the interactive wizard. When a user runs `/claude-hud:configure`, it reads the existing configuration files and identifies settings that were manually overridden. These settings are then carried over to the new configuration generated by the wizard.

Advanced settings that are preserved include:

*   `colors.*`
*   `pathLevels`
*   `maxWidth`
*   `forceMaxWidth`
*   `elementOrder`
*   `projectLineOrder`
*   `display.mergeGroups`
*   `display.timeFormat`
*   `display.contextValue`
*   `display.modelFormat`
*   `display.modelOverride`
*   `display.modelSource`
*   `display.effortFormat`
*   `display.showProvider`
*   `display.providerName`
*   `display.autocompactBuffer`
*   `display.autoCompactWindow`
*   `display.usageThreshold`
*   `display.sevenDayThreshold`
*   `display.environmentThreshold`
*   `display.contextWarningThreshold`
*   `display.contextCriticalThreshold`
*   `display.advisorOverride`
*   `display.showAuth`
*   `display.showAuthUser`
*   `display.authUserLength`
*   `display.externalUsage*` keys
*   `jjStatus.showDirty`
*   `jjStatus.showConflicts`

Sources: [README.md:139-145](), [commands/configure.md:27-37]()

## Configuration File Handling

The `/configure` command interacts with two main configuration files:

1.  `plugins/claude-hud/config.json`: This is the primary configuration file for the plugin, located within the active Claude configuration directory (e.g., `~/.claude/plugins/claude-hud/config.json`). This file is the "writable base" for the guided flow.
2.  `claude-hud.json`: This file, located directly in the active Claude configuration directory (e.g., `~/.claude/claude-hud.json`), serves as a manual override. It allows users to specify per-directory settings or advanced configurations that layer on top of the base `config.json`.

The wizard reads both files, computes an effective configuration by layering the override over the base, and tracks which keys are defined by the override. This ensures that manual overrides are respected and not overwritten by the guided flow. When saving, the wizard writes changes back to `plugins/claude-hud/config.json` while preserving the manually set keys from `claude-hud.json`.

Sources: [README.md:159-165](), [commands/configure.md:8-17]()

### Configuration Loading and Merging

The `loadConfig()` function [src/config.ts:900-900]() is responsible for loading the HUD configuration. It first attempts to load the base `config.json` from the plugin directory and then merges it with any overrides found in `claude-hud.json` in the main Claude config directory. The `mergeConfig()` function [src/config.ts:900-900]() handles the merging logic, ensuring that nested objects are merged key by key, while arrays and scalars are replaced. This process is crucial for preserving manual settings.

The `getConfigPath()` function [src/config.ts:880-880]() determines the path to the main `config.json` file, and `getConfigOverridePath()` [src/config.ts:884-884]() determines the path for the per-directory override file.

Sources: [src/config.ts:900-900](), [src/config.ts:880-880](), [src/config.ts:884-884](), [tests/config.test.js:91-101]()

### Configuration Schema

The `HudConfig` interface [src/config.ts:168-214]() defines the structure and available options for the HUD configuration. This schema is used for validation during configuration loading and ensures consistency.

Sources: [src/config.ts:168-214](), [tests/config.test.js:26-89]()

### Diagram: Configuration Data Flow

```mermaid
graph TD
    subgraph "Claude Code Environment"
        A[User runs /claude-hud:configure] --> B{Is config.json present?};
    end

    subgraph "Configuration Files"
        C1["~/.claude/plugins/claude-hud/config.json"]
        C2["$CLAUDE_CONFIG_DIR/claude-hud.json"]
    end

    subgraph "Claude HUD Plugin"
        B -- No --> D[Flow A: New User Wizard];
        B -- Yes --> E[Flow B: Update Config Wizard];
        D --> F[Read C1 (if exists) and C2];
        E --> F;
        F --> G[Merge C1 and C2 into Effective Config];
        G --> H[Identify Manually Overridden Keys];
        H --> I[Present Interactive Questions];
        I -- User Input --> J[Generate New Config based on Wizard + Preserved Manual Settings];
        J --> K[Write New Config to C1];
        K --> L[Reload HUD];
    end

    style C1 fill:#f9f,stroke:#333,stroke-width:2px
    style C2 fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#9f9,stroke:#333,stroke-width:2px
```
Sources: [commands/configure.md:8-17](), [README.md:159-165]()

### Diagram: Key Configuration Entities

```mermaid
classDiagram
    direction LR
    class HudConfig {
        +Language language
        +LineLayoutType lineLayout
        +PathLevels pathLevels
        +HudElement[] elementOrder
        +FirstLineSegment[] projectLineOrder
        +GitStatusConfig gitStatus
        +JjStatusConfig jjStatus
        +DisplayConfig display
        +HudColorOverrides colors
    }

    class GitStatusConfig {
        +boolean enabled
        +boolean showDirty
        +boolean showAheadBehind
        +number pushWarningThreshold
        +number pushCriticalThreshold
    }

    class JjStatusConfig {
        +boolean enabled
        +boolean showDirty
        +boolean showConflicts
    }

    class DisplayConfig {
        +boolean showModel
        +boolean showContextBar
        +ContextValueMode contextValue
        +boolean showTools
        +boolean showAgents
        +boolean showTodos
        +string customLine
        +HudElement[][] mergeGroups
        +AutocompactBufferMode autocompactBuffer
        +ModelFormatMode modelFormat
        +TimeFormatMode timeFormat
        +HourCycleMode hourCycle
    }

    class HudColorOverrides {
        +HudColorValue context
        +HudColorValue usage
        +HudColorValue warning
        +HudColorValue critical
        +HudColorValue model
        +HudColorValue project
        +HudColorValue git
        +HudColorValue gitBranch
        +HudColorValue label
        +HudColorValue custom
    }

    HudConfig "1" *-- "1" GitStatusConfig : contains
    HudConfig "1" *-- "1" JjStatusConfig : contains
    HudConfig "1" *-- "1" DisplayConfig : contains
    HudConfig "1" *-- "1" HudColorOverrides : contains
```
Sources: [src/config.ts:168-214](), [src/config.ts:177-185](), [src/config.ts:186-190](), [src/config.ts:191-214](), [src/config.ts:112-126]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/constants.ts](src/constants.ts)
- [src/transcript.ts](src/transcript.ts)
- [src/types.ts](src/types.ts)
- [tests/core.test.js](tests/core.test.js)

</details>



This section provides technical reference documentation for claude-hud developers and advanced users. It covers the core implementation details, code organization, data structures, and integration points with Claude Code.

For development workflow and setup instructions, see [Development](#5). For architectural concepts and data flow patterns, see [Architecture](#2).

---

## Overview

The claude-hud plugin is implemented as a stateless Node.js executable that runs on each statusline invocation (~300ms intervals). The plugin reads from three data sources, aggregates them into a unified context, and renders conditional output lines.

**Key Technical Characteristics:**
- Stateless execution model (no persistent state between invocations) [src/index.ts:59-135]()
- Synchronous data aggregation from multiple sources [src/index.ts:73-115]()
- Conditional rendering based on data availability [src/render/lines/project.ts:58-169]()
- ANSI-formatted output for terminal display [src/render/colors.ts:1-20]()
- TypeScript implementation compiled to ES2022 JavaScript [package.json:1-10]()

Sources: [src/index.ts:59-135](), [src/render/lines/project.ts:58-169](), [src/render/colors.ts:1-20]()

---

## Code Structure Overview

The following diagram illustrates the execution flow and relationship between primary code entities.

**Execution Flow Through Code Entities**

```mermaid
graph TB
    subgraph "Entry Point"
        main["main()<br/>(index.ts:38-142)"]
    end
    
    subgraph "Data Acquisition"
        readStdin["readStdin()<br/>(stdin.ts)"]
        parseTranscript["parseTranscript()<br/>(transcript.ts)"]
        countConfigs["countConfigs()<br/>(config-reader.ts)"]
        getGitStatus["getGitStatus()<br/>(git.ts)"]
    end
    
    subgraph "Data Structures"
        StdinData["StdinData<br/>(types.ts:4-46)"]
        TranscriptData["TranscriptData<br/>(types.ts:110-120)"]
        RenderContext["RenderContext<br/>(types.ts:122-139)"]
    end
    
    subgraph "Rendering"
        render["render()<br/>(render/index.ts)"]
        renderProjectLine["renderProjectLine()<br/>(project.ts:58-169)"]
        renderToolsLine["renderToolsLine()<br/>(tools.ts)"]
        renderAgentsLine["renderAgentsLine()<br/>(agents.ts)"]
        renderTodosLine["renderTodosLine()<br/>(todos.ts)"]
    end
    
    main --> readStdin
    main --> parseTranscript
    main --> countConfigs
    main --> getGitStatus
    
    readStdin --> StdinData
    parseTranscript --> TranscriptData
    
    StdinData --> RenderContext
    TranscriptData --> RenderContext
    
    RenderContext --> render
    
    render --> renderProjectLine
    render --> renderToolsLine
    render --> renderAgentsLine
    render --> renderTodosLine
    
    style main fill:#f9f9f9
    style RenderContext fill:#f9f9f9
    style render fill:#f9f9f9
```

This diagram maps the complete execution path using actual function and type names. The `main()` function orchestrates data acquisition, aggregates results into `RenderContext`, and delegates to the `render()` coordinator.

Sources: [src/index.ts:38-142](), [src/types.ts:122-139](), [src/render/lines/project.ts:58-169]()

---

## Data Type Hierarchy

The system relies on a unified context object to drive the rendering logic.

**TypeScript Interface Relationships**

```mermaid
graph LR
    subgraph "Input Types"
        StdinData["StdinData<br/>━━━━━━━━<br/>transcript_path?: string<br/>cwd?: string<br/>model?: {id, display_name}<br/>context_window?: ContextInfo<br/>effort?: EffortInfo"]
    end
    
    subgraph "Transcript Types"
        TranscriptData["TranscriptData<br/>━━━━━━━━<br/>tools: ToolEntry[]<br/>agents: AgentEntry[]<br/>todos: TodoItem[]<br/>sessionStart?: Date"]
        
        ToolEntry["ToolEntry<br/>━━━━━━━━<br/>id: string<br/>name: string<br/>status: 'running' | 'completed' | 'error'"]
        
        AgentEntry["AgentEntry<br/>━━━━━━━━<br/>id: string<br/>type: string<br/>status: 'running' | 'completed'"]
    end
    
    subgraph "Unified Context"
        RenderContext["RenderContext<br/>━━━━━━━━<br/>stdin: StdinData<br/>transcript: TranscriptData<br/>claudeMdCount: number<br/>rulesCount: number<br/>usageData: UsageData | null<br/>gitStatus: GitStatus | null"]
    end
    
    StdinData --> RenderContext
    TranscriptData --> RenderContext
    TranscriptData --> ToolEntry
    TranscriptData --> AgentEntry
    
    style RenderContext fill:#f9f9f9
    style StdinData fill:#f9f9f9
    style TranscriptData fill:#f9f9f9
```

All primary interfaces are defined in [src/types.ts:4-139](). The `RenderContext` interface serves as the central aggregation point, combining data from all sources (stdin, transcript, config files) plus computed values like `sessionDuration`.

Sources: [src/types.ts:4-139](), [src/index.ts:116-133]()

---

## Detailed Reference Documentation

The following child pages provide exhaustive details on specific subsystems:

- **[Constants and Thresholds](#7.1)**: Documentation of system constants like `AUTOCOMPACT_BUFFER_PERCENT`, cache versions, prompt-cache TTL tiers, size limits and other system constants.
- **[Data Interfaces](#7.2)**: Complete reference of all TypeScript interfaces used for data exchange, including `StdinData`, `TranscriptData`, `ToolEntry`, `AgentEntry`, `TodoItem`, `SessionTokenUsage`, `UsageData`, `MemoryInfo`, `EffortInfo`, and `RenderContext`.
- **[Claude Integration](#7.3)**: Details on how the HUD integrates with Claude Code, specifically the GitHub Actions integration and `CLAUDE.md` repo guidance for automated assistance/review.
- **[Repository and Build Layout](#7.4)**: Overview of the repository organization, the purpose of the `src/` and `dist/` directories, and how build artifacts are managed.

---

## Key Implementation Details

### Dependency Injection Pattern
The `main()` function uses a dependency injection pattern via the `MainDeps` type [src/index.ts:20-36]() to facilitate unit testing. This allows tests to provide mock implementations for I/O bound functions like `readStdin` or `getGitStatus`. [tests/index.test.js:189-198]()

### Context Fallback Mechanism
If Claude Code does not provide context window data via stdin, the system attempts to reconstruct it using transcript metadata via `applyContextWindowFallback`. [src/index.ts:76-79]()

### Git Integration
Git status is conditionally fetched based on configuration. It includes branch name, dirty state, and ahead/behind counts. [src/render/lines/project.ts:90-116]()

### External Usage Snapshots
The system can read usage data from an external file if not provided via stdin, allowing for shared usage tracking across multiple sessions. [src/index.ts:93-95]()

### Autocompact Buffer Calculation
The `getBufferedPercent` function [tests/core.test.js:66-81]() calculates a buffered context percentage, which includes an `AUTOCOMPACT_BUFFER_PERCENT` [src/constants.ts:10]() to anticipate Claude Code's autocompaction behavior. This buffer scales with raw usage, applying no buffer at very low usage and a full buffer at high usage. [tests/core.test.js:98-115](), [tests/core.test.js:129-140]()

### Prompt Cache TTL Detection
The `detectPromptCacheTtlSeconds` function [src/transcript.ts:177-193]() reads per-tier cache-write counters from transcript entries to determine the actual prompt cache TTL used (e.g., `PROMPT_CACHE_TTL_5M_SECONDS` or `PROMPT_CACHE_TTL_1H_SECONDS`). [src/constants.ts:17-18]() This ensures the cache clock reflects the shortest tier, which is the first part of the prefix to lapse.

Sources: [src/index.ts:20-36](), [src/index.ts:76-79](), [src/render/lines/project.ts:90-116](), [src/types.ts:79-89](), [tests/core.test.js:66-81](), [src/constants.ts:10](), [tests/core.test.js:98-115](), [tests/core.test.js:129-140](), [src/transcript.ts:177-193](), [src/constants.ts:17-18]()

---

# Page: Constants and Thresholds

# Constants and Thresholds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/constants.d.ts](dist/constants.d.ts)
- [dist/constants.d.ts.map](dist/constants.d.ts.map)
- [dist/constants.js](dist/constants.js)
- [dist/constants.js.map](dist/constants.js.map)
- [src/constants.ts](src/constants.ts)

</details>



This document provides technical reference for system constants and configuration values used throughout `claude-hud`. The primary constant documented here is `AUTOCOMPACT_BUFFER_PERCENT`, which is critical for accurate context window percentage calculations. Unlike typical applications, the plugin is designed to be stateless, reading all necessary data from `stdin` and the file system on each invocation.

## Overview

The `claude-hud` plugin uses a set of hardcoded constants and environment-aware configuration logic to ensure consistent behavior across invocations. The constants documented here define fundamental behavioral parameters that align the plugin's calculations with Claude Code's internal behavior and the host environment.

## Constants Module

The constants module defines the baseline for context window calculations and cache management.

**Code Entity Space to Implementation**

```mermaid
graph TB
    subgraph "src/constants.ts"
        AUTO["AUTOCOMPACT_BUFFER_PERCENT<br/>= 0.165"]
        TTL5M["PROMPT_CACHE_TTL_5M_SECONDS<br/>= 300"]
        TTL1H["PROMPT_CACHE_TTL_1H_SECONDS<br/>= 3600"]
        DEFAULT_TTL["PROMPT_CACHE_DEFAULT_TTL_SECONDS<br/>= 300"]
        IS_DETECTED_TTL["isDetectedPromptCacheTtl()"]
    end

    subgraph "src/stdin.ts"
        Resolve["resolveEffortInfo()"]
        GetCP["getContextPercent()"]
    end

    AUTO -->|"Used as fallback"| GetCP
    Resolve -->|"Calculates effort buffer"| GetCP
    TTL5M --> IS_DETECTED_TTL
    TTL1H --> IS_DETECTED_TTL
    DEFAULT_TTL -->|"Initial/Fallback TTL"| IS_DETECTED_TTL
```

Sources: [src/constants.ts:1-33](), [src/stdin.ts:22-30]()

### AUTOCOMPACT_BUFFER_PERCENT

| Property | Value | Type |
|----------|-------|------|
| **Constant Name** | `AUTOCOMPACT_BUFFER_PERCENT` | `number` |
| **Value** | `0.165` | percentage (16.5%) |
| **Location** | [src/constants.ts:10-10]() | TypeScript |

The `AUTOCOMPACT_BUFFER_PERCENT` constant represents the default reserved space in Claude Code's context window. This value is applied as a percentage of Claude Code's reported context window size. It is empirically derived from current Claude Code `/context` output and may need adjustment if users report mismatches in future Claude Code versions [src/constants.ts:1-10](). It is used as a fallback when specific effort level data is unavailable.

Sources: [src/constants.ts:1-10]()

### Prompt Cache TTL Tiers

The plugin defines constants for the two prompt cache Time-To-Live (TTL) tiers offered by the Claude API. These are used to interpret the expiry of cached prompts.

| Constant Name | Value (seconds) | Purpose |
|---------------|-----------------|---------|
| `PROMPT_CACHE_TTL_5M_SECONDS` | `300` (5 minutes) | Represents the shorter prompt cache TTL tier [src/constants.ts:17-17]() |
| `PROMPT_CACHE_TTL_1H_SECONDS` | `3600` (1 hour) | Represents the longer prompt cache TTL tier [src/constants.ts:18-18]() |
| `PROMPT_CACHE_DEFAULT_TTL_SECONDS` | `300` (5 minutes) | The shortest tier, used until a cache write has been seen. This is conservative to report expiry early [src/constants.ts:24-24]() |

The `isDetectedPromptCacheTtl` function [src/constants.ts:31-33]() is used to validate if a given value corresponds to one of the official prompt cache TTL tiers. This is crucial when reading back TTL values from the transcript cache file, ensuring that only valid, API-produced TTLs are accepted.

Sources: [src/constants.ts:12-33]()

## Context Percentage Calculation

The context percentage calculation bridges the gap between raw token usage from `stdin` and the visual representation in the HUD. It incorporates the "autocompact" buffer to match the output of Claude Code's internal `/context` command.

**Calculation Logic Flow**

```mermaid
graph TD
    subgraph "StdinData Input"
        Input["input_tokens"]
        CacheC["cache_creation_input_tokens"]
        CacheR["cache_read_input_tokens"]
        Size["context_window_size"]
        Effort["effort_level"]
    end

    subgraph "Logic: src/stdin.ts"
        Sum["Total Tokens =<br/>input + cache_c + cache_r"]
        EffortRes["resolveEffortInfo(effort_level)"]
        Buffer["buffer = size * (effort_percent || AUTOCOMPACT_BUFFER_PERCENT)"]
        Adjusted["adjusted = Total + buffer"]
        Final["Percent = (adjusted / size) * 100"]
    end

    Input --> Sum
    CacheC --> Sum
    CacheR --> Sum
    Effort --> EffortRes
    EffortRes --> Buffer
    Size --> Buffer
    Sum --> Adjusted
    Buffer --> Adjusted
    Adjusted --> Final
    Size --> Final
```

Sources: [src/stdin.ts:22-68]()

### Implementation Details

The `getContextPercent` function in `src/stdin.ts` performs the following steps:

1.  **Sum Token Types:** Adds `input_tokens`, `cache_creation_input_tokens`, and `cache_read_input_tokens` [src/stdin.ts:46-51]().
2.  **Resolve Effort:** Calls `resolveEffortInfo` to determine the buffer percentage based on the current effort level (e.g., "low", "medium", "high") [src/stdin.ts:38-40]().
3.  **Calculate Buffer:** Multiplies the `context_window_size` by the resolved percentage (defaulting to `AUTOCOMPACT_BUFFER_PERCENT`) [src/stdin.ts:54-55]().
4.  **Final Calculation:** Returns the sum of used tokens and buffer divided by total size, clamped between 0 and 100 [src/stdin.ts:65-67]().

Sources: [src/stdin.ts:22-68]()

## Version and Path Configuration

The plugin manages its own version detection and caching to ensure compatibility with the host `claude` binary.

### Version Cache
The plugin stores the detected Claude Code version in a local cache file to avoid expensive shell executions on every render cycle.

| Constant | Value | Purpose |
|----------|-------|---------|
| `CACHE_FILENAME` | `.claude-code-version-cache.json` | Filename for version metadata [src/version.ts:38]() |
| `TIMEOUT` | `2000`ms | Max time allowed for `claude --version` [dist/version.js:194]() |

### Binary Resolution
The `resolveClaudeBinaryFromPath` function scans the system `PATH` to locate the `claude` executable. On Windows, it checks extensions defined in `PATHEXT` (defaulting to `.COM;.EXE;.BAT;.CMD`) [src/version.ts:152-157]().

Sources: [src/version.ts:38-187](), [dist/version.js:104-133]()

## Environment Configuration

While the plugin avoids a dedicated runtime config file for speed, it respects several environment variables and system paths.

| Variable / Path | Purpose |
|-----------------|---------|
| `CLAUDE_CONFIG_DIR` | Overrides the default `~/.claude` directory for config and cache lookup [CHANGELOG.md:79-79]() |
| `HOME` | Default base for `.claude` directory resolution [src/version.ts:220-221]() |
| `PATHEXT` | Used on Windows to resolve the `claude` binary [src/version.ts:152-157]() |
| `LANG` | Used in tests to ensure deterministic output [tests/integration.test.js:57-57]() |

### Directory Structure
The plugin identifies its own directory and cache location relative to the user's home or `CLAUDE_CONFIG_DIR`.

```mermaid
graph LR
    subgraph "Base Directories"
        Home["$HOME"]
        ConfigDir["$CLAUDE_CONFIG_DIR"]
    end

    subgraph "Plugin Paths"
        HudDir[".claude/plugins/claude-hud/"]
        VerCache[".claude-code-version-cache.json"]
    end

    Home --> HudDir
    ConfigDir --> HudDir
    HudDir --> VerCache
```

Sources: [src/version.ts:49-51](), [CHANGELOG.md:79-82]()

## Design Philosophy: Statelessness

The `claude-hud` plugin intentionally minimizes persistent configuration to maintain a sub-300ms execution budget.

1.  **Zero Runtime Config:** Most visual settings (colors, layout) are passed via the statusline command arguments or derived from the `settings.json` in the parent Claude Code application [CHANGELOG.md:30-34]().
2.  **Deterministic Inputs:** By relying on `stdin` for model and context data, the plugin remains a "pure" renderer of the current session state [tests/integration.test.js:43-51]().
3.  **Cache for Performance:** Only expensive operations, like resolving the Claude binary version, use a local file-based cache [src/version.ts:86-122]().

Sources: [package.json:19-19](), [src/version.ts:108-110]()

---

# Page: Data Interfaces

# Data Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/transcript.d.ts.map](dist/transcript.d.ts.map)
- [dist/transcript.js](dist/transcript.js)
- [dist/transcript.js.map](dist/transcript.js.map)
- [dist/types.d.ts](dist/types.d.ts)
- [dist/types.d.ts.map](dist/types.d.ts.map)
- [dist/types.js](dist/types.js)
- [dist/types.js.map](dist/types.js.map)
- [src/transcript.ts](src/transcript.ts)
- [src/types.ts](src/types.ts)
- [tests/core.test.js](tests/core.test.js)

</details>



This document provides a comprehensive reference for all TypeScript interfaces defined in the `claude-hud` plugin. These interfaces define the data contracts between the plugin's parsing, processing, and rendering layers.

For information about how these interfaces are populated with actual data, see [Data Sources](#3). For information about how `RenderContext` is used in rendering, see [Rendering System](#4).

---

## Interface Hierarchy Overview

The `claude-hud` plugin uses a layered interface architecture where raw input data (stdin, transcript, config files) is parsed into domain-specific structures, then aggregated into a single `RenderContext` for rendering.

**Diagram: Interface Data Flow**

```mermaid
graph TB
    subgraph "Input Interfaces"
        StdinData["StdinData<br/>model, context_window,<br/>transcript_path, cwd, effort"]
        ExternalUsageSnapshot["ExternalUsageSnapshot<br/>five_hour, seven_day"]
    end
    
    subgraph "Domain Entity Interfaces"
        ToolEntry["ToolEntry<br/>id, name, target,<br/>status, startTime, endTime"]
        AgentEntry["AgentEntry<br/>id, type, model,<br/>description, status,<br/>startTime, endTime"]
        TodoItem["TodoItem<br/>content, status"]
    end
    
    subgraph "Processed State"
        UsageData["UsageData<br/>fiveHour, sevenDay,<br/>resetsAt"]
        MemoryInfo["MemoryInfo<br/>total, used, free, percent"]
        EffortInfo["EffortInfo<br/>level, symbol"]
    end
    
    subgraph "Aggregation Interface"
        TranscriptData["TranscriptData<br/>tools: ToolEntry[]<br/>agents: AgentEntry[]<br/>todos: TodoItem[]<br/>sessionTokens: SessionTokenUsage"]
    end
    
    subgraph "Render Context"
        RenderContext["RenderContext<br/>stdin: StdinData<br/>transcript: TranscriptData<br/>usageData, memoryUsage,<br/>effortLevel, effortSymbol"]
    end
    
    StdinData --> RenderContext
    ExternalUsageSnapshot --> UsageData
    UsageData --> RenderContext
    
    ToolEntry --> TranscriptData
    AgentEntry --> TranscriptData
    TodoItem --> TranscriptData
    
    TranscriptData --> RenderContext
    MemoryInfo --> RenderContext
    EffortInfo --> RenderContext
    
    RenderContext --> Renderers["render functions<br/>in src/render/"]
```

**Sources:** [src/types.ts:4-140](), [dist/types.d.ts:4-128]()

---

## Core Input Interfaces

### StdinData

The `StdinData` interface represents the JSON structure received from Claude Code via stdin on each invocation. It provides authoritative session metadata, including native usage percentages in newer versions of Claude Code (v2.1.6+).

**Interface Definition:** [src/types.ts:5-66]()

| Field | Type | Purpose |
|-------|------|---------|
| `session_id` | `string?` | Unique identifier for the current Claude Code session. |
| `transcript_path` | `string?` | Absolute path to the session's JSONL transcript file. |
| `cwd` | `string?` | Current working directory of the Claude Code session. |
| `workspace` | `object?` | Information about the current workspace, including `current_dir`, `project_dir`, `added_dirs`, and `git_worktree`. |
| `model.id` | `string?` | Internal model identifier (e.g., `"sonnetplan"`). |
| `model.display_name` | `string?` | Human-readable model name (e.g., `"Claude 3.5 Sonnet"`). |
| `context_window.context_window_size` | `number?` | Total token capacity of the context window. |
| `context_window.total_input_tokens` | `number?` | Total input tokens used in the session. |
| `context_window.total_output_tokens` | `number?` | Total output tokens generated in the session. |
| `context_window.current_usage` | `object?` | Breakdown of input, output, and cache tokens for the current turn. |
| `context_window.used_percentage` | `number?` | Native percentage used (Claude Code v2.1.6+). If `null`, fallback to token calculation. |
| `context_window.remaining_percentage` | `number?` | Native remaining percentage (Claude Code v2.1.6+). |
| `cost` | `object?` | Cost-related metrics like `total_cost_usd`, `total_duration_ms`, `total_api_duration_ms`, `total_lines_added`, and `total_lines_removed`. |
| `rate_limits.five_hour` | `object?` | 5-hour usage percentage and reset timestamp. |
| `rate_limits.seven_day` | `object?` | 7-day usage percentage and reset timestamp. |
| `rate_limits.model_scoped` | `Array<object>?` | Model-scoped weekly usage windows (e.g., Fable quota). |
| `effort` | `string \| object?` | Effort level. Claude Code v2.1.115+ uses `{ level: "max" }`. Earlier versions sent a bare string. |

**Sources:** [src/types.ts:4-66](), [dist/types.d.ts:4-62]()

### ExternalUsageSnapshot

Used for the "sidecar" usage tracking mechanism. When Claude Code does not provide rate limit data in `stdin`, the HUD looks for a snapshot file (typically `.claude.usage.json`) to display persistent usage stats. This interface mirrors the structure of `StdinData.rate_limits` to allow external feeders to provide compatible data.

**Interface Definition:** [src/types.ts:110-131]()

| Field | Type | Purpose |
|-------|------|---------|
| `five_hour` | `object?` | 5-hour usage percentage and reset timestamp. |
| `seven_day` | `object?` | 7-day usage percentage and reset timestamp. |
| `updated_at` | `string \| number?` | Timestamp of when the snapshot was last updated. |
| `balance_label` | `string?` | Optional raw balance text (e.g., "¥6.35"). |
| `model_scoped` | `Array<object>?` | Model-scoped weekly usage windows, mirroring `StdinData.rate_limits.model_scoped`. |

**Sources:** [src/types.ts:110-131](), [dist/types.d.ts:101-122]()

---

## Domain Entity Interfaces

### ToolEntry

Represents a tool invocation extracted from the transcript. Tools are matched by ID from `tool_use` to `tool_result` blocks.

**Interface Definition:** [src/types.ts:68-75]()

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Unique identifier for the tool call. |
| `name` | `string` | Name of the tool (e.g., `"search_code"`). |
| `target` | `string?` | Optional target of the tool (e.g., a file path). |
| `status` | `'running' \| 'completed' \| 'error'` | Current execution state of the tool. |
| `startTime` | `Date` | Timestamp when the tool started. |
| `endTime` | `Date?` | Timestamp when the tool completed or errored. |

**Status Lifecycle:**
- `running`: `tool_use` found, no result yet.
- `completed`: `tool_result` found with `is_error: false`.
- `error`: `tool_result` found with `is_error: true`.

**Sources:** [src/types.ts:68-75](), [dist/types.d.ts:64-71]()

### AgentEntry

Represents a subagent spawned via the `Task` tool.

**Interface Definition:** [src/types.ts:77-86]()

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Unique identifier for the agent. |
| `type` | `string` | Subagent type (e.g., `"explore"`). |
| `model` | `string?` | Specific model assigned to this agent. |
| `description` | `string?` | Optional description of the agent's task. |
| `status` | `'running' \| 'completed'` | Current execution state. |
| `startTime` | `Date` | Timestamp when the agent started. |
| `endTime` | `Date?` | Timestamp when the agent completed. |
| `background` | `boolean?` | True if the agent is running in the background. |

**Sources:** [src/types.ts:77-86](), [dist/types.d.ts:72-81]()

### TodoItem

Represents a task in the current session's todo list, extracted from `TodoWrite` tool calls.

**Interface Definition:** [src/types.ts:88-91]()

| Field | Type | Description |
|-------|------|-------------|
| `content` | `string` | The text content of the todo item. |
| `status` | `'pending' \| 'in_progress' \| 'completed'` | Current status of the todo item. |

**Sources:** [src/types.ts:88-91](), [dist/types.d.ts:82-85]()

---

## Processed State Interfaces

### UsageData

Normalized representation of rate limits, regardless of whether they came from `stdin` or an external snapshot. This interface consolidates usage information for consistent rendering.

**Interface Definition:** [src/types.ts:93-108]()

| Field | Type | Description |
|-------|------|-------------|
| `fiveHour` | `number \| null` | 0-100 percentage for the 5-hour window, `null` if unavailable. |
| `sevenDay` | `number \| null` | 0-100 percentage for the 7-day window, `null` if unavailable. |
| `fiveHourResetAt` | `Date \| null` | Timestamp when the 5-hour window resets. |
| `sevenDayResetAt` | `Date \| null` | Timestamp when the 7-day window resets. |
| `balanceLabel` | `string \| null` | Optional raw balance text (e.g., "¥6.35"). |
| `scopedWindows` | `ScopedUsageWindow[]?` | Array of model-scoped weekly usage windows. |

**Key Function:** `isLimitReached(data: UsageData): boolean` returns `true` if either the 5-hour or 7-day window is at 100% usage. [src/types.ts:141-143](), [dist/types.js:1-4]()

**Sources:** [src/types.ts:93-108](), [dist/types.d.ts:86-100]()

### SessionTokenUsage

Tracks the cumulative token usage for the current session, derived from transcript entries.

**Interface Definition:** [src/types.ts:145-150]()

| Field | Type | Description |
|-------|------|-------------|
| `inputTokens` | `number` | Total input tokens used. |
| `outputTokens` | `number` | Total output tokens generated. |
| `cacheCreationTokens` | `number` | Tokens used for creating cache entries. |
| `cacheReadTokens` | `number` | Tokens read from cache. |

**Sources:** [src/types.ts:145-150](), [dist/types.d.ts:131-136]()

### MemoryInfo

Contains system memory statistics used in the expanded line layout.

**Interface Definition:** [src/types.ts:133-138]()

| Field | Type | Description |
|-------|------|-------------|
| `totalBytes` | `number` | Total system memory in bytes. |
| `usedBytes` | `number` | Used system memory in bytes. |
| `freeBytes` | `number` | Free system memory in bytes. |
| `usedPercent` | `number` | Percentage of system memory used. |

**Sources:** [src/types.ts:133-138](), [dist/types.d.ts:123-127]()

### EffortInfo

Resolved effort level and its associated visual symbol. This interface is not directly defined in `src/types.ts` but is a conceptual grouping of `effortLevel` and `effortSymbol` within `RenderContext`.

**Sources:** [src/types.ts:177-178]()

---

## Aggregation Interfaces

### TranscriptData

Aggregates all entities and derived information from the transcript file. It also tracks `sessionTokens` and compaction metadata to handle context window fallbacks. This data is primarily populated by the `parseTranscript` function.

**Interface Definition:** [src/types.ts:152-194]()

| Field | Type | Description |
|-------|------|-------------|
| `tools` | `ToolEntry[]` | Array of active and completed tool calls. |
| `skills` | `string[]` | List of unique skills invoked in the session. |
| `mcpServers` | `string[]` | List of unique MCP servers interacted with. |
| `mcpErrors` | `string[]` | List of MCP servers that returned an error. |
| `agents` | `AgentEntry[]` | Array of active and completed subagents. |
| `todos` | `TodoItem[]` | Array of todo items. |
| `sessionStart` | `Date?` | Timestamp of the session's start. |
| `sessionName` | `string?` | Name of the session. |
| `lastAssistantResponseAt` | `Date?` | Timestamp of the last assistant response (including subagents). |
| `promptCacheAnchorAt` | `Date?` | Timestamp of the last request that read/wrote the main session's prompt cache. |
| `promptCacheTtlSeconds` | `number?` | TTL in seconds (300 or 3600) for the prompt cache. |
| `sessionTokens` | `SessionTokenUsage?` | Cumulative token usage for the session. |
| `lastCompactBoundaryAt` | `Date?` | Timestamp of the last compaction boundary. |
| `lastCompactPostTokens` | `number?` | Post-compaction tokens at the last boundary. |
| `compactionCount` | `number?` | Number of compaction events. |
| `advisorModel` | `string?` | Model ID used by the advisor (e.g., "claude-opus-4-7"). |
| `ultracodeActive` | `boolean?` | Indicates if ultracode effort is currently active. |
| `lastAssistantModel` | `string?` | Model ID from the most recent assistant message. |

**Sources:** [src/types.ts:152-194](), [dist/types.d.ts:137-161]()

### RenderContext

The central aggregation object that holds all data required for rendering the HUD. It combines information from `stdin`, `transcript`, configuration, and other data sources. This object is constructed in the main plugin execution flow and passed to the rendering functions.

**Interface Definition:** [src/types.ts:162-180]()

| Field | Type | Description |
|-------|------|-------------|
| `stdin` | `StdinData` | Raw data received from stdin. |
| `transcript` | `TranscriptData` | Processed data from the transcript. |
| `claudeMdCount` | `number` | Number of `CLAUDE.md` files found. |
| `rulesCount` | `number` | Number of rules files found. |
| `mcpCount` | `number` | Number of MCP servers configured. |
| `hooksCount` | `number` | Number of hooks configured. |
| `sessionDuration` | `string` | Formatted string representing the session's elapsed time. |
| `gitStatus` | `GitStatus \| null` | Git status information. |
| `usageData` | `UsageData \| null` | Normalized usage and rate limit data. |
| `memoryUsage` | `MemoryInfo \| null` | System memory usage statistics. |
| `config` | `HudConfig` | The active HUD configuration. |
| `extraLabel` | `string \| null` | An optional extra label to display. |
| `outputStyle` | `string?` | The current output style (e.g., "compact", "expanded"). |
| `claudeCodeVersion` | `string?` | The version of Claude Code. |
| `effortLevel` | `string?` | The current effort level (e.g., "max", "normal"). |
| `effortSymbol` | `string?` | A symbol representing the effort level. |
| `authInfo` | `AuthInfo \| null` | Authentication information. |

**Assembly Logic:**
The `main` function in `src/index.ts` gathers data from all sources to build this context.

```mermaid
graph TD
    subgraph "Data Acquisition (src/index.ts)"
        D1["readStdin()"]
        D2["parseTranscript()"]
        D3["countConfigs()"]
        D4["getUsageFromStdin() / External"]
        D5["resolveEffortLevel()"]
        D6["getMemoryUsage()"]
    end

    D1 & D2 & D3 & D4 & D5 & D6 --> RC["RenderContext Object"]
    RC --> RENDER["render(ctx)"]
```

**Sources:** [src/types.ts:162-180](), [dist/types.d.ts:162-179]()

---

## Type Safety and Logic Helpers

The codebase includes utility functions to process these interfaces and ensure data integrity:

- **Context Percentage Calculation:**
    - `getContextPercent(stdin)`: Calculates the context window usage percentage based on token counts, falling back to native `used_percentage` if available. [tests/core.test.js:43-64](), [tests/core.test.js:143-152]()
    - `getBufferedPercent(stdin)`: Calculates the context window usage percentage including a dynamic buffer, also prioritizing native `used_percentage`. [tests/core.test.js:66-81](), [tests/core.test.js:154-163]()
- **Model Formatting:** `getModelName(stdin)` resolves internal model IDs and enterprise plan aliases (e.g., `sonnetplan` → `Claude Sonnet`) for display.
- **Token Summation:** `normalizeTokenCount(value)` ensures token counts are valid non-negative integers. [src/transcript.ts:159-165](), [dist/transcript.js:34-39]()
- **Activity Name Normalization:** `normalizeActivityName(value)` sanitizes and truncates activity names for display. [src/transcript.ts:154-166](), [dist/transcript.js:154-166]()
- **Prompt Cache TTL Detection:** `detectPromptCacheTtlSeconds(cacheCreation)` determines the prompt cache TTL from transcript entries. [src/transcript.ts:177-193](), [dist/transcript.js:50-61]()

**Sources:** [tests/core.test.js:43-163](), [src/transcript.ts:154-193](), [dist/transcript.js:34-61](), [dist/stdin.js:125-183]()

---

# Page: Claude Integration

# Claude Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-dist.yml](.github/workflows/build-dist.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CLAUDE.README.md](CLAUDE.README.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [commands/setup.md](commands/setup.md)
- [tests/setup-command.test.js](tests/setup-command.test.js)

</details>



This page documents the GitHub Actions integration that enables Claude Code to provide automated assistance and code review within the `claude-hud` repository. These workflows allow Claude to respond to mentions in issues and pull requests, and to automatically review code changes.

For information about how `claude-hud` integrates with the Claude Code platform as a plugin, see [Plugin Lifecycle](). For development and contribution workflows, see [Contributing Guidelines]().

---

## Overview

The repository includes a primary GitHub Actions workflow that integrates Claude Code into the development workflow:

| Workflow | File | Trigger | Purpose |
|----------|------|---------|---------|
| **Claude Code** | [.github/workflows/claude.yml:1-48]() | Manual (`@claude` mentions) | On-demand assistance for issues and PRs |

This workflow uses the `anthropics/claude-code-action@v1` GitHub Action and requires a `CLAUDE_CODE_OAUTH_TOKEN` secret to authenticate with the Claude Code platform.

**Sources:** [.github/workflows/claude.yml:1-48]()

---

## Workflow Trigger Architecture

```mermaid
graph TB
    subgraph "GitHub Events"
        IssueComment["issue_comment<br/>(created)"]
        PRReviewComment["pull_request_review_comment<br/>(created)"]
        PRReview["pull_request_review<br/>(submitted)"]
        IssueEvent["issues<br/>(opened, assigned)"]
    end
    
    subgraph "claude.yml Workflow"
        ClaudeFilter{"Contains<br/>@claude?"}
        ClaudeJob["claude job<br/>(on-demand assistance)"]
    end
    
    IssueComment --> ClaudeFilter
    PRReviewComment --> ClaudeFilter
    PRReview --> ClaudeFilter
    IssueEvent --> ClaudeFilter
    
    ClaudeFilter -->|"Yes"| ClaudeJob
    ClaudeFilter -->|"No"| Skip1["Workflow skipped"]
    
    style ClaudeJob fill:#ffffff,stroke:#000000
```

**Diagram: Event-Driven Workflow Triggers**

The `claude.yml` workflow uses conditional execution based on event content matching. It specifically watches for the string `@claude` within various interaction points in the repository.

**Sources:** [.github/workflows/claude.yml:3-19]()

---

## On-Demand Assistance Workflow

The `claude.yml` workflow enables repository contributors to invoke Claude Code by mentioning `@claude` in GitHub content.

### Trigger Conditions

The workflow activates when `@claude` appears in:

- **Issue comments** (`issue_comment.created`) [[.github/workflows/claude.yml:4-5]()]
- **Pull request review comments** (`pull_request_review_comment.created`) [[.github/workflows/claude.yml:6-7]()]
- **Pull request reviews** (`pull_request_review.submitted`) [[.github/workflows/claude.yml:10-11]()]
- **Issue body or title** (`issues.opened` or `issues.assigned`) [[.github/workflows/claude.yml:8-9]()]

The trigger logic is defined as a conditional expression in the `claude` job:

```yaml
if: |
  (github.event_name == 'issue_comment' && contains(github.event.comment.body, '@claude')) ||
  (github.event_name == 'pull_request_review_comment' && contains(github.event.comment.body, '@claude')) ||
  (github.event_name == 'pull_request_review' && contains(github.event.review.body, '@claude')) ||
  (github.event_name == 'issues' && (contains(github.event.issue.body, '@claude') || contains(github.event.issue.title, '@claude')))
```

**Sources:** [.github/workflows/claude.yml:15-19]()

### Workflow Execution

```mermaid
sequenceDiagram
    participant User
    participant GitHub
    participant Workflow as "claude.yml"
    participant Action as "anthropics/claude-code-action@v1"
    participant Claude as "Claude Code Platform"
    participant Repo as "claude-hud Repository"
    
    User->>GitHub: Post comment with "@claude"
    GitHub->>Workflow: Trigger issue_comment.created
    Workflow->>Workflow: Check if contains @claude
    Workflow->>Repo: Checkout repository
    Note over Repo: actions/checkout@v6<br/>fetch-depth: 1
    Workflow->>Action: Execute with token
    Action->>Claude: Authenticate via CLAUDE_CODE_OAUTH_TOKEN
    Claude->>Repo: Read repository contents
    Claude->>GitHub: Read CI results (actions: read)
    Claude->>Claude: Execute user's instruction
    Claude->>GitHub: Post response or make changes
    GitHub->>User: Notification of Claude's response
```

**Diagram: On-Demand Assistance Sequence**

The workflow performs minimal repository checkout (shallow clone with `fetch-depth: 1`) to reduce execution time and resource usage [[.github/workflows/claude.yml:29-31]()].

**Sources:** [.github/workflows/claude.yml:28-38]()

### Configuration Options

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `claude_code_oauth_token` | `${{ secrets.CLAUDE_CODE_OAUTH_TOKEN }}` | Authentication credential [[.github/workflows/claude.yml:37]()] |
| `additional_permissions` | `actions: read` | Allows Claude to read CI results on PRs [[.github/workflows/claude.yml:40-41]()] |
| `claude_args` | `--model claude-opus-4-5-20251101` | Specifies Claude model version [[.github/workflows/claude.yml:47]()] |
| `prompt` | (Optional, commented out) | Custom instruction override [[.github/workflows/claude.yml:44]()] |

The `claude_args` parameter passes command-line arguments to the Claude Code CLI. The workflow currently targets the `claude-opus-4-5-20251101` model [[.github/workflows/claude.yml:47]()].

**Sources:** [.github/workflows/claude.yml:33-47]()

---

## Permissions Model

The workflow uses a restricted permission set following the principle of least privilege:

```mermaid
graph TB
    subgraph "Workflow Permissions (.github/workflows/claude.yml)"
        Contents["contents: read<br/>(Repository access)"]
        PRs["pull-requests: read<br/>(PR metadata access)"]
        Issues["issues: read<br/>(Issue metadata access)"]
        IDToken["id-token: write<br/>(OIDC authentication)"]
        Actions["actions: read<br/>(CI results access)"]
    end
    
    subgraph "Claude Code Action"
        Auth["CLAUDE_CODE_OAUTH_TOKEN<br/>(Platform authentication)"]
    end
    
    subgraph "Capabilities"
        ReadRepo["Read repository files"]
        ReadPR["Read PR diffs and comments"]
        ReadIssue["Read issue content"]
        ReadCI["Read CI workflow results"]
        Authenticate["Authenticate with Claude"]
    end
    
    Contents --> ReadRepo
    PRs --> ReadPR
    Issues --> ReadIssue
    Actions --> ReadCI
    IDToken --> Authenticate
    Auth --> Authenticate
    
    style Auth fill:#ffffff,stroke:#000000
    style Authenticate fill:#ffffff,stroke:#000000
```

**Diagram: Permissions Architecture**

### Permission Breakdown

| Permission | Scope | Purpose |
|------------|-------|---------|
| `contents: read` | Repository files | Allows Claude to read source code and documentation [[.github/workflows/claude.yml:22]()] |
| `pull-requests: read` | PR metadata | Enables reading PR diffs, comments, and review status [[.github/workflows/claude.yml:23]()] |
| `issues: read` | Issue metadata | Allows reading issue descriptions and comments [[.github/workflows/claude.yml:24]()] |
| `id-token: write` | OIDC tokens | Required for GitHub Actions OIDC authentication [[.github/workflows/claude.yml:25]()] |
| `actions: read` | CI results | Required for Claude to read CI results on PRs [[.github/workflows/claude.yml:26,41]()] |

**Sources:** [.github/workflows/claude.yml:21-26]()

---

## Authentication and Secrets

The workflow requires the `CLAUDE_CODE_OAUTH_TOKEN` secret to be configured in the repository settings.

### Secret Configuration

The token is accessed via:
`claude_code_oauth_token: ${{ secrets.CLAUDE_CODE_OAUTH_TOKEN }}` [[.github/workflows/claude.yml:37]()]

This secret must be generated from the Claude Code platform and stored in GitHub repository secrets.

### Security Considerations

- **Token storage**: GitHub repository secrets (encrypted at rest).
- **Least privilege**: The workflow only requests `read` permissions for repository contents, pull requests, and issues [[.github/workflows/claude.yml:21-26]()].
- **Shallow clone**: `fetch-depth: 1` minimizes repository data exposure during the checkout step [[.github/workflows/claude.yml:31]()].

---

## Usage Patterns

Users can invoke Claude by mentioning `@claude` with instructions in the following contexts:

| Context | Example Comment |
|---------|----------------|
| **Issue assistance** | `@claude Can you suggest an implementation approach for this feature?` |
| **PR review request** | `@claude Please review this change for potential security issues.` |
| **Bug investigation** | `@claude Help me understand why this test is failing.` |
| **Documentation** | `@claude Can you add documentation for this new function?` |

Claude will respond in the same thread, utilizing its access to repository files and CI results to provide context-aware assistance.

**Sources:** [.github/workflows/claude.yml:15-19,39-42]()

---

## Integration with CI/CD

The Claude integration is designed to work alongside the standard repository CI/CD pipelines:

1.  **CI Workflow**: Runs tests on PRs [[.github/workflows/ci.yml:1-24]()]. Claude can read these results via `actions: read` [[.github/workflows/claude.yml:41]()].
2.  **Build Dist Workflow**: Automatically compiles and commits `dist/` artifacts on push to `main` [[.github/workflows/build-dist.yml:1-42]()].
3.  **Release Workflow**: Creates GitHub releases when tags are pushed [[.github/workflows/release.yml:1-40]()].

Claude acts as an intelligent layer over these automated processes, helping developers interpret test failures or summarize build changes.

**Sources:** [.github/workflows/ci.yml:1-24](), [.github/workflows/build-dist.yml:1-42](), [.github/workflows/release.yml:1-40](), [.github/workflows/claude.yml:40-41]()

---

## CLAUDE.md Guidance for LLM Agents

The `CLAUDE.md` file in the repository root provides specific instructions and context for LLM agents, particularly when assisting users with the `claude-hud` plugin. This file acts as a structured prompt, guiding the agent through common tasks like installation and configuration.

### Agent Workflow (`<agent_workflow>`)

The `CLAUDE.md` defines a step-by-step workflow for LLM agents to follow when helping users install or work with Claude HUD [[CLAUDE.README.md:37-98]()].

```mermaid
graph TD
    A[Start: User needs Claude HUD help] --> B{Check Claude Code Version >= 1.0.80?}
    B -- No --> C[Direct user to claude.ai/code]
    B -- Yes --> D[Add Marketplace: /plugin marketplace add jarrodwatts/claude-hud]
    D --> E[Install Plugin: /plugin install claude-hud]
    E --> F[Reload Plugins: /reload-plugins]
    F --> G[Configure Statusline: /claude-hud:setup]
    G --> H[Inform User: Installation complete, HUD appears after next message]
    H --> I{Ask to Star Repo?}
    I -- Yes --> J[Star Repo: gh repo star jarrodwatts/claude-hud]
    I -- No --> K[End]
    J --> K
```

**Diagram: LLM Agent Installation Workflow from CLAUDE.md**

This workflow ensures that agents provide consistent and correct guidance, covering prerequisites, installation steps, and post-installation information.

**Sources:** [CLAUDE.README.md:37-98]()

### Plugin Metadata and Architecture (`<plugin>`, `<requirements>`, `<architecture>`, `<file_structure>`)

The `CLAUDE.md` also includes structured metadata about the `claude-hud` plugin, which is crucial for LLM agents to understand its technical details and assist with debugging or development.

#### Plugin Details

-   **Name**: Claude HUD [[CLAUDE.README.md:107]()].
-   **Description**: Real-time statusline showing context usage, active tools, running agents, and todo progress [[CLAUDE.README.md:108]()].
-   **Repository**: `github.com/jarrodwatts/claude-hud` [[CLAUDE.README.md:109]()].
-   **License**: MIT [[CLAUDE.README.md:110]()].

#### Requirements

-   **Runtime**: Node.js 18+ or Bun [[CLAUDE.README.md:114]()].
-   **Claude Code**: v1.0.80 or later [[CLAUDE.README.md:115]()].
-   **Build**: TypeScript 5, ES2022 target, NodeNext modules [[CLAUDE.README.md:116]()].

#### Architecture Overview

The `CLAUDE.md` describes the plugin's invocation, data flow, and rendering process [[CLAUDE.README.md:119-132]()].

```mermaid
graph LR
    CC[Claude Code] -->|Invokes plugin| P[claude-hud Plugin]
    P -->|Reads JSON from stdin| StdinData[Stdin JSON Data]
    P -->|Parses JSONL from transcript_path| TranscriptData[Transcript JSONL Data]
    P -->|Reads config files| ConfigData[Config Files Data]
    StdinData --> RenderContext[RenderContext]
    TranscriptData --> RenderContext
    ConfigData --> RenderContext
    RenderContext --> R[Renderer]
    R -->|Outputs lines to stdout| CC
    CC -->|Displays statusline| User[User]
```

**Diagram: Claude HUD Data Flow (as described in CLAUDE.md)**

This diagram illustrates the core data flow: Claude Code invokes the plugin, which gathers data from stdin, transcript files, and configuration files, aggregates it into a `RenderContext`, renders the output, and sends it back to Claude Code for display.

**Sources:** [CLAUDE.README.md:119-132]()

#### Data Sources

The `CLAUDE.md` explicitly lists the data sources used by the plugin:

-   **Stdin JSON**: Native, accurate data from Claude Code, including model name, token usage, context window size, rate limits, transcript path, and current working directory [[CLAUDE.README.md:135-145]()].
-   **Transcript JSONL**: Parsed from the session transcript file, extracting tool usage, agent tasks, and todo items [[CLAUDE.README.md:147-153]()].
-   **Config Files**: Read from Claude configuration, including MCP servers, hooks, and rules from `~/.claude/settings.json` and `CLAUDE.md` files [[CLAUDE.README.md:155-159]()].

**Sources:** [CLAUDE.README.md:135-159]()

#### File Structure

A detailed file structure is provided, outlining the purpose of key files and directories within the `src/` folder [[CLAUDE.README.md:163-197]()]. This helps agents quickly locate relevant code for understanding or modification.

**Sources:** [CLAUDE.README.md:163-197]()

### Plugin Configuration

The `CLAUDE.md` also clarifies how the plugin is configured:

-   The plugin manifest is in `.claude-plugin/plugin.json` and contains metadata only [[CLAUDE.README.md:135]()].
-   `statusLine` configuration is added to the user's `~/.claude/settings.json` via the `/claude-hud:setup` command [[CLAUDE.README.md:137]()].
-   The setup command adds an auto-updating command to ensure the latest installed version is used at runtime [[CLAUDE.README.md:139]()].

**Sources:** [CLAUDE.README.md:135-142]()

---

## Plugin Installation and Setup (`/claude-hud:setup`)

The `claude-hud` plugin provides a dedicated setup command, `/claude-hud:setup`, to guide users through the installation and configuration process. This command is designed to be robust, handling various operating systems and potential "ghost installations."

### Ghost Installation Detection and Cleanup

Before proceeding with setup, the `/claude-hud:setup` command includes logic to detect and offer cleanup for inconsistent plugin states, known as "ghost installations" [[commands/setup.md:8-45]()]. This can occur if previous installations were interrupted.

```mermaid
graph TD
    A[Start Setup] --> B{Detect Ghost Installation?}
    B -- YES --> C{Cache Exists?}
    C -- YES --> D{Registry Exists?}
    D -- YES --> E[Normal Install (may be broken)]
    D -- NO --> F[Ghost Install: Cache orphaned]
    C -- NO --> G{Registry Exists?}
    G -- YES --> H[Ghost Install: Registry stale]
    G -- NO --> I[Not Installed]
    B -- NO --> I
    
    I --> J{Temp Files Exist?}
    J -- YES --> K[Cleanup Temp Files]
    J -- NO --> L[Proceed to Step 1]

    F --> M[Cleanup Cache]
    H --> N[Cleanup Registry]
    E --> L

    M --> O[Ask User to Confirm Reset]
    N --> O
    K --> O
    O -- YES --> P[Perform Cleanup Commands]
    O -- NO --> Q[Abort Setup / Manual Intervention]
    P --> R[Instruct User to Reinstall and Reload]
    R --> End[End Setup]
    L --> S[Detect Platform, Shell, Runtime]
    S --> End
```

**Diagram: Ghost Installation Detection and Cleanup Flow**

Cleanup commands are provided for both macOS/Linux (Bash) [[commands/setup.md:51-64]()] and Windows (PowerShell) [[commands/setup.md:67-78]()]. Users are warned if resetting the registry would remove all plugins.

**Sources:** [commands/setup.md:8-78]()

### Cross-Device Filesystem Check (Linux)

On Linux, the setup process includes a check for `EXDEV: cross-device link not permitted` errors, which can occur if `/tmp` and the user's home directory are on different filesystems [[commands/setup.md:83-89]()]. A workaround is provided for older Claude Code versions [[commands/setup.md:90-92]()].

**Sources:** [commands/setup.md:83-92]()

### Platform, Shell, and Runtime Detection

The setup command intelligently detects the operating system, shell, and available JavaScript runtime (Bun or Node.js) to generate the correct statusline command [[commands/setup.md:96-144]()].

| Platform | Shell | OSTYPE | Command Format |
|----------|-------|--------|----------------|
| `darwin` | any | any | bash (macOS instructions) |
| `linux` | any | any | bash (Linux instructions) |
| `win32` | `bash` | any | bash — Windows + Git Bash instructions |
| `win32` | `powershell`, `pwsh`, or `cmd` | `msys` or `cygwin` | bash — Windows + Git Bash instructions |
| `win32` | `powershell`, `pwsh`, or `cmd` | other / empty | PowerShell — Windows + PowerShell instructions |

The detection prioritizes `bun` on macOS/Linux for performance, falling back to `node` [[commands/setup.md:125-127]()]. On Windows, `node` is required [[commands/setup.md:128-130]()]. If no runtime is found, the user is instructed on how to install it [[commands/setup.md:133-144]()].

**Sources:** [commands/setup.md:96-144]()

---

# Page: Repository and Build Layout

# Repository and Build Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [RELEASING.md](RELEASING.md)
- [dist/index.d.ts](dist/index.d.ts)
- [dist/index.d.ts.map](dist/index.d.ts.map)
- [dist/index.js](dist/index.js)
- [dist/index.js.map](dist/index.js.map)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/clean-dist.mjs](scripts/clean-dist.mjs)
- [tests/build-output.test.js](tests/build-output.test.js)

</details>



This page documents the repository structure of `claude-hud`, explaining the purpose of each directory and key files. The codebase maintains a clear separation between source code (`src/`), compiled output (`dist/`), and configuration files.

## Repository Layout

The repository follows a standard TypeScript project structure with special considerations for Claude Code plugin distribution. The `dist/` directory is gitignored by default but is force-committed by CI to ensure the plugin is ready for execution upon installation.

```mermaid
graph TB
    subgraph "Root Directory"
        PackageJSON["package.json<br/>Project metadata & scripts"]
        TSConfig["tsconfig.json<br/>TypeScript compiler config"]
        GitIgnore[".gitignore<br/>Excluded from git"]
        PackageLock["package-lock.json<br/>Dependency lock"]
        Changelog["CHANGELOG.md<br/>Version history"]
        ScriptsDir["scripts/<br/>Build & utility scripts"]
    end
    
    subgraph "Source Code: src/"
        SrcIndex["index.ts<br/>Main entry point"]
        SrcStdin["stdin.ts<br/>Stdin parser"]
        SrcTranscript["transcript.ts<br/>Transcript parser"]
        SrcConfig["config-reader.ts<br/>Config counter"]
        SrcRender["render/index.ts<br/>Rendering coordinator"]
        SrcI18n["i18n/index.ts<br/>Localization engine"]
        SrcEffort["effort.ts<br/>Effort level resolver"]
    end
    
    subgraph "Compiled Output: dist/"
        DistIndex["index.js<br/>Executable entry point"]
        DistMaps["index.js.map<br/>Source maps"]
        DistTypes["index.d.ts<br/>Type declarations"]
    end
    
    subgraph "Plugin Metadata: .claude-plugin/"
        PluginJSON["plugin.json<br/>Plugin config"]
        MarketJSON["marketplace.json<br/>Marketplace metadata"]
        Commands["commands/*.md<br/>Plugin commands"]
    end
    
    TSConfig --> SrcIndex
    SrcIndex --> DistIndex
    PackageJSON -->|"Build Script"| DistIndex
    PluginJSON -->|"Main Entry"| DistIndex
    ScriptsDir -->|"clean-dist.mjs"| DistIndex
```

Sources: [.gitignore:1-59](), [package.json:1-37](), [.claude-plugin/plugin.json:1-17](), [dist/index.js:1-151]()

---

## Source Directory (`src/`)

The `src/` directory contains all TypeScript source code. In the compiled `dist/` directory, these files are transformed into ES modules.

| File | Purpose | Key Exports |
|------|---------|-------------|
| `index.ts` | Orchestrates the lifecycle: reads stdin, parses transcripts, and calls render. | `main()`, `isHudDisabled()`, `resolveVcsStatus()` |
| `stdin.ts` | Parses JSON input from Claude Code including model and context data. | `readStdin()`, `getUsageFromStdin()` |
| `transcript.ts` | Processes JSONL transcript files for tool/agent activity. | `parseTranscript()` |
| `config-reader.ts`| Scans directories for `CLAUDE.md`, rules, and MCP servers. | `countConfigs()` |
| `i18n/index.ts` | Handles multi-language support (English/Chinese). | `setLanguage()`, `t()` |
| `effort.ts` | Maps Claude Code effort levels to display symbols. | `resolveEffortLevel()` |
| `memory.ts` | Fetches system RAM usage for the expanded HUD layout. | `getMemoryUsage()` |
| `git.ts` | Retrieves Git repository status. | `getGitStatus()` |
| `jj.ts` | Retrieves Jujutsu repository status. | `getJjStatus()`, `isJjRepo()` |
| `config.ts` | Loads and validates HUD configuration. | `loadConfig()` |
| `extra-cmd.ts` | Parses and runs custom external commands. | `parseExtraCmdArg()`, `runExtraCmd()` |
| `version.ts` | Detects Claude Code version. | `getClaudeCodeVersion()` |
| `auth.ts` | Reads authentication information. | `readAuthInfo()` |
| `context-cache.ts` | Applies context window fallbacks. | `applyContextWindowFallback()` |
| `external-usage.ts` | Manages external usage snapshots. | `getUsageFromExternalSnapshot()`, `writeExternalUsageSnapshot()` |

### Data Flow Pipeline

The following diagram maps the logical data flow from the entry point `main` to the final output.

```mermaid
graph TD
    A["main() (dist/index.js)"] --> B{Is HUD Disabled?}
    B -- "Yes" --> C["Return (print nothing)"]
    B -- "No" --> D["readStdin()"]
    D --> E["parseTranscript()"]
    E --> F["applyContextWindowFallback()"]
    F --> G["countConfigs()"]
    G --> H["loadConfig()"]
    H --> I["setLanguage()"]
    I --> J["resolveVcsStatus()"]
    J --> K["getUsageFromStdin()"]
    K --> L["writeExternalUsageSnapshot()"]
    L --> M["getUsageFromExternalSnapshot()"]
    M --> N["parseExtraCmdArg()"]
    N --> O["runExtraCmd()"]
    O --> P["formatSessionDuration()"]
    P --> Q["getClaudeCodeVersion()"]
    Q --> R["resolveEffortLevel()"]
    R --> S["getMemoryUsage()"]
    S --> T["readAuthInfo()"]
    T --> U["render()"]
    U --> V["console.log() (HUD Output)"]

    subgraph Dependencies
        D["readStdin (stdin.js)"]
        E["parseTranscript (transcript.js)"]
        F["applyContextWindowFallback (context-cache.js)"]
        G["countConfigs (config-reader.js)"]
        H["loadConfig (config.js)"]
        I["setLanguage (i18n/index.js)"]
        J["resolveVcsStatus (index.js)"]
        K["getUsageFromStdin (stdin.js)"]
        L["writeExternalUsageSnapshot (external-usage.js)"]
        M["getUsageFromExternalSnapshot (external-usage.js)"]
        N["parseExtraCmdArg (extra-cmd.js)"]
        O["runExtraCmd (extra-cmd.js)"]
        P["formatSessionDuration (index.js)"]
        Q["getClaudeCodeVersion (version.js)"]
        R["resolveEffortLevel (effort.js)"]
        S["getMemoryUsage (memory.js)"]
        T["readAuthInfo (auth.js)"]
        U["render (render/index.js)"]
    end
```

Sources: [dist/index.js:1-151](), [dist/index.d.ts:1-52]()

---

## Distribution Directory (`dist/`)

The `dist/` directory contains the compiled JavaScript output, type definitions, and source maps. While `dist/` is listed in `.gitignore` [ .gitignore:7 ](), it is force-added to the repository to allow the plugin to be executed by Claude Code without requiring a local build step by the user.

### Build Artifacts

| Artifact | Source | Role |
|----------|--------|------|
| `index.js` | `src/index.ts` | The primary entry point executed by Node.js. It handles the `main()` loop and CLI execution check [dist/index.js:50-90](). |
| `index.d.ts` | `src/index.ts` | Type declarations for the main module, defining `MainDeps` and other interfaces [dist/index.d.ts:17-37](). |
| `index.js.map` | N/A | Source map used for debugging compiled code back to TypeScript [dist/index.js.map:1](). |

The build process ensures that every compiled artifact in `dist/` has a corresponding TypeScript source file in `src/`. This is verified by the `tests/build-output.test.js` test suite [tests/build-output.test.js:18-30](). The `scripts/clean-dist.mjs` script is executed before each build to remove old artifacts, preventing removed modules from remaining in release packages [package.json:15]().

Sources: [package.json:6-8](), [dist/index.js:50-90](), [dist/index.d.ts:1-52](), [dist/index.js.map:1](), [tests/build-output.test.js:18-30](), [package.json:15]()

---

## Plugin Configuration (`.claude-plugin/`)

This directory contains the metadata required for integration with the Claude Code ecosystem.

*   **`plugin.json`**: Defines the plugin name, version, and the internal commands (`./commands/setup.md`, `./commands/configure.md`) available to the user [.claude-plugin/plugin.json:1-17]().
*   **`marketplace.json`**: Contains metadata for the Claude Code marketplace, including descriptions, categories, and tags [.claude-plugin/marketplace.json:1-20]().
*   **`commands/`**: Contains Markdown files that define the logic and instructions for the plugin's custom commands [.claude-plugin/plugin.json:9-12]().

Sources: [.claude-plugin/plugin.json:1-17](), [.claude-plugin/marketplace.json:1-20]()

---

## Configuration & Scripts

### `package.json` Scripts
The project uses standard `npm` scripts for the development lifecycle:
*   `build`: Executes `node scripts/clean-dist.mjs && tsc` to clean the `dist/` directory and then compile TypeScript source to `dist/` [package.json:15]().
*   `dev`: Runs `tsc --watch` for continuous compilation during development [package.json:16]().
*   `test`: Compiles the project and runs the Node.js native test runner [package.json:17]().
*   `test:coverage`: Compiles the project and runs tests with `c8` for code coverage reporting [package.json:18]().
*   `test:update-snapshots`: Runs tests with `UPDATE_SNAPSHOTS=1` to update test snapshots [package.json:19]().
*   `test:stdin`: A utility script to test HUD rendering by piping a mock JSON object into the compiled `dist/index.js` [package.json:20]().

### Versioning
Versions are synchronized across `package.json`, `.claude-plugin/plugin.json`, and `.claude-plugin/marketplace.json`. The `CHANGELOG.md` tracks all notable changes, such as the addition of `display.showDailyCost` in an unreleased version [CHANGELOG.md:7-8]() and the `0.8.0` release which introduced per-config-directory overrides and security bounds [CHANGELOG.md:19-27](). The `RELEASING.md` document outlines the checklist for updating these versions and publishing a new release [RELEASING.md:7-13]().

Sources: [package.json:14-20](), [CHANGELOG.md:1-124](), [RELEASING.md:7-13](), [.claude-plugin/plugin.json:4](), [.claude-plugin/marketplace.json:9]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [commands/configure.md](commands/configure.md)
- [dist/config.d.ts](dist/config.d.ts)
- [dist/config.d.ts.map](dist/config.d.ts.map)
- [dist/config.js](dist/config.js)
- [dist/config.js.map](dist/config.js.map)
- [src/config.ts](src/config.ts)
- [src/transcript.ts](src/transcript.ts)
- [src/types.ts](src/types.ts)
- [tests/config.test.js](tests/config.test.js)
- [tests/core.test.js](tests/core.test.js)
- [tests/render.test.js](tests/render.test.js)

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts used within the `claude-hud` project.

## Core Concepts

### RenderContext
The `RenderContext` is the central data structure that aggregates all information required to render the HUD. It is passed to every line renderer and contains data from stdin, parsed transcripts, git status, and user configuration.

*   **Implementation**: Defined as an interface in `src/types.ts`.
*   **Data Flow**: The `RenderContext` is populated in `src/index.ts` by calling various data gatherers (e.g., `parseTranscript`, `getUsageFromStdin`, `countConfigs`) and then passed to the `render` function.
*   **Key Fields**:
    *   `stdin`: Raw and parsed data from Claude Code's stdin.
    *   `transcript`: Data extracted from the `.jsonl` session transcript.
    *   `config`: The merged `HudConfig` object.

**Sources**: [src/types.ts:1-1]() | [tests/render.test.js:46-90]()

### Autocompact Buffer
A safety margin applied to the context window percentage. Claude Code periodically "compacts" the conversation to stay within token limits. The HUD calculates a "buffered" percentage to warn users before they hit the limit, rather than just showing the current raw usage.

*   **Logic**: It scales a buffer based on raw usage. If usage is below 5%, no buffer is applied. As usage approaches 50%, it scales up to a full buffer (calculated as 16.5% of the total window by default). [tests/core.test.js:66-81]()
*   **Functions**: `getBufferedPercent` and `getContextPercent` in `src/stdin.js`. [tests/core.test.js:43-47]()
*   **Configuration**: Can be toggled via `display.autocompactBuffer` in `HudConfig`. [src/config.ts:114]()

**Sources**: [src/config.ts:114]() | [tests/core.test.js:43-47]() | [tests/core.test.js:66-81]()

### Transcript Parsing
The process of reading the Claude Code session transcript (a `.jsonl` file) to extract real-time activity like tool usage, subagent status, and todo progress.

*   **Implementation**: `src/transcript.ts`. [src/transcript.ts:1-1]()
*   **Caching**: To ensure the HUD updates every ~300ms without lag, the parser uses a JSON cache located in the `transcript-cache` directory. It only re-parses the file if the `mtimeMs` or `size` of the transcript has changed. [src/transcript.ts:126-131]()
*   **Entities**:
    *   `ToolEntry`: Represents a tool call (e.g., `ls`, `grep`). [src/types.ts:68-75]()
    *   `AgentEntry`: Represents a subagent (e.g., `explorer`, `researcher`). [src/types.ts:77-86]()
    *   `TodoItem`: Represents a task parsed from the transcript. [src/types.ts:88-91]()

**Sources**: [src/transcript.ts:1-1]() | [src/transcript.ts:126-131]() | [src/types.ts:68-75]() | [src/types.ts:77-86]() | [src/types.ts:88-91]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **HUD Element** | A distinct piece of information displayed in the HUD, such as `project`, `context`, `usage`, `tools`, `agents`, etc. | [src/config.ts:55-68]() |
| **Merge Group** | A configuration option that allows multiple HUD elements to be displayed on the same line in `expanded` layout, saving vertical space. | [src/config.ts:144-146]() |
| **Prompt-Cache Clock** | A visual indicator in the HUD showing the remaining time until the current prompt cache expires, based on the detected TTL from the transcript. | [src/types.ts:173-177]() |
| **Ultracode** | A special mode of operation for Claude Code, indicating a higher reasoning effort level. The HUD can detect and display when Ultracode is active. | [src/types.ts:191-192]() |
| **Sidechain** | Refers to subagent conversations that are interleaved into the main session's transcript but belong to a separate conversation with its own prompt cache. | [src/transcript.ts:30-33]() |
| **Scoped Windows** | Model-specific weekly usage quotas (e.g., for Fable models) reported by Claude Code, distinct from the general 5-hour and 7-day rate limits. | [src/types.ts:99-108]() |
| **Ghost Install** | A scenario where the plugin is installed but not properly wired into the statusline, resulting in no visible HUD. This is typically resolved by running `/claude-hud:setup`. | [README.md:61-65]() |
| **MCP** | Model Context Protocol. The HUD counts active MCP servers connected to the session. | [src/transcript.ts:134]() |
| **JSONL** | JSON Lines. The format used by Claude Code for session transcripts. | [src/transcript.ts:33]() |
| **Statusline API** | The native Claude Code interface that `claude-hud` hooks into to display output. | [README.md:113-116]() |
| **Prompt Cache** | Tokens that are cached by the provider to reduce latency and cost. | [src/config.ts:105-106]() |
| **Effort Level** | A feature in some models (like Claude 3.7 Sonnet) indicating reasoning depth. | [src/config.ts:40-41]() |

---

## System Architecture Diagrams

### Data Entity Mapping
This diagram bridges the gap between natural language concepts and the specific TypeScript entities used in the code.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Context Usage"]
        B["Active Tools"]
        C["Subagents"]
        D["Git Status"]
        E["Prompt Cache TTL"]
        F["Model-scoped Usage Windows"]
        G["Ultracode Status"]
    end

    subgraph "Code Entity Space"
        A1["getContextPercent() / getBufferedPercent()"]
        B1["ToolEntry (src/types.ts)"]
        C1["AgentEntry (src/types.ts)"]
        D1["GitStatus (src/types.ts)"]
        E1["promptCacheTtlSeconds (src/types.ts)"]
        F1["ScopedUsageWindow[] (src/types.ts)"]
        G1["ultracodeActive (src/types.ts)"]

        A2["src/stdin.js"]
        B2["src/transcript.ts"]
        C2["src/transcript.ts"]
        D2["src/git.ts"]
        E2["src/transcript.ts"]
        F2["src/stdin.js"]
        G2["src/transcript.ts"]
    end

    A --- A1
    A1 -.-> A2
    B --- B1
    B1 -.-> B2
    C --- C1
    C1 -.-> C2
    D --- D1
    D1 -.-> D2
    E --- E1
    E1 -.-> E2
    F --- F1
    F1 -.-> F2
    G --- G1
    G1 -.-> G2
```
**Sources**: [src/stdin.js:10-20]() | [src/types.ts:68-75]() | [src/types.ts:77-86]() | [src/types.ts:2-2]() | [src/types.ts:173-177]() | [src/types.ts:99-108]() | [src/types.ts:191-192]() | [src/transcript.ts:1-1]()

### Rendering Pipeline
The flow of data from raw inputs to the final ANSI-formatted string displayed in the terminal.

```mermaid
sequenceDiagram
    participant CC as "Claude Code"
    participant S as "Stdin Stream"
    participant T as "Transcript File (.jsonl)"
    participant CR as "Config Reader (src/config.ts)"
    participant TR as "Transcript Parser (src/transcript.ts)"
    participant GR as "Git Runner (src/git.ts)"
    participant RC as "RenderContext (src/types.ts)"
    participant R as "Renderer (src/render/index.ts)"
    participant O as "Stdout (Terminal)"

    CC -->> S: JSON data (model, context, usage)
    CC -->> T: JSONL data (tools, agents, todos, events)
    S -->> RC: StdinData
    T -->> TR: Read & Parse
    TR -->> RC: TranscriptData
    CR -->> RC: HudConfig
    GR -->> RC: GitStatus

    RC -->> R: RenderContext object
    R -->> R: renderSessionLine()
    R -->> R: renderToolsLine()
    R -->> R: renderAgentsLine()
    R -->> R: renderTodosLine()
    R -->> O: ANSI-formatted HUD lines
```
**Sources**: [README.md:113-116]() | [tests/render.test.js:46-90]() | [src/render/session-line.ts:1-1]() | [src/config.ts:1-1]() | [src/transcript.ts:1-1]() | [src/types.ts:1-1]()

---

## Configuration & Layout Terms

### Compact vs. Expanded Layout
*   **Compact**: A single-line HUD representation, primarily rendered via `renderSessionLine`. It packs model, context bar, project path, and usage into one line. [src/config.ts:15]()
*   **Expanded**: A multi-line representation where different elements (tools, agents, todos) occupy their own lines. The order is determined by `elementOrder` in the config. [src/config.ts:15]()

**Sources**: [src/config.ts:15]() | [README.md:96-102]() | [README.md:165-166]()

### Merge Groups
In `expanded` mode, certain elements can be grouped together on a single line to save vertical space. By default, `context` and `usage` are merged.

*   **Config**: `display.mergeGroups`. [src/config.ts:212]()
*   **Default**: `[['context', 'usage']]`. [src/config.ts:27-29]()

**Sources**: [src/config.ts:27-29]() | [src/config.ts:212]()