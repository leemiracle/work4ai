# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bun.lock](bun.lock)
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- [docs/USAGE.md](docs/USAGE.md)
- [package.json](package.json)
- [remotion/index.ts](remotion/index.ts)
- [remotion/root.tsx](remotion/root.tsx)
- [remotion/tuiDemo.tsx](remotion/tuiDemo.tsx)
- [screenshots/demo.gif](screenshots/demo.gif)
- [screenshots/powerline-flex.png](screenshots/powerline-flex.png)
- [src/ccstatusline.ts](src/ccstatusline.ts)
- [src/types/RenderContext.ts](src/types/RenderContext.ts)
- [src/utils/__tests__/renderer-separator-collapse.test.ts](src/utils/__tests__/renderer-separator-collapse.test.ts)
- [src/utils/renderer.ts](src/utils/renderer.ts)
- [tsconfig.json](tsconfig.json)

</details>



This document provides a comprehensive introduction to `ccstatusline`, explaining its purpose, architecture, and integration with Claude Code CLI. It covers the high-level system design, core components, and data flow that enable customizable status line formatting in terminal environments.

## What is ccstatusline

`ccstatusline` is a highly customizable status line formatter designed specifically for Claude Code CLI. It transforms the default status line into a rich, informative display showing real-time metrics such as model information, git repository status, token usage, session duration, and service health [README.md:12-16]().

The system operates as a Bun/Node.js-based command-line tool that integrates with Claude Code CLI through its status line hook mechanism [src/ccstatusline.ts:1-43](). When Claude Code generates status information, it passes JSON data to `ccstatusline`, which processes this data through a widget-based architecture to produce formatted output for terminal display [src/ccstatusline.ts:92-180]().

**Core Capabilities:**
- **Widget-based Architecture**: Modular components for different data types (Git, Tokens, Usage, Claude Status) and display formats [docs/USAGE.md:26-55]().
- **Interactive Configuration**: React/Ink-based TUI for real-time customization, including color and layout editing [src/ccstatusline.ts:4]().
- **Multi-line Support**: Support for multiple independent status lines with different configurations [src/ccstatusline.ts:102-103]().
- **Powerline Integration**: Support for Powerline fonts, themes, and arrow-based separators with a dedicated "flex mode" for layout [src/utils/renderer.ts:129-181]().
- **External Data Sources**: Integration with git repositories, JSONL transcripts, Anthropic service status, and shell commands [src/ccstatusline.ts:124-153]().

Sources: [package.json:1-13](), [README.md:12-30](), [src/ccstatusline.ts:1-180](), [docs/USAGE.md:26-55]()

## Problem Statement and Integration Model

`ccstatusline` addresses the limitation of Claude Code CLI's basic status line by providing an extensible framework for displaying contextual information during coding sessions. The default Claude Code status line shows minimal information, but development workflows often require visibility into multiple data sources simultaneously.

The integration model follows Claude Code's status line hook pattern:

```mermaid
graph LR
    subgraph "Claude_Code_CLI_Environment"
        [ClaudeCode] --> [StatusHook]
        [StatusHook] -- "spawns" --> [EntryPoint]
        [ClaudeCode] -- "stdin JSON" --> [JSONData]
    end
    
    subgraph "ccstatusline_Process"
        [EntryPoint] -- "src/ccstatusline.ts" --> [MainEntry]
        [MainEntry] -- "isTTY? No" --> [CLIMode]
        [MainEntry] -- "isTTY? Yes" --> [TUIMode]
    end
    
    subgraph "Terminal_Output"
        [CLIMode] -- "renderMultipleLines()" --> [StatusLine]
        [StatusLine] -- "ANSI SGR" --> [Display]
    end
    
    [StatusHook] -- "~/.claude/settings.json" --> [ClaudeCode]
    [JSONData] -- "StatusJSON" --> [CLIMode]
```

**Integration Steps:**
1. **Configuration**: User runs `ccstatusline` without arguments to launch the TUI (`runTUI`) and configure widgets [src/ccstatusline.ts:4](), [docs/USAGE.md:11]().
2. **Installation**: The TUI registers the `ccstatusline` binary as the status line formatter in Claude Code settings [docs/DEVELOPMENT.md:52]().
3. **Runtime**: Claude Code executes `ccstatusline` with JSON data via `stdin` [src/ccstatusline.ts:50-77]().
4. **Processing**: `ccstatusline` parses the `StatusJSON` schema [src/ccstatusline.ts:7-8](), processes it through the widget system, and outputs formatted lines to `stdout` [src/ccstatusline.ts:180-182]().

Sources: [README.md:33-45](), [src/ccstatusline.ts:4-90](), [docs/USAGE.md:7-24]()

## Core System Architecture

The `ccstatusline` architecture consists of primary subsystems that work together to transform Claude Code JSON data into formatted terminal output.

```mermaid
graph TB
    subgraph "Entry_Layer"
        [readStdin] -- "src/ccstatusline.ts" --> [Main]
        [Main] --> [renderMultipleLines]
        [Main] --> [runTUI]
    end
    
    subgraph "Configuration_Layer"
        [loadSettings] -- "src/utils/config.ts" --> [Settings]
        [Settings] <--> [ConfigFile]
    end
    
    subgraph "Processing_Layer"
        [getTranscriptAnalysis] -- "src/utils/jsonl.ts" --> [Data]
        [prefetchUsageDataIfNeeded] -- "src/utils/usage-prefetch.ts" --> [Data]
        [prefetchClaudeStatusIfNeeded] -- "src/utils/claude-service-status.ts" --> [Data]
    end
    
    subgraph "Rendering_Layer"
        [preRenderAllWidgets] -- "src/utils/renderer.ts" --> [PreRender]
        [renderStatusLine] -- "src/utils/renderer.ts" --> [FinalOutput]
        [applyColors] -- "src/utils/colors.ts" --> [FinalOutput]
    end
    
    [ConfigFile] -- "~/.config/ccstatusline/settings.json" --> [loadSettings]
    [renderMultipleLines] --> [loadSettings]
    [renderMultipleLines] --> [Data]
    [Data] --> [preRenderAllWidgets]
    [preRenderAllWidgets] --> [renderStatusLine]
```

**System Boundaries:**
- **Entry Layer**: Handles environment detection (Bun vs Node) and selects between TUI or Rendering mode based on `stdin.isTTY` [src/ccstatusline.ts:50-77]().
- **Configuration Layer**: Manages settings persistence, schema validation, and config path initialization [src/utils/config.ts:13-18]().
- **Processing Layer**: Aggregates data from `StatusJSON`, local `.jsonl` transcripts for tokens/speed, and external APIs for service status [src/ccstatusline.ts:124-153]().
- **Rendering Layer**: Handles terminal width detection, Powerline formatting, and complex layout logic like flex separators [src/utils/renderer.ts:88-127]().
- **UI Layer**: Interactive configuration interface using the `Ink` framework and React [package.json:56-62]().

Sources: [src/ccstatusline.ts:4-180](), [src/utils/renderer.ts:1-181](), [package.json:39-71](), [docs/DEVELOPMENT.md:71-80]()

## Widget System and Data Flow

The widget system is the core of `ccstatusline` extensibility. Each widget implementation uses a standard `RenderContext` to produce its visual representation.

```mermaid
graph TD
    subgraph "Data_Sources"
        [StatusJSON] -- "stdin" --> [SJ]
        [Transcript] -- ".jsonl" --> [TR]
        [Git] -- "shell" --> [GC]
    end
    
    subgraph "Code_Entity_Space"
        [SJ] --> [RenderContext]
        [TR] --> [RenderContext]
        [GC] --> [RenderContext]
        
        [RenderContext] -- "src/types/RenderContext.ts" --> [WidgetRegistry]
        [WidgetRegistry] -- "src/utils/widgets.ts" --> [WidgetInstance]
    end
    
    subgraph "Rendering"
        [WidgetInstance] -- "render()" --> [PreRenderedWidget]
        [PreRenderedWidget] -- "src/utils/renderer.ts" --> [StatusLine]
    end
```

**Data Flow Sequence:**
1. **Input**: `readStdin()` captures the JSON payload from Claude Code [src/ccstatusline.ts:50-77]().
2. **Context**: `renderMultipleLines()` builds a `RenderContext` containing parsed token metrics, speed metrics, usage data, and git info [src/ccstatusline.ts:156-177]().
3. **Pre-rendering**: `preRenderAllWidgets()` calculates the content of every configured widget once to allow for width calculations [src/ccstatusline.ts:180]().
4. **Final Render**: `renderStatusLine()` assembles the final string, applying Powerline themes, gradients, and handling truncation based on terminal width [src/utils/renderer.ts:129-181]().

Sources: [src/ccstatusline.ts:92-180](), [src/utils/renderer.ts:129-181](), [src/types/RenderContext.ts:45-74](), [docs/USAGE.md:26-55]()

## Configuration System and Persistence

The configuration system manages user settings, cache, and integration with external tools.

| Configuration Component | Location / File | Purpose |
|-------------------|---------------|---------|
| **User Settings** | `~/.config/ccstatusline/settings.json` | Stores widget layout, colors, and Powerline config [docs/DEVELOPMENT.md:51](). |
| **Claude Integration** | `~/.claude/settings.json` | Claude Code CLI's own settings, including status line hooks [docs/DEVELOPMENT.md:52](). |
| **Git Cache** | `~/.cache/ccstatusline/git-cache/` | Persistent cache for git command outputs to improve performance [docs/DEVELOPMENT.md:54](). |
| **Usage Cache** | `~/.cache/ccstatusline/usage.json` | Cached usage API data to avoid frequent network requests [docs/DEVELOPMENT.md:56](). |
| **Service Status** | `~/.cache/ccstatusline/claude-status.json` | Cached Claude/Anthropic service health data [docs/DEVELOPMENT.md:57](). |

The system uses atomic saves to preserve symlinked settings files and includes a fallback mechanism that renders a warning badge if the configuration is invalid [src/utils/renderer.ts:50-52](), [docs/DEVELOPMENT.md:61]().

Sources: [src/utils/config.ts:13-18](), [docs/DEVELOPMENT.md:49-68](), [src/ccstatusline.ts:93-100]()

---

# Page: Getting Started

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/WINDOWS.md](docs/WINDOWS.md)
- [src/utils/__tests__/claude-settings.test.ts](src/utils/__tests__/claude-settings.test.ts)
- [src/utils/__tests__/global-command-resolution.test.ts](src/utils/__tests__/global-command-resolution.test.ts)
- [src/utils/__tests__/global-package-manager.test.ts](src/utils/__tests__/global-package-manager.test.ts)
- [src/utils/__tests__/update-checker.test.ts](src/utils/__tests__/update-checker.test.ts)
- [src/utils/claude-settings.ts](src/utils/claude-settings.ts)
- [src/utils/global-command-resolution.ts](src/utils/global-command-resolution.ts)
- [src/utils/global-package-manager.ts](src/utils/global-package-manager.ts)
- [src/utils/package-manager-executable.ts](src/utils/package-manager-executable.ts)
- [src/utils/update-checker.ts](src/utils/update-checker.ts)
- [typedoc.json](typedoc.json)

</details>



This document covers the installation process for `ccstatusline` and initial setup steps to integrate it with Claude Code CLI. It includes system requirements, installation methods, and first-time configuration procedures.

For information about using the interactive configuration interface after installation, see [Using the TUI Configuration](2.2). For details about the build system and development setup, see [Build System](7.1).

## System Requirements

`ccstatusline` requires minimal system dependencies and supports multiple runtime environments:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Node.js | 14.0.0+ | Runtime execution environment |
| Bun | 1.0+ | Alternative runtime (optional, recommended) |
| Git | Any | Git repository integration features |
| Claude Code CLI | Latest | Target integration environment |

**Supported Platforms:**
- Linux (all distributions)
- macOS 
- Windows (PowerShell 5.1+, Command Prompt, WSL) [[docs/WINDOWS.md:1-5]()]

Sources: [[docs/WINDOWS.md:1-5]()], [[src/utils/claude-settings.ts:66-73]()]

## Installation Methods

### Method 1: Direct Execution (Auto-Update)

The simplest approach requires no global installation. Run `ccstatusline` directly using package runners. This method automatically downloads the latest version and launches the interactive configuration interface.

```bash
# Using npm
npx -y ccstatusline@latest

# Using Bun (recommended)
bunx -y ccstatusline@latest
```

**Installation Flow Diagram:**

```mermaid
flowchart TD
    Start[["User runs npx/bunx command"]] --> Download["Download ccstatusline@latest"]
    Download --> Execute["Execute main entry point"]
    Execute --> CLI["src/ccstatusline.ts"]
    CLI --> TUI["Launch TUI configuration (No stdin)"]
    CLI --> JSON["Process JSON input (With stdin)"]
    TUI --> Config["Configure settings"]
    Config --> Save["Save to ~/.config/ccstatusline/"]
    JSON --> Render["Render status line"]
```

Sources: [[src/utils/claude-settings.ts:29-37]()], [[docs/WINDOWS.md:9-24]()]

### Method 2: Pinned Global Installation

For performance and stability, you can pin a specific version. This installs `ccstatusline` globally via your package manager and configures Claude Code to call the binary directly.

```bash
# Via the TUI, select "Pinned global install"
# It executes commands similar to:
npm install -g ccstatusline@<version>
# OR
bun add -g ccstatusline@<version>
```

Pinned installations are faster on each render because Claude Code runs the installed binary directly without checking for updates. The system uses `PINNED_INSTALL_COMMANDS` to generate the correct strings for `npm` and `bun` [[src/utils/claude-settings.ts:39-42]()].

Sources: [[src/utils/claude-settings.ts:39-42]()], [[src/utils/update-checker.ts:100-122]()]

## Claude Code Integration

`ccstatusline` integrates with Claude Code CLI by modifying the `statusLine` property in Claude's `settings.json`.

**Integration Architecture:**

```mermaid
flowchart LR
    subgraph "Claude_Code_CLI"
        Claude["claude_binary"]
        StatusHook["statusLine.command"]
        JSON["Transcript_JSON"]
    end
    
    subgraph "Configuration_Files"
        ClaudeSettings["getClaudeSettingsPath() -> settings.json"]
        CCSettings["getConfigPath() -> ccstatusline-settings.json"]
        ClaudeAccount["getClaudeJsonPath() -> .claude.json"]
    end
    
    subgraph "ccstatusline_logic"
        Entry["src/ccstatusline.ts"]
        ClaudeUtil["src/utils/claude-settings.ts"]
        ConfigUtil["src/utils/config.ts"]
    end
    
    Claude --> StatusHook
    StatusHook --> JSON
    JSON --> Entry
    
    ClaudeSettings -.-> ClaudeUtil
    CCSettings -.-> ConfigUtil
    ClaudeAccount -.-> Entry
    
    ClaudeUtil --> ClaudeSettings
    Entry --> ConfigUtil
```

Sources: [[src/utils/claude-settings.ts:125-141]()], [[src/utils/claude-settings.ts:91-117]()]

### Claude Settings Management

The tool respects the `CLAUDE_CONFIG_DIR` environment variable, falling back to `~/.claude` if not set [[src/utils/claude-settings.ts:91-117]()].

**Key Functions:**

| Function | Purpose | Location |
|----------|---------|----------|
| `loadClaudeSettings()` | Read existing Claude configuration | [[src/utils/claude-settings.ts:184-202]()] |
| `saveClaudeSettings()` | Write configuration and create `.bak` backup | [[src/utils/claude-settings.ts:204-212]()] |
| `getClaudeJsonPath()` | Resolves the `.claude.json` account file path | [[src/utils/claude-settings.ts:125-134]()] |
| `isKnownCommand()` | Validates if a command string matches `ccstatusline` | [[src/utils/claude-settings.ts:59-64]()] |

Sources: [[src/utils/claude-settings.ts:146-160]()], [[src/utils/claude-settings.ts:59-64]()]

## Installation Verification

### Global Command Resolution

The system inspects the `PATH` to ensure the `ccstatusline` binary is correctly resolvable, especially after a global installation. This is handled by `inspectGlobalCommandResolution` and related utilities [[src/utils/global-command-resolution.ts:13-18]()].

**Resolution Logic:**
- **OS Specifics**: Uses `where` on Windows and `which -a` on POSIX systems [[src/utils/global-command-resolution.ts:53-71]()].
- **Transient Filtering**: Automatically filters out transient `bunx` shims (e.g., in `/tmp/bunx-...`) to ensure it doesn't resolve to a temporary execution cache [[src/utils/global-command-resolution.ts:39-47]()].
- **Path Comparison**: Normalizes paths for comparison, including handling Windows drive letters and WSL `/mnt/` path variants [[src/utils/global-command-resolution.ts:132-155]()].
- **Warnings**: Generates warnings if multiple binaries are found on `PATH` or if the resolved binary is outside the expected global `bin` directory for the active package manager [[src/utils/global-command-resolution.ts:198-210]()].

Sources: [[src/utils/global-command-resolution.ts:49-72]()], [[src/utils/global-command-resolution.ts:198-210]()], [[src/utils/global-package-manager.ts:29-36]()]

### Active Manager Inspection

The tool can identify which package manager (`npm` or `bun`) is responsible for the currently active global command by checking installation directories and `package.json` metadata [[src/utils/global-package-manager.ts:68-104]()].

| Function | Purpose |
|----------|---------|
| `inspectActiveGlobalCommand` | Identifies the active binary, version, and package manager |
| `getExpectedGlobalBinDir` | Finds the standard global install path for a manager |
| `getPackageManagerExecutable` | Resolves `npm` vs `npm.cmd` on Windows |

Sources: [[src/utils/global-package-manager.ts:29-36]()], [[src/utils/global-command-resolution.ts:115-122]()], [[src/utils/package-manager-executable.ts:12-19]()]

### Test Status Line Rendering

Verify `ccstatusline` responds to JSON input correctly. You can test the integration by piping a sample transcript JSON into the tool.

```bash
# Example verification
echo '{"metadata": {"modelId": "claude-3-7-sonnet-latest"}}' | ccstatusline
```

Sources: [[src/utils/claude-settings.ts:59-64]()], [[docs/WINDOWS.md:109-115]()]

---

# Page: Using the TUI Configuration

# Using the TUI Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [src/tui/App.tsx](src/tui/App.tsx)
- [src/tui/__tests__/App.test.ts](src/tui/__tests__/App.test.ts)
- [src/tui/components/ConfirmDialog.tsx](src/tui/components/ConfirmDialog.tsx)
- [src/tui/components/InstallMenu.tsx](src/tui/components/InstallMenu.tsx)
- [src/tui/components/ItemsEditor.tsx](src/tui/components/ItemsEditor.tsx)
- [src/tui/components/List.tsx](src/tui/components/List.tsx)
- [src/tui/components/MainMenu.tsx](src/tui/components/MainMenu.tsx)
- [src/tui/components/PowerlineThemeSelector.tsx](src/tui/components/PowerlineThemeSelector.tsx)
- [src/tui/components/TerminalOptionsMenu.tsx](src/tui/components/TerminalOptionsMenu.tsx)
- [src/tui/components/TerminalWidthMenu.tsx](src/tui/components/TerminalWidthMenu.tsx)
- [src/tui/components/__tests__/InstallMenu.test.tsx](src/tui/components/__tests__/InstallMenu.test.tsx)
- [src/tui/components/index.ts](src/tui/components/index.ts)
- [src/tui/components/items-editor/__tests__/input-handlers.test.ts](src/tui/components/items-editor/__tests__/input-handlers.test.ts)
- [src/tui/components/items-editor/input-handlers.ts](src/tui/components/items-editor/input-handlers.ts)
- [src/types/Widget.ts](src/types/Widget.ts)
- [src/utils/__tests__/renderer-exclude-auto-align.test.ts](src/utils/__tests__/renderer-exclude-auto-align.test.ts)
- [src/widgets/CustomCommand.tsx](src/widgets/CustomCommand.tsx)

</details>



This document covers how to use ccstatusline's interactive Terminal User Interface (TUI) for configuration. The TUI provides a React/Ink-based terminal interface for managing status line widgets, colors, and settings without manually editing JSON files.

For information about installing ccstatusline and initial setup, see [Installation and Setup](). For technical details about the TUI's architecture and component implementation, see [TUI System]().

## TUI Entry and Launch

The TUI is launched when the CLI is executed without a subcommand or with specific configuration flags. The entry point processes command-line arguments and determines whether to launch the interactive interface or process JSON input for status line rendering. The TUI mode is managed by the `App` component which orchestrates the various configuration screens [src/tui/App.tsx:114-132]().

**TUI Launch Flow:**
```mermaid
graph TD
    CLI["ccstatusline Entry"] --> Args{"Command Line Args?"}
    Args -->|No Args| TUI["App.tsx (Ink Render)"]
    Args -->|JSON Input| Renderer["Direct Rendering"]
    TUI --> MainMenu["MainMenu.tsx"]
    MainMenu --> ConfigScreens["Configuration Screens"]
    ConfigScreens --> Settings["saveSettings()"]
```

Sources: [src/tui/App.tsx:114-132](), [src/tui/utils/config.ts:44-44]()

## Main Menu Navigation

The `MainMenu` component serves as the primary navigation hub, providing access to all configuration options. The menu is structured with logical groupings and visual separators [src/tui/components/MainMenu.tsx:82-178]().

**Main Menu Structure:**
```mermaid
graph TB
    MainMenu["MainMenu.tsx"] --> EditLines["📝 Edit Lines"]
    MainMenu --> EditColors["🎨 Edit Colors"] 
    MainMenu --> PowerlineSetup["⚡ Powerline Setup"]
    MainMenu --> TerminalOptions["💻 Terminal Options"]
    MainMenu --> GlobalOverrides["🌐 Global Overrides"]
    MainMenu --> InstallToggle["📦 Install / 🧰 Manage"]
    MainMenu --> SaveExit["💾 Save & Exit"]
    
    EditLines --> LineSelector["LineSelector.tsx"]
    EditColors --> ColorMenu["ColorMenu.tsx"]
    PowerlineSetup --> PowerlineSetup_C["PowerlineSetup.tsx"]
    TerminalOptions --> TerminalConfig["TerminalOptionsMenu.tsx"]
    GlobalOverrides --> GlobalOverrides_C["GlobalOverridesMenu.tsx"]
```

The menu dynamically adjusts based on current state:
- **Installation Item**: Changes between "Install", "Manage Installation", or "Uninstall" based on `isClaudeInstalled` and the `InstallationMetadata` method [src/tui/components/MainMenu.tsx:55-80]().
- **Save State**: Shows "Save & Exit" or "Exit without saving" based on `hasChanges` [src/tui/components/MainMenu.tsx:140-159]().
- **Contextual Sublabels**: Displays warnings such as `(install first)` if specific features require prior integration with Claude Code [src/tui/components/MainMenu.tsx:119-124]().

Sources: [src/tui/components/MainMenu.tsx:82-178](), [src/tui/components/MainMenu.tsx:55-80]()

## Items Editor Interface

The `ItemsEditor` component provides the core interface for configuring status line widgets. It manages the list of `WidgetItem` objects and handles complex input modes via specific handlers [src/tui/components/ItemsEditor.tsx:63-68]().

**Items Editor Component Architecture:**
```mermaid
graph TB
    ItemsEditor["ItemsEditor.tsx"] --> WidgetList["Widget List Display"]
    ItemsEditor --> useInput["useInput Hook"]
    ItemsEditor --> Catalog["getWidgetCatalog()"]
    
    useInput --> NormalMode["handleNormalInputMode()"]
    useInput --> MoveMode["handleMoveInputMode()"]
    useInput --> PickerMode["handlePickerInputMode()"]
    
    Catalog --> CategoryFilter["filterWidgetCatalog()"]
    CategoryFilter --> PickerUI["Widget Picker Overlay"]
```

**Input Modes and Handlers:**
The editor delegates input logic to specific handlers in `input-handlers.ts`:
- **Normal Mode**: Standard navigation, deletion, and triggering custom editors [src/tui/components/items-editor/input-handlers.ts:39-39]().
- **Move Mode**: Reordering widgets using arrow keys [src/tui/components/items-editor/input-handlers.ts:20-20]().
- **Picker Mode**: Searching and selecting new widgets from the catalog using a two-level (Category/Widget) navigation system [src/tui/components/items-editor/input-handlers.ts:145-153]().

Sources: [src/tui/components/ItemsEditor.tsx:63-68](), [src/tui/components/items-editor/input-handlers.ts:19-50]()

## Widget Picker and Catalog

The widget picker provides a searchable interface for adding or changing widgets. It supports category filtering and fuzzy searching [src/tui/components/items-editor/input-handlers.ts:72-95]().

**Widget Selection Logic:**
```mermaid
graph LR
    OpenPicker["openWidgetPicker()"] --> LevelCategory["Level: 'category'"]
    LevelCategory --> SelectCat["Select Category"]
    SelectCat --> LevelWidget["Level: 'widget'"]
    LevelWidget --> FilteredList["filterWidgetCatalog()"]
    FilteredList --> Selection["applyWidgetPickerSelection()"]
```

When a widget is added, the system automatically assigns a unique background color if Powerline mode is enabled and a preset theme is active, ensuring visual distinction from neighbors [src/tui/components/ItemsEditor.tsx:75-103]().

Sources: [src/tui/components/ItemsEditor.tsx:138-154](), [src/tui/components/items-editor/input-handlers.ts:72-95]()

## Custom Widget Editors

Widgets can provide custom editing interfaces for complex configuration, such as the `CustomCommandWidget` which requires shell command input and timeout settings [src/widgets/CustomCommand.tsx:21-21]().

**Custom Editor Integration:**
```mermaid
graph TB
    NormalInput["handleNormalInputMode()"] --> KeyTrigger["Custom Keybind Pressed"]
    KeyTrigger --> SetEditor["setCustomEditorWidget()"]
    SetEditor --> RenderEditor["widgetImpl.renderEditor()"]
    
    RenderEditor --> UserInput["User Configures Widget"]
    UserInput --> Complete["handleEditorComplete()"]
    Complete --> UpdateWidgets["onUpdate(newWidgets)"]
```

Custom keybinds are retrieved from the widget implementation using `getCustomKeybinds()`. For example, the `CustomCommandWidget` exposes keys for editing the command (e), width (w), and timeout (t) [src/widgets/CustomCommand.tsx:114-121]().

Sources: [src/tui/components/ItemsEditor.tsx:105-115](), [src/widgets/CustomCommand.tsx:140-148]()

## Installation Management

The TUI provides a dedicated `InstallMenu` for integrating with Claude Code. It supports "Pinned" (global binary) and "Auto-update" (npx/bunx) styles [src/tui/components/InstallMenu.tsx:51-64]().

**Installation Workflow:**
1. **Style Selection**: User chooses between Pinned or Auto-update [src/tui/components/InstallMenu.tsx:177-200]().
2. **Manager Selection**: User selects `npm` or `bun` based on system availability [src/tui/components/InstallMenu.tsx:202-207]().
3. **Execution**: The selection is passed back to `App.tsx` where `installStatusLine` is called [src/tui/App.tsx:28-28]().

The TUI also guards against "Pinned Version Mismatches" where the running TUI version differs from the version Claude Code is pinned to, offering an interactive update path [src/tui/App.tsx:228-249]().

Sources: [src/tui/components/InstallMenu.tsx:104-139](), [src/tui/App.tsx:201-226]()

## Configuration Persistence

Settings are tracked in the `App` component state. The system tracks whether changes have been made to prompt for saving upon exit [src/tui/App.tsx:44-44]().

| Action | Logic |
|---|---|
| **Save** | Calls `saveSettings(settings)` to write to the configuration file [src/tui/utils/config.ts:44-44](). |
| **Color Level** | Manages `chalk.level` and sanitizes lines to prevent invalid color codes in restricted terminals [src/tui/components/TerminalOptionsMenu.tsx:86-104](). |
| **Flash Messages** | Displays temporary feedback for actions like successful imports or updates [src/tui/App.tsx:109-112](). |

Sources: [src/tui/utils/config.ts:44-44](), [src/tui/components/TerminalOptionsMenu.tsx:96-104]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.npmignore](.npmignore)
- [README.md](README.md)
- [bun.lock](bun.lock)
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- [docs/USAGE.md](docs/USAGE.md)
- [package.json](package.json)
- [screenshots/powerline-flex.png](screenshots/powerline-flex.png)
- [scripts/.gitignore](scripts/.gitignore)
- [scripts/payload.example.json](scripts/payload.example.json)
- [src/ccstatusline.ts](src/ccstatusline.ts)
- [src/types/RenderContext.ts](src/types/RenderContext.ts)
- [src/types/__tests__/StatusJSON.test.ts](src/types/__tests__/StatusJSON.test.ts)
- [src/utils/__tests__/renderer-separator-collapse.test.ts](src/utils/__tests__/renderer-separator-collapse.test.ts)
- [src/utils/renderer.ts](src/utils/renderer.ts)
- [tsconfig.json](tsconfig.json)

</details>



This document describes the high-level architecture of `ccstatusline`, focusing on the core systems, data flow, and component relationships. It covers the main application structure, rendering pipeline, widget system, and external integrations.

