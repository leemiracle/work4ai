<!-- source: DeepWiki mcp.deepwiki.com · repo sirmalloc/ccstatusline · page 3 Architecture Overview · fetched 2026-11-19 -->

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

