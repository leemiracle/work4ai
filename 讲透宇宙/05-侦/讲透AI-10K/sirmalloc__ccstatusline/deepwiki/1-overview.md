<!-- source: DeepWiki mcp.deepwiki.com · repo sirmalloc/ccstatusline · page 1 Overview · fetched 2026-11-19 -->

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

