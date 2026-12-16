<!-- source: DeepWiki mcp.deepwiki.com · repo sirmalloc/ccstatusline · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bun.lock](bun.lock)
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- [docs/USAGE.md](docs/USAGE.md)
- [package.json](package.json)
- [screenshots/powerline-flex.png](screenshots/powerline-flex.png)
- [src/utils/__tests__/claude-settings.test.ts](src/utils/__tests__/claude-settings.test.ts)
- [src/utils/__tests__/global-command-resolution.test.ts](src/utils/__tests__/global-command-resolution.test.ts)
- [src/utils/__tests__/global-package-manager.test.ts](src/utils/__tests__/global-package-manager.test.ts)
- [src/utils/__tests__/update-checker.test.ts](src/utils/__tests__/update-checker.test.ts)
- [src/utils/claude-settings.ts](src/utils/claude-settings.ts)
- [src/utils/global-command-resolution.ts](src/utils/global-command-resolution.ts)
- [src/utils/global-package-manager.ts](src/utils/global-package-manager.ts)
- [src/utils/package-manager-executable.ts](src/utils/package-manager-executable.ts)
- [src/utils/update-checker.ts](src/utils/update-checker.ts)
- [tsconfig.json](tsconfig.json)

</details>



This document provides an overview of `ccstatusline` installation, basic setup, and initial configuration workflow. It covers the fundamental concepts needed to understand how `ccstatusline` integrates with Claude Code CLI and the basic steps to get started.