For detailed information about specific subsystems, see [CLI Entry Point](#3.1), [Rendering System](#3.2), [Configuration Management](#3.3), and [Widget System](#4).

## System Architecture

`ccstatusline` is structured as a modular terminal application with two primary execution modes: direct JSON processing for Claude Code CLI integration, and an interactive TUI for configuration management.

Title: System Component Map
```mermaid
graph TB
    subgraph "Entry Points"
        main["ccstatusline.ts"] 
        stdin_check["readStdin()"]
        tui_entry["runTUI()"]
    end
    
    subgraph "Core Processing"
        json_parse["StatusJSONSchema.safeParse()"]
        render_multi["renderMultipleLines()"]
        status_render["renderStatusLine()"]
    end
    
    subgraph "Configuration Layer"
        load_settings["loadSettings()"]
        save_settings["saveSettings()"] 
        settings_schema["Settings type"]
    end
    
    subgraph "Data Sources"
        transcript_analysis["getTranscriptAnalysis()"]
        usage_prefetch["prefetchUsageDataIfNeeded()"]
        widget_registry["getWidget()"]
        claude_status["prefetchClaudeStatusIfNeeded()"]
    end
    
    subgraph "Output Generation"
        powerline_render["renderPowerlineStatusLine()"]
        ansi_codes["ANSI color codes"]
        terminal_output["process.stdout"]
    end
    
    main --> stdin_check
    stdin_check --> json_parse
    stdin_check --> tui_entry
    json_parse --> render_multi
    render_multi --> load_settings
    render_multi --> transcript_analysis
    render_multi --> claude_status
    render_multi --> usage_prefetch
    render_multi --> status_render
    status_render --> widget_registry
    status_render --> powerline_render
    powerline_render --> ansi_codes
    status_render --> terminal_output
```

**Sources:** [src/ccstatusline.ts:50-139](), [src/utils/renderer.ts:129-181](), [src/utils/config.ts:13-18]()

## Data Flow and Processing Pipeline

The application processes input through a structured pipeline that transforms external data sources into formatted terminal output.

Title: Pipeline Data Flow
```mermaid
graph LR
    subgraph "Input Processing"
        claude_json["StatusJSON from Claude Code"]
        transcript_files["JSONL transcript files"]
        git_repo["Git repository data"]
        user_config["Settings from config files"]
    end
    
    subgraph "Data Transformation"
        render_context["RenderContext interface"]
        transcript_calc["getTranscriptAnalysis()"]
        usage_calc["prefetchUsageDataIfNeeded()"]
        status_calc["prefetchClaudeStatusIfNeeded()"]
    end
    
    subgraph "Widget Processing"
        widget_items["WidgetItem[] configuration"]
        widget_impl["Widget implementations"]
        widget_render["preRenderAllWidgets()"]
    end
    
    subgraph "Output Formatting"
        powerline_check["renderPowerlineStatusLine()"]
        color_application["applyColors()"]
        truncation["truncateStyledText()"]
        final_output["Formatted status line"]
    end
    
    claude_json --> render_context
    transcript_files --> transcript_calc
    git_repo --> render_context
    user_config --> widget_items
    
    transcript_calc --> render_context
    usage_calc --> render_context
    status_calc --> render_context
    
    render_context --> widget_render
    widget_items --> widget_impl
    widget_impl --> widget_render
    
    widget_render --> powerline_check
    powerline_check --> color_application
    color_application --> truncation
    truncation --> final_output
```

**Sources:** [src/ccstatusline.ts:124-177](), [src/utils/renderer.ts:21-44](), [src/types/RenderContext.ts:45-74]()

## Component Interactions

The following diagram shows how the major architectural components interact with specific code entities and interfaces.

Title: Code Entity Interaction Map
```mermaid
graph TB
    subgraph "External Interface Layer"
        StatusJSONSchema["StatusJSONSchema (Zod)"]
        process_stdin["process.stdin"]
        process_stdout["process.stdout"]
    end
    
    subgraph "Application Core"
        ccstatusline_main["ccstatusline.ts"]
        RenderContext_type["RenderContext interface"]
        Settings_type["Settings interface"]
        WidgetItem_type["WidgetItem interface"]
    end
    
    subgraph "Rendering Engine"
        renderStatusLine_func["renderStatusLine()"]
        renderPowerlineStatusLine_func["renderPowerlineStatusLine()"]
        preRenderAllWidgets_func["preRenderAllWidgets()"]
        getTerminalWidth_func["getTerminalWidth()"]
    end
    
    subgraph "Widget System"
        getWidget_func["getWidget() registry"]
        widget_render_method["widget.render() method"]
    end
    
    subgraph "Data Processing"
        getTranscriptAnalysis_func["getTranscriptAnalysis()"]
        prefetchUsage_func["prefetchUsageDataIfNeeded()"]
        prefetchClaudeStatus_func["prefetchClaudeStatusIfNeeded()"]
    end
    
    subgraph "Configuration System"
        loadSettings_func["loadSettings()"]
        saveSettings_func["saveSettings()"]
        runTUI_func["runTUI()"]
    end
    
    process_stdin --> ccstatusline_main
    ccstatusline_main --> StatusJSONSchema
    ccstatusline_main --> loadSettings_func
    ccstatusline_main --> runTUI_func
    
    ccstatusline_main --> getTranscriptAnalysis_func
    ccstatusline_main --> prefetchUsage_func
    ccstatusline_main --> prefetchClaudeStatus_func
    
    ccstatusline_main --> preRenderAllWidgets_func
    ccstatusline_main --> renderStatusLine_func
    renderStatusLine_func --> getWidget_func
    renderStatusLine_func --> renderPowerlineStatusLine_func
    renderStatusLine_func --> getTerminalWidth_func
    
    getWidget_func --> widget_render_method
    
    renderStatusLine_func --> process_stdout
    
    RenderContext_type --> renderStatusLine_func
    Settings_type --> renderStatusLine_func
    WidgetItem_type --> getWidget_func
```

**Sources:** [src/ccstatusline.ts:1-180](), [src/utils/renderer.ts:129-181](), [src/types/RenderContext.ts:45-74]()

## Execution Modes

`ccstatusline` operates in three distinct modes based on input detection and arguments:

| Mode | Trigger | Entry Point | Purpose |
|------|---------|-------------|---------|
| **Piped Mode** | `!process.stdin.isTTY` | `readStdin()` → `renderMultipleLines()` | Process JSON from Claude Code CLI [docs/USAGE.md:12]() |
| **Interactive (TUI)** | `process.stdin.isTTY` | `runTUI()` | Configuration and customization [docs/USAGE.md:11]() |
| **Version Mode** | `--version` flag | `getPackageVersion()` | Prints package version and exits [docs/USAGE.md:13]() |

The application uses TTY detection at [src/ccstatusline.ts:52]() to determine the execution path. In piped mode, JSON input is validated against `StatusJSONSchema` [src/ccstatusline.ts:8]() and processed through the rendering pipeline.

**Sources:** [src/ccstatusline.ts:50-77](), [docs/USAGE.md:9-24]()

## Rendering Architecture

The rendering system supports two distinct formatting modes through a unified interface:

### Standard Mode
- Sequential widget processing with configurable separators.
- Support for `flex-separator` widgets for dynamic spacing based on terminal width [docs/USAGE.md:81]().
- Terminal width detection and truncation using `truncateStyledText` [src/utils/renderer.ts:26]().
- Foreground gradients can be applied across the entire line [src/utils/renderer.ts:63-65]().

### Powerline Mode
- Seamless segment transitions with custom separators (e.g., `\uE0B0`) [src/utils/renderer.ts:144]().
- Theme-based color cycling across widgets using `getPowerlineTheme` [src/utils/renderer.ts:166]().
- Start/end cap support for line styling [src/utils/renderer.ts:148-159]().
- Powerline-aware flex mode for right-aligning content [src/utils/renderer.ts:81]().

**Sources:** [src/utils/renderer.ts:129-181](), [docs/USAGE.md:73-87]()

## Configuration System Integration

The configuration layer provides persistent settings through a file-based system with migration support:

Title: Configuration Pipeline
```mermaid
graph LR
    subgraph "Configuration Sources"
        default_schema["Default Settings"]
        user_config_file["settings.json"]
    end
    
    subgraph "Configuration Processing"
        loadSettings_impl["loadSettings()"]
        migration_system["Settings migration"]
    end
    
    subgraph "Runtime Configuration"
        Settings_interface["Settings interface"]
        widget_configs["Widget configurations"]
        powerline_config["Powerline settings"]
        color_config["Color level settings"]
    end
    
    default_schema --> loadSettings_impl
    user_config_file --> loadSettings_impl
    
    loadSettings_impl --> migration_system
    migration_system --> Settings_interface
    
    Settings_interface --> widget_configs
    Settings_interface --> powerline_config
    Settings_interface --> color_config
```

**Sources:** [src/utils/config.ts:13-18](), [docs/DEVELOPMENT.md:51-61](), [src/ccstatusline.ts:93-103]()

## External Dependencies and Integration Points

The application integrates with several external systems:

| Integration | Interface | Purpose |
|-------------|-----------|---------|
| **Claude Code CLI** | `StatusJSON` schema | Primary data source for status information [src/ccstatusline.ts:8]() |
| **Terminal Environment** | `process.stdout`, ANSI codes | Output rendering and color support |
| **File System** | `transcript_path` | Streaming JSONL files for token and compaction metrics [docs/DEVELOPMENT.md:71]() |
| **Git Repository** | `gh` / `glab` CLIs | Repository status and PR information [docs/USAGE.md:40-47]() |
| **Anthropic Status** | `status.claude.com` | Live service health monitoring [docs/USAGE.md:32]() |

The Claude Code CLI integration occurs through JSON piped to stdin, which is parsed and used to populate the `RenderContext` [src/ccstatusline.ts:156-177]().

**Sources:** [src/ccstatusline.ts:124-177](), [docs/DEVELOPMENT.md:69-79](), [docs/USAGE.md:32-55]()

---

# Page: CLI Entry Point

# CLI Entry Point

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [eslint.config.js](eslint.config.js)
- [src/ccstatusline.ts](src/ccstatusline.ts)
- [src/types/RenderContext.ts](src/types/RenderContext.ts)
- [src/utils/__tests__/config-dir.test.ts](src/utils/__tests__/config-dir.test.ts)
- [src/utils/__tests__/open-url.test.ts](src/utils/__tests__/open-url.test.ts)
- [src/utils/__tests__/renderer-separator-collapse.test.ts](src/utils/__tests__/renderer-separator-collapse.test.ts)
- [src/utils/__tests__/terminal.test.ts](src/utils/__tests__/terminal.test.ts)
- [src/utils/__tests__/usage-token-buffer.test.ts](src/utils/__tests__/usage-token-buffer.test.ts)
- [src/utils/__tests__/usage-token.test.ts](src/utils/__tests__/usage-token.test.ts)
- [src/utils/open-url.ts](src/utils/open-url.ts)
- [src/utils/renderer.ts](src/utils/renderer.ts)
- [src/utils/terminal.ts](src/utils/terminal.ts)

</details>



This document covers the main application entry point for `ccstatusline`, including command-line interface handling, execution mode detection, and input processing. The CLI serves as the primary interface between users, Claude Code CLI integration, and the `ccstatusline` rendering system.

## Overview

The CLI entry point is implemented in [src/ccstatusline.ts:1-358]() and serves as the main executable for the `ccstatusline` package. The application supports two distinct execution modes based on the terminal environment:

1.  **Piped Mode**: Processes JSON input from `stdin` for integration with Claude Code CLI hooks.
2.  **Interactive Mode**: Launches the TUI configuration interface when run directly in a terminal.

## Execution Architecture

The CLI entry point implements a runtime mode detection system that determines how to process user requests:

### Entry Point Flow

```mermaid
flowchart TD
    start["#!/usr/bin/env node"] --> main["Main Execution Block"]
    main --> tty_check["process.stdin.isTTY"]
    tty_check -->|false| piped["Piped Mode"]
    tty_check -->|true| interactive["Interactive Mode"]
    
    piped --> readStdin["readStdin()"]
    readStdin --> parse["JSON.parse()"]
    parse --> validate["StatusJSONSchema.safeParse()"]
    validate --> render["renderMultipleLines()"]
    
    interactive --> runTUI["runTUI()"]
    
    render --> output["Console Output"]
```

**Sources:** [src/ccstatusline.ts:326-358]()

### Runtime Environment Detection

The application uses `process.stdin.isTTY` to determine the execution context. If piped, it expects a JSON payload matching the `StatusJSON` schema.

| Condition | Mode | Behavior |
|-----------|------|----------|
| `!process.stdin.isTTY` | Piped Mode | Reads JSON from `stdin`, renders status line |
| `process.stdin.isTTY` | Interactive Mode | Launches TUI configuration interface via `runTUI()` |

**Sources:** [src/ccstatusline.ts:52-54](), [src/ccstatusline.ts:328](), [src/ccstatusline.ts:352]()

## Input Processing Pipeline

### Stdin Reading Strategy

The `readStdin()` function implements runtime-specific input reading for both Node.js and Bun environments:

```mermaid
flowchart TD
    readStdin["readStdin()"] --> tty_check["process.stdin.isTTY"]
    tty_check -->|true| null_return["return null"]
    tty_check -->|false| runtime_check["typeof Bun !== 'undefined'"]
    
    runtime_check -->|true| bun_stream["Bun.stdin.stream()"]
    runtime_check -->|false| node_stream["process.stdin"]
    
    bun_stream --> decode["TextDecoder.decode()"]
    node_stream --> utf8["setEncoding('utf8')"]
    
    decode --> chunks["chunks.push()"]
    utf8 --> chunks
    chunks --> join["chunks.join('')"]
```

**Sources:** [src/ccstatusline.ts:50-77]()

### JSON Validation and Data Structure

The CLI implements strict JSON validation using Zod schemas defined in `src/types/StatusJSON.ts`. This ensures compatibility with the data provided by Claude Code CLI.

| Entity | Code Reference | Description |
|--------|----------------|-------------|
| Schema | `StatusJSONSchema` | Zod schema for input validation [src/ccstatusline.ts:8]() |
| Type | `StatusJSON` | TypeScript type for the input payload [src/ccstatusline.ts:7]() |

**Sources:** [src/ccstatusline.ts:7-8]()

## Status Line Rendering Orchestration

The `renderMultipleLines()` function coordinates the complete rendering pipeline, collecting metrics before passing them to the renderer.

### Data Collection Strategy

Before rendering, the CLI gathers external metrics based on the current configuration and the input `StatusJSON`.

```mermaid
flowchart TD
    renderMultipleLines["renderMultipleLines()"] --> loadSettings["loadSettings()"]
    loadSettings --> analyze["Analyze Required Data"]
    
    analyze --> transcript_analysis["getTranscriptAnalysis()"]
    analyze --> usage_metrics["prefetchUsageDataIfNeeded()"]
    analyze --> claude_status["prefetchClaudeStatusIfNeeded()"]
    analyze --> skills_metrics["getSkillsMetrics()"]
    
    transcript_analysis --> context["RenderContext"]
    usage_metrics --> context
    claude_status --> context
    skills_metrics --> context
    
    context --> pre_render["preRenderAllWidgets()"]
    pre_render --> render_loop["Line Rendering Loop"]
```

**Sources:** [src/ccstatusline.ts:92-180]()

### Context and Metrics Handling

The system builds a `RenderContext` object which acts as the single source of truth for all widgets during the render pass.

*   **Transcript Analysis**: Fetched via `getTranscriptAnalysis` using the `transcript_path`. It conditionally includes session duration, speed metrics, and compaction stats based on configured widgets [src/ccstatusline.ts:124-134]().
*   **Usage Data**: Prefetched using `prefetchUsageDataIfNeeded` [src/ccstatusline.ts:137]().
*   **Claude Service Status**: Prefetched via `prefetchClaudeStatusIfNeeded` [src/ccstatusline.ts:138]().
*   **Terminal Width**: Probed using `getTerminalWidth`, which walks ancestor processes to find a valid TTY [src/utils/terminal.ts:172-174]().

**Sources:** [src/ccstatusline.ts:156-177](), [src/utils/terminal.ts:59-93]()

## Line Processing and Output

The rendering system processes all configured lines in `settings.lines`. It calculates global indices for separators and powerline themes to ensure visual continuity across multiple lines.

```mermaid
flowchart TD
    render_loop["Line Rendering Loop"] --> preRender["preRenderAllWidgets()"]
    preRender --> maxWidths["calculateMaxWidthsFromPreRendered()"]
    maxWidths --> renderLine["renderStatusLine()"]
    
    renderLine --> strip_ansi["getVisibleText()"]
    strip_ansi --> console_log["console.log()"]
    
    renderLine --> adv_sep["advanceGlobalSeparatorIndex()"]
    renderLine --> adv_theme["advanceGlobalPowerlineThemeIndex()"]
```

**Sources:** [src/ccstatusline.ts:180-220]()

## Windows Compatibility

The CLI includes a specific fix for Windows environments to ensure Unicode symbols (like Powerline arrows) render correctly by forcing the UTF-8 code page (65001) via `chcp.com`.

**Sources:** [src/ccstatusline.ts:79-90]()

## Configuration Error Handling

If `loadSettings()` fails to parse `settings.json`, it returns in-memory defaults and records the error. The CLI detects this via `getConfigLoadError()` and prepends a warning badge to the output status line.

**Sources:** [src/ccstatusline.ts:94](), [src/utils/renderer.ts:50-52]()

---

# Page: Rendering System

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ccstatusline.ts](src/ccstatusline.ts)
- [src/tui/components/PowerlineSetup.tsx](src/tui/components/PowerlineSetup.tsx)
- [src/tui/components/StatusLinePreview.tsx](src/tui/components/StatusLinePreview.tsx)
- [src/types/RenderContext.ts](src/types/RenderContext.ts)
- [src/utils/__tests__/powerline-settings.test.ts](src/utils/__tests__/powerline-settings.test.ts)
- [src/utils/__tests__/powerline-theme-index.test.ts](src/utils/__tests__/powerline-theme-index.test.ts)
- [src/utils/__tests__/renderer-ansi.test.ts](src/utils/__tests__/renderer-ansi.test.ts)
- [src/utils/__tests__/renderer-flex-width.test.ts](src/utils/__tests__/renderer-flex-width.test.ts)
- [src/utils/__tests__/renderer-format-tokens.test.ts](src/utils/__tests__/renderer-format-tokens.test.ts)
- [src/utils/__tests__/renderer-separator-collapse.test.ts](src/utils/__tests__/renderer-separator-collapse.test.ts)
- [src/utils/__tests__/separator-index.test.ts](src/utils/__tests__/separator-index.test.ts)
- [src/utils/format-tokens.ts](src/utils/format-tokens.ts)
- [src/utils/gradient.ts](src/utils/gradient.ts)
- [src/utils/powerline-settings.ts](src/utils/powerline-settings.ts)
- [src/utils/powerline-theme-index.ts](src/utils/powerline-theme-index.ts)
- [src/utils/renderer.ts](src/utils/renderer.ts)
- [src/utils/separator-index.ts](src/utils/separator-index.ts)
- [src/widgets/ContextBar.ts](src/widgets/ContextBar.ts)
- [src/widgets/__tests__/ContextBar.test.ts](src/widgets/__tests__/ContextBar.test.ts)
- [src/widgets/shared/context-slider.ts](src/widgets/shared/context-slider.ts)

</details>



The rendering system transforms widget configurations into formatted terminal output. It handles status line construction, color application, powerline formatting, terminal width detection, and output truncation. This system processes both single and multi-line configurations, applying consistent styling and spacing based on user settings.

For information about widget implementations and the widget registry, see [Widget Interface and Registry](). For details about configuration management and settings, see [Configuration Management]().

## Core Rendering Architecture

The rendering system is built around three main rendering functions that handle different aspects of status line generation. The entry point `renderMultipleLines` orchestrates the collection of metrics (tokens, speed, skills) before invoking the core renderer.

### Rendering Data Flow

The following diagram maps the relationship between core rendering functions and the data structures defined in the codebase.

```mermaid
graph TB
    subgraph "CLI Orchestration [src/ccstatusline.ts]"
        renderMultipleLines["renderMultipleLines(data: StatusJSON)"]
        preRenderAllWidgets["preRenderAllWidgets()"]
        calculateMaxWidthsFromPreRendered["calculateMaxWidthsFromPreRendered()"]
    end
    
    subgraph "Core Rendering Engine [src/utils/renderer.ts]"
        renderStatusLine["renderStatusLine()"]
        renderPowerlineStatusLine["renderPowerlineStatusLine()"]
    end
    
    subgraph "Data Entities"
        StatusJSON["StatusJSON [src/types/StatusJSON.ts]"]
        Settings["Settings [src/types/Settings.ts]"]
        RenderContext["RenderContext [src/types/RenderContext.ts]"]
        WidgetItem["WidgetItem [src/types/Widget.ts]"]
    end
    
    renderMultipleLines --> preRenderAllWidgets
    preRenderAllWidgets --> renderStatusLine
    renderMultipleLines --> renderStatusLine
    renderStatusLine --> renderPowerlineStatusLine
    
    StatusJSON -.-> renderMultipleLines
    Settings -.-> renderStatusLine
    RenderContext -.-> renderStatusLine
    WidgetItem -.-> renderStatusLine
```

Sources: [src/ccstatusline.ts:92-180](), [src/utils/renderer.ts:129-138](), [src/types/RenderContext.ts:45-74](), [src/types/StatusJSON.ts:1-8]()

## Rendering Modes and Flow Control

The system supports two distinct rendering modes based on configuration settings. The mode selection determines the formatting approach and visual style of the output.

### Regular vs. Powerline Pipeline

This diagram associates system behaviors with specific logic blocks in the `renderer.ts` file.

```mermaid
graph LR
    subgraph "Mode Detection"
        settings["settings.powerline.enabled"]
        isPowerline["isPowerlineMode"]
    end
    
    subgraph "Regular Mode [src/utils/renderer.ts]"
        buildElements["Build elements[]"]
        applyPadding["Apply defaultPadding"]
        handleSeparators["Handle separators & collapse"]
        processFlexSeparator["Process flex-separator"]
        applyTruncation["Apply truncation"]
    end
    
    subgraph "Powerline Mode [src/utils/renderer.ts]"
        filterWidgets["Filter widgets (remove separators)"]
        buildWidgetElements["Build widgetElements[]"]
        renderPowerlineSeparators["Render powerline glyphs"]
        applyThemeColors["Apply theme colors"]
        handleCaps["Handle start/endCaps"]
    end
    
    settings --> isPowerline
    isPowerline -->|false| buildElements
    isPowerline -->|true| filterWidgets
    
    handleSeparators -->|collapse empty| buildElements
```

Sources: [src/utils/renderer.ts:129-181](), [src/utils/__tests__/renderer-separator-collapse.test.ts:54-68](), [src/tui/components/PowerlineSetup.tsx:105-140]()

## Terminal Width Management and Flex Handling

The rendering system implements terminal width detection and flexible spacing to ensure proper display across different terminal sizes.

| Flex Mode | Description | Width Calculation |
|-----------|-------------|-------------------|
| `full` | Use full terminal width with minor offset | `detectedWidth - 6` |
| `full-minus-40` | Reserve space for auto-compact or sidebars | `detectedWidth - 40` |
| `full-until-compact` | Dynamic based on context usage | Switches based on `compactThreshold` |

The `resolveEffectiveTerminalWidth` function handles these calculations. It checks `context.isPreview` to adjust offsets specifically for the TUI configuration screen, ensuring the preview matches the actual CLI output.

Sources: [src/utils/renderer.ts:88-127](), [src/tui/components/StatusLinePreview.tsx:62-66]()

## Color System and Style Application

The rendering system integrates with a comprehensive color management system that handles multiple color levels (`ansi16`, `ansi256`, `truecolor`) and themes.

*   **Color Mapping:** The system provides a consistent set of named colors across different terminal capabilities via `updateColorMap`.
*   **Powerline Themes:** Themes are applied by cycling through color arrays defined in the theme configuration. If `continueThemeAcrossLines` is enabled, the `globalPowerlineThemeIndex` persists across multi-line renders to maintain visual continuity.
*   **Color Level:** `chalk.level` is globally set based on `settings.colorLevel` before any rendering occurs, ensuring all subsequent ANSI code generation respects the user's terminal support.
*   **Gradients:** Foreground gradients can be applied across a finished line as a final step using `maybeApplyForegroundGradient`.

Sources: [src/ccstatusline.ts:96-100](), [src/utils/renderer.ts:58-65](), [src/utils/renderer.ts:161-172](), [src/utils/colors.ts:32-34]()

## Multi-line Rendering and Metrics Collection

`renderMultipleLines` in `src/ccstatusline.ts` acts as the primary controller. It performs the following steps:

1.  **Input Validation:** Reads stdin and parses against `StatusJSONSchema`.
2.  **Metrics Fetching:**
    *   `getTranscriptAnalysis`: Extracts token usage, speed metrics, and thinking effort from transcript JSONL.
    *   `getSkillsMetrics`: Retrieves session-specific skill execution data.
    *   `prefetchUsageDataIfNeeded`: Fetches Claude API usage limits and quotas.
3.  **Compaction Detection:** Tracks context stats via `transcriptAnalysis.compactionData`.
4.  **Orchestration:** Calls `preRenderAllWidgets` to generate content strings for every widget across all lines. This allows for efficiency and calculating alignment widths before final assembly via `renderStatusLine`.

Sources: [src/ccstatusline.ts:124-153](), [src/ccstatusline.ts:179-180](), [src/utils/renderer.ts:30-32]()

## Widget Merging and Separator Logic

The system supports complex layout rules for spacing and separators:

*   **Merging:** Widgets with `merge: true` or `merge: 'no-padding'` suppress the default padding and separators between them.
*   **Separator Indexing:** `advanceGlobalSeparatorIndex` and `advanceGlobalPowerlineThemeIndex` ensure that alternating colors or separator characters remain consistent across multiple lines.
*   **Empty Widget Suppression:** If a widget returns an empty string (e.g., a git widget in a non-git directory), the renderer automatically collapses adjacent separators to prevent visual artifacts.
*   **Powerline Caps:** Start and end caps are cycled using `globalPowerlineStartCapIndex`, ensuring that segments delimited by `flex-separator` use the correct decorative glyphs.

Sources: [src/utils/renderer.ts:74-76](), [src/utils/separator-index.ts:1-35](), [src/utils/powerline-theme-index.ts:8-34](), [src/utils/__tests__/renderer-separator-collapse.test.ts:92-97](), [src/utils/renderer.ts:152-159]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configTemplates/official-cc.json](configTemplates/official-cc.json)
- [configTemplates/personal-cc.json](configTemplates/personal-cc.json)
- [src/tui/components/ExportConfigDialog.tsx](src/tui/components/ExportConfigDialog.tsx)
- [src/tui/components/ImportConfigDialog.tsx](src/tui/components/ImportConfigDialog.tsx)
- [src/tui/components/ImportPreviewDialog.tsx](src/tui/components/ImportPreviewDialog.tsx)
- [src/tui/components/__tests__/ImportPreviewDialog.test.ts](src/tui/components/__tests__/ImportPreviewDialog.test.ts)
- [src/utils/__tests__/claude-settings.test.ts](src/utils/__tests__/claude-settings.test.ts)
- [src/utils/__tests__/config.test.ts](src/utils/__tests__/config.test.ts)
- [src/utils/__tests__/migrations.test.ts](src/utils/__tests__/migrations.test.ts)
- [src/utils/claude-settings.ts](src/utils/claude-settings.ts)
- [src/utils/config.ts](src/utils/config.ts)
- [src/utils/migrations.ts](src/utils/migrations.ts)
- [src/widgets/GitConflicts.ts](src/widgets/GitConflicts.ts)
- [src/widgets/__tests__/GitConflicts.test.ts](src/widgets/__tests__/GitConflicts.test.ts)
- [src/widgets/__tests__/SymbolOverride.test.ts](src/widgets/__tests__/SymbolOverride.test.ts)

</details>



This document covers the configuration persistence, migration system, and settings file handling in ccstatusline. It details how settings are stored, validated, migrated between versions, and integrated with Claude Code CLI settings.

## Configuration Architecture

The configuration system manages two distinct but related configuration domains: ccstatusline's own settings and integration with Claude Code CLI settings. It prioritizes data safety, ensuring that malformed configuration files are never destructively overwritten during load operations.

```mermaid
graph TB
    subgraph "Configuration Sources"
        CCSettings["ccstatusline Settings<br/>DEFAULT_SETTINGS_PATH"]
        ClaudeSettings["Claude CLI Settings<br/>loadClaudeSettings()"]
        SchemaDefaults["Schema Defaults<br/>SettingsSchema"]
    end
    
    subgraph "Configuration Management"
        ConfigLoader["loadSettings()<br/>src/utils/config.ts"]
        ConfigSaver["saveSettings()<br/>src/utils/config.ts"]
        ClaudeManager["Claude Settings Manager<br/>src/utils/claude-settings.ts"]
        MigrationSystem["Migration System<br/>src/utils/migrations.ts"]
    end
    
    subgraph "Validation & Processing"
        SettingsSchema["SettingsSchema<br/>src/types/Settings.ts"]
        VersionDetection["detectVersion()<br/>src/utils/migrations.ts"]
        ConfigMigration["migrateConfig()<br/>src/utils/migrations.ts"]
        AtomicWrite["writeSettingsJson()<br/>src/utils/config.ts"]
    end
    
    CCSettings --> ConfigLoader
    ClaudeSettings --> ClaudeManager
    SchemaDefaults --> SettingsSchema
    
    ConfigLoader --> VersionDetection
    ConfigLoader --> ConfigMigration
    ConfigLoader --> SettingsSchema
    
    ConfigSaver --> AtomicWrite
    AtomicWrite --> CCSettings
    ClaudeManager --> ClaudeSettings
    
    MigrationSystem --> ConfigMigration
    SettingsSchema --> ConfigSaver
```

**Configuration Flow Diagram**

Sources: [src/utils/config.ts:30-32](), [src/utils/config.ts:114-135](), [src/utils/config.ts:165-213](), [src/utils/migrations.ts:11-13](), [src/types/Settings.ts:6-13]()

## Settings Schema and Versioning

The configuration system uses a versioned schema approach with Zod validation to ensure data integrity and enable sequential upgrades.

### Schema Structure

| Component | Description | File Location |
|-----------|-------------|---------------|
| `SettingsSchema` | Main settings schema with defaults | [src/types/Settings.ts:7]() |
| `SettingsSchema_v1` | Legacy v1 schema for migration | [src/types/Settings.ts:8]() |
| `CURRENT_VERSION` | Current schema version (4) | [src/types/Settings.ts:6]() |

The settings include widget configurations, display options, and integration parameters.

### Migration System

The migration system handles schema evolution through sequential version-specific transformations. When a configuration file is loaded, the system detects its version and applies every intermediate migration until it reaches `CURRENT_VERSION`.

```mermaid
graph LR
    subgraph "Version Detection"
        DataInput["Raw Config Data"]
        DetectVersion["detectVersion()"]
        NeedsMigration["needsMigration()"]
    end
    
    subgraph "Migration Pipeline"
        V1Data["V1 Config<br/>(no version field)"]
        V1ToV2["Migration 1→2<br/>GUID assignment"]
        V3ToV4["Migration 3→4<br/>Unified Hide Metadata"]
        V4Data["V4 Config<br/>version: 4"]
    end
    
    subgraph "Migration Operations"
        AssignGUIDs["Assign GUIDs to<br/>all widget items"]
        UnifiedHide["Convert boolean flags<br/>to metadata.hide list"]
        AddUpdateMessage["Add update message<br/>for user notification"]
        V4Rules["V4_HIDE_FLAG_RULES<br/>src/utils/migrations.ts"]
    end
    
    DataInput --> DetectVersion
    DetectVersion --> NeedsMigration
    NeedsMigration --> V1Data
    V1Data --> V1ToV2
    V1ToV2 --> V3ToV4
    V3ToV4 --> V4Data
    
    V1ToV2 --> AssignGUIDs
    V1ToV2 --> AddUpdateMessage
    V3ToV4 --> UnifiedHide
    UnifiedHide --> V4Rules
```

**Migration Pipeline**

Sources: [src/utils/migrations.ts:1-11](), [src/utils/migrations.ts:73-95](), [src/utils/migrations.ts:134-165](), [src/utils/migrations.ts:166-185]()

### Unified Hide System (v4)
As of version 4, legacy boolean hide flags (e.g., `hideNoGit`, `hideIfDisabled`) are migrated to a unified `metadata.hide` comma-separated string [src/utils/migrations.ts:134-165](). This migration utilizes `V4_HIDE_FLAG_RULES` to map old properties to specific state keys like `no-git`, `zero`, or `disabled` [src/utils/migrations.ts:166-185]().

## Configuration Loading and Persistence

The configuration loading process implements a non-destructive recovery contract: if a file is unreadable or invalid, the system returns in-memory defaults but leaves the original file untouched on disk for manual repair.

### Atomic Persistence

Persistence uses an atomic write pattern similar to Git. Data is written to a unique temporary file in the same directory as the target, followed by an atomic rename [src/utils/config.ts:114-135](). This prevents "torn writes" where a concurrent reader (like the status line rendering) might see a partially written file. The system also handles symlinks by resolving the real path before attempting an atomic write [src/utils/config.ts:74-85]().

```mermaid
sequenceDiagram
    participant CS as Config System
    participant FS as File System
    participant R as Status Line Reader

    CS->>FS: mkdir(configDir, {recursive: true})
    CS->>FS: resolveAtomicWriteTarget()
    CS->>FS: Create temp file (settings.json.PID.DATE.tmp)
    CS->>FS: write(tempFile, JSON)
    R->>FS: read(settings.json) -> sees OLD file
    CS->>FS: rename(tempFile, targetPath)
    R->>FS: read(settings.json) -> sees NEW file
```

**Atomic Write Process**

Sources: [src/utils/config.ts:87-112](), [src/utils/config.ts:114-135]()

### Loading Workflow

1. **Existence Check**: If `settings.json` is missing, default settings are written to disk [src/utils/config.ts:170-172]().
2. **JSON Parsing**: If parsing fails, the system records a diagnostic error via `lastLoadError` and returns in-memory defaults without overwriting the bad file [src/utils/config.ts:177-183]().
3. **Version Check**: If the version is old, `migrateConfig()` is called sequentially [src/utils/config.ts:187-200]().
4. **Validation**: The final object is validated against `SettingsSchema`. If validation fails, defaults are used in memory [src/utils/config.ts:207-212]().

Sources: [src/utils/config.ts:165-213]()

## Claude Code CLI Integration

The system manages the `statusLine` hook configuration within the Claude CLI's own `settings.json`, typically located in `~/.claude/settings.json` or a directory defined by `CLAUDE_CONFIG_DIR` [src/utils/claude-settings.ts:91-117]().

