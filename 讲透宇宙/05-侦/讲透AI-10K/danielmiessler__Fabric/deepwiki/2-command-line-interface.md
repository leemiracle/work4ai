<!-- source: DeepWiki mcp.deepwiki.com · repo danielmiessler/Fabric · page 2 Command-Line Interface · fetched 2026-11-19 -->

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [completions/_fabric](completions/_fabric)
- [completions/fabric.bash](completions/fabric.bash)
- [completions/fabric.fish](completions/fabric.fish)
- [internal/cli/flags.go](internal/cli/flags.go)
- [internal/cli/help.go](internal/cli/help.go)

</details>



The Command-Line Interface (CLI) serves as Fabric's primary interaction layer, enabling users to route queries through AI providers using patterns, contexts, and sessions. Coordinated by the main entry point defined in `internal/cli/cli.go` [internal/cli/cli.go:17-121](), the CLI processes user flags, sets up internationalization, initializes plugin registries, and delegates execution to specialized tool and chat handlers.

For detailed information about specific CLI subsystems, refer to the following child pages:
- [Basic Usage and Flags](#2.1) — Document core CLI flags for pattern selection, model/vendor choice, streaming, and basic options. Covers the `Flags` struct in `internal/cli/flags.go` [internal/cli/flags.go:28-72]() and the `go-flags` parsing library.
- [Configuration System](#2.2) — Explain the configuration hierarchy (CLI args, YAML config, environment variables) and setup process. Covers `assignWithConversion`, YAML merging, and per-pattern model mapping via environment variables.
- [Output Options and Notifications](#2.3) — Document output handling (file, clipboard, stdout), notification systems (desktop notifications, custom notification commands), and result formatting.
- [Internationalization and Language Support](#2.4) — Explain the i18n system, supported languages, locale detection priority, and how to use language-specific features.
- [Advanced CLI Features](#2.5) — Cover advanced options like dry-run mode, thinking levels, image generation, thinking suppression, metadata display, and the `--readpattern` flag.
- [Shell Completion](#2.6) — Document shell completion installation and usage for bash, zsh, and fish, including completion scripts in `completions/`.

Sources: [internal/cli/cli.go:17-121](), [internal/cli/flags.go:28-72]()

## CLI Architecture and Code Entity Mapping

The CLI master orchestrator function executes command-line parsing into the `Flags` struct `internal/cli/flags.go` [internal/cli/flags.go:28-72](), establishes configuration parameters, and configures the file-system database (`fsdb.NewDb`) and the plugin registry (`core.NewPluginRegistry`) via initialization hooks `internal/cli/initialization.go` [internal/cli/initialization.go:16-32]().

Title: "CLI Initialization to Code Entities"
```mermaid
graph TB
    UserShell[""UserShellSession""] -->|"fabric command"| CliEntry[""Cli(version string)"<br/>internal/cli/cli.go:17-121"]
    
    subgraph InitializationLayer[""Initialization Layer""]
        CliEntry -->|"Init()"| ParseFlags[""Flags"<br/>internal/cli/flags.go:28-72"]
        CliEntry -->|"i18n.Init()"| InitI18n[""i18n.Init()"<br/>internal/i18n"]
        CliEntry -->|"initializeFabric()"| InitFab[""initializeFabric()"<br/>internal/cli/initialization.go:16-32"]
    end
    
    subgraph CoreEntities[""Core Entities""]
        InitFab -->|"fsdb.NewDb()"| FileSystemDB[""fsdb.Db"<br/>internal/plugins/db/fsdb"]
        InitFab -->|"core.NewPluginRegistry()"| PluginReg[""core.PluginRegistry"<br/>internal/core"]
    end
    
    CliEntry -->|"handleToolProcessing()"| ToolProc[""handleToolProcessing()"<br/>internal/cli/tools.go:14-147"]
    CliEntry -->|"handleChatProcessing()"| ChatProc[""handleChatProcessing()"<br/>internal/cli/"]
```
Sources: [internal/cli/cli.go:17-121](), [internal/cli/initialization.go:16-32](), [internal/cli/flags.go:28-72](), [internal/cli/tools.go:14-147]()

## Basic Usage and Flags

User preferences and runtime options are captured via the `Flags` struct `internal/cli/flags.go` [internal/cli/flags.go:28-72](), which relies on the `go-flags` package `internal/cli/flags.go` [internal/cli/flags.go:20](). These options control pattern bindings (`Pattern`), variable assignments (`PatternVariables`), model specifications (`Model`, `Vendor`), and generation hyperparameters like `Temperature` and `TopP`. Translated help output is handled via `TranslatedHelpWriter` `internal/cli/help.go` [internal/cli/help.go:112-115]() mapping flag names to i18n keys `internal/cli/help.go` [internal/cli/help.go:16-109]().

For detailed documentation on basic flags, struct definitions, and option parsing, see [Basic Usage and Flags](#2.1).

Sources: [internal/cli/flags.go:20-72](), [internal/cli/help.go:16-115]()

## Configuration System

Fabric supports a flexible configuration hierarchy merging command-line flags, YAML configuration files, and environment variables. Setup operations are managed through initialization logic that guarantees the existence of configuration directories and environment files under `~/.config/fabric`.

For detailed information on configuration precedence and setup procedures, see [Configuration System](#2.2).

Sources: [internal/cli/initialization.go:35-55](), [internal/cli/flags.go:28-72]()

## Command Execution Flow and Tool Dispatch

Once initialization completes, the CLI dispatches execution to specific handlers based on active flags. Tool operations such as YouTube processing, web scraping, and Spotify metadata retrieval are executed during the command pipeline through `handleToolProcessing` `internal/cli/tools.go` [internal/cli/tools.go:14-147]().

Title: "Tool and Chat Execution Flow"
```mermaid
sequenceDiagram
    participant CLI as "Cli(version)"<br/>internal/cli/cli.go:17
    participant ToolHandler as "handleToolProcessing()"<br/>internal/cli/tools.go:14
    participant YouTubePlugin as "registry.YouTube"<br/>internal/tools/youtube
    participant ChatHandler as "handleChatProcessing()"<br/>internal/cli/
    participant OutputSys as "WriteOutput()"<br/>internal/cli/
    
    CLI->>ToolHandler: handleToolProcessing(currentFlags, registry)
    alt YouTube Flag Set
        ToolHandler->>YouTubePlugin: GetVideoOrPlaylistId()
        YouTubePlugin-->>ToolHandler: videoId, playlistId
        ToolHandler->>ToolHandler: processYoutubeVideo()
    end
    ToolHandler-->>CLI: messageTools
    
    alt IsChatRequest
        CLI->>ChatHandler: handleChatProcessing(currentFlags, registry, messageTools)
    else Non-Chat Tool Operation
        CLI->>OutputSys: WriteOutput(messageTools, outputFile)
    end
```
Sources: [internal/cli/cli.go:17-191](), [internal/cli/tools.go:14-147]()

## Output Options and Notifications

Result handling in Fabric supports writing output directly to files using file output routines, copying results to the system clipboard (`--copy`), or streaming directly to standard output (`--stream`). 

For detailed information, see [Output Options and Notifications](#2.3).

Sources: [internal/cli/cli.go:185-191]()

## Internationalization and Language Support

Internationalization (i18n) is initialized early in the command cycle via language bindings. It prioritizes explicit CLI arguments like `--language` `internal/cli/flags.go` [internal/cli/flags.go:71]() over system locale settings.

For detailed information, see [Internationalization and Language Support](#2.4).

Sources: [internal/cli/flags.go:71](), [internal/cli/help.go:11-13]()

## Advanced CLI Features

Advanced options include dry-run modes, thinking level adjustments, image generation parameters, thinking block suppression, and pattern inspection via `--readpattern` `internal/cli/flags.go` [internal/cli/flags.go:43]().

For detailed information, see [Advanced CLI Features](#2.5).

Sources: [internal/cli/flags.go:43]()

## Shell Completion System

Fabric ships with shell completion scripts for `bash` `completions/fabric.bash` [completions/fabric.bash:1](), `zsh` `completions/_fabric` [completions/_fabric:1](), and `fish` `completions/fabric.fish` [completions/fabric.fish:1](). These scripts dynamically query the running binary using `--shell-complete-list` to populate available patterns, models, and contexts.

For installation instructions and usage guides, see [Shell Completion](#2.6).

Sources: [completions/fabric.bash:1](), [completions/_fabric:1](), [completions/fabric.fish:1]()

---