For detailed installation procedures and configuration file setup, see [Installation and Setup](#2.1). For comprehensive guidance on using the interactive configuration interface, see [Using the TUI Configuration](#2.2).

## Overview

`ccstatusline` is a highly customizable status line formatter designed to integrate with Claude Code CLI. It operates in three distinct modes [docs/USAGE.md:9-14]():

- **Interactive mode (TUI)**: Launches when there is no stdin input, providing a React/Ink interface for customizing status line appearance and behavior [docs/USAGE.md:11]().
- **Piped mode (renderer)**: Parses Claude Code status JSON from stdin and prints formatted status lines [docs/USAGE.md:12]().
- **Version mode**: Prints the installed package version and exits when passed `--version` [docs/USAGE.md:13]().

The system uses a widget-based architecture where each status line element (model name, git branch, token usage, etc.) is implemented as a pluggable widget. Users configure these widgets through the TUI, which persists settings to `~/.config/ccstatusline/settings.json` [docs/DEVELOPMENT.md:51]().

## Quick Start Workflow

The typical getting started process follows these steps:

1. **Launch Configuration TUI**: Run `npx -y ccstatusline@latest` or `bun run start` (if developing locally) [src/utils/claude-settings.ts:29-30](), [docs/DEVELOPMENT.md:28]().
2. **Configure Status Lines**: Use the interactive interface to select widgets and customize appearance.
3. **Install to Claude Code**: Use the TUI's "Manage Installation" menu to update Claude Code's `settings.json` [src/utils/claude-settings.ts:204-212]().
4. **Test Integration**: Start a Claude Code session to see the custom status line in action [docs/USAGE.md:7]().

## Integration Architecture

**Claude Code CLI Integration Overview**

```mermaid
graph TB
    subgraph "User Environment"
        ["Terminal Session"]
        ["claude CLI"]
    end
    
    subgraph "ccstatusline System"
        MainEntry["src/ccstatusline.ts"]
        TUIMode["runTUI()"]
        RenderMode["renderMultipleLines()"]
    end
    
    subgraph "Configuration Files"
        ClaudeSettings["getClaudeSettingsPath()"]
        StatusSettings["getConfigPath()"]
        ClaudeAccount["getClaudeJsonPath()"]
    end
    
    subgraph "Data Sources"
        TranscriptPath["JSONL Transcript Files"]
        GitRepo["Git CLI (gh/glab)"]
        ClaudeStatus["status.claude.com"]
    end
    
    ["Terminal Session"] --> ["claude CLI"]
    ["claude CLI"] --> MainEntry
    MainEntry --> TUIMode
    MainEntry --> RenderMode
    
    TUIMode --> ClaudeSettings
    TUIMode --> StatusSettings
    
    RenderMode --> StatusSettings
    RenderMode --> TranscriptPath
    RenderMode --> GitRepo
    RenderMode --> ClaudeStatus
    RenderMode --> ClaudeAccount
    
    ["claude CLI"] --> TranscriptPath
```

This diagram shows how `ccstatusline` integrates with Claude Code CLI. The application determines the execution mode based on whether `process.stdin.isTTY` is true [docs/USAGE.md:11-12](). It respects the `CLAUDE_CONFIG_DIR` environment variable when locating Claude settings via `getClaudeConfigDir()` [src/utils/claude-settings.ts:91-117]().

Sources: [src/utils/claude-settings.ts:91-141](), [docs/USAGE.md:9-14](), [docs/DEVELOPMENT.md:51-59]()

## Data Flow and Processing Pipeline

**Status Line Generation Data Flow**

```mermaid
graph LR
    subgraph "Claude Code CLI"
        ClaudeJSON["Status JSON (stdin)"]
        TranscriptFiles["JSONL Transcripts"]
    end
    
    subgraph "ccstatusline Core"
        readStdin["readStdin()"]
        loadSettings["loadSettings()"]
        renderLines["renderMultipleLines()"]
    end
    
    subgraph "Data Enrichment"
        getTranscript["getTranscriptAnalysis()"]
        getGitStatus["Git Cache (git-*.json)"]
        getUsage["Usage API Cache (usage.json)"]
    end
    
    subgraph "Widget System"
        WidgetItem["WidgetItem Config"]
        RenderContext["RenderContext"]
        renderWidget["Widget.render()"]
    end
    
    subgraph "Output"
        FormattedOutput["ANSI Formatted String"]
    end
    
    ClaudeJSON --> readStdin
    readStdin --> renderLines
    renderLines --> loadSettings
    
    TranscriptFiles --> getTranscript
    getTranscript --> RenderContext
    getGitStatus --> RenderContext
    getUsage --> RenderContext
    
    loadSettings --> WidgetItem
    RenderContext --> renderWidget
    WidgetItem --> renderWidget
    
    renderWidget --> FormattedOutput
    FormattedOutput --> ["console.log()"]
```

The data flow begins when Claude Code pipes JSON status data to `ccstatusline`. The system loads user settings and generates a `RenderContext`. Widgets then use specialized utilities to extract metrics. For example, token and session metrics are extracted by streaming JSONL transcripts via `getTranscriptAnalysis()` to avoid loading large files into memory [docs/DEVELOPMENT.md:71]().

Sources: [docs/DEVELOPMENT.md:69-80](), [src/utils/claude-settings.ts:164-182](), [docs/USAGE.md:50-55]()

## Configuration and Execution Modes

`ccstatusline` determines its execution mode through stdin detection:

| Condition | Mode | Entry Point | Purpose |
|-----------|------|-------------|---------|
| `!process.stdin.isTTY` | Rendering | `renderMultipleLines()` | Process JSON input and output formatted status lines [docs/USAGE.md:12]() |
| `process.stdin.isTTY` | Configuration | `runTUI()` | Launch interactive React/Ink configuration interface [docs/USAGE.md:11]() |
| `--version` flag | Version | `ccstatusline --version` | Prints the installed package version and exits [docs/USAGE.md:13]() |

The TUI allows users to choose between `auto-npx`, `auto-bunx`, and `global` command modes for the status line integration [src/utils/claude-settings.ts:44-50]().

Sources: [docs/USAGE.md:9-14](), [src/utils/claude-settings.ts:29-42](), [docs/DEVELOPMENT.md:24-47]()

## Widget System Overview

`ccstatusline` uses a modular widget architecture where each status line element is implemented as an independent class:

**Core Widget Categories**

| Category | Examples | Data Sources |
|----------|----------|--------------|
| **Claude & Session** | `Model`, `Claude Status`, `Thinking Effort` | Claude Code JSON / `status.claude.com` [docs/USAGE.md:30-37]() |
| **Git Integration** | `Git Branch`, `Git PR`, `Git CI Status` | `gh` or `glab` CLIs / Disk Cache [docs/USAGE.md:40-47]() |
| **Tokens & Usage** | `Tokens Total`, `Cache Hit Rate`, `Context Bar` | JSONL Transcripts / Usage API [docs/USAGE.md:51-55]() |
| **Environment** | `Sandbox Status`, `Voice Status` | Claude Settings / System hooks [docs/USAGE.md:33-35]() |

Each widget can be customized with colors, labels, or conditional hiding logic (e.g., hide if zero or clean) [README.md:52-59]().

Sources: [docs/USAGE.md:26-55](), [README.md:48-87](), [docs/DEVELOPMENT.md:69-80]()

## Next Steps

1. **[Installation and Setup](#2.1)** — Follow the detailed guide for version pinning, package manager selection, and Windows-specific instructions.
2. **[Using the TUI Configuration](#2.2)** — Learn to navigate the interactive editor to customize widgets, colors, and layout (including Powerline flex mode).
3. **[Architecture Overview](#3)** — For developers looking to extend the system or add new widgets, see the high-level system architecture.

Sources: [README.md:33-45](), [docs/DEVELOPMENT.md:1-47]()

---