### Configuration Paths
The system dynamically resolves paths for Claude's internal state:
- **Config Directory**: Defaults to `~/.claude` but respects `CLAUDE_CONFIG_DIR` [src/utils/claude-settings.ts:91-117]().
- **Account State**: `.claude.json` [src/utils/claude-settings.ts:125-134]().
- **Settings File**: `settings.json` [src/utils/claude-settings.ts:139-141]().

### Installation Management
The `installStatusLine` utility handles injecting the `ccstatusline` command into Claude's configuration [src/utils/claude-settings.ts:27](). It supports different command modes:
- `auto-npx`: `npx -y ccstatusline@latest` [src/utils/claude-settings.ts:30]()
- `auto-bunx`: `bunx -y ccstatusline@latest` [src/utils/claude-settings.ts:31]()
- `global`: `ccstatusline` [src/utils/claude-settings.ts:32]()

Before saving changes to Claude's settings, the system automatically creates a backup with a `.bak` suffix [src/utils/claude-settings.ts:146-160]().

## TUI Import and Export

The TUI provides interactive dialogs for managing configuration files outside the default path.

### Import System
The import process involves path input [src/tui/components/ImportConfigDialog.tsx:15-44](), followed by a validation and preview step [src/tui/components/ImportPreviewDialog.tsx:135-196](). 
- **Validation**: `validateImportFile` checks if the file exists, is valid JSON, and matches a supported schema version [src/utils/__tests__/config.test.ts:159-179]().
- **Merge Mode**: Overlays imported keys onto current settings while preserving local-only keys like `installation` metadata [src/utils/__tests__/config.test.ts:130-157]().
- **Replace Mode**: Overwrites the entire configuration, though it typically preserves local installation metadata [src/utils/__tests__/config.test.ts:181-186]().

### Export System
The `ExportConfigDialog` allows users to save their current in-memory settings to a specified JSON file [src/tui/components/ExportConfigDialog.tsx:19-48](). By default, it suggests `~/ccstatusline-config.json` [src/tui/components/ExportConfigDialog.tsx:17]().

Sources: [src/tui/components/ImportConfigDialog.tsx](), [src/tui/components/ImportPreviewDialog.tsx](), [src/tui/components/ExportConfigDialog.tsx](), [src/utils/config.ts]()

---

# Page: Widget System

# Widget System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tui/components/ItemsEditor.tsx](src/tui/components/ItemsEditor.tsx)
- [src/tui/components/items-editor/__tests__/input-handlers.test.ts](src/tui/components/items-editor/__tests__/input-handlers.test.ts)
- [src/tui/components/items-editor/input-handlers.ts](src/tui/components/items-editor/input-handlers.ts)
- [src/types/Widget.ts](src/types/Widget.ts)
- [src/utils/__tests__/renderer-exclude-auto-align.test.ts](src/utils/__tests__/renderer-exclude-auto-align.test.ts)
- [src/utils/__tests__/widgets.test.ts](src/utils/__tests__/widgets.test.ts)
- [src/utils/widget-manifest.ts](src/utils/widget-manifest.ts)
- [src/utils/widgets.ts](src/utils/widgets.ts)
- [src/widgets/CustomCommand.tsx](src/widgets/CustomCommand.tsx)
- [src/widgets/index.ts](src/widgets/index.ts)

</details>



The widget system provides a pluggable architecture for status line components in ccstatusline. Widgets are modular components that render specific pieces of information like model details, git status, token counts, or custom command output. Each widget implements a common interface for consistent rendering, configuration, and user interaction.

For information about specific built-in widgets, see [Built-in Widgets](#4.2). For custom widget development patterns, see [Custom and Advanced Widgets](#4.3). For the TUI interface that manages widgets, see [Configuration Screens](#5.2).

## Widget Architecture

The widget system is built around a central registry that manages widget implementations through a common interface. The `Widget` interface defines the contract that all widgets must implement, while the widget registry provides discovery and instantiation.

### Core Widget Interface

```mermaid
classDiagram
    class "Widget" as Widget {
        +getDefaultColor() string
        +getDescription() string  
        +getDisplayName() string
        +getCategory() string
        +getEditorDisplay(item: WidgetItem) WidgetEditorDisplay
        +render(item: WidgetItem, context: RenderContext, settings: Settings) string|null
        +getCustomKeybinds(item?: WidgetItem) CustomKeybind[]
        +getHideableStates() HideableState[]
        +renderEditor(props: WidgetEditorProps) ReactElement
        +supportsRawValue() boolean
        +supportsColors(item: WidgetItem) boolean
        +supportsNumberFormat() boolean
        +handleEditorAction(action: string, item: WidgetItem) WidgetItem|null
        +getNumericValue(context: RenderContext, item: WidgetItem) number|null
        +preservesRenderedColors(item: WidgetItem) boolean
    }
    
    class "WidgetItem" as WidgetItem {
        +id string
        +type string
        +color string
        +backgroundColor string
        +bold boolean
        +dim boolean|"parens"
        +numberFormat NumberFormat
        +character string
        +rawValue boolean
        +customText string
        +commandPath string
        +maxWidth number
        +preserveColors boolean
        +timeout number
        +merge boolean|"no-padding"
        +excludeFromAutoAlign boolean
        +metadata Record~string,string~
    }
    
    class "RenderContext" as RenderContext {
        +data StatusJSON
        +isPreview boolean
        +terminalWidth number
        +lineIndex number
    }
    
    class "CustomKeybind" as CustomKeybind {
        +key string
        +label string
        +action string
    }
    
    Widget --> WidgetItem : "renders"
    Widget --> RenderContext : "uses"
    Widget --> CustomKeybind : "defines"
```

Sources: [src/types/Widget.ts:47-72](), [src/types/Widget.ts:8-27]()

### Widget Registry System

The widget registry centralizes widget management and provides type-safe access to widget implementations. It maps widget type strings to concrete widget instances using a manifest-driven approach. The `WIDGET_MANIFEST` contains entries for over 80 functional widgets, from `model` [src/utils/widget-manifest.ts:20-20]() to `cache-timer` [src/utils/widget-manifest.ts:107-107]().

```mermaid
graph TB
    subgraph "Registry-Layer" [Registry Layer]
        WIDGET_MANIFEST["WIDGET_MANIFEST (Array)"]
        widgetRegistry["widgetRegistry (Map&lt;WidgetItemType, Widget&gt;)"]
        getWidget["getWidget(type: WidgetItemType)"]
        getAllWidgetTypes["getAllWidgetTypes(settings: Settings)"]
        resolveLegacyWidgetType["resolveLegacyWidgetType(type)"]
    end
    
    subgraph "Widget-Implementations" [Widget Implementations]
        ModelWidget["ModelWidget"]
        GitBranchWidget["GitBranchWidget"] 
        TokensInputWidget["TokensInputWidget"]
        ContextBarWidget["ContextBarWidget"]
        CustomCommandWidget["CustomCommandWidget"]
        VimModeWidget["VimModeWidget"]
        CurrentWorkingDirWidget["CurrentWorkingDirWidget"]
    end
    
    subgraph "Special-Layout-Types" [Special Layout Types]
        LAYOUT_WIDGET_MANIFEST["LAYOUT_WIDGET_MANIFEST"]
        Separator["'separator'"]
        FlexSeparator["'flex-separator'"]
    end
    
    WIDGET_MANIFEST -- "defines create()" --> widgetRegistry
    widgetRegistry -- "instantiates" --> ModelWidget
    widgetRegistry -- "instantiates" --> GitBranchWidget
    widgetRegistry -- "instantiates" --> CustomCommandWidget
    
    getWidget -- "look up" --> widgetRegistry
    getWidget -- "uses" --> resolveLegacyWidgetType
    getAllWidgetTypes -- "merges" --> WIDGET_MANIFEST
    getAllWidgetTypes -- "conditional" --> LAYOUT_WIDGET_MANIFEST
```

Sources: [src/utils/widget-manifest.ts:19-107](), [src/utils/widgets.ts:20-40](), [src/utils/widgets.ts:52-62]()

## Widget Lifecycle and Rendering

Widgets follow a predictable lifecycle from registration through rendering. The rendering process involves widget lookup, context preparation, and output generation.

### Widget Rendering Flow

The `getWidget` function resolves the requested type, including handling legacy aliases like `git-pr` (which maps to `git-review`) [src/utils/widgets.ts:25-29](), and returns the singleton instance from the registry [src/utils/widgets.ts:38-40]().

```mermaid
sequenceDiagram
    participant Renderer as "Renderer / ItemsEditor"
    participant Registry as "widgetRegistry"
    participant Widget as "Widget Implementation"
    participant Context as "RenderContext"
    
    Renderer->>Registry: getWidget(type)
    Registry->>Renderer: Widget instance
    
    Renderer->>Widget: render(item, context, settings)
    
    alt isPreview is true
        Widget->>Context: check isPreview
        Widget->>Renderer: simplified preview text (e.g., "[cmd: my-script.sh]")
    else Normal Mode
        Widget->>Context: access context.data (e.g., tokens, git)
        Widget->>Widget: process logic (e.g., execSync for CustomCommand)
        Widget->>Renderer: formatted output string
    end
    
    alt Error Handling
        Widget->>Renderer: "[Error]" or "[Timeout]" (for commands)
    end
```

Sources: [src/types/Widget.ts:53-53](), [src/widgets/CustomCommand.tsx:58-112](), [src/utils/widgets.ts:38-40]()

## Widget Capabilities and Features

Widgets support various advanced features including custom editors, keyboard shortcuts, color management, and configuration options.

### Widget Feature Matrix

| Feature | Interface Method | Purpose |
|---------|------------------|---------|
| Basic Rendering | `render()` | Core output generation [src/types/Widget.ts:53-53]() |
| Display Names | `getDisplayName()`, `getDescription()` | User-facing identification in catalog [src/types/Widget.ts:49-51]() |
| Editor Display | `getEditorDisplay()` | TUI list formatting showing active modifiers [src/types/Widget.ts:52-52]() |
| Custom Editors | `renderEditor()` | Interactive React/Ink configuration UI [src/types/Widget.ts:56-56]() |
| Keyboard Shortcuts | `getCustomKeybinds()` | Contextual actions (e.g., `(p)reserve colors` for commands) [src/widgets/CustomCommand.tsx:114-121]() |
| Color Support | `supportsColors()` | Dynamic color availability (e.g., disabled if preserveColors is on) [src/widgets/CustomCommand.tsx:132-135]() |
| Raw Value Mode | `supportsRawValue()` | Toggle between "Label: Value" and just "Value" [src/types/Widget.ts:57-57]() |
| Number Formatting | `supportsNumberFormat()` | Enables precision/formatting overrides for numeric data [src/types/Widget.ts:62-62]() |
| Color Preservation | `preservesRenderedColors()` | Prevents theme overrides when widget provides its own ANSI [src/utils/widgets.ts:48-50]() |

Sources: [src/types/Widget.ts:47-72](), [src/widgets/CustomCommand.tsx:21-136]()

### Custom Editor System

Widgets can provide interactive editors for complex configuration. The `CustomCommandWidget` demonstrates this by providing a specialized UI to edit the command path, width, and timeout [src/widgets/CustomCommand.tsx:140-171]().

```mermaid
stateDiagram-v2
    [*] --> ViewMode : Select Widget in ItemsEditor
    ViewMode --> ActionTriggered : Press Key (e.g., 'e' for edit)
    
    state ActionTriggered {
        [*] --> EditCommand : "edit-command" ('e')
        [*] --> EditWidth : "edit-width" ('w')
        [*] --> EditTimeout : "edit-timeout" ('t')
        [*] --> TogglePreserve : "toggle-preserve" ('p')
    }
    
    EditCommand --> ViewMode : Enter (save) / Esc (cancel)
    EditWidth --> ViewMode : Enter (save) / Esc (cancel)
    EditTimeout --> ViewMode : Enter (save) / Esc (cancel)
    TogglePreserve --> ViewMode : Immediate Update via handleEditorAction
```

Sources: [src/widgets/CustomCommand.tsx:114-121](), [src/widgets/CustomCommand.tsx:140-153]()

## Widget Item Configuration

Widget items are configured through the `WidgetItem` schema, which provides a flexible structure supporting various widget types and their specific configuration options.

### Configuration Schema

The `WidgetItemSchema` supports core visual properties and a flexible `metadata` record for widget-specific toggles. It also includes specific fields for advanced widgets like `commandPath` and `preserveColors` [src/types/Widget.ts:8-27]().

```mermaid
graph TB
    subgraph "Core-Schema" [WidgetItemSchema]
        Id["id: string"]
        Type["type: string"]
        Color["color?: string"]
        BGColor["backgroundColor?: string"]
        Bold["bold?: boolean"]
        Dim["dim?: boolean | 'parens'"]
        NumberFormat["numberFormat?: NumberFormat"]
        RawValue["rawValue?: boolean"]
        Merge["merge?: boolean | 'no-padding'"]
        AutoAlign["excludeFromAutoAlign?: boolean"]
        Metadata["metadata?: Record&lt;string, string&gt;"]
    end
    
    subgraph "Widget-Specific-Fields" [Widget-Specific Fields]
        CustomText["customText?: string"]
        CommandPath["commandPath?: string"]
        MaxWidth["maxWidth?: number"]
        PreserveColors["preserveColors?: boolean"]
        Timeout["timeout?: number"]
    end
    
    Id --- Type
    Type --- Metadata
    Metadata --- CustomText
    Metadata --- CommandPath
```

Sources: [src/types/Widget.ts:8-27](), [src/widgets/CustomCommand.tsx:27-48]()

### Alignment and Layout

Widgets can influence the overall layout of the status line through properties like `merge` (which joins a widget to its predecessor without separators) [src/tui/components/ItemsEditor.tsx:55-61]() and `excludeFromAutoAlign` (which prevents a widget from expanding a shared column width) [src/utils/__tests__/renderer-exclude-auto-align.test.ts:42-53]().

Sources: [src/tui/components/ItemsEditor.tsx:55-61](), [src/utils/__tests__/renderer-exclude-auto-align.test.ts:42-53]()

---

# Page: Widget Interface and Registry

# Widget Interface and Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tui/components/GlobalOverridesMenu.tsx](src/tui/components/GlobalOverridesMenu.tsx)
- [src/tui/components/ItemsEditor.tsx](src/tui/components/ItemsEditor.tsx)
- [src/tui/components/__tests__/GlobalOverridesMenu.test.ts](src/tui/components/__tests__/GlobalOverridesMenu.test.ts)
- [src/tui/components/__tests__/ItemsEditor.test.ts](src/tui/components/__tests__/ItemsEditor.test.ts)
- [src/tui/components/items-editor/__tests__/input-handlers.test.ts](src/tui/components/items-editor/__tests__/input-handlers.test.ts)
- [src/tui/components/items-editor/input-handlers.ts](src/tui/components/items-editor/input-handlers.ts)
- [src/types/NumberFormat.ts](src/types/NumberFormat.ts)
- [src/types/Settings.ts](src/types/Settings.ts)
- [src/types/Widget.ts](src/types/Widget.ts)
- [src/utils/__tests__/renderer-exclude-auto-align.test.ts](src/utils/__tests__/renderer-exclude-auto-align.test.ts)
- [src/utils/__tests__/renderer-padding-side.test.ts](src/utils/__tests__/renderer-padding-side.test.ts)
- [src/utils/__tests__/widgets.test.ts](src/utils/__tests__/widgets.test.ts)
- [src/utils/widget-manifest.ts](src/utils/widget-manifest.ts)
- [src/utils/widgets.ts](src/utils/widgets.ts)
- [src/widgets/CustomCommand.tsx](src/widgets/CustomCommand.tsx)
- [src/widgets/__tests__/CurrentWorkingDir.test.ts](src/widgets/__tests__/CurrentWorkingDir.test.ts)
- [src/widgets/__tests__/CustomCommand.test.ts](src/widgets/__tests__/CustomCommand.test.ts)
- [src/widgets/index.ts](src/widgets/index.ts)

</details>



This document covers the core widget abstractions, type system, and registration mechanism that form the foundation of ccstatusline's pluggable widget architecture. The `Widget` interface defines the contract that all widgets must implement, while the manifest and registry systems manage widget discovery and instantiation.

## Widget Interface Contract

The `Widget` interface defines the core contract that all widgets must implement to integrate with the ccstatusline system. Every widget provides display logic, editor integration, and rendering capabilities through a standardized set of methods.

### Core Widget Interface

```mermaid
classDiagram
    class Widget {
        <<interface>>
        +getDefaultColor() string
        +getDescription() string
        +getDisplayName() string
        +getCategory() string
        +getEditorDisplay(WidgetItem) WidgetEditorDisplay
        +render(WidgetItem, RenderContext, Settings) string|null
        +getCustomKeybinds(WidgetItem)* CustomKeybind[]
        +getHideableStates()* HideableState[]
        +renderEditor(WidgetEditorProps)* ReactElement
        +supportsRawValue() boolean
        +supportsColors(WidgetItem) boolean
        +supportsNumberFormat()* boolean
        +handleEditorAction(string, WidgetItem)* WidgetItem|null
        +getNumericValue(RenderContext, WidgetItem)* number|null
        +preservesRenderedColors(WidgetItem)* boolean
    }
    
    class WidgetEditorDisplay {
        +displayText string
        +modifierText string?
    }
    
    class WidgetEditorProps {
        +widget WidgetItem
        +onComplete function
        +onCancel function
        +action string?
    }
    
    class CustomKeybind {
        +key string
        +label string
        +action string
    }
    
    Widget --> WidgetEditorDisplay : returns
    Widget --> WidgetEditorProps : receives
    Widget --> CustomKeybind : returns
```

The interface divides widget functionality into several categories:

| Method Category | Purpose | Required |
|----------------|---------|----------|
| **Display Methods** | `getDisplayName()`, `getDescription()`, `getCategory()`, `getDefaultColor()` | Yes |
| **Rendering Methods** | `render()`, `supportsRawValue()`, `supportsColors()` | Yes |
| **Editor Integration** | `getEditorDisplay()`, `renderEditor()`, `handleEditorAction()` | Partial |
| **Numeric/Visibility** | `supportsNumberFormat()`, `getHideableStates()`, `getNumericValue()` | No |
| **Advanced Rendering** | `preservesRenderedColors()` | No |

**Sources:** [src/types/Widget.ts:47-72]()

### Widget Display and Metadata

Every widget provides basic metadata through required methods:

- `getDisplayName()` - Human-readable name shown in the TUI [src/types/Widget.ts:50]()
- `getDescription()` - Detailed description for help text [src/types/Widget.ts:49]()
- `getCategory()` - Logical grouping (e.g., "Git", "Tokens", "Custom") [src/types/Widget.ts:51]()
- `getDefaultColor()` - Default color when no color is specified [src/types/Widget.ts:48]()
- `getEditorDisplay(item)` - Display text and modifiers for the TUI editor [src/types/Widget.ts:52]()

The `getEditorDisplay()` method returns a `WidgetEditorDisplay` object. For example, the `CustomCommandWidget` uses this to show the command path and active modifiers like `timeout` or `preserve` [src/widgets/CustomCommand.tsx:27-48]().

**Sources:** [src/types/Widget.ts:33-36](), [src/types/Widget.ts:47-52]()

### Rendering and Output

The core rendering functionality is provided through:

- `render(item, context, settings)` - Primary rendering method that returns formatted text or null [src/types/Widget.ts:53]()
- `supportsRawValue()` - Indicates if the widget supports unformatted output [src/types/Widget.ts:57]()
- `supportsColors(item)` - Indicates if the widget supports color customization for the given item [src/types/Widget.ts:58]()
- `preservesRenderedColors(item)` - When true, indicates the widget output already contains ANSI codes that the renderer should not override [src/types/Widget.ts:65-71]()

**Sources:** [src/types/Widget.ts:53-71]()

## WidgetItem Schema and Type System

The `WidgetItem` represents a configured widget instance within a status line layout. It uses Zod for runtime validation and type safety.

### WidgetItem Structure

```mermaid
classDiagram
    class WidgetItem {
        +id string
        +type string
        +color string?
        +backgroundColor string?
        +bold boolean?
        +dim boolean|"parens"?
        +numberFormat NumberFormat?
        +character string?
        +rawValue boolean?
        +customText string?
        +customSymbol string?
        +commandPath string?
        +maxWidth number?
        +preserveColors boolean?
        +timeout number?
        +merge boolean|"no-padding"?
        +excludeFromAutoAlign boolean?
        +metadata Record~string,string~?
    }
    
    class WidgetItemSchema {
        <<Zod Schema>>
        +validates WidgetItem
    }
    
    WidgetItemSchema --> WidgetItem : validates
```

The schema is designed for extensibility:

| Property Category | Properties | Purpose |
|------------------|------------|---------|
| **Identity** | `id`, `type` | Widget identification and type [src/types/Widget.ts:9-10]() |
| **Styling** | `color`, `backgroundColor`, `bold`, `dim` | Visual appearance [src/types/Widget.ts:11-14]() |
| **Numeric** | `numberFormat` | Precision and formatting for numeric widgets [src/types/Widget.ts:15]() |
| **Behavior** | `rawValue`, `merge`, `maxWidth`, `excludeFromAutoAlign` | Layout and formatting [src/types/Widget.ts:17-25]() |
| **Widget-Specific** | `commandPath`, `timeout`, `preserveColors` | Specific to `CustomCommandWidget` [src/types/Widget.ts:20-23]() |
| **Extensibility** | `metadata` | Key-value pairs for widget-specific state [src/types/Widget.ts:26]() |

**Sources:** [src/types/Widget.ts:8-27]()

## Widget Manifest and Registry System

The system uses a manifest to define how widgets are created and a registry to manage active instances.

### Registry Architecture

```mermaid
graph TB
    subgraph "Registry Sources"
        W_MANIFEST["WIDGET_MANIFEST (src/utils/widget-manifest.ts)"]
        L_MANIFEST["LAYOUT_WIDGET_MANIFEST (src/utils/widget-manifest.ts)"]
    end

    subgraph "Widget Registry (Internal)"
        WidgetMap["widgetRegistry: Map<WidgetItemType, Widget>"]
        LayoutSet["layoutWidgetTypes: Set<WidgetItemType>"]
    end
    
    subgraph "Public API (src/utils/widgets.ts)"
        GetWidget["getWidget(type)"]
        GetAllTypes["getAllWidgetTypes(settings)"]
        IsKnown["isKnownWidgetType(type)"]
        GetCatalog["getWidgetCatalog(settings)"]
    end
    
    W_MANIFEST -->|Instantiates| WidgetMap
    L_MANIFEST -->|Collects Types| LayoutSet
    
    GetWidget --> WidgetMap
    IsKnown --> WidgetMap
    IsKnown --> LayoutSet
    GetAllTypes --> WidgetMap
    GetCatalog --> PublicAPI
```

The registry is initialized by mapping entries in `WIDGET_MANIFEST` to live instances of their respective classes [src/utils/widgets.ts:20-22]().

**Sources:** [src/utils/widgets.ts:20-23](), [src/utils/widget-manifest.ts:19-104]()

### Legacy Support and Aliases

The registry includes a resolution layer to handle deprecated widget types. For example, `git-pr` is aliased to `git-review` [src/utils/widgets.ts:25]().

- `resolveLegacyWidgetType(type)`: Maps old type strings to current ones [src/utils/widgets.ts:27-29]().
- `upgradeLegacyWidgetTypes(lines)`: Batch updates layout configurations [src/utils/widgets.ts:31-36]().

**Sources:** [src/utils/widgets.ts:25-36]()

### Widget Catalog and Discovery

The `WidgetCatalogEntry` interface is used by the TUI to display available widgets for selection.

| Function | Purpose |
|----------|---------|
| `getWidgetCatalog(settings)` | Returns a list of all available widgets with display names, descriptions, and categories [src/utils/widgets.ts:89-109](). |
| `getWidgetCatalogCategories(catalog)` | Extracts unique category names for TUI filtering [src/utils/widgets.ts:111-119](). |
| `filterWidgetCatalog(catalog, category, query)` | Performs fuzzy searching across display names, types, and descriptions [src/utils/widgets.ts:121-137](). |

**Sources:** [src/utils/widgets.ts:64-137]()

## Widget Registration Process

Widgets are registered in `src/utils/widget-manifest.ts`. Each entry defines a unique type string and a factory function to create the widget instance.

### Registration Map Structure

```mermaid
graph LR
    subgraph "Manifest Entry"
        Type["type: 'model'"]
        Create["create: () => new widgets.ModelWidget()"]
    end
    
    subgraph "Widget Categories"
        Model["Core: model, output-style"]
        Git["Git: git-branch, git-changes, git-sha, etc."]
        JJ["Jujutsu: jj-bookmarks, jj-changes, etc."]
        Tokens["Tokens: tokens-input, tokens-total, etc."]
        Usage["Usage: session-usage, reset-timer, etc."]
        Custom["Custom: custom-text, custom-command, link"]
        Layout["Layout: separator, flex-separator"]
    end
    
    Type --> Model
    Create --> Model
```

The `WIDGET_MANIFEST` contains over 100 registered widget types, ranging from core metrics to VCS integrations like Jujutsu and Git [src/utils/widget-manifest.ts:19-104]().

**Sources:** [src/utils/widget-manifest.ts:19-104]()

### Dynamic Layout Widgets

Layout widgets like `separator` and `flex-separator` are defined in `LAYOUT_WIDGET_MANIFEST`. The `getAllWidgetTypes` function conditionally includes `separator` based on whether Powerline or a `defaultSeparator` is enabled [src/utils/widgets.ts:52-62]().

**Sources:** [src/utils/widget-manifest.ts:12-17](), [src/utils/widgets.ts:52-62]()

---

# Page: Built-in Widgets

# Built-in Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/types/StatusJSON.ts](src/types/StatusJSON.ts)
- [src/utils/__tests__/claude-service-status.test.ts](src/utils/__tests__/claude-service-status.test.ts)
- [src/utils/__tests__/git-ci-rollup.test.ts](src/utils/__tests__/git-ci-rollup.test.ts)
- [src/utils/__tests__/git-remote.test.ts](src/utils/__tests__/git-remote.test.ts)
- [src/utils/__tests__/git-review-cache.test.ts](src/utils/__tests__/git-review-cache.test.ts)
- [src/utils/__tests__/git-test-helpers.ts](src/utils/__tests__/git-test-helpers.ts)
- [src/utils/__tests__/git.test.ts](src/utils/__tests__/git.test.ts)
- [src/utils/__tests__/hyperlink.test.ts](src/utils/__tests__/hyperlink.test.ts)
- [src/utils/__tests__/input-guards.test.ts](src/utils/__tests__/input-guards.test.ts)
- [src/utils/__tests__/jj.test.ts](src/utils/__tests__/jj.test.ts)
- [src/utils/__tests__/renderer-format-tokens.test.ts](src/utils/__tests__/renderer-format-tokens.test.ts)
- [src/utils/__tests__/usage.test.ts](src/utils/__tests__/usage.test.ts)
- [src/utils/claude-service-status.ts](src/utils/claude-service-status.ts)
- [src/utils/format-tokens.ts](src/utils/format-tokens.ts)
- [src/utils/git-remote.ts](src/utils/git-remote.ts)
- [src/utils/git-review-cache.ts](src/utils/git-review-cache.ts)
- [src/utils/git.ts](src/utils/git.ts)
- [src/utils/hyperlink.ts](src/utils/hyperlink.ts)
- [src/utils/input-guards.ts](src/utils/input-guards.ts)
- [src/utils/jj.ts](src/utils/jj.ts)
- [src/utils/jsonl-metadata.ts](src/utils/jsonl-metadata.ts)
- [src/utils/jsonl.ts](src/utils/jsonl.ts)
- [src/utils/speed-metrics.ts](src/utils/speed-metrics.ts)
- [src/widgets/BlockResetTimer.ts](src/widgets/BlockResetTimer.ts)
- [src/widgets/BlockTimer.ts](src/widgets/BlockTimer.ts)
- [src/widgets/CacheHitRate.ts](src/widgets/CacheHitRate.ts)
- [src/widgets/CacheRead.ts](src/widgets/CacheRead.ts)
- [src/widgets/CacheTimer.ts](src/widgets/CacheTimer.ts)
- [src/widgets/CacheWrite.ts](src/widgets/CacheWrite.ts)
- [src/widgets/ClaudeAccountEmail.ts](src/widgets/ClaudeAccountEmail.ts)
- [src/widgets/ClaudeSessionId.ts](src/widgets/ClaudeSessionId.ts)
- [src/widgets/ClaudeStatus.ts](src/widgets/ClaudeStatus.ts)
- [src/widgets/CompactionCounter.ts](src/widgets/CompactionCounter.ts)
- [src/widgets/ContextBar.ts](src/widgets/ContextBar.ts)
- [src/widgets/ContextLength.ts](src/widgets/ContextLength.ts)
- [src/widgets/ContextPercentage.ts](src/widgets/ContextPercentage.ts)
- [src/widgets/ContextPercentageUsable.ts](src/widgets/ContextPercentageUsable.ts)
- [src/widgets/ContextWindow.ts](src/widgets/ContextWindow.ts)
- [src/widgets/CurrentWorkingDir.tsx](src/widgets/CurrentWorkingDir.tsx)
- [src/widgets/CustomText.tsx](src/widgets/CustomText.tsx)
- [src/widgets/ExtraUsageRemaining.ts](src/widgets/ExtraUsageRemaining.ts)
- [src/widgets/ExtraUsageUsed.ts](src/widgets/ExtraUsageUsed.ts)
- [src/widgets/ExtraUsageUtilization.ts](src/widgets/ExtraUsageUtilization.ts)
- [src/widgets/FableWeeklyUsage.ts](src/widgets/FableWeeklyUsage.ts)
- [src/widgets/FreeMemory.ts](src/widgets/FreeMemory.ts)
- [src/widgets/GitAheadBehind.ts](src/widgets/GitAheadBehind.ts)
- [src/widgets/GitBranch.ts](src/widgets/GitBranch.ts)
- [src/widgets/GitChanges.ts](src/widgets/GitChanges.ts)
- [src/widgets/GitCiStatus.ts](src/widgets/GitCiStatus.ts)
- [src/widgets/GitCleanStatus.ts](src/widgets/GitCleanStatus.ts)
- [src/widgets/GitDeletions.ts](src/widgets/GitDeletions.ts)
- [src/widgets/GitInsertions.ts](src/widgets/GitInsertions.ts)
- [src/widgets/GitPr.ts](src/widgets/GitPr.ts)
- [src/widgets/GitRootDir.ts](src/widgets/GitRootDir.ts)
- [src/widgets/GitStaged.ts](src/widgets/GitStaged.ts)
- [src/widgets/GitStagedFiles.ts](src/widgets/GitStagedFiles.ts)
- [src/widgets/GitStatus.ts](src/widgets/GitStatus.ts)
- [src/widgets/GitUnstaged.ts](src/widgets/GitUnstaged.ts)
- [src/widgets/GitUnstagedFiles.ts](src/widgets/GitUnstagedFiles.ts)
- [src/widgets/GitUntracked.ts](src/widgets/GitUntracked.ts)
- [src/widgets/GitUntrackedFiles.ts](src/widgets/GitUntrackedFiles.ts)
- [src/widgets/GitWorktree.ts](src/widgets/GitWorktree.ts)
- [src/widgets/GitWorktreeMode.ts](src/widgets/GitWorktreeMode.ts)
- [src/widgets/InputSpeed.ts](src/widgets/InputSpeed.ts)
- [src/widgets/JjBookmarks.ts](src/widgets/JjBookmarks.ts)
- [src/widgets/JjChanges.ts](src/widgets/JjChanges.ts)
- [src/widgets/JjDeletions.ts](src/widgets/JjDeletions.ts)
- [src/widgets/JjDescription.ts](src/widgets/JjDescription.ts)
- [src/widgets/JjInsertions.ts](src/widgets/JjInsertions.ts)
- [src/widgets/JjRevision.ts](src/widgets/JjRevision.ts)
- [src/widgets/JjRootDir.ts](src/widgets/JjRootDir.ts)
- [src/widgets/JjWorkspace.ts](src/widgets/JjWorkspace.ts)
- [src/widgets/Link.tsx](src/widgets/Link.tsx)
- [src/widgets/Model.ts](src/widgets/Model.ts)
- [src/widgets/OutputSpeed.ts](src/widgets/OutputSpeed.ts)
- [src/widgets/RemoteControlStatus.ts](src/widgets/RemoteControlStatus.ts)
- [src/widgets/SandboxStatus.ts](src/widgets/SandboxStatus.ts)
- [src/widgets/SessionClock.ts](src/widgets/SessionClock.ts)
- [src/widgets/SessionCost.ts](src/widgets/SessionCost.ts)
- [src/widgets/SessionName.ts](src/widgets/SessionName.ts)
- [src/widgets/SessionUsage.ts](src/widgets/SessionUsage.ts)
- [src/widgets/Skills.tsx](src/widgets/Skills.tsx)
- [src/widgets/TerminalWidth.ts](src/widgets/TerminalWidth.ts)
- [src/widgets/ThinkingEffort.ts](src/widgets/ThinkingEffort.ts)
- [src/widgets/TokensCached.ts](src/widgets/TokensCached.ts)
- [src/widgets/TokensInput.ts](src/widgets/TokensInput.ts)
- [src/widgets/TokensOutput.ts](src/widgets/TokensOutput.ts)
- [src/widgets/TokensTotal.ts](src/widgets/TokensTotal.ts)
- [src/widgets/TotalSpeed.ts](src/widgets/TotalSpeed.ts)
- [src/widgets/VimMode.ts](src/widgets/VimMode.ts)
- [src/widgets/VoiceStatus.ts](src/widgets/VoiceStatus.ts)
- [src/widgets/WeeklyOpusUsage.ts](src/widgets/WeeklyOpusUsage.ts)
- [src/widgets/WeeklyResetTimer.ts](src/widgets/WeeklyResetTimer.ts)
- [src/widgets/WeeklySonnetUsage.ts](src/widgets/WeeklySonnetUsage.ts)
- [src/widgets/WeeklyUsage.ts](src/widgets/WeeklyUsage.ts)
- [src/widgets/__tests__/BlockResetTimer.test.ts](src/widgets/__tests__/BlockResetTimer.test.ts)
- [src/widgets/__tests__/BlockTimer.test.ts](src/widgets/__tests__/BlockTimer.test.ts)
- [src/widgets/__tests__/CacheWidgets.test.ts](src/widgets/__tests__/CacheWidgets.test.ts)
- [src/widgets/__tests__/ClaudeAccountEmail.test.ts](src/widgets/__tests__/ClaudeAccountEmail.test.ts)
- [src/widgets/__tests__/ClaudeStatus.test.ts](src/widgets/__tests__/ClaudeStatus.test.ts)
- [src/widgets/__tests__/CompactionCounter.test.ts](src/widgets/__tests__/CompactionCounter.test.ts)
- [src/widgets/__tests__/ContextBar.test.ts](src/widgets/__tests__/ContextBar.test.ts)
- [src/widgets/__tests__/ContextPercentage.test.ts](src/widgets/__tests__/ContextPercentage.test.ts)
- [src/widgets/__tests__/ContextPercentageUsable.test.ts](src/widgets/__tests__/ContextPercentageUsable.test.ts)
- [src/widgets/__tests__/ExtraUsageRemaining.test.ts](src/widgets/__tests__/ExtraUsageRemaining.test.ts)
- [src/widgets/__tests__/ExtraUsageUsed.test.ts](src/widgets/__tests__/ExtraUsageUsed.test.ts)
- [src/widgets/__tests__/ExtraUsageUtilization.test.ts](src/widgets/__tests__/ExtraUsageUtilization.test.ts)
- [src/widgets/__tests__/FableWeeklyUsage.test.ts](src/widgets/__tests__/FableWeeklyUsage.test.ts)
- [src/widgets/__tests__/FreeMemory.test.ts](src/widgets/__tests__/FreeMemory.test.ts)
- [src/widgets/__tests__/GitBranch.test.ts](src/widgets/__tests__/GitBranch.test.ts)
- [src/widgets/__tests__/GitChanges.test.ts](src/widgets/__tests__/GitChanges.test.ts)
- [src/widgets/__tests__/GitCiStatus.test.ts](src/widgets/__tests__/GitCiStatus.test.ts)
- [src/widgets/__tests__/GitCleanStatus.test.ts](src/widgets/__tests__/GitCleanStatus.test.ts)
- [src/widgets/__tests__/GitDeletions.test.ts](src/widgets/__tests__/GitDeletions.test.ts)
- [src/widgets/__tests__/GitInsertions.test.ts](src/widgets/__tests__/GitInsertions.test.ts)
- [src/widgets/__tests__/GitPr.test.ts](src/widgets/__tests__/GitPr.test.ts)
- [src/widgets/__tests__/GitRootDir.test.ts](src/widgets/__tests__/GitRootDir.test.ts)
- [src/widgets/__tests__/GitStagedFiles.test.ts](src/widgets/__tests__/GitStagedFiles.test.ts)
- [src/widgets/__tests__/GitUnstagedFiles.test.ts](src/widgets/__tests__/GitUnstagedFiles.test.ts)
- [src/widgets/__tests__/GitUntrackedFiles.test.ts](src/widgets/__tests__/GitUntrackedFiles.test.ts)
- [src/widgets/__tests__/GitWidgetSharedBehavior.test.ts](src/widgets/__tests__/GitWidgetSharedBehavior.test.ts)
- [src/widgets/__tests__/GitWorktree.test.ts](src/widgets/__tests__/GitWorktree.test.ts)
- [src/widgets/__tests__/JjBookmarks.test.ts](src/widgets/__tests__/JjBookmarks.test.ts)
- [src/widgets/__tests__/JjChanges.test.ts](src/widgets/__tests__/JjChanges.test.ts)
- [src/widgets/__tests__/JjDeletions.test.ts](src/widgets/__tests__/JjDeletions.test.ts)
- [src/widgets/__tests__/JjDescription.test.ts](src/widgets/__tests__/JjDescription.test.ts)
- [src/widgets/__tests__/JjInsertions.test.ts](src/widgets/__tests__/JjInsertions.test.ts)
- [src/widgets/__tests__/JjRevision.test.ts](src/widgets/__tests__/JjRevision.test.ts)
- [src/widgets/__tests__/JjRootDir.test.ts](src/widgets/__tests__/JjRootDir.test.ts)
- [src/widgets/__tests__/JjWidgetSharedBehavior.test.ts](src/widgets/__tests__/JjWidgetSharedBehavior.test.ts)
- [src/widgets/__tests__/JjWorkspace.test.ts](src/widgets/__tests__/JjWorkspace.test.ts)
- [src/widgets/__tests__/Model.test.ts](src/widgets/__tests__/Model.test.ts)
- [src/widgets/__tests__/RemoteControlStatus.test.ts](src/widgets/__tests__/RemoteControlStatus.test.ts)
- [src/widgets/__tests__/SandboxStatus.test.ts](src/widgets/__tests__/SandboxStatus.test.ts)
- [src/widgets/__tests__/SessionName.test.ts](src/widgets/__tests__/SessionName.test.ts)
- [src/widgets/__tests__/SessionUsage.test.ts](src/widgets/__tests__/SessionUsage.test.ts)
- [src/widgets/__tests__/Skills.test.ts](src/widgets/__tests__/Skills.test.ts)
- [src/widgets/__tests__/SpeedWidgets.test.ts](src/widgets/__tests__/SpeedWidgets.test.ts)
- [src/widgets/__tests__/ThinkingEffort.test.ts](src/widgets/__tests__/ThinkingEffort.test.ts)
- [src/widgets/__tests__/TokensWidgets.test.ts](src/widgets/__tests__/TokensWidgets.test.ts)
- [src/widgets/__tests__/VimMode.test.ts](src/widgets/__tests__/VimMode.test.ts)
- [src/widgets/__tests__/VoiceStatus.test.ts](src/widgets/__tests__/VoiceStatus.test.ts)
- [src/widgets/__tests__/WeeklyOpusUsage.test.ts](src/widgets/__tests__/WeeklyOpusUsage.test.ts)
- [src/widgets/__tests__/WeeklyResetTimer.test.ts](src/widgets/__tests__/WeeklyResetTimer.test.ts)
- [src/widgets/__tests__/WeeklySonnetUsage.test.ts](src/widgets/__tests__/WeeklySonnetUsage.test.ts)
- [src/widgets/__tests__/WeeklyUsage.test.ts](src/widgets/__tests__/WeeklyUsage.test.ts)
- [src/widgets/__tests__/shared/currency.test.ts](src/widgets/__tests__/shared/currency.test.ts)
- [src/widgets/shared/cache-metrics.ts](src/widgets/shared/cache-metrics.ts)
- [src/widgets/shared/context-slider.ts](src/widgets/shared/context-slider.ts)
- [src/widgets/shared/currency.ts](src/widgets/shared/currency.ts)
- [src/widgets/shared/max-width.tsx](src/widgets/shared/max-width.tsx)
- [src/widgets/shared/metadata.ts](src/widgets/shared/metadata.ts)
- [src/widgets/shared/speed-widget.tsx](src/widgets/shared/speed-widget.tsx)

</details>



This page documents the standard widgets included with `ccstatusline` that provide essential status information. These widgets offer ready-to-use functionality for displaying tokens, context usage, session timing, git information, and model details without requiring custom configuration.

For information about the core widget interface and registration system, see [Widget Interface and Registry](4.1). For custom widgets and extensibility patterns, see [Custom and Advanced Widgets](4.3).

## Widget Categories Overview

`ccstatusline` includes several categories of built-in widgets that extract and display different types of status information:

```mermaid
graph TB
    subgraph "Built-in Widget Categories"
        TokenWidgets["Token & Context Widgets<br/>ContextPercentageWidget<br/>ContextPercentageUsableWidget<br/>CompactionCounterWidget"]
        SessionWidgets["Usage & Timer Widgets<br/>BlockResetTimerWidget<br/>WeeklyResetTimerWidget<br/>SessionUsageWidget"]
        GitWidgets["Git Information Widgets<br/>GitBranchWidget<br/>GitWorktreeWidget<br/>GitChangesWidget"]
        SystemWidgets["System Widgets<br/>CurrentWorkingDirWidget<br/>FreeMemoryWidget<br/>ThinkingEffortWidget"]
    end
    
    subgraph "Data Sources"
        TokenMetrics["context.tokenMetrics<br/>contextLength, totalTokens"]
        UsageData["context.usageData<br/>sessionUsage, weeklyUsage"]
        GitData["Git CLI / Repository<br/>branch, worktree, changes"]
        ProcessData["Node.js / OS<br/>cwd, memory"]
        Transcript["session.jsonl<br/>compact_boundary markers"]
        ClaudeSettings["~/.claude/config.json<br/>effortLevel"]
    end
    
    subgraph "Widget Features"
        RawValue["Raw Value Support<br/>supportsRawValue()"]
        ColorSupport["Color Support<br/>supportsColors()"]
        CustomKeybinds["Custom Keybinds<br/>getCustomKeybinds()"]
        DisplayModes["Display Modes<br/>metadata.display"]
    end
    
    TokenWidgets --> TokenMetrics
    TokenWidgets --> Transcript
    SessionWidgets --> UsageData
    GitWidgets --> GitData
    SystemWidgets --> ProcessData
    SystemWidgets --> ClaudeSettings
    
    TokenWidgets --> RawValue
    SessionWidgets --> RawValue
    TokenWidgets --> ColorSupport
    SessionWidgets --> CustomKeybinds
```

Sources: [src/widgets/ContextPercentage.ts:25-80](), [src/widgets/WeeklyResetTimer.ts:128-214](), [src/widgets/GitBranch.ts:68-147](), [src/widgets/CompactionCounter.ts:167-200](), [src/widgets/ThinkingEffort.ts:60-80]()

## Token and Context Widgets

Token widgets display information about context window usage and token consumption, drawing data from `context.tokenMetrics` and `context.data.context_window` [src/types/StatusJSON.ts:50-65]().

### ContextPercentageWidget

The `ContextPercentageWidget` calculates and displays what percentage of the context window is currently used. It automatically detects the model's context window size (e.g., 200k for Sonnet 3.5, 1M for Sonnet 4.5).

| Property | Value |
|----------|--------|
| Class | `ContextPercentageWidget` |
| Default Color | `blue` |
| Description | Shows percentage of context window used or remaining |
| Raw Value Support | Yes |
| Custom Keybinds | `u` - toggle used/remaining, `s` - toggle slider |

**Key Implementation Details:**
- **Dynamic Context Detection**: Uses `calculateContextPercentageMetrics` to determine limits based on model ID [src/widgets/ContextPercentage.ts:52-52]().
- **Inversion Support**: Can be toggled to show "Context Left" instead of "Context Used" via metadata `inverse` flag [src/widgets/ContextPercentage.ts:49-50]().
- **Slider Integration**: Supports a visual progress bar (slider) via shared utility `renderContextSlider` [src/widgets/ContextPercentage.ts:55-55]().

### CompactionCounterWidget

Displays the number of times the conversation context has been summarized (compacted) by Claude Code. This widget tracks `compact_boundary` markers in the transcript [src/widgets/CompactionCounter.ts:158-160]().

| Property | Value |
|----------|--------|
| Class | `CompactionCounterWidget` |
| Default Color | `yellow` |
| Category | `Context` |

**Implementation Details:**
- **Metric Selection**: Can be configured to show total count, or specific values like `auto`, `manual`, or `reclaimed` tokens [src/widgets/CompactionCounter.ts:51-53]().
- **Reclaimed Suffix**: Optionally displays the volume of tokens reclaimed using `formatReclaimedSuffix` [src/widgets/CompactionCounter.ts:114-120]().
- **Nerd Font Support**: Includes a specific glyph `\uF021` for Nerd Font users [src/widgets/CompactionCounter.ts:36-36]().

Sources: [src/widgets/CompactionCounter.ts:155-171](), [src/utils/jsonl.ts:7-16](), [src/types/StatusJSON.ts:50-65]()

## Usage and Timer Widgets

These widgets track API usage quotas and reset times provided by the Claude Code CLI via the `StatusJSON` rate limit fields [src/types/StatusJSON.ts:74-79]().

### WeeklyResetTimerWidget

Displays the time remaining until the weekly API usage quota resets.

| Property | Value |
|----------|--------|
| Class | `WeeklyResetTimerWidget` |
| Default Color | `brightBlue` |
| Category | `Usage` |

**Rendering Logic:**
- **Data Resolution**: Uses `resolveWeeklyUsageWindow` to calculate elapsed/remaining percentages [src/widgets/WeeklyResetTimer.ts:187-187]().
- **Date Mode**: Can switch from a relative countdown to an absolute timestamp via `isUsageDateMode` [src/widgets/WeeklyResetTimer.ts:176-176]().
- **Localization**: Supports custom timezones and locales via `getUsageTimezone` and `getUsageLocale` [src/widgets/WeeklyResetTimer.ts:202-203]().

### BlockResetTimerWidget

Displays time remaining until the current 5-hour usage block resets [src/widgets/BlockResetTimer.ts:59-59]().

| Property | Value |
|----------|--------|
| Class | `BlockResetTimerWidget` |
| Default Color | `brightBlue` |
| Fallback | Uses `resolveUsageWindowWithFallback` to handle missing API data using local metrics [src/widgets/BlockResetTimer.ts:133-133]().

Sources: [src/widgets/WeeklyResetTimer.ts:127-131](), [src/widgets/BlockResetTimer.ts:57-61](), [src/utils/usage.ts:17-21]()

## Git Information Widgets

Git widgets extract information from the local repository using the `git` CLI and a persistent caching mechanism [src/utils/git.ts:44-57]().

### GitBranchWidget

Displays the current Git branch name and optionally provides a clickable link to the remote repository.

| Property | Value |
|----------|--------|
| Class | `GitBranchWidget` |
| Default Color | `magenta` |
| Features | OSC 8 Hyperlinks, Symbol overrides |

### GitChangesWidget

Displays the count of staged, unstaged, and untracked changes.

**Implementation Details:**
- **Data Source**: Uses `getGitFileStatusCounts` which parses the output of `git status --porcelain` [src/utils/git.ts:14-18]().
- **Caching**: Leverages `PersistentGitCache` to avoid redundant shell executions, keyed by repository `HEAD` and `index` mtimes [src/utils/git.ts:162-175]().

Sources: [src/utils/git.ts:9-37](), [src/widgets/GitBranch.ts:68-147](), [src/utils/__tests__/git.test.ts:165-198]()

## System and Core Widgets

### ThinkingEffortWidget

Displays the current thinking effort level (e.g., `low`, `medium`, `high`, `max`) [src/widgets/ThinkingEffort.ts:60-64]().

```mermaid
graph TD
    subgraph "Thinking Effort Resolution"
        Start[resolveThinkingEffort]
        Status[resolveFromStatusJson]
        Transcript[getTranscriptThinkingEffort]
        Settings[resolveFromClaudeSettings]
        
        Start --> Status
        Status -- "undefined" --> Transcript
        Transcript -- "undefined" --> Settings
        Settings -- "undefined" --> Final[null / default]
    end
```

**Data Hierarchy:**
1.  **Status JSON**: Priority source from the active CLI session [src/widgets/ThinkingEffort.ts:39-42]().
2.  **Transcript**: Extracted from the `.jsonl` session log [src/widgets/ThinkingEffort.ts:44-46]().
3.  **Global Settings**: Read from `~/.claude/config.json` via `loadClaudeSettingsSync` [src/widgets/ThinkingEffort.ts:27-36]().

### CurrentWorkingDirWidget

Displays the current working directory, with several formatting options to save space.

| Feature | Description |
|---------|-------------|
| `abbreviateHome` | Replaces the user's home directory path with `~` [src/widgets/CurrentWorkingDir.tsx:156-158](). |
| `segments` | Limits the number of path components shown (e.g., `~/.../Projects/app`) [src/widgets/CurrentWorkingDir.tsx:161-177](). |
| `fishStyle` | Shortens parent directories to a single character [src/widgets/CurrentWorkingDir.tsx:152-153](). |

Sources: [src/widgets/ThinkingEffort.ts:18-51](), [src/widgets/CurrentWorkingDir.tsx:27-52](), [src/utils/claude-settings.ts:8-8]()

---

# Page: Custom and Advanced Widgets

# Custom and Advanced Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tui/components/ItemsEditor.tsx](src/tui/components/ItemsEditor.tsx)
- [src/tui/components/items-editor/__tests__/input-handlers.test.ts](src/tui/components/items-editor/__tests__/input-handlers.test.ts)
- [src/tui/components/items-editor/input-handlers.ts](src/tui/components/items-editor/input-handlers.ts)
- [src/types/Widget.ts](src/types/Widget.ts)
- [src/utils/__tests__/hyperlink.test.ts](src/utils/__tests__/hyperlink.test.ts)
- [src/utils/__tests__/input-guards.test.ts](src/utils/__tests__/input-guards.test.ts)
- [src/utils/__tests__/renderer-exclude-auto-align.test.ts](src/utils/__tests__/renderer-exclude-auto-align.test.ts)
- [src/utils/hyperlink.ts](src/utils/hyperlink.ts)
- [src/utils/input-guards.ts](src/utils/input-guards.ts)
- [src/widgets/CurrentWorkingDir.tsx](src/widgets/CurrentWorkingDir.tsx)
- [src/widgets/CustomCommand.tsx](src/widgets/CustomCommand.tsx)
- [src/widgets/CustomText.tsx](src/widgets/CustomText.tsx)
- [src/widgets/GitRootDir.ts](src/widgets/GitRootDir.ts)
- [src/widgets/Link.tsx](src/widgets/Link.tsx)
- [src/widgets/__tests__/GitWidgetSharedBehavior.test.ts](src/widgets/__tests__/GitWidgetSharedBehavior.test.ts)
- [src/widgets/shared/max-width.tsx](src/widgets/shared/max-width.tsx)
- [src/widgets/shared/symbol-override.tsx](src/widgets/shared/symbol-override.tsx)

</details>



This document covers the extensible custom widget system in ccstatusline, focusing on user-configurable widgets that allow dynamic content, shell command execution, and advanced formatting patterns. For information about the core widget interface and registry system, see [4.1 Widget Interface and Registry](). For standard built-in widgets like model info and git status, see [4.2 Built-in Widgets]().

## Custom Widget Types

ccstatusline provides several custom widget types that allow users to extend the status line with personalized content or interactive elements:

| Widget Type | Purpose | Key Properties |
|-------------|---------|---------------|
| `Custom Text` | Static text display with emoji/grapheme support | `customText` |
| `Custom Command` | Shell command output with JSON input | `commandPath`, `timeout`, `maxWidth`, `preserveColors` |
| `Link` | Clickable terminal URL (OSC 8) | `metadata.url`, `metadata.text` |

Sources: [src/types/Widget.ts:7-27](), [src/widgets/CustomText.tsx:22-26](), [src/widgets/CustomCommand.tsx:21-25]()

## Custom Command Widget Architecture

The `CustomCommandWidget` class implements the full `Widget` interface and provides sophisticated command execution with configurable timeout, output processing, and error handling.

### Command Execution and Data Flow

```mermaid
graph LR
    subgraph "Input Data Space"
        RenderContext["RenderContext.data"]
        TerminalWidth["context.terminalWidth"]
    end
    
    subgraph "CustomCommandWidget.render()"
        JSONStringify["JSON.stringify(...)"]
        ExecSync["execSync(item.commandPath)"]
        StdinPipe["stdio: ['pipe', 'pipe', 'ignore']"]
        OutputCapture["stdout.trim()"]
    end
    
    subgraph "Output Processing"
        ANSIFilter["getVisibleText()"]
        WidthCheck["maxWidth Truncation"]
        ErrorCatch["Error Handler"]
    end
    
    subgraph "Terminal Output"
        ProcessedText["Visible String"]
        ErrorMessage["[Error Message]"]
    end
    
    RenderContext --> JSONStringify
    TerminalWidth --> JSONStringify
    JSONStringify --> StdinPipe
    StdinPipe --> ExecSync
    ExecSync --> OutputCapture
    
    OutputCapture --> ANSIFilter
    ANSIFilter --> WidthCheck
    WidthCheck --> ProcessedText
    
    ExecSync --> ErrorCatch
    ErrorCatch --> ErrorMessage
```

The command receives the complete Claude Code JSON data via `stdin` [src/widgets/CustomCommand.tsx:68-75](). If available, the `terminalWidth` is injected into the JSON payload as `terminal_width` [src/widgets/CustomCommand.tsx:63-67](), allowing external scripts to adapt their output to the terminal size. By default, ANSI codes are stripped unless `preserveColors` is enabled [src/widgets/CustomCommand.tsx:78-81]().

Sources: [src/widgets/CustomCommand.tsx:57-112]()

### Error Handling

The widget implements comprehensive error handling for various execution scenarios, mapping system errors to user-friendly status line messages [src/widgets/CustomCommand.tsx:88-109]():

| Error Code | Display Message | Description |
|------------|-----------------|-------------|
| `ENOENT` | `[Cmd not found]` | Command path doesn't exist |
| `ETIMEDOUT` | `[Timeout]` | Command exceeded timeout limit (default 1000ms) |
| `EACCES` | `[Permission denied]` | Insufficient execution permissions |
| `signal` | `[Signal: ...]` | Process killed by an external signal (e.g., SIGTERM) |
| `status` | `[Exit: N]` | Command returned a non-zero exit status |

Sources: [src/widgets/CustomCommand.tsx:96-106]()

## Path Manipulation (CWD Widget)

The `CurrentWorkingDirWidget` provides complex path manipulation logic to optimize terminal real estate:

```mermaid
graph TD
    subgraph "Path Logic Space"
        CWD["context.data.cwd"]
        AbbrHome["abbreviateHomeDir()"]
        FishStyle["abbreviatePath()"]
        Segments["Segment Truncation"]
    end

    subgraph "Code Entities"
        CWDWidget["CurrentWorkingDirWidget.render()"]
        Metadata["item.metadata"]
    end

    CWD --> CWDWidget
    Metadata -- "fishStyle: true" --> FishStyle
    Metadata -- "abbreviateHome: true" --> AbbrHome
    Metadata -- "segments: N" --> Segments
    
    FishStyle --> FinalPath["displayPath"]
    AbbrHome --> Segments
    Segments --> FinalPath
```

- **Home Abbreviation**: Replaces the home directory with `~` [src/widgets/CurrentWorkingDir.tsx:156-158]().
- **Segment Truncation**: Shows only the last `N` directory segments, preserving the `~` prefix if applicable [src/widgets/CurrentWorkingDir.tsx:161-177]().
- **Fish-style**: Abbreviates parent directories to single characters (e.g., `/Users/dev/project` becomes `/U/d/project`) [src/widgets/CurrentWorkingDir.tsx:152-153]().

Sources: [src/widgets/CurrentWorkingDir.tsx:114-178]()

## Shared Advanced Patterns

Advanced widgets leverage shared utilities to provide consistent behavior for glyphs, alignment, and URL linking.

### Symbol and Glyph Overrides
The `symbol-override.tsx` utility allows widgets to expose a `(g)lyph` keybind for customizing icons [src/widgets/shared/symbol-override.tsx:20-24]().
- **Single Slot**: Used by simple widgets like `CurrentWorkingDirWidget` to override the primary icon [src/widgets/shared/symbol-override.tsx:84-86]().
- **Multi-Slot**: Allows complex widgets to independently customize multiple icons (e.g. "Ahead" vs "Behind") [src/widgets/shared/symbol-override.tsx:88-90]().
- **Grapheme Support**: The editor uses `Intl.Segmenter` to ensure multi-byte emojis are handled as single units [src/widgets/shared/symbol-override.tsx:93-106]().

### IDE Hyperlinking
Widgets like `GitRootDirWidget` can generate clickable OSC 8 terminal links to open files or directories in an IDE (VS Code or Cursor) [src/widgets/GitRootDir.ts:94-96](). This is managed via `metadata.linkToIDE` [src/widgets/GitRootDir.ts:130-141]().

### Auto-Align Exemption
In Powerline mode, the renderer typically aligns widgets across lines. However, a widget can be exempted from this behavior by setting `excludeFromAutoAlign: true` [src/types/Widget.ts:25](). This causes the alignment engine to ignore that widget and the remainder of its line when calculating column widths [src/utils/__tests__/renderer-exclude-auto-align.test.ts:42-53]().

Sources: [src/widgets/shared/symbol-override.tsx:1-170](), [src/widgets/GitRootDir.ts:44-164](), [src/utils/__tests__/renderer-exclude-auto-align.test.ts:1-105]()

## Widget Editor Interface and Actions

Custom widgets define their own interactive editors via `renderEditor()` and provide specialized keyboard shortcuts.

| Widget | Key | Action | Description |
|--------|-----|--------|-------------|
| **Custom Command** | `e` | `edit-command` | Edit the shell command path [src/widgets/CustomCommand.tsx:116]() |
| | `w` | `edit-width` | Set maximum output width [src/widgets/CustomCommand.tsx:117]() |
| | `t` | `edit-timeout` | Configure execution timeout (ms) [src/widgets/CustomCommand.tsx:118]() |
| | `p` | `toggle-preserve` | Toggle ANSI color preservation [src/widgets/CustomCommand.tsx:119]() |
| **Custom Text** | `e` | `edit-text` | Edit display text (grapheme-aware) [src/widgets/CustomText.tsx:39]() |
| **Git Root Dir** | `l` | `toggle-link` | Cycle between IDE link modes (VS Code, Cursor, None) [src/widgets/GitRootDir.ts:115]() |
| | `w` | `edit-max-width` | Truncate long repository names [src/widgets/GitRootDir.ts:116]() |

Sources: [src/widgets/CustomCommand.tsx:114-121](), [src/widgets/CustomText.tsx:37-43](), [src/widgets/GitRootDir.ts:113-118]()

---

# Page: TUI System

# TUI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tui/App.tsx](src/tui/App.tsx)
- [src/tui/__tests__/App.test.ts](src/tui/__tests__/App.test.ts)
- [src/tui/components/ItemsEditor.tsx](src/tui/components/ItemsEditor.tsx)
- [src/tui/components/MainMenu.tsx](src/tui/components/MainMenu.tsx)
- [src/tui/components/index.ts](src/tui/components/index.ts)
- [src/tui/components/items-editor/__tests__/input-handlers.test.ts](src/tui/components/items-editor/__tests__/input-handlers.test.ts)
- [src/tui/components/items-editor/input-handlers.ts](src/tui/components/items-editor/input-handlers.ts)
- [src/types/Widget.ts](src/types/Widget.ts)
- [src/utils/__tests__/renderer-exclude-auto-align.test.ts](src/utils/__tests__/renderer-exclude-auto-align.test.ts)
- [src/widgets/CustomCommand.tsx](src/widgets/CustomCommand.tsx)

</details>



The TUI (Terminal User Interface) System provides an interactive configuration interface for `ccstatusline`, built on React and [Ink](https://github.com/vadimdemedes/ink). It allows users to configure status line widgets, colors, powerline settings, and installation options through a terminal-based interface with keyboard navigation and real-time preview.

For details about the underlying widget architecture that the TUI configures, see [Widget System](#4). For information about the CLI entry point that launches the TUI, see [CLI Entry Point](#3.1).

## Overview

The TUI system transforms the complex task of configuring status line widgets into an intuitive, interactive experience. Rather than manually editing JSON configuration files, users can navigate through structured menus, add and remove widgets with keyboard shortcuts, and see live previews of their changes.

The system is implemented as a collection of React components in `src/tui/components/` that render to the terminal via Ink. The `App` component in `src/tui/App.tsx` serves as the central state manager, coordinating transitions between different screens like the `MainMenu`, `ItemsEditor`, and `ColorMenu` [src/tui/App.tsx:114-132]().

## TUI Architecture

The TUI system follows a component-based architecture with clear separation between navigation, editing, and state management concerns. The `App` component manages the top-level `AppScreen` state and handles persistence via `saveSettings` and `saveInstallationMetadata` [src/tui/App.tsx:43-44]().

### TUI Entity Map
This diagram maps high-level TUI concepts to their specific code implementations.

```mermaid
graph TB
    subgraph "TUI Entry Points"
        CLI["CLI Entry Point<br/>src/ccstatusline.ts"]
        TUILauncher["App Component<br/>src/tui/App.tsx"]
    end
    
    subgraph "React/Ink Framework"
        InkRuntime["Ink Runtime<br/>ink:2-8"]
        ReactComponents["React Components<br/>src/tui/components/"]
        UseInputHook["useInput Hook<br/>ink:7"]
    end
    
    subgraph "Core TUI Components"
        MainMenu["MainMenu<br/>src/tui/components/MainMenu.tsx"]
        ItemsEditor["ItemsEditor<br/>src/tui/components/ItemsEditor.tsx"]
        LineSelector["LineSelector<br/>src/tui/components/LineSelector.tsx"]
        InstallMenu["InstallMenu<br/>src/tui/components/InstallMenu.tsx"]
    end
    
    subgraph "State Management"
        SettingsState["Settings State<br/>src/types/Settings.ts"]
        AppScreenState["AppScreen Type<br/>src/tui/App.tsx:114"]
        ConfirmState["ConfirmDialogState<br/>src/tui/App.tsx:136"]
    end
    
    subgraph "External Integration"
        WidgetRegistry["Widget Registry<br/>src/utils/widgets.ts"]
        ConfigUtil["Config Utilities<br/>src/utils/config.ts"]
        ClaudeSettings["Claude Settings<br/>src/utils/claude-settings.ts"]
    end
    
    CLI --> TUILauncher
    TUILauncher --> InkRuntime
    InkRuntime --> ReactComponents
    ReactComponents --> UseInputHook
    
    ReactComponents --> MainMenu
    ReactComponents --> ItemsEditor
    ReactComponents --> LineSelector
    ReactComponents --> InstallMenu
    
    MainMenu --> AppScreenState
    SettingsState --> TUILauncher
    TUILauncher --> ConfigUtil
    TUILauncher --> ClaudeSettings
```

Sources: [src/tui/App.tsx:1-132](), [src/tui/components/MainMenu.tsx:15-28](), [src/tui/components/ItemsEditor.tsx:63-68](), [src/tui/components/index.ts:1-19]()

## Component Interaction Flow

The TUI components interact through a well-defined navigation and state management pattern. Navigation is primarily driven by callbacks like `onSelect`, `onUpdate`, and `onBack` passed from the parent `App` component to its children [src/tui/components/MainMenu.tsx:31](), [src/tui/components/ItemsEditor.tsx:49-50]().

### Navigation Data Flow
This diagram illustrates how user input flows from the keyboard through the component hierarchy to update the system state.

```mermaid
graph LR
    subgraph "User Input Flow"
        KeyboardInput["Keyboard Input<br/>Arrow Keys, Enter, ESC"]
        UseInputHook["useInput Hook<br/>ink:7"]
        InputHandlers["Input Handlers<br/>src/tui/components/items-editor/input-handlers.ts"]
    end
    
    subgraph "Navigation Pattern"
        MainMenuComponent["MainMenu Component<br/>onSelect Callback"]
        ItemsEditorComponent["ItemsEditor Component<br/>onUpdate Callback"]
        ScreenTransition["Screen Transition<br/>setScreen State Change"]
    end
    
    subgraph "Persistence"
        SaveSettings["saveSettings<br/>src/utils/config.ts:44"]
        InstallMetadata["saveInstallationMetadata<br/>src/utils/config.ts:43"]
    end
    
    KeyboardInput --> UseInputHook
    UseInputHook --> InputHandlers
    InputHandlers --> MainMenuComponent
    MainMenuComponent --> ScreenTransition
    ScreenTransition --> ItemsEditorComponent
    
    ItemsEditorComponent --> SaveSettings
    ScreenTransition --> InstallMetadata
```

Sources: [src/tui/components/items-editor/input-handlers.ts:135-153](), [src/tui/components/ItemsEditor.tsx:105-110](), [src/tui/App.tsx:43-44]()

## Key User Interaction Patterns

The TUI system implements several standardized interaction patterns to provide an efficient configuration experience:

### Navigation and Selection
Navigation is standardized using the `List` component, which provides arrow-key navigation and descriptions for menu items [src/tui/components/List.tsx:103-105]().

| Input | Action | Component |
|-------|--------|-----------|
| `↑↓` | Navigate menu items | `List`, `ItemsEditor` |
| `Enter` | Select item or confirm | `List`, `ItemsEditor`, `handlePickerInputMode` |
| `ESC` | Go back or cancel | `ItemsEditor`, `FlowNotice`, `handlePickerInputMode` |
| `a` | Add a new widget | `ItemsEditor` (via `openWidgetPicker`) |
| `d` | Delete selected widget | `ItemsEditor` |
| `m` | Enter Move Mode to reorder | `ItemsEditor` (via `setMoveMode`) |

### Widget Picking and Editing
The `ItemsEditor` provides a sophisticated interface for managing status line content:
*   **Widget Picker**: Allows searching the widget catalog by category or query [src/tui/components/ItemsEditor.tsx:138-154]().
*   **Input Handlers**: Dedicated logic for handling different input modes like `normal`, `move`, and `picker` [src/tui/components/items-editor/input-handlers.ts:19-25]().
*   **Custom Editors**: Widgets can provide their own React components for specialized configuration, such as the `CustomCommandEditor` [src/widgets/CustomCommand.tsx:140-154]().

### Version Safety
The TUI includes a safety check for "pinned" installations. If the running TUI version differs from the version pinned in Claude Code, it prompts the user to update the global package to ensure configuration compatibility [src/tui/App.tsx:241-249]().

Sources: [src/tui/components/ItemsEditor.tsx:63-68](), [src/tui/components/items-editor/input-handlers.ts:153-165](), [src/tui/App.tsx:201-226](), [src/widgets/CustomCommand.tsx:114-125]()

## TUI Child Pages

For more detailed technical information, see the following child pages:

- [TUI Architecture](#5.1) — Detailed look at the React/Ink framework usage, component hierarchy, and the input handling system.
- [Configuration Screens](#5.2) — In-depth guide to specific screens including the `MainMenu`, `ItemsEditor`, `ColorMenu`, and installation management.

Sources: [src/tui/App.tsx:77-101](), [src/tui/components/MainMenu.tsx:82-178]()

---

# Page: TUI Architecture

# TUI Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [patches/ink@6.2.0.patch](patches/ink@6.2.0.patch)
- [src/tui/App.tsx](src/tui/App.tsx)
- [src/tui/__tests__/App.test.ts](src/tui/__tests__/App.test.ts)
- [src/tui/components/LineSelector.tsx](src/tui/components/LineSelector.tsx)
- [src/tui/components/MainMenu.tsx](src/tui/components/MainMenu.tsx)
- [src/tui/components/PowerlineSeparatorEditor.tsx](src/tui/components/PowerlineSeparatorEditor.tsx)
- [src/tui/components/__tests__/PowerlineSetup.test.ts](src/tui/components/__tests__/PowerlineSetup.test.ts)
- [src/tui/components/index.ts](src/tui/components/index.ts)
- [src/utils/__tests__/color-sanitize.test.ts](src/utils/__tests__/color-sanitize.test.ts)
- [src/utils/__tests__/colors-gradient.test.ts](src/utils/__tests__/colors-gradient.test.ts)
- [src/utils/__tests__/gradient.test.ts](src/utils/__tests__/gradient.test.ts)
- [src/utils/ansi.ts](src/utils/ansi.ts)

</details>



This document covers the architecture of ccstatusline's Terminal User Interface (TUI) system, which provides an interactive configuration experience built on React and Ink. The TUI allows users to configure widgets, colors, powerline settings, and Claude Code integration through keyboard-driven menus and editors.

For information about the widget system that the TUI configures, see [Widget System](). For details on configuration file handling, see [Configuration Management]().

## Framework Foundation

The TUI system is built on **Ink**, a React-based framework for creating interactive command-line applications. This enables familiar React patterns like components, hooks, and state management in a terminal environment.

### Core Dependencies

| Library | Purpose | Usage |
|---------|---------|--------|
| `ink` | Terminal React renderer | Core framework for TUI components [src/tui/App.tsx:2-8]() |
| `react` | Component framework | State management and component lifecycle [src/tui/App.tsx:10-14]() |
| `ink-gradient` | Terminal gradients | Visual enhancements for text display [src/tui/App.tsx:9]() |
| `chalk` | Terminal styling | Color level management [src/tui/App.tsx:1]() |

The TUI framework leverages React's component model to create reusable, stateful terminal interfaces with declarative rendering. A custom patch is applied to `ink` to ensure consistent backspace behavior across different operating systems, specifically mapping `\x7f` to `backspace` for macOS compatibility [patches/ink@6.2.0.patch:1-17]().

**Sources:** [src/tui/App.tsx:1-14](), [patches/ink@6.2.0.patch:1-17]()

## Component Architecture

The TUI follows a hierarchical component structure where the root `App` component manages global state and routing, while specialized components handle specific configuration screens.

### TUI Component Hierarchy

```mermaid
graph TD
    subgraph "TUI Application Entry"
        App["App.tsx (Root Component)"]
    end
    
    subgraph "Screen Routing (AppScreen Type)"
        App -- "state: screen" --> Router["Screen Switch Logic"]
    end

    subgraph "Screen Components"
        Router -- "'main'" --> MainMenu["MainMenu.tsx"]
        Router -- "'items'" --> ItemsEditor["ItemsEditor.tsx"]
        Router -- "'install'" --> InstallMenu["InstallMenu.tsx"]
        Router -- "'colors'" --> ColorMenu["ColorMenu.tsx"]
        Router -- "'powerline'" --> PowerlineSetup["PowerlineSetup.tsx"]
        Router -- "'confirm'" --> ConfirmDialog["ConfirmDialog.tsx"]
        Router -- "'lines'" --> LineSelector["LineSelector.tsx"]
    end
    
    subgraph "Shared Utilities"
        MainMenu --> List["List.tsx (Base Menu)"]
        InstallMenu --> List
        LineSelector --> List
    end

    subgraph "State Management"
        App -- "useState" --> SettingsState["Settings (from loadSettings)"]
        App -- "useState" --> ClaudeState["Claude Status (from loadClaudeStatusLineState)"]
    end
```

The `App` component acts as the central controller, holding the master `Settings` object and managing the current `AppScreen` state [src/tui/App.tsx:114-132](). It handles the transition between various screens like `main`, `lines`, `colors`, and `powerline` [src/tui/App.tsx:114-132]().

**Sources:** [src/tui/App.tsx:107-132](), [src/tui/components/index.ts:1-19]()

### Data Flow and Initialization

On startup, the TUI initializes by loading both application settings and the current state of the Claude Code integration.

1.  **Settings Loading**: `loadSettings()` fetches the user configuration [src/tui/App.tsx:42]().
2.  **Claude Integration**: `loadClaudeStatusLineState()` retrieves the existing status line command and refresh interval from Claude's own config files [src/tui/App.tsx:76]().
3.  **Environment Detection**: The system inspects global command resolution and package installations to detect Bun, NPX, and existing `ccstatusline` versions [src/tui/App.tsx:48-59]().

**Sources:** [src/tui/App.tsx:42-76](), [src/tui/claude-status.ts:1-24]()

## Input Handling System

Input handling is decentralized but follows a consistent pattern using Ink's `useInput` hook.

### Input Handling Architecture

```mermaid
graph TD
    subgraph "Global Input (App.tsx)"
        CtrlC["Ctrl+C: exit()"]
        EscGlobal["ESC: Navigation/Back"]
    end
    
    subgraph "Component Input"
        ListNav["List.tsx: ↑/↓ Navigation"]
        EscBack["ESC: onBack/onCancel"]
        EnterSelect["Enter: onSelect"]
    end
    
    subgraph "Complex Editors"
        LineNav["LineSelector.tsx: 'a' (add), 'd' (delete), 'm' (move)"]
        PowerlineNav["PowerlineSeparatorEditor.tsx: Hex input mode"]
    end

    GlobalInput["useInput Hook"] --> CtrlC
    
    ComponentInput["useInput Hook"] --> ListNav
    ComponentInput --> EscBack
    ComponentInput --> EnterSelect
    
    SpecificInput["useInput Hook"] --> LineNav
    SpecificInput --> PowerlineNav
```

The `LineSelector` component handles specific keys for editing status lines: `a` for appending, `d` for deleting, and `m` for entering move mode [src/tui/components/LineSelector.tsx:128-144](). The `PowerlineSeparatorEditor` implements a specialized `hexInputMode` that allows users to type raw Unicode hex codes (e.g., `E0B0`) to customize separators [src/tui/components/PowerlineSeparatorEditor.tsx:114-144]().

**Sources:** [src/tui/components/LineSelector.tsx:128-149](), [src/tui/components/PowerlineSeparatorEditor.tsx:113-167](), [patches/ink@6.2.0.patch:1-17]()

## Navigation and Screen Flow

Navigation is managed by updating the `screen` state in `App.tsx`. The `MainMenu` serves as the primary hub for all configuration actions [src/tui/components/MainMenu.tsx:15-28]().

### Screen Navigation Flow

| Current Screen | Action | Target Screen | Implementation |
| :--- | :--- | :--- | :--- |
| `main` | Select "Edit Lines" | `lines` | [src/tui/components/MainMenu.tsx:89-93]() |
| `main` | Select "Edit Colors" | `colors` | [src/tui/components/MainMenu.tsx:95-99]() |
| `main` | Select "Powerline Setup" | `powerline` | [src/tui/components/MainMenu.tsx:100-105]() |
| `main` | Select "Install" | `install` | [src/tui/components/MainMenu.tsx:59-65]() |
| `lines` | Escape | `main` | [src/tui/components/LineSelector.tsx:146-149]() |

The TUI also handles color sanitization when the user changes terminal color levels (e.g., from Truecolor to ANSI256), ensuring that configuration remains compatible with the selected terminal capabilities [src/utils/__tests__/color-sanitize.test.ts:28-40]().

**Sources:** [src/tui/components/MainMenu.tsx:15-178](), [src/tui/components/LineSelector.tsx:146-149](), [src/tui/App.test.ts:39-67]()

## Powerline and Visual Configuration

The TUI provides a dedicated `PowerlineSetup` interface for configuring visual enhancements.

### Powerline Configuration Logic

```mermaid
graph TD
    subgraph "PowerlineSetup.tsx"
        ThemeSel["getThemeDisplay()"]
        SepSel["getSeparatorDisplay()"]
        CapSel["getCapDisplay()"]
    end
    
    subgraph "PowerlineSeparatorEditor.tsx"
        HexMode["hexInputMode"]
        PresetCycle["Cycle presets (Left/Right)"]
    end
    
    PowerlineSetup -- "Select Separator" --> PowerlineSeparatorEditor
    PowerlineSeparatorEditor -- "onUpdate" --> AppState["App.tsx: settings.powerline"]
```

Users can toggle features like `continueThemeAcrossLines` using the `c` key within the Powerline menu [src/tui/components/__tests__/PowerlineSetup.test.ts:128-181](). The `PowerlineSeparatorEditor` supports cycling through preset glyphs like "Triangle Right" (`\uE0B0`) or "Round Right" (`\uE0B4`) using arrow keys [src/tui/components/PowerlineSeparatorEditor.tsx:51-76](), [src/tui/components/PowerlineSeparatorEditor.tsx:153-167]().

**Sources:** [src/tui/components/PowerlineSetup.tsx:1-222](), [src/tui/components/PowerlineSeparatorEditor.tsx:1-167](), [src/tui/components/__tests__/PowerlineSetup.test.ts:71-126]()

## Installation and Version Guarding

The TUI includes a `PinnedVersionMismatch` guard to prevent configuration corruption. If the running TUI version differs from the version pinned in Claude Code, the user is prompted to update the pinned install or exit [src/tui/App.tsx:228-253]().

### Version Mismatch Detection
The system compares the `installedVersion` (from installation metadata) against the `runningVersion` (the current package version) [src/tui/App.tsx:158-164](). If a mismatch is found, `getPinnedVersionMismatch` returns the details required to render the warning screen [src/tui/App.test.ts:115-127]().

**Sources:** [src/tui/App.tsx:158-253](), [src/tui/App.test.ts:89-181]()

---

# Page: Configuration Screens

# Configuration Screens

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [src/tui/__tests__/claude-status.test.ts](src/tui/__tests__/claude-status.test.ts)
- [src/tui/claude-status.ts](src/tui/claude-status.ts)
- [src/tui/components/ColorMenu.tsx](src/tui/components/ColorMenu.tsx)
- [src/tui/components/ConfirmDialog.tsx](src/tui/components/ConfirmDialog.tsx)
- [src/tui/components/GlobalOverridesMenu.tsx](src/tui/components/GlobalOverridesMenu.tsx)
- [src/tui/components/InstallMenu.tsx](src/tui/components/InstallMenu.tsx)
- [src/tui/components/ItemsEditor.tsx](src/tui/components/ItemsEditor.tsx)
- [src/tui/components/List.tsx](src/tui/components/List.tsx)
- [src/tui/components/PowerlineSetup.tsx](src/tui/components/PowerlineSetup.tsx)
- [src/tui/components/PowerlineThemeSelector.tsx](src/tui/components/PowerlineThemeSelector.tsx)
- [src/tui/components/RefreshIntervalMenu.tsx](src/tui/components/RefreshIntervalMenu.tsx)
- [src/tui/components/StatusLinePreview.tsx](src/tui/components/StatusLinePreview.tsx)
- [src/tui/components/TerminalOptionsMenu.tsx](src/tui/components/TerminalOptionsMenu.tsx)
- [src/tui/components/TerminalWidthMenu.tsx](src/tui/components/TerminalWidthMenu.tsx)
- [src/tui/components/__tests__/ColorMenu.test.tsx](src/tui/components/__tests__/ColorMenu.test.tsx)
- [src/tui/components/__tests__/GlobalOverridesMenu.test.ts](src/tui/components/__tests__/GlobalOverridesMenu.test.ts)
- [src/tui/components/__tests__/InstallMenu.test.tsx](src/tui/components/__tests__/InstallMenu.test.tsx)
- [src/tui/components/__tests__/RefreshIntervalMenu.test.ts](src/tui/components/__tests__/RefreshIntervalMenu.test.ts)
- [src/tui/components/__tests__/StatusLinePreview.test.ts](src/tui/components/__tests__/StatusLinePreview.test.ts)
- [src/tui/components/color-menu/__tests__/mutations.test.ts](src/tui/components/color-menu/__tests__/mutations.test.ts)
- [src/tui/components/color-menu/mutations.ts](src/tui/components/color-menu/mutations.ts)
- [src/tui/components/items-editor/__tests__/input-handlers.test.ts](src/tui/components/items-editor/__tests__/input-handlers.test.ts)
- [src/tui/components/items-editor/input-handlers.ts](src/tui/components/items-editor/input-handlers.ts)
- [src/types/Settings.ts](src/types/Settings.ts)
- [src/types/Widget.ts](src/types/Widget.ts)
- [src/utils/__tests__/powerline-settings.test.ts](src/utils/__tests__/powerline-settings.test.ts)
- [src/utils/__tests__/powerline-theme-index.test.ts](src/utils/__tests__/powerline-theme-index.test.ts)
- [src/utils/__tests__/renderer-dim.test.ts](src/utils/__tests__/renderer-dim.test.ts)
- [src/utils/__tests__/renderer-exclude-auto-align.test.ts](src/utils/__tests__/renderer-exclude-auto-align.test.ts)
- [src/utils/__tests__/renderer-flex-width.test.ts](src/utils/__tests__/renderer-flex-width.test.ts)
- [src/utils/__tests__/renderer-padding-side.test.ts](src/utils/__tests__/renderer-padding-side.test.ts)
- [src/utils/__tests__/separator-index.test.ts](src/utils/__tests__/separator-index.test.ts)
- [src/utils/colors.ts](src/utils/colors.ts)
- [src/utils/powerline-settings.ts](src/utils/powerline-settings.ts)
- [src/utils/powerline-theme-index.ts](src/utils/powerline-theme-index.ts)
- [src/utils/separator-index.ts](src/utils/separator-index.ts)
- [src/widgets/CustomCommand.tsx](src/widgets/CustomCommand.tsx)
- [src/widgets/__tests__/CurrentWorkingDir.test.ts](src/widgets/__tests__/CurrentWorkingDir.test.ts)
- [src/widgets/__tests__/CustomCommand.test.ts](src/widgets/__tests__/CustomCommand.test.ts)

</details>



This document covers the interactive terminal user interface (TUI) configuration screens that allow users to customize ccstatusline settings. These screens provide a menu-driven interface for editing status line widgets, colors, powerline settings, and other configuration options.

For information about the overall TUI architecture and React/Ink framework usage, see [TUI Architecture](src/tui/components/ItemsEditor.tsx:1-6). For details on the underlying configuration data structures and persistence, see [Configuration Management](src/types/Settings.ts:50-95).

## Screen Types and Navigation

The TUI system provides several specialized configuration screens, each handling different aspects of ccstatusline customization. All screens are built using React components with the `ink` terminal rendering framework [src/tui/components/ItemsEditor.tsx:1-6]().

```mermaid
graph TD
    MainMenu["MainMenu.tsx<br/>Primary Navigation"]
    ItemsEditor["ItemsEditor.tsx<br/>Widget Management"]
    ColorMenu["ColorMenu.tsx<br/>Color Configuration"]
    PowerlineSetup["PowerlineSetup.tsx<br/>Font & Cap Config"]
    TerminalConfig["TerminalOptionsMenu.tsx<br/>Display Settings"]
    GlobalOverrides["GlobalOverridesMenu.tsx<br/>System-wide Settings"]
    
    MainMenu --> ItemsEditor
    MainMenu --> ColorMenu
    MainMenu --> PowerlineSetup
    MainMenu --> TerminalConfig
    MainMenu --> GlobalOverrides
    
    ItemsEditor --> ColorMenu
    ItemsEditor --> CustomEditors["Custom Widget Editors<br/>Widget-specific UIs"]
    
    PowerlineSetup --> PowerlineSeparatorEditor["PowerlineSeparatorEditor.tsx<br/>Glyph Picker"]
    PowerlineSetup --> PowerlineThemeSelector["PowerlineThemeSelector.tsx<br/>Theme Gallery"]
    
    ColorMenu --> ConfirmDialog["ConfirmDialog.tsx<br/>Confirmation Prompts"]
```

**Screen Navigation Flow**
Sources: [src/tui/components/ItemsEditor.tsx:63-68](), [src/tui/components/PowerlineSetup.tsx:163-167](), [src/tui/components/ColorMenu.tsx:40-52](), [src/tui/components/GlobalOverridesMenu.tsx:64-79]()

## Items Editor and Widget Picker

The `ItemsEditor` component is the core interface for managing widgets. It utilizes a sophisticated `WidgetPicker` system to add or change widgets with search and categorization capabilities [src/tui/components/ItemsEditor.tsx:138-154]().

```mermaid
graph TD
    subgraph "Widget Picker Logic (input-handlers.ts)"
        PickerState["WidgetPickerState<br/>level: 'category' | 'widget'"]
        Search["filterWidgetCatalog()<br/>Search Query Logic"]
        Normalize["normalizePickerState()<br/>Ensures valid selection"]
    end

    subgraph "Items Editor Interaction (ItemsEditor.tsx)"
        HandlePicker["handlePickerInputMode()<br/>Processes Picker Keys"]
        ApplySelection["applyWidgetPickerSelection()<br/>Updates WidgetItem Array"]
        BGGen["getUniqueBackgroundColor()<br/>Powerline Color Logic"]
    end

    PickerState --> Search
    Search --> Normalize
    Normalize --> HandlePicker
    HandlePicker --> ApplySelection
    ApplySelection --> BGGen
```

**Key Features:**
- **Widget Catalog**: Uses `getWidgetCatalog` to present available widgets grouped by categories like 'Git', 'System', or 'Tokens' [src/tui/components/ItemsEditor.tsx:71-72]().
- **Smart Color Assignment**: When adding widgets in Powerline mode, `getUniqueBackgroundColor` automatically picks colors that don't clash with adjacent segments [src/tui/components/ItemsEditor.tsx:75-103]().
- **Input Modes**: Supports 'Normal', 'Move' (for reordering), and 'Picker' modes managed via `handleNormalInputMode`, `handleMoveInputMode`, and `handlePickerInputMode` [src/tui/components/ItemsEditor.tsx:38-45]().
- **Search and Filter**: The `handlePickerInputMode` function manages real-time filtering as users type in the widget picker, supporting category-level and widget-level search [src/tui/components/items-editor/input-handlers.ts:165-196]().

Sources: [src/tui/components/ItemsEditor.tsx:63-183](), [src/tui/components/items-editor/input-handlers.ts:72-196](), [src/tui/components/items-editor/__tests__/input-handlers.test.ts:58-188]()

## Custom Widget Editors

Some widgets provide their own specialized UI for configuration by implementing the `renderEditor` method in the `Widget` interface [src/types/Widget.ts:56]().

| Widget | Custom Editor Capabilities |
|-----------|----------------|
| `CustomCommandWidget` | Interactive text entry for shell commands, max width, and execution timeouts [src/widgets/CustomCommand.tsx:140-171](). |
| `HideStatesEditor` | Checklist interface for selecting which states (e.g., `no-git`) should cause a widget to hide [src/tui/components/ItemsEditor.tsx:36-37](). |

The `CustomCommandWidget` uses a specific `CustomCommandEditor` component that handles cursor positioning and backspace logic for shell command strings [src/widgets/CustomCommand.tsx:155-171]().

Sources: [src/types/Widget.ts:47-72](), [src/widgets/CustomCommand.tsx:114-171]()

## Powerline Configuration

The `PowerlineSetup` screen manages the visual aesthetics of the status line when using Powerline glyphs. It allows for detailed customization of separators and caps [src/tui/components/PowerlineSetup.tsx:105-140]().

| Component | Responsibility |
|-----------|----------------|
| `PowerlineSetup` | Main entry for Powerline settings; handles font installation and alignment toggles [src/tui/components/PowerlineSetup.tsx:153-207](). |
| `PowerlineSeparatorEditor` | Specialized editor for choosing glyphs or entering custom Unicode hex codes [src/tui/components/PowerlineSetup.tsx:19](). |
| `PowerlineThemeSelector` | Preview built-in powerline themes or copy a theme into custom widget colors [src/tui/components/PowerlineSetup.tsx:20](). |

**Glyph Editing:**
Users can configure `startCaps`, `endCaps`, and internal `separators` [src/tui/components/PowerlineSetup.tsx:110-131](). The system provides presets for common glyphs like Triangle (`\uE0B0`) and Round (`\uE0B4`) [src/tui/components/PowerlineSetup.tsx:38-43]().

Sources: [src/tui/components/PowerlineSetup.tsx:30-207](), [src/types/Settings.ts:80-89]()

## Color Configuration

The `ColorMenu` handles widget styling across different terminal color levels (Basic, 256-color, Truecolor). It supports foreground, background, and gradient configuration [src/tui/components/ColorMenu.tsx:40-67]().

```mermaid
graph LR
    subgraph "Mutation Logic (mutations.ts)"
        SetColor["setWidgetColor()<br/>Update ID-specific style"]
        CycleColor["cycleWidgetColor()<br/>Standard Palette Shift"]
        ResetStyle["resetWidgetStyling()<br/>Revert to default"]
    end

    subgraph "UI Component (ColorMenu.tsx)"
        HexInput["hexInputMode<br/>24-bit RGB support"]
        AnsiInput["ansi256InputMode<br/>0-255 code support"]
        GradMode["gradientMode<br/>Preset & Custom Gradients"]
        StyleToggle["toggleWidgetBold()<br/>Text styling"]
    end

    HexInput --> SetColor
    AnsiInput --> SetColor
    GradMode --> SetColor
    StyleToggle --> SetColor
```

**Key Interactions:**
- **Hex Input**: Users can enter 6-digit hex codes for truecolor support, validated via `hexInput.length === 6` [src/tui/components/ColorMenu.tsx:83-112]().
- **ANSI 256**: Supports direct entry of 0-255 color codes, ensuring values do not exceed the standard palette [src/tui/components/ColorMenu.tsx:116-154]().
- **Gradient Selection**: Supports selecting from `GRADIENT_PRESET_NAMES` or defining custom start/end hex values [src/tui/components/ColorMenu.tsx:157-174]().

Sources: [src/tui/components/ColorMenu.tsx:68-174](), [src/utils/colors.ts:16-90](), [src/tui/components/color-menu/mutations.ts:24-30]()

## Global Overrides and Status Line Preview

The `GlobalOverridesMenu` manages system-wide behaviors that affect all widgets and lines, such as `defaultPadding`, `minimalistMode`, and `globalBold` [src/tui/components/GlobalOverridesMenu.tsx:65-72]().

The `StatusLinePreview` component provides a live rendering of the configuration changes within the TUI [src/tui/components/StatusLinePreview.tsx:68-145](). It uses `preRenderAllWidgets` and `renderStatusLineWithInfo` to simulate the final output while accounting for the current TUI window width [src/tui/components/StatusLinePreview.tsx:76-104]().

Sources: [src/tui/components/GlobalOverridesMenu.tsx:35-112](), [src/tui/components/StatusLinePreview.tsx:34-121](), [src/types/Settings.ts:67-79]()

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/types/TokenMetrics.ts](src/types/TokenMetrics.ts)
- [src/utils/__tests__/compaction.test.ts](src/utils/__tests__/compaction.test.ts)
- [src/utils/__tests__/jsonl-lines.test.ts](src/utils/__tests__/jsonl-lines.test.ts)
- [src/utils/__tests__/jsonl-metrics.test.ts](src/utils/__tests__/jsonl-metrics.test.ts)
- [src/utils/__tests__/usage-fetch.test.ts](src/utils/__tests__/usage-fetch.test.ts)
- [src/utils/__tests__/usage-prefetch.test.ts](src/utils/__tests__/usage-prefetch.test.ts)
- [src/utils/compaction.ts](src/utils/compaction.ts)
- [src/utils/context-window.ts](src/utils/context-window.ts)
- [src/utils/jsonl-blocks.ts](src/utils/jsonl-blocks.ts)
- [src/utils/jsonl-lines.ts](src/utils/jsonl-lines.ts)
- [src/utils/jsonl-metrics.ts](src/utils/jsonl-metrics.ts)
- [src/utils/usage-fetch.ts](src/utils/usage-fetch.ts)
- [src/utils/usage-prefetch.ts](src/utils/usage-prefetch.ts)
- [src/utils/usage-types.ts](src/utils/usage-types.ts)

</details>



This document describes how `ccstatusline` processes external data sources and generates metrics for display in the status line. The data processing system analyzes JSONL transcript files, calculates token usage metrics, session duration, and model-specific metadata like thinking effort and context window utilization.

For information about how processed data is rendered into the final status line output, see [Rendering System](#3.2). For details about specific widget implementations that consume this data, see [Built-in Widgets](#4.2).

## Overview

The data processing system operates in a demand-driven manner, analyzing what types of metrics are needed based on the configured widgets, then processing only the required data sources. The main processing pipeline aggregates data from JSONL transcripts, system settings, and external API usage endpoints into a unified `RenderContext` that widgets can access.

```mermaid
graph TB
    subgraph ["Input Sources"]
        StatusJSON["StatusJSON (stdin)"]
        ClaudeSettings["~/.claudesettings"]
        JSONLFile["JSONL Transcript File"]
        UsageAPI["Anthropic Usage API"]
    end

    subgraph ["Processors"]
        TokenProcessor["collectTokenMetricRecord()"]
        SessionProcessor["getSessionNameFromRecord()"]
        CompactionProcessor["accumulateCompactionStats()"]
        UsageFetcher["fetchUsageData()"]
    end

    StatusJSON --> TokenProcessor
    JSONLFile --> TokenProcessor
    JSONLFile --> SessionProcessor
    JSONLFile --> CompactionProcessor
    ClaudeSettings --> UsageFetcher
    UsageAPI --> UsageFetcher
    
    TokenProcessor --> RenderContext["RenderContext Assembly"]
    SessionProcessor --> RenderContext
    CompactionProcessor --> RenderContext
    UsageFetcher --> RenderContext["usageData"]
    
    RenderContext --> WidgetSystem["Widget.render()"]
```

**Data Processing Pipeline Flow**

Sources: [src/utils/jsonl-metrics.ts:179-209](), [src/utils/usage-fetch.ts:23-25](), [src/utils/compaction.ts:42-68]()

## JSONL Processing

The system processes JSONL (JSON Lines) transcript files generated by Claude Code CLI to extract metrics and timing information. Each line in the transcript contains a timestamped interaction record with token usage data. The `iterateJsonlLines` utility handles large files by streaming chunks to avoid Node.js string length limits [src/utils/jsonl-lines.ts:107-112]().

For detailed analysis of transcript parsing, token metrics extraction, and session analysis, see [JSONL Processing](#6.1).

### Token Metrics Extraction

The `collectTokenMetricRecord` function processes transcript lines to calculate cumulative token usage. It filters for `isMainChain` records to avoid overcounting subagent or sidechain activity [src/utils/jsonl-metrics.ts:188-196]().

The system tracks several token metrics:
- **Input Tokens**: `usage.input_tokens` [src/types/TokenMetrics.ts:2-2]()
- **Output Tokens**: `usage.output_tokens` [src/types/TokenMetrics.ts:3-3]()
- **Cache Metrics**: Split between `cache_read_input_tokens` and `cache_creation_input_tokens` [src/types/TokenMetrics.ts:4-5]()

Sources: [src/utils/jsonl-metrics.ts:141-166](), [src/types/TokenMetrics.ts:16-26]()

### Compaction Analysis

The system tracks "compaction" events—where Claude Code reduces conversation history. This is detected by identifying `system` records with the `compact_boundary` subtype [src/utils/compaction.ts:10-16](). The `accumulateCompactionStats` function calculates `tokensReclaimed` by comparing `preTokens` and `postTokens` metadata [src/utils/compaction.ts:60-67]().

Sources: [src/utils/compaction.ts:42-68](), [src/utils/jsonl-metrics.ts:180-186]()

## External Integrations

ccstatusline integrates with external tools and environment data to enrich the status line. This includes Git repository state, shell command execution, and Claude Code configuration.

For details on Claude Code CLI integration, Git data, and command execution, see [External Integrations](#6.2).

### Usage API Integration

The `fetchUsageData` function retrieves account-level usage limits and utilization from Anthropic's APIs. To minimize latency, the system uses `prefetchUsageDataIfNeeded` to determine if usage widgets (like `session-usage` or `weekly-sonnet-usage`) are active before making network requests [src/utils/usage-prefetch.ts:83-85]().

| Entity | Role |
|-----------|----------------|
| `fetchUsageData` | Main entry point for fetching usage metrics from Anthropic API. |
| `CACHE_FILE` | Local storage at `~/.cache/ccstatusline/usage.json` [src/utils/usage-fetch.ts:24-24]() |
| `UsageApiResponseSchema` | Zod schema validating the API response, supporting both legacy flat buckets and the newer `limits` array [src/utils/usage-fetch.ts:123-136]() |
| `WEEKLY_MODEL_USAGE_BUCKETS` | Single source of truth for model-specific fields like `Sonnet` and `Opus` [src/utils/usage-types.ts:66-70]() |

Sources: [src/utils/usage-fetch.ts:23-37](), [src/utils/usage-prefetch.ts:15-32](), [src/utils/usage-types.ts:9-26]()

### Rate Limit Extraction

When `StatusJSON` is available from the CLI, the system can extract `rate_limits` directly using `extractUsageDataFromRateLimits` [src/utils/usage-prefetch.ts:182-190](). This data is merged with API-fetched data to provide the most accurate reset timers and utilization percentages.

```mermaid
graph LR
    API["Anthropic API Response"] --> Merge["mergeUsageData()"]
    RateLimits["StatusJSON.rate_limits"] --> Merge
    Merge --> FinalUsage["UsageData (RenderContext)"]
```

**Usage Data Merging Logic**

Sources: [src/utils/usage-prefetch.ts:159-165](), [src/utils/usage-fetch.ts:147-153]()

## Data Aggregation and Context

The main processing logic assembles all metrics into a unified `RenderContext` object. This context includes the original `StatusJSON` data, calculated `TokenMetrics`, `CompactionData`, and `UsageData` [src/utils/jsonl-metrics.ts:47-54](). Processing is optimized by skipping expensive transcript scans if no widgets require them.

Sources: [src/utils/jsonl-metrics.ts:37-45](), [src/utils/usage-prefetch.ts:91-106]()

---

# Page: JSONL Processing

# JSONL Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/types/StatusJSON.ts](src/types/StatusJSON.ts)
- [src/types/TokenMetrics.ts](src/types/TokenMetrics.ts)
- [src/utils/__tests__/block-cache.test.ts](src/utils/__tests__/block-cache.test.ts)
- [src/utils/__tests__/compaction.test.ts](src/utils/__tests__/compaction.test.ts)
- [src/utils/__tests__/context-percentage.test.ts](src/utils/__tests__/context-percentage.test.ts)
- [src/utils/__tests__/jsonl-blocks.test.ts](src/utils/__tests__/jsonl-blocks.test.ts)
- [src/utils/__tests__/jsonl-lines.test.ts](src/utils/__tests__/jsonl-lines.test.ts)
- [src/utils/__tests__/jsonl-metrics.test.ts](src/utils/__tests__/jsonl-metrics.test.ts)
- [src/utils/__tests__/jsonl.test.ts](src/utils/__tests__/jsonl.test.ts)
- [src/utils/__tests__/model-context.test.ts](src/utils/__tests__/model-context.test.ts)
- [src/utils/compaction.ts](src/utils/compaction.ts)
- [src/utils/context-percentage.ts](src/utils/context-percentage.ts)
- [src/utils/context-window.ts](src/utils/context-window.ts)
- [src/utils/jsonl-blocks.ts](src/utils/jsonl-blocks.ts)
- [src/utils/jsonl-cache.ts](src/utils/jsonl-cache.ts)
- [src/utils/jsonl-lines.ts](src/utils/jsonl-lines.ts)
- [src/utils/jsonl-metadata.ts](src/utils/jsonl-metadata.ts)
- [src/utils/jsonl-metrics.ts](src/utils/jsonl-metrics.ts)
- [src/utils/jsonl-session.ts](src/utils/jsonl-session.ts)
- [src/utils/jsonl.ts](src/utils/jsonl.ts)
- [src/utils/model-context.ts](src/utils/model-context.ts)
- [src/widgets/ThinkingEffort.ts](src/widgets/ThinkingEffort.ts)
- [src/widgets/__tests__/ThinkingEffort.test.ts](src/widgets/__tests__/ThinkingEffort.test.ts)

</details>



This document covers the JSONL (JSON Lines) transcript processing system that extracts metrics, timing information, and metadata from Claude Code CLI conversation transcripts. The system analyzes conversation data to provide real-time session metrics, token usage statistics, and reasoning effort levels for display in status line widgets.

## Overview

The JSONL processing system parses Claude Code CLI transcript files to extract four primary categories of metrics:

- **Session Timing**: Duration calculations from first to last message timestamps [src/utils/jsonl-metrics.ts:38-41]().
- **Token Metrics**: Usage statistics for input, output, and cached tokens [src/utils/jsonl-metrics.ts:111-121]().
- **Thinking Effort**: Extraction of reasoning effort levels (e.g., "high", "max") from command output entries [src/utils/jsonl-metadata.ts:48-71]().
- **Context Management**: Detection of "compaction" events via explicit system markers [src/utils/compaction.ts:10-16]().

## Implementation Architecture

The processing logic is modularized across several utility files in `src/utils/`, with `src/utils/jsonl.ts` acting as the central export hub [src/utils/jsonl.ts:1-20]().

```mermaid
flowchart TD
    subgraph "Data Sources"
        A["JSONL Transcript File"]
        B["Claude Settings JSON"]
        C["Status JSON"]
    end

    subgraph "Core Parsers (src/utils/)"
        D["jsonl-lines.ts"] -->|"read/parse"| E["jsonl-metrics.ts"]
        D -->|"read/parse"| F["jsonl-metadata.ts"]
        G["jsonl-blocks.ts"]
        H["compaction.ts"]
    end

    subgraph "Code Entities"
        E -->|"getTranscriptAnalysis()"| I["TranscriptAnalysis"]
        F -->|"getTranscriptThinkingEffort()"| J["ResolvedThinkingEffort"]
        H -->|"accumulateCompactionStats()"| K["CompactionData"]
    end

    A --> D
    A --> G
    B --> F
    C --> H
```

**JSONL Data Extraction Architecture**

Sources: [src/utils/jsonl.ts:1-20](), [src/utils/jsonl-lines.ts:23-24](), [src/utils/compaction.ts:34-40]()

## Token Metrics Extraction

The `getTranscriptAnalysis` function orchestrates token usage aggregation. It implements specific logic to handle Claude Code's streaming format and "sidechain" (tool-use) messages [src/utils/jsonl-metrics.ts:179-209]().

### Streaming-Aware Aggregation
Claude Code writes multiple JSONL entries per API call during streaming. Intermediate entries have `stop_reason: null`, while the final entry contains a string value (e.g., `"end_turn"`). To avoid overcounting, the parser uses a `TokenMetricState` to track if the current transcript version includes `stop_reason` fields [src/utils/jsonl-metrics.ts:168-177]().

```mermaid
flowchart TD
    A["collectTokenMetricRecord(state, data)"] --> B{"Is compact_boundary?"}
    B -->|Yes| C["resetPostCompactionUsage()"]
    B -->|No| D{"Has usage?"}
    D -->|Yes| E{"New stop_reason field?"}
    E -->|Yes| F["Reset accumulator to avoid overcounting"]
    F --> G["accumulateTokenMetricEntry()"]
    E -->|No| G
    G --> H["Track mostRecentMainChainUsage"]
```

**Token Counting Logic**

Sources: [src/utils/jsonl-metrics.ts:179-209](), [src/utils/jsonl-metrics.ts:141-166]()

### Context Length Calculation
While `inputTokens` and `outputTokens` are cumulative sums, `contextLength` is derived from `mostRecentMainChainUsage` [src/utils/jsonl-metrics.ts:96-98](). It uses `contextLengthFromUsageTokens` to calculate the total active context (input + cached) sent to the model for the current turn [src/utils/context-window.ts:18-21]().

## Thinking Effort Analysis

The system extracts the "Thinking Effort" level by parsing the terminal output stored within transcript entries [src/utils/jsonl-metadata.ts:48-54](). This allows the status line to reflect levels like `low`, `medium`, `high`, `xhigh`, or `max`.

### Extraction Heuristics
The `getTranscriptThinkingEffort()` function scans transcript lines in reverse to find the most recent model configuration command [src/utils/jsonl-metadata.ts:73-90]().

| Pattern Type | Regex / Prefix | Example Match |
|--------------|----------------|---------------|
| Model Change | `MODEL_STDOUT_EFFORT_REGEX` | "Set model to opus... with **high** effort" [src/utils/jsonl-metadata.ts:17]() |
| Effort Change| `EFFORT_STDOUT_REGEX` | "Set effort level to **max**" [src/utils/jsonl-metadata.ts:19]() |

### Normalization
Extracted strings are passed through `normalizeThinkingEffort()` [src/utils/jsonl-metadata.ts:26-41](). If a level is not in the `KNOWN_THINKING_EFFORTS` set, it is marked as `known: false` and rendered with a trailing `?` (e.g., `ultra?`) [src/widgets/ThinkingEffort.ts:53-58]().

Sources: [src/utils/jsonl-metadata.ts:7-20](), [src/utils/jsonl-metadata.ts:48-71](), [src/widgets/ThinkingEffort.ts:27-36]()

## Context Compaction Detection

Claude Code performs "compaction" to manage context window limits. The system scans for explicit `{type:'system', subtype:'compact_boundary'}` markers [src/utils/compaction.ts:10-16]().

### Detection Algorithm
The `accumulateCompactionStats()` function processes records to update a `CompactionData` object [src/utils/compaction.ts:42-68]().

1. **Filtering**: Excludes sidechain (subagent) records via `isCompactBoundary` [src/utils/compaction.ts:15]().
2. **Trigger Tracking**: Categorizes compaction events by trigger (`auto`, `manual`, or `unknown`) [src/utils/compaction.ts:51-58]().
3. **Token Reclamation**: Sums `preTokens - postTokens` for markers where both values are provided to calculate total tokens reclaimed [src/utils/compaction.ts:60-67]().

```mermaid
flowchart LR
    A["Transcript Line"] --> B["accumulateCompactionStats()"]
    B --> C{"isCompactBoundary?"}
    C -->|Yes| D["Increment stats.count"]
    D --> E["Extract trigger from compactMetadata"]
    E --> F["Calculate pre - post reclaimed"]
    F --> G["Update CompactionData"]
```

**Compaction Detection Workflow**

Sources: [src/utils/compaction.ts:10-68](), [src/utils/compaction.ts:34-40]()

## Key Data Structures

### TokenMetrics
Aggregated usage data including hot (read) and cold (creation) cache splits [src/types/TokenMetrics.ts:16-26]().

### TranscriptLine
Represents a single entry in the JSONL file with optional usage, stop reason, and sidechain flags [src/types/TokenMetrics.ts:8-14]().

### StatusJSON
The schema for the live status data provided by Claude Code, including `effort` and `context_window` objects [src/types/StatusJSON.ts:24-80]().

## Integration with Widgets

Widgets consume this processed data via the `RenderContext`.

1. **ThinkingEffortWidget**: Calls `resolveThinkingEffort()`, which prioritizes `StatusJSON`, then falls back to `getTranscriptThinkingEffort()`, and finally `loadClaudeSettingsSync()` [src/widgets/ThinkingEffort.ts:38-51]().
2. **Context Configuration**: The `getContextConfig` utility determines the maximum allowed tokens by checking `StatusJSON` or parsing model names for hints like `[1m]` [src/utils/model-context.ts:92-123]().

Sources: [src/widgets/ThinkingEffort.ts:38-51](), [src/utils/model-context.ts:38-70](), [src/utils/model-context.ts:92-123]()

---

# Page: External Integrations

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/types/SkillsMetrics.ts](src/types/SkillsMetrics.ts)
- [src/utils/__tests__/claude-settings.test.ts](src/utils/__tests__/claude-settings.test.ts)
- [src/utils/__tests__/git-ci-rollup.test.ts](src/utils/__tests__/git-ci-rollup.test.ts)
- [src/utils/__tests__/git-remote.test.ts](src/utils/__tests__/git-remote.test.ts)
- [src/utils/__tests__/git-review-cache.test.ts](src/utils/__tests__/git-review-cache.test.ts)
- [src/utils/__tests__/git.test.ts](src/utils/__tests__/git.test.ts)
- [src/utils/__tests__/hook-handler.test.ts](src/utils/__tests__/hook-handler.test.ts)
- [src/utils/__tests__/hooks.test.ts](src/utils/__tests__/hooks.test.ts)
- [src/utils/__tests__/skills.test.ts](src/utils/__tests__/skills.test.ts)
- [src/utils/__tests__/usage-fetch.test.ts](src/utils/__tests__/usage-fetch.test.ts)
- [src/utils/__tests__/usage-prefetch.test.ts](src/utils/__tests__/usage-prefetch.test.ts)
- [src/utils/claude-settings.ts](src/utils/claude-settings.ts)
- [src/utils/git-remote.ts](src/utils/git-remote.ts)
- [src/utils/git-review-cache.ts](src/utils/git-review-cache.ts)
- [src/utils/git.ts](src/utils/git.ts)
- [src/utils/hook-handler.ts](src/utils/hook-handler.ts)
- [src/utils/hooks.ts](src/utils/hooks.ts)
- [src/utils/usage-fetch.ts](src/utils/usage-fetch.ts)
- [src/utils/usage-prefetch.ts](src/utils/usage-prefetch.ts)
- [src/utils/usage-types.ts](src/utils/usage-types.ts)
- [src/widgets/GitCiStatus.ts](src/widgets/GitCiStatus.ts)
- [src/widgets/GitPr.ts](src/widgets/GitPr.ts)
- [src/widgets/__tests__/GitChanges.test.ts](src/widgets/__tests__/GitChanges.test.ts)
- [src/widgets/__tests__/GitCiStatus.test.ts](src/widgets/__tests__/GitCiStatus.test.ts)
- [src/widgets/__tests__/GitDeletions.test.ts](src/widgets/__tests__/GitDeletions.test.ts)
- [src/widgets/__tests__/GitInsertions.test.ts](src/widgets/__tests__/GitInsertions.test.ts)
- [src/widgets/__tests__/GitPr.test.ts](src/widgets/__tests__/GitPr.test.ts)
- [src/widgets/__tests__/GitWorktree.test.ts](src/widgets/__tests__/GitWorktree.test.ts)

</details>



This page covers how `ccstatusline` integrates with external systems and processes data from various sources. `ccstatusline` acts as a bridge between Claude Code CLI and multiple data sources, transforming external information into formatted status line output.

## Claude Code CLI Integration

`ccstatusline`'s primary integration is with Claude Code CLI, which serves as both the execution environment and data provider.

### Integration Architecture

```mermaid
graph TB
    subgraph "Claude_Code_CLI"
        ClaudeProcess["claude code process"]
        StatusHook["statusLine.command"]
        JSONInput["StatusJSON data"]
    end
    
    subgraph "ccstatusline_Process"
        EntryPoint["main()"]
        StdinReader["process.stdin"]
        JSONParser["JSON.parse()"]
        RenderContext["RenderContext"]
    end
    
    subgraph "Settings_Management"
        ClaudeSettings["settings.json"]
        LoadFunction["loadClaudeSettings()"]
        SaveFunction["saveClaudeSettings()"]
        InstallFunction["installStatusLine()"]
    end
    
    ClaudeProcess --> StatusHook
    StatusHook --> JSONInput
    JSONInput --> StdinReader
    StdinReader --> JSONParser
    JSONParser --> RenderContext
    
    LoadFunction --> ClaudeSettings
    SaveFunction --> ClaudeSettings
    InstallFunction --> StatusHook
```

**Claude Code CLI Integration Flow**

The integration follows a command-based architecture where Claude Code CLI executes `ccstatusline` as a subprocess, passing status data via `stdin`. The data structure passed is defined by the `StatusJSON` interface [src/types/StatusJSON.ts:1-76]().

Sources: [src/utils/claude-settings.ts:29-37](), [src/types/StatusJSON.ts:1-76]()

### Settings Management Functions

The application interacts with Claude Code's configuration via `src/utils/claude-settings.ts`. It detects the configuration directory by checking the `CLAUDE_CONFIG_DIR` environment variable, falling back to `~/.claude` [src/utils/claude-settings.ts:91-117]().

| Function | Purpose | Location |
|----------|---------|----------|
| `loadClaudeSettings()` | Reads Claude's `settings.json` | [src/utils/claude-settings.ts:184-202]() |
| `saveClaudeSettings()` | Writes Claude settings with backup | [src/utils/claude-settings.ts:204-212]() |
| `getClaudeJsonPath()` | Resolves `.claude.json` account state path | [src/utils/claude-settings.ts:125-134]() |
| `getClaudeCodeVersion()`| Executes `claude --version` to check compatibility | [src/utils/claude-settings.ts:20-35]() (referenced in [src/utils/__tests__/claude-settings.test.ts:20-20]()) |

Sources: [src/utils/claude-settings.ts:91-212](), [src/utils/__tests__/claude-settings.test.ts:20-35]()

## Git Repository Integration

`ccstatusline` integrates with Git repositories to display branch information, change statistics, and remote status. It uses a caching mechanism for Git commands to ensure high performance during the rapid refresh cycles of the status line [src/utils/git.ts:39-44]().

### Git Implementation Entities

```mermaid
graph LR
    subgraph "Git_Utilities"
        runGit["runGit()"]
        resolveGitCwd["resolveGitCwd()"]
        getGitStatus["getGitStatus()"]
        getGitChangeCounts["getGitChangeCounts()"]
    end
    
    subgraph "Remote_Utilities"
        getRemoteInfo["getRemoteInfo()"]
        parseRemoteUrl["parseRemoteUrl()"]
    end
    
    subgraph "Context_Data"
        RenderContext["RenderContext"]
        StatusJSON["StatusJSON"]
    end
    
    StatusJSON --> resolveGitCwd
    resolveGitCwd --> runGit
    runGit --> getGitStatus
    runGit --> getGitChangeCounts
    runGit --> getRemoteInfo
    parseRemoteUrl --> getRemoteInfo
```

**Git Integration Logic**

Git integration uses `execFileSync` to call the `git` binary directly [src/utils/git.ts:1-1]() (referenced in [src/utils/git.ts:221-224]()). The working directory is resolved from the `RenderContext`, prioritizing `data.cwd`, then `workspace.current_dir`, and finally `workspace.project_dir` [src/utils/__tests__/git.test.ts:112-163]().

Sources: [src/utils/git.ts:1-224](), [src/utils/git-remote.ts:19-19](), [src/utils/__tests__/git.test.ts:112-198]()

### Git Data Extraction and Caching

The system employs a two-tier caching strategy: an in-process `Map` [src/utils/git.ts:44-44]() and a persistent JSON cache stored in `~/.cache/ccstatusline/git-cache/` [src/utils/git.ts:50-57](). Cache validity is determined by file modification times (`mtimeMs`) of `.git/HEAD` and `.git/index` [src/utils/git.ts:162-175]().

| Metric | Implementation Detail | Logic |
|--------|-------------|-------|
| **Metadata** | `GitRepoMetadata` | Tracks `headMtimeMs` and `indexMtimeMs` to invalidate cache [src/utils/git.ts:20-24](). |
| **Persistence**| `writePersistentCache` | Uses a `.tmp` file and `renameSync` for atomic cache updates [src/utils/git.ts:220-224](). |
| **Discovery** | `discoverGitDir` | Recursively walks up directories to find `.git` folder or `gitdir` file [src/utils/git.ts:93-117](). |

Sources: [src/utils/git.ts:20-224]()

## Usage and Quota Integration

`ccstatusline` fetches usage data from Claude's API and merges it with live `rate_limits` provided in the `StatusJSON` [src/utils/usage-prefetch.ts:159-165]().

### Usage Data Flow

```mermaid
graph TD
    subgraph "Data_Sources"
        API["Claude API (/usage)"]
        RateLimits["StatusJSON.rate_limits"]
    end

    subgraph "Processing_Entities"
        fetchUsageData["fetchUsageData()"]
        extractUsageData["extractUsageDataFromRateLimits()"]
        prefetchUsageDataIfNeeded["prefetchUsageDataIfNeeded()"]
    end

    subgraph "Persistence"
        UsageCache["usage.json"]
        UsageLock["usage.lock"]
    end

    API --> fetchUsageData
    fetchUsageData <--> UsageCache
    fetchUsageData <--> UsageLock
    RateLimits --> extractUsageData
    extractUsageData --> prefetchUsageDataIfNeeded
    fetchUsageData --> prefetchUsageDataIfNeeded
```

**Usage Integration Logic**

*   **API Fetching**: Authenticates using tokens found in Claude's `.credentials.json` or via macOS Keychain [src/utils/usage-fetch.ts:65-70]().
*   **Caching**: Results are cached for 180 seconds in `usage.json` [src/utils/usage-fetch.ts:23-26](). A lock file (`usage.lock`) prevents redundant API calls within 30 seconds [src/utils/usage-fetch.ts:25-27]().
*   **Prefetching**: The system analyzes the active widget list to determine which specific usage fields (e.g., `sessionUsage`, `weeklySonnetUsage`) need to be fetched [src/utils/usage-prefetch.ts:91-106]().

Sources: [src/utils/usage-fetch.ts:23-154](), [src/utils/usage-prefetch.ts:91-182]()

## Git Review (PR/MR) Integration

`ccstatusline` integrates with GitHub (`gh`) and GitLab (`glab`) CLIs to display Pull Request or Merge Request information and CI status [src/utils/git-review-cache.ts:21-40]().

### Review Integration Entities

```mermaid
graph TB
    subgraph "CLI_Tools"
        GH["gh (GitHub CLI)"]
        GLAB["glab (GitLab CLI)"]
    end

    subgraph "Review_Cache"
        fetchGitReviewData["fetchGitReviewData()"]
        computeCiRollup["computeCiRollup()"]
        classifyCheck["classifyCheck()"]
    end

    subgraph "Status_Widgets"
        GitPrWidget["GitPrWidget"]
        GitCiStatusWidget["GitCiStatusWidget"]
    end

    GH --> fetchGitReviewData
    GLAB --> fetchGitReviewData
    fetchGitReviewData --> computeCiRollup
    computeCiRollup --> GitCiStatusWidget
    fetchGitReviewData --> GitPrWidget
```

**Review Logic Details**

*   **CI Rollup**: The system parses `statusCheckRollup` from `gh` or pipeline status from `glab` to determine a global state: `passing`, `failing`, or `pending` [src/utils/git-review-cache.ts:86-112]().
*   **Classification**: Individual checks are classified into `success`, `failed`, `pending`, or `ignored` based on their conclusion or state [src/utils/git-review-cache.ts:67-84]().
*   **Caching**: Review data is cached with a TTL of 30 seconds [src/utils/git-review-cache.ts:114-114]().

Sources: [src/utils/git-review-cache.ts:21-114](), [src/utils/__tests__/git-review-cache.test.ts:8-12]()

## Shell Command Execution

Extensibility is provided via shell command execution patterns used in Git and Claude settings utilities.

### Execution Security and Patterns

*   **Path Quoting**: The system includes utilities to safely quote file paths for different platforms (Win32 vs. POSIX) when building shell commands [src/utils/claude-settings.ts:66-85]().
*   **Command Validation**: `isKnownCommand` ensures only recognized `ccstatusline` execution patterns are modified during installation [src/utils/claude-settings.ts:59-64]().
*   **Credential Retrieval**: On macOS, the system can execute `security` to retrieve credentials, managed via `MACOS_USAGE_CREDENTIALS_SERVICE` [src/utils/usage-fetch.ts:36-37]().

Sources: [src/utils/claude-settings.ts:59-85](), [src/utils/usage-fetch.ts:36-37]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [bun.lock](bun.lock)
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- [docs/USAGE.md](docs/USAGE.md)
- [eslint.config.js](eslint.config.js)
- [package.json](package.json)
- [screenshots/powerline-flex.png](screenshots/powerline-flex.png)
- [tsconfig.json](tsconfig.json)

</details>



This guide covers the development environment, build system, and workflow for contributing to `ccstatusline`. It focuses on the tools, scripts, and processes used to build, test, and maintain the codebase.

For information about the overall architecture and components, see [Architecture Overview](#3). For details about specific subsystems like the build tools and dependencies, see [Build System](#7.1) and [Dependencies and Tech Stack](#7.2).

## Development Environment Setup

`ccstatusline` uses Bun as the primary runtime and build tool, providing a modern JavaScript/TypeScript development experience. The project requires Node.js 14+ for the final distributed binary but leverages Bun for faster builds and development workflows.

### Prerequisites

- **Bun (v1.0+)**: Primary development runtime, test runner, and build tool [docs/DEVELOPMENT.md:9]().
- **Node.js 14+**: Target runtime environment for the built `dist/ccstatusline.js` binary [docs/DEVELOPMENT.md:11]().
- **Git**: Required for source control and repository status widgets [docs/DEVELOPMENT.md:10]().

### Project Structure

The repository is organized into distinct directories for source code, configuration, and build artifacts:

| Directory | Purpose |
| :--- | :--- |
| `src/tui/` | React/Ink components for the interactive configuration interface [CLAUDE.md:51-57]() |
| `src/widgets/` | Implementations of status line widgets using the `Widget` interface [CLAUDE.md:80-109]() |
| `src/utils/` | Core logic including `renderer.ts`, `config.ts`, and `usage-types.ts` [CLAUDE.md:58-79]() |
| `scripts/` | Build-time utilities like `replace-version.ts` [CLAUDE.md:139]() |
| `dist/` | Bundled Node.js 14+ compatible output [package.json:22]() |

Sources: [docs/DEVELOPMENT.md:100-139](), [CLAUDE.md:46-108](), [package.json:22]()

## Build System Architecture

The build system uses `bun build` for compilation and bundling, targeting Node.js environments. It features a two-step process to ensure version consistency and terminal compatibility.

### Build Pipeline

The build process is orchestrated through Bun scripts defined in `package.json`.

**Build Pipeline Diagram**

```mermaid
flowchart TD
    "SourceCode"["src/ccstatusline.ts"] -- "bun build" --> "Bundle"["dist/ccstatusline.js"]
    "PackageJSON"["package.json"] -- "version" --> "VersionScript"["scripts/replace-version.ts"]
    "Bundle" --> "VersionScript"
    "VersionScript" -- "sed-like replacement" --> "FinalBinary"["dist/ccstatusline.js (Updated)"]
    
    subgraph "QualityGate"["Quality Gate"]
        "Lint"["bun run lint"]
        "Test"["bun test"]
    end
    
    "QualityGate" -- "Pre-requisite" --> "SourceCode"
```

Sources: [CLAUDE.md:137-140](), [package.json:24-38](), [.github/workflows/ci.yml:27-36]()

### Version Injection
The project uses a placeholder replacement system. The source code contains a `__PACKAGE_VERSION__` string which is replaced by the actual version from `package.json` during the `postbuild` phase [package.json:27](), [docs/DEVELOPMENT.md:84]().

## Code Quality and Standards

### Linting and Type Checking
Code quality is enforced using ESLint (Flat Config) and TypeScript's compiler. The command `bun run lint` performs both type checking via `tsc --noEmit` and linting via `eslint` [package.json:34]().

| Tool | Configuration | Purpose |
|------|---------------|---------|
| **ESLint** | `eslint.config.js` | Enforces style, React hooks, and import order [eslint.config.js:1-147]() |
| **TypeScript** | `tsconfig.json` | Strict type checking and environment setup [CLAUDE.md:36](), [tsconfig.json:1-31]() |
| **Vitest** | `package.json` | Unit testing for core logic [package.json:69](), [CLAUDE.md:29]() |

### Dependency Patching
The project includes a critical patch for `ink@6.2.0` to fix backspace key handling (`\x7f`) on macOS terminals. This is applied automatically during `bun install` via `patchedDependencies` [package.json:91-93](), [CLAUDE.md:131-136]().

Sources: [CLAUDE.md:131-136](), [eslint.config.js:27-147](), [package.json:91-93]()

## Development Workflow

### Common Commands

| Task | Command | Description |
|------|---------|-------------|
| **Install** | `bun install` | Installs dependencies and applies patches [CLAUDE.md:15]() |
| **Dev TUI** | `bun run start` | Launches the interactive configuration tool [package.json:25]() |
| **Test Piped** | `bun run example` | Simulates Claude Code input for testing [package.json:28]() |
| **Test** | `bun test` | Runs the Vitest suite covering context, parsing, etc. [CLAUDE.md:29]() |
| **Build** | `bun run build` | Generates the Node-compatible distribution [package.json:26]() |
| **Docs** | `bun run docs` | Generates TypeDoc API documentation [package.json:36]() |

Sources: [CLAUDE.md:13-40](), [docs/DEVELOPMENT.md:24-47]()

### CI/CD Pipeline
The project uses GitHub Actions to validate every push and pull request. The workflow ensures the code passes linting, tests successfully, and builds correctly [.github/workflows/ci.yml:1-36]().

**Entity Mapping: CI to Code**

```mermaid
graph LR
    subgraph "GitHub Actions Workflow"
        "CI_YAML"["ci.yml"]
        "Publish_YAML"["publish.yml"]
    end

    subgraph "Code Execution"
        "CI_YAML" -- "triggers" --> "BunLint"["bun run lint"]
        "CI_YAML" -- "triggers" --> "BunTest"["bun test"]
        "Publish_YAML" -- "triggers" --> "NPMPublish"["npm publish"]
    end

    "BunLint" -- "invokes" --> "ESLintConfig"["eslint.config.js"]
    "BunTest" -- "runs" --> "Vitest"["vitest"]
    "NPMPublish" -- "bundles" --> "DistFolder"["dist/"]
```

Sources: [.github/workflows/ci.yml:8-36](), [.github/workflows/publish.yml:1-36]()

## Technical Reference Links

For deeper dives into specific development topics, see the following child pages:
- [Build System](#7.1) — Detailed Bun configuration, TypeScript compilation, and bundling process.
- [Dependencies and Tech Stack](#7.2) — Breakdown of React/Ink, runtime libraries, and their roles.
- [Terminal Utilities](#7.3) — Cross-platform terminal handling, width detection, and environment utilities.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.npmignore](.npmignore)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [bun.lock](bun.lock)
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- [docs/USAGE.md](docs/USAGE.md)
- [eslint.config.js](eslint.config.js)
- [package.json](package.json)
- [screenshots/powerline-flex.png](screenshots/powerline-flex.png)
- [scripts/.gitignore](scripts/.gitignore)
- [scripts/payload.example.json](scripts/payload.example.json)
- [src/types/__tests__/StatusJSON.test.ts](src/types/__tests__/StatusJSON.test.ts)
- [tsconfig.json](tsconfig.json)
- [vitest.config.ts](vitest.config.ts)

</details>



This document covers the build system and development workflow for `ccstatusline`, including the build pipeline, tooling, dependency management, and distribution process. For information about the runtime dependencies and their specific roles, see [7.2 Dependencies and Tech Stack]().

## Build Tools and Runtime

`ccstatusline` uses **Bun** as its primary runtime, package manager, and build tool [CLAUDE.md:121-128](). The build system is designed to provide a fast development cycle using TypeScript while producing a bundled output compatible with Node.js 14+ environments [package.json:26,85-87]().

### Core Build Tools

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **Bun** | Runtime, bundler, and package manager | [package.json:25-26](), [bun.lock:1-7]() |
| **TypeScript** | Static type checking and transpilation | [tsconfig.json:1-31](), [package.json:67]() |
| **ESLint** | Code quality and style enforcement | [eslint.config.js:1-147](), [package.json:34-35]() |
| **Vitest** | Unit testing framework | [package.json:69](), [src/types/__tests__/StatusJSON.test.ts:1-5]() |
| **TypeDoc** | API documentation generation | [package.json:36-37](), [package.json:66]() |

The project maintains a dual-runtime compatibility, allowing developers to use Bun for high-performance development while ensuring the final artifact runs on standard Node.js installations [CLAUDE.md:44-50]().

Sources: [package.json:25-37](), [package.json:66-71](), [tsconfig.json:1-31](), [CLAUDE.md:44-50]()

## Build Pipeline

The build process follows a multi-stage pipeline that ensures code quality, applies necessary patches, and produces a distributable bundle.

### Natural Language to Code: Build Pipeline
Title: Build Pipeline Data Flow
```mermaid
graph TD
    Start["Build Start"] --> Patch["bun install (patches/ink@6.2.0.patch)"]
    Patch --> Clean["rm -rf dist/*"]
    Clean --> Bundle["bun build"]
    Bundle --> PostBuild["bun run scripts/replace-version.ts"]
    PostBuild --> Output["dist/ccstatusline.js"]
    
    subgraph "Bun Build Configuration"
        BundleConfig["target: 'node'<br/>target-version: '14'<br/>outfile: 'dist/ccstatusline.js'"]
    end
    
    subgraph "Quality Gates (CI)"
        TypeCheck["bun tsc --noEmit"]
        Lint["eslint ."]
        Test["bun test (vitest)"]
    end
    
    Bundle --> BundleConfig
    TypeCheck -.-> Bundle
    Lint -.-> Bundle
    Test -.-> Bundle
```

### Build Stages

1.  **Patch Application**: During `bun install`, a custom patch is applied to `ink@6.2.0` to fix backspace key handling on macOS terminals [package.json:92](), [CLAUDE.md:131-136]().
2.  **Clean**: The `dist/` directory is cleared of old artifacts before every build [package.json:26]().
3.  **Bundle**: `bun build` compiles `src/ccstatusline.ts` into a single file at `dist/ccstatusline.js` targeting Node.js 14 [package.json:26]().
4.  **Post-processing**: The `postbuild` script executes `scripts/replace-version.ts` to inject the version from `package.json` into the bundle [package.json:27](), [CLAUDE.md:137-140]().

Sources: [package.json:26-27](), [package.json:92](), [CLAUDE.md:131-140]()

## Development Scripts

The build system provides several scripts for different development workflows, defined in `package.json`.

### Natural Language to Code: Development Commands
Title: CLI Command to Script Mapping
```mermaid
graph LR
    subgraph "Developer CLI Commands"
        cmd_start["bun run start"]
        cmd_build["bun run build"]
        cmd_lint["bun run lint"]
        cmd_test["bun test"]
        cmd_docs["bun run docs"]
    end
    
    subgraph "package.json Scripts"
        start["start"]
        build["build"]
        lint["lint"]
        docs["docs"]
    end
    
    subgraph "Implementation Entities"
        EntryPoint["src/ccstatusline.ts"]
        Bundler["bun build src/ccstatusline.ts"]
        Linter["eslint ."]
        TypeDoc["typedoc"]
    end
    
    cmd_start --> start
    cmd_build --> build
    cmd_lint --> lint
    cmd_docs --> docs
    
    start --> EntryPoint
    build --> Bundler
    lint --> Linter
    docs --> TypeDoc
```

### Script Definitions

*   **`start`**: Runs the application directly from source using the Bun runtime [package.json:25]().
*   **`build`**: Executes the production build pipeline: cleaning `dist`, bundling for Node 14, and running `postbuild` [package.json:26-27]().
*   **`lint`**: Performs TypeScript type checking (`tsc --noEmit`) followed by ESLint validation [package.json:34]().
*   **`test`**: Executes unit tests using Vitest (aliased via `bun test`) [CLAUDE.md:29-30]().
*   **`example`**: Pipes a mock JSON payload from `scripts/payload.example.json` into the `start` command to test the renderer [package.json:28]().
*   **`video:*`**: Commands for rendering TUI demos and GIFs using Remotion [package.json:29-32]().

Sources: [package.json:24-38](), [CLAUDE.md:11-40]()

## Version Management

The build system implements a placeholder replacement strategy to ensure the bundled output contains the correct version metadata.

1.  **Placeholder**: The source code contains a version placeholder `__PACKAGE_VERSION__` [CLAUDE.md:139]().
2.  **Extraction**: The `postbuild` script `scripts/replace-version.ts` is triggered automatically after `build` [package.json:27]().
3.  **Replacement**: The script reads the version from `package.json` and performs a replacement in the bundled `dist/ccstatusline.js` [CLAUDE.md:137-140]().

Sources: [package.json:27](), [CLAUDE.md:137-140]()

## Continuous Integration (CI)

The build system is integrated into GitHub Actions to validate code on push and pull requests.

*   **Lint Job**: Runs `bun install` followed by `bun run lint` [.github/workflows/ci.yml:9-16]().
*   **Test Job**: Runs `bun test` to execute the Vitest suite [.github/workflows/ci.yml:18-25]().
*   **Build Job**: Runs `bun run build` and verifies the output artifact exists [.github/workflows/ci.yml:27-36]().
*   **Publish Job**: Triggered on tags (`v*`), it handles npm publishing and GitHub release generation [.github/workflows/publish.yml:1-36]().

Sources: [.github/workflows/ci.yml:1-36](), [.github/workflows/publish.yml:1-36]()

## Output and Distribution

The build process produces a single executable file targeting Node.js environments:

| Artifact | Path | Purpose |
|--------|------|---------|
| **Main Bundle** | `dist/ccstatusline.js` | The bundled CLI application [package.json:8]() |
| **npm Binary** | `bin/ccstatusline` | Mapped to the bundle for CLI usage [package.json:11-13]() |
| **Package Files** | `dist/` | Only the `dist/` folder is included in the npm package [package.json:21-23]() |

The distribution package uses `id-token: write` permissions during publishing to support provenance attestations [.github/workflows/publish.yml:8-10]().

Sources: [package.json:8-23](), [.github/workflows/publish.yml:8-11]()

---

# Page: Dependencies and Tech Stack

# Dependencies and Tech Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bun.lock](bun.lock)
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- [docs/USAGE.md](docs/USAGE.md)
- [package.json](package.json)
- [patches/ink@6.2.0.patch](patches/ink@6.2.0.patch)
- [screenshots/powerline-flex.png](screenshots/powerline-flex.png)
- [src/utils/__tests__/locales.test.ts](src/utils/__tests__/locales.test.ts)
- [src/utils/__tests__/timezones.test.ts](src/utils/__tests__/timezones.test.ts)
- [src/utils/fuzzy.ts](src/utils/fuzzy.ts)
- [src/utils/gradient.ts](src/utils/gradient.ts)
- [src/utils/locales.ts](src/utils/locales.ts)
- [src/utils/timezones.ts](src/utils/timezones.ts)
- [tsconfig.json](tsconfig.json)

</details>



This document provides a technical overview of the `ccstatusline` dependency graph, runtime environment, and development toolchain. It details how the project leverages modern JavaScript runtimes while maintaining broad compatibility for terminal users.

## Core Runtime and Execution Environment

`ccstatusline` is designed for dual-runtime compatibility. While it uses **Bun** for development and high-performance bundling, the final executable is optimized for **Node.js 14+** to ensure maximum reach among Claude Code CLI users [package.json:85-87](), [docs/DEVELOPMENT.md:11-11]().

### Runtime Architecture

The application operates in three distinct modes depending on the environment:
1.  **Piped Mode (Renderer)**: Parses Claude Code status JSON from `stdin` and prints formatted status lines [docs/USAGE.md:12-12]().
2.  **Interactive Mode (TUI)**: Launches the configuration interface when there is no `stdin` input [docs/USAGE.md:11-11]().
3.  **Version Mode**: Prints the package version and exits when passed `--version` [docs/USAGE.md:13-13]().

### Natural Language to Code Entity Space: Execution Flow

```mermaid
graph TB
    subgraph "Natural Language Space"
        "Entry Point"
        "Data Processing"
        "Interactive Config"
    end

    subgraph "Code Entity Space"
        CLI["src/ccstatusline.ts<br/>Entry Point"]
        Renderer["src/utils/renderer.ts<br/>Piped Processor"]
        TUI["src/tui/index.tsx<br/>Interactive UI"]
        Transcript["getTranscriptAnalysis()<br/>JSONL Streamer"]
    end

    CLI -->|No Stdin| TUI
    CLI -->|Has Stdin| Renderer
    Renderer --> Transcript
```

**Sources:** [package.json:11-13](), [docs/USAGE.md:9-14](), [docs/DEVELOPMENT.md:71-71]()

## Tech Stack (React & Ink)

The interactive configuration system is built using **Ink**, which brings React's component-based model to the terminal. This allows for complex state management and a modular UI [package.json:56-62]().

### Component Hierarchy and Libraries

| Library | Version | Role in Codebase |
| :--- | :--- | :--- |
| `react` | 19.2.8 | Core component logic and state management [package.json:60]() |
| `ink` | 6.2.0 | Terminal rendering engine and input handling [package.json:56]() |
| `ink-select-input` | 6.2.0 | Used for list selection in TUI menus [package.json:58]() |
| `ink-gradient` | 4.0.0 | Powers terminal text gradients [package.json:57]() |
| `zod` | 4.0.17 | Schema validation for configuration files [package.json:70]() |
| `chalk` | 5.5.0 | ANSI styling for terminal output [package.json:47]() |

### Code Entity Space: TUI Architecture

```mermaid
graph TD
    subgraph "TUI Components"
        App["src/tui/App.tsx<br/>Root Component"]
        LineSel["src/tui/components/LineSelector.tsx<br/>Layout Manager"]
        ColorMenu["src/tui/components/ColorMenu.tsx<br/>Styling Editor"]
    end

    subgraph "Implementation Entities"
        InkPatch["patches/ink@6.2.0.patch<br/>Backspace Fix"]
        GradientUtil["src/utils/gradient.ts<br/>OKLab Interpolation"]
        Fuzzy["src/utils/fuzzy.ts<br/>Search Logic"]
    end

    App --> LineSel
    LineSel --> ColorMenu
    ColorMenu --> GradientUtil
    LineSel --> Fuzzy
    App -.->|Runtime| InkPatch
```

**Sources:** [package.json:91-93](), [src/utils/gradient.ts:35-49](), [src/utils/fuzzy.ts:121-133](), [patches/ink@6.2.0.patch:1-17]()

## Development and Build Toolchain

The project uses **Bun** as the primary engine for building, linting, and testing [docs/DEVELOPMENT.md:9-11]().

### Build Pipeline
1.  **Compilation**: Bun bundles `src/ccstatusline.ts` targeting Node.js 14 [package.json:26]().
2.  **Version Injection**: `scripts/replace-version.ts` replaces `__PACKAGE_VERSION__` placeholders [package.json:27](), [docs/DEVELOPMENT.md:84-84]().
3.  **Runtime Patching**: A patch is applied to `ink` to fix `\x7f` keycode handling for macOS backspace [patches/ink@6.2.0.patch:8-14]().

### Toolchain Dependencies

| Category | Tools | Purpose |
| :--- | :--- | :--- |
| **Runtime/Bundler** | `bun` | Fast execution and single-file bundling [package.json:25-26]() |
| **Testing** | `vitest` | Unit testing (e.g., for `locales` and `timezones`) [package.json:69]() |
| **Linting** | `eslint` | Enforcing code quality with `typescript-eslint` [package.json:48, 68]() |
| **Documentation** | `typedoc` | Generating API reference from TypeScript source [package.json:66]() |
| **Demo Generation** | `remotion` | Programmatic video/GIF generation for screenshots [package.json:29-32, 63]() |

**Sources:** [package.json:24-38](), [docs/DEVELOPMENT.md:83-86](), [src/utils/__tests__/locales.test.ts:1-5]()

## External Data Integrations

`ccstatusline` integrates with several system-level tools and external APIs to populate widgets [docs/USAGE.md:26-55]().

### Integration Mapping

| Data Source | Code Entity / Widget | Mechanism |
| :--- | :--- | :--- |
| **Claude Transcript** | `getTranscriptAnalysis()` | JSONL streaming of `~/.claude/transcripts/` [docs/DEVELOPMENT.md:71-71]() |
| **Git Binary** | `GitBranch`, `GitStatus` | Subprocess execution and disk caching [docs/DEVELOPMENT.md:75-75]() |
| **GitHub CLI (`gh`)** | `GitPR`, `GitCIStatus` | Detached helper refreshes with background cache [docs/DEVELOPMENT.md:76-76]() |
| **Anthropic Status** | `ClaudeStatus` | HTTPS fetch from `status.claude.com` with 5m cache [docs/DEVELOPMENT.md:74-74]() |
| **Usage API** | `WeeklyUsage` | OAuth usage endpoint with fetch backoff locks [docs/DEVELOPMENT.md:77-77]() |
| **BCP 47 / IANA** | `src/utils/locales.ts`, `src/utils/timezones.ts` | `Intl` API for locale/timezone normalization [src/utils/timezones.ts:25-36]() |

**Sources:** [docs/DEVELOPMENT.md:49-57](), [docs/USAGE.md:32-34](), [src/utils/timezones.ts:39-41](), [src/utils/locales.ts:1-15]()

---

# Page: Terminal Utilities

# Terminal Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/utils/__tests__/clone-settings.test.ts](src/utils/__tests__/clone-settings.test.ts)
- [src/utils/__tests__/config-dir.test.ts](src/utils/__tests__/config-dir.test.ts)
- [src/utils/__tests__/global-command-resolution.test.ts](src/utils/__tests__/global-command-resolution.test.ts)
- [src/utils/__tests__/global-package-manager.test.ts](src/utils/__tests__/global-package-manager.test.ts)
- [src/utils/__tests__/open-url.test.ts](src/utils/__tests__/open-url.test.ts)
- [src/utils/__tests__/terminal.test.ts](src/utils/__tests__/terminal.test.ts)
- [src/utils/__tests__/update-checker.test.ts](src/utils/__tests__/update-checker.test.ts)
- [src/utils/__tests__/usage-token-buffer.test.ts](src/utils/__tests__/usage-token-buffer.test.ts)
- [src/utils/__tests__/usage-token.test.ts](src/utils/__tests__/usage-token.test.ts)
- [src/utils/clone-settings.ts](src/utils/clone-settings.ts)
- [src/utils/color-sanitize.ts](src/utils/color-sanitize.ts)
- [src/utils/global-command-resolution.ts](src/utils/global-command-resolution.ts)
- [src/utils/global-package-manager.ts](src/utils/global-package-manager.ts)
- [src/utils/open-url.ts](src/utils/open-url.ts)
- [src/utils/package-manager-executable.ts](src/utils/package-manager-executable.ts)
- [src/utils/terminal.ts](src/utils/terminal.ts)
- [src/utils/update-checker.ts](src/utils/update-checker.ts)

</details>



This document covers the terminal environment utilities in `ccstatusline`, including terminal width detection, version management, global command resolution, and environment-specific utilities like URL handling. These utilities provide essential functionality for adapting to different terminal environments and managing installation metadata.

## Version Management System

The version management system handles package version detection across different deployment scenarios. The system uses a dual approach: build-time replacement for production and runtime fallback for development.

### Version Detection Flow

```mermaid
flowchart TD
    getPackageVersion["getPackageVersion()"]
    checkPlaceholder["Check PACKAGE_VERSION constant"]
    versionRegex["Regex Test: /^\d+\.\d+\.\d+/"]
    returnBuildVersion["Return Build Version"]
    
    fallbackPaths["Try Fallback Paths (fs.existsSync)"]
    devPath["../../package.json"]
    prodPath["../package.json"]
    readPackageJson["fs.readFileSync(packageJsonPath)"]
    parseVersion["JSON.parse().version"]
    returnFallback["Return Fallback Version"]
    returnEmpty["Return Empty String"]
    
    getPackageVersion --> checkPlaceholder
    checkPlaceholder --> versionRegex
    versionRegex -->|Valid Version| returnBuildVersion
    versionRegex -->|Still Placeholder| fallbackPaths
    
    fallbackPaths --> devPath
    fallbackPaths --> prodPath
    devPath --> readPackageJson
    prodPath --> readPackageJson
    readPackageJson -->|Success| parseVersion
    readPackageJson -->|Error| returnEmpty
    parseVersion --> returnFallback
```

**Build-Time Version Replacement**
The constant `PACKAGE_VERSION` is initialized with the string `'__PACKAGE_VERSION__'` [src/utils/terminal.ts:7](). During the build process, this placeholder is replaced with the actual version from `package.json`. If the regex test fails (indicating a development environment), the system attempts to find `package.json` relative to `__dirname` [src/utils/terminal.ts:11-30]().

Sources: [src/utils/terminal.ts:5-33]()

## Terminal Width Detection

`ccstatusline` implements a sophisticated width detection algorithm. This is necessary because Claude Code often spawns the process with piped `stdio`, which obscures the immediate parent's controlling TTY.

### Detection Strategy

The system uses a recursive ancestor probe to find the shell process that owns the real PTY. It also supports an explicit environment variable override.

| Step | Method | Logic |
| :--- | :--- | :--- |
| **0** | Environment Override | Checks `process.env.CCSTATUSLINE_WIDTH` before any probing [src/utils/terminal.ts:42-48](). |
| **1** | Platform Check | Returns `null` on `win32` to avoid Unix command errors [src/utils/terminal.ts:52-54](). |
| **2** | Ancestor Probe | Walks up to 8 levels of parent PIDs using `ps -o ppid=` [src/utils/terminal.ts:59-67](). |
| **3** | TTY Discovery | For each PID, checks for a valid TTY (not `?` or `??`) using `ps -o tty=` [src/utils/terminal.ts:68-71](). |
| **4** | Size Query | Queries the TTY using `stty -F` (Linux) or `stty -f` (macOS) to bypass controlling-tty restrictions [src/utils/terminal.ts:138-166](). |
| **5** | Fallback | If ancestor walking fails, attempts `tput cols 2>/dev/null` [src/utils/terminal.ts:79-90](). |

### Terminal Width Logic Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Request Width"]
        B["Walk Parent Processes"]
        C["Query TTY Size"]
        D["Fallback to Tput"]
        E["Environment Override"]
    end

    subgraph "Code Entity Space"
        getTerminalWidth["getTerminalWidth()"]
        probeTerminalWidth["probeTerminalWidth()"]
        getParentProcessId["getParentProcessId(pid)"]
        getTTYForProcess["getTTYForProcess(pid)"]
        getWidthForTTY["getWidthForTTY(tty)"]
        CCSTATUSLINE_WIDTH["CCSTATUSLINE_WIDTH"]
        execSync["execSync()"]
    end

    A --> getTerminalWidth
    getTerminalWidth --> probeTerminalWidth
    probeTerminalWidth --> E
    E -- "process.env" --> CCSTATUSLINE_WIDTH
    probeTerminalWidth -- "loop (depth < 8)" --> getParentProcessId
    getParentProcessId -- "ps -o ppid=" --> execSync
    probeTerminalWidth --> getTTYForProcess
    getTTYForProcess -- "ps -o tty=" --> execSync
    probeTerminalWidth --> getWidthForTTY
    getWidthForTTY -- "stty -F / stty -f" --> execSync
    probeTerminalWidth -- "on failure" --> D
```

Sources: [src/utils/terminal.ts:35-179](), [src/utils/__tests__/terminal.test.ts:54-143]()

## Global Command Resolution

The utility `global-command-resolution.ts` provides logic for identifying where `ccstatusline` is installed and which package manager (`npm` or `bun`) is managing it. This is critical for the TUI to show accurate update/uninstall commands.

### Resolution Logic
- **PATH Resolution**: Uses `where` on Windows and `which -a` on POSIX to find all instances of the binary [src/utils/global-command-resolution.ts:49-72]().
- **Shim Filtering**: Ignores transient `bunx` shims (e.g., `bunx-ccstatusline@latest`) to avoid confusing temporary execution paths with permanent global installs [src/utils/global-command-resolution.ts:39-47]().
- **Cross-Platform Normalization**: Handles WSL `/mnt/c/` vs Windows `C:\` path variations when comparing binary locations to expected package manager bin directories [src/utils/global-command-resolution.ts:132-155]().
- **Active Inspection**: `inspectActiveGlobalCommand` identifies the active binary, its version, and issues warnings if multiple binaries are found on the `PATH` [src/utils/global-package-manager.ts:29-36](), [src/utils/__tests__/global-package-manager.test.ts:68-104]().

Sources: [src/utils/global-command-resolution.ts:13-210](), [src/utils/global-package-manager.ts:1-196](), [src/utils/__tests__/global-command-resolution.test.ts:37-156]()

## Update Checking

`update-checker.ts` manages the interaction with the npm registry to detect new versions and provide installation commands.

- **Registry Query**: Fetches the latest version from `https://registry.npmjs.org/ccstatusline/latest` [src/utils/update-checker.ts:20]().
- **Version Comparison**: Implements a semantic version comparator `compareVersions` that handles numeric parts and pre-release identifiers [src/utils/update-checker.ts:79-98]().
- **Action Generation**: Based on the current installation method (detected via `classifyInstallation`), it generates specific `npm install -g` or `bun add -g` commands [src/utils/update-checker.ts:100-157]().

Sources: [src/utils/update-checker.ts:1-210]()

## External URL Handling

The `openExternalUrl` utility provides a cross-platform way to open URLs in the user's default browser, used primarily for documentation and GitHub links in the TUI.

| Platform | Command Used |
| :--- | :--- |
| **macOS** | `open` [src/utils/open-url.ts:37-42]() |
| **Windows** | `cmd /c start` [src/utils/open-url.ts:43-48]() |
| **Linux** | `xdg-open` with fallback to `gio open` [src/utils/open-url.ts:49-60]() |

It strictly enforces `http:` and `https:` protocols for security [src/utils/open-url.ts:75-80]().

Sources: [src/utils/open-url.ts:1-109](), [src/utils/__tests__/open-url.test.ts:31-76]()

## Credential Utilities (macOS)

For macOS environments, the system includes utilities to retrieve Claude Code credentials from the system keychain.

- **Keychain Dumping**: Uses `security dump-keychain` to find potential credential candidates [src/utils/__tests__/usage-token.test.ts:82-94]().
- **Buffer Management**: Uses an expanded `maxBuffer` of 8MB when dumping the keychain to handle large security databases [src/utils/__tests__/usage-token-buffer.test.ts:38-75]().
- **Candidate Ranking**: Candidates are ranked by modification time (`mdat` attribute) to ensure the most recent credentials are tried first [src/utils/__tests__/usage-token.test.ts:82-108]().

Sources: [src/utils/__tests__/usage-token.test.ts:81-180](), [src/utils/__tests__/usage-token-buffer.test.ts:25-76]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tui/components/GlobalOverridesMenu.tsx](src/tui/components/GlobalOverridesMenu.tsx)
- [src/tui/components/__tests__/GlobalOverridesMenu.test.ts](src/tui/components/__tests__/GlobalOverridesMenu.test.ts)
- [src/types/Settings.ts](src/types/Settings.ts)
- [src/types/index.ts](src/types/index.ts)
- [src/utils/__tests__/renderer-padding-side.test.ts](src/utils/__tests__/renderer-padding-side.test.ts)
- [src/widgets/__tests__/CurrentWorkingDir.test.ts](src/widgets/__tests__/CurrentWorkingDir.test.ts)
- [src/widgets/__tests__/CustomCommand.test.ts](src/widgets/__tests__/CustomCommand.test.ts)

</details>



This page provides comprehensive reference documentation for ccstatusline's types, APIs, configuration schemas, and core interfaces. It serves as the definitive guide for developers working with the codebase and users configuring advanced features.

For step-by-step configuration instructions, see [Configuration Reference](#8.1). For visual examples and usage scenarios, see [Screenshots and Examples](#8.2).

## Core Type System

The ccstatusline type system is built around several key interfaces that define how widgets, settings, and rendering work together.

### Widget Interface Hierarchy

```mermaid
classDiagram
    class Widget {
        +getDefaultColor() string
        +getDescription() string  
        +getDisplayName() string
        +getCategory() string
        +getEditorDisplay(WidgetItem) WidgetEditorDisplay
        +render(WidgetItem, RenderContext, Settings) string
        +getCustomKeybinds() CustomKeybind[]
        +supportsRawValue() boolean
        +supportsColors(WidgetItem) boolean
        +handleEditorAction(string, WidgetItem) WidgetItem
    }
    
    class WidgetItem {
        +id string
        +type string
        +color string
        +backgroundColor string
        +bold boolean
        +character string
        +rawValue boolean
        +customText string
        +commandPath string
        +maxWidth number
        +preserveColors boolean
        +timeout number
        +merge boolean|"no-padding"
        +metadata Record~string,string~
    }
    
    class WidgetEditorDisplay {
        +displayText string
        +modifierText string
    }
    
    class CustomKeybind {
        +key string
        +label string
        +action string
    }
    
    Widget --> WidgetEditorDisplay : "returns"
    Widget --> CustomKeybind : "defines"
    WidgetItem --> Widget : "processed by"
```

Sources: [src/types/Widget.ts:25-57](), [src/types/index.ts:1-8]()

### Settings Schema Architecture

The configuration is managed using Zod schemas, facilitating validation and versioned migrations. The current version is `4` [src/types/Settings.ts:10-10]().

```mermaid
graph TB
    subgraph "Settings_Schema_Hierarchy"
        SettingsSchema["SettingsSchema"]
        SettingsSchema_v1["SettingsSchema_v1"]
        CURRENT_VERSION["CURRENT_VERSION = 4"]
        DEFAULT_SETTINGS["DEFAULT_SETTINGS"]
    end
    
    subgraph "Component_Schemas"
        WidgetItemSchema["WidgetItemSchema"]
        ColorLevelSchema["ColorLevelSchema"]  
        FlexModeSchema["FlexModeSchema"]
        PowerlineConfigSchema["PowerlineConfigSchema"]
        InstallationMetadataSchema["InstallationMetadataSchema"]
        GlobalNumberFormatSchema["GlobalNumberFormatSchema"]
    end
    
    SettingsSchema --> WidgetItemSchema
    SettingsSchema --> ColorLevelSchema
    SettingsSchema --> FlexModeSchema  
    SettingsSchema --> PowerlineConfigSchema
    SettingsSchema --> InstallationMetadataSchema
    SettingsSchema --> GlobalNumberFormatSchema
    CURRENT_VERSION --> SettingsSchema
    SettingsSchema --> DEFAULT_SETTINGS
```

Sources: [src/types/Settings.ts:9-95](), [src/types/PowerlineConfig.ts:4-13]()

## Render Context and Padding Data Flow

The rendering system uses a `RenderContext` object to provide widgets with data, and respects global padding settings that determine how widgets are spaced within the status line.

```mermaid
graph LR
    subgraph "External_Data_Sources"
        StatusJSON["StatusJSON"]
        GitRepo["Git Repository"]
        Transcript["Session JSONL"]
        TermWidth["Terminal Width"]
    end
    
    subgraph "Settings_Overrides"
        PaddingSide["defaultPaddingSide"]
        GlobalBold["globalBold"]
        Minimalist["minimalistMode"]
    end
    
    subgraph "RenderContext"
        data["data: StatusJSON"]
        terminalWidth["terminalWidth: number"]
        isPreview["isPreview: boolean"]
    end
    
    StatusJSON --> data
    TermWidth --> terminalWidth
    
    data --> Widget["Widget.render()"]
    terminalWidth --> Widget
    
    Widget --> Renderer["renderStatusLine()"]
    PaddingSide --> Renderer
    GlobalBold --> Renderer
    Minimalist --> Renderer
```

Sources: [src/types/RenderContext.ts:24-47](), [src/types/Settings.ts:72-79](), [src/utils/renderer.ts:16-61]()

## Global Overrides and Formatting

The TUI provides a `GlobalOverridesMenu` for managing system-wide settings that affect all widgets simultaneously, such as number formatting and minimalist mode.

| Setting | Impact | Code Reference |
|---------|--------|----------------|
| `defaultPaddingSide` | Controls if padding applies to `both`, `left`, or `right` | [src/types/Settings.ts:13-14]() |
| `numberFormat` | Global overrides for `token`, `speed`, `percent`, `memory`, and `cost` | [src/tui/components/GlobalOverridesMenu.tsx:35-56]() |
| `minimalistMode` | Toggles a simplified visual representation | [src/tui/components/GlobalOverridesMenu.tsx:72-72]() |
| `merge: "no-padding"` | Suppresses padding/separators between specific widgets | [src/utils/__tests__/renderer-padding-side.test.ts:111-154]() |

Sources: [src/tui/components/GlobalOverridesMenu.tsx:8-56](), [src/utils/__tests__/renderer-padding-side.test.ts:63-109]()

## Specialized Widget Behaviors

### Path Abbreviation
The `CurrentWorkingDirWidget` supports advanced path manipulation, including home directory abbreviation (`~`) and segment limiting (e.g., `~/.../Projects/app`). It preserves platform-specific separators during abbreviation [src/widgets/__tests__/CurrentWorkingDir.test.ts:72-168]().

### Custom Command Execution
The `CustomCommandWidget` allows external scripts to generate status line content. It pipes a JSON payload to the command's `stdin` containing the current `StatusJSON` and `terminal_width` [src/widgets/__tests__/CustomCommand.test.ts:56-74]().

## Core Settings Structure

The configuration supports up to 3 lines of widgets and detailed Powerline configuration, including theme persistence across lines.

```typescript
export const SettingsSchema = z.object({
    version: z.number().default(4),
    lines: z.array(z.array(WidgetItemSchema)).min(1),
    flexMode: FlexModeSchema.default('full-minus-40'),
    defaultPaddingSide: DefaultPaddingSideSchema.default('both'),
    gitCacheTtlSeconds: z.number().min(0).max(60).default(5),
    minimalistMode: z.boolean().default(false),
    powerline: PowerlineConfigSchema.default({
        enabled: false,
        separators: ['\uE0B0'],
        separatorInvertBackground: [false],
        autoAlign: false,
        continueThemeAcrossLines: false
    })
});
```

Sources: [src/types/Settings.ts:50-95](), [src/types/PowerlineConfig.ts:4-13]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tui/components/GlobalOverridesMenu.tsx](src/tui/components/GlobalOverridesMenu.tsx)
- [src/tui/components/__tests__/GlobalOverridesMenu.test.ts](src/tui/components/__tests__/GlobalOverridesMenu.test.ts)
- [src/types/BlockMetrics.ts](src/types/BlockMetrics.ts)
- [src/types/ClaudeSettings.ts](src/types/ClaudeSettings.ts)
- [src/types/ColorLevel.ts](src/types/ColorLevel.ts)
- [src/types/PowerlineConfig.ts](src/types/PowerlineConfig.ts)
- [src/types/Settings.ts](src/types/Settings.ts)
- [src/utils/__tests__/config.test.ts](src/utils/__tests__/config.test.ts)
- [src/utils/__tests__/migrations.test.ts](src/utils/__tests__/migrations.test.ts)
- [src/utils/__tests__/renderer-padding-side.test.ts](src/utils/__tests__/renderer-padding-side.test.ts)
- [src/utils/config.ts](src/utils/config.ts)
- [src/utils/migrations.ts](src/utils/migrations.ts)
- [src/widgets/GitConflicts.ts](src/widgets/GitConflicts.ts)
- [src/widgets/__tests__/CurrentWorkingDir.test.ts](src/widgets/__tests__/CurrentWorkingDir.test.ts)
- [src/widgets/__tests__/CustomCommand.test.ts](src/widgets/__tests__/CustomCommand.test.ts)
- [src/widgets/__tests__/GitConflicts.test.ts](src/widgets/__tests__/GitConflicts.test.ts)
- [src/widgets/__tests__/SymbolOverride.test.ts](src/widgets/__tests__/SymbolOverride.test.ts)

</details>



This document provides complete reference documentation for ccstatusline's configuration system, including the settings schema, migration system, and configuration file handling. For information about using the interactive TUI to configure ccstatusline, see [Using the TUI Configuration](). For details about the configuration management architecture, see [Architecture Overview]().

## Configuration File Location and Structure

ccstatusline stores its configuration in a JSON file. By default, this is located at `~/.config/ccstatusline/settings.json` [src/utils/config.ts:30-30](). The configuration system automatically creates this directory and file with default settings on first run [src/utils/config.ts:171-172]().

### Configuration File Flow

The system manages the lifecycle of settings from initial load, through validation and migration, to runtime usage and persistence. Writes are performed atomically using a temporary file and rename strategy to prevent corruption [src/utils/config.ts:117-135]().

```mermaid
graph TB
    subgraph "File System"
        ConfigDir["~/.config/ccstatusline/"]
        SettingsFile["settings.json"]
        TempFile["settings.json.[pid].[time].tmp"]
    end
    
    subgraph "Configuration Loading [loadSettings]"
        LoadSettings["loadSettings()"]
        ParseJSON["JSON.parse()"]
        SchemaValidation["SettingsSchema.safeParse()"]
        Migration["migrateConfig()"]
    end
    
    subgraph "Runtime Usage"
        SettingsObject["Settings Object"]
        RenderContext["RenderContext"]
        WidgetRendering["Widget.render()"]
    end
    
    subgraph "Configuration Saving [saveSettings]"
        SaveSettings["saveSettings()"]
        AtomicWrite["writeSettingsJson()"]
        Rename["fs.rename()"]
    end
    
    SettingsFile --> LoadSettings
    LoadSettings --> ParseJSON
    ParseJSON --> SchemaValidation
    SchemaValidation --> Migration
    Migration --> SettingsObject
    
    SettingsObject --> RenderContext
    RenderContext --> WidgetRendering
    
    SettingsObject --> SaveSettings
    SaveSettings --> AtomicWrite
    AtomicWrite --> TempFile
    TempFile --> Rename
    Rename --> SettingsFile
    
    ParseJSON -.->|"Parse Error"| InMemoryDefaults["inMemoryDefaults()"]
    SchemaValidation -.->|"Validation Error"| InMemoryDefaults
```

Sources: [src/utils/config.ts:30-32](), [src/utils/config.ts:117-135](), [src/utils/config.ts:165-200](), [src/utils/config.ts:137-141]()

## Settings Schema Structure

The configuration schema is defined using Zod [src/types/Settings.ts:1-1]() and includes comprehensive validation and default values. The current schema version is 4 [src/types/Settings.ts:10-10]().

```mermaid
graph TB
    subgraph "Core Schema Types"
        SettingsSchema["SettingsSchema"]
        WidgetItemSchema["WidgetItemSchema"]
        PowerlineConfigSchema["PowerlineConfigSchema"]
        InstallationMetadataSchema["InstallationMetadataSchema"]
    end
    
    subgraph "Schema Properties"
        Version["version: number (default: 4)"]
        Lines["lines: WidgetItem[][] (max 3)"]
        FlexMode["flexMode: FlexMode"]
        CompactThreshold["compactThreshold: 1-99"]
        ColorLevel["colorLevel: 0-3"]
        GitCacheTtl["gitCacheTtlSeconds: 0-60"]
        MinimalistMode["minimalistMode: boolean"]
        PowerlineConfig["powerline: PowerlineConfig"]
        Installation["installation: InstallationMetadata"]
        NumFormat["numberFormat: GlobalNumberFormat"]
    end
    
    SettingsSchema --> Version
    SettingsSchema --> Lines
    SettingsSchema --> FlexMode
    SettingsSchema --> CompactThreshold
    SettingsSchema --> ColorLevel
    SettingsSchema --> GitCacheTtl
    SettingsSchema --> MinimalistMode
    SettingsSchema --> PowerlineConfig
    SettingsSchema --> Installation
    SettingsSchema --> NumFormat
    
    Lines --> WidgetItemSchema
    PowerlineConfig --> PowerlineConfigSchema
    Installation --> InstallationMetadataSchema
```

Sources: [src/types/Settings.ts:50-95](), [src/types/Settings.ts:10-10](), [src/types/PowerlineConfig.ts:4-13]()

## Complete Settings Reference

### Core Settings

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `version` | `number` | `4` | Configuration schema version [src/types/Settings.ts:51-51]() |
| `lines` | `WidgetItem[][]` | See default config | Array of widget lines (max 3) [src/types/Settings.ts:52-66]() |
| `flexMode` | `FlexMode` | `'full-minus-40'` | Terminal width calculation mode [src/types/Settings.ts:67-67]() |
| `compactThreshold` | `number` | `60` | Threshold for compact mode (1-99) [src/types/Settings.ts:68-68]() |
| `colorLevel` | `ColorLevel` | `2` | Color support level (0-3) [src/types/Settings.ts:69-69]() |
| `gitCacheTtlSeconds` | `number` | `5` | TTL for git status caching (0-60s) [src/types/Settings.ts:78-78]() |
| `minimalistMode` | `boolean` | `false` | Enable minimalist display [src/types/Settings.ts:79-79]() |

### Visual Customization

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `defaultSeparator` | `string?` | `undefined` | Default separator character between widgets [src/types/Settings.ts:70-70]() |
| `defaultPadding` | `string?` | `undefined` | Default padding around widgets [src/types/Settings.ts:71-71]() |
| `defaultPaddingSide` | `enum` | `'both'` | Sides to apply padding: `both`, `left`, `right` [src/types/Settings.ts:72-72]() |
| `inheritSeparatorColors` | `boolean` | `false` | Whether separators inherit adjacent widget colors [src/types/Settings.ts:73-73]() |
| `overrideBackgroundColor` | `string?` | `undefined` | Global background color override [src/types/Settings.ts:74-74]() |
| `overrideForegroundColor` | `string?` | `undefined` | Global foreground color override [src/types/Settings.ts:75-75]() |
| `globalBold` | `boolean` | `false` | Apply bold formatting globally [src/types/Settings.ts:76-76]() |
| `numberFormat` | `Object?` | `undefined` | Global number formatting overrides [src/types/Settings.ts:77-77]() |

### Powerline Configuration

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `powerline.enabled` | `boolean` | `false` | Enable powerline-style rendering [src/types/Settings.ts:81-81]() |
| `powerline.separators` | `string[]` | `['\uE0B0']` | Powerline separator characters [src/types/Settings.ts:82-82]() |
| `powerline.separatorInvertBackground` | `boolean[]` | `[false]` | Invert background for separators [src/types/Settings.ts:83-83]() |
| `powerline.autoAlign` | `boolean` | `false` | Auto-align separators based on line content [src/types/Settings.ts:87-87]() |
| `powerline.continueThemeAcrossLines` | `boolean` | `false` | Maintain theme sequence across lines [src/types/Settings.ts:88-88]() |

### Default Line Configuration

The default configuration provides a single active line with model, context, and git information [src/types/Settings.ts:54-63]():

```json
[
  [
    { "id": "1", "type": "model", "color": "cyan" },
    { "id": "2", "type": "separator" },
    { "id": "3", "type": "context-length", "color": "brightBlack" },
    { "id": "4", "type": "separator" },
    { "id": "5", "type": "git-branch", "color": "magenta" },
    { "id": "6", "type": "separator" },
    { "id": "7", "type": "git-changes", "color": "yellow" }
  ],
  [],
  []
]
```

## Migration System

ccstatusline includes an automatic migration system [src/utils/migrations.ts:6-11]() that upgrades configuration files between schema versions.

### Migration Logic

```mermaid
graph TB
    subgraph "Version Detection"
        Detect["detectVersion()"]
        HasVersionField{"'version' field?"}
        V1["Return 1"]
        VNum["Return data.version"]
    end
    
    subgraph "Migration Chain [migrateConfig]"
        M12["Migration 1 -> 2: GUIDs & Separators"]
        M23["Migration 2 -> 3: Feature Updates"]
        M34["Migration 3 -> 4: Unified Hide Metadata"]
    end
    
    Detect --> HasVersionField
    HasVersionField -->|No| V1
    HasVersionField -->|Yes| VNum
    
    V1 --> M12
    M12 --> M23
    M23 --> M34
```

Sources: [src/utils/migrations.ts:13-22](), [src/utils/migrations.ts:123-138](), [src/utils/__tests__/migrations.test.ts:20-31]()

### Migration Details

#### Version 1 to 2 Migration
- **Purpose**: Transition to versioned schema and assign unique IDs to widgets [src/utils/__tests__/migrations.test.ts:38-79]().
- **Key Changes**:
  - Assigns unique GUIDs to all widgets using `generateGuid()` [src/utils/migrations.ts:88-88]().
  - Strips separator widgets if a `defaultSeparator` was previously configured [src/utils/migrations.ts:102-102]().

#### Version 3 to 4 Migration
- **Purpose**: Consolidate legacy per-widget boolean hide flags into a unified `metadata.hide` list [src/utils/migrations.ts:123-133]().
- **Key Changes**:
  - Converts flags like `hideNoGit`, `hideZero`, and `hideWhenEmpty` into a comma-separated list in `metadata.hide` [src/utils/migrations.ts:166-185]().
  - Maps legacy states to specific new identifiers (e.g., `git-ahead-behind` expands `hideNoGit` to `no-git,no-upstream`) [src/utils/migrations.ts:184-188]().

Sources: [src/utils/migrations.ts:123-188](), [src/utils/__tests__/migrations.test.ts:95-170]()

## Configuration Loading and Validation

The configuration system provides robust error handling and automatic recovery from invalid configurations.

### Loading Contract

The `loadSettings` function follows a strict recovery contract [src/utils/config.ts:158-164]():
1. **No Overwrite**: If the file cannot be read or fails validation, `loadSettings` NEVER overwrites it. It returns built-in defaults in memory and records the error [src/utils/config.ts:180-182]().
2. **First Run**: Writes default settings only if the file is missing [src/utils/config.ts:171-172]().
3. **Atomic Writes**: All persistence happens through `writeSettingsJson`, which uses a temp-file-and-rename strategy to prevent torn writes [src/utils/config.ts:117-135]().
4. **Validation**: Migrated configs are only persisted if they pass `SettingsSchema.safeParse()` [src/utils/config.ts:207-213]().

### Error States

| Error Condition | Behavior |
|-----------------|----------|
| File Missing | Writes `DEFAULT_SETTINGS` to disk [src/utils/config.ts:171-172]() |
| Invalid JSON | Returns `inMemoryDefaults()`, file unchanged [src/utils/config.ts:180-182]() |
| Schema Violation | Returns `inMemoryDefaults()`, file unchanged [src/utils/config.ts:211-213]() |
| Migration Failure | Returns `inMemoryDefaults()`, file unchanged [src/utils/config.ts:191-194]() |

Sources: [src/utils/config.ts:158-214](), [src/utils/__tests__/config.test.ts:89-108]()

## Global Overrides and Formatting

The TUI provides a `GlobalOverridesMenu` to manage settings that affect the entire status line.

### Number Formatting
Users can cycle global number styles (e.g., `precise` -> `compact` -> `whole`) for specific categories like `token`, `speed`, or `cost` [src/tui/components/GlobalOverridesMenu.tsx:35-56](). This is handled by `cycleGlobalNumberStyle` which updates the `numberFormat` property in the `Settings` object.

### Custom Symbols
Many widgets support symbol overrides via `metadata` (e.g., `symbolAhead`, `symbolClean`) [src/widgets/GitConflicts.ts:28-30](). These are managed through `setSlotSymbol` and `getSlotSymbol` utilities [src/widgets/shared/symbol-override.ts:22-26]().

Sources: [src/tui/components/GlobalOverridesMenu.tsx:35-80](), [src/widgets/GitConflicts.ts:41-62](), [src/widgets/__tests__/SymbolOverride.test.ts:115-122]()

---

# Page: Screenshots and Examples

# Screenshots and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [remotion/index.ts](remotion/index.ts)
- [remotion/root.tsx](remotion/root.tsx)
- [remotion/tuiDemo.tsx](remotion/tuiDemo.tsx)
- [screenshots/autoAlign.png](screenshots/autoAlign.png)
- [screenshots/blockTimer.png](screenshots/blockTimer.png)
- [screenshots/blockTimerSmall.png](screenshots/blockTimerSmall.png)
- [screenshots/cwdAndSessionCost.png](screenshots/cwdAndSessionCost.png)
- [screenshots/demo.gif](screenshots/demo.gif)
- [screenshots/emojiSupport.png](screenshots/emojiSupport.png)
- [screenshots/global.png](screenshots/global.png)

</details>



This document provides visual examples and screenshots of `ccstatusline` in action, including the interactive TUI configuration interface, various widget outputs, and different configuration scenarios. The examples demonstrate the practical usage of the widget system, configuration options, and rendered status line outputs.

For detailed information about the underlying architecture, see [Architecture Overview](). For configuration options reference, see [Configuration Reference]().

## Main Interface Screenshots

### Global Status Line Display

The global interface demonstrates `ccstatusline`'s output integrated with the Claude Code CLI environment. It features a powerline-style status bar that combines metrics from multiple data sources into a cohesive visual line.

![Global Interface](screenshots/global.png)

This screenshot demonstrates:
- **Powerline formatting** with segment separators and background color transitions.
- **Multiple widget types** including model info, git status, token metrics, and session data.
- **Terminal width adaptation** showing how the status line fits the available space.
- **Real-time data integration** from JSONL transcripts and git repositories.

### Visual Element to Code Mapping

```mermaid
graph LR
    subgraph "VisualElements" ["Visual Elements"]
        StatusLine["Status Line Display"]
        Segments["Powerline Segments"]
        Separators["Segment Separators"]
        Colors["ANSI Color Codes"]
    end
    
    subgraph "CodeEntities" ["Code Entity Space"]
        Renderer["RenderContext"]
        PowerlineFormat["powerlineFormat()"]
        WidgetRegistry["WidgetRegistry"]
        ANSIUtils["terminalWidth()"]
    end
    
    StatusLine --> Renderer
    Segments --> PowerlineFormat
    Separators --> PowerlineFormat
    Colors --> ANSIUtils
    Segments --> WidgetRegistry
```

Sources: `screenshots/global.png`, [src/utils/render.ts:1-100](), [src/utils/powerline.ts:1-50](), [src/utils/widgets.ts:1-143](), [src/utils/terminal.ts:1-50]()

## TUI Configuration Interface

### Configuration Screens

The TUI provides an interactive React-based interface using `ink` to manage settings without manual JSON editing. The `TUIDemo` component simulates these transitions for documentation and demo purposes [remotion/tuiDemo.tsx:5-17]().

![TUI Main Menu](screenshots/autoAlign.png)

The TUI allows for:
- **Widget Management**: Adding, removing, and reordering widgets via an items editor [remotion/tuiDemo.tsx:62-63]().
- **Auto-Alignment**: Configuring how widgets distribute across the terminal width.
- **Theme Selection**: Choosing from pre-defined palettes like `nord`, `dracula`, or `monokai` [remotion/tuiDemo.tsx:101-204]().
- **Emoji Support**: Native rendering of icons and symbols within the configuration screens.

![Emoji Support](screenshots/emojiSupport.png)

### Session and Cost Monitoring

Specialized widgets track Claude Code usage metrics, such as session cost and current working directory. The TUI provides modes for displaying usage as time, progress bars, or sliders [remotion/tuiDemo.tsx:21-21]().

![CWD and Session Cost](screenshots/cwdAndSessionCost.png)

### TUI System Architecture Mapping

```mermaid
graph TB
    subgraph "TUIComponents" ["TUI Components"]
        MainMenu["Main Menu Screen"]
        ItemsEditor["Items Editor Screen"]
        WidgetEditors["Widget-specific Editors"]
        Preview["Live Preview Panel"]
    end
    
    subgraph "InkImplementation" ["React/Ink Implementation"]
        App["App Component"]
        MenuComponent["Menu Component"]
        EditorComponents["Editor Components"]
        PreviewHook["usePreview Hook"]
    end
    
    subgraph "NavigationSystem" ["Navigation & State"]
        Router["TUI Router Logic"]
        StateManager["Settings State"]
        InputHandler["useInput Hook"]
    end
    
    MainMenu --> App
    ItemsEditor --> MenuComponent
    WidgetEditors --> EditorComponents
    Preview --> PreviewHook
    
    MenuComponent --> Router
    EditorComponents --> StateManager
    PreviewHook --> InputHandler
```

Sources: `remotion/tuiDemo.tsx:19-76`, `screenshots/autoAlign.png`, `screenshots/cwdAndSessionCost.png`, [src/tui/App.tsx:1-100](), [src/tui/components/Menu.tsx:1-100](), [src/utils/settings.ts:1-200]()

## Widget Output Examples

### Token and Context Widgets

| Widget Type | Output Example | Data Source | Implementation |
|-------------|----------------|-------------|----------------|
| `token_count` | `📊 1.2K tokens` | JSONL transcript | [src/widgets/tokens.ts:1-100]() |
| `context_usage` | `🧠 85% context` | Claude API data | [src/widgets/context.ts:1-100]() |
| `session_duration` | `⏱️ 15m 32s` | Timestamp logic | [src/widgets/session.ts:1-100]() |
| `model_info` | `🤖 claude-3.5-sonnet` | Claude config | [src/widgets/model.ts:1-100]() |

### Git Integration Widgets

| Widget Type | Output Example | Repository State | Implementation |
|-------------|----------------|------------------|----------------|
| `git_branch` | `🌿 main` | Current branch | [src/widgets/git.ts:1-150]() |
| `git_status` | `📝 3M 1A` | Modified/Added | [src/widgets/git.ts:1-150]() |
| `git_stash` | `📦 2` | Stashed changes | [src/widgets/git.ts:1-150]() |

### Widget Implementation Mapping

```mermaid
graph LR
    subgraph "WidgetOutputs" ["Widget Outputs"]
        TokenDisplay["Token Count Display"]
        GitDisplay["Git Status Display"]
        SessionDisplay["Session Timer Display"]
    end
    
    subgraph "WidgetClasses" ["Code Entity Space"]
        TokenWidget["TokenCountWidget"]
        GitWidget["GitStatusWidget"]
        SessionWidget["SessionWidget"]
    end
    
    subgraph "DataProcessing" ["Data Sources"]
        JSONLParser["JSONLProcessor"]
        GitCommands["execCommand"]
        SessionCalc["calculateDuration"]
    end
    
    TokenDisplay --> TokenWidget
    GitDisplay --> GitWidget
    SessionDisplay --> SessionWidget
    
    TokenWidget --> JSONLParser
    GitWidget --> GitCommands
    SessionWidget --> SessionCalc
```

Sources: [src/widgets/tokens.ts:1-100](), [src/widgets/git.ts:1-150](), [src/widgets/session.ts:1-100](), [src/utils/jsonl.ts:1-20](), [src/utils/git.ts:1-100](), [src/utils/time.ts:1-50]()

## Configuration Examples

### Advanced Configuration with Custom Widgets

```json
{
  "items": [
    {"type": "custom_text", "text": "AI Session"},
    {"type": "model_info", "show_version": true},
    {"type": "token_count", "format": "detailed"},
    {"type": "context_usage", "threshold": 80},
    {"type": "session_duration", "format": "mm:ss"},
    {"type": "git_status", "show_stash": true},
    {"type": "custom_command", "command": "date +%H:%M"}
  ],
  "powerline": true,
  "separators": {
    "left": "",
    "right": ""
  }
}
```

### Configuration to Widget Mapping

```mermaid
graph TD
    subgraph "ConfigurationSchema" ["Configuration Space"]
        SettingsJSON["settings.json"]
        ItemsArray["items[]"]
        WidgetConfig["Widget Config Objects"]
    end
    
    subgraph "SettingsSystem" ["Settings Management"]
        SettingsManager["SettingsManager"]
        Schema["SettingsSchema"]
        Migration["migrationSystem"]
    end
    
    subgraph "Instantiation" ["Widget Instantiation"]
        WidgetFactory["createWidget()"]
        WidgetRegistry["WIDGET_REGISTRY"]
        WidgetInstance["Widget Instances"]
    end
    
    SettingsJSON --> SettingsManager
    ItemsArray --> Schema
    WidgetConfig --> Migration
    
    SettingsManager --> WidgetFactory
    Schema --> WidgetRegistry
    Migration --> WidgetFactory
    
    WidgetFactory --> WidgetInstance
    WidgetRegistry --> WidgetInstance
```

Sources: [src/utils/settings.ts:1-200](), [src/types/settings.ts:1-100](), [src/utils/migration.ts:1-100](), [src/utils/widgets.ts:1-143]()

## Runtime Examples

### Development Mode Output

When running in development mode with verbose output enabled via the CLI:

```bash
$ ccstatusline --dev --verbose
[DEBUG] Loading settings from ~/.config/ccstatusline/settings.json
[DEBUG] Processing JSONL transcript: 1247 tokens, 3 blocks
[DEBUG] Git status: main branch, 2 modified files
[DEBUG] Rendering 6 widgets with powerline formatting
🤖 claude-3.5-sonnet  📊 1.2K tokens  🧠 85%  ⏱️ 15m 32s  🌿 main +2  14:32
```

### Error Handling Examples

The system is designed to handle missing external dependencies or malformed data gracefully.

| Error Type | Visual Indicator | Fallback Behavior |
|------------|------------------|-------------------|
| Git not installed | `❌ git` | Skips git-related widgets [src/utils/git.ts:1-50]() |
| JSONL parse error | `❌ metrics` | Shows default or empty values [src/utils/jsonl.ts:1-20]() |
| Command timeout | `⏱️ timeout` | Aborts execution of `custom_command` |
| Corrupt Settings | `⚠️ config` | Loads default internal settings [src/utils/settings.ts:1-100]() |

Sources: [src/utils/git.ts:1-100](), [src/utils/jsonl.ts:1-20](), [src/utils/settings.ts:1-200]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bun.lock](bun.lock)
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- [docs/USAGE.md](docs/USAGE.md)
- [package.json](package.json)
- [screenshots/powerline-flex.png](screenshots/powerline-flex.png)
- [src/ccstatusline.ts](src/ccstatusline.ts)
- [src/tui/App.tsx](src/tui/App.tsx)
- [src/tui/__tests__/App.test.ts](src/tui/__tests__/App.test.ts)
- [src/tui/components/MainMenu.tsx](src/tui/components/MainMenu.tsx)
- [src/tui/components/index.ts](src/tui/components/index.ts)
- [src/types/RenderContext.ts](src/types/RenderContext.ts)
- [src/types/TokenMetrics.ts](src/types/TokenMetrics.ts)
- [src/utils/__tests__/claude-settings.test.ts](src/utils/__tests__/claude-settings.test.ts)
- [src/utils/__tests__/compaction.test.ts](src/utils/__tests__/compaction.test.ts)
- [src/utils/__tests__/jsonl-lines.test.ts](src/utils/__tests__/jsonl-lines.test.ts)
- [src/utils/__tests__/jsonl-metrics.test.ts](src/utils/__tests__/jsonl-metrics.test.ts)
- [src/utils/__tests__/renderer-separator-collapse.test.ts](src/utils/__tests__/renderer-separator-collapse.test.ts)
- [src/utils/__tests__/usage-fetch.test.ts](src/utils/__tests__/usage-fetch.test.ts)
- [src/utils/__tests__/usage-prefetch.test.ts](src/utils/__tests__/usage-prefetch.test.ts)
- [src/utils/__tests__/widgets.test.ts](src/utils/__tests__/widgets.test.ts)
- [src/utils/claude-settings.ts](src/utils/claude-settings.ts)
- [src/utils/compaction.ts](src/utils/compaction.ts)
- [src/utils/context-window.ts](src/utils/context-window.ts)
- [src/utils/jsonl-blocks.ts](src/utils/jsonl-blocks.ts)
- [src/utils/jsonl-lines.ts](src/utils/jsonl-lines.ts)
- [src/utils/jsonl-metrics.ts](src/utils/jsonl-metrics.ts)
- [src/utils/renderer.ts](src/utils/renderer.ts)
- [src/utils/usage-fetch.ts](src/utils/usage-fetch.ts)
- [src/utils/usage-prefetch.ts](src/utils/usage-prefetch.ts)
- [src/utils/usage-types.ts](src/utils/usage-types.ts)
- [src/utils/widget-manifest.ts](src/utils/widget-manifest.ts)
- [src/utils/widgets.ts](src/utils/widgets.ts)
- [src/widgets/index.ts](src/widgets/index.ts)
- [tsconfig.json](tsconfig.json)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within `ccstatusline`.

## Core Concepts

### Widget
A **Widget** is the fundamental unit of display in the status line. Each widget is responsible for fetching specific data (e.g., Git branch, token counts) and formatting it for terminal output.

*   **Implementation**: Defined by the `Widget` interface in [src/types/Widget.ts:10-25]().
*   **Registration**: All available widgets are registered in the `WIDGET_MANIFEST` [src/utils/widget-manifest.ts:19-103]().
*   **Lifecycle**:
    1.  **Instantiation**: Created via the manifest `create()` function in `getWidget` [src/utils/widgets.ts:38-40]().
    2.  **Rendering**: The `render(context: RenderContext)` method is called with current session data [src/types/Widget.ts:13-13]().
    3.  **Coloring**: `getDefaultColor()` provides the fallback color if no override exists [src/types/Widget.ts:16-16]().

**Sources**: [src/types/Widget.ts:10-25](), [src/utils/widget-manifest.ts:19-103](), [src/utils/widgets.ts:38-44]()

### Powerline
A visual style characterized by arrow-like separators and alternating background colors between segments.

*   **Logic**: Handled in `renderPowerlineStatusLine` [src/utils/renderer.ts:129-310]().
*   **Themes**: Predefined color sets (e.g., "Nord", "Solarized") managed by `getPowerlineTheme` [src/utils/colors.ts:33-34]().
*   **Caps**: Special characters used at the very beginning (`startCaps`) and end (`endCaps`) of a status line [src/utils/renderer.ts:148-159]().
*   **Flex Mode**: In Powerline mode, flex separators work as layout spacers to right-align content or absorb available width [src/utils/renderer.ts:181-200]().

**Sources**: [src/utils/renderer.ts:129-310](), [src/utils/colors.ts:33-34](), [README.md:81-81]()

### Context Percentage
A metric representing how much of the Claude model's context window is currently occupied by the conversation transcript.

*   **Calculation**: Derived in `calculateContextPercentage` [src/utils/context-percentage.ts:35-35]().
*   **Usage**: Influences "Flex Mode" behavior where the status line might compact itself if the context is nearly full (e.g., the `full-until-compact` setting) [src/utils/renderer.ts:118-124]().

**Sources**: [src/utils/context-percentage.ts:35-35](), [src/utils/renderer.ts:118-124]()

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **JSONL** | "JSON Lines". The format used by Claude Code for its session transcripts (`transcript.jsonl`). | [src/ccstatusline.ts:124-134]() |
| **Compaction** | An event where Claude Code reduces the conversation context. Detected by scanning `compact_boundary` markers. | [src/utils/compaction.ts:12-15]() |
| **SGR Codes** | "Select Graphic Rendition". ANSI escape sequences used for colors and formatting. | [src/utils/ansi.ts:25-25]() |
| **Flex Separator** | A layout element that consumes remaining horizontal space to push subsequent widgets to the right. | [src/utils/widget-manifest.ts:66-66]() |
| **Thinking Effort** | A Claude feature (low/medium/high/xhigh) that determines reasoning depth. | [src/widgets/ThinkingEffort.ts:1-70]() |
| **Transcript Path** | The filesystem path to the current session's `.jsonl` file, provided via `stdin`. | [src/types/StatusJSON.ts:12-12]() |
| **Usage Prefetch** | The process of fetching API usage/billing data before rendering to avoid blocking. | [src/utils/usage-prefetch.ts:43-43]() |
| **Poisoned Lock** | A usage fetch lock with an impossible deadline (e.g. >24h ahead) usually caused by clock jumps. | [src/utils/usage-fetch.ts:29-35]() |

**Sources**: [src/ccstatusline.ts:124-134](), [src/utils/compaction.ts:12-15](), [src/utils/usage-fetch.ts:29-35](), [docs/USAGE.md:35-35]()

---

## System Data Flow

The following diagram illustrates how data flows from Claude Code's internal state into the rendered status line.

### Data Transformation Flow
"Natural Language Space" (User Concept) $\rightarrow$ "Code Entity Space" (Implementation)

```mermaid
graph TD
    subgraph "Claude_Code_CLI"
        A["Status JSON (stdin)"]
    end

    subgraph "ccstatusline_Entry"
        B["readStdin()"] --> C["StatusJSONSchema.parse()"]
    end

    subgraph "Data_Processing"
        C --> D["getTranscriptAnalysis()"]
        C --> E["getSkillsMetrics()"]
        C --> F["prefetchUsageDataIfNeeded()"]
        C --> K["prefetchClaudeStatusIfNeeded()"]
    end

    subgraph "Rendering_Engine"
        G["RenderContext"]
        D & E & F & C & K --> G
        G --> H["preRenderAllWidgets()"]
        H --> I["renderStatusLine()"]
    end

    subgraph "Output"
        I --> J["process.stdout.write()"]
    end

    style A stroke-dasharray: 5 5
    style J stroke-width:4px
```

**Sources**: [src/ccstatusline.ts:50-77](), [src/ccstatusline.ts:124-177](), [src/utils/renderer.ts:30-32]()

---

## Widget Architecture

Widgets are categorized by their data source. The `RenderContext` acts as a unified data bus.

### Widget Interaction Diagram

```mermaid
classDiagram
    class RenderContext {
        +StatusJSON data
        +TokenMetrics tokenMetrics
        +RenderUsageData usageData
        +SkillsMetrics skillsMetrics
        +CompactionData compactionData
        +number terminalWidth
    }

    class Widget {
        <<interface>>
        +render(context) string
        +getDisplayName() string
        +getCategory() string
    }

    class ModelWidget {
        +render(context)
    }

    class GitBranchWidget {
        +render(context)
    }

    class CompactionCounterWidget {
        +render(context)
    }

    Widget <|-- ModelWidget
    Widget <|-- GitBranchWidget
    Widget <|-- CompactionCounterWidget
    ModelWidget ..> RenderContext : "consumes context.data"
    CompactionCounterWidget ..> RenderContext : "consumes context.compactionData"
```

**Sources**: [src/types/Widget.ts:10-25](), [src/types/RenderContext.ts:45-74](), [src/widgets/index.ts:1-88]()

---

## Configuration & Persistence

*   **Settings File**: Usually located at `~/.config/ccstatusline/settings.json`. Managed via `loadSettings` and `saveSettings` [src/utils/config.ts:16-17]().
*   **Claude Settings**: The integration modifies Claude Code's `settings.json` to inject the `ccstatusline` command [src/utils/claude-settings.ts:10-10]().
*   **Usage Cache**: API usage data is cached in `~/.cache/ccstatusline/usage.json` to avoid hitting rate limits [src/utils/usage-fetch.ts:23-25]().
*   **Flex Mode**: Determines how the status line behaves regarding terminal width (e.g., `full-minus-40` to reserve space for Claude's auto-compact messages) [src/utils/renderer.ts:115-117]().
*   **Git Cache**: Local git command results are cached under `~/.cache/ccstatusline/git-cache` to improve rendering performance [docs/DEVELOPMENT.md:54-54]().

**Sources**: [src/utils/config.ts:16-18](), [src/utils/usage-fetch.ts:23-25](), [docs/DEVELOPMENT.md:51-57]()