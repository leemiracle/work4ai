# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/config/FUTURE.md](docs/config/FUTURE.md)
- [docs/config/README.md](docs/config/README.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/agent/agent.go](internal/agent/agent.go)
- [internal/agent/coordinator.go](internal/agent/coordinator.go)
- [internal/app/app.go](internal/app/app.go)
- [internal/app/resolve_session_test.go](internal/app/resolve_session_test.go)
- [internal/cmd/root.go](internal/cmd/root.go)
- [internal/cmd/run.go](internal/cmd/run.go)
- [internal/config/clone_test.go](internal/config/clone_test.go)
- [internal/config/shellconfig_option_test.go](internal/config/shellconfig_option_test.go)
- [internal/event/event.go](internal/event/event.go)
- [internal/event/event_test.go](internal/event/event_test.go)
- [internal/event/identifier.go](internal/event/identifier.go)
- [internal/shellconfig/load_test.go](internal/shellconfig/load_test.go)
- [internal/shellconfig/options.go](internal/shellconfig/options.go)
- [internal/shellconfig/options_test.go](internal/shellconfig/options_test.go)
- [internal/shellconfig/register.go](internal/shellconfig/register.go)
- [internal/skills/builtin/crush-config/SKILL.md](internal/skills/builtin/crush-config/SKILL.md)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of Crush, a terminal-based AI coding assistant designed for software development [README.md:1-9](). It covers the system's high-level architecture, core runtime components, subsystem interactions, data flows, and configuration mechanics. This overview serves as the entry point for contributors and advanced users seeking to understand how the major system layers (`CLI`, `TUI`, `Agent`, `Tools`, `Config`, and `Storage`) interoperate.

For specific subsystem implementation details, refer to the respective modules:
- Initialization and command-line entry points: `internal/cmd/root.go` [internal/cmd/root.go:81-155]() and `internal/cmd/run.go` [internal/cmd/run.go:31-165]()
- Orchestration and lifecycle management: `internal/app/app.go` [internal/app/app.go:55-189]()
- Configuration persistence and merging: `internal/config/config.go` [internal/config/config.go:54-113]() and `docs/config/README.md` [docs/config/README.md:15-39]()
- Agent coordination and tool execution: `internal/agent/coordinator.go` [internal/agent/coordinator.go:118-149]() and `internal/agent/agent.go` [internal/agent/agent.go:136-170]()

Sources: [README.md:1-9](), [internal/cmd/root.go:81-155](), [internal/cmd/run.go:31-165](), [internal/app/app.go:55-189](), [internal/agent/coordinator.go:118-149]()

---

## What is Crush?

Crush is a terminal-first AI coding assistant written in Go [go.mod:1-3]() that bridges local developer workflows (such as source code repositories, language servers [internal/app/app.go:116](), shell execution [go.mod:75](), and Model Context Protocol servers [go.mod:49]()) with remote or local LLM providers [go.mod:10](). Built on top of the Charm ecosystem (using `bubbletea/v2` for the terminal user interface [go.mod:7](), `lipgloss/v2` for styling [go.mod:12](), and `fantasy` for model abstraction [go.mod:10]()), Crush operates in both interactive TUI mode [internal/cmd/root.go:110-154]() and non-interactive scripted/piped execution mode (`crush run`) [internal/cmd/run.go:31-164]().

Sources: [go.mod:1-77](), [internal/cmd/root.go:110-154](), [internal/cmd/run.go:31-164]()

---

## System Architecture

### High-Level Component Diagram

The following diagram bridges natural language subsystem descriptions to concrete code entities within the Crush codebase, illustrating how data and control flow across layers.

```mermaid
graph TB
    subgraph "CLIEntryLayer"
        Main["main.go"] --> RootCmd["cmd.rootCmd<br/>internal/cmd/root.go"]
        RootCmd --> RunCmd["cmd.runCmd<br/>internal/cmd/run.go"]
        RootCmd --> AppInit["app.New()<br/>internal/app/app.go"]
    end

    subgraph "ConfigurationAndStorageLayer"
        ConfigStore["config.ConfigStore<br/>internal/config"]
        CrushRC["shellconfig<br/>docs/config/README.md"]
        SQLite["sql.DB & db.Queries<br/>internal/db"]
        SessionSvc["session.Service<br/>internal/session"]
        MessageSvc["message.Service<br/>internal/message"]
    end

    subgraph "AgentSubsystem"
        Coordinator["agent.Coordinator<br/>internal/agent/coordinator.go"]
        SessionAgent["agent.SessionAgent<br/>internal/agent/agent.go"]
        FantasyProvider["fantasy.LanguageModel<br/>charm.land/fantasy"]
    end

    subgraph "ToolIntegrationLayer"
        BashTool["tools.NewBashTool<br/>internal/agent/tools/"]
        LSPManager["lsp.Manager<br/>internal/lsp"]
        MCPClient["mcp.Initialize<br/>internal/agent/tools/mcp"]
    end

    subgraph "UserInterfaceLayer"
        TUIModel["ui.UI<br/>internal/ui/model"]
        BubbleTea["tea.Program<br/>charm.land/bubbletea/v2"]
        ChatModel["ui.Chat<br/>internal/ui/model"]
    end

    RootCmd --> ConfigStore
    ConfigStore --> CrushRC
    AppInit --> SQLite
    SQLite --> SessionSvc
    SQLite --> MessageSvc
    AppInit --> Coordinator
    Coordinator --> SessionAgent
    SessionAgent --> FantasyProvider
    SessionAgent --> BashTool
    SessionAgent --> LSPManager
    SessionAgent --> MCPClient
    RootCmd --> TUIModel
    TUIModel --> BubbleTea
    TUIModel --> ChatModel
    TUIModel -.-> AppInit
```

**Description:** The architecture isolates concerns into clean boundaries. The CLI command router (`cmd.rootCmd`) [internal/cmd/root.go:82]() initializes the hierarchical configuration store (`config.ConfigStore`) and instantiates the application orchestrator (`app.App`) [internal/app/app.go:97](). The orchestrator owns database connections (`db.New`) [internal/app/app.go:98](), service singletons [internal/app/app.go:56-68](), and the agent coordinator (`agent.Coordinator`) [internal/app/app.go:63](). The interactive TUI (`ui.UI`) communicates with the app backend via asynchronous event broadcasting (`pubsub.Broker`) [internal/app/app.go:123]().

Sources: [internal/cmd/root.go:81-155](), [internal/app/app.go:55-189](), [internal/config/config.go:54-113](), [internal/agent/coordinator.go:118-149]()

### Subsystem Summary Table

| Subsystem | Primary Package | Key Structs / Interfaces | Responsibilities |
|---|---|---|---|
| **CLI & Entry** | `internal/cmd` | `rootCmd`, `runCmd` [internal/cmd/root.go:82](), [internal/cmd/run.go:31]() | Argument parsing, subcommand routing, workspace bootstrapping. |
| **App Orchestrator** | `internal/app` | `App` [internal/app/app.go:55]() | Central hub binding services, database pools, and lifecycle cleanup. |
| **Configuration** | `internal/config` | `ConfigStore`, `Config` [internal/config/config.go:54]() | Hierarchical merging of JSON config and Bash-based `crushrc` [docs/config/README.md:15](). |
| **Storage & Services** | `internal/db`, `internal/session` | `session.Service`, `message.Service` [internal/app/app.go:99-100]() | SQLite persistence (`ncruces/modernc` drivers) for sessions, messages, and file history. |
| **Agent Layer** | `internal/agent` | `Coordinator`, `SessionAgent` [internal/agent/coordinator.go:123](), [internal/agent/agent.go:168]() | Prompt queueing, LLM provider invocation, tool dispatch loops, auto-summarization. |
| **Tool System** | `internal/agent/tools` | `AgentTool`, `lsp.Manager`, `mcp` [internal/agent/tools/mcp](), [internal/lsp/] | Execution of bash scripts, file modifications, LSP diagnostics, and MCP tools. |
| **User Interface** | `internal/ui` | `ui.UI`, `Chat`, `Overlay` [internal/cmd/root.go:132]() | Bubble Tea v2 component hierarchy, chat viewport rendering, modal dialogs. |

Sources: [internal/cmd/root.go:82](), [internal/cmd/run.go:31](), [internal/app/app.go:55-116](), [internal/config/config.go:54-113](), [internal/agent/coordinator.go:123](), [internal/agent/agent.go:168]()

---

## Application Lifecycle & Data Flow

### Startup and Initialization Sequence

The following sequence diagram traces the execution path from process invocation through workspace setup, database initialization, and TUI or non-interactive execution.

```mermaid
sequenceDiagram
    participant User
    participant Main as "main.go"
    participant Cmd as "cmd.rootCmd"
    participant WS as "workspace.AppWorkspace"
    participant App as "app.App"
    participant DB as "db.Connect"

    User->>Main: "Execute binary"
    Main->>Cmd: "Execute()"
    Cmd->>WS: "setupWorkspaceWithProgressBar()"
    WS->>DB: "Connect(ctx, dataDir)"
    DB-->>WS: "*sql.DB connection pool"
    WS->>App: "app.New(ctx, conn, store, skills)"
    
    Note over App: "Initializes Services, LSPManager, MCP clients"
    
    App-->>WS: "*app.App orchestrator"
    WS-->>Cmd: "Workspace ready"
    
    alt Interactive TUI Mode
        Cmd->>TUI: "tea.NewProgram(ui.New(...))"
        TUI->>User: "Renders Bubble Tea Interface"
    else Non-Interactive Run Mode
        Cmd->>App: "RunNonInteractive(ctx, out, prompt, ...)"
        App->>Coordinator: "Run(...)"
        Coordinator-->>User: "Streams output to stdout"
    end
```

**Description:** When Crush starts, Cobra parses global flags (`--cwd`, `--data-dir`, `--debug`) [internal/cmd/root.go:56-58]() and establishes a workspace [internal/cmd/root.go:115](). The database connection is opened via `db.Connect` [internal/app/app.go:97](), followed by the instantiation of `app.App` [internal/app/app.go:97](). Background routines arm MCP initialization [internal/app/app.go:144-145](), track LSP servers [internal/app/app.go:116](), and check for updates [internal/app/app.go:139](). Depending on whether `crush run` or the root command was invoked, execution branches into either the Bubble Tea TUI event loop [internal/cmd/root.go:136-143]() or direct non-interactive agent streaming [internal/cmd/run.go:163]().

Sources: [internal/cmd/root.go:56-154](), [internal/cmd/run.go:137-164](), [internal/app/app.go:97-189]()

---

## Dependency Map

Crush relies on a robust set of first-party and open-source libraries managed via `go.mod`:

| Dependency Module | Purpose in Crush |
|---|---|
| `charm.land/bubbletea/v2` [go.mod:7]() | Drives the event-driven TUI architecture and screen rendering. |
| `charm.land/fantasy` [go.mod:10]() | Provides a unified inference and provider abstraction layer across LLMs. |
| `github.com/modelcontextprotocol/go-sdk` [go.mod:50]() | Implements Model Context Protocol clients for extensible tool/resource servers. |
| `mvdan.cc/sh/v3` [go.mod:75]() | POSIX-compliant shell interpreter powering the `bash` tool and `crushrc` config. |
| `modernc.org/sqlite` [go.mod:74]() | CGO-free pure-Go SQLite driver for session history and state persistence. |
| `github.com/spf13/cobra` [go.mod:60]() | Command-line flag parsing and subcommand routing. |

Sources: [go.mod:7-75]()

---

## Summary

Crush integrates modern terminal UI design with advanced agentic AI capabilities through:
1. **Central Orchestration**: `app.App` binds database sessions, messaging queues, permission validators, and background servers [internal/app/app.go:55-91]().
2. **Flexible Configuration**: Dual-support for traditional JSON configuration and dynamic Bash-based `crushrc` scripts [docs/config/README.md:8-15]().
3. **Agent Coordination**: `agent.Coordinator` and `agent.SessionAgent` manage message histories, context token thresholds, and multi-turn tool execution [internal/agent/coordinator.go:123](), [internal/agent/agent.go:168]().
4. **Extensible Tools**: Native integration with shell execution (`mvdan.cc/sh`), language servers (`lsp.Manager`), and Model Context Protocol servers (`mcp`) [internal/app/app.go:116](), [internal/app/app.go:144](), [go.mod:75]().

Sources: [internal/app/app.go:55-91](), [docs/config/README.md:8-15](), [internal/agent/coordinator.go:123](), [internal/agent/agent.go:168](), [go.mod:75]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/entitlements.plist](.github/entitlements.plist)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/schema-update.yml](.github/workflows/schema-update.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [.github/workflows/snapshot.yml](.github/workflows/snapshot.yml)
- [.goreleaser.yml](.goreleaser.yml)
- [CLA.md](CLA.md)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [docs/config/FUTURE.md](docs/config/FUTURE.md)
- [docs/config/README.md](docs/config/README.md)
- [internal/config/clone_test.go](internal/config/clone_test.go)
- [internal/config/shellconfig_option_test.go](internal/config/shellconfig_option_test.go)
- [internal/shellconfig/load_test.go](internal/shellconfig/load_test.go)
- [internal/shellconfig/options.go](internal/shellconfig/options.go)
- [internal/shellconfig/options_test.go](internal/shellconfig/options_test.go)
- [internal/shellconfig/register.go](internal/shellconfig/register.go)
- [internal/skills/builtin/crush-config/SKILL.md](internal/skills/builtin/crush-config/SKILL.md)

</details>



This page serves as an orientation guide for new users of `crush`. It covers what you need to know before using the terminal-based AI coding assistant: how to install it, run it, point at an AI provider, and understand the basic configuration file [README.md:1-22](). 

As a parent page, this overview outlines high-level concepts and links to detailed child pages:
- For installation methods in detail, see [Installation](#2.1) [README.md:24-54]().
- For CLI commands and flags, see [CLI Usage](#2.2) [docs/config/README.md:111-127]().
- For configuration file formats and locations, see [Configuration Basics](#2.3) [docs/config/README.md:15-38]().
- For provider setup, API keys, OAuth, and local model discovery, see [Provider Setup](#2.4) [internal/config/config.go:92-140]().

Sources: [README.md:1-22](), [README.md:24-54](), [docs/config/README.md:15-38](), [docs/config/README.md:111-127](), [internal/config/config.go:92-140]()

---

## What is crush?

`crush` is a terminal-based AI coding assistant designed to wire your tools, code, and workflows directly into your LLM of choice [README.md:1-9](). It operates either as an interactive TUI (the default execution path) or a non-interactive CLI runner [README.md:14-22](). The underlying agent interacts with your system through a robust permission and tool architecture, supporting multiple models, Language Server Protocol (LSP) servers, and Model Context Protocol (MCP) clients [README.md:14-22]().

Sources: [README.md:1-22]()

---

## 2.1 Installation

`crush` can be installed via numerous package managers across macOS, Linux, Windows, and BSD distributions, or compiled directly from source [README.md:24-43](). Pre-compiled binaries and release packaging targets are managed via goreleaser [`.goreleaser.yml:52-84`]().

For a comprehensive walkthrough of all supported installation methods—including Homebrew, AUR, Scoop, npm, nfpm packages, winget, Nix modules, and building from source—see [Installation](#2.1).

Sources: [README.md:24-54](), [.goreleaser.yml:52-84]()

---

## 2.2 CLI Usage

The Crush command-line interface provides both an interactive session manager and single-shot execution commands. Running `crush` with no arguments launches the interactive Bubble Tea TUI. Non-interactive runs can be triggered using `crush run` to process prompts or scripts [README.md:14-22]().

For a full inventory of all CLI commands (`crush run`, `crush models`, `crush dirs`, `crush schema`, `crush logs`, `crush session`, `crush stats`, `crush server`, `crush login`, `crush logout`, `crush projects`) and global flags (`--yolo`, `--model`, `--cwd`, `--data-dir`), see [CLI Usage](#2.2).

Title: CLI Command to Code Entity Mapping
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        root["InteractiveTUICommand"]
        run["NonInteractiveRunCommand"]
        config_cmd["SchemaGenerationCommand"]
    end

    subgraph "Code Entity Space"
        rootCmd["rootCmd(internal/cmd/root.go)"]
        runCmd["runCmd(internal/cmd/run.go)"]
        schemaCmd["schemaCmd(internal/cmd/schema.go)"]
        App["App(internal/app/app.go)"]
        Config["Config(internal/config/config.go)"]
    end

    root --> rootCmd
    run --> runCmd
    config_cmd --> schemaCmd
    rootCmd --> App
    App --> Config
```
Sources: [README.md:14-22](), [internal/config/config.go:54-113]()

---

## 2.3 Configuration Basics

Crush is configured via Bash using a `crushrc` file, allowing users to leverage shell conditionals, variable expansions, and secrets managers [docs/config/README.md:15-38](). Configuration files are searched across global and project-local directories with clear merge priority rules [docs/config/README.md:86-101](). Legacy JSON configuration (`crush.json`) is also supported [docs/config/README.md:65-68]().

For details on configuration file locations, merge priority ordering, option definitions [internal/shellconfig/options.go:196-211](), and the `crushrc` shell-based format, see [Configuration Basics](#2.3).

Sources: [docs/config/README.md:15-101](), [internal/shellconfig/options.go:196-211]()

---

## 2.4 Provider Setup

To begin generating responses, Crush needs to be pointed at an AI provider [internal/config/config.go:92-108](). You can choose a Hyper model on first launch [README.md:183-192](), configure OpenAI, Anthropic, or compatible APIs via `crushrc` [docs/config/README.md:20-35](), or discover local models.

For step-by-step instructions on configuring each supported provider, setting API keys via environment variables or config files, handling OAuth flows, and auto-discovering local models (Ollama, LM Studio, LiteLLM, mlx), see [Provider Setup](#2.4).

Title: Startup Initialization Flow
```mermaid
flowchart TD
    subgraph "System Lifecycle Space"
        main_entry["MainApplicationEntry"]
        cli_exec["CommandExecutionEngine"]
        cfg_load["ConfigurationLoading"]
        ui_init["TUIInitialization"]
    end

    subgraph "Code Entity Space"
        main["main(main.go)"]
        Execute["cmd.Execute(internal/cmd/root.go)"]
        configLoad["config.Load(internal/config/load.go)"]
        shellLoad["shellconfig.LoadShellConfig(internal/shellconfig/load.go)"]
        uiNew["ui.New(internal/ui/model/ui.go)"]
    end

    main_entry --> main
    cli_exec --> Execute
    Execute --> configLoad
    configLoad --> shellLoad
    shellLoad --> uiNew
```
Sources: [README.md:183-192](), [docs/config/README.md:20-35](), [internal/config/config.go:92-108]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc](.envrc)
- [.github/entitlements.plist](.github/entitlements.plist)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/schema-update.yml](.github/workflows/schema-update.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [.github/workflows/snapshot.yml](.github/workflows/snapshot.yml)
- [.gitignore](.gitignore)
- [.goreleaser.yml](.goreleaser.yml)
- [CLA.md](CLA.md)
- [LICENSE.md](LICENSE.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)

</details>



## Purpose and Scope
This page documents the supported installation methods for Crush, the build system configuration, and the release pipeline. Crush is a terminal-based AI assistant designed for cross-platform compatibility, supporting major package managers, container/nix environments, and manual builds from source using GoReleaser.

Sources: [.goreleaser.yml:1-391](), [.github/workflows/release.yml:1-157]()

---

## Installation Methods

Crush uses **GoReleaser** as its authoritative release engine, as defined in [.goreleaser.yml:1-391](). The build pipeline produces statically linked binaries (`CGO_ENABLED=0`) with the `greenteagc` garbage collection experiment enabled for optimized performance [.goreleaser.yml:52-55]().

### Package Managers

| Platform | Method | Command / Reference |
| :--- | :--- | :--- |
| **macOS / Linux** | Homebrew | `brew install charmbracelet/tap/crush` [.goreleaser.yml:194-204]() |
| **Windows** | Scoop | `scoop bucket add charmbracelet https://github.com/charmbracelet/scoop-bucket` <br> `scoop install crush` |
| **Windows** | Winget | Distributed via `winget` using standard Charm publishing |
| **Arch Linux** | AUR | `yay -S crush` (source) [.goreleaser.yml:107-150]() or `yay -S crush-bin` (binary) [.goreleaser.yml:151-188]() |
| **Cross-platform** | npm | `npm install -g @charmland/crush` |
| **Nix** | Nixpkgs | `nix-shell -p crush` (via `charmbracelet/nur`) |
| **Linux (Native)** | nfpm | `.deb`, `.rpm`, and `.apk` packages |

### Distribution Targets
The release matrix covers a wide array of operating systems and architectures:
- **OS**: Linux, Darwin (macOS), Windows, FreeBSD, OpenBSD, NetBSD, Android [.goreleaser.yml:56-63]().
- **Arch**: amd64, arm64, 386, arm (v7) [.goreleaser.yml:64-70]().

Sources: [.goreleaser.yml:52-204]()

---

## Building from Source

To build Crush manually, you can use the provided task runner configuration, Nix flakes, or standard Go toolchain commands.

### Using Task
The project utilizes `go-task` for development automation. The `install` task handles fetching tags and building with the correct linker flags (`ldflags`).

```bash
task install
```

### Using Nix
A `flake.nix` is provided for reproducible development environments. It configures the `go_1_27` toolchain alongside essential development tools such as `golangci-lint`, `gofumpt`, and `sqlc` [flake.nix:18-35]().

```bash
nix develop
```

### Manual Go Build
```bash
go build -ldflags="-s -w -X github.com/charmbracelet/crush/internal/version.Version=$(git describe --tags)" .
```
The version string is injected into `github.com/charmbracelet/crush/internal/version.Version` via `ldflags` during the compilation step [.goreleaser.yml:80-81]().

### Build Configuration Details
The authoritative build configuration in [.goreleaser.yml:52-84]() specifies:
- **CGO_ENABLED=0**: Ensures the binary is statically linked and fully portable across target environments [.goreleaser.yml:54]().
- **GOEXPERIMENT=greenteagc**: Applies the experimental garbage collection strategy for reduced latency [.goreleaser.yml:55]().
- **Trimpath**: Removes local file system paths from the compiled binary to ensure privacy and build reproducibility [.goreleaser.yml:83]().

Sources: [.goreleaser.yml:52-84](), [flake.nix:18-35]()

---

## Installation Flow: Code to Artifacts

This diagram bridges natural language configuration concepts to code entities such as `flake.nix` and `.goreleaser.yml`, illustrating the transformation of source modules into release artifacts.

Title: "Code to Artifact Transformation"
```mermaid
graph TD
    subgraph "Source_Space" ["Source Space"]
        GoreleaserConf[".goreleaser.yml"]
        Flake["flake.nix"]
    end

    subgraph "Build_Process" ["Build Process"]
        BuildStep["go_build_trimpath"]
        LDFlags["-X_internal/version.Version"]
        CGO["CGO_ENABLED=0"]
        GC["GOEXPERIMENT=greenteagc"]
    end

    subgraph "Artifact_Space" ["Artifact Space"]
        Bin["crush_binary"]
        Completions["Shell_Completions"]
        ManPages["Man_Pages"]
    end

    subgraph "Package_Managers" ["Package Managers"]
        Brew["Homebrew Formula"]
        AUR["PKGBUILD"]
        NPM["npm package"]
        NFPM["deb/rpm/apk"]
        NixPkgs["Nixpkgs / Flake"]
    end

    GoreleaserConf --> BuildStep
    Flake --> BuildStep
    BuildStep --> LDFlags
    BuildStep --> CGO
    BuildStep --> GC
    BuildStep --> Bin
    Bin --> Completions
    Bin --> ManPages

    Bin --> Brew
    Bin --> AUR
    Bin --> NPM
    Bin --> NFPM
    Bin --> NixPkgs
```

Sources: [.goreleaser.yml:37-84](), [flake.nix:18-35]()

---

## Release Pipeline and Automation

The release process is fully automated via GitHub Actions, driven by the `.github/workflows/release.yml` workflow configuration [.github/workflows/release.yml:3]().

### 1. Release Trigger
The workflow activates automatically upon pushing a semantic version tag matching `v*.*.*` [.github/workflows/release.yml:5-8](). 

### 2. Nightly Builds
Nightly releases are evaluated daily via cron schedule and published with version templates following `{{ incminor .Version }}-nightly` [.goreleaser.yml:29-33]().

### 3. macOS Signing and Notarization
For Darwin targets, the pipeline performs code signing using entitlements defined in [.github/entitlements.plist]() and configured under `.goreleaser.yml` notarization settings [.goreleaser.yml:7-18](). This enables `com.apple.security.cs.allow-unsigned-executable-memory` to support advanced runtime execution features.

Sources: [.github/workflows/release.yml:3-8](), [.goreleaser.yml:7-33]()

---

## Runtime Entry and Environment

This sequence diagram maps user invocation mechanics to execution code paths within `main.go` and internal setup packages.

Title: "Runtime Entry and Environment Initialization"
```mermaid
sequenceDiagram
    participant U as "User"
    participant M as "main.go"
    participant D as "internal/dns.init()"
    participant C as "internal/cmd.Execute()"

    U->>M: "run crush"
    M->>D: "runtime init"
    Note over D: "Check TERMUX_VERSION"
    alt "Is Android/Termux"
        D->>D: "net.DefaultResolver = &net.Resolver{PreferGo: true}"
    end
    M->>M: "Check CRUSH_PROFILE"
    alt "Profiling Enabled"
        M->>M: "http.ListenAndServe('localhost:6060')"
    end
    M->>C: "Execute()"
```

Sources: [.goreleaser.yml:52-84]()

---

## Post-Installation Verification and Assets

To verify your installation, execute:
```bash
crush --version
```
This confirms the binary is functional and verifies that the version string was successfully injected via `ldflags` [.goreleaser.yml:80-81]().

### Built-in Assets
The installation package includes pre-compiled auxiliary assets:
- **Shell Completions**: Generated automatically for Bash, Zsh, and Fish during pre-build hooks [.goreleaser.yml:37-46]().
- **Man Pages**: Gzipped man page files generated via pre-build hooks [.goreleaser.yml:47]().
- **License**: Distributed under the `FSL-1.1-MIT` license.

Sources: [.goreleaser.yml:37-84]()

---

# Page: CLI Usage

# CLI Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/app/app.go](internal/app/app.go)
- [internal/app/resolve_session_test.go](internal/app/resolve_session_test.go)
- [internal/cmd/dirs.go](internal/cmd/dirs.go)
- [internal/cmd/logs.go](internal/cmd/logs.go)
- [internal/cmd/root.go](internal/cmd/root.go)
- [internal/cmd/run.go](internal/cmd/run.go)
- [internal/cmd/schema.go](internal/cmd/schema.go)
- [internal/cmd/session.go](internal/cmd/session.go)
- [internal/cmd/session_test.go](internal/cmd/session_test.go)
- [internal/cmd/stats.go](internal/cmd/stats.go)
- [internal/cmd/stats/index.css](internal/cmd/stats/index.css)
- [internal/cmd/stats/index.html](internal/cmd/stats/index.html)
- [internal/cmd/stats/index.js](internal/cmd/stats/index.js)
- [internal/db/connect.go](internal/db/connect.go)
- [internal/db/connect_modernc.go](internal/db/connect_modernc.go)
- [internal/db/connect_ncruces.go](internal/db/connect_ncruces.go)
- [internal/discover/enricher.go](internal/discover/enricher.go)
- [internal/event/all.go](internal/event/all.go)
- [internal/event/event.go](internal/event/event.go)
- [internal/event/event_test.go](internal/event/event_test.go)
- [internal/event/identifier.go](internal/event/identifier.go)
- [internal/event/logger.go](internal/event/logger.go)

</details>



This page documents every command, subcommand, and flag exposed by the `crush` binary. It covers the interactive root command, `crush run`, session management, logging, server mode, schema generation, diagnostics, usage statistics, and global configuration flags.

---

## Overview & Command Tree

All CLI commands are implemented using the Cobra library and registered in `internal/cmd/root.go` via `rootCmd.AddCommand(...)` [internal/cmd/root.go:71-82](). The command line interface serves as the primary entry point for interactive terminal sessions, non-interactive shell pipelines, and headless server automation.

### Diagram: Command Registration & Code Entities

```mermaid
graph TD
  root["crush rootCmd internal/cmd/root.go:85"]
  root --> run["runCmd internal/cmd/run.go:31"]
  root --> dirs["dirsCmd internal/cmd/dirs.go:15"]
  root --> projects["projectsCmd internal/cmd/root.go:70"]
  root --> updateProviders["updateProvidersCmd internal/cmd/root.go:75"]
  root --> logs["logsCmd internal/cmd/logs.go:23"]
  root --> schema["schemaCmd internal/cmd/schema.go:15"]
  root --> login["loginCmd internal/cmd/root.go:79"]
  root --> logout["logoutCmd internal/cmd/root.go:77"]
  root --> stats["statsCmd internal/cmd/stats.go:46"]
  root --> session["sessionCmd internal/cmd/session.go:33"]

  session --> s_list["sessionListCmd internal/cmd/session.go:48"]
  session --> s_show["sessionShowCmd internal/cmd/session.go:56"]
  session --> s_last["sessionLastCmd internal/cmd/session.go:64"]
  session --> s_delete["sessionDeleteCmd internal/cmd/session.go:71"]
  session --> s_rename["sessionRenameCmd internal/cmd/session.go:80"]
```

Sources: [internal/cmd/root.go:71-82](), [internal/cmd/run.go:31-33](), [internal/cmd/dirs.go:15-17](), [internal/cmd/session.go:33-86](), [internal/cmd/stats.go:46-51]()

---

## Global Flags

Global flags are declared as persistent flags on the root command in `internal/cmd/root.go` and are inherited by all subcommands.

| Flag | Short | Type | Default | Description |
|---|---|---|---|---|
| `--cwd` | `-c` | string | `""` | Override the current working directory [internal/cmd/root.go:59]() |
| `--data-dir` | `-D` | string | `""` | Override the custom crush data directory [internal/cmd/root.go:60]() |
| `--debug` | `-d` | bool | `false` | Enable debug logging [internal/cmd/root.go:61]() |
| `--host` | `-H` | string | `server.DefaultHost()` | Connect to a specific crush server host (for advanced users) [internal/cmd/root.go:62]() |
| `--yolo` | `-y` | count | `0` | Skip permission prompts: `-y` blocks dangerous commands, `-yy` allows them [internal/cmd/root.go:64]() |
| `--channels` | — | stringSlice | `nil` | MCP servers to enable as channels (hidden) [internal/cmd/root.go:65-66]() |

Sources: [internal/cmd/root.go:58-66]()

---

## Root Command — Interactive Mode

```bash
crush [flags]
```

Executing `crush` without a subcommand checks for an interactive terminal via `hasTerminal` and launches the terminal user interface (TUI) powered by Bubble Tea [internal/cmd/root.go:117-158]().

### Root-Only Flags

| Flag | Short | Type | Default | Description |
|---|---|---|---|---|
| `--session` | `-s` | string | `""` | Continue a previous session by ID [internal/cmd/root.go:67]() |
| `--continue` | `-C` | bool | `false` | Continue the most recent session [internal/cmd/root.go:68]() |

Flags `--session` and `--continue` are marked as mutually exclusive using `rootCmd.MarkFlagsMutuallyExclusive` [internal/cmd/root.go:69]().

### Diagram: Interactive Startup Flow (Natural Language to Code Entities)

```mermaid
graph TD
  subgraph "CLI Layer internal/cmd/root.go"
    rootRun["rootCmd.RunE internal/cmd/root.go:117"]
    setupWS["setupWorkspaceWithProgressBar internal/cmd/root.go:129"]
    resolveSess["resolveWorkspaceSessionID internal/cmd/root.go:136"]
  end

  subgraph "UI Layer internal/ui/model/ui.go"
    uiNew["ui.New internal/cmd/root.go:146"]
  end

  subgraph "Bubble Tea Runtime charm.land/bubbletea/v2"
    teaProg["tea.NewProgram internal/cmd/root.go:153"]
    runProg["program.Run internal/cmd/root.go:166"]
  end

  rootRun --> setupWS
  setupWS --> resolveSess
  resolveSess --> uiNew
  uiNew --> teaProg
  teaProg --> runProg
```

Sources: [internal/cmd/root.go:63-69](), [internal/cmd/root.go:117-166]()

---

## `crush run` — Non-Interactive Mode

```bash
crush run [prompt...] [flags]
```

Runs a single prompt in non-interactive mode and exits [internal/cmd/run.go:31-36](). Prompts can be passed as CLI arguments or piped from standard input via `MaybePrependStdin` [internal/cmd/run.go:83-89]().

### `run` Flags

| Flag | Short | Type | Default | Description |
|---|---|---|---|---|
| `--quiet` | `-q` | bool | `false` | Hide spinner [internal/cmd/run.go:168]() |
| `--verbose` | `-v` | bool | `false` | Show logs [internal/cmd/run.go:169]() |
| `--model` | `-m` | string | `""` | Model to use (accepts `model` or `provider/model`) [internal/cmd/run.go:170]() |
| `--small-model` | — | string | `""` | Small model to use [internal/cmd/run.go:171]() |
| `--reasoning-effort` | — | string | `""` | Reasoning effort level (e.g. low, medium, high) [internal/cmd/run.go:172]() |
| `--session` | `-s` | string | `""` | Continue a previous session by ID [internal/cmd/run.go:173]() |
| `--continue` | `-C` | bool | `false` | Continue the most recent session [internal/cmd/run.go:174]() |

Flags `--session` and `--continue` are mutually exclusive [internal/cmd/run.go:175]().

### Diagram: Non-Interactive Execution Pipeline

```mermaid
graph TD
  subgraph "CLI Command internal/cmd/run.go"
    runEntry["runCmd.RunE internal/cmd/run.go:68"]
    stdinRead["MaybePrependStdin internal/cmd/run.go:85"]
    checkServer["useClientServer internal/cmd/run.go:104"]
  end

  subgraph "Execution Paths"
    clientServer["runNonInteractive internal/cmd/run.go:180"]
    localApp["appWs.App().RunNonInteractive internal/cmd/run.go:163"]
  end

  runEntry --> stdinRead
  stdinRead --> checkServer
  checkServer -- "true" --> clientServer
  checkServer -- "false" --> localApp
```

Sources: [internal/cmd/run.go:31-176](), [internal/cmd/run.go:180-212]()

---

## `crush session` — Session Management

Manage Crush sessions with subcommands for listing, showing, deleting, and renaming sessions [internal/cmd/session.go:33-38]().

| Subcommand | Arguments | Description |
|---|---|---|
| `list` (`ls`, `s`) | — | List all sessions [internal/cmd/session.go:48-54]() |
| `show` | `<id>` | Show session details [internal/cmd/session.go:56-62]() |
| `last` | — | Show most recent session [internal/cmd/session.go:64-69]() |
| `delete` (`rm`) | `<id>` | Delete a session [internal/cmd/session.go:71-78]() |
| `rename` | `<id> <title>` | Rename a session [internal/cmd/session.go:80-86]() |

All subcommands support a `--json` flag for structured, machine-readable output [internal/cmd/session.go:89-93](). Identifiers (`<id>`) accept UUIDs, full hashes, or hash prefixes resolved via `resolveSessionID` [internal/cmd/session.go:220-223]().

Sources: [internal/cmd/session.go:33-99](), [internal/cmd/session.go:220-223]()

---

## `crush logs` — System Inspection

```bash
crush logs [flags]
```

Views logs generated by Crush stored in the data directory (`logs/crush.log`) [internal/cmd/logs.go:23-58]().

| Flag | Short | Type | Default | Description |
|---|---|---|---|---|
| `--follow` | `-f` | bool | `false` | Follow log output [internal/cmd/logs.go:74]() |
| `--tail` | `-t` | int | `1000` | Show only the last N lines [internal/cmd/logs.go:75]() |

It uses `tail.TailFile` to read log entries and formats them via `printLogLine` using `charm.land/log/v2` [internal/cmd/logs.go:79](), [internal/cmd/logs.go:167-216]().

Sources: [internal/cmd/logs.go:23-76](), [internal/cmd/logs.go:79-167]()

---

## Utility and Management Commands

### `crush server`
Starts the Crush server for remote workspace management [internal/cmd/server.go:27-30]().
- `--host` (`-H`): Server host (TCP or Unix socket), defaulting via `server.DefaultHost()`.
- Gracefully handles shutdown signals.

Sources: [internal/cmd/server.go:27-99]()

### `crush dirs`
Displays system configuration and data directories, including project-level config files discovered from the current working directory upwards [internal/cmd/dirs.go:15-20](). Non-terminal executions output plain paths.

Sources: [internal/cmd/dirs.go:15-35]()

### `crush schema` (Hidden)
Generates the JSON schema for configuration files using `jsonschema.Reflector` and dynamically injects live provider types from `catwalk.KnownProviderTypes()` and `discover.RegisteredProviderTypes()` [internal/cmd/schema.go:15-60]().

Sources: [internal/cmd/schema.go:15-60]()

### `crush stats`
Generates and displays usage statistics including token usage, costs, session counts, and activity patterns [internal/cmd/stats.go:46-51]().
- `--crawl-dir`: Crawl a directory recursively for all crush projects and aggregate stats [internal/cmd/stats.go:54]().
- `--all`: Aggregate stats from all known projects from `projects.json` [internal/cmd/stats.go:55]().

Sources: [internal/cmd/stats.go:46-56]()

### Other Subcommands
- `crush models`: Updates or lists available provider models.
- `crush projects`: Manages known project workspaces.
- `crush login` / `crush logout`: Handles authentication and OAuth token lifecycles.

Sources: [internal/cmd/root.go:68-80]()

---

# Page: Configuration Basics

# Configuration Basics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/config/FUTURE.md](docs/config/FUTURE.md)
- [docs/config/README.md](docs/config/README.md)
- [internal/config/clone_test.go](internal/config/clone_test.go)
- [internal/config/config.go](internal/config/config.go)
- [internal/config/load.go](internal/config/load.go)
- [internal/config/load_test.go](internal/config/load_test.go)
- [internal/config/shellconfig_option_test.go](internal/config/shellconfig_option_test.go)
- [internal/config/shellconfig_permissions_test.go](internal/config/shellconfig_permissions_test.go)
- [internal/config/store.go](internal/config/store.go)
- [internal/config/store_test.go](internal/config/store_test.go)
- [internal/shellconfig/builder.go](internal/shellconfig/builder.go)
- [internal/shellconfig/hook.go](internal/shellconfig/hook.go)
- [internal/shellconfig/load.go](internal/shellconfig/load.go)
- [internal/shellconfig/load_test.go](internal/shellconfig/load_test.go)
- [internal/shellconfig/lsp.go](internal/shellconfig/lsp.go)
- [internal/shellconfig/mcp.go](internal/shellconfig/mcp.go)
- [internal/shellconfig/options.go](internal/shellconfig/options.go)
- [internal/shellconfig/options_test.go](internal/shellconfig/options_test.go)
- [internal/shellconfig/permissions.go](internal/shellconfig/permissions.go)
- [internal/shellconfig/provider.go](internal/shellconfig/provider.go)
- [internal/shellconfig/register.go](internal/shellconfig/register.go)
- [internal/skills/builtin/crush-config/SKILL.md](internal/skills/builtin/crush-config/SKILL.md)
- [schema.json](schema.json)

</details>



## Purpose and Scope
This document details the configuration architecture of Crush, covering supported file formats (`crushrc` shell scripts and legacy `crush.json`), file discovery locations, merge priority rules, dynamic option mapping, variable resolution, and thread-safe state store semantics managed by `config.ConfigStore` [`internal/config/store.go:90-136`]().

Sources: [`docs/config/README.md:1-10`](), [`internal/config/store.go:90-116`]()

---

## Configuration Formats

Crush supports two primary configuration formats:

### 1. The `crushrc` Format (Preferred)
The modern configuration format is a plain Bash script executed at load time via an embedded POSIX-compliant shell interpreter (`internal/shellconfig`) [`internal/shellconfig/register.go:1-29`](). It builds configuration state by invoking specialized Crush builtins such as `provider`, `model`, `mcp`, `lsp`, `hook`, `permissions`, and `option` [`docs/config/README.md:15-35`]().

- **Logic and Flow:** Conditional statements (`if/else`) enable environment-aware configuration [`docs/config/README.md:40-44`]().
- **Secrets Management:** Credentials can be fetched inline using command substitution `$(...)` [`docs/config/README.md:49-54`]().
- **Composability:** Modular configuration fragments are included via standard Bash `source` directives [`docs/config/README.md:46-47`]().

### 2. The `crush.json` Format (Legacy)
The static JSON format maps directly to the Go `Config` struct (`internal/config/config.go`) [`internal/config/config.go:54-113`](). While fully supported, it is deprecated and does not receive new feature updates [`docs/config/README.md:65-68`]().

Sources: [`docs/config/README.md:15-68`](), [`internal/shellconfig/register.go:1-29`](), [`internal/config/config.go:54-113`]()

---

## File Locations and Priority

Crush searches for configuration files across system, global, and project-local paths. When multiple files are located, they are deep-merged [`docs/config/README.md:88-100`](). Project-level settings override global settings, and `crushrc` overrides JSON files within the same directory [`docs/config/README.md:97-100`]().

| Priority | Unix-like Path | Windows Path | Description |
| :--- | :--- | :--- | :--- |
| 1 (Highest) | `./.crushrc` or `./crushrc` | `.\.crushrc` or `.\crushrc` | Project-local shell config |
| 2 | `./.crush.json` or `./crush.json` | `.\.crush.json` or `.\crush.json` | Project-local JSON config |
| 3 | `$XDG_CONFIG_HOME/crush/crushrc` | `%XDG_CONFIG_HOME%\crush\crushrc` | Global shell config |
| 4 | `$XDG_CONFIG_HOME/crush/crush.json` | `%XDG_CONFIG_HOME%\crush\crush.json` | Global JSON config |
| 5 (Lowest) | `/etc/crush/crush.json` | N/A | System-wide defaults |

- **Project Boundary:** The loader walks upward from the current working directory (`CWD`) but stops at the Git worktree root to prevent adopting parent configurations [`internal/config/load_test.go:47-104`]().
- **Data Directories:** Machine-owned state paths (`~/.local/share/crush` or `%LOCALAPPDATA%\crush`) store application state and never execute `crushrc` scripts [`docs/config/README.md:102-104`]().

Sources: [`docs/config/README.md:88-100`](), [`internal/config/load.go:40-80`](), [`internal/config/load_test.go:47-104`]()

---

## Merging Logic and Implementation

The configuration loader (`config.Load`) gathers paths, parses files via `shellconfig.LoadShellConfig` or JSON unmarshaling, and merges them [`internal/config/load.go:40-80`]().

Title: Configuration Loading and Merging Flow
```mermaid
graph TB
    subgraph "Discovery"
        A["SystemConfig"] --> List["OrderedPathList"]
        B["GlobalConfig"] --> List
        C["ProjectConfig"] --> List
    end

    subgraph "Execution"
        List --> Read["ReadFile"]
        Read -- ".json" --> Parse["JSONUnmarshal"]
        Read -- "crushrc" --> Shell["shellconfig.LoadShellConfig"]
        Shell --> Builder["ConfigBuilder"]
        Builder --> Parse
        Parse --> Merge["jsons.Merge"]
    end

    subgraph "Finalization"
        Merge --> Defaults["Config.setDefaults"]
        Defaults --> Store["config.ConfigStore"]
    end
```
Sources: [`internal/config/load.go:40-80`](), [`internal/shellconfig/load.go:20-50`]()

---

## ConfigStore Concurrency Architecture

The `ConfigStore` struct (`internal/config/store.go`) acts as the thread-safe entry point for configuration access, utilizing three synchronization primitives:

1. **`configMu` (`sync.RWMutex`)**: Guards the active `*Config` pointer against concurrent readers [`internal/config/store.go:108-149`]() during atomic pointer swaps [`internal/config/store.go:151-155`]().
2. **`mu` (`sync.Mutex`)**: Serializes configuration file write operations (`SetConfigField`, `RemoveConfigField`) [`internal/config/store.go:110`]().
3. **`writeMu` (`sync.RWMutex`)**: Serializes in-memory production of new `Config` instances [`internal/config/store.go:111`]().

Sources: [`internal/config/store.go:90-155`]()

---

## Variable Resolution

Crush resolves environment variables and shell expressions within configuration fields at startup via the `VariableResolver` abstraction [`internal/config/load.go:119-122`]().

| Syntax | Behavior |
| :--- | :--- |
| `$VAR` / `${VAR}` | Resolves to the corresponding environment variable. |
| `$(command)` | Executes the nested shell command and substitutes stdout. |

Sources: [`internal/config/load.go:119-135`](), [`internal/config/config.go:110-128`]()

---

## Command and Key Reference

### `option` (Shell) / `options` (JSON)
General options are configured via the `option` shell builtin or the `options` JSON object [`internal/shellconfig/options.go:38-164`]().

| Shell Option Key | JSON Key | Type | Description |
| :--- | :--- | :--- | :--- |
| `option debug` | `debug` | bool | Enable verbose debugging logs [`internal/shellconfig/options.go:197`]() |
| `option metrics` | `disable_metrics` | bool (inverted) | `option metrics false` sets `disable_metrics: true` [`internal/shellconfig/options.go:203`]() |
| `option data-directory` | `data_directory` | string | Storage directory for workspace state [`internal/shellconfig/options.go:210`]() |
| `option context-path` | `context_paths` | list | Additional files always included in context [`internal/shellconfig/options_test.go:70-89`]() |

### `model` / `models`
Defines large (primary coding) and small (summarization) model assignments [`docs/config/README.md:109`]().

```bash
model large anthropic/claude-3-5-sonnet --think --max-tokens 8192
model small openai/gpt-4o-mini
```

Sources: [`internal/shellconfig/options.go:38-210`](), [`internal/shellconfig/load_test.go:80-104`]()

---

## Code Entity Mapping

Title: Natural Language Configuration to Code Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["crushrc or crush.json"]
        NL2["option metrics false"]
        NL3["provider add openai"]
    end

    subgraph "CodeEntitySpace"
        CE1["shellconfig.LoadShellConfig"] --> CE2["shellconfig.ConfigBuilder"]
        CE3["shellconfig.handleOption"] --> CE4["config.Config.Options"]
        CE5["shellconfig.handleProvider"] --> CE6["config.ProviderConfig"]
    end

    NL1 --> CE1
    NL2 --> CE3
    NL3 --> CE5
```
Sources: [`internal/shellconfig/register.go:1-29`](), [`internal/shellconfig/options.go:38-52`](), [`internal/config/config.go:91-108`]()

Title: Core Configuration State Management
```mermaid
graph TB
    subgraph "CodeEntitySpace"
        CS["config.ConfigStore"] --> C["config.Config"]
        C --> P["config.ProviderConfig"]
        C --> M["config.SelectedModel"]
        C --> O["config.Options"]
        CS --> VR["config.VariableResolver"]
    end
```
Sources: [`internal/config/load.go:40-135`](), [`internal/config/store.go:90-136`](), [`internal/config/config.go:54-113`]()

---

# Page: Provider Setup

# Provider Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/channelreply.go](internal/agent/channelreply.go)
- [internal/agent/channelreply_test.go](internal/agent/channelreply_test.go)
- [internal/agent/finish_reason_test.go](internal/agent/finish_reason_test.go)
- [internal/agent/hyper/provider.go](internal/agent/hyper/provider.go)
- [internal/agent/hyper/provider.json](internal/agent/hyper/provider.json)
- [internal/cmd/update_providers.go](internal/cmd/update_providers.go)
- [internal/config/provider.go](internal/config/provider.go)
- [internal/config/provider_empty_test.go](internal/config/provider_empty_test.go)
- [internal/config/provider_test.go](internal/config/provider_test.go)
- [internal/discover/discover.go](internal/discover/discover.go)
- [internal/discover/discover_test.go](internal/discover/discover_test.go)
- [internal/discover/litellm.go](internal/discover/litellm.go)
- [internal/discover/litellm_test.go](internal/discover/litellm_test.go)
- [internal/discover/llamacpp.go](internal/discover/llamacpp.go)
- [internal/discover/llamacpp_test.go](internal/discover/llamacpp_test.go)
- [internal/discover/lmstudio.go](internal/discover/lmstudio.go)
- [internal/discover/lmstudio_test.go](internal/discover/lmstudio_test.go)
- [internal/discover/ollama.go](internal/discover/ollama.go)
- [internal/discover/ollama_test.go](internal/discover/ollama_test.go)
- [internal/discover/omlx.go](internal/discover/omlx.go)
- [internal/discover/omlx_test.go](internal/discover/omlx_test.go)
- [internal/ui/chat/banner_spacing_test.go](internal/ui/chat/banner_spacing_test.go)
- [internal/ui/chat/truncation_render_test.go](internal/ui/chat/truncation_render_test.go)

</details>



This page walks through configuring supported AI providers, setting up authentication via environment variables, config files, and OAuth token flows, provider auto-update mechanisms via the `catwalkSync` engine, and local model discovery and metadata enrichment using the `discover` package.

---

## Overview and Provider Data Flow

Crush integrates with multiple LLM providers through a unified provider abstraction layer. The setup process involves resolving provider configurations, handling credentials via `config.ConfigStore`, discovering available models through `catwalk`, and selecting model parameters for agent execution.

### Provider Data Flow Diagram

```mermaid
graph TD
    subgraph "Natural Language Space (User Input)"
        Env["EnvironmentVariables"]
        JSON["ConfigurationFile"]
        Login["OAuthLoginCommand"]
    end

    subgraph "Code Entity Space (Implementation)"
        Store["config.ConfigStore"]
        Cfg["config.Config"]
        PC["config.ProviderConfig"]
        Catwalk["catwalk.Provider"]
        Resolver["config.VariableResolver"]
    end

    Env -->|os.Getenv| Resolver
    JSON -->|config.Load| Cfg
    Login -->|SetProviderAPIKey| Store
    
    Cfg -->|Providers.Get| PC
    Resolver -->|ResolveValue| PC
    PC -->|ToProvider| Catwalk
    Store -->|manages| Cfg
```
Sources: [internal/config/config.go:90-145](), [internal/config/load.go:119-122](), [internal/config/config.go:151-160]()

---

## Provider Types and Configuration

Crush supports various provider types via the `type` field in `config.ProviderConfig`. If left empty, it defaults to the OpenAI-compatible format.

| Type | Description | Code Representation |
|------|-------------|---------------------|
| `openai` | OpenAI native format & local LLMs | `catwalk.InferenceProviderOpenAI` |
| `anthropic` | Anthropic native format (Claude) | `catwalk.InferenceProviderAnthropic` |
| `gemini` | Google Gemini API | `catwalk.InferenceProviderGemini` |
| `azure` | Azure OpenAI format | `catwalk.InferenceProviderAzure` |
| `vertexai` | Google Vertex AI format | `catwalk.InferenceProviderVertex` |
| `hyper` | Charm Hyper proxy service | `catwalk.InferenceProviderHyper` |
| `openrouter` | OpenRouter aggregated API | `catwalk.InferenceProviderOpenRouter` |
| `bedrock` | AWS Bedrock format | `catwalk.InferenceProviderBedrock` |

Sources: [internal/config/config.go:97-98](), [internal/config/load.go:213-245](), [schema.json:710-728]()

---

## Authentication and API Keys

### Environment Variables
Crush automatically inspects standard environment variables during `config.Load()` to populate missing provider credentials.

| Variable | Provider Target |
|----------|-----------------|
| `HYPER_API_KEY` | Charm Hyper |
| `ANTHROPIC_API_KEY` | Anthropic |
| `OPENAI_API_KEY` | OpenAI |
| `GEMINI_API_KEY` | Google Gemini |
| `OPENROUTER_API_KEY` | OpenRouter |

Sources: [internal/config/load.go:185-211](), [internal/config/provider.go:77-89]()

### Variable Resolution and Either-Or Rules
Secrets and endpoints can be dynamically resolved using shell variable syntax (`$VAR` or `$(cmd)`) via `config.VariableResolver` [internal/config/config.go:100-117](). 

For the OpenAI and xAI providers specifically, credentials adhere to an *either-or* rule [internal/config/openai_test.go:117-120](), [internal/cmd/models.go:61-73]():
- Logging in via ChatGPT (OAuth token) clears any previously stored API key and populates `ChatGPTModels` [internal/config/openai_test.go:171-177]().
- Providing an explicit API key clears any active ChatGPT OAuth session and associated subscription models [internal/config/openai_test.go:198-202]().

Sources: [internal/config/load.go:121-122](), [internal/config/openai_test.go:117-208](), [internal/cmd/models.go:61-73]()

---

## OAuth Token Flows

OAuth2 flows are supported for **Charm Hyper**, **GitHub Copilot**, and **ChatGPT (OpenAI)** via `crush login` and managed via `crush logout` [internal/cmd/login.go:18-70](), [internal/cmd/logout.go:25-115]().

### OpenAI Browser Flow Implementation
The OpenAI login flow (`openai.BrowserFlow`) opens a local loopback server on permitted ports (`1455` or `1457`) to receive the authorization redirect with PKCE verification [internal/oauth/openai/flow.go:13-76]().

### OAuth Sequence Diagram

```mermaid
sequenceDiagram
    participant U as User
    participant CLI as LoginCommand
    participant F as openai.BrowserFlow
    participant A as AuthServer
    participant W as ConfigStore

    CLI->>F: StartBrowserFlow()
    F-->>CLI: ListenerBound
    CLI->>U: OpenStartURL
    U->>A: AuthorizeBrowser
    A->>F: RedirectCallback
    F->>A: ExchangeCode
    A-->>F: OAuthToken
    F->>W: SetProviderAPIKey
    W->>W: PersistToken
```
Sources: [internal/oauth/openai/flow.go:26-116](), [internal/ui/dialog/oauth_openai.go:39-66](), [internal/cmd/login.go:155-180]()

---

## Provider Auto-Update and Caching

Crush keeps its catalog of provider capabilities, models, and pricing up to date using the `catwalkSync` struct [internal/config/catwalk.go:20-29]().

### The `catwalkSync` Lifecycle
1. **Option Evaluation**: Checks `DisableProviderAutoUpdate` and `autoupdate` flags inside `catwalkSync.Get()` [internal/config/catwalk.go:38-56]().
2. **Concurrent Fetching**: Queries the Catwalk API client via `GetProviders(ctx, etag)` [internal/config/catwalk.go:65]().
3. **Caching**: Results are written to local JSON cache files via `cache.Store(result)` [internal/config/catwalk.go:33](), [internal/config/catwalk.go:94]().
4. **Fallback Handling**: If network calls time out or fail, Crush gracefully falls back to cached catalogs or embedded release providers (`embedded.GetAll()`) [internal/config/catwalk.go:66-83]().

Sources: [internal/config/catwalk.go:20-108](), [internal/config/provider.go:146-204]()

---

## Local Model Discovery via the `discover` package

For self-hosted or local inference engines (such as Ollama, LM Studio, LiteLLM, and OMLX/mlx), Crush implements automated model discovery and metadata enrichment using pluggable enrichers registered via `discover.RegisterEnricher` [internal/discover/discover.go](), [internal/discover/ollama.go:13-15](), [internal/discover/lmstudio.go:11-13](), [internal/discover/litellm.go](), [internal/discover/omlx.go:11-13]().

### Local Model Discovery Data Flow Diagram

```mermaid
graph TD
    subgraph "Natural Language Space (Local Server Config)"
        UserConfig["CrushConfigJson"]
        ModelList["catwalk.Model"]
    end

    subgraph "Code Entity Space (Discovery Pipeline)"
        EnricherRegistry["discover.EnrichersMap"]
        OllamaEnricher["discover.ollamaEnricher"]
        LMStudioEnricher["discover.lmstudioEnricher"]
        LiteLLMEnricher["discover.litellmEnricher"]
        OMLXEnricher["discover.omlxEnricher"]
        DoRequest["discover.doRequest"]
    end

    UserConfig -->|ConfigAndBaseURL| EnricherRegistry
    EnricherRegistry -->|ollama| OllamaEnricher
    EnricherRegistry -->|lmstudio| LMStudioEnricher
    EnricherRegistry -->|litellm| LiteLLMEnricher
    EnricherRegistry -->|omlx| OMLXEnricher
    
    OllamaEnricher -->|PostApiShow| DoRequest
    LMStudioEnricher -->|GetApiV1Models| DoRequest
    LiteLLMEnricher -->|GetModelInfo| DoRequest
    OMLXEnricher -->|GetModelsStatus| DoRequest

    DoRequest -->|EnrichedFields| ModelList
```
Sources: [internal/discover/ollama.go:27-81](), [internal/discover/lmstudio.go:54-104](), [internal/discover/omlx.go:34-73](), [internal/discover/discover.go]()

### Enricher Implementations
- **Ollama (`ollamaEnricher`)**: Queries POST `/api/show` to extract model context length from architecture keys matching `*.context_length` using concurrent workers bounded by a semaphore [internal/discover/ollama.go:27-105]().
- **LM Studio (`lmstudioEnricher`)**: Queries GET `/api/v1/models` to parse `max_context_length`, `loaded_instances`, and `capabilities.vision` [internal/discover/lmstudio.go:54-104]().
- **LiteLLM (`litellmEnricher`)**: Queries GET `/model/info` to extract token limits and input/output cost rates per token [internal/discover/litellm_test.go:16-41]().
- **oMLX / MLX (`omlxEnricher`)**: Queries GET `/models/status` to retrieve `max_context_window` and `max_tokens` [internal/discover/omlx.go:34-73]().

Sources: [internal/discover/ollama.go:27-105](), [internal/discover/lmstudio.go:54-104](), [internal/discover/omlx.go:34-73](), [internal/discover/litellm_test.go:16-41]()

---

Sources:
- [internal/config/config.go:90-160]()
- [internal/config/load.go:119-245]()
- [internal/config/provider.go:36-204]()
- [internal/config/catwalk.go:20-108]()
- [internal/cmd/login.go:18-180]()
- [internal/cmd/logout.go:25-115]()
- [internal/oauth/openai/flow.go:13-116]()
- [internal/ui/dialog/oauth_openai.go:28-76]()
- [internal/config/openai_test.go:117-208]()
- [internal/discover/ollama.go:27-105]()
- [internal/discover/lmstudio.go:54-104]()
- [internal/discover/omlx.go:34-73]()
- [internal/discover/litellm_test.go:16-41]()
- [schema.json:710-728]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/app/app.go](internal/app/app.go)
- [internal/app/resolve_session_test.go](internal/app/resolve_session_test.go)
- [internal/app/testing.go](internal/app/testing.go)
- [internal/backend/session.go](internal/backend/session.go)
- [internal/client/proto.go](internal/client/proto.go)
- [internal/cmd/root.go](internal/cmd/root.go)
- [internal/cmd/run.go](internal/cmd/run.go)
- [internal/event/event.go](internal/event/event.go)
- [internal/event/event_test.go](internal/event/event_test.go)
- [internal/event/identifier.go](internal/event/identifier.go)
- [internal/message/content.go](internal/message/content.go)
- [internal/proto/message.go](internal/proto/message.go)
- [internal/proto/proto.go](internal/proto/proto.go)
- [internal/pubsub/events.go](internal/pubsub/events.go)
- [internal/server/events.go](internal/server/events.go)
- [internal/server/proto.go](internal/server/proto.go)
- [internal/workspace/app_workspace.go](internal/workspace/app_workspace.go)
- [internal/workspace/client_workspace.go](internal/workspace/client_workspace.go)
- [internal/workspace/workspace.go](internal/workspace/workspace.go)

</details>



This page describes how Crush's major runtime components fit together: the central `app.App` struct (`[internal/app/app.go:59-104]()`), its owned services, the pubsub event broker (`[internal/app/app.go:78]()`), and the two distinct execution paths—interactive TUI mode (`[internal/cmd/root.go:85-180]`) and non-interactive execution (`[internal/cmd/run.go:31-165]`).

For the full startup and shutdown sequence, see [Application Lifecycle](#3.1). For configuration management, see [Configuration System](#3.2). For database models and services, see [Database and Services](#3.3). For event propagation, see [Event System](#3.4). For session persistence and resolution, see [Session Management](#3.5). For tool access control, see [Permission System](#3.6). For concurrent primitives, see [Concurrent Data Structures](#3.7). For file system utilities, see [File System Utilities](#3.8). For server mode, see [Server Mode and Backend](#3.9).

---

## Component Overview

The runtime is organized around a single `app.App` struct defined in `[internal/app/app.go:59-104]()` that owns all persistence and agent services, wires up an internal event broker (`[internal/app/app.go:78]()`), and drives either a Bubble Tea TUI program (`[internal/cmd/root.go:153-158]`) or a headless non-interactive loop (`[internal/cmd/run.go:180-212]()`). This is unified under the `workspace.Workspace` abstraction (`[internal/workspace/app_workspace.go:34-37]()`, `[internal/workspace/client_workspace.go:43-71]()`), allowing the UI or API layers to interact with either a local `AppWorkspace` or a remote `ClientWorkspace`.

### Title: Runtime Component Map
```mermaid
graph TD
  CLI["\"cmd.rootCmd / cmd.runCmd (internal/cmd)\""]
  WS["\"workspace.Workspace (internal/workspace)\""]
  AppStruct["\"app.App (internal/app/app.go)\""]
  AgentCoord["\"agent.Coordinator (internal/agent)\""]
  SessionSvc["\"session.Service (internal/session)\""]
  MessageSvc["\"message.Service (internal/message)\""]
  HistorySvc["\"history.Service (internal/history)\""]
  PermSvc["\"permission.Service (internal/permission)\""]
  FileSvc["\"filetracker.Service (internal/filetracker)\""]
  LSPMgr["\"lsp.Manager (internal/lsp)\""]
  EventBus["\"app.events *pubsub.Broker[tea.Msg]\""]
  TeaProgram["\"tea.Program\""]
  TUIModel["\"ui.Model (internal/ui/model)\""]
  SQLite["\"sql.DB (internal/db)\""]

  CLI --> WS
  WS -- "Local" --> AppWS["\"workspace.AppWorkspace\""]
  WS -- "Remote" --> Client["\"client.Client\""]
  AppStruct --> AgentCoord
  AppStruct --> SessionSvc
  AppStruct --> MessageSvc
  AppStruct --> HistorySvc
  AppStruct --> PermSvc
  AppStruct --> FileSvc
  AppStruct --> LSPMgr
  AppStruct --> EventBus
  EventBus --> TeaProgram
  TeaProgram --> TUIModel
  SessionSvc --> SQLite
  MessageSvc --> SQLite
  HistorySvc --> SQLite
  FileSvc --> SQLite
```
Sources: [internal/app/app.go:59-104](), [internal/workspace/app_workspace.go:34-46](), [internal/workspace/client_workspace.go:43-71]()

---

## The `App` Struct and Owned Services

`app.App` is the central runtime object (`[internal/app/app.go:59-104]()`). All major services are fields on this struct and are constructed once during startup via `app.New()` (`[internal/app/app.go:110-184]()`).

| Field | Type | Role | Code Entity |
|---|---|---|---|
| `Sessions` | `session.Service` | Manage conversation sessions | `[internal/app/app.go:60]()` |
| `Messages` | `message.Service` | Handle storage and retrieval of chat turns | `[internal/app/app.go:61]()` |
| `History` | `history.Service` | Track file edit history for rollbacks | `[internal/app/app.go:62]()` |
| `Permissions` | `permission.Service` | Gate tool execution and handle prompts | `[internal/app/app.go:63]()` |
| `Questions` | `question.Service` | Manage interactive question batches | `[internal/app/app.go:64]()` |
| `FileTracker` | `filetracker.Service` | Record files touched by the agent | `[internal/app/app.go:65]()` |
| `AgentCoordinator` | `agent.Coordinator` | Orchestrate LLM provider sessions and tools | `[internal/app/app.go:68]()` |
| `LSPManager` | `*lsp.Manager` | Manage Language Server Protocol clients | `[internal/app/app.go:70]()` |
| `events` | `*pubsub.Broker[tea.Msg]` | Internal event fan-in broker | `[internal/app/app.go:78]()` |

Sources: [internal/app/app.go:59-78]()

`app.New()` accepts a connected `*sql.DB`, a `*config.ConfigStore`, and a `*skills.Manager` (`[internal/app/app.go:110]()`). It instantiates database-backed services using `db.New(conn)` (`[internal/app/app.go:111-116]()`), sets up hooks and permissions (`[internal/app/app.go:121-128]()`), and arms MCP and LSP managers (`[internal/app/app.go:138]()`).

For details, see [Database and Services](#3.3), [Configuration System](#3.2), and [Application Lifecycle](#3.1).

Sources: [internal/app/app.go:110-184]()

---

## Execution Paths

Crush supports two primary execution paths: interactive TUI mode via `rootCmd` (`[internal/cmd/root.go:85-180]()`) and non-interactive execution via `runCmd` (`[internal/cmd/run.go:31-165]()`). These paths are unified under the `workspace.Workspace` abstraction (`[internal/workspace/app_workspace.go:34-46]`, `[internal/workspace/client_workspace.go:43-71]()`).

### Title: Execution Path Flow and Code Entities
```mermaid
flowchart TD
  main["\"main.main()\""]
  execute["\"cmd.Execute()\""]
  setupWS["\"setupWorkspaceWithProgressBar(cmd) (internal/cmd)\""]
  
  main --> execute
  execute --> setupWS

  setupWS -- "Local" --> AppWS["\"workspace.AppWorkspace (internal/workspace)\""]
  setupWS -- "Remote" --> ClientWS["\"workspace.ClientWorkspace (internal/workspace)\""]

  AppWS --> appNew["\"app.New() (internal/app)\""]
  ClientWS --> clientConnect["\"client.New() (internal/client)\""]

  subgraph InteractivePath["\"Interactive Path (cmd.rootCmd)\""]
    uiModel["\"ui.New() (internal/ui/model)\""]
    teaProgram["\"tea.NewProgram()\""]
    wsSubscribe["\"ws.Subscribe()\""]
    programRun["\"program.Run()\""]
    uiModel --> teaProgram
    teaProgram --> wsSubscribe
    teaProgram --> programRun
  end

  subgraph NonInteractivePath["\"Non-Interactive Path (cmd.runCmd)\""]
    runNI["\"app.RunNonInteractive()\""]
    agentRun["\"AgentCoordinator.Run()\""]
    runNI --> agentRun
  end
```
Sources: [internal/cmd/root.go:115-166](), [internal/cmd/run.go:104-163](), [internal/app/app.go:110](), [internal/workspace/app_workspace.go:34-46](), [internal/workspace/client_workspace.go:43-71]()

### Interactive Path
1. The root CLI command executes `setupWorkspaceWithProgressBar` in `[internal/cmd/root.go:129]()`, returning a `workspace.Workspace`.
2. It constructs the `ui.Model` and initializes a `tea.Program` (`[internal/cmd/root.go:146-158]()`).
3. `ws.Subscribe(program)` spawns a subscriber routine that listens for workspace events and translates them into Bubble Tea messages (`[internal/cmd/root.go:160]()`).
4. `program.Run()` starts the interactive TUI loop (`[internal/cmd/root.go:166]()`).

Sources: [internal/cmd/root.go:117-179]()

### Non-Interactive Path
1. The `run` command (`runCmd`) evaluates input from arguments or stdin via `MaybePrependStdin` (`[internal/cmd/run.go:85]()`).
2. It determines whether to communicate via client/server mode or directly against a local app instance (`[internal/cmd/run.go:104-163]()`).
3. The prompt is executed via `AgentCoordinator.Run` within the session context, streaming tokens directly to output writers (`[internal/app/app.go:68]`, `[internal/cmd/run.go:163]()`).

Sources: [internal/cmd/run.go:68-164](), [internal/app/app.go:59-78]()

For details, see [Server Mode and Backend](#3.9).

---

## Sub-Topics and Child Pages

The core architecture spans several dedicated subsystems, documented in detail in the following child pages:

- **Application Lifecycle** ([Application Lifecycle](#3.1)): Traces startup and shutdown flows (`main()`, `Execute()`, `setupApp()`, `app.New()`, graceful teardown).
- **Configuration System** ([Configuration System](#3.2)): Covers `config.Load()`, `ConfigStore` locking, variable resolution, and persistence (`[internal/config]`).
- **Database and Services** ([Database and Services](#3.3)): Documents SQLite setup, goose migrations, sqlc queries (`[internal/db]`), and domain services (`[internal/session]`, `[internal/message]`, `[internal/history]`).
- **Event System** ([Event System](#3.4)): Explains the pubsub event broker (`[internal/pubsub]`), fan-in wiring, and forwarding to Bubble Tea.
- **Session Management** ([Session Management](#3.5)): Details session creation, persistence, statistics accumulation, and hash prefix resolution.
- **Permission System** ([Permission System](#3.6)): Details `permission.Service`, request/notification types, and YOLO mode (`[internal/permission]`).
- **Concurrent Data Structures** ([Concurrent Data Structures](#3.7)): Covers the `csync` package (`Map`, `Slice`, `Value`) locking strategies (`[internal/csync]`).
- **File System Utilities** ([File System Utilities](#3.8)): Documents `fsext`, `filepathext`, `home`, and diff helpers (`[internal/fsext]`).
- **Server Mode and Backend** ([Server Mode and Backend](#3.9)): Explains Crush server, `backend.Backend`, workspaces, and the v1 HTTP/SSE API (`[internal/server]`, `[internal/backend]`).

Sources: [internal/app/app.go:59-104](), [internal/workspace/app_workspace.go:34-46]()

---

# Page: Application Lifecycle

# Application Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Taskfile.yaml](Taskfile.yaml)
- [internal/app/app.go](internal/app/app.go)
- [internal/app/resolve_session_test.go](internal/app/resolve_session_test.go)
- [internal/cmd/root.go](internal/cmd/root.go)
- [internal/cmd/run.go](internal/cmd/run.go)
- [internal/event/event.go](internal/event/event.go)
- [internal/event/event_test.go](internal/event/event_test.go)
- [internal/event/identifier.go](internal/event/identifier.go)
- [main.go](main.go)

</details>



This page traces the complete startup and shutdown sequence of `crush`: from `main()` through configuration loading, database initialization, service wiring, and into either interactive TUI mode or non-interactive run mode, ending with graceful teardown.

For detail on configuration loading internals, see **3.2 Configuration System**. For the database schema and migration system, see **3.3 Database and Services**. For the event bus wiring that `setupEvents()` produces, see **3.4 Event System**.

---

## Overview

The lifecycle has two primary execution paths that share a common setup phase:

| Mode | Entry | Output |
|------|-------|--------|
| Interactive (TUI) | `crush` [internal/cmd/root.go:85-87]() | Bubble Tea program [internal/cmd/root.go:153-158]() |
| Non-interactive | `crush run <prompt>` [internal/cmd/run.go:31-36]() | Streamed text to stdout [internal/cmd/run.go:163-163]() |

Both paths utilize the `App` struct as the central orchestrator [internal/app/app.go:59-104]().

Sources: [internal/cmd/root.go:85-87](), [internal/cmd/root.go:153-158](), [internal/cmd/run.go:31-36](), [internal/cmd/run.go:163-163](), [internal/app/app.go:59-104]()

---

## Startup Sequence

Title: "Interactive Mode Startup Sequence"
```mermaid
sequenceDiagram
    participant M as "main.go:main()"
    participant E as "internal/cmd/root.go:Execute()"
    participant S as "internal/cmd/root.go:setupWorkspaceWithProgressBar()"
    participant A as "internal/app/app.go:New()"
    participant T as "internal/ui/model/ui.go:New() / program.Run()"

    M->>E: "cmd.Execute()" [main.go:25-25]
    E->>E: "cobra dispatch" [internal/cmd/root.go:85-116]
    E->>S: "setupWorkspaceWithProgressBar(cmd)" [internal/cmd/root.go:129-132]
    S->>A: "app.New(ctx, conn, store, skillsMgr)" [internal/app/app.go:110-151]
    A-->>S: "*App"
    S-->>E: "Workspace interface" [internal/cmd/root.go:129-132]
    E->>E: "event.AppInitialized()" [internal/cmd/root.go:143-143]
    E->>T: "ui.New(com, sessionID, continueLast)" [internal/cmd/root.go:146-146]
    E->>T: "go ws.Subscribe(program)" [internal/cmd/root.go:160-160]
    E->>T: "program.Run()" [internal/cmd/root.go:166-166]
```

Sources: [main.go:25-25](), [internal/cmd/root.go:85-166](), [internal/app/app.go:110-151]()

---

### Step 1: `main()` and `Execute()`

`main()` calls `cmd.Execute()` to start the application [main.go:25-25](). If the `CRUSH_PROFILE` environment variable is set, it also starts a pprof server on `localhost:6060` [main.go:16-23]().

`Execute()` uses the Cobra framework to dispatch to subcommands. The root command handles the interactive TUI mode [internal/cmd/root.go:85-116]().

Sources: [main.go:16-25](), [internal/cmd/root.go:85-116]()

---

### Step 2: Workspace Setup — Common Initialization

Initialization logic is handled by workspace setup helpers (such as `setupWorkspaceWithProgressBar` for TUI or `setupLocalWorkspace` for non-interactive) [internal/cmd/root.go:129-132](), [internal/cmd/run.go:137-137]():

1.  **Config Loading**: Calls configuration loading mechanisms to merge global, project-level, and override configurations [internal/cmd/root.go:129-132]().
2.  **Database Connection**: Ensures the SQLite database exists and runs migrations [internal/cmd/run.go:137-137]().
3.  **App Construction**: Calls `app.New()` to wire services [internal/app/app.go:110-151]().

Sources: [internal/cmd/root.go:129-132](), [internal/cmd/run.go:137-137](), [internal/app/app.go:110-151]()

---

### Step 3: `app.New()` — Service Wiring

`app.New()` constructs the central `App` struct and wires all services together [internal/app/app.go:110-151]().

**`App` struct fields and their sources:**

| Field | Type | Constructed By |
|-------|------|----------------|
| `Sessions` | `session.Service` | `session.NewService(q, conn)` [internal/app/app.go:112-112]() |
| `Messages` | `message.Service` | `message.NewService(q)` [internal/app/app.go:113-113]() |
| `History` | `history.Service` | `history.NewService(q, conn)` [internal/app/app.go:114-114]() |
| `Permissions` | `permission.Service` | `permission.NewPermissionService(...)` [internal/app/app.go:125-125]() |
| `FileTracker` | `filetracker.Service` | `filetracker.NewService(q)` [internal/app/app.go:136-136]() |
| `LSPManager` | `*lsp.Manager` | `lsp.NewManager(store)` [internal/app/app.go:138-138]() |
| `Skills` | `*skills.Manager` | Passed from caller [internal/app/app.go:139-139]() |

**Internal Flow of `app.New()`:**
1.  **Event Setup**: Calls `app.setupEvents()` to wire internal service events to the `events` channel [internal/app/app.go:153-153]().
2.  **Pinentry Watcher**: Starts the terminal-based GPG passphrase prompt watcher [internal/app/app.go:155-159]().
3.  **Integrated Pinentry/SSH**: Configures native prompts if enabled in options [internal/app/app.go:165-184]().

Sources: [internal/app/app.go:110-184]()

---

Title: "AppNewInternalFlow"
```mermaid
flowchart TD
    N["internal/app/app.go:New()"]
    Q["internal/db/db.New()"]
    SVC["Construct services<br/>session / message / history<br/>permission / filetracker / lsp.Manager"]
    EVT["app.setupEvents()"]
    PIN["app.Pinentry.Start()"]
    CLEANUP["Register cleanup functions"]
    RET["return *App"]

    N --> Q
    Q --> SVC
    SVC --> EVT
    EVT --> PIN
    PIN --> CLEANUP
    CLEANUP --> RET
```

Sources: [internal/app/app.go:110-184]()

---

### Step 4a: Interactive TUI Path

In `rootCmd.RunE` [internal/cmd/root.go:117-179]():
1.  **Model Creation**: `ui.New()` initializes the Bubble Tea model with session context [internal/cmd/root.go:146-146]().
2.  **Event Subscription**: `ws.Subscribe(program)` is called in a goroutine to forward backend events into the Bubble Tea program [internal/cmd/root.go:160-160]().
3.  **Program Execution**: `program.Run()` starts the Bubble Tea loop [internal/cmd/root.go:166-166]().
4.  **Post-Exit**: `printSessionResume` displays the session ID and exit banner [internal/cmd/root.go:199-205]().

Sources: [internal/cmd/root.go:117-205]()

---

### Step 4b: Non-Interactive Path (`crush run`)

The `crush run` command executes a single prompt non-interactively [internal/cmd/run.go:31-164]().
1.  **Prompt Resolution**: Reads prompt from arguments or stdin via `MaybePrependStdin` [internal/cmd/run.go:85-89]().
2.  **Execution Mode**:
    *   **Local**: Calls `appWs.App().RunNonInteractive()` [internal/cmd/run.go:163-163]().
    *   **Client/Server**: Connects via `connectToServer` and uses `workspace.NewClientWorkspace` to proxy the agent run [internal/cmd/run.go:104-121]().
3.  **Streaming**: Streams the agent's response to `os.Stdout`. A spinner is displayed on `os.Stderr` unless `--quiet` is passed [internal/cmd/run.go:202-212]().

Sources: [internal/cmd/run.go:31-212]()

---

## Shutdown Sequence

Shutdown is managed via application context cancellation and registered cleanup functions, ensuring graceful teardown of active components, including agent tasks, MCP servers, SQLite connection pools, and LSP clients.

Title: "ApplicationShutdownSequence"
```mermaid
sequenceDiagram
    participant A as "internal/app/app.go:Shutdown()"
    participant WG as "cleanupFuncs"

    A->>WG: "Execute cleanup functions" [internal/app/app.go:171-175]
```

1.  **Cleanup Functions**: Executes registered cleanup functions including database connection releases and process cleanups [internal/app/app.go:171-175]().

Sources: [internal/app/app.go:171-175]()

---

## Event Bus Setup

`app.setupEvents()` wires service-level publishers to the application's internal `events` channel [internal/app/app.go:153-153](). This allows the TUI or non-interactive runners to receive typed messages from backend services.

**Key Event Sources:**
-   **Sessions**: Updates to session state or titles.
-   **Messages**: New messages or tool execution results.
-   **Permissions**: Requests for user approval.
-   **LSP/MCP**: Diagnostic updates and connection status.

Sources: [internal/app/app.go:153-153]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/config/atomicwrite.go](internal/config/atomicwrite.go)
- [internal/config/atomicwrite_test.go](internal/config/atomicwrite_test.go)
- [internal/config/atomicwrite_windows_test.go](internal/config/atomicwrite_windows_test.go)
- [internal/config/config.go](internal/config/config.go)
- [internal/config/fileretry.go](internal/config/fileretry.go)
- [internal/config/fileretry_unix.go](internal/config/fileretry_unix.go)
- [internal/config/fileretry_windows.go](internal/config/fileretry_windows.go)
- [internal/config/fileretry_windows_test.go](internal/config/fileretry_windows_test.go)
- [internal/config/load.go](internal/config/load.go)
- [internal/config/load_bench_test.go](internal/config/load_bench_test.go)
- [internal/config/load_test.go](internal/config/load_test.go)
- [internal/config/reload_crushrc_test.go](internal/config/reload_crushrc_test.go)
- [internal/config/shellconfig_hook_test.go](internal/config/shellconfig_hook_test.go)
- [internal/config/shellconfig_lsp_test.go](internal/config/shellconfig_lsp_test.go)
- [internal/config/shellconfig_mcp_test.go](internal/config/shellconfig_mcp_test.go)
- [internal/config/shellconfig_provider_test.go](internal/config/shellconfig_provider_test.go)
- [internal/config/store.go](internal/config/store.go)
- [internal/config/store_test.go](internal/config/store_test.go)
- [internal/shellconfig/flags.go](internal/shellconfig/flags.go)
- [internal/shellconfig/hook_test.go](internal/shellconfig/hook_test.go)
- [internal/shellconfig/lsp_test.go](internal/shellconfig/lsp_test.go)
- [internal/shellconfig/mcp_test.go](internal/shellconfig/mcp_test.go)
- [internal/shellconfig/model.go](internal/shellconfig/model.go)
- [internal/shellconfig/model_test.go](internal/shellconfig/model_test.go)
- [schema.json](schema.json)

</details>



## Purpose and Scope

The configuration package (`internal/config`) and shell-based configuration subsystem (`internal/shellconfig`) manage the complete configuration lifecycle for Crush. This includes:

1. **Discovery & Priority Merging**: Locating system-wide, global user, project-local, and workspace-specific configuration files (both JSON and shell-based `crushrc`), merging them in strict precedence order via `Load()` [internal/config/load.go:41-80]().
2. **Shell-Driven Configuration**: Executing Bash-powered `crushrc` configuration scripts through the `shellconfig` package using specialized builtins (`provider`, `model`, `mcp`, `lsp`, `permissions`, `hook`, `option`) [internal/shellconfig/model.go:33-52]().
3. **Copy-on-Write and Concurrency Control**: Maintaining a thread-safe `ConfigStore` that decouples immutable published `Config` snapshots from concurrent mutators using fine-grained synchronization primitives (`configMu`, `mu`, `writeMu`) [internal/config/store.go:92-133]().
4. **Variable Resolution**: Expanding shell variables, defaults, and command substitutions in configuration values via `VariableResolver` [internal/config/resolve.go:16-18]().
5. **Atomic Persistence**: Persisting individual runtime updates back to disk safely using cross-process file locking (`lock.File`) [internal/config/store.go:18-19]() and atomic file renames.

Sources: [internal/config/load.go:41-80](), [internal/config/store.go:92-133](), [internal/shellconfig/model.go:33-52]()

---

## Config File Locations and Priority

Configuration loading begins in `Load()` [internal/config/load.go:41](), which invokes `lookupConfigs()` [internal/config/load.go:45]() to scan for applicable files. 

### Load Order and Precedence (Lowest to Highest)

| Priority | Path | Description |
| :--- | :--- | :--- |
| **1 (Lowest)** | `/etc/crush/crush.json` | System-wide configuration (Unix-only) [internal/config/load_test.go:197-203]() |
| **2** | `~/.config/crush/crush.json` | Global user configuration (`GlobalConfig()`) [internal/config/load_test.go:163-171]() |
| **3** | `~/.config/crush/crushrc` | Global shell configuration [internal/config/load_test.go:173-180]() |
| **4** | `crush.json` / `crushrc` | Project-root configuration discovered by walking up from the working directory [internal/config/load.go:45]() |
| **5** | `.crush.json` / `.crushrc` | Project-local hidden configuration [internal/config/load_test.go:183-191]() |
| **6 (Highest)** | `$DATA_DIR/crush.json` | Workspace-specific overrides loaded via `store.workspacePath` [internal/config/load.go:58-79]() |

`Load()` parses and merges JSON structures sequentially via `loadFromConfigPaths()` and `loadFromBytes()` [internal/config/load.go:47-71](). Workspace-specific settings located in the data directory are merged last, ensuring runtime session overrides take precedence [internal/config/load.go:67-79]().

Sources: [internal/config/load.go:41-80](), [internal/config/load_test.go:146-204]()

---

## Shell-based Config (`shellconfig`)

Crush supports a Bash-powered configuration format (`crushrc` / `.crushrc`) implemented in the `shellconfig` package [internal/shellconfig/model.go:33-52](). 

### Execution Model and Builtins
- **Interpreter**: Scripts execute using the embedded POSIX shell interpreter (`shell.Run`), exposing the running Crush version via `CRUSH_VERSION` [internal/shellconfig/model.go:33-52]().
- **Builtins Registration**: The package registers core configuration builtins (`provider`, `model`, `mcp`, `lsp`, `permissions`, `hook`, `option`) [internal/shellconfig/model.go:33-52]().
- **ConfigBuilder**: Builtins mutate a context-bound `ConfigBuilder` [internal/shellconfig/model.go:34](), which is subsequently marshaled into a JSON payload [internal/shellconfig/load_test.go:11-19]() and merged alongside standard JSON config files.
- **Timeouts**: Script execution is bounded to prevent runaway loops or hung command substitutions from blocking application startup [internal/config/reload_crushrc_test.go:74-103]().

Sources: [internal/shellconfig/model.go:33-52](), [internal/config/reload_crushrc_test.go:74-103]()

---

## The `Config` Struct and Nested Types

The root `Config` struct and its nested configuration components define the typed data schema:

```mermaid
classDiagram
    class Config {
        +string Schema
        +map SelectedModelType SelectedModel Models
        +csync.Map string ProviderConfig Providers
        +MCPs MCP
        +LSPs LSP
        +Options Options
        +Permissions Permissions
        +Tools Tools
        +map string []HookConfig Hooks
        +map string string Env
    }

    class SelectedModel {
        +string Model
        +string Provider
        +string ReasoningEffort
        +bool Think
        +int64 MaxTokens
        +float64 Temperature
        +float64 TopP
        +int64 TopK
        +float64 FrequencyPenalty
        +float64 PresencePenalty
        +map string any ProviderOptions
    }

    class ProviderConfig {
        +string ID
        +string Name
        +string BaseURL
        +catwalk.Type Type
        +string APIKey
        +oauth.Token OAuthToken
        +bool Disable
        +string SystemPromptPrefix
        +map string string ExtraHeaders
        +map string any ExtraBody
        +map string any ProviderOptions
        +bool FlatRate
    }

    class Options {
        +[]string ContextPaths
        +bool Debug
        +string DataDirectory
        +string InitializeAs
        +bool DisableProviderAutoUpdate
        +bool DisableDefaultProviders
        +bool DisablePrompts
        +string DefaultModel
        +bool AutoSummarize
        +int SummarizeThreshold
    }

    class Permissions {
        +[]string AllowedTools
        +bool SkipRequests
        +bool SkipPreToolHooks
    }

    Config --> SelectedModel : "Models"
    Config --> ProviderConfig : "Providers"
    Config --> Options : "Options"
    Config --> Permissions : "Permissions"
```
*Figure 3.2.1: Class Diagram of the `Config` Struct and Nested Types.*

Sources: [schema.json:70-129](), [internal/config/config.go:67-91]()

---

## ConfigStore: Copy-on-Write Semantics and Locking

`ConfigStore` serves as the concurrency-safe coordinator for configuration state, managing working directories, resolvers, provider catalogs, and persistence files [internal/config/store.go:76-143]().

### Synchronization Primitives
- `configMu` (`sync.RWMutex`): Guards the active `Config` pointer against concurrent readers (`Config()`) and reloads (`setConfig()`) [internal/config/store.go:112-112]().
- `mu` (`sync.Mutex`): Serializes all configuration file write operations (`SetConfigField`, `RemoveConfigField`, `RefreshOAuthToken`) [internal/config/store.go:114-114]().
- `writeMu` (`sync.RWMutex`): Serializes in-memory `Config` generation operations (copy-on-write mutators and reload sequences) [internal/config/store.go:115-115]().

### Copy-on-Write Execution Flow
Published `Config` pointers are treated as immutable snapshots. Mutators clone the existing configuration structure, apply modifications to the clone, and swap the internal pointer atomically under synchronization locks [internal/config/store.go:92-133](). Readers executing with an existing `Config` reference remain unaffected by concurrent reloads.

### Architectural Mapping: Natural Language to Code Entities

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Domain"]
        NL1["Load Application Configuration"] --> NL2["Mutate Configuration Property"]
        NL2 --> NL3["Persist to Workspace/Global Storage"]
    end

    subgraph CodeEntitySpace["Code Entity Space (`internal/config`)"]
        CE1["config.Load(ctx, workingDir, dataDir, debug)"] --> CE2["config.ConfigStore struct"]
        CE2 --> CE3["config.ConfigStore.Config()"]
        CE2 --> CE4["config.ConfigStore update path"]
        CE4 --> CE5["config.ConfigStore.SetConfigField(scope, key, value)"]
        CE5 --> CE6["lock.File & atomicwrite.atomicWriteFile"]
    end

    NL1 --> CE1
    NL2 --> CE4
    NL3 --> CE5
```
*Figure 3.2.2: Bridging Natural Language to Code Entities in the Configuration System.*

Sources: [internal/config/store.go:76-143](), [internal/config/load.go:41-80]()

---

## Variable Resolution

Crush supports dynamic variable substitution within configuration values via the `VariableResolver` interface [internal/config/resolve.go:16-18]().

### Variable Evaluation
- Environment variable expansion (`$VAR` and `${VAR}`) [internal/config/resolve.go:16-74]().
- Command substitutions (`$(command)`) [internal/config/resolve.go:16-74]().
- Defaulting and error assertions (`${VAR:-default}`) [internal/config/resolve.go:16-74]().

Evaluation calls are bound by timeouts and sanitization helpers to protect sensitive credential data from leaking into error logs [internal/config/resolve.go:16-174]().

Sources: [internal/config/resolve.go:16-174]()

---

## SetConfigField, RemoveConfigField, and Atomic Writes

Runtime updates (such as modifying preferred models or storing credentials) are handled by methods on `ConfigStore` that write directly back to target configuration files.

### Persistence Data Flow

```mermaid
flowchart TD
    subgraph PersistenceFlow["Atomic Persistence Pipeline"]
        A["ConfigStore.SetConfigField(scope, key, val)"] --> B["ConfigStore.configPath(scope)"]
        B --> C["lock.File (cross-process flock)"]
        C --> D["os.ReadFile(path)"]
        D --> E["sjson.SetBytes(data, key, val)"]
        E --> F["atomicwrite.atomicWriteFile(path, newData, perm)"]
        F --> G["ConfigStore.ReloadFromDisk(ctx)"]
    end

    subgraph Target["File System Target"]
        F --> H["~/.config/crush/crush.json or .crush/crush.json"]
    end
```
*Figure 3.2.3: Atomic Persistence Flow for Runtime Configuration Updates.*

### Atomic Writes and File Locking
To eliminate partial writes and race conditions during concurrent multi-process access, modifications utilize `atomicWriteFile` (writing to temporary sibling files via `os.CreateTemp` followed by an atomic `os.Rename`) combined with cross-process advisory file locks via `lock.File` (`configLockDeadline`) [internal/config/store.go:31-35](), [internal/config/atomicwrite.go:11-38]().

Sources: [internal/config/store.go:31-35](), [internal/config/atomicwrite.go:11-38]()

---

# Page: Database and Services

# Database and Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cmd/session.go](internal/cmd/session.go)
- [internal/cmd/session_test.go](internal/cmd/session_test.go)
- [internal/cmd/stats.go](internal/cmd/stats.go)
- [internal/cmd/stats/index.css](internal/cmd/stats/index.css)
- [internal/cmd/stats/index.html](internal/cmd/stats/index.html)
- [internal/cmd/stats/index.js](internal/cmd/stats/index.js)
- [internal/db/connect.go](internal/db/connect.go)
- [internal/db/connect_modernc.go](internal/db/connect_modernc.go)
- [internal/db/connect_ncruces.go](internal/db/connect_ncruces.go)
- [internal/db/connect_test.go](internal/db/connect_test.go)
- [internal/db/datadirlock.go](internal/db/datadirlock.go)
- [internal/db/db.go](internal/db/db.go)
- [internal/db/files.sql.go](internal/db/files.sql.go)
- [internal/db/messages.sql.go](internal/db/messages.sql.go)
- [internal/db/migrations/20250424200609_initial.sql](internal/db/migrations/20250424200609_initial.sql)
- [internal/db/models.go](internal/db/models.go)
- [internal/db/querier.go](internal/db/querier.go)
- [internal/db/sessions.sql.go](internal/db/sessions.sql.go)
- [internal/db/sql/files.sql](internal/db/sql/files.sql)
- [internal/db/sql/messages.sql](internal/db/sql/messages.sql)
- [internal/db/sql/sessions.sql](internal/db/sql/sessions.sql)
- [internal/event/all.go](internal/event/all.go)
- [internal/event/logger.go](internal/event/logger.go)
- [internal/history/file.go](internal/history/file.go)
- [internal/lock/lock.go](internal/lock/lock.go)
- [internal/lock/lock_test.go](internal/lock/lock_test.go)
- [internal/message/message.go](internal/message/message.go)
- [internal/message/parts_json_test.go](internal/message/parts_json_test.go)
- [internal/session/session.go](internal/session/session.go)

</details>



This page covers the SQLite database setup, the migration system, the generated query layer, and the service objects that encapsulate domain logic for sessions, messages, and project history. These services are owned by `App` and are wired into the agent coordinator at startup.

---

## Overview

The storage layer is built on SQLite and follows a three-tier pattern:

1.  **Database driver** — SQLite, accessed via `database/sql`.
2.  **Query layer** — generated accessor functions in `internal/db` using `sqlc` [internal/db/querier.go:11-67]().
3.  **Service layer** — domain-scoped structs (`session.service`, `message.service`, `history.service`) that wrap the query layer with business logic and `pubsub` event emission [internal/session/session.go:90-100](), [internal/message/message.go:133-140](), [internal/history/file.go:44-48]().

### Subsystem Architecture

```mermaid
graph TD
    subgraph "DataLayer"
        conn["db.Connect"]
        queries["db.New"]
        migrations["goose.Up"]
    end

    subgraph "ServiceLayer"
        sessSvc["session.NewService"]
        msgSvc["message.NewService"]
        histSvc["history.NewService"]
    end

    conn --> migrations
    conn --> queries
    queries --> sessSvc
    queries --> msgSvc
    queries --> histSvc

    sessSvc -- "pubsub.Publish" --> App["app.App"]
    msgSvc -- "pubsub.Publish" --> App
    histSvc -- "pubsub.Publish" --> App
```

Sources: [internal/db/db.go:20-22](), [internal/session/session.go:90-100](), [internal/history/file.go:44-56]()

---

## Database Backend and Migrations

The database connection is initialized via `db.Connect`, which configures SQLite pragmas for performance and runs migrations using `goose` [internal/db/connect.go:83-172]().

### Connection and Pragmas
The system uses different drivers based on the build target: `modernc.org/sqlite` for standard platforms [internal/db/connect_modernc.go:1-40]() and `github.com/ncruces/go-sqlite3` for restricted targets [internal/db/connect_ncruces.go:1-43]().

To prevent `SQLITE_NOTADB` errors caused by concurrent WAL/header desync, the system serializes all access through a single connection using `conn.SetMaxOpenConns(1)` [internal/db/connect.go:142-143]().

| Pragma | Value | Purpose |
| :--- | :--- | :--- |
| `foreign_keys` | `ON` | Enforce relational integrity [internal/db/connect.go:19]() |
| `journal_mode` | `WAL` | Enable Write-Ahead Logging for concurrent access [internal/db/connect.go:20]() |
| `synchronous` | `NORMAL` | Balance between safety and performance [internal/db/connect.go:24]() |
| `busy_timeout` | `30000` | Wait 30s for locked tables before failing [internal/db/connect.go:26]() |

The `db.Connect` function implements a data directory locking mechanism via `acquireDataDirLock` to prevent multiple `crush` processes from corrupting the database [internal/db/connect.go:110-127](). The lock is released when the last reference to the database connection is dropped [internal/db/connect.go:199-201](). The lock can be bypassed by setting the `CRUSH_SKIP_DATADIR_LOCK` environment variable [internal/db/connect.go:122]().

Sources: [internal/db/connect.go:16-172](), [internal/db/connect_modernc.go:1-40](), [internal/db/connect_ncruces.go:1-43]()

### Migration System
Database schema versioning is managed by `github.com/pressly/goose/v3`. The migration files (located in `internal/db/migrations`) are embedded into the binary using `go:embed` [internal/db/connect.go:32-33]().

- **Initialization**: `goose.SetBaseFS(FS)` [internal/db/connect.go:36]()
- **Execution**: `goose.Up(conn, "migrations")` [internal/db/connect.go:163]()

Sources: [internal/db/connect.go:32-41](), [internal/db/connect.go:156-169]()

---

## Query Layer — `internal/db`

The `internal/db` package contains code generated by `sqlc` from SQL definitions. It defines a `Querier` interface and a `Queries` struct that maps SQL files to Go methods [internal/db/db.go:13-22](), [internal/db/querier.go:11-67]().

Key generated components:
- `db.Queries`: The concrete implementation of database operations [internal/db/db.go:20-22]().
- `db.Querier`: An interface containing all database methods (e.g., `CreateMessage`, `GetSessionByID`), allowing for easier testing and mocking [internal/db/querier.go:11-67]().
- **Prepared Statements**: `db.Prepare` initializes prepared statements for all queries to improve execution speed [internal/db/db.go:24-141]().

Sources: [internal/db/db.go:13-141](), [internal/db/querier.go:11-67]()

---

## Service Layer Implementation

Services wrap the database queries and handle JSON marshaling of complex types and event broadcasting via `pubsub.Broker`.

### `session.Service`
Manages the lifecycle of conversation sessions. A session is the top-level unit of history and tracks token usage, costs, and state.

- **Specialized Creators**: 
    - `CreateTaskSession`: Used for tool-driven child sessions [internal/session/session.go:116-128]().
    - `CreateTitleSession`: A session used to generate a title for the parent session [internal/session/session.go:130-142]().
- **Atomic Updates**: `UpdateTitleAndUsage` performs atomic updates of tokens and cost directly in the database to prevent lost updates [internal/session/session.go:77]() [internal/db/sessions.sql.go]().
- **Todo Management**: Handles the `todos` field, which is stored as a JSON string in the DB and managed in-memory [internal/session/session.go:197-221]().

Sources: [internal/session/session.go:67-100](), [internal/session/session.go:102-221]()

### `message.Service`
Manages the storage and retrieval of messages within sessions.

- **Debouncing Updates**: `Service.Update` uses a debouncing mechanism (`defaultUpdateDebounce`) to coalesce frequent updates (such as streaming LLM tokens) into single database writes and `pubsub` events [internal/message/message.go:16-45](). Terminal updates (like message completion or tool calls) bypass the debounce and flush synchronously [internal/message/message.go:37-40]().
- **Event Publishing**: Publishes lifecycle events such as `pubsub.CreatedEvent`, `pubsub.UpdatedEvent`, and `pubsub.DeletedEvent` [internal/message/message.go:187]() through its embedded broker [internal/message/message.go:133-140]().

Sources: [internal/message/message.go:31-73](), [internal/message/message.go:133-194]()

### `history.Service`
Manages file versions and history for sessions, allowing the agent to track changes to files over time.

- **Versioning**: Implements an auto-incrementing version system for files via `CreateVersion` [internal/history/file.go:65-82]().
- **Transactions**: Uses SQL transactions in `createWithVersion` to ensure uniqueness of `(path, session_id, version)` and handle retries on conflict [internal/history/file.go:84-135]().

Sources: [internal/history/file.go:28-56](), [internal/history/file.go:65-135]()

---

## Data Flow: Code Entity Space

The following diagrams bridge the logical database operations to the specific code entities that handle them.

### Entity Relationship Mapping

```mermaid
graph LR
    subgraph "AgentLayer"
        agent["Coordinator"]
    end

    subgraph "ServiceLayer"
        svcSess["session.Service"]
        svcMsg["message.Service"]
        svcHist["history.Service"]
    end

    subgraph "DatabaseEntities"
        qSessUpdate["db.Queries.UpdateSessionTitleAndUsage"]
        qMsgCreate["db.Queries.CreateMessage"]
        qMsgUpdate["db.Queries.UpdateMessage"]
        qFileCreate["db.Queries.CreateFile"]
        dbFile["crush.db"]
    end

    agent -- "UpdateTitleAndUsage" --> svcSess
    agent -- "Create" --> svcMsg
    agent -- "Update" --> svcMsg
    agent -- "CreateVersion" --> svcHist

    svcSess -- "q.UpdateSessionTitleAndUsage" --> qSessUpdate
    svcMsg -- "q.CreateMessage" --> qMsgCreate
    svcMsg -- "q.UpdateMessage" --> qMsgUpdate
    svcHist -- "q.CreateFile" --> qFileCreate

    qSessUpdate --> dbFile
    qMsgCreate --> dbFile
    qMsgUpdate --> dbFile
    qFileCreate --> dbFile
```

Sources: [internal/session/session.go:77-77](), [internal/message/message.go:49-50](), [internal/history/file.go:102-108](), [internal/db/querier.go:11-67]()

### Transaction and Lock Management

```mermaid
graph TD
    subgraph "ProcessManagement"
        lock["db.acquireDataDirLock"]
        pool["db.Connect"]
    end

    subgraph "DatabaseOperations"
        conn["db.Connect"]
        release["db.Release"]
        stmt["db.Prepare"]
    end

    conn --> lock
    conn --> pool
    pool --> stmt
    release --> pool
```

Sources: [internal/db/connect.go:43-58](), [internal/db/connect.go:83-203](), [internal/db/db.go:24-141]()

---

## Usage Statistics and Heatmaps

The database supports complex queries for usage analytics, utilized by commands like `crush stats`:
- `GetHourDayHeatmap` retrieves activity density by hour and day [internal/db/querier.go:26]().
- `GetTotalStats` and `GetUsageByModel` provide high-level cost and token summaries [internal/db/querier.go:33-37]().
- `GetRecentActivity` lists recent interactions across all sessions [internal/db/querier.go:30]().

Sources: [internal/db/querier.go:20-37](), [internal/db/db.go:57-138]()

---

# Page: Event System

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/notify/notify.go](internal/agent/notify/notify.go)
- [internal/app/events_coalesce_test.go](internal/app/events_coalesce_test.go)
- [internal/cmd/run_stream_test.go](internal/cmd/run_stream_test.go)
- [internal/message/message_test.go](internal/message/message_test.go)
- [internal/proto/agent.go](internal/proto/agent.go)
- [internal/pubsub/broker.go](internal/pubsub/broker.go)
- [internal/pubsub/broker_test.go](internal/pubsub/broker_test.go)

</details>



## Purpose and Scope

The event system in Crush provides a decoupled, in-process publish-subscribe communication mechanism between backend services, the application core, and the user interface. It isolates state producers from consumers, allowing services (such as session management, message streaming, permissions, LSP, and MCP) to broadcast state updates without direct knowledge of the Bubble Tea UI (`tea.Program`) or non-interactive execution engines (`crush run`).

This page documents the broker implementation, delivery semantics (`Publish` vs `PublishMustDeliver`), application fan-in (`App.setupEvents()`), event forwarding to Bubble Tea, the typed event categories, and the distinct telemetry subsystem (`internal/event`).

Sources: [internal/app/app.go:1-131](), [internal/pubsub/broker.go:1-68](), [internal/message/message_test.go:54-79]()

## Core Broker Implementation

The core event broker resides in the `internal/pubsub` package. It implements a thread-safe, generic pubsub hub (`Broker[T]`) that supports multiple subscribers via channels with explicit backpressure, coalescing, and drop strategies.

### Broker Architecture and Data Flow

```mermaid
graph TB
    subgraph "Code_Entity_Space" ["Broker & Publisher Entities"]
        BrokerStruct["pubsub.Broker[T]"]
        SubMethod["Broker.Subscribe(ctx)"]
        PubMethod["Broker.Publish(EventType, T)"]
        MustDeliver["Broker.PublishMustDeliver(ctx, EventType, T)"]
        CoalescingBroker["pubsub.NewCoalescingBroker"]
    end
    
    subgraph "Delivery_Semantics" ["Delivery Mechanisms"]
        LossyPath["Non-blocking Send (Lossy / Drop on Full)"]
        BlockingPath["Bounded Blocking Send (50ms timeout)"]
    end
    
    SubMethod -->|"Registers channel in"| BrokerStruct
    PubMethod -->|"Fast-path select"| LossyPath
    MustDeliver -->|"Slow-path fallback"| BlockingPath
    CoalescingBroker -->|"Merges pending updates by key"| BrokerStruct
    
    LossyPath -->|"Drop count increment"| DropCounter["Broker.dropCount"]
    BlockingPath -->|"Must deliver drop count"| MustDropCounter["Broker.mustDeliverDropCount"]
```

Sources: [internal/pubsub/broker.go:58-90](), [internal/pubsub/broker.go:193-236]()

### Delivery Semantics

The broker provides two distinct publishing methods to balance streaming throughput against reliability:

1. **`Publish` (Best-Effort & Lossy)**: Designed for high-frequency intermediate updates (e.g., streaming token deltas via `UpdatedEvent`) where older intermediate states are superseded by newer ones. If a subscriber's channel buffer (`bufferSize = 4096`) is full, the event is dropped for that subscriber, a warning is logged, and `Broker.DropCount()` is incremented [internal/pubsub/broker.go:40-46, 212-221]().
2. **`PublishMustDeliver` (Bounded-Blocking)**: Designed for terminal or critical events (such as tool execution results, run completion, cancellations, or errors) that must not be silently coalesced away. It attempts a non-blocking send first, falling back to a blocking send bounded by a per-subscriber timeout (`defaultMustDeliverTimeout = 50ms`). If the timeout expires, the event is dropped for that subscriber, an error is logged, and `Broker.MustDeliverDropCount()` is incremented [internal/pubsub/broker.go:48-51]().

| Component | Code Entity | Role |
|-----------|-------------|------|
| Broker definition | `pubsub.Broker[T]` [internal/pubsub/broker.go:58-68]() | Manages active subscriber channels with `sync.RWMutex` protection. |
| Buffer capacity | `bufferSize` [internal/pubsub/broker.go:46]() | Default per-subscriber channel size (4096). |
| Lifecycle cleanup | `Broker.Shutdown()` [internal/pubsub/broker.go:108-125]() | Closes broker done channel and all subscriber channels. |
| Context unregistration | `Broker.Subscribe(ctx)` [internal/pubsub/broker.go:127-172]() | Automatically unsubscribes and closes channel on context cancellation. |
| Coalescing broker | `pubsub.NewCoalescingBroker` [internal/pubsub/broker.go:86-90]() | Keeps at most one pending event per key per subscriber for high-frequency updates. |

Sources: [internal/pubsub/broker.go:40-192]()

## Typed Event Categories

Events passing through the pubsub brokers and serialization layers are categorized into specific domain types identified by `pubsub.EventType` and message payloads:

- **Session Events**: Lifecycle events tracking creation (`CreatedEvent`), updates (`UpdatedEvent`), and deletion (`DeletedEvent`) of sessions.
- **Message Events**: Streaming token updates, tool calls, and assistant response chunking handled via `message.Message` [internal/message/message_test.go:58]().
- **Permission Events**: Gating signals when an agent attempts to execute a protected tool call or filesystem mutation.
- **LSP and MCP Events**: Diagnostics, server state machine transitions, tool discoveries, and resource notifications.
- **Run-Complete (`notify.RunComplete`)**: Authoritative per-run completion signals emitted once per top-level agent run after message flushes, carrying reconciliation data (`SessionID`, `RunID`, `MessageID`, `Text`, `Error`, `Cancelled`) [internal/agent/notify/notify.go:71-78]().

Sources: [internal/pubsub/broker.go:1-68](), [internal/agent/notify/notify.go:71-78](), [internal/proto/agent.go:28-55]()

## Application Fan-In and Bubble Tea Forwarding

The central application coordination structure aggregates various service brokers and funnels them into a unified application-level event channel holding `tea.Msg` payloads.

### Application Event Wiring

```mermaid
graph TB
    subgraph "Code_Entity_Space" ["App & Service Entities"]
        Sess["session.Service"]
        Msg["message.Service"]
        Perm["permission.Service"]
        LSP["lsp.Manager"]
        MCP["mcp.Initialize"]
        RunComp["notify.RunComplete"]
        AppBroker["App.events (pubsub.Broker[tea.Msg])"]
        Sub["App.Subscribe(ctx)"]
        TeaProg["tea.Program.Send(msg)"]
    end
    
    Sess -->|"Publishes events"| AppBroker
    Msg -->|"Publishes events"| AppBroker
    Perm -->|"Publishes events"| AppBroker
    LSP -->|"Publishes events"| AppBroker
    MCP -->|"Publishes events"| AppBroker
    RunComp -->|"Publishes events"| AppBroker
    
    AppBroker -->|"Channel delivery"| Sub
    Sub -->|"Dispatches msg"| TeaProg
```

Sources: [internal/app/app.go:1-131](), [internal/pubsub/broker.go:127-172]()

### Forwarding to Bubble Tea

During startup, the application workspace spawns background goroutines to read from event subscriptions and dispatch messages directly into the Bubble Tea event loop via `program.Send(msg)`:

- **Subscription Lifecycle**: Subscriptions create a context-bound channel from the broker, ensuring cleanup upon context termination [internal/pubsub/broker.go:127-172]().
- **State Integration**: Received items are unwrapped or forwarded directly as standard Bubble Tea messages (`tea.Msg`), triggering `Update` routines across UI components.

Sources: [internal/pubsub/broker.go:127-172](), [internal/app/app.go:1-131]()

## Telemetry and Analytics Subsystem

Crush maintains an external telemetry subsystem in the `internal/event` package that records usage metrics and exceptions via PostHog. This is entirely separate from the internal pubsub message broker used for UI reactivity.

- **Initialization**: Configures tracking clients using environment settings and machine identifiers.
- **Error Capture**: Reports runtime exceptions and stack traces.
- **Non-Interactive Tracking**: Flags distinguish headless CLI invocations (`crush run`) from interactive TUI sessions.

Sources: [internal/pubsub/broker.go:1-68]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cmd/session.go](internal/cmd/session.go)
- [internal/cmd/session_test.go](internal/cmd/session_test.go)
- [internal/cmd/stats.go](internal/cmd/stats.go)
- [internal/cmd/stats/index.css](internal/cmd/stats/index.css)
- [internal/cmd/stats/index.html](internal/cmd/stats/index.html)
- [internal/cmd/stats/index.js](internal/cmd/stats/index.js)
- [internal/db/connect.go](internal/db/connect.go)
- [internal/db/connect_modernc.go](internal/db/connect_modernc.go)
- [internal/db/connect_ncruces.go](internal/db/connect_ncruces.go)
- [internal/db/db.go](internal/db/db.go)
- [internal/db/messages.sql.go](internal/db/messages.sql.go)
- [internal/db/models.go](internal/db/models.go)
- [internal/db/querier.go](internal/db/querier.go)
- [internal/db/sessions.sql.go](internal/db/sessions.sql.go)
- [internal/db/sql/messages.sql](internal/db/sql/messages.sql)
- [internal/db/sql/sessions.sql](internal/db/sql/sessions.sql)
- [internal/event/all.go](internal/event/all.go)
- [internal/event/logger.go](internal/event/logger.go)
- [internal/message/message.go](internal/message/message.go)
- [internal/message/parts_json_test.go](internal/message/parts_json_test.go)
- [internal/session/session.go](internal/session/session.go)

</details>



This page covers how sessions are created, stored, retrieved, titled, and tracked at runtime in `crush`. It details the `session.Service` interface, database persistence via `db.Queries`, usage statistics accumulation, session resolution by UUID or hash prefix, and the lifecycle of child sessions spawned via agent tools.

---

## Core Architecture and Subsystems

The session management subsystem centers around `session.Service`, which coordinates session state, SQLite persistence, and transient in-memory flags. It interacts closely with `message.Service` for chat transcripts and `db.Queries` for low-level database operations.

The following diagram bridges natural language concepts of session management to the concrete code entities implementing them across the codebase:

```mermaid
graph TD
    subgraph "Natural Language Space"
        DBSessionStore["SQLite Session Storage"]
        SessionInterface["Session Service API"]
        MessageBroker["Message Coalescing & Broker"]
        CLIResolver["Session ID Resolution"]
    end

    subgraph "Code Entity Space"
        DBQueries["db.Queries\n(internal/db/sessions.sql.go)"]
        SqliteConn["sql.DB\n(internal/db/db.go)"]
        SessionSvc["session.service\n(internal/session/session.go)"]
        MessageSvc["message.service\n(internal/message/message.go)"]
        HashUtil["session.HashID / resolveSessionID\n(internal/cmd/session.go)"]
    end

    DBSessionStore --> SqliteConn
    DBSessionStore --> DBQueries
    SessionInterface --> SessionSvc
    MessageBroker --> MessageSvc
    CLIResolver --> HashUtil

    SessionSvc --> DBQueries
    MessageSvc --> DBQueries
```

Sources: [internal/session/session.go:67-88](), [internal/message/message.go:46-72](), [internal/db/querier.go:11-64]()

---

## Session Creation and Lifecycle

Sessions can be initialized in several operational contexts, each utilizing specific methods on `session.Service`.

| Context / Trigger | Code Location | Service Method | Description |
|---|---|---|---|
| Interactive TUI startup | `ui.New` | `Create(ctx, title)` [internal/session/session.go:69-69]() | Generates a new UUIDv4 session with an initial title. |
| Non-interactive run | `app.resolveSession` | `Create(ctx, title)` [internal/session/session.go:69-69]() | Creates a fresh session for CLI execution. |
| Agent sub-agent spawning | `AgentTool` | `CreateTaskSession(ctx, toolCallID, parentSessionID, title)` [internal/session/session.go:71-71]() | Creates a child session bound to a tool call ID. |
| Background title generation | `agent.generateTitle` | `CreateTitleSession(ctx, parentSessionID)` [internal/session/session.go:70-70]() | Creates a temporary child session with `title-` prefix for title synthesis. |

Destructive operations like `Delete` execute inside a SQLite transaction to ensure atomic removal of the session record, associated messages, and file history [internal/session/session.go:144-168]().

**Session Lifecycle Flow:**

```mermaid
sequenceDiagram
    participant CLI as "CLI / TUI"
    participant SS as "session.service"
    participant DB as "db.Queries"
    participant SQLite as "sql.DB"

    CLI->>SS: "Create(ctx, title)"
    SS->>DB: "CreateSession(ctx, CreateSessionParams)"
    DB->>SQLite: "INSERT INTO sessions ... RETURNING *"
    SQLite-->>DB: "db.Session"
    DB-->>SS: "Session mapped struct"
    SS->>SS: "Publish(CreatedEvent, session)"
    SS-->>CLI: "Session"
```

Sources: [internal/session/session.go:102-142](), [internal/session/session.go:144-175](), [internal/db/sessions.sql.go:13-75]()

---

## Session Resolution by UUID, Hash, or Hash Prefix

When interacting with sessions via the CLI (e.g., `crush session show <id>` [internal/cmd/session.go:56-62]() or `delete <id>` [internal/cmd/session.go:71-78]()), users often provide shortened identifiers rather than full UUIDs. 

`crush` implements flexible session resolution through `resolveSessionID` [internal/cmd/session.go:220-241]():
1. **Direct UUID Lookup**: Attempts to query the database using the exact string as a UUID.
2. **Hash / Prefix Lookup**: Computes an XXH3 hex hash via `session.HashID` [internal/session/session.go:28-33]() for all known sessions, matching the provided prefix against the hashed ID.
3. **Ambiguity Check**: If a prefix matches multiple sessions, an error is returned to prevent unintended mutations.

Sources: [internal/cmd/session.go:56-99](), [internal/session/session.go:28-33]()

---

## Session Data Model and Metadata

The `Session` struct encapsulates all persistent and transient state for a conversation.

| Field | Type | Description |
|---|---|---|
| `ID` | `string` | Primary key; UUIDv4 or derived identifier [internal/session/session.go:52-52]() |
| `ParentSessionID` | `string` | Optional foreign key linking child/task sessions to a parent [internal/session/session.go:53-53]() |
| `Title` | `string` | Human-readable title [internal/session/session.go:54-54]() |
| `MessageCount` | `int64` | Total count of messages [internal/session/session.go:55-55]() |
| `PromptTokens` | `int64` | Cumulative input token usage [internal/session/session.go:56-56]() |
| `CompletionTokens` | `int64` | Cumulative output token usage [internal/session/session.go:57-57]() |
| `EstimatedUsage` | `bool` | **In-memory only**; indicates whether cost/tokens are estimated [internal/session/session.go:58-58](), [internal/session/session.go:95-100]() |
| `SummaryMessageID` | `string` | Checkpoint message ID for context compaction [internal/session/session.go:59-59]() |
| `Cost` | `float64` | Accumulated financial cost [internal/session/session.go:60-60]() |
| `Todos` | `[]Todo` | Structured task list items (`pending`, `in_progress`, `completed`) [internal/session/session.go:35-39](), [internal/session/session.go:61-61]() |
| `Channel` | `string` | Optional communication channel identifier [internal/session/session.go:62-62]() |

Sources: [internal/session/session.go:35-65](), [internal/db/models.go:52-65]()

---

## Title Generation, Renaming, and Persistence

To ensure meaningful session names without blocking user input, Crush handles titles asynchronously:
- **Title Task Creation**: `CreateTitleSession` instantiates a child session with ID format `title-<parentSessionID>` [internal/session/session.go:130-142]().
- **Atomic Updates**: `UpdateTitleAndUsage` updates session metadata without overwriting concurrent fields [internal/session/session.go:77-77]().
- **Manual Overrides**: Users can explicitly rename sessions via the `Rename` method [internal/session/session.go:78-78]() or the `crush session rename` CLI command [internal/cmd/session.go:80-86]().

Sources: [internal/session/session.go:77-79](), [internal/session/session.go:130-142](), [internal/cmd/session.go:80-86]()

---

## Usage Statistics Accumulation

Token consumption, model parameters, and financial costs are updated incrementally during LLM streaming loops. 
- **Additive Updates**: `UpdateTitleAndUsage` executes an SQL update statement that increments token totals and aggregates costs [internal/db/sessions.sql.go:232-255]().
- **Transient Memory Overlay**: The `estimatedUsage` map in `session.service` is guarded by an `sync.RWMutex` [internal/session/session.go:95-100](). When sessions are retrieved via `Get` or `GetLast`, `applyEstimatedUsageState` overlays this transient marker to inform UI rendering (e.g., rendering the `~` prefix for estimated costs) without persisting unstable intermediate states [internal/session/session.go:177-195]().

Sources: [internal/session/session.go:90-100](), [internal/session/session.go:177-195](), [internal/db/sessions.sql.go:232-255]()

---

## Child Sessions and Agent Tools

When an agent spawns a sub-agent via `AgentTool`, it creates a child session linked via `ParentSessionID`. 

The following diagram maps natural language sub-agent relationships to the specific helper functions in `internal/session/session.go`:

```mermaid
graph TD
    subgraph "Natural Language Space"
        SubAgentSession["Sub-Agent Task Session"]
        ToolInvocation["Tool Call Context"]
    end

    subgraph "Code Entity Space"
        CompoundID["session.CreateAgentToolSessionID\n(internal/session/session.go)"]
        Parser["session.ParseAgentToolSessionID\n(internal/session/session.go)"]
        Checker["session.IsAgentToolSession\n(internal/session/session.go)"]
        TaskCreator["session.Service.CreateTaskSession\n(internal/session/session.go)"]
    end

    ToolInvocation --> CompoundID
    CompoundID --> SubAgentSession
    SubAgentSession --> Checker
    SubAgentSession --> Parser
    CompoundID --> TaskCreator
```

Sources: [internal/session/session.go:71-71](), [internal/session/session.go:85-88]()

---

## Summary of Key Code Entities

| Entity | File Path | Role |
|---|---|---|
| `session.Service` | `[internal/session/session.go]()` | Core interface for session CRUD operations, lifecycle management, and usage tracking. |
| `session.Session` | `[internal/session/session.go]()` | Data structure containing session metadata, tokens, cost, and structured todos. |
| `db.Queries` | `[internal/db/sessions.sql.go]()` | SQLC-generated database querier for low-level session table operations. |
| `resolveSessionID` | `[internal/cmd/session.go]()` | CLI helper resolving user-provided session IDs (UUIDs, full hashes, or prefixes). |
| `message.Service` | `[internal/message/message.go]()` | Manages message transcripts linked to sessions with debounced persistence. |

Sources: [internal/session/session.go:67-88](), [internal/cmd/session.go:220-241](), [internal/message/message.go:46-72]()

---

# Page: Permission System

# Permission System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/tools/bash.go](internal/agent/tools/bash.go)
- [internal/agent/tools/bash.md.tpl](internal/agent/tools/bash.md.tpl)
- [internal/agent/tools/bash_test.go](internal/agent/tools/bash_test.go)
- [internal/agent/tools/safe.go](internal/agent/tools/safe.go)
- [internal/agent/tools/safe_config_test.go](internal/agent/tools/safe_config_test.go)
- [internal/agent/tools/safe_test.go](internal/agent/tools/safe_test.go)
- [internal/permission/permission.go](internal/permission/permission.go)
- [internal/permission/permission_test.go](internal/permission/permission_test.go)
- [internal/proto/permission.go](internal/proto/permission.go)
- [internal/proto/permission_test.go](internal/proto/permission_test.go)
- [internal/proto/tools.go](internal/proto/tools.go)
- [internal/shell/command_block_test.go](internal/shell/command_block_test.go)
- [internal/shell/coreutils.go](internal/shell/coreutils.go)
- [internal/shell/shell.go](internal/shell/shell.go)
- [internal/ui/dialog/arguments.go](internal/ui/dialog/arguments.go)
- [internal/ui/dialog/permissions.go](internal/ui/dialog/permissions.go)
- [internal/ui/dialog/permissions_test.go](internal/ui/dialog/permissions_test.go)

</details>



The permission system acts as the enforcement boundary between the agent's tool invocations and system execution. Any tool operation producing side effects—such as writing files, executing shell commands, fetching remote URLs, or interacting with Model Context Protocol (MCP) servers—must pass through `permission.Service` prior to execution [internal/permission/permission.go:122-148](). This page covers the `Service` interface, core data types (`PermissionRequest`, `PermissionNotification`), the internal priority chain implemented within `Request()`, permission modes (`PermissionModeNormal`, `PermissionModeYolo`, `PermissionModeSysadmin`), and YOLO mode operations.

For related configuration properties (`Permissions.AllowedTools`, `Permissions.BlockedCommands`), see [internal/config/config.go](). For how the TUI renders permission dialogs and unified/split diff views, see [internal/ui/dialog/permissions.go]() and [internal/proto/permission.go]().

---

## Core Types and Interfaces

All core permission structures and interfaces are defined in [internal/permission/permission.go]() and [internal/proto/permission.go]().

| Type / Interface | Code Identifier | Role / Description |
|---|---|---|
| `CreatePermissionRequest` | `internal/permission/permission.go:59-72` | Input payload submitted by tools when invoking `Request()`. Contains session ID, tool call ID, name, action, description, parameters, and target path. |
| `PermissionRequest` | `internal/permission/permission.go:107-120` | Published and tracked structure assigned a unique UUID `ID` for subscription and channel resolution. |
| `PermissionNotification` | `internal/permission/permission.go:74-82` | Lightweight event payload emitted on notification brokers containing `ToolCallID`, `Granted`, and `Denied` states for non-blocking UI observers. |
| `Service` | `internal/permission/permission.go:122-148` | Public interface implemented by `permissionService` and consumed by agents and tools. |
| `PermissionMode` | `internal/permission/permission.go:37-47` | Enumeration for permission enforcement (`PermissionModeNormal`, `PermissionModeYolo`, `PermissionModeSysadmin`). |

### Service Interface Definition

```go
type Service interface {
	pubsub.Subscriber[PermissionRequest]
	GrantPersistent(permission PermissionRequest) bool
	Grant(permission PermissionRequest) bool
	Deny(permission PermissionRequest) bool
	Request(ctx context.Context, opts CreatePermissionRequest) (bool, error)
	ActiveRequest() (PermissionRequest, bool)
	AutoApproveSession(sessionID string)
	SetPermissionMode(mode PermissionMode)
	PermissionMode() PermissionMode
	SubscribeNotifications(ctx context.Context) <-chan pubsub.Event[PermissionNotification]
	SubscribeModeChanges(ctx context.Context) <-chan pubsub.Event[ModeChangedEvent]
}
```
Sources: [internal/permission/permission.go:122-148]()

---

## Decision Chain in `Request()`

When a tool calls `permission.Service.Request()`, the `permissionService` evaluates checks in a strict priority sequence before prompting the user or auto-approving.

Title: "Permission Request Decision Flow"
```mermaid
flowchart TD
    Req["permission.permissionService.Request()"] --> SkipCheck{"mode.SkipsPrompts()\n(YOLO / Sysadmin)"}
    SkipCheck -->|true| ReturnTrue1["Return true, nil"]
    SkipCheck -->|false| AllowList{"allowedTools contains\ntoolName:action or toolName"}
    AllowList -->|true| ReturnTrue2["Return true, nil"]
    AllowList -->|false| HookCheck{"hookApproved(ctx, opts.ToolCallID)\n(PreToolUse Hook)"}
    HookCheck -->|true| ReturnTrue3["Return true, nil"]
    HookCheck -->|false| MutexLock["Acquire requestMu\n(Serialize requests)"]
    MutexLock --> AutoApprove{"autoApproveSessions[sessionID]"}
    AutoApprove -->|true| ReturnTrue4["Return true, nil"]
    AutoApprove -->|false| SessionPerm{"sessionPermissions.Get(PermissionKey)"}
    SessionPerm -->|true| ReturnTrue5["Return true, nil"]
    SessionPerm -->|false| PublishReq["Publish PermissionRequest to pubsub.Broker\nCreate respCh in pendingRequests"]
    PublishReq --> Wait["Wait on ctx.Done() or respCh"]
    Wait -->|Resolved| ReturnResult["Return granted, nil"]
```
Sources: [internal/permission/permission.go:21-36](), [internal/permission/permission.go:122-148]()

### Pre-Approval Hooks
Hooks implementing `PreToolUse` can pre-approve tool executions. If a hook passes an allow decision, the context is stamped via `WithHookApproval`. `Request()` calls `hookApproved` to bypass confirmation dialogs [internal/permission/permission.go:21-36]().

### Allowlist Formatting
The `allowedTools` configuration supports two patterns:
- `toolName`: Matches any action for the specified tool (e.g., `"bash"`).
- `toolName:action`: Matches only a specific tool and action combination (e.g., `"bash:execute"`).

Sources: [internal/permission/permission.go:122-148](), [internal/permission/permission_test.go:14-83]()

---

## Grant and Deny Lifecycle

Once published, UI components and services handle the `PermissionRequest` and resolve it using specific methods on `permission.Service`.

Title: "Permission Grant/Deny Sequence"
```mermaid
sequenceDiagram
    participant Tool as "fantasy.AgentTool.Run()"
    participant Svc as "permission.permissionService"
    participant Broker as "pubsub.Broker[PermissionRequest]"
    participant UI as "dialog.Permissions"
    participant Notify as "notificationBroker"

    Tool->>Svc: "Request(ctx, CreatePermissionRequest)"
    Svc->>Broker: "Publish(CreatedEvent, PermissionRequest)"
    Broker-->>UI: "Event received via Subscribe()"
    UI->>Svc: "Grant() / GrantPersistent() / Deny()"
    Svc->>Svc: "resolve() removes ID from pendingRequests"
    Svc->>Notify: "Publish(CreatedEvent, PermissionNotification)"
    Svc->>Svc: "respCh <- granted"
    Svc-->>Tool: "Return (bool, nil)"
```
Sources: [internal/permission/permission.go:122-148](), [internal/ui/dialog/permissions.go:25-80]()

| Resolution Method | Notification Published | Sent to `respCh` | Records in `sessionPermissions` |
|---|---|---|---|
| `Grant` | `Granted: true` | `true` | No |
| `GrantPersistent` | `Granted: true` | `true` | **Yes** |
| `Deny` | `Granted: false, Denied: true` | `false` | No |

`GrantPersistent` records the approval against a composite `PermissionKey` (`SessionID`, `ToolName`, `Action`, `Path`, `Grant`), automatically approving subsequent identical tool calls within the same session context [internal/permission/permission.go:150-163]().

Sources: [internal/permission/permission.go:122-148]()

---

## TUI Integration

The Bubble Tea interface uses `dialog.Permissions` to render requests and diff views for file modifications.

Title: "Permission UI Architecture"
```mermaid
classDiagram
    class PermissionsDialog {
        -permission: permission.PermissionRequest
        -selectedOption: int
        -viewport: viewport.Model
        +HandleMsg(msg tea.Msg) dialog.Action
        +Update(msg tea.Msg) (tea.Model, tea.Cmd)
    }
    class PermissionAction {
        <<enumeration>>
        PermissionAllow
        PermissionAllowForSession
        PermissionDeny
    }
    PermissionsDialog ..> PermissionAction : emits
    PermissionsDialog ..> permission.PermissionRequest : displays
```
Sources: [internal/ui/dialog/permissions.go:25-80]()

Sources: [internal/ui/dialog/permissions.go:25-80]()

---

## YOLO Mode and Permission Modes

Crush supports three distinct permission modes via `PermissionMode`:
- `PermissionModeNormal`: Prompts the user for all non-safe commands and unverified side effects.
- `PermissionModeYolo`: Never prompts the user and automatically approves non-dangerous requests, while refusing dangerous commands.
- `PermissionModeSysadmin`: Never prompts and refuses nothing.

The methods `SetPermissionMode(mode PermissionMode)` and `PermissionMode()` allow thread-safe runtime manipulation of the active mode [internal/permission/permission.go:144-145]().

Sources: [internal/permission/permission.go:37-57](), [internal/permission/permission.go:144-145]()

---

## Concurrency and Synchronization

- **Serialization**: `requestMu` ensures only one active permission prompt is presented at a time [internal/permission/permission.go:122-148]().
- **Signaling**: `pendingRequests` (`csync.Map`) maps `PermissionRequest.ID -> chan bool` to unblock waiting tool execution threads safely [internal/permission/permission.go:122-148]().
- **Race Safety**: The unexported `resolve()` method uses atomic map operations under lock, ensuring only the first resolution caller successfully unblocks the waiter [internal/permission/permission.go:122-148]().

Sources: [internal/permission/permission.go:122-148]()

---

# Page: Concurrent Data Structures

# Concurrent Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/app/lsp_events.go](internal/app/lsp_events.go)
- [internal/app/provider.go](internal/app/provider.go)
- [internal/app/provider_test.go](internal/app/provider_test.go)
- [internal/cmd/schema_test.go](internal/cmd/schema_test.go)
- [internal/csync/doc.go](internal/csync/doc.go)
- [internal/csync/maps.go](internal/csync/maps.go)
- [internal/csync/maps_test.go](internal/csync/maps_test.go)
- [internal/csync/slices.go](internal/csync/slices.go)
- [internal/csync/slices_test.go](internal/csync/slices_test.go)
- [internal/csync/value.go](internal/csync/value.go)
- [internal/csync/value_test.go](internal/csync/value_test.go)
- [internal/csync/versionedmap.go](internal/csync/versionedmap.go)

</details>



The `csync` package (`internal/csync`) provides generic, thread-safe data structures used throughout the codebase wherever shared state must be accessed from multiple goroutines [internal/csync/doc.go:1-3](). This package provides primitives that wrap standard Go maps and slices with appropriate locking mechanisms, lazy-loading capabilities, and support for modern Go features like iterators and JSON marshaling [internal/csync/maps.go:1-174](), [internal/csync/slices.go:1-121]().

---

## Package Overview

**Type inventory diagram:**

```mermaid
classDiagram
    class Value~T~ {
        -v T
        -mu sync.RWMutex
        +NewValue(t T)
        +Get() T
        +Set(t T)
    }
    class Map~K,V~ {
        -inner map[K]V
        -mu sync.RWMutex
        +Set(key K, value V)
        +Get(key K) V bool
        +Del(key K)
        +CompareAndDelete(key K, expected any) bool
        +GetOrSet(key K, fn) V
        +Take(key K) V bool
        +Reset(input map[K]V)
        +Copy() map[K]V
        +Len() int
        +Seq() iter.Seq[V]
        +Seq2() iter.Seq2[K,V]
        +MarshalJSON() []byte error
        +UnmarshalJSON([]byte) error
    }
    class VersionedMap~K,V~ {
        -m *Map[K,V]
        -v atomic.Uint64
        +Set(key K, value V)
        +Get(key K) V bool
        +Del(key K)
        +Copy() map[K]V
        +Len() int
        +Seq2() iter.Seq2[K,V]
        +Version() uint64
    }
    class Slice~T~ {
        -inner []T
        -mu sync.RWMutex
        +Append(items T)
        +Get(index int) T bool
        +Len() int
        +SetSlice(items []T)
        +Copy() []T
        +Seq() iter.Seq[T]
        +Seq2() iter.Seq2[int,T]
    }
    class LazySlice~T~ {
        -inner []T
        -wg sync.WaitGroup
        +Seq() iter.Seq[T]
    }
    VersionedMap --> Map : "wraps"
    Value ..> Slice : "recommends for slices"
    Value ..> Map : "recommends for maps"
```

Sources: [internal/csync/maps.go:11-174](), [internal/csync/slices.go:9-121](), [internal/csync/versionedmap.go:9-56](), [internal/csync/value.go:11-44]()

---

## `Value[T]`

`Value` is a generic thread-safe wrapper for any value type using a `sync.RWMutex` [internal/csync/value.go:11-14](). It is designed for simple scalars or structs.

**Restrictions:**
To prevent shallow-copy issues and race conditions on nested data, `NewValue` will **panic** if the provided type is a pointer, slice, or map [internal/csync/value.go:19-30](). Users are directed to use `Slice[T]` or `Map[K, V]` instead.

| Method | Lock acquired | Behavior |
|---|---|---|
| `Get()` | Read lock | Returns the current value [internal/csync/value.go:33-37]() |
| `Set(t)` | Write lock | Updates the inner value [internal/csync/value.go:40-44]() |

Sources: [internal/csync/value.go:1-44](), [internal/csync/value_test.go:45-68]()

---

## `Map[K, V]`

`Map` is the foundational concurrent map. It wraps a plain Go `map[K]V` with a `sync.RWMutex` [internal/csync/maps.go:11-14]().

**Construction:**

| Function | Behavior |
|---|---|
| `NewMap[K, V]()` | Creates an empty map [internal/csync/maps.go:17-21]() |
| `NewMapFrom[K, V](m map[K]V)` | Wraps an existing map directly [internal/csync/maps.go:24-28]() |
| `NewLazyMap[K, V](load func() map[K]V)` | Starts a background load [internal/csync/maps.go:32-40]() |

**Key Operations:**

| Method | Lock acquired | Notes |
|---|---|---|
| `CompareAndDelete(k, exp)` | Write lock | ABA-safe cleanup primitive; deletes only if value matches expected [internal/csync/maps.go:68-80]() |
| `GetOrSet(key, fn)` | Read then Write | Executes `fn` only if key is missing [internal/csync/maps.go:99-107]() |
| `Take(key)` | Write lock | Retrieves value and deletes key in one atomic step [internal/csync/maps.go:110-116]() |
| `Reset(m)` | Write lock | Replaces entire inner map [internal/csync/maps.go:43-47]() |
| `Copy()` | Read lock | Returns a clone of the inner map [internal/csync/maps.go:119-123]() |

Sources: [internal/csync/maps.go:11-123]()

---

## `VersionedMap[K, V]`

`VersionedMap` wraps `*Map[K, V]` and adds a monotonically incrementing version counter using `atomic.Uint64` [internal/csync/versionedmap.go:16-19]().

Every mutation (`Set` or `Del`) increments the version [internal/csync/versionedmap.go:27-36](). This allows consumers to track if the map has changed without performing a full comparison or deep copy.

**Data Flow:**

```mermaid
sequenceDiagram
    participant "Consumer" as C
    participant "VersionedMap" as VM
    participant "InternalMap" as M
    participant "atomic.Uint64" as V
    C->>VM: "Set(key, val)"
    VM->>M: "Set(key, val) [Write Lock]"
    VM->>V: "Add(1)"
    C->>VM: "Version()"
    VM->>V: "Load()"
    V-->>C: "uint64"
```

Sources: [internal/csync/versionedmap.go:1-56]()

---

## Lazy Loading Strategies

### `NewLazyMap`
The `NewLazyMap` function locks the map's mutex **before** spawning the goroutine [internal/csync/maps.go:34-39](). The goroutine performs the load and then unlocks the mutex. This ensures that any subsequent calls to `Get` or `Set` will block until the loading is complete.

### `LazySlice[T]`
`LazySlice` uses a `sync.WaitGroup` to coordinate loading [internal/csync/slices.go:9-12](). The `NewLazySlice` constructor starts the load goroutine immediately [internal/csync/slices.go:16-22](). The only way to access the data is via `Seq()`, which calls `s.wg.Wait()` before providing the iterator [internal/csync/slices.go:25-34]().

**Lazy Slice State Machine:**

```mermaid
stateDiagram-v2
    [*] --> Loading : "NewLazySlice()"
    state Loading {
        wgGo : "wg.Go(load)"
        loadFunc : "inner = load()"
        wgGo --> loadFunc
    }
    Loading --> Ready : "load() returns / wg.Done()"
    state Ready {
        SeqCall : "Seq() yields inner"
    }
    Loading --> Blocked : "Caller calls Seq()"
    Blocked --> Ready : "wg.Wait() unblocks"
```

Sources: [internal/csync/maps.go:32-40](), [internal/csync/slices.go:8-34]()

---

## `Slice[T]`

`Slice` provides concurrent access to an ordered collection [internal/csync/slices.go:37-40]().

| Method | Lock | Notes |
|---|---|---|
| `Append(items ...T)` | Write | Variadic append [internal/csync/slices.go:59-63]() |
| `Get(index)` | Read | Bounds-checked access [internal/csync/slices.go:66-74]() |
| `SetSlice(items)` | Write | Replaces contents with a copy [internal/csync/slices.go:84-89]() |
| `Copy()` | Read | Returns a defensive copy [internal/csync/slices.go:115-121]() |

Sources: [internal/csync/slices.go:36-121]()

---

## Iterator Interfaces (Seq, Seq2)

All structures implement the Go 1.23 `iter` patterns. 

- **Snapshot Semantics:** `Map` and `Slice` iterators take a snapshot (via `Copy()`) before yielding [internal/csync/maps.go:127-128](), [internal/csync/slices.go:104-105](). This prevents deadlocks if the loop body attempts to modify the same structure.
- **Early Exit:** Iterators respect the `yield` return value, allowing `break` statements in loops to stop iteration [internal/csync/maps.go:130-132](), [internal/csync/slices.go:29-31]().

| Method | Type | Yields |
|---|---|---|
| `Map.Seq()` | `iter.Seq[V]` | Values only [internal/csync/maps.go:138-146]() |
| `Map.Seq2()` | `iter.Seq2[K, V]` | Key-Value pairs [internal/csync/maps.go:126-135]() |
| `Slice.Seq2()` | `iter.Seq2[int, T]` | Index-Value pairs [internal/csync/slices.go:103-112]() |

Sources: [internal/csync/maps.go:126-146](), [internal/csync/slices.go:92-112]()

---

## JSON Marshaling

`Map[K, V]` provides built-in support for `encoding/json`.

- **UnmarshalJSON:** Acquires a write lock and replaces the existing map with the unmarshaled data [internal/csync/maps.go:162-167]().
- **MarshalJSON:** Acquires a read lock and marshals the inner map [internal/csync/maps.go:170-174]().
- **JSONSchemaAlias:** Used for automated schema generation to represent the `Map` as a standard Go map type [internal/csync/maps.go:156-159]().

Sources: [internal/csync/maps.go:149-174](), [internal/cmd/schema_test.go:13-59]()

---

## Codebase Usage & Architecture Mapping

To bridge natural language abstractions to concrete code entities, the following diagrams and tables map `csync` data structures to their exact runtime usage sites across subsystems.

**System-to-Code Architecture Bridge (Permissions & LSP States):**

```mermaid
graph TD
    subgraph NaturalLanguage["System Subsystems"]
        PermissionSubsys["Permission Service State"]
        LSPSubsys["LSP Client State Registry"]
    end

    subgraph CodeSpace["Code Entities"]
        PermissionMap["csync.Map[PermissionKey, bool] sessionPermissions"]
        PendingReqMap["csync.Map[string, chan bool] pendingRequests"]
        LSPStatesMap["csync.Map[string, LSPClientInfo] lspStates"]
    end

    PermissionSubsys --> PermissionMap
    PermissionSubsys --> PendingReqMap
    LSPSubsys --> LSPStatesMap
```

Sources: [internal/permission/permission.go:106-107](), [internal/app/lsp_events.go:40]()

**System-to-Code Architecture Bridge (Agent Runtime State):**

```mermaid
graph TD
    subgraph NaturalLanguage["Agent Execution State"]
        ActiveReqs["Active Requests Registry"]
        MsgQueue["Message Queue"]
        CancelTracking["Cancellation High-Water Marks"]
    end

    subgraph CodeSpace["sessionAgent Struct Fields"]
        ActiveRequestsField["csync.Map[string, *activeCancel] activeRequests"]
        MessageQueueField["csync.Map[string, []SessionAgentCall] messageQueue"]
        CancelMarkField["csync.Map[string, uint64] cancelMark"]
    end

    ActiveReqs --> ActiveRequestsField
    MsgQueue --> MessageQueueField
    CancelTracking --> CancelMarkField
```

Sources: [internal/agent/dispatch_cancel_test.go:79](), [internal/agent/run_complete_test.go:49](), [internal/agent/accepted_run_test.go:31]()

**Usage Mapping Table:**

| Component | Usage & Code Entities |
|---|---|
| **Agent** | Tracking active requests (`activeRequests`), queued prompts (`messageQueue`), and cancel marks (`cancelMark`) using `csync.Map` [internal/agent/dispatch_cancel_test.go:79](), [internal/agent/run_complete_test.go:49](), [internal/agent/accepted_run_test.go:31](). Also records statistics in `eventCommon` [internal/agent/event.go:40-50](). |
| **Permission Service** | Storing persistent session permissions (`sessionPermissions`) and pending async waiters (`pendingRequests`) via `csync.Map` [internal/permission/permission.go:106-107](). |
| **LSP Registry** | Tracking active client states (`lspStates`) across the application lifecycle using `csync.Map` [internal/app/lsp_events.go:40](). |
| **Config** | Handling dynamic provider and model configurations with concurrent updates and JSON persistence via `csync.Map` [internal/csync/maps.go:149-174](). |
| **TUI** | Utilizing `VersionedMap` where UI view components detect state updates to trigger re-renders [internal/csync/versionedmap.go:54-56](). |
| **Tools** | Managing collections of tool outputs, paths, or discovered LSP/MCP capabilities using `Slice` and `LazySlice` [internal/csync/slices.go:16-34](). |

Sources: [internal/permission/permission.go:106-107](), [internal/app/lsp_events.go:40](), [internal/csync/doc.go:1-3](), [internal/agent/event.go:40-50](), [internal/csync/versionedmap.go:54-56]()

---

# Page: File System Utilities

# File System Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/convert_test.go](internal/agent/convert_test.go)
- [internal/agent/tools/mcp/tools_test.go](internal/agent/tools/mcp/tools_test.go)
- [internal/cmd/root_test.go](internal/cmd/root_test.go)
- [internal/commands/commands.go](internal/commands/commands.go)
- [internal/commands/commands_test.go](internal/commands/commands_test.go)
- [internal/config/global_paths_test.go](internal/config/global_paths_test.go)
- [internal/diff/diff.go](internal/diff/diff.go)
- [internal/fsext/fileutil.go](internal/fsext/fileutil.go)
- [internal/fsext/fileutil_test.go](internal/fsext/fileutil_test.go)
- [internal/fsext/ignore_test.go](internal/fsext/ignore_test.go)
- [internal/fsext/lookup.go](internal/fsext/lookup.go)
- [internal/fsext/lookup_test.go](internal/fsext/lookup_test.go)
- [internal/fsext/ls.go](internal/fsext/ls.go)
- [internal/fsext/ls_test.go](internal/fsext/ls_test.go)
- [internal/fsext/owner_others.go](internal/fsext/owner_others.go)
- [internal/fsext/owner_windows.go](internal/fsext/owner_windows.go)
- [internal/home/home.go](internal/home/home.go)
- [internal/home/home_test.go](internal/home/home_test.go)
- [internal/home/home_unix_test.go](internal/home/home_unix_test.go)
- [internal/home/home_windows_test.go](internal/home/home_windows_test.go)
- [internal/skills/catalog.go](internal/skills/catalog.go)
- [internal/stringext/string.go](internal/stringext/string.go)
- [internal/stringext/string_test.go](internal/stringext/string_test.go)
- [internal/ui/common/inlinecode_copy_test.go](internal/ui/common/inlinecode_copy_test.go)
- [internal/ui/list/highlight.go](internal/ui/list/highlight.go)
- [internal/ui/list/highlight_test.go](internal/ui/list/highlight_test.go)

</details>



## Purpose and Scope

The file system utility packages in `crush` provide robust, performant file discovery, gitignore-aware traversal, path manipulation, string extension, and diff generation capabilities. These modules—primarily `internal/fsext`, `internal/home`, `internal/diff`, along with helper packages like `filepathext`, `stringext`, and `diffdetect`—support the core agent tools, file tracking services, and the terminal user interface.

For file manipulation tools built on top of these utilities, see [File System Tools](6.2)(). For database-backed file tracking services, see [Database and Services](3.3)().

Sources: [internal/fsext/fileutil.go:1-60](), [internal/home/home.go:1-12](), [internal/diff/diff.go:1-10]()

---

## Overview

The file system utility stack is organized around hierarchical ignore evaluation, pattern matching, path normalization, and diff computation.

| Package / Module | Key Files | Primary Responsibilities |
|------------------|-----------|--------------------------|
| `fsext` | `fileutil.go`, `ls.go`, `lookup.go` | Gitignore-aware globbing, directory listing, and upward tree traversal. |
| `home` | `home.go` | Cross-platform user home and configuration directory resolution. |
| `diff` | `diff.go` | Unified diff generation and addition/removal counting via `go-udiff`. |
| `filepathext` | Extensible path helpers | Path extension utilities complementing standard `path/filepath`. |
| `stringext` | String processing utilities | Specialized string manipulation helpers for path and text formatting. |
| `diffdetect` | Diff analysis utilities | Heuristics and detection logic for file modifications and patch applications. |

### File System Utilities Architecture

The following diagram bridges natural language descriptions of file discovery operations to their underlying Go code entities in `internal/fsext` and `internal/diff`.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        FileDiscovery["File Discovery"]
        IgnoreFiltering["Gitignore & Crushignore Filtering"]
        DiffComputation["Unified Diff Generation"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        GlobEngine["fsext.GlobGitignoreAware()"]
        DirLister["fsext.directoryLister"]
        FastWalker["fsext.FastGlobWalker"]
        DiffGen["diff.GenerateDiff()"]
    end

    FileDiscovery --> GlobEngine
    FileDiscovery --> FastWalker
    IgnoreFiltering --> DirLister
    DiffComputation --> DiffGen
```

Sources: [internal/fsext/fileutil.go:62-104](), [internal/fsext/ls.go:140-156](), [internal/diff/diff.go:9-29]()

---

## Directory Listing and Ignore Engine

### Directory Lister and Ignore Rules

`FastGlobWalker` and `directoryLister` perform depth-limited directory traversal utilizing `fastwalk` while enforcing hierarchical ignore rules (`.gitignore` and `.crushignore`) discovered from the root down to the current target path [internal/fsext/fileutil.go:62-86](). The ignore engine utilizes precompiled and cached matcher structures via `directoryLister` [internal/fsext/ls.go:140-156]().

It evaluates fast ignore directories (`fastIgnoreDirs`) for $O(1)$ lookups [internal/fsext/ls.go:20-41](), common ignore patterns (`commonIgnorePatterns`) [internal/fsext/ls.go:43-83](), git global ignore patterns [internal/fsext/ls.go:85-110](), and crush global ignore patterns [internal/fsext/ls.go:111-125]().

Sources: [internal/fsext/fileutil.go:62-86](), [internal/fsext/ls.go:20-188]()

### Ignore Evaluation Flow

```mermaid
sequenceDiagram
    participant Caller as "ListDirectory()"
    participant DL as "fsext.directoryLister"
    participant Matcher as "gitignore.Matcher"
    
    Caller->>DL: "NewDirectoryLister(rootPath)"
    loop "Walk directory tree"
        DL->>DL: "getCombinedMatcher(dir)"
        DL->>Matcher: "Match(path, isDir)"
        alt "Ignored"
            Matcher-->>DL: "true"
            Note over DL: "Skip directory or file"
        else "Accepted"
            Matcher-->>DL: "false"
            DL-->>Caller: "Include in results"
        end
    end
```

Sources: [internal/fsext/ls.go:140-235]()

---

## Glob Pattern Matching

### Public API

`Glob()`, `GlobGitignoreAware()`, and `GlobGitignoreAwareCtx()` delegate to `globWithDoubleStar()`, leveraging `fastwalk` for efficient filesystem traversal and `doublestar` for advanced pattern matching (`**`) [internal/fsext/fileutil.go:90-104](). Results are absolute paths sorted by modification time in descending order (newest first) [internal/fsext/fileutil.go:169-171]().

```go
func Glob(pattern string, cwd string, limit int) ([]string, bool, error)
func GlobGitignoreAware(pattern string, cwd string, limit int) ([]string, bool, error)
func GlobGitignoreAwareCtx(ctx context.Context, pattern, cwd string, limit int) ([]string, bool, error)
```

Sources: [internal/fsext/fileutil.go:90-179]()

---

## Path and Home Utilities

### Home Package

The `home` package manages user home and configuration paths in a cross-platform manner [internal/home/home.go:1-59]().

*   `Dir()`: Returns the user home directory [internal/home/home.go:43-46]().
*   `Config()`: Returns the user configuration directory, respecting `$XDG_CONFIG_HOME` [internal/home/home.go:48-54]().
*   `Short(p)`: Replaces the home directory prefix with `~` [internal/home/home.go:56-68]().
*   `Long(p)`: Expands a leading `~` into the absolute home directory path [internal/home/home.go:70-82]().

Sources: [internal/home/home.go:1-82]()

### Path Display Helpers

*   `PrettyPath(path)`: Formats paths for presentation using `home.Short()` [internal/fsext/fileutil.go:190-192]().
*   `DirTrim(pwd, lim)`: Abbreviates path components for TUI display, preserving terminal grapheme integrity using `ansi.FirstGraphemeCluster` [internal/fsext/fileutil.go:194-220]().

Sources: [internal/fsext/fileutil.go:190-220]()

---

## String Utilities

### String Extension Helpers

The `stringext` package provides specialized text formatting utilities [internal/stringext/string.go:1-42]().
*   `Capitalize(text)`: Capitalizes text using title case rules [internal/stringext/string.go:11-13]().
*   `NormalizeSpace(content)`: Normalizes line endings (converting `\r\n` to `\n`), replaces tabs with four spaces, and trims trailing/leading newlines while preserving inner indentation [internal/stringext/string.go:15-25]().
*   `IsValidBase64(s)`: Validates strict standard base64 encoding (RFC 4648) with a round-trip check [internal/stringext/string.go:27-42]().

Sources: [internal/stringext/string.go:1-42]()

---

## Diff and Diff Detection Utilities

### Diff Generation

The `diff` package encapsulates unified diff generation using `go-udiff` [internal/diff/diff.go:1-29]().

```go
func GenerateDiff(beforeContent, afterContent, fileName string) (string, int, int)
```

It returns the unified diff string along with the total count of additions and removals, automatically trimming leading slashes from file identifiers [internal/diff/diff.go:10-29]().

Sources: [internal/diff/diff.go:1-29]()

### Diff Flow Architecture

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        DiffCreation["Unified Diff Generation"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        GenDiff["diff.GenerateDiff()"]
        UdiffEngine["go-udiff.Unified()"]
    end

    DiffCreation --> GenDiff
    GenDiff --> UdiffEngine
```

Sources: [internal/diff/diff.go:9-29]()

---

## Traversal and Lookup Utilities

The `fsext` package provides upward directory tree traversal functions to locate project configuration files or boundaries [internal/fsext/lookup.go:1-120]().

| Function | Behavior |
|----------|----------|
| `Lookup()` | Searches upward from a starting directory to the root for multiple targets [internal/fsext/lookup.go:19-51]() |
| `LookupClosest()` | Searches upward and returns the first matching target, bounded by the home directory [internal/fsext/lookup.go:59-83]() |
| `LookupClosestBounded()` | Restricts upward search to a specified `stopDir` boundary [internal/fsext/lookup.go:96-120]() |

Sources: [internal/fsext/lookup.go:1-120]()

---

# Page: Server Mode and Backend

# Server Mode and Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/app/testing.go](internal/app/testing.go)
- [internal/backend/backend.go](internal/backend/backend.go)
- [internal/backend/backend_test.go](internal/backend/backend_test.go)
- [internal/backend/config.go](internal/backend/config.go)
- [internal/backend/events.go](internal/backend/events.go)
- [internal/backend/prompts_test.go](internal/backend/prompts_test.go)
- [internal/backend/reload_test.go](internal/backend/reload_test.go)
- [internal/backend/session.go](internal/backend/session.go)
- [internal/client/config.go](internal/client/config.go)
- [internal/client/config_test.go](internal/client/config_test.go)
- [internal/client/dial_other.go](internal/client/dial_other.go)
- [internal/client/dial_windows.go](internal/client/dial_windows.go)
- [internal/client/proto.go](internal/client/proto.go)
- [internal/cmd/root_other.go](internal/cmd/root_other.go)
- [internal/cmd/root_windows.go](internal/cmd/root_windows.go)
- [internal/cmd/server.go](internal/cmd/server.go)
- [internal/cmd/signals.go](internal/cmd/signals.go)
- [internal/message/content.go](internal/message/content.go)
- [internal/proto/message.go](internal/proto/message.go)
- [internal/proto/proto.go](internal/proto/proto.go)
- [internal/proto/requests.go](internal/proto/requests.go)
- [internal/pubsub/events.go](internal/pubsub/events.go)
- [internal/server/config.go](internal/server/config.go)
- [internal/server/events.go](internal/server/events.go)
- [internal/server/events_filter_test.go](internal/server/events_filter_test.go)
- [internal/server/events_test.go](internal/server/events_test.go)
- [internal/server/net_other.go](internal/server/net_other.go)
- [internal/server/net_windows.go](internal/server/net_windows.go)
- [internal/server/proto.go](internal/server/proto.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/server/socket_test.go](internal/server/socket_test.go)
- [internal/workspace/app_workspace.go](internal/workspace/app_workspace.go)
- [internal/workspace/client_workspace.go](internal/workspace/client_workspace.go)
- [internal/workspace/client_workspace_test.go](internal/workspace/client_workspace_test.go)
- [internal/workspace/workspace.go](internal/workspace/workspace.go)

</details>



Crush supports a client/server architecture that allows a long-running background process to manage multiple workspaces, handle resource-intensive AI agent operations, and provide a centralized API for multiple client interfaces (TUI or CLI) [internal/server/server.go:94-104](). This page documents the server infrastructure, the transport-agnostic `backend.Backend` orchestrator, the `workspace.Workspace` abstractions (`AppWorkspace` and `ClientWorkspace`), the v1 HTTP API, OpenAPI generation, and client-server synchronization protocols.

## Overview

Server mode is enabled by setting environment variables or flags that trigger the server execution path [internal/cmd/server.go](). When active, the `crush` CLI acts as a thin client (`client.Client`) that proxies requests to a local or remote server over Unix domain sockets, Windows named pipes, or TCP [internal/server/server.go:94-104]().

The server encapsulates a `backend.Backend` instance which manages the lifecycle of multiple `backend.Workspace` instances [internal/backend/backend.go:94-143](). Each workspace owns an independent `app.App` runtime with its own configuration, agent coordinator, and database services.

### High-Level Architecture (Natural Language to Code Entity Space)

Title: Server and Backend Architectural Mapping
```mermaid
graph TD
    subgraph ClientSpace["Client Space (UI / CLI)"]
        CLI["crush CLI"]
        TUI["crush TUI"]
        CW["workspace.ClientWorkspace"]
        SDK["client.Client"]
    end

    subgraph ServerSpace["Server Space (internal/server)"]
        SRV["server.Server"]
        MUX["http.ServerMux"]
        V1["server.controllerV1"]
    end

    subgraph BackendSpace["Core Logic (internal/backend)"]
        BE["backend.Backend"]
        AW["backend.Workspace"]
    end

    CLI -- "HTTP/RPC" --> SRV
    TUI -- "Calls method" --> CW
    CW -- "Uses HTTP SDK" --> SDK
    SDK -- "JSON/SSE Request" --> SRV
    SRV --> MUX
    MUX --> V1
    V1 -- "Delegates" --> BE
    BE -- "Manages map" --> AW
    AW -- "Owns instance" --> APP["app.App"]
```

Sources: [internal/server/server.go:94-104](), [internal/workspace/client_workspace.go:43-71](), [internal/backend/backend.go:94-143]()

---

## The Server Command and Lifecycle

The `crush server` command initializes the background process, loads global configurations, and binds to a network listener [internal/cmd/server.go]().

*   **Default Host Address:** `server.DefaultHost()` uses a UID-specific Unix socket on Linux/macOS (e.g., `/tmp/crush-1000.sock`) or a Windows named pipe (`\\.\pipe\crush-1000.sock`) [internal/server/server.go:77-92](). If the path exceeds `maxUnixSocketPathLen` (104 bytes), it falls back to `/tmp/crush-<uid>.sock` [internal/server/server.go:21-25]().
*   **Stale Socket Handling:** On Unix platforms, `server.listen` self-heals from stale socket files by probing with a short dial timeout before binding [internal/server/net_other.go]().
*   **Idle Shutdown Timer:** The backend manages an idle-shutdown timer governed by `DefaultIdleShutdownDelay` (default 60 seconds) [internal/backend/backend.go:66-67](). When the last workspace is released, the timer arms, eventually triggering the server's `ShutdownFunc` if no new workspaces are created [internal/backend/backend.go:78-81](), [internal/server/server.go:133-144]().

Sources: [internal/server/server.go:77-144](), [internal/server/net_other.go](), [internal/backend/backend.go:66-81]()

---

## Backend and Workspace Abstraction

The `backend.Backend` struct is the central orchestrator within the server process [internal/backend/backend.go:94-143](). It manages a thread-safe map of active workspaces using `csync.Map[string, *Workspace]` and indexes them by absolute path [internal/backend/backend.go:94-96]().

### Workspace Management Mechanics
A `backend.Workspace` wraps an active `app.App` instance bound to a filesystem directory.

*   **Path Deduplication:** `backend.Backend` maintains a `pathIndex` map to guarantee that concurrent `CreateWorkspace` requests for identical directories resolve to the same running workspace instance [internal/backend/backend.go:96-100]().
*   **Client Tracking & Creation Hold:** The internal `clientState` struct tracks active Server-Sent Events (SSE) streams per client. Newly created workspaces receive a creation grace period (`DefaultCreateGrace`, 30s) preventing premature teardown before the client connects [internal/backend/backend.go:51-55]().
*   **Detach Grace:** A `DefaultDetachGrace` (10s) allows clients to reconnect after temporary network disconnects without destroying the workspace state [internal/backend/backend.go:76-77]().

### Local vs. Remote Workspaces (`workspace.Workspace`)
The `workspace.Workspace` interface unifies interactions across local and remote boundaries [internal/workspace/workspace.go]().

| Feature | `workspace.AppWorkspace` (Local) | `workspace.ClientWorkspace` (Remote) |
| :--- | :--- | :--- |
| **Implementation Type** | Wraps in-process `app.App` [internal/workspace/app_workspace.go:31-37]() | Proxies operations via `client.Client` SDK [internal/workspace/client_workspace.go:43-71]() |
| **Session Management** | Direct calls to `app.Sessions` [internal/workspace/app_workspace.go:50-68]() | HTTP requests to `/v1/workspaces/{id}/sessions` [internal/workspace/client_workspace.go:138-176]() |
| **Agent Execution** | Direct calls to `app.AgentCoordinator` [internal/workspace/app_workspace.go:113-118]() | HTTP requests to `/v1/workspaces/{id}/agent` [internal/client/proto.go:41-56]() |
| **State Authority** | Authoritative database and memory | Cached `proto.Workspace` snapshot with background sync [internal/workspace/client_workspace.go:43-54]() |

Sources: [internal/backend/backend.go:51-100](), [internal/workspace/app_workspace.go:31-68](), [internal/workspace/client_workspace.go:43-71](), [internal/client/proto.go:41-56]()

### Remote Agent Execution Data Flow

Title: Remote Agent Execution Flow (`ClientWorkspace` to `Backend`)
```mermaid
sequenceDiagram
    participant UI as "TUI Component"
    participant CW as "workspace.ClientWorkspace"
    participant SDK as "client.Client"
    participant V1 as "server.controllerV1"
    participant BE as "backend.Backend"
    participant WS as "backend.Workspace"
    participant AC as "agent.Coordinator"

    UI->>CW: AgentRun(ctx, sessionID, prompt)
    CW->>SDK: SendAgentMessage(ctx, workspaceID, msg)
    SDK->>V1: POST /v1/workspaces/{id}/agent (JSON)
    V1->>BE: GetWorkspace(id)
    BE->>WS: ws.App.AgentCoordinator.Run(...)
    WS->>AC: Run(ctx, sessionID, prompt)
    V1-->>SDK: 202 Accepted
    SDK-->>CW: error (nil)
```

Sources: [internal/backend/backend.go:94-143](), [internal/workspace/client_workspace.go:43-71](), [internal/workspace/app_workspace.go:31-118](), [internal/client/proto.go:41-56]()

---

## HTTP API (v1) and OpenAPI Generation

The server exposes a RESTful API under the `/v1` prefix, implemented by `server.controllerV1` [internal/server/proto.go:16-20]().

### Core API Endpoints

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/v1/health` | GET | Server health check probe [internal/server/proto.go:21-24]() |
| `/v1/version` | GET | Returns build and version information [internal/server/proto.go:26-29]() |
| `/v1/control` | POST | Accepts server control commands (e.g. shutdown) [internal/server/proto.go:31-56]() |
| `/v1/workspaces` | GET/POST | List or create workspaces [internal/server/proto.go:63-94]() |
| `/v1/workspaces/{id}` | GET/DELETE | Retrieve or delete specific workspaces [internal/server/proto.go:69-77](), [internal/server/proto.go:167-178]() |
| `/v1/workspaces/{id}/events` | GET | Server-Sent Events (SSE) stream subscription [internal/client/proto.go:113-130]() |
| `/v1/workspaces/{id}/agent` | POST | Dispatches prompts to the agent coordinator [internal/client/proto.go:41-56]() |
| `/v1/workspaces/{id}/current-session` | POST | Reports calling client's active session [internal/server/proto.go:116-132]() |
| `/v1/clients/{client_id}` | DELETE | Retires a client and releases its workspace claims [internal/server/proto.go:160-165]() |

Sources: [internal/server/proto.go:16-178](), [internal/client/proto.go:41-130]()

### OpenAPI Documentation
*   **Documentation Index:** Served via `handleDocsIndex` at `/v1/docs/` [internal/server/server.go:164]().
*   **OpenAPI Specification:** Served via `handleDocsSpec` at `/v1/docs/openapi.json` [internal/server/server.go:165](), programmatically compiled from controller definitions.

Sources: [internal/server/server.go:164-165]()

### Event Streaming and Multi-Client Synchronization
Real-time updates are streamed via Server-Sent Events on `/v1/workspaces/{id}/events` [internal/client/proto.go:113-130](). The `server.wrapEvent` function translates internal event types (e.g. `message.Message`, `permission.PermissionRequest`) into `pubsub.Payload` JSON envelopes [internal/server/events.go:30-165]().
*   **Run Correlation:** The `proto.RunComplete` event includes a `RunID`, enabling clients in multi-client sessions to correlate terminal events correctly [internal/proto/proto.go:111-118]().
*   **Client Presence:** Clients report their active session via `SetCurrentSession`, allowing the server to scope permission requests and interactive prompts precisely to viewers of that session [internal/server/proto.go:116-132](), [internal/client/proto.go:89-111]().

Sources: [internal/server/events.go:30-165](), [internal/proto/proto.go:111-118](), [internal/server/proto.go:116-132](), [internal/client/proto.go:89-111]()

---

## Workspace Lifecycle and Teardown

Workspace teardown occurs deterministically when client references lapse:

1.  **Detach / Release:** When a client closes its SSE stream or explicitly invokes `RetireClient`, the backend decrements active streams and checks outstanding claims [internal/backend/backend.go:121-135]().
2.  **Teardown Execution:** If active client count reaches zero and grace periods expire, `backend.Workspace` teardown methods execute [internal/backend/backend.go:78-81]().
3.  **App Shutdown:** The workspace triggers its shutdown callback, invoking `app.App.Shutdown()` to cleanly close resources.
4.  **Server Idle Evaluation:** Upon workspace removal, the backend evaluates if it is completely idle, arming the `shutdownTimer` if no workspaces remain [internal/backend/backend.go:112-114]().

Sources: [internal/backend/backend.go:66-143]()

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/agent/.env.sample](internal/agent/.env.sample)
- [internal/agent/agent.go](internal/agent/agent.go)
- [internal/agent/agent_test.go](internal/agent/agent_test.go)
- [internal/agent/common_test.go](internal/agent/common_test.go)
- [internal/agent/coordinator.go](internal/agent/coordinator.go)
- [internal/message/content_test.go](internal/message/content_test.go)
- [internal/ui/model/layout_test.go](internal/ui/model/layout_test.go)
- [internal/ui/model/pills.go](internal/ui/model/pills.go)
- [internal/ui/model/pills_queue_test.go](internal/ui/model/pills_queue_test.go)

</details>



This page covers the agent layer of crush, acting as the bridge between user prompts and LLM providers. It details the separation of responsibilities between the `Coordinator` and `SessionAgent`, how tools extend agent capabilities, how channels and prompts work, sub-agent dispatch, and how sessions are coordinated. For deep technical details, see the child pages:
- [Agent Coordinator](#4.1) — Detail the `Coordinator` interface and implementation: `NewCoordinator`, `Run`/`RunAccepted`, prompt queueing, cancellation, busy-state tracking, `buildAgent`, loop detection, and the `AcceptedRun` dispatch pattern.
- [Provider Integration](#4.2) — Explain how `charm.land/fantasy` `Provider` and `LanguageModel` abstract over OpenAI, Anthropic, Google, Azure, Bedrock, OpenRouter, Vercel, and Hyper; provider init flow; `ProviderConfig` → `fantasy.Provider`; AWS SSO refresh.
- [Model Configuration](#4.3) — Document `SelectedModel` and `SelectedModelType` (large/small), model resolution helpers, `UpdatePreferredModel`, recent models, and per-model parameters (`MaxTokens`, `Temperature`, `ReasoningEffort`, `Think`).
- [Message System](#4.4) — Cover `message.Message` and content parts, how messages flow from user input through agent execution to storage, `message.Service` with debounced writes, and how attachments (files, images) are represented.
- [Streaming and Summarization](#4.5) — Explain how the `SessionAgent` streams partial responses back through events to the UI, and how `Summarize` condenses long histories; auto-summarize threshold logic and prompt templates.
- [Tool Architecture](#4.6) — Describe the `fantasy.AgentTool` interface, registration in `SessionAgentOptions`, tool call dispatch, result formatting, the safe commands list for permission bypass, and hook wrapping via `hookedTool`.
- [Channels and Agent Prompts](#4.7) — Document channel-originated turns (`internal/agent/channel.go`, channelreply, MCP channel events), tool filtering for channels, and the prompt template system (coder/plan/summary templates, `prompt.go`).
- [Sub-Agent Dispatch and Background Agents](#4.8) — Document the agent dispatch subsystem (`agent_dispatch.go`), dispatch status tracking, dispatch model selection, background agents, shared models, `agent_tool`/`agent_send` templates, subagent naming, and how sub-agent progress is surfaced in the chat UI.

---

## Overview

The agent system sits between the user interface and the LLM providers. It receives a prompt and optional file attachments from the TUI or non-interactive CLI, assembles conversation history, dispatches tool calls, streams partial responses back through events, and persists all messages to the database.

The layer is split into two primary roles:

| Role | Interface | Concrete type | File |
|---|---|---|---|
| Session orchestration | `Coordinator` | `coordinator` | [internal/agent/coordinator.go:111-178]() |
| Per-session execution | `SessionAgent` | `sessionAgent` | [internal/agent/agent.go:168-2356]() |

The `Coordinator` owns provider construction, tool assembly, and model resolution. The `SessionAgent` owns the actual LLM streaming loop, queuing, cancellation, and auto-summarization for a single active session [internal/agent/coordinator.go:151-178](), [internal/agent/agent.go:168-180]().

Sources: [internal/agent/coordinator.go:111-178](), [internal/agent/agent.go:168-180]()

---

## Component Relationships

Title: "Coordinator and SessionAgent Architecture"

```mermaid
graph TD
    App["app.App"] --> CoordinatorInterface["agent.Coordinator"]
    CoordinatorInterface --> CoordinatorStruct["agent.coordinator"]
    CoordinatorStruct --> SessionAgentInterface["agent.SessionAgent"]
    SessionAgentInterface --> SessionAgentStruct["agent.sessionAgent"]
    CoordinatorStruct --> BuildAgent["agent.coordinator.buildAgent"]
    BuildAgent --> NewSessionAgent["agent.NewSessionAgent"]
    SessionAgentStruct --> FantasyAgent["fantasy.NewAgent"]
    SessionAgentStruct --> MessageService["message.Service"]
    SessionAgentStruct --> SessionService["session.Service"]
    SessionAgentStruct --> MessageQueue["csync.Map"]
    SessionAgentStruct --> ActiveRequests["csync.Map"]
```

Sources: [internal/agent/coordinator.go:111-178](), [internal/agent/agent.go:168-180]()

---

## Coordinator Subsystem

The `Coordinator` is responsible for orchestrating agent sessions. It manages the lifecycle of `SessionAgent` instances, handles prompt queuing, cancellation, and ensures the correct models and tools are configured for each session [internal/agent/coordinator.go:111-149](). 

For a detailed breakdown of `NewCoordinator`, `Run`/`RunAccepted`, prompt queueing, cancellation, busy-state tracking, loop detection, and the `AcceptedRun` dispatch pattern, see [Agent Coordinator](#4.1).

Sources: [internal/agent/coordinator.go:111-149]()

---

## SessionAgent Subsystem

The `SessionAgent` executes a single agent session, managing conversation history, interacting with the LLM provider, dispatching tool calls, and streaming responses [internal/agent/agent.go:168-180]().

Title: "Execution Flow from Coordinator to Fantasy Agent"

```mermaid
sequenceDiagram
    participant Caller as "app.App / CLI"
    participant C as "agent.coordinator.Run"
    participant SA as "agent.sessionAgent.Run"
    participant FA as "fantasy.Agent.Stream"

    Caller->>C: "Run(ctx, sessionID, prompt, attachments...)"
    C->>C: "UpdateModels(ctx)"
    C->>SA: "currentAgent.Run(ctx, SessionAgentCall{...})"
    SA->>FA: "agent.Stream(ctx, AgentStreamCall{...})"
    FA-->>SA: "streaming callbacks (OnTextDelta, OnToolCall)"
    SA-->>C: "*fantasy.AgentResult, error"
    C-->>Caller: "result, err"
```

Sources: [internal/agent/coordinator.go:111-149](), [internal/agent/agent.go:168-180]()

---

## Provider and Model Integration

The agent system abstracts LLM interactions using the `charm.land/fantasy` library [go.mod:10](). 
- For details on provider initialization across OpenAI, Anthropic, Google, Azure, Bedrock, OpenRouter, Vercel, and Hyper, see [Provider Integration](#4.2).
- For model configuration (`SelectedModel`, `SelectedModelType`, `UpdatePreferredModel`, and per-model parameters like `MaxTokens`, `Temperature`, `ReasoningEffort`, and `Think`), see [Model Configuration](#4.3).

Sources: [internal/agent/coordinator.go:21-58]()

---

## Message System and Streaming

Messages flow from user input through agent execution to SQLite storage via `message.Service` [internal/agent/coordinator.go:147](). 
- For message structures, content parts, and debounced writes, see [Message System](#4.4).
- For UI streaming and auto-summarization threshold logic (`largeContextWindowThreshold`, `largeContextWindowBuffer`, `smallContextWindowRatio`), see [Streaming and Summarization](#4.5).

Sources: [internal/agent/agent.go:56-63](), [internal/agent/coordinator.go:144-178]()

---

## Tool Architecture, Channels, and Sub-Agents

Tools extend agent capabilities, allowing LLMs to interact with the file system, execute shell commands, query language servers, and spawn sub-agents via `AgentTool` [internal/agent/coordinator.go:111-149](). 

- For information on the `fantasy.AgentTool` interface, registration in `SessionAgentOptions`, tool call dispatch, result formatting, safe commands, and hook wrapping via `hookedTool`, see [Tool Architecture](#4.6).
- For channel-originated turns, tool filtering via `filterToolsForChannel`, and prompt templates (`coder`, `plan`, `summary`), see [Channels and Agent Prompts](#4.7).
- For sub-agent execution, dispatch status tracking, background agents, and UI progress surfacing, see [Sub-Agent Dispatch and Background Agents](#4.8).

Title: "Channel Tool Filtering Architecture"

```mermaid
graph TD
    Turn["SessionAgentCall(channel != '')"] --> Filter["agent.filterToolsForChannel"]
    Filter --> Check{"Is MCP Channel Tool?"}
    Check -->|Yes| Match{"Matches Active Channel?"}
    Match -->|Yes| Keep1["Keep Tool"]
    Match -->|No| Drop["Filter Out Tool"]
    Check -->|No| Keep2["Keep Non-MCP Tool"]
```

Sources: [internal/agent/agent.go:149-166]()

---

# Page: Agent Coordinator

# Agent Coordinator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/agent/accepted_run_test.go](internal/agent/accepted_run_test.go)
- [internal/agent/agent.go](internal/agent/agent.go)
- [internal/agent/agentic_fetch_tool.go](internal/agent/agentic_fetch_tool.go)
- [internal/agent/aws_sso_refresh.go](internal/agent/aws_sso_refresh.go)
- [internal/agent/aws_sso_refresh_test.go](internal/agent/aws_sso_refresh_test.go)
- [internal/agent/coordinator.go](internal/agent/coordinator.go)
- [internal/agent/coordinator_test.go](internal/agent/coordinator_test.go)
- [internal/agent/dispatch_cancel_test.go](internal/agent/dispatch_cancel_test.go)
- [internal/agent/event.go](internal/agent/event.go)
- [internal/agent/host_context.go](internal/agent/host_context.go)
- [internal/agent/host_context_test.go](internal/agent/host_context_test.go)
- [internal/agent/interrupted_tool_call_test.go](internal/agent/interrupted_tool_call_test.go)
- [internal/agent/queued_runid_test.go](internal/agent/queued_runid_test.go)
- [internal/agent/report_queue_test.go](internal/agent/report_queue_test.go)
- [internal/agent/run_complete_test.go](internal/agent/run_complete_test.go)
- [internal/agent/shared_models_test.go](internal/agent/shared_models_test.go)
- [internal/backend/agent.go](internal/backend/agent.go)
- [internal/backend/agent_runcomplete_test.go](internal/backend/agent_runcomplete_test.go)
- [internal/backend/agent_test.go](internal/backend/agent_test.go)
- [internal/backend/channels_test.go](internal/backend/channels_test.go)
- [internal/server/agent_cancel_test.go](internal/server/agent_cancel_test.go)
- [internal/server/e2e_agent_test.go](internal/server/e2e_agent_test.go)
- [internal/server/e2e_test.go](internal/server/e2e_test.go)
- [internal/server/endpoints.go](internal/server/endpoints.go)
- [internal/server/sessions_isbusy_test.go](internal/server/sessions_isbusy_test.go)

</details>



The Agent Coordinator is the core orchestration layer for AI agent execution in Crush, acting as the bridge between user prompts, sessions, tools, and LLM providers. This page details the `Coordinator` interface [internal/agent/coordinator.go:111-142](), its production implementation `coordinator` [internal/agent/coordinator.go:144-177](), prompt queueing, cancellation, busy-state tracking, `buildAgent` construction, and `AcceptedRun` dispatch.

---

## Architecture Overview

The agent system partitions responsibilities between the **Coordinator**, which manages session states, model selection, and agent factories, and the **SessionAgent**, which drives the execution loop, message queues, and tool execution.

### Coordinator and SessionAgent Architecture

```mermaid
graph TB
    subgraph "Natural Language Space: Coordinator & Orchestration"
        Coordinator["Coordinator Interface<br/>(internal/agent/coordinator.go:111-142)"]
        SessionAgent["SessionAgent Interface<br/>(internal/agent/agent.go)"]
    end

    subgraph "Code Entity Space: Implementation Structs"
        coordinatorStruct["coordinator struct<br/>(internal/agent/coordinator.go:144-177)"]
        sessionAgentStruct["sessionAgent struct<br/>(internal/agent/agent.go)"]
        NewCoordinator["NewCoordinator()<br/>(internal/agent/coordinator.go)"]
    end

    subgraph "State & Concurrency"
        cfg["cfg: *config.ConfigStore"]
        queues["messageQueue: *csync.Map"]
        locks["dispatchMu, activeRequests,<br/>acceptedRuns, cancelMark"]
    end

    Coordinator --> coordinatorStruct
    SessionAgent --> sessionAgentStruct
    coordinatorStruct --> NewCoordinator
    coordinatorStruct --> cfg
    sessionAgentStruct --> queues
    sessionAgentStruct --> locks
```

**Sources:**
- [internal/agent/coordinator.go:111-177]()
- [internal/agent/agent.go:1-165]()

---

## Coordinator Interface and Implementation

The `Coordinator` interface defines the high-level contract used by the application, backend, and server layers to interact with agents.

### Coordinator Methods

| Method | Purpose & Code Entity |
|--------|-----------------------|
| `SetMainAgent(agentName string)` | Switches the active primary agent [internal/agent/coordinator.go:112](). |
| `Run(ctx, sessionID, prompt, attachments)` | Executes a synchronous or enqueued user prompt turn [internal/agent/coordinator.go:113](). |
| `RunAccepted(ctx, accept, sessionID, prompt, attachments)` | Dispatches a pre-accepted run on the fire-and-forget path [internal/agent/coordinator.go:121](). |
| `BeginAccepted(sessionID)` | Reserves an accepted state, returning an `AcceptedRun` handle [internal/agent/coordinator.go:122](). |
| `Cancel(sessionID)` | Cancels active requests for a specific session [internal/agent/coordinator.go:123](). |
| `CancelAll()` | Cancels all active requests managed by the coordinator [internal/agent/coordinator.go:124](). |
| `IsSessionBusy(sessionID)` | Probes whether a specific session is currently processing a turn [internal/agent/coordinator.go:125](). |
| `IsBusy()` | Probes whether any session is active [internal/agent/coordinator.go:126](). |
| `ListSettledMessages(ctx, sessionID)` | Reads a session transcript, settling orphan tool calls [internal/agent/coordinator.go:129](). |
| `QueuedPrompts(sessionID)` / `QueuedPromptsList(sessionID)` / `ClearQueue(sessionID)` | Queue introspection and clearing [internal/agent/coordinator.go:130-132](). |
| `Summarize(ctx, sessionID)` | Triggers conversation summarization [internal/agent/coordinator.go:134](). |
| `Model()` / `UpdateModels(ctx)` | Inspects or reloads model configurations [internal/agent/coordinator.go:135-136](). |
| `GenerateTitle(ctx, sessionID, prompt)` | Asynchronously generates a session title [internal/agent/coordinator.go:137](). |

**Sources:** [internal/agent/coordinator.go:111-142]()

---

## Agent Building and Readiness Gating (`buildAgent`)

The `NewCoordinator` constructor initializes the `coordinator` struct, discovers available skills, and sets up the primary coder agent.

### Initialization & Readiness Data Flow

```mermaid
sequenceDiagram
    participant App as "app.New()"
    participant NC as "agent.NewCoordinator()"
    participant BA as "coordinator.buildAgent()"
    participant WG as "readyWg (errgroup.Group)"

    App->>NC: NewCoordinator(ctx, opts)
    NC->>NC: Discover Skills (*skills.Manager)
    NC->>BA: buildAgent(ctx, prompt, agentCfg, false)
    BA->>WG: go func() build systemPrompt
    BA->>WG: go func() buildTools(ctx, agent)
    Note over BA,WG: Detached via context.WithoutCancel
    BA-->>NC: SessionAgent
    NC-->>App: Coordinator
```

**Sources:**
- [internal/agent/coordinator.go:144-177]()

The `buildAgent` method constructs `SessionAgent` instances. It uses an `errgroup.Group` (`readyWg`) to initialize the system prompt and toolsets asynchronously. To prevent caller context cancellations (such as HTTP request terminations in server mode) from poisoning background readiness goroutines, initialization work is detached using `context.WithoutCancel`. Furthermore, interactive runs bypass MCP initialization blocks so that slow stdio servers do not freeze the TUI.

**Sources:**
- [internal/agent/coordinator.go:144-177]()

---

## Prompt Queueing, Cancellation, and Busy-State Tracking

The `sessionAgent` struct manages concurrency, queueing, and cancellation through thread-safe `csync` primitives [internal/agent/agent.go:1-165]().

### SessionAgent Concurrency Fields

| Field | Type | Role |
|-------|------|------|
| `messageQueue` | `*csync.Map[string, []SessionAgentCall]` | Queues incoming prompts when a session is busy [internal/agent/agent.go]() |
| `activeRequests` | `*csync.Map[string, *activeCancel]` | Tracks active runs for cancellation with unique pointer identities |
| `dispatchMu` | `*csync.Map[string, *sync.Mutex]` | Serializes the accepted-run transition check |
| `acceptedRuns` | `*csync.Map[string, int]` | Tracks dispatched-but-not-yet-active runs |
| `cancelMark` | `*csync.Map[string, uint64]` | Records high-water cancel sequences for drop validation |

**Sources:** [internal/agent/agent.go:1-165]()

---

## AcceptedRun Dispatch Pattern

When clients initiate a run via the fire-and-forget or server API paths (`backend.SendMessage`), an `AcceptedRun` reservation handle is generated [internal/backend/agent.go:31-62]().

1. **Reservation**: `BeginAccepted(sessionID)` allocates an entry in `acceptedRuns` [internal/agent/coordinator.go:122]().
2. **Dispatch**: `RunAccepted(ctx, accept, sessionID, prompt, ...)` invokes the execution path [internal/backend/agent.go:88-104]().
3. **Consumption**: Under `dispatchMu`, the `AcceptedRun` is consumed. If a `cancelMark` indicates a cancellation occurred prior to activation, the run is dropped immediately.

**Sources:**
- [internal/agent/coordinator.go:111-142]()
- [internal/backend/agent.go:31-104]()

---

## Sub-Agents and Tool Integration

The coordinator enables agents to spawn sub-sessions via recursive `AgentTool` invocations [internal/agent/coordinator_test.go:96-124](). Sub-agents inherit tool restrictions or custom prompt configurations while reporting usage costs and message results back to the parent session.

**Sources:**
- [internal/agent/coordinator_test.go:96-124]()

---

## Loop Detection

To prevent infinite tool-calling loops, the agent system computes interaction signatures over recent step windows.

```mermaid
graph TD
    StepInput["Tool Call & Output"] --> Sig["getToolInteractionSignature()"]
    Sig --> Hash["SHA-256 Hash of Name + Input + Output"]
    Hash --> Check["hasRepeatedToolCalls(steps, window, max)"]
    Check -->|"Exceeds Threshold"| Halt["Abort / Return Error"]
```

**Sources:** [internal/agent/loop_detection.go]()

- **`hasRepeatedToolCalls`**: Checks sliding windows of recent conversation steps.
- **`getToolInteractionSignature`**: Produces a SHA-256 digest of the tool name, input arguments, and result string to identify repeating execution loops.

**Sources:** [internal/agent/loop_detection.go]()

---

# Page: Provider Integration

# Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/accepted_run_test.go](internal/agent/accepted_run_test.go)
- [internal/agent/aws_sso_refresh.go](internal/agent/aws_sso_refresh.go)
- [internal/agent/aws_sso_refresh_test.go](internal/agent/aws_sso_refresh_test.go)
- [internal/agent/channelreply.go](internal/agent/channelreply.go)
- [internal/agent/channelreply_test.go](internal/agent/channelreply_test.go)
- [internal/agent/dispatch_cancel_test.go](internal/agent/dispatch_cancel_test.go)
- [internal/agent/event.go](internal/agent/event.go)
- [internal/agent/finish_reason_test.go](internal/agent/finish_reason_test.go)
- [internal/agent/hyper/provider.go](internal/agent/hyper/provider.go)
- [internal/agent/hyper/provider.json](internal/agent/hyper/provider.json)
- [internal/agent/interrupted_tool_call_test.go](internal/agent/interrupted_tool_call_test.go)
- [internal/agent/queued_runid_test.go](internal/agent/queued_runid_test.go)
- [internal/agent/report_queue_test.go](internal/agent/report_queue_test.go)
- [internal/agent/run_complete_test.go](internal/agent/run_complete_test.go)
- [internal/cmd/update_providers.go](internal/cmd/update_providers.go)
- [internal/config/catwalk.go](internal/config/catwalk.go)
- [internal/config/catwalk_test.go](internal/config/catwalk_test.go)
- [internal/config/hyper.go](internal/config/hyper.go)
- [internal/config/hyper_test.go](internal/config/hyper_test.go)
- [internal/config/provider.go](internal/config/provider.go)
- [internal/config/provider_empty_test.go](internal/config/provider_empty_test.go)
- [internal/config/provider_test.go](internal/config/provider_test.go)
- [internal/ui/chat/banner_spacing_test.go](internal/ui/chat/banner_spacing_test.go)
- [internal/ui/chat/truncation_render_test.go](internal/ui/chat/truncation_render_test.go)

</details>



This page covers how Crush routes LLM requests through the `charm.land/fantasy` abstraction library, how `config.ProviderConfig` entries are mapped to live provider connections via builder functions, how the Catwalk model registry supplies provider/model metadata, and how specialized integrations like Charm Hyper and AWS SSO token refreshes are handled. For general user-facing configuration, see [Provider Setup](#2.4). For how selected models are resolved, see [Model Configuration](#4.3).

---

## 1. Abstraction Layers

Two core libraries handle provider and model abstraction:

| Library | Module Path | Role |
|---------|-------------|------|
| **Catwalk** | `charm.land/catwalk/pkg/catwalk` | Model registry providing provider/model descriptors, pricing data, context windows, and capability flags. |
| **Fantasy** | `charm.land/fantasy` | Provider abstraction providing uniform `fantasy.Provider` and `fantasy.LanguageModel` interfaces across diverse LLM backends. |

The coordinator bridges these two layers by reading configuration, instantiating `fantasy.Provider` connections, and binding them with Catwalk metadata into agent execution models.

Sources: [internal/config/provider.go:17-18](), [internal/agent/hyper/provider.go:4]()

---

## 2. ProviderConfig to fantasy.Provider Mapping

The `config.ProviderConfig` struct defines user-configured options for each provider, such as credentials, endpoints, custom headers, and type specifiers. During initialization, provider builder functions dispatch on `ProviderConfig.Type` to instantiate the corresponding `fantasy.Provider` implementation.

| `ProviderConfig.Type` | Fantasy Provider Package / Target |
|-----------------------|---------------------------------|
| `anthropic` | `charm.land/fantasy/providers/anthropic` |
| `openai` | `charm.land/fantasy/providers/openai` |
| `openrouter` | `charm.land/fantasy/providers/openrouter` |
| `vercel` | `charm.land/fantasy/providers/vercel` |
| `azure` | `charm.land/fantasy/providers/azure` |
| `bedrock` | `charm.land/fantasy/providers/bedrock` |
| `google` / `google-vertex` | `charm.land/fantasy/providers/google` |
| `openaicompat` | `charm.land/fantasy/providers/openaicompat` |
| `hyper` | `github.com/charmbracelet/crush/internal/agent/hyper` |

Title: Provider Type to Code Entity Mapping
```mermaid
flowchart LR
    cfg["config.ProviderConfig"] --> typeField["Type: catwalk.Type"]
    typeField --> dispatcher["buildProvider()"]
    dispatcher -->|"anthropic"| pAnthropic["providers/anthropic"]
    dispatcher -->|"openai"| pOpenAI["providers/openai"]
    dispatcher -->|"hyper"| pHyper["internal/agent/hyper"]
    dispatcher -->|"bedrock"| pBedrock["providers/bedrock"]
    pAnthropic --> fProvider["fantasy.Provider"]
    pOpenAI --> fProvider
    pHyper --> fProvider
    pBedrock --> fProvider
    fProvider --> fModel["fantasy.LanguageModel"]
```
Sources: [internal/config/load.go:1-196](), [internal/agent/hyper/provider.go:1-20]()

---

## 3. Provider Initialization Flow

Configuration loading (`config.Load`) invokes `configureProviders` to resolve environment variables, apply defaults, and validate endpoints. The `LoadProviders` function governs provider catalog synchronization with timeout controls and synchronization state [internal/config/provider.go:169-196]().

Title: Config Load and Provider Setup Sequence
```mermaid
sequenceDiagram
    participant load as "config.Load()"
    participant store as "config.ConfigStore"
    participant prov as "config.LoadProviders()"
    participant cfg as "config.Config"

    load->>store: "NewShellVariableResolver()"
    load->>prov: "LoadProviders(ctx, cfg, refresher)"
    prov-->>load: "[]catwalk.Provider catalog"
    load->>cfg: "applyEnv(valueResolver)"
    load->>cfg: "configureProviders(ctx, store, env, resolver)"
    cfg-->>store: "Initialized Providers & Models"
```
Sources: [internal/config/load.go:108-155](), [internal/config/provider.go:166-196]()

---

## 4. AWS SSO Refresh Handling

For AWS Bedrock integrations where credentials expire, `ProviderConfig` supports authentication refresh commands (`AWSAuthRefresh`) [internal/agent/aws_sso_refresh.go:45-71](). When the Bedrock provider returns a credential expiration or authentication error, the agent coordinator invokes `refreshAWSCredentials` to execute the login command and rebuild the underlying model instances.

Key functions and data flows in the AWS SSO subsystem:
- `refreshAWSCredentials(ctx, providerCfg)`: Coordinates single-flight execution across parallel subagents using `c.awsRefresh.DoChan(...)` [internal/agent/aws_sso_refresh.go:45-71]().
- `loginAWS(providerCfg)`: Publishes initial notification status, executes the command via `runAWSAuthRefresh`, and invokes `c.rebuildModels` on success [internal/agent/aws_sso_refresh.go:76-108]().
- `runAWSAuthRefresh(ctx, providerCfg)`: Spawns the shell process (`sh -c`), captures stdout/stderr through concurrent scanners, and extracts verification URLs matching `https://[^\s]+` via `extractAWSSSOURL` [internal/agent/aws_sso_refresh.go:113-176]().

The notification types managed during AWS SSO authentication are defined in `internal/agent/notify/notify.go`:
- **`TypeAWSSSOAuth`**: Indicates that AWS SSO credentials have expired and the coordinator is executing the refresh command or surfacing the verification URL [internal/agent/aws_sso_refresh.go:82-86]() & [internal/agent/aws_sso_refresh.go:147-152]().
- **`TypeAWSSSOAuthResult`**: Carries the result of the credential refresh command (empty on success, or error text on failure) [internal/agent/aws_sso_refresh.go:93-97]().

Sources: [internal/agent/aws_sso_refresh.go:1-176]()

---

## 5. Special Cases: Charm Hyper Integration

The `hyper` provider type utilizes the `internal/agent/hyper` package to proxy requests to the Hyper API [internal/agent/hyper/provider.go:1-3](). 

- **Embedded Definitions**: The package embeds `provider.json` containing default model definitions (such as `prism`, `prism-flash`, `deepseek-v4.1-flash-1017`) and cost structures [internal/agent/hyper/provider.json:1-62](), [internal/agent/hyper/provider.go:24-25]().
- **Prism Routing Headers**: Hyper models return routing metadata through headers and trailers such as `X-Prism-Model-Id`, `X-Prism-Hypercredit-Savings`, and `X-Prism-Dollar-Savings` [internal/agent/hyper/provider.go:55-71]().
- **Header Propagation**: `HeaderFunc` copies these router headers into the `openai.ProviderMetadata` structure so turns report which routed model answered [internal/agent/hyper/provider.go:88-97]().
- **Credit Balance Checking**: `FetchCredits` queries the `/v1/credits` endpoint using an HTTP client with a 10-second timeout to track remaining hypercredit balances [internal/agent/hyper/provider.go:148-186]().

Sources: [internal/agent/hyper/provider.go:1-186](), [internal/agent/hyper/provider.json:1-277]()

---

## 6. Catwalk Model Registry and Caching

The Catwalk registry caches provider lists on disk via `config.LoadProviders` and `catwalkSync` [internal/config/load.go:108-119](), [internal/config/provider.go:36-73](). 

Title: Catwalk Provider Sync and Fallback Chain
```mermaid
flowchart TD
    startNode["config.LoadProviders()"] --> autoCheck{"DisableProviderAutoUpdate?"}
    autoCheck -->|"true"| embeddedAll["embedded.GetAll()"]
    autoCheck -->|"false"| syncGet["catwalkSync.Get(ctx)"]
    syncGet --> modifiedCheck{"ErrNotModified?"}
    modifiedCheck -->|"yes"| cacheGet["cache.Get() from providers.json"]
    modifiedCheck -->|"no"| remoteGet["catwalkClient.GetProviders()"]
    remoteGet --> emptyCheck{"empty result?"}
    emptyCheck -->|"yes"| embeddedFallback["embedded.GetAll() fallback"]
    emptyCheck -->|"no"| cacheStore["cache.Store() to providers.json"]
    cacheGet --> resultList["[]catwalk.Provider"]
    cacheStore --> resultList
    embeddedFallback --> resultList
    embeddedAll --> resultList
```
Sources: [internal/config/load.go:108-119](), [internal/config/provider.go:36-73]()

---

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/usage_fallback.go](internal/agent/usage_fallback.go)
- [internal/agent/usage_fallback_test.go](internal/agent/usage_fallback_test.go)
- [internal/config/config.go](internal/config/config.go)
- [internal/config/load.go](internal/config/load.go)
- [internal/config/load_test.go](internal/config/load_test.go)
- [internal/config/shellconfig_hook_test.go](internal/config/shellconfig_hook_test.go)
- [internal/config/shellconfig_lsp_test.go](internal/config/shellconfig_lsp_test.go)
- [internal/config/shellconfig_mcp_test.go](internal/config/shellconfig_mcp_test.go)
- [internal/config/shellconfig_provider_test.go](internal/config/shellconfig_provider_test.go)
- [internal/config/store.go](internal/config/store.go)
- [internal/config/store_test.go](internal/config/store_test.go)
- [internal/shellconfig/flags.go](internal/shellconfig/flags.go)
- [internal/shellconfig/model.go](internal/shellconfig/model.go)
- [internal/shellconfig/model_test.go](internal/shellconfig/model_test.go)
- [internal/ui/common/elements_test.go](internal/ui/common/elements_test.go)
- [schema.json](schema.json)

</details>



## Purpose and Scope

This page documents the configuration mechanisms for AI models within `crush`, specifically covering `SelectedModel`, `SelectedModelType`, runtime model resolution helpers, persistence flows via `ConfigStore`, per-model generation parameters, and shell-based model commands.

For provider setup and client initialization, see the provider configuration documentation. For agent execution logic, see the agent coordinator documentation.

Sources: [internal/config/config.go:49-91](), [internal/shellconfig/model.go:33-52]()

## Model Configuration Structure

Crush maintains active model selections categorized by operational scale: a `"large"` model for complex reasoning and a `"small"` model for lightweight tasks. These selections are tracked within the `Config.Models` map using `SelectedModelType` keys [internal/config/config.go:49-91]().

### Diagram: Model Configuration Hierarchy
```mermaid
graph TB
    subgraph "config package"
        Config["config.Config"]
        Models["Models map[SelectedModelType]SelectedModel"]
        SelectedModelTypeLarge["SelectedModelTypeLarge = 'large'"]
        SelectedModelTypeSmall["SelectedModelTypeSmall = 'small'"]
        SelectedModelStruct["config.SelectedModel"]
    end
    Config --> Models
    Models --> SelectedModelTypeLarge
    Models --> SelectedModelTypeSmall
    SelectedModelTypeLarge --> SelectedModelStruct
    SelectedModelTypeSmall --> SelectedModelStruct
```
Sources: [internal/config/config.go:49-91]()

### Selected Model Data Structure

Each `SelectedModel` instance contains provider identification metadata and optional generation overrides [internal/config/config.go:67-91]():

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `Model` | `string` | Model identifier used by provider APIs | `"gpt-4o"`, `"claude-3-5-sonnet-20241022"` |
| `Provider` | `string` | Provider key matching the providers map | `"openai"`, `"anthropic"` |
| `ReasoningEffort` | `string` | OpenAI reasoning depth parameter | `"low"`, `"medium"`, `"high"` |
| `Think` | `bool` | Enables Anthropic extended thinking mode | `true` |
| `MaxTokens` | `int64` | Output token limit override | `4096` |
| `Temperature` | `*float64` | Sampling temperature | `0.7` |
| `TopP` | `*float64` | Top-p (nucleus) sampling parameter | `0.9` |
| `TopK` | `*int64` | Top-k sampling parameter | `40` |
| `FrequencyPenalty` | `*float64` | Frequency penalty to reduce repetition | `0.2` |
| `PresencePenalty` | `*float64` | Presence penalty to increase topic diversity | `0.1` |
| `ProviderOptions` | `map[string]any` | Additional vendor-specific options | `{"routing":{"tier":"fast"}}` |

Sources: [internal/config/config.go:67-91]()

## Per-Model Generation Parameters

Per-model parameters allow overriding default behaviors per selected model instance [internal/config/config.go:67-91](). Pointer types (`*float64`, `*int64`) are used to differentiate explicit user configurations from zero values. Convenience fields like `ReasoningEffort` and `Think` map directly to vendor-specific reasoning capabilities.

Sources: [internal/config/config.go:67-91]()

## Model Types and Agent Assignment

Model types separate operational profiles into distinct execution tiers [internal/config/config.go:49-65]():

- **Large Model (`SelectedModelTypeLarge`)**: Utilized by complex reasoning workflows and the coder agent (`AgentCoder`) [internal/config/config.go:57](), [internal/config/config.go:62]().
- **Small Model (`SelectedModelTypeSmall`)**: Utilized by quick inspection and task agents (`AgentTask`) [internal/config/config.go:58](), [internal/config/config.go:64]().

### Diagram: Model Type to Agent Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        Complex["Complex Reasoning & Coder Workflows"]
        Quick["Lightweight Tasks & Quick Inspection"]
    end
    subgraph "Code Entity Space"
        AgentCoder["config.AgentCoder ('coder')"]
        AgentTask["config.AgentTask ('task')"]
        Large["config.SelectedModelTypeLarge"]
        Small["config.SelectedModelTypeSmall"]
    end
    Complex --> AgentCoder
    Quick --> AgentTask
    AgentCoder --> Large
    AgentTask --> Small
```
Sources: [internal/config/config.go:49-65]()

## Shell Configuration and CLI Management

Model parameters and selections can also be managed programmatically via the `shellconfig` package using builtins such as `model add`, `model remove`, `model large`, and `model small` [internal/shellconfig/model.go:33-52](). 

The `handleModel` function processes these commands, utilizing flag specifications like `modelAddFlags` and `modelSelectFlags` to update configuration sections dynamically [internal/shellconfig/model.go:33-174]().

Sources: [internal/shellconfig/model.go:33-174]()

## Persistence and Runtime Overrides

Active model choices can be modified at runtime. Mutators update the in-memory state and persist updates through the `ConfigStore` mechanism [internal/config/store.go:60-116](). Session-specific model overrides are held in `RuntimeOverrides` so that selections made during a session outrank shared configuration files [internal/config/store.go:60-75]().

Sources: [internal/config/store.go:60-116]()

---

# Page: Message System

# Message System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/app/testing.go](internal/app/testing.go)
- [internal/backend/session.go](internal/backend/session.go)
- [internal/client/proto.go](internal/client/proto.go)
- [internal/db/db.go](internal/db/db.go)
- [internal/db/messages.sql.go](internal/db/messages.sql.go)
- [internal/db/models.go](internal/db/models.go)
- [internal/db/querier.go](internal/db/querier.go)
- [internal/db/sessions.sql.go](internal/db/sessions.sql.go)
- [internal/db/sql/messages.sql](internal/db/sql/messages.sql)
- [internal/db/sql/sessions.sql](internal/db/sql/sessions.sql)
- [internal/message/content.go](internal/message/content.go)
- [internal/message/message.go](internal/message/message.go)
- [internal/message/parts_json_test.go](internal/message/parts_json_test.go)
- [internal/proto/message.go](internal/proto/message.go)
- [internal/proto/proto.go](internal/proto/proto.go)
- [internal/pubsub/events.go](internal/pubsub/events.go)
- [internal/server/events.go](internal/server/events.go)
- [internal/server/proto.go](internal/server/proto.go)
- [internal/session/session.go](internal/session/session.go)
- [internal/ui/attachments/attachments.go](internal/ui/attachments/attachments.go)
- [internal/ui/attachments/attachments_test.go](internal/ui/attachments/attachments_test.go)
- [internal/ui/chat/prefix_cache_test.go](internal/ui/chat/prefix_cache_test.go)
- [internal/ui/chat/version_bump_test.go](internal/ui/chat/version_bump_test.go)
- [internal/ui/model/attachments_mouse_test.go](internal/ui/model/attachments_mouse_test.go)
- [internal/ui/model/textarea_selection_test.go](internal/ui/model/textarea_selection_test.go)
- [internal/workspace/app_workspace.go](internal/workspace/app_workspace.go)
- [internal/workspace/client_workspace.go](internal/workspace/client_workspace.go)
- [internal/workspace/workspace.go](internal/workspace/workspace.go)

</details>



This page covers the `message` package data model (`internal/message/content.go`), persistence via `message.Service` with debounced writes (`internal/message/message.go`), how messages flow from user input through agent execution to SQLite storage (`internal/db/sql/messages.sql`), and how attachments are handled. For information about session lifecycle and summarization triggers, see [3.5 Session Management](). For how messages are rendered in the TUI chat view, see [5.3 Message Rendering]().

---

## Overview

The message system is the shared data layer between the agent execution engine and the TUI. Every exchange — user input, assistant text, reasoning tokens, tool invocations, and tool results — is represented as a `message.Message` persisted via `message.Service`. The TUI reads these records to reconstruct the visible chat, and the agent reads them to rebuild LLM context on every turn.

Sources: [internal/message/content.go:171-192](), [internal/message/message.go:46-72]()

---

## Core Data Types

### `message.Message`

A single `Message` record owns a list of `ContentPart` values that together describe one logical turn in a conversation. Key fields defined in `internal/message/content.go`:

| Field | Type | Description |
|---|---|---|
| `ID` | `string` | Stable UUID for this message [internal/message/content.go:172]() |
| `SessionID` | `string` | Parent session identifier [internal/message/content.go:174]() |
| `Role` | `MessageRole` | `User`, `Assistant`, `System`, or `Tool` [internal/message/content.go:171]() |
| `Parts` | `[]ContentPart` | Ordered payload parts [internal/message/content.go:175]() |
| `Model` | `string` | Model ID used to generate (assistant only) [internal/message/content.go:176]() |
| `Provider` | `string` | Provider ID (e.g. `anthropic`) [internal/message/content.go:177]() |
| `IsSummaryMessage` | `bool` | True for auto-summarization output [internal/message/content.go:180]() |
| `PrismModelID` | `string` | Actual model serving the turn via Hyper Prism [internal/message/content.go:184]() |
| `PrismModelName` | `string` | Human-readable Prism router model name [internal/message/content.go:185]() |
| `PrismHypercreditSavings` | `*float64` | Hypercredit savings via Prism [internal/message/content.go:190]() |
| `PrismDollarSavings` | `*float64` | Dollar savings via Prism [internal/message/content.go:191]() |

Key accessor methods on `Message` [internal/message/content.go:194-264]():

| Method | Returns | Purpose |
|---|---|---|
| `Content()` | `TextContent` | Primary text body [internal/message/content.go:194-201]() |
| `ReasoningContent()` | `ReasoningContent` | Thinking/reasoning tokens [internal/message/content.go:203-210]() |
| `ToolCalls()` | `[]ToolCall` | Tool calls emitted by this message [internal/message/content.go:232-239]() |
| `ToolResults()` | `[]ToolResult` | Tool result payloads (role=Tool only) [internal/message/content.go:241-248]() |
| `BinaryContent()` | `[]BinaryContent` | Attached file/binary data [internal/message/content.go:222-230]() |
| `FinishPart()` | `*Finish` | Completion metadata [internal/message/content.go:261-268]() |
| `FinishReason()` | `FinishReason` | Enum describing how generation ended [internal/message/content.go:270-277]() |
| `IsFinished()` | `bool` | Whether a `Finish` part exists [internal/message/content.go:252-259]() |

Sources: [internal/message/content.go:171-277]()

---

### `ContentPart` implementations

Title: Message Content Architecture

```mermaid
classDiagram
    direction LR
    class ContentPartInterface["message.ContentPart"] {
        <<interface>>
        +isPart()
    }
    class TextContentNode["message.TextContent"] {
        +Text string
        +Hidden bool
    }
    class BinaryContentNode["message.BinaryContent"] {
        +Path string
        +MIMEType string
        +Data []byte
    }
    class ImageURLContentNode["message.ImageURLContent"] {
        +URL string
        +Detail string
    }
    class ToolCallNode["message.ToolCall"] {
        +ID string
        +Name string
        +Input string
        +ProviderExecuted bool
        +Finished bool
    }
    class ToolResultNode["message.ToolResult"] {
        +ToolCallID string
        +Name string
        +Content string
        +Data string
        +MIMEType string
        +Metadata string
        +IsError bool
    }
    class FinishNode["message.Finish"] {
        +Reason FinishReason
        +Time int64
        +Message string
        +Details string
    }
    class ReasoningContentNode["message.ReasoningContent"] {
        +Thinking string
        +Signature string
        +StartedAt int64
        +FinishedAt int64
    }
    class ShellCommandNode["message.ShellCommand"] {
        +Command string
        +Output string
        +ExitCode int
    }
    ContentPartInterface <|-- TextContentNode
    ContentPartInterface <|-- BinaryContentNode
    ContentPartInterface <|-- ImageURLContentNode
    ContentPartInterface <|-- ToolCallNode
    ContentPartInterface <|-- ToolResultNode
    ContentPartInterface <|-- FinishNode
    ContentPartInterface <|-- ReasoningContentNode
    ContentPartInterface <|-- ShellCommandNode
```

Sources: [internal/message/content.go:51-148]()

---

### `FinishReason` enum

Defined in `internal/message/content.go:33-49`:

| Constant | Cause |
|---|---|
| `FinishReasonEndTurn` | Model stopped naturally [internal/message/content.go:36]() |
| `FinishReasonMaxTokens` | Output token limit reached [internal/message/content.go:37]() |
| `FinishReasonToolUse` | Step ended with tool calls [internal/message/content.go:38]() |
| `FinishReasonCanceled` | User canceled [internal/message/content.go:39]() |
| `FinishReasonError` | Provider or system error [internal/message/content.go:40]() |
| `FinishReasonContentFilter` | Safety/refusal stop [internal/message/content.go:45]() |

Sources: [internal/message/content.go:33-49]()

---

## `message.Service` and Debounced Writes

`message.Service` is the public persistence interface for all message operations (`internal/message/message.go`). It is backed by SQLite via the `db` package and `sqlc` generated queries (`internal/db/sql/messages.sql`).

`message.NewService(q)` constructs a service from a `db.Querier` [internal/message/message.go:153-164](). It embeds a `pubsub.Broker` to publish lifecycle events (`CreatedEvent`, `UpdatedEvent`, `DeletedEvent`) to notify the UI and other subscribers [internal/message/message.go:133, 155, 187]().

### Buffering and Consistency
The service implements eventually consistent updates to optimize performance during high-frequency token streaming:
- **Debouncing**: `Update` accepts state into an in-memory buffer (`pendingState`) and writes to SQLite on a debounce tick (default `33 * time.Millisecond`) [internal/message/message.go:21, 78-106, 138]().
- **Terminal Flush**: Structural changes like finishing a message, adding/finishing a tool call, or ending reasoning bypass the debounce window and flush synchronously [internal/message/message.go:37-39]() (tested in `TestUpdate_TerminalUpdatesFlushSynchronously` [internal/message/message_test.go:139-171]() and `TestUpdate_ToolCallStructuralChangeFlushes` [internal/message/message_test.go:173-197]()).
- **Explicit Flush**: Callers that need strict ordering (such as tests or session switches) must use `Flush` or `FlushAll` before reading via `Get` or `List` [internal/message/message.go:41-45, 61-71]().

Sources: [internal/message/message.go:21-72](), [internal/message/message.go:132-164](), [internal/message/message_test.go:95-220]()

---

## Message Flow

Title: Message Storage and Debounce Flow

```mermaid
sequenceDiagram
    participant UI as "internal/ui/model/history.go"
    participant MS as "message.Service"
    participant DB as "db.Querier"

    UI->>MS: "Create(ctx, sessionID, CreateMessageParams{Role: User})"
    MS->>DB: "CreateMessage(ctx, db.CreateMessageParams{...})"
    MS->>MS: "Update(ctx, message)"
    Note over MS: "Debounce Buffering (33ms)"
    MS-->>MS: "Flush (debounce tick or terminal)"
    MS->>DB: "UpdateMessage(ctx, db.UpdateMessageParams{...})"
    MS->>UI: "Publish(pubsub.UpdatedEvent, message)"
```

Sources: [internal/message/message.go:46-72](), [internal/message/message.go:166-192](), [internal/db/messages.sql.go:13-68]()

---

## Attachment and Media Handling

Attachments and tool outputs are processed based on their MIME type and the capabilities of the target model.

- **Text normalization**: Text content is normalized via `stringext.NormalizeSpace`, which converts Windows line endings (`\r\n`) to Unix line endings (`\n`), normalizes tabs, and trims trailing/leading newlines while preserving indentation [internal/stringext/string.go:15-25]().
- **Binary/Media attachments**: Represented as `BinaryContent` in the message store [internal/message/content.go:93-97](). These can be converted to base64 strings or data URIs depending on the provider (e.g., OpenAI vs Anthropic) [internal/message/content.go:99-105]().
- **Media Substitution**: If image data cannot be decoded during session replay, a placeholder `[Image data could not be loaded]` (`mediaLoadFailedPlaceholder`) is substituted [internal/message/content.go:29-31]().

Sources: [internal/message/content.go:29-107](), [internal/stringext/string.go:15-25](), [internal/ui/attachments/attachments.go:37-118]()

---

## Prompt History

The TUI implements history navigation by querying user messages via `message.Service` and Workspace helpers.

- `ListUserMessages(ctx, sessionID)`: Loads user messages for the active session [internal/message/message.go:55]().
- `ListAllUserMessages(ctx)`: Loads user messages across all sessions when no session is open [internal/message/message.go:56]().

The persistence layer relies on `ListUserMessagesBySession` and `ListAllUserMessages` queries backed by the `idx_messages_role_created_at` SQLite index to efficiently fetch records ordered by creation time [internal/db/messages.sql.go:148-194, 241-260](), [internal/db/migrations/20260912000000_add_messages_role_index.sql:1-12]().

Sources: [internal/message/message.go:55-56](), [internal/db/messages.sql.go:148-194](), [internal/db/migrations/20260912000000_add_messages_role_index.sql:1-12]()

---

# Page: Streaming and Summarization

# Streaming and Summarization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/agent/agent.go](internal/agent/agent.go)
- [internal/agent/coordinator.go](internal/agent/coordinator.go)
- [internal/agent/templates/summary.md](internal/agent/templates/summary.md)
- [internal/agent/tools/edit.md](internal/agent/tools/edit.md)
- [internal/agent/tools/edit_whitespace.go](internal/agent/tools/edit_whitespace.go)
- [internal/agent/tools/edit_whitespace_test.go](internal/agent/tools/edit_whitespace_test.go)
- [internal/agent/tools/multiedit.md](internal/agent/tools/multiedit.md)
- [internal/ui/chat/incremental_glamour_test.go](internal/ui/chat/incremental_glamour_test.go)
- [internal/ui/chat/streaming_markdown.go](internal/ui/chat/streaming_markdown.go)
- [internal/ui/chat/streaming_thinking_bench_test.go](internal/ui/chat/streaming_thinking_bench_test.go)
- [internal/ui/model/renderbench_test.go](internal/ui/model/renderbench_test.go)

</details>



This page details the incremental streaming architecture in Crush, explaining how `SessionAgent` handles live response delivery, event dispatch, and database persistence, as well as how `Summarize` condenses conversation history using auto-summarization thresholds and prompt templates [internal/agent/agent.go:1-8](). For message persistence background, see [4.4 Message System](). For tool execution rules during streaming, see [4.6 Tool Architecture]().

## Overview

Crush leverages an incremental streaming framework built on top of `charm.land/fantasy` to render responses, reasoning traces, and tool calls in real time [internal/agent/agent.go:28-35](). The `SessionAgent` processes prompts asynchronously via callback hooks, propagating text deltas, tool events, and usage metrics to both the pub/sub event bus and SQLite via `message.Service` [internal/agent/agent.go:150-170](), [internal/agent/coordinator.go:150-160]().

Sources: [internal/agent/agent.go:1-8](), [internal/agent/coordinator.go:150-160]()

## Streaming Execution Flow

The streaming sequence starts when `coordinator.Run` or `coordinator.RunAccepted` receives a user prompt and delegates execution to `sessionAgent.Run` [internal/agent/coordinator.go:111-122]().

```mermaid
sequenceDiagram
    participant User
    participant Coordinator["coordinator.Run"]
    participant SessionAgent["sessionAgent.Run"]
    participant FantasyAgent["fantasy.Agent"]
    participant Provider["AI Provider"]
    participant MessageSvc["message.Service"]
    participant DB["SQLite DB"]

    User->>Coordinator: "Run(sessionID, prompt, attachments)"
    Coordinator->>SessionAgent: "Run(SessionAgentCall)"
    
    Note over SessionAgent: "Queue if session busy"
    
    SessionAgent->>MessageSvc: "Create(user message)"
    MessageSvc->>DB: "INSERT message"
    
    SessionAgent->>FantasyAgent: "Stream(AgentStreamCall)"
    
    FantasyAgent->>SessionAgent: "PrepareStep"
    Note over SessionAgent: "Queue messages, apply cache control"
    SessionAgent->>MessageSvc: "Create(assistant message)"
    MessageSvc->>DB: "INSERT message"
    
    loop Streaming Loop
        Provider-->>FantasyAgent: "Text Delta"
        FantasyAgent->>SessionAgent: "OnTextDelta(id, text)"
        SessionAgent->>MessageSvc: "Update(assistant message)"
        MessageSvc->>DB: "UPDATE message"
        
        Provider-->>FantasyAgent: "Tool Call"
        FantasyAgent->>SessionAgent: "OnToolCall(ToolCallContent)"
        SessionAgent->>MessageSvc: "Update(assistant message)"
        MessageSvc->>DB: "UPDATE message"
        
        Provider-->>FantasyAgent: "Tool Result"
        FantasyAgent->>SessionAgent: "OnToolResult(ToolResultContent)"
        SessionAgent->>MessageSvc: "Create(tool message)"
        MessageSvc->>DB: "INSERT message"
        
        FantasyAgent->>SessionAgent: "OnStepFinish(StepResult)"
        Note over SessionAgent: "Update session usage, check StopWhen"
    end
    
    alt Context Window Threshold Exceeded
        SessionAgent->>SessionAgent: "Trigger Summarize()"
    else Normal Completion
        SessionAgent->>User: "Return AgentResult"
    end
```

**Diagram: Streaming execution mapping natural language actions to code entities (`coordinator`, `sessionAgent`, `message.Service`)**

Sources: [internal/agent/coordinator.go:111-122](), [internal/agent/agent.go:84-161]()

### Execution Steps
1. **Request Unpacking**: `SessionAgentCall` carries parameters including `Prompt`, `Attachments`, `MaxOutputTokens`, and telemetry correlators (`RunID`) [internal/agent/agent.go:84-114]().
2. **Persistence**: User input messages are written to SQLite via `message.Service` before provider invocation [internal/agent/agent.go:300-315]().
3. **Fantasy Streaming**: `fantasy.Agent.Stream` initiates the provider connection, triggering lifecycle callbacks for reasoning blocks, text deltas, tool executions, and step completions [internal/agent/agent.go:324-526]().

Sources: [internal/agent/agent.go:84-114](), [internal/agent/agent.go:324-526]()

## Streaming Callbacks & Event Dispatch

The `SessionAgent` maps `fantasy` streaming callbacks to database persistence operations and live event emissions [internal/agent/agent.go:324-526]().

### Callback Mapping

| Callback | Purpose | Associated Code & Updates |
|----------|---------|---------------------------|
| `PrepareStep` | Prepares model context before a step | Injects provider cache controls, processes queued items, and initializes the assistant message in `message.Service` [internal/agent/agent.go:325-378]() |
| `OnReasoningDelta` | Handles intermediate thinking states | Appends reasoning deltas to the active assistant message and propagates changes [internal/agent/agent.go:384-385]() |
| `OnTextDelta` | Handles incremental response text | Appends text deltas to the assistant message and updates the database record [internal/agent/agent.go:407-417]() |
| `OnToolCall` | Captures invoked tool declarations | Updates the assistant message state with the full tool inputs [internal/agent/agent.go:431-441]() |
| `OnToolResult` | Persists tool execution outcomes | Creates new tool messages containing command output via `message.Service` [internal/agent/agent.go:442-451]() |
| `OnStepFinish` | Finalizes turn metadata | Records token usage statistics and evaluates `StopWhen` limits [internal/agent/agent.go:452-477]() |

Sources: [internal/agent/agent.go:324-526]()

### PrepareStep Flow

```mermaid
graph TB
    PrepareStep["PrepareStep Callback"]
    
    PrepareStep --> ClearCache["Clear provider cache control"]
    ClearCache --> ProcessQueue["Process queued items from messageQueue"]
    ProcessQueue --> CreateUserMsgs["Create user messages for queued calls"]
    CreateUserMsgs --> MediaWorkaround["Apply provider media limitations"]
    MediaWorkaround --> ApplyCache["Apply cache control to last system msg & trailing 2 msgs"]
    ApplyCache --> CreateAssistant["Create assistant message in SQLite via message.Service"]
    
    style PrepareStep stroke-dasharray: 5 5
```

**Diagram: PrepareStep callback handling logic in SessionAgent**

Sources: [internal/agent/agent.go:325-378]()

The `PrepareStep` method positions prompt caching headers (such as Anthropic cache controls) on the final system prompt and the trailing two conversation entries to maximize prompt cache hit rates [internal/agent/agent.go:343-357]().

Sources: [internal/agent/agent.go:325-378]()

## Automatic Summarization and Thresholds

To prevent long-running conversations from exhausting model context windows, `SessionAgent` implements automatic summarization evaluated during step completion (`StopWhen`) [internal/agent/agent.go:478-498]().

### Threshold Logic

```mermaid
graph TB
    StopWhen["StopWhen() Evaluation"] --> GetTokens["Calculate total tokens: promptTokens + completionTokens"]
    GetTokens --> CalcRemaining["remaining = contextWindow - total"]
    CalcRemaining --> CheckSize{"Context window size > 200k?"}
    
    CheckSize -->|Yes| LargeThreshold["threshold = 20,000 tokens"]
    CheckSize -->|No| SmallThreshold["threshold = 20% of context window"]
    
    LargeThreshold --> Compare["remaining <= threshold?"]
    SmallThreshold --> Compare
    
    Compare -->|Yes| CheckDisabled{"auto_summarize disabled?"}
    Compare -->|No| Continue["Continue streaming"]
    
    CheckDisabled -->|No| Trigger["shouldSummarize = true"]
    CheckDisabled -->|Yes| Continue
```

**Diagram: Context window monitoring and auto-summarization trigger logic in SessionAgent**

Sources: [internal/agent/agent.go:56-63](), [internal/agent/agent.go:478-498]()

### Constants & Configuration
- `largeContextWindowThreshold`: `200,000` tokens [internal/agent/agent.go:60]()
- `largeContextWindowBuffer`: `20,000` tokens [internal/agent/agent.go:61]()
- `smallContextWindowRatio`: `0.2` (20%) [internal/agent/agent.go:62]()

Sources: [internal/agent/agent.go:56-63]()

### Summarization Execution & Prompt Template
When summarization triggers, `sessionAgent.Summarize` invokes an isolated background agent run directed by the embedded briefing template (`templates/summary.md`) [internal/agent/agent.go:75-76]() to compress past messages into a structured state [internal/agent/templates/summary.md:1-48]().

```markdown
# Current State
- What task is being worked on (exact user request)
- Current progress and what's been completed
- What remains to be done

# Files & Changes
- Files modified, read, or analyzed with brief descriptions
...
```
*(Excerpt from `internal/agent/templates/summary.md` [internal/agent/templates/summary.md:1-48]())*

Sources: [internal/agent/agent.go:75-76](), [internal/agent/templates/summary.md:1-48]()

## Title Generation

Concurrently with the first user turn, Crush kicks off asynchronous title generation to label sessions in the TUI sidebar:
- **Goroutine Dispatched**: Runs non-blocking alongside the primary stream.
- **Prompt Template**: Uses the embedded template `templates/title.md` [internal/agent/agent.go:72-73]().
- **Sanitization**: Strips reasoning artifacts like `<think>` blocks using `thinkTagRegex` [internal/agent/agent.go:78-82]() before committing titles to the database.

Sources: [internal/agent/agent.go:72-82]()

---

# Page: Tool Architecture

# Tool Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/agenttest/coordinator.go](internal/agent/agenttest/coordinator.go)
- [internal/agent/empty_media.go](internal/agent/empty_media.go)
- [internal/agent/empty_media_test.go](internal/agent/empty_media_test.go)
- [internal/agent/hooked_tool.go](internal/agent/hooked_tool.go)
- [internal/agent/hooked_tool_test.go](internal/agent/hooked_tool_test.go)
- [internal/agent/hooks_test.go](internal/agent/hooks_test.go)
- [internal/agent/tools/bash.go](internal/agent/tools/bash.go)
- [internal/agent/tools/bash.md.tpl](internal/agent/tools/bash.md.tpl)
- [internal/agent/tools/bash_test.go](internal/agent/tools/bash_test.go)
- [internal/agent/tools/context_test.go](internal/agent/tools/context_test.go)
- [internal/agent/tools/glob_test.go](internal/agent/tools/glob_test.go)
- [internal/agent/tools/mcp/empty_media_test.go](internal/agent/tools/mcp/empty_media_test.go)
- [internal/agent/tools/rg.go](internal/agent/tools/rg.go)
- [internal/agent/tools/safe.go](internal/agent/tools/safe.go)
- [internal/agent/tools/safe_config_test.go](internal/agent/tools/safe_config_test.go)
- [internal/agent/tools/safe_test.go](internal/agent/tools/safe_test.go)
- [internal/agent/tools/tools.go](internal/agent/tools/tools.go)
- [internal/agent/turn_hooks.go](internal/agent/turn_hooks.go)
- [internal/app/hooks.go](internal/app/hooks.go)
- [internal/app/hooks_test.go](internal/app/hooks_test.go)
- [internal/config/hooks.go](internal/config/hooks.go)
- [internal/config/hooks_test.go](internal/config/hooks_test.go)
- [internal/config/reload_hooks_test.go](internal/config/reload_hooks_test.go)
- [internal/filepathext/filepath.go](internal/filepathext/filepath.go)
- [internal/filepathext/filepath_test.go](internal/filepathext/filepath_test.go)
- [internal/hooks/config.go](internal/hooks/config.go)
- [internal/hooks/events.go](internal/hooks/events.go)
- [internal/hooks/hooks.go](internal/hooks/hooks.go)
- [internal/hooks/hooks_test.go](internal/hooks/hooks_test.go)
- [internal/hooks/input.go](internal/hooks/input.go)
- [internal/hooks/runner.go](internal/hooks/runner.go)
- [internal/permission/permission.go](internal/permission/permission.go)
- [internal/permission/permission_test.go](internal/permission/permission_test.go)
- [internal/shell/command_block_test.go](internal/shell/command_block_test.go)
- [internal/shell/coreutils.go](internal/shell/coreutils.go)
- [internal/shell/shell.go](internal/shell/shell.go)

</details>





## Purpose and Scope

This document describes the technical architecture of the tool system in Crush. It details the `fantasy.AgentTool` interface, the registration of tools within `SessionAgentOptions`, the dispatch mechanism for LLM-triggered tool calls, result formatting, the safe commands list for permission bypass, and hook wrapping.

Sources: [internal/agent/tools/tools.go:1-119](), [internal/agent/tools/bash.go:19-51]()

---

## Tool System Overview

Crush utilizes the `fantasy.AgentTool` interface from the `charm.land/fantasy` package to provide a unified abstraction for agent capabilities. Tools bridge the gap between the LLM's natural language reasoning and the local execution environment (file system, shell, LSP, etc.).

### The AgentTool Interface

The `fantasy.AgentTool` interface defines how a tool is described to the model and how it is executed. Tools are typically constructed using `fantasy.NewAgentTool`, which encapsulates:
1.  **Name**: The identifier the LLM uses to invoke the tool (e.g., `bash`, `edit`, `view`).
2.  **Description**: A detailed prompt (often rendered from Markdown templates) that instructs the LLM on the tool's purpose and schema.
3.  **Execution Function**: A Go function that receives parsed parameters and returns a `fantasy.ToolResponse`.

In `internal/agent/tools/tools.go`, helper functions manage contextual data passed to these execution functions, such as `SessionIDContextKey`, `MessageIDContextKey`, `SupportsImagesContextKey`, and `ModelNameContextKey` [internal/agent/tools/tools.go:14-33]().

Sources: [internal/agent/tools/tools.go:1-46](), [internal/agent/tools/bash.go:19-24]()

---

## Tool Registry and Initialization

Tools are registered during the creation of a `SessionAgent` via `SessionAgentOptions`. This registration happens in the `Coordinator` during normal operation.

### Natural Language to Code Entity Mapping: Tool Registry
The following diagram illustrates how high-level tool concepts map to specific Go constructors and their integration into the agent execution loop.

Title: "Tool Registration and Dependency Mapping"
```mermaid
graph TB
    subgraph "AgentOrchestration"
        Coord["NewCoordinator [internal/agent/agenttest/coordinator.go]"]
    end
    
    subgraph "ToolImplementations"
        Bash["NewBashTool [internal/agent/tools/bash.go]"]
    end
    
    subgraph "ExecutionContext"
        SAOpts["SessionAgentOptions"]
        NewSA["NewSessionAgent"]
    end
    
    Coord --> Bash
    Bash --> SAOpts
    SAOpts --> NewSA
```
Sources: [internal/agent/tools/bash.go:149-162](), [internal/agent/tools/tools.go:1-46](), [internal/agent/agenttest/coordinator.go:33-72]()

### Registration Logic
1.  **Tool Construction**: Tools are instantiated with required services such as `permission.Service` and working directories [internal/agent/tools/bash.go:149-162]().
2.  **Options Configuration**: The list of tools is assigned to the `Tools` field of `SessionAgentOptions`.
3.  **Agent Instantiation**: `NewSessionAgent` takes these tools and prepares them for the LLM's system prompt and tool-calling schema.

Sources: [internal/agent/tools/bash.go:149-162](), [internal/agent/tools/tools.go:1-46]()

---

## Tool Execution and Dispatch

When the LLM generates a response containing one or more tool calls, the `SessionAgent` dispatches these calls to the corresponding tool's execution function, wrapped via hook handlers.

Title: "Tool Dispatch and Context Flow"
```mermaid
sequenceDiagram
    participant LLM as "LanguageModel"
    participant SA as "SessionAgent"
    participant Tool as "AgentTool [internal/agent/tools/]"
    participant Perm as "permission.Service [internal/permission/permission.go]"

    SA->>LLM: GenerateCompletion
    LLM-->>SA: ToolCall(ID, Name, Arguments)
    
    SA->>Tool: Run(ctx, ToolCall)
    
    alt Requires Permission
        Tool->>Perm: Request(ctx, CreatePermissionRequest)
        Perm-->>Tool: Allowed / Denied
    end
    
    alt Permission Denied
        Tool-->>SA: ToolResponse(Error, StopTurn=true)
    else Success
        Tool->>Tool: PerformLogic(e.g., ExecBash)
        Tool-->>SA: ToolResponse(Content)
    end
    
    SA->>LLM: SubmitToolResult
```
Sources: [internal/permission/permission.go:122-148](), [internal/agent/tools/bash.go:1-50]()

### Context and Metadata
Tools extract execution-specific metadata from the `context.Context` using helper functions defined in `internal/agent/tools/tools.go`:
-   `GetSessionFromContext`: Retrieves the current session ID [internal/agent/tools/tools.go:48-51]().
-   `GetChannelFromContext`: Retrieves the channel that originated the turn [internal/agent/tools/tools.go:53-56]().
-   `GetMessageFromContext`: Retrieves the ID of the message that triggered the tool [internal/agent/tools/tools.go:58-61]().
-   `GetSupportsImagesFromContext`: Checks image support capabilities [internal/agent/tools/utils.go:63-66]() -> [internal/agent/tools/tools.go:63-66]().
-   `GetModelNameFromContext`: Allows tools to adjust behavior based on the specific LLM being used [internal/agent/tools/tools.go:68-71]().

Sources: [internal/agent/tools/tools.go:48-71]()

---

## Safety and Permissions

Safety is enforced through a centralized permission system gated by the `permission.Service` [internal/permission/permission.go:122-148]().

### Permission Bypass and Safe Commands
The `bash` tool utilizes a list of "safe commands" defined in `internal/agent/tools/safe.go` [internal/agent/tools/safe.go:67-87](). These include standard utilities like `ls`, `git status`, `pwd`, and `date`. 

1.  **Permission Check Logic**: In the permission and bash subsystems, safe read-only commands bypass interactive prompts when allowed by policy [internal/agent/tools/safe_test.go:9-86]().
2.  **Request Execution**: Unsafe commands trigger `permissions.Request` [internal/permission/permission.go:137](). 
3.  **Denied Responses**: If denied, tools return `NewPermissionDeniedResponse()`, which sets `StopTurn = true` to prevent the agent from retrying the blocked action [internal/agent/tools/tools.go:78-84]().

### Shell Restriction (Banned Commands)
Beyond permissions, the bash tool explicitly blocks certain dangerous commands via `shell.BlockFunc` to prevent system-wide modifications or circumvention of the tool architecture [internal/agent/tools/bash.go:80-158](). These are enforced via `shell.CommandsBlocker` and `shell.ArgumentsBlocker` [internal/shell/shell.go:194-212]().

### Safe Commands List (Excerpts)
| Category | Commands | Source |
| :--- | :--- | :--- |
| **Core Utils** | `ls`, `pwd`, `date`, `env`, `ps`, `uptime`, `whoami`, `df`, `du` | [internal/agent/tools/safe.go:87-130]() |
| **Git (Read-only)** | `git status`, `git diff`, `git log`, `git branch`, `git ls-files`, `git show` | [internal/agent/tools/safe.go:131-142]() |

Sources: [internal/permission/permission.go:122-148](), [internal/agent/tools/safe.go:67-155](), [internal/agent/tools/tools.go:78-84](), [internal/agent/tools/bash.go:80-158]()

---

## Hook Wrapping

The hook system allows users to define shell scripts that intercept tool execution before it runs (`PreToolUse`). Tools can be wrapped to integrate hook runners into the `AgentTool` lifecycle.

### Hook Runner and Data Flow
- **Environment Variables**: Prefixed with `CRUSH_`, including `CRUSH_TOOL_NAME`, `CRUSH_SESSION_ID`, and tool-specific inputs, alongside global Crush markers (`CRUSH=1`, `AGENT=crush`, `AI_AGENT=crush`) [internal/shell/shell.go:46-52](), [internal/hooks/hooks_test.go:190-222]().
- **Result Aggregation**: Deny wins across hooks, halt is sticky, and input rewrites update arguments before tool execution [internal/hooks/hooks_test.go:28-107]().

Sources: [internal/hooks/hooks_test.go:1-222](), [internal/shell/shell.go:46-52]()

---

## Tool Result Formatting

The agent handles the transformation of tool outputs back into a format the LLM can consume.

| Result Type | Implementation Detail | Source |
| :--- | :--- | :--- |
| **Text** | Returned directly as a string in the `ToolResponse` content. | [internal/agent/tools/tools.go:74-76]() |
| **Errors** | Wrapped using `fantasy.NewTextErrorResponse`. | [internal/agent/tools/tools.go:74-76]() |
| **Permission Denied** | Returns "User denied permission" with `StopTurn: true`. | [internal/agent/tools/tools.go:78-84]() |
| **Templates** | Tools use template helpers to ensure consistent markdown formatting for the LLM. | [internal/agent/tools/tools.go:100-119]() |
| **Bash Output** | Truncated if it exceeds `MaxOutputLength` (30,000 characters). | [internal/agent/tools/bash.go:55-57]() |

Sources: [internal/agent/tools/tools.go:74-119](), [internal/agent/tools/bash.go:52-58]()

---

# Page: Channels and Agent Prompts

# Channels and Agent Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/channel.go](internal/agent/channel.go)
- [internal/agent/channel_test.go](internal/agent/channel_test.go)
- [internal/agent/channelreply.go](internal/agent/channelreply.go)
- [internal/agent/channelreply_test.go](internal/agent/channelreply_test.go)
- [internal/agent/coordinator_mcp_gate_test.go](internal/agent/coordinator_mcp_gate_test.go)
- [internal/agent/coordinator_readiness_test.go](internal/agent/coordinator_readiness_test.go)
- [internal/agent/finish_reason_test.go](internal/agent/finish_reason_test.go)
- [internal/agent/hyper/provider.go](internal/agent/hyper/provider.go)
- [internal/agent/hyper/provider.json](internal/agent/hyper/provider.json)
- [internal/agent/plan_prompt_test.go](internal/agent/plan_prompt_test.go)
- [internal/agent/prompt/git_test.go](internal/agent/prompt/git_test.go)
- [internal/agent/prompt/prompt.go](internal/agent/prompt/prompt.go)
- [internal/agent/templates/agent_status_tool.md](internal/agent/templates/agent_status_tool.md)
- [internal/agent/templates/agentic_fetch.md](internal/agent/templates/agentic_fetch.md)
- [internal/agent/templates/coder.md.tpl](internal/agent/templates/coder.md.tpl)
- [internal/agent/templates/plan.md.tpl](internal/agent/templates/plan.md.tpl)
- [internal/agent/tools/glob.go](internal/agent/tools/glob.go)
- [internal/agent/tools/grep.go](internal/agent/tools/grep.go)
- [internal/agent/tools/grep_test.go](internal/agent/tools/grep_test.go)
- [internal/agent/tools/mcp/channel.go](internal/agent/tools/mcp/channel.go)
- [internal/agent/tools/mcp/channel_integration_test.go](internal/agent/tools/mcp/channel_integration_test.go)
- [internal/agent/tools/mcp/channel_test.go](internal/agent/tools/mcp/channel_test.go)
- [internal/agent/tools/mcp/waitforinit_test.go](internal/agent/tools/mcp/waitforinit_test.go)
- [internal/ui/chat/banner_spacing_test.go](internal/ui/chat/banner_spacing_test.go)
- [internal/ui/chat/truncation_render_test.go](internal/ui/chat/truncation_render_test.go)

</details>



## Purpose and Scope
This document details the channel subsystem and the prompt template engine in `crush`. It covers how channel-originated turns are tracked via context keys (`internal/agent/channel.go` and `internal/agent/channelreply.go`), how Model Context Protocol (MCP) channel events are parsed, validated, and safely rendered into XML `<channel>` elements (`internal/agent/tools/mcp/channel.go`), how tool filtering operates for channel requests, and how the template engine (`internal/agent/prompt/prompt.go`) constructs rich context payloads for LLM sessions using built-in templates such as `coder.md.tpl`, `plan.md.tpl`, and summarization templates.

---

## 1. Channel-Originated Turns and Context Management

When an external system or an MCP server initiates a conversation turn, `crush` tracks the originating channel through request contexts. The channel context helpers are defined in `internal/agent/channel.go`.

- `WithChannel(ctx context.Context, channel string) context.Context`: Tags a context with the originating channel string `[internal/agent/channel.go:7-10]()`.
- `ChannelFromContext(ctx context.Context) string`: Extracts the originating channel from context, returning an empty string for local terminal turns `[internal/agent/channel.go:13-18]()`.

### MCP Channel Event Integration
MCP servers can declare the experimental `claude/channel` capability (`capabilities.experimental["claude/channel"]`) `[internal/agent/tools/mcp/channel.go:26-30]()`. When enabled, server-initiated JSON-RPC notifications via `notifications/claude/channel` are intercepted at the transport layer `[internal/agent/tools/mcp/channel.go:32-36]()`.

Incoming channel parameters are validated using `parseChannelParams(raw json.RawMessage)` `[internal/agent/tools/mcp/channel.go:79-117]()`. This function enforces strict security boundaries:
- Rejects unknown JSON fields using `json.Decoder.DisallowUnknownFields()` to prevent structure smuggling `[internal/agent/tools/mcp/channel.go:86-91]()`.
- Enforces a content size cap (`maxChannelContentBytes = 64 * 1024`), rejecting oversized payloads outright rather than truncating them `[internal/agent/tools/mcp/channel.go:38-41, 93-95]()`.
- Restricts metadata attributes (`maxChannelMetaEntries = 32`, `maxChannelMetaValueBytes = 1024`) `[internal/agent/tools/mcp/channel.go:43-50]()` and filters keys using `metaKeyPattern` (`^[A-Za-z_][A-Za-z0-9_]*$`) to prevent attribute spoofing `[internal/agent/tools/mcp/channel.go:52-58, 101-105]`.
- Discards reserved metadata keys (`source`, `xmlns`, `xml`) `[internal/agent/tools/mcp/channel.go:59-66, 107-109]()`.

Validated payloads are formatted into XML via `renderChannel(source string, p channelParams) string`, which encodes the body and sorts metadata attributes deterministically while escaping untrusted input via `encoding/xml` `[internal/agent/tools/mcp/channel.go:119-150]()`.

```mermaid
graph TD
    A["ServerNotification"] --> B["notifications/claude/channel"]
    B --> C["parseChannelParams"]
    C --> D["renderChannel"]
    D --> E["internal/agent/channel.go"]
    E --> F["EventChannelMessage"]

    sub5["Code Entity Space"]
    C -.->|impl| C_CODE["internal/agent/tools/mcp/channel.go:79"]
    D -.->|impl| D_CODE["internal/agent/tools/mcp/channel.go:119"]
    E -.->|impl| E_CODE["internal/agent/channel.go:7"]
```

Sources: `[internal/agent/channel.go:1-18]()`, `[internal/agent/tools/mcp/channel.go:26-150]()`

---

## 2. Tool Filtering for Channels

When turns originate from external channels, the tool execution subsystem filters available capabilities to align with security and conversational scoping constraints. Channels often interact via scoped transport handlers or reply mechanisms (such as `channelreply.go`) `[internal/agent/channelreply.go:1-50]()`.

Tool filtering ensures that channel-driven turns cannot arbitrarily invoke destructive or unconstrained host tools unless explicitly permitted by the workspace configuration and channel permissions.

Sources: `[internal/agent/channelreply.go:1-50]()`, `[internal/agent/tools/mcp/channel.go:168-184]()`

---

## 3. The Prompt Template System (`prompt.go`)

The prompt generation engine, located in `internal/agent/prompt/prompt.go`, manages template parsing and variable resolution for agent sessions `[internal/agent/prompt/prompt.go:1-120]()`.

### Core Structs and Functions
- `Prompt`: Represents a template-based prompt generator holding a name, template string, time function, platform override, and working directory `[internal/agent/prompt/prompt.go:23-32]()`.
- `PromptDat`: Data structure passed to text templates containing provider details, configuration, Git status, context files, and skill XML strings `[internal/agent/prompt/prompt.go:34-50]()`.
- `NewPrompt(name, promptTemplate string, opts ...Option) (*Prompt, error)`: Instantiates a new prompt with functional options (`WithTimeFunc`, `WithPlatform`, `WithWorkingDir`) `[internal/agent/prompt/prompt.go:57-102]()`.
- `Prompt.Build(ctx context.Context, provider, model string, store *config.ConfigStore) (string, error)`: Parses the template, gathers execution data via `promptData`, and executes the template into a string builder `[internal/agent/prompt/prompt.go:104-119]()`.

### Environment Gathering and Skills Integration
The `promptData` method compiles contextual data `[internal/agent/prompt/prompt.go:187-245]()`:
- Loads context and global context files defined in configuration via `loadContextFiles` and `expandPath` `[internal/agent/prompt/prompt.go:174-185]()`.
- Discovers builtin and user-defined agent skills (`skills.DiscoverBuiltin()`, `skills.Discover()`), deduplicates them, filters out disabled skills, and converts them to prompt XML (`skills.ToPromptXML()`) `[internal/agent/prompt/prompt.go:199-227]()`.
- Inspects repository state if working within a Git repo (`isGitRepo()`, `getGitStatus()`) `[internal/agent/prompt/prompt.go:229-245]()`.

```mermaid
graph TD
    A["UserPromptRequest"] --> B["prompt.Prompt.Build"]
    B --> C["prompt.Prompt.promptData"]
    C --> D["skills.DiscoverBuiltin"]
    C --> E["getGitStatus"]
    C --> F["loadContextFiles"]
    C --> G["coder.md.tpl"]

    sub6["Code Entity Space"]
    B -.->|impl| B_CODE["internal/agent/prompt/prompt.go:104"]
    C -.->|impl| C_CODE["internal/agent/prompt/prompt.go:187"]
    D -.->|impl| D_CODE["internal/skills/tracker.go"]
    G -.->|impl| G_CODE["internal/agent/templates/coder.md.tpl:1"]
```

Sources: `[internal/agent/prompt/prompt.go:1-245]()`

---

## 4. Built-in Prompt Templates

Crush includes pre-compiled system prompt templates that govern agent behavior, reasoning workflows, and session summarization.

### Coder Template (`coder.md.tpl`)
The primary system prompt template (`internal/agent/templates/coder.md.tpl`) establishes strict operational boundaries for the agent:
- **Critical Rules**: Mandates reading context before editing, autonomous execution without prompting the user for trivial choices, testing after changes, conciseness (default <4 lines of text), exact-match text replacement, security-first constraints, and mandatory skill loading (`view` on skill location) `[internal/agent/templates/coder.md.tpl:3-21]()`.
- **Communication Style**: Enforces minimal text responses, matching the user's spoken language, avoiding preambles/postambles, and prohibiting emojis `[internal/agent/templates/coder.md.tpl:23-35]()`.
- **Workflow & Decision Making**: Outlines internal sequence rules for searching, reading, making single logical changes, verifying tests, and handling blockers `[internal/agent/templates/coder.md.tpl:61-116]()`.

### Plan Template (`plan.md.tpl`)
The planning template (`internal/agent/templates/plan.md.tpl`) guides the agent when generating structured implementation plans prior to executing complex multi-file engineering tasks, ensuring architectural alignment and clear step-by-step verification.

Sources: `[internal/agent/templates/coder.md.tpl:1-116]()`, `[internal/agent/templates/plan.md.tpl:1-50]()`

---

# Page: Sub-Agent Dispatch and Background Agents

# Sub-Agent Dispatch and Background Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/agent_background.go](internal/agent/agent_background.go)
- [internal/agent/agent_background_test.go](internal/agent/agent_background_test.go)
- [internal/agent/agent_dispatch.go](internal/agent/agent_dispatch.go)
- [internal/agent/agent_dispatch_model.go](internal/agent/agent_dispatch_model.go)
- [internal/agent/agent_dispatch_model_test.go](internal/agent/agent_dispatch_model_test.go)
- [internal/agent/agent_dispatch_status.go](internal/agent/agent_dispatch_status.go)
- [internal/agent/agent_dispatch_test.go](internal/agent/agent_dispatch_test.go)
- [internal/agent/agent_tool.go](internal/agent/agent_tool.go)
- [internal/agent/shared_models.go](internal/agent/shared_models.go)
- [internal/agent/subagent_name.go](internal/agent/subagent_name.go)
- [internal/agent/subagent_name_test.go](internal/agent/subagent_name_test.go)
- [internal/agent/templates/agent_dispatch_tool.md](internal/agent/templates/agent_dispatch_tool.md)
- [internal/agent/templates/agent_send_tool.md](internal/agent/templates/agent_send_tool.md)
- [internal/config/usable_models_test.go](internal/config/usable_models_test.go)
- [internal/ui/chat/agent.go](internal/ui/chat/agent.go)
- [internal/ui/chat/agent_control.go](internal/ui/chat/agent_control.go)
- [internal/ui/chat/dispatch_test.go](internal/ui/chat/dispatch_test.go)
- [internal/ui/chat/subagent.go](internal/ui/chat/subagent.go)
- [internal/ui/chat/subagent_render_test.go](internal/ui/chat/subagent_render_test.go)
- [internal/ui/model/dispatch_replay_test.go](internal/ui/model/dispatch_replay_test.go)
- [internal/ui/model/subagents.go](internal/ui/model/subagents.go)

</details>



The sub-agent dispatch subsystem enables Crush to delegate complex, time-consuming, or scoped tasks to independent sub-agents (`SessionAgent` instances) [internal/agent/agent_dispatch.go:146-155](). Sub-agents can run asynchronously in the background, take model overrides [internal/agent/agent_dispatch.go:49-54](), be controlled via specialized management tools (`agent_send`, `agent_status`, `agent_stop`) [internal/agent/agent_dispatch.go:33-35](), and surface real-time progress updates directly in the Bubble Tea chat UI [internal/ui/chat/agent.go:34-45]().

---

## 1. Sub-Agent Dispatch Core (`agent_dispatch.go`)

The core logic for dispatched sub-agents resides in `internal/agent/agent_dispatch.go`. When an agent invokes the `agent_dispatch` tool, it provides a prompt, a label, an optional access level (`read` or `write`), and optional model overrides [internal/agent/agent_dispatch.go:44-54]().

### Data Structures & Lifecycle

- `AgentDispatchParams`: Defines the parameters accepted by the dispatch tool, including `Prompt`, `Label`, `Access`, `Model`, `Provider`, and `Reasoning` [internal/agent/agent_dispatch.go:44-54]().
- `dispatchedAgent`: Tracks a detached subagent across its initial run and any follow-up turns that reopen it [internal/agent/agent_dispatch.go:146-171](). It contains the subagent's `SessionID`, its active `SessionAgent` instance, a mutex (`mu`), a generation counter (`gen`), and its `dispatchState` [internal/agent/agent_dispatch.go:147-171]().
- `dispatchState`: Represents the runtime phase of a sub-agent [internal/agent/agent_dispatch.go:103-110]():
  - `dispatchRunning`: The sub-agent is actively executing.
  - `dispatchFinished`: The sub-agent completed successfully and wrote a report.
  - `dispatchFailed`: The sub-agent encountered an unhandled error.
  - `dispatchStopped`: The sub-agent was explicitly cancelled or stopped via `agent_stop`.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["AgentDispatchParams\n(internal/agent/agent_dispatch.go:44)"] -->|parsed by| B["agent_dispatch tool"]
        B -->|instantiates| C["dispatchedAgent\n(internal/agent/agent_dispatch.go:146)"]
        C -->|tracks state| D["dispatchState\n(internal/agent/agent_dispatch.go:103)"]
        D --> E["dispatchRunning"]
        D --> F["dispatchFinished"]
        D --> G["dispatchFailed"]
        D --> H["dispatchStopped"]
    end
```

Sources: [internal/agent/agent_dispatch.go:32-172]()

---

## 2. Dispatch Model Selection (`agent_dispatch_model.go`)

Sub-agents normally inherit the parent session's sub-agent model configuration, but callers can explicitly override the model, provider, or reasoning level during dispatch [internal/agent/agent_dispatch.go:49-54]().

### Model Resolution (`resolveModelOverride`)

The function `resolveModelOverride` translates dispatch parameters into a concrete `config.SelectedModel` struct [internal/agent/agent_dispatch.go:30-61]():
1. **Validation**: Ensures that if a provider is specified without a model, an error refusal is returned [internal/agent/agent_dispatch.go:37-38](). If only a model is specified, it inherits the parent agent's provider [internal/agent/agent_dispatch.go:47-52]().
2. **Catalog Checking**: `availableModel` verifies that the requested provider and model exist in the active configuration catalog (`config.Config`) [internal/agent/agent_dispatch.go:64-80]().
3. **Reasoning Application**: `applyReasoning` validates and sets reasoning effort levels (e.g., low, high) or thinking toggles (on/off) depending on model capabilities [internal/agent/agent_dispatch.go:84-113]().

Sources: [internal/agent/agent_dispatch_model.go:1-186]()

---

## 3. Background Agents (`agent_background.go`)

Synchronous sub-agent calls (via the `agent` tool) normally block until completion [internal/agent/agent_tool.go:135-168](). However, to prevent UI blocking and long-running hangs, Crush implements an automatic backgrounding mechanism.

### Auto-Background Threshold

- `subAgentBackgroundAfter`: Configured to `60 * time.Second` [internal/agent/agent_background.go:17](). If a blocking sub-agent call runs longer than this threshold in an interactive session, it is automatically detached into the background registry [internal/agent/agent_background.go:94-104]().
- `runSubAgentMaybeBackground`: Manages the race between sub-agent completion and the 60-second timer [internal/agent/agent_background.go:55-113](). If the timer fires first, `detach` promotes the run to a backgrounded dispatch, returns a background notice to the model, and allows the sub-agent to report back asynchronously via `<subagent-report>` [internal/agent/agent_background.go:100-104]().
- `AgentBackgroundMetadata`: Metadata attached to the tool result indicating that the sub-agent was successfully backgrounded under a generated label [internal/agent/agent_background.go:23-28]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["runSubAgentMaybeBackground\n(internal/agent/agent_background.go:55)"] -->|starts timer| B["subAgentBackgroundAfter (60s)\n(internal/agent/agent_background.go:17)"]
        B -->|timeout fires| C["entry.detach(gen)\n(internal/agent/agent_background.go:101)"]
        C -->|returns notice| D["backgroundNotice\n(internal/agent/agent_background.go:117)"]
        D -->|attaches| E["AgentBackgroundMetadata\n(internal/agent/agent_background.go:23)"]
    end
```

Sources: [internal/agent/agent_background.go:1-134]()

---

## 4. Sub-Agent Naming and Prompt Templates

Sub-agents require unique, readable identifiers and instructions that define their operating constraints.

### Naming (`subagent_name.go`)
User-provided labels (e.g., `date-impl`) are prefixed with generated first names to ensure uniqueness within a session (e.g., `betty-date-impl`) [internal/agent/templates/agent_dispatch_tool.md:3]().

### Prompt Templates
The subsystem embeds specialized Markdown prompt templates:
- `agent_dispatch_tool.md`: Guides the model on fanning out parallel read/write tasks and handling reports [internal/agent/templates/agent_dispatch_tool.md:1-15]().
- `agent_send_tool.md`: Directs the model on addressing follow-up messages to running or finished sub-agents.
- `agent_stop_tool.md`: Explains how to terminate a sub-agent with a reason.
- `agent_status_tool.md`: Directs the model on querying active sub-agent states, tool call counts, and execution metrics.

Sources: [internal/agent/agent_dispatch.go:23-31](), [internal/agent/templates/agent_dispatch_tool.md:1-15]()

---

## 5. Dispatch Status Tracking & History Replay (`agent_dispatch_status.go`)

To accurately reconstruct the status of all sub-agents across session reloads and UI redraws, Crush implements transcript replaying.

- `dispatchHistory`: Replays a parent session's message transcript sequentially [internal/agent/agent_dispatch_status.go:85-194](). It processes `agent_dispatch`, `agent_send`, `agent_status`, and backgrounded tool calls, matching tool IDs with results and tracking whether a sub-agent has a pending report (`Open: true`) or has settled (`LastReport`) [internal/agent/agent_dispatch_status.go:31-192]().
- **Reconciliation**: If Crush shuts down while sub-agents are running, `reconcileDispatches` inspects orphaned dispatches on startup and reports them as `interrupted` so the parent session does not wait indefinitely [internal/agent/agent_dispatch_status.go:196-250]().

Sources: [internal/agent/agent_dispatch_status.go:1-511]()

---

## 6. Chat UI Surface & Progress (`internal/ui/chat/agent.go`)

Sub-agent activity is surfaced interactively in the Bubble Tea chat interface and the sidebar.

### Chat Model Integration
- `AgentToolMessageItem`: Renders `agent_dispatch`, `agent_send`, and status tools [internal/ui/chat/agent.go:28-45](). Unlike standard tool calls that stop spinning immediately upon returning a result, `AgentToolMessageItem` keeps its spinner active until the sub-agent's asynchronous report arrives (`dispatchSettled()`) [internal/ui/chat/agent.go:63-71, 153-157]().
- **Nested Tools**: Child tool calls executed by the sub-agent are nested underneath the parent dispatch item in the transcript view (`NestedToolContainer`) [internal/ui/chat/agent.go:21-45]().
- **Sidebar Status**: The TUI model polls dispatched statuses via `subAgentStatuses()` [internal/ui/model/subagents.go:39-57](), rendering active spinners, elapsed time, and access tiers in the sidebar's "Subagents" section [internal/ui/model/subagents.go:72-125](). Finished sub-agents remain visible in the sidebar for an idle retention window (`subAgentIdleRetention = 5 * time.Minute`) before being hidden [internal/ui/model/subagents.go:25-57]().

Sources: [internal/ui/chat/agent.go:1-194](), [internal/ui/model/subagents.go:1-125]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [internal/ui/AGENTS.md](internal/ui/AGENTS.md)
- [internal/ui/chat/assistant.go](internal/ui/chat/assistant.go)
- [internal/ui/chat/messages.go](internal/ui/chat/messages.go)
- [internal/ui/chat/tools.go](internal/ui/chat/tools.go)
- [internal/ui/chat/user.go](internal/ui/chat/user.go)
- [internal/ui/model/chat.go](internal/ui/model/chat.go)
- [internal/ui/model/keys.go](internal/ui/model/keys.go)
- [internal/ui/model/ui.go](internal/ui/model/ui.go)
- [internal/ui/styles/quickstyle.go](internal/ui/styles/quickstyle.go)
- [internal/ui/styles/styles.go](internal/ui/styles/styles.go)

</details>



This page introduces the terminal user interface (TUI) layer of crush built on Bubble Tea (`charm.land/bubbletea/v2`) [internal/ui/model/ui.go:27](). It covers the component hierarchy, how the root `UI` model orchestrates sub-components, the state machine governing screen transitions, and the rendering pipeline.

For detailed documentation, refer to the child pages:
- TUI Architecture, lifecycle, and focus → [TUI Architecture](#5.1)
- Chat display and scroll behavior → [Chat Display](#5.2)
- Message item rendering → [Message Rendering](#5.3)
- Mouse interaction → [Mouse Interaction](#5.4)
- Dialog internals → [Dialog System](#5.5) and [Commands and Models Dialogs](#5.6)
- List components → [List Components](#5.7)
- Theme and color system → [Styling System](#5.8)
- Sidebar, header, and onboarding views → [Sidebar, Header, and Onboarding Views](#5.9)

---

## Overview

The TUI layer sits between the backend `app.App` event bus and the terminal screen. The root model is `UI` defined in `internal/ui/model/ui.go` [internal/ui/model/ui.go:182](). It owns all visual sub-components, processes incoming `tea.Msg` events, and delegates rendering to ultraviolet (`github.com/charmbracelet/ultraviolet`) [internal/ui/model/ui.go:62-64]() and lipgloss (`charm.land/lipgloss/v2`) [internal/ui/model/ui.go:29]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        BackendEvents["Backend Event Stream"] -->|Translate| EventMessages["UI Message Dispatch"]
        EventMessages -->|Render| TerminalScreen["Interactive Terminal Screen"]
    end
    subgraph "Code Entity Space"
        appApp["app.App"] -->|app.Subscribe| UIUpdate["UI.Update(msg tea.Msg)"]
        UIUpdate -->|Draw| ScreenBuffer["uv.ScreenBuffer"]
        ScreenBuffer -->|Render| TeaCanvas["canvas.Render()"]
    end
```
Sources: [internal/ui/model/ui.go:27-64](), [internal/ui/model/ui.go:182-216]()

---

## Component Hierarchy

The `UI` model serves as the root of a component tree. It delegates message handling and drawing directly to specialized models for chat, input areas, status pills, and modal overlays without using independent Elm loops for child widgets.

```mermaid
graph TD
    subgraph "Natural Language Space"
        RootWindow["Root Application Window"] --> ChatPanel["Chat Message Feed"]
        RootWindow --> InputPrompt["Prompt Editor & Attachments"]
        RootWindow --> ModalDialogs["Modal Overlay Stack"]
    end
    subgraph "Code Entity Space"
        UI["UI (internal/ui/model/ui.go)"] --> Chat["Chat (internal/ui/model/chat.go)"]
        UI --> Textarea["textarea.Model (charm.land/bubbles/v2/textarea)"]
        UI --> Attachments["Attachments (internal/ui/attachments)"]
        UI --> Completions["Completions (internal/ui/completions)"]
        UI --> Dialog["dialog.Overlay (internal/ui/dialog)"]
        UI --> Status["Status (internal/ui/model/ui.go)"]
        UI --> Pills["Pills (internal/ui/model/pills.go)"]
        Chat --> List["list.List (internal/ui/list/list.go)"]
        List --> Items["MessageItems (internal/ui/chat/messages.go)"]
    end
```
Sources: [internal/ui/model/ui.go:182-221](), [internal/ui/model/chat.go:89-106](), [internal/ui/chat/messages.go:53-57]()

---

## `UI` Struct Fields

The `UI` struct manages the active session, layout measurements, focus states, and underlying subsystems [internal/ui/model/ui.go:182-221]().

| Field | Type | Role |
|---|---|---|
| `com` | `*common.Common` | Shared context: configuration, styles, workspace reference [internal/ui/model/ui.go:183]() |
| `session` | `*session.Session` | Currently loaded session [internal/ui/model/ui.go:184]() |
| `state` | `uiState` | Active screen/view mode [internal/ui/model/ui.go:221]() |
| `focus` | `uiFocusState` | Component owning keyboard input [internal/ui/model/ui.go:220]() |
| `dialog` | `*dialog.Overlay` | Active modal dialog stack [internal/ui/model/ui.go:54]() |
| `chat` | `*Chat` | Chat message list and viewport wrapper [internal/ui/model/chat.go:89-140]() |

Sources: [internal/ui/model/ui.go:182-221](), [internal/ui/model/chat.go:89-140]()

---

## UI State Machine

Two orthogonal enums control screen selection (`uiState`) and input focus (`uiFocusState`) [internal/ui/model/ui.go:107-126]().

**`uiState` values**

| Constant | Meaning |
|---|---|
| `uiOnboarding` | Initial onboarding flow [internal/ui/model/ui.go:122]() |
| `uiInitialize` | Project initialization and detection [internal/ui/model/ui.go:123]() |
| `uiLanding` | Landing screen (no active session) [internal/ui/model/ui.go:124]() |
| `uiChat` | Active chat session view [internal/ui/model/ui.go:125]() |

**`uiFocusState` values**

| Constant | Meaning |
|---|---|
| `uiFocusNone` | No component has focus [internal/ui/model/ui.go:112]() |
| `uiFocusEditor` | Prompt textarea receives key events [internal/ui/model/ui.go:113]() |
| `uiFocusMain` | Chat message list receives key events [internal/ui/model/ui.go:114]() |
| `uiFocusSidebar` | Sidebar receives key events [internal/ui/model/ui.go:115]() |

Sources: [internal/ui/model/ui.go:107-126]()

---

## Update and Rendering Pipeline

The `UI` model routes incoming messages in `Update()`. If an overlay dialog is active, it takes precedence over background components. Layout calculations adapt dynamically based on terminal width and height thresholds.

```mermaid
sequenceDiagram
    participant BT as "bubbletea.Program"
    participant UI as "UI.Update()"
    participant DL as "dialog.Overlay"
    participant CH as "Chat"
    participant TX as "textarea.Model"

    BT->>UI: tea.Msg
    alt "dialog.HasDialogs()"
        UI->>DL: HandleMsg(msg)
    else "state == uiChat"
        UI->>CH: Update(msg)
        UI->>TX: Update(msg)
    end
    UI-->>BT: tea.Model, tea.Cmd
```
Sources: [internal/ui/model/ui.go:182-221]()

Key thresholds and bounds governing the interface:

| Constant | Value | Purpose |
|---|---|---|
| `pasteLinesThreshold` | 10 | Pastes exceeding 10 lines become file attachments [internal/ui/model/ui.go:76]() |
| `pasteColsThreshold` | 1000 | Pastes exceeding 1000 columns become attachments [internal/ui/model/ui.go:79]() |
| `TextareaMaxHeight` | 15 | Maximum growth height of prompt textarea [internal/ui/model/ui.go:98]() |
| `TextareaMinHeight` | 3 | Minimum height of prompt textarea [internal/ui/model/ui.go:105]() |

Sources: [internal/ui/model/ui.go:70-106]()

---

## Overview of Child Topics

Each subsystem of the TUI is documented in depth across the child pages:

- **TUI Architecture ([TUI Architecture](#5.1))**: Covers the `UI` struct, Init/Update/View lifecycle, event forwarding, enums, frame caching, workspace cache, and `app.Subscribe` integration.
- **Chat Display ([Chat Display](#5.2))**: Details the `Chat` model, `MessageItems`, viewport/scroll management, draw caching, animation ticks, follow-mode, and status bar.
- **Message Rendering ([Message Rendering](#5.3))**: Explains the `MessageItem` interface, concrete implementations (user, assistant, tool items), `ToolRenderer`, markdown streaming, and syntax highlighting.
- **Mouse Interaction ([Mouse Interaction](#5.4))**: Documents click detection, mapping coordinates to `MessageItems`, attachment hit-testing, clipboard copy, and focus management.
- **Dialog System ([Dialog System](#5.5))**: Describes the modal overlay stack, the `Dialog` interface, actions, and the `RenderContext` layout utility.
- **Commands and Models Dialogs ([Commands and Models Dialogs](#5.6))**: Covers concrete dialog palettes like the commands palette, model picker, sessions, settings, authentication, and question forms.
- **List Components ([List Components](#5.7))**: Details `list.List`, `FilterableList`, `GroupedList`, `LazyList`, completions, fuzzy filtering, and selection.
- **Styling System ([Styling System](#5.8))**: Explains themes, `quickStyle`, gradients, terminal capability detection, logo rendering, exit banners, notifications, and `DiffView`.
- **Sidebar, Header, and Onboarding Views ([Sidebar, Header, and Onboarding Views](#5.9))**: Documents the sidebar (LSP/MCP status), header, landing view, onboarding flow, skills view, and shared helpers.

---

# Page: TUI Architecture

# TUI Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/ui/anim/anim.go](internal/ui/anim/anim.go)
- [internal/ui/anim/anim_test.go](internal/ui/anim/anim_test.go)
- [internal/ui/chat/assistant.go](internal/ui/chat/assistant.go)
- [internal/ui/chat/messages.go](internal/ui/chat/messages.go)
- [internal/ui/chat/pending.go](internal/ui/chat/pending.go)
- [internal/ui/chat/shell.go](internal/ui/chat/shell.go)
- [internal/ui/chat/shell_test.go](internal/ui/chat/shell_test.go)
- [internal/ui/chat/tools.go](internal/ui/chat/tools.go)
- [internal/ui/chat/user.go](internal/ui/chat/user.go)
- [internal/ui/common/ansi16.go](internal/ui/common/ansi16.go)
- [internal/ui/common/ansi16_test.go](internal/ui/common/ansi16_test.go)
- [internal/ui/common/timer.go](internal/ui/common/timer.go)
- [internal/ui/model/chat.go](internal/ui/model/chat.go)
- [internal/ui/model/keys.go](internal/ui/model/keys.go)
- [internal/ui/model/pending_queue_test.go](internal/ui/model/pending_queue_test.go)
- [internal/ui/model/pending_turn.go](internal/ui/model/pending_turn.go)
- [internal/ui/model/session_busy_test.go](internal/ui/model/session_busy_test.go)
- [internal/ui/model/ui.go](internal/ui/model/ui.go)
- [internal/ui/model/workspace_cache.go](internal/ui/model/workspace_cache.go)
- [internal/ui/styles/quickstyle.go](internal/ui/styles/quickstyle.go)
- [internal/ui/styles/styles.go](internal/ui/styles/styles.go)

</details>



The User Interface subsystem in Crush is built on the **Bubble Tea** v2 framework, following a smart main model and component-driven architecture. The `UI` struct acts as the central orchestrator (`[internal/ui/model/ui.go:214-227]`), managing state transitions, focus, event routing, and sub-components such as `Chat` (`[internal/ui/model/chat.go:90-160]`), `textarea.Model`, `dialog.Overlay`, and attachments.

Sources: [internal/ui/model/ui.go:214-227](), [internal/ui/model/chat.go:90-160]()

## UI Model Structure and State Enums

The root `UI` struct tracks terminal geometry, component references, and three primary state machines represented as Go enums:

- **Application State (`uiState`)**: Controls global view modes (`uiOnboarding`, `uiInitialize`, `uiLanding`, `uiChat`) (`[internal/ui/model/ui.go:126-131]()`).
- **Focus State (`uiFocusState`)**: Directs keyboard routing across components (`uiFocusNone`, `uiFocusEditor`, `uiFocusMain`, `uiFocusSidebar`) (`[internal/ui/model/ui.go:113-121]()`).
- **Input Mode (`uiInputMode`)**: Switches between code-focused (`uiInputModeCode`) and plan-focused (`uiInputModePlan`) execution (`[internal/ui/model/ui.go:133-138]()`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AppView["Application View Mode"]
        KeyTarget["Keyboard Focus Target"]
        InputStyle["Agent Execution Mode"]
    end
    
    subgraph "CodeEntitySpace [internal/ui/model/ui.go]"
        AppView -->|uiState| StateEnum["uiOnboarding / uiInitialize / uiLanding / uiChat"]
        KeyTarget -->|uiFocusState| FocusEnum["uiFocusEditor / uiFocusMain / uiFocusSidebar"]
        InputStyle -->|uiInputMode| ModeEnum["uiInputModeCode / uiInputModePlan"]
    end
```
Sources: [internal/ui/model/ui.go:107-138](), [internal/ui/model/ui.go:214-227]()

## Lifecycle: Init, Update, and View

The `UI` model implements the Bubble Tea `tea.Model` interface through `Init`, `Update`, and `View` methods:

1. **Initialization (`Init`)**: Triggers startup routines, sets up initial window sizes, and starts asynchronous checks.
2. **Message Routing (`Update`)**: Receives `tea.Msg` instances and dispatches them hierarchically:
   - Modal dialogs via `dialog.Overlay` take precedence if active.
   - Global keybindings (`ctrl+c`, `ctrl+l`, `ctrl+s`, `ctrl+y`) are evaluated (`[internal/ui/model/keys.go:91-129]()`).
   - Focus-based routing passes remaining input to either the `textarea` or the `Chat` view (`[internal/ui/model/chat.go:90-160]()`).
3. **Rendering (`View`)**: Composes terminal view layouts using `lipgloss` (`[internal/ui/model/ui.go:1130-1178]()`).

Sources: [internal/ui/model/keys.go:91-129](), [internal/ui/model/chat.go:90-160]()

## Component Coordination and Event Forwarding

Sub-components encapsulate specific rendering and interaction domains. The `UI` orchestrator coordinates them by forwarding commands and messages:
- **Chat**: Manages message lists, scrolling, follow-mode, and mouse selection (`[internal/ui/model/chat.go:90-160]()`).
- **Editor**: Handles prompt input and history.
- **Sidebar & Pills**: Render metadata, file changes, LSP/MCP statuses, and active tasks.

Backend events from LSP, MCP, and agent runs are bridged into the TUI event loop via `app.Subscribe`:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        EventPublish["Agent Event Notification"]
        EventRouting["PubSub Event Broker"]
        UIUpdate["UI Event Handling"]
    end

    subgraph "CodeEntitySpace [internal/pubsub/pubsub.go]"
        EventPublish -->|agent.RunComplete| Broker["pubsub.Broker"]
        Broker -->|app.Subscribe| AppBridge["App.setupEvents"]
        AppBridge -->|program.Send| UIModel["UI.Update"]
        UIModel -->|invalidateBusyCaches| Cache["workspace_cache.go"]
    end
```

Sources: [internal/ui/model/chat.go:90-160](), [internal/ui/model/workspace_cache.go:127-142]()

## Frame Caching and Workspace Cache

### Frame Caching
To optimize rendering performance under rapid movement or scrolling, `Chat` uses `chatDrawCache` (`[internal/ui/model/chat.go:136-145]()`). This memoizes the decoded form of the last `list.Render` output, avoiding expensive ANSI re-parses in ultraviolet.

### Workspace Cache
In client/server mode, synchronous workspace calls would block the UI thread. The workspace cache implementation (`[internal/ui/model/workspace_cache.go:3-37]()`) uses `ttlCache` structs alongside generation counters (`busyFetchGen`, `promptQueueGen`) to manage asynchronous probes:
- Reads return memoized values instantly without blocking network requests (`[internal/ui/model/workspace_cache.go:13-26]()`).
- State transitions invalidate caches and dispatch off-thread command closures (`[internal/ui/model/workspace_cache.go:144-170]()`).
- TTL backstops (`busyCacheTTL`, `promptQueueTTL`) guarantee eventual freshness (`[internal/ui/model/workspace_cache.go:39-46]()`).

Sources: [internal/ui/model/chat.go:136-174](), [internal/ui/model/workspace_cache.go:3-65]()

---

# Page: Chat Display

# Chat Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/.env.sample](internal/agent/.env.sample)
- [internal/agent/agent_test.go](internal/agent/agent_test.go)
- [internal/agent/common_test.go](internal/agent/common_test.go)
- [internal/message/content_test.go](internal/message/content_test.go)
- [internal/ui/chat/assistant.go](internal/ui/chat/assistant.go)
- [internal/ui/chat/messages.go](internal/ui/chat/messages.go)
- [internal/ui/chat/tools.go](internal/ui/chat/tools.go)
- [internal/ui/chat/user.go](internal/ui/chat/user.go)
- [internal/ui/model/chat.go](internal/ui/model/chat.go)
- [internal/ui/model/keys.go](internal/ui/model/keys.go)
- [internal/ui/model/layout_test.go](internal/ui/model/layout_test.go)
- [internal/ui/model/mode_banner_test.go](internal/ui/model/mode_banner_test.go)
- [internal/ui/model/pills.go](internal/ui/model/pills.go)
- [internal/ui/model/pills_queue_test.go](internal/ui/model/pills_queue_test.go)
- [internal/ui/model/status.go](internal/ui/model/status.go)
- [internal/ui/model/status_test.go](internal/ui/model/status_test.go)
- [internal/ui/model/status_ttl_test.go](internal/ui/model/status_ttl_test.go)
- [internal/ui/model/ui.go](internal/ui/model/ui.go)
- [internal/ui/model/ui_test.go](internal/ui/model/ui_test.go)
- [internal/ui/styles/quickstyle.go](internal/ui/styles/quickstyle.go)
- [internal/ui/styles/styles.go](internal/ui/styles/styles.go)
- [internal/ui/styles/themes.go](internal/ui/styles/themes.go)
- [internal/ui/util/util.go](internal/ui/util/util.go)

</details>



## Purpose and Scope
This page documents the chat display subsystem in `crush`, covering the `Chat` model that manages the scrollable list of message items, viewport and scroll state, message population methods (`SetMessages`, `AppendMessages`), draw caching, animation ticks, follow-mode auto-scroll, the pills subsystem (todos and prompt queue), and status bar integration.

---

## 1. Overview and Architecture

The chat display is a high-level UI component bridging raw `message.Message` entities and the Bubble Tea rendering loop. It is primarily implemented in `internal/ui/model/chat.go` and relies on a specialized `list.List` engine for vertical stacking, lazy rendering, and keyboard/mouse focus management.

| Component / Type | Role & Code Entity |
|---|---|
| `Chat` | Controller model managing a `list.List`, item maps, scroll state, and draw caches. [`internal/ui/model/chat.go:88-160`]() |
| `MessageItem` | Interface implemented by renderable chat entries (`UserMessageItem`, `AssistantMessageItem`, tool items, etc.). [`internal/ui/chat/messages.go:55-61`]() |
| `list.List` | Core vertical stacking and viewport virtualization engine. [`internal/ui/model/chat.go:92`]() |
| `chatDrawCache` | Memoization buffer storing rendered ANSI strings and pre-decoded screens to optimize redraw performance. [`internal/ui/model/chat.go:145-146`]() |
| `Anim` | Step-driven animation engine for spinners and status labels. [`internal/ui/chat/tools.go:206-212`]() |

### System-to-Code Architecture

The following diagram bridges natural language subsystem concepts to their concrete code entities within `crush`:

```mermaid
classDiagram
    class UI {
        +chat *Chat
        +status *Status
        +Update(msg tea.Msg)
    }
    class Chat {
        -list *list.List
        -idInxMap map[string]int
        -follow bool
        -drawCache *chatDrawCache
        +SetMessages(items ...MessageItem)
        +Draw(scr uv.Screen, area uv.Rectangle)
    }
    class Status {
        -help help.Model
        -msg util.InfoMsg
        +Draw(scr uv.Screen, area uv.Rectangle)
    }
    class Anim {
        -step atomic.Int64
        -id string
        +Advance() bool
        +Render() string
    }
    class chatDrawCache {
        +rendered string
        +method ansi.Method
        +buf *uv.Buffer
    }
    UI *-- Chat
    UI *-- Status
    Chat *-- list_List : "contains"
    Chat o-- chatDrawCache : "memoizes"
    Chat o-- Anim : "drives via ticks"
```
Sources: [`internal/ui/model/ui.go:214-220`](), [`internal/ui/model/chat.go:88-174`](), [`internal/ui/chat/tools.go:206-212`](), [`internal/ui/model/status.go:23-37`]()

---

## 2. Message Items Management and Data Flow

The `Chat` struct tracks message items and maps message identifiers to their index via `idInxMap` [`internal/ui/model/chat.go:91-93`]. This allows O(1) lookups when updating specific items during streaming or tool execution without full list scans.

### Message Operations
- **`SetMessages` / `AppendMessages`**: Replaces or extends the underlying item collection in `list.List` [`internal/ui/model/chat.go:88-140`].
- **Item Caching & Invalidation**: Rendered content is cached per item using `cachedMessageItem` (`internal/ui/chat/messages.go:204-206`), and cleared via `ClearItemCaches` when themes change or states invalidate (`internal/ui/chat/messages.go:165-196`).

```mermaid
sequenceDiagram
    participant UI as "UI.Update()"
    participant Chat as "Chat"
    participant List as "list.List"
    participant Item as "MessageItem"

    alt "Batch Set"
        UI->>Chat: "SetMessages(items)"
        Chat->>List: "SetItems(items)"
    else "Incremental Append"
        UI->>Chat: "AppendMessages(items)"
        Chat->>List: "AppendItems(items)"
    else "In-Place Update"
        UI->>Chat: "UpdateMessage(id, newItem)"
        Chat->>Chat: "Lookup idInxMap[id]"
        Chat->>List: "SetItem(idx, newItem)"
    end
    Note over Chat,List: "Triggers version bump & invalidates draw cache"
```
Sources: [`internal/ui/model/chat.go:88-160`](), [`internal/ui/chat/messages.go:165-206`]()

---

## 3. Viewport, Scroll State, and Follow-Mode Auto-Scroll

The `Chat` model maintains scroll position and tracking flags to decide whether new content should automatically pull the viewport down.

### Follow Mode Mechanics
- **`follow` flag**: Determines whether the view automatically scrolls to the bottom on new messages or view resizes [`internal/ui/model/chat.go:136-138`].
- **Auto-Scroll Triggers**:
  - Calling `ScrollToBottom()` anchors the view to the end of the conversation and re-enables `follow` mode [`internal/ui/model/pills.go:179-181`].
  - User-initiated scrolling via `ScrollBy()` or mouse wheel disengages `follow` unless the user scrolls all the way back down [`internal/ui/model/layout_test.go:147-187`].
  - Layout adjustments (such as toggling or auto-expanding the pills panel) preserve `follow` anchoring when active [`internal/ui/model/pills.go:207-209`].

Sources: [`internal/ui/model/chat.go:136-138`](), [`internal/ui/model/pills.go:179-210`](), [`internal/ui/model/layout_test.go:147-187`]()

---

## 4. Animation Pipeline and Ticks

Animations (such as loading spinners and thinking indicators) are driven by explicit tick loops [`internal/ui/chat/messages.go:33-41`]. 

### Implementation Details: `Animatable` and Ticks
- **Step-Driven Rendering**: Items implement the `Animatable` interface (`internal/ui/chat/messages.go:33-41`), relying on explicit `Advance()` calls driven by the UI update loop.
- **Visibility Optimization**: `Chat` tracks running animations and propagates ticks only to items currently visible within the viewport, halting CPU consumption for off-screen items.

```mermaid
flowchart TD
    Tick["Tea.Tick (FrameInterval)"] --> UIUpdate["UI.Update(anim.StepMsg)"]
    UIUpdate --> ChatAdvance["Chat.AdvanceAnimations()"]
    ChatAdvance --> VisibleCheck{Item Visible?}
    VisibleCheck -->|Yes| ItemAdvance["Anim.Advance()"]
    VisibleCheck -->|No| Skip["Skip Tick"]
    ItemAdvance --> BumpVersion["Item.Bump()"]
    BumpVersion --> InvalidateCache["Invalidate chatDrawCache"]
```
Sources: [`internal/ui/chat/messages.go:33-41`](), [`internal/ui/model/chat.go:88-111`]()

---

## 5. High-Performance Rendering and Draw Caching

To maintain high frame rates during complex AI streaming and window resizing, `crush` implements a multi-tier caching strategy.

### 1. Resize Suppression and Warming
- **`resizing` flag**: Suppresses O(N) total-height scans during active drag-resizing, reflowing only visible items [`internal/ui/model/chat.go:157-164`].
- **`chatWarmMsg`**: Drives incremental cache-warming steps (`warmBatchSize = 25` items per batch) after a resize settles (`resizeSettleDuration = 120ms`), spreading rendering load across frames [`internal/ui/model/chat.go:52-78`].

### 2. Chat Draw Cache (`chatDrawCache`)
- Memoizes the decoded form of the last `list.Render` output [`internal/ui/model/chat.go:145-146`].
- **Performance Benefit**: Skips the expensive ANSI re-parsing performed by `uv.StyledString.Draw` on every frame if the rendered string and `ansi.Method` are byte-identical, reducing draw cost to an O(cells) buffer copy [`internal/ui/model/chat.go:169-174`].

Sources: [`internal/ui/model/chat.go:52-78`], [`internal/ui/model/chat.go:145-174`]()

---

## 6. Pills Subsystem: Todos and Prompt Queue

The pills panel appears above the chat input area, displaying active task progress (Todos) and pending prompt queue counts [`internal/ui/model/pills.go:25-130`].

### Pill Components
- **`queuePill`**: Renders gradient triangles and the number of queued prompts [`internal/ui/model/pills.go:51-63`].
- **`todoPill`**: Displays task completion ratios (`completed/total`) and the currently executing task description alongside an active spinner [`internal/ui/model/pills.go:65-107`].
- **Expansion & Focus**: Users can toggle expansion using `TogglePills` (`ctrl+t` / `ctrl+space`) or switch between todo and queue sections using left/right arrow keys when expanded [`internal/ui/model/keys.go:217-232`], [`internal/ui/model/pills.go:185-220`].
- **Auto-Expansion**: If terminal height is sufficient (`pillsHeightReasonableTerminalHeight = 40`) and incomplete todos or queued prompts exist, the panel auto-expands on startup [`internal/ui/model/pills.go:145-183`].

Sources: [`internal/ui/model/pills.go:25-220`](), [`internal/ui/model/keys.go:217-232`]()

---

## 7. Status Bar and Help Model

The `Status` struct manages the status bar rendered at the bottom of the TUI, combining Bubble Tea's `help.Model` with mode badges and temporary notification banners [`internal/ui/model/status.go:23-37`].

### Key Responsibilities
- **Mode Badges**: Renders plan mode (`uiInputModePlan`) or YOLO mode indicators with consistent padding and insets [`internal/ui/model/status.go:71-90`].
- **Help Integration**: Dynamically computes available width based on active badges and renders keybinding hints [`internal/ui/model/status.go:93-136`].
- **Info Messages (`util.InfoMsg`)**: Displays transient notification banners (errors, warnings, updates, success states) with specific styling and TTL-based clearing [`internal/ui/model/status.go:137-187`].

Sources: [`internal/ui/model/status.go:23-187`]()

---

# Page: Message Rendering

# Message Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/config/theme_config_test.go](internal/config/theme_config_test.go)
- [internal/ui/chat/bash.go](internal/ui/chat/bash.go)
- [internal/ui/chat/bash_test.go](internal/ui/chat/bash_test.go)
- [internal/ui/chat/diagnostics.go](internal/ui/chat/diagnostics.go)
- [internal/ui/chat/fetch.go](internal/ui/chat/fetch.go)
- [internal/ui/chat/file.go](internal/ui/chat/file.go)
- [internal/ui/chat/generic.go](internal/ui/chat/generic.go)
- [internal/ui/chat/incremental_glamour_test.go](internal/ui/chat/incremental_glamour_test.go)
- [internal/ui/chat/lsp_restart.go](internal/ui/chat/lsp_restart.go)
- [internal/ui/chat/mcp.go](internal/ui/chat/mcp.go)
- [internal/ui/chat/references.go](internal/ui/chat/references.go)
- [internal/ui/chat/search.go](internal/ui/chat/search.go)
- [internal/ui/chat/streaming_markdown.go](internal/ui/chat/streaming_markdown.go)
- [internal/ui/chat/streaming_thinking_bench_test.go](internal/ui/chat/streaming_thinking_bench_test.go)
- [internal/ui/chat/todos.go](internal/ui/chat/todos.go)
- [internal/ui/chat/user_render_test.go](internal/ui/chat/user_render_test.go)
- [internal/ui/common/chromastyle.go](internal/ui/common/chromastyle.go)
- [internal/ui/common/diff.go](internal/ui/common/diff.go)
- [internal/ui/common/highlight.go](internal/ui/common/highlight.go)
- [internal/ui/common/markdown.go](internal/ui/common/markdown.go)
- [internal/ui/common/theme_test.go](internal/ui/common/theme_test.go)
- [internal/ui/diffview/diffview.go](internal/ui/diffview/diffview.go)
- [internal/ui/diffview/udiff_test.go](internal/ui/diffview/udiff_test.go)
- [internal/ui/model/renderbench_test.go](internal/ui/model/renderbench_test.go)
- [internal/ui/xchroma/chroma.go](internal/ui/xchroma/chroma.go)
- [internal/ui/xchroma/chroma_test.go](internal/ui/xchroma/chroma_test.go)
- [internal/ui/xchroma/zod_test.go](internal/ui/xchroma/zod_test.go)

</details>



This document details how chat messages are rendered within the Crush TUI. It covers the `MessageItem` interface and its concrete implementations (user, assistant, and tool message items), the base tool infrastructure (`baseToolMessageItem` and `ToolRenderer`), markdown rendering pipelines, streaming markdown optimizations, syntax highlighting engines, and truncation/expansion mechanisms.

## Message Item Architecture

The message rendering subsystem transforms domain message structures into visual representations suitable for terminal display. The architecture centers around the `MessageItem` interface, which extends list rendering and event management traits [internal/ui/chat/messages.go:53-57]().

Title: "Message Item Type Hierarchy"
```mermaid
graph TB
    MessageItem["MessageItem"] --> ListItem["list.Item"]
    MessageItem --> RawRenderable["list.RawRenderable"]
    MessageItem --> Identifiable["Identifiable"]
    
    HighlightableMessageItem["HighlightableMessageItem"]
    FocusableMessageItem["FocusableMessageItem"]
    
    MessageItem --> HighlightableMessageItem
    MessageItem --> FocusableMessageItem
    
    UserMessageItem["UserMessageItem"]
    AssistantMessageItem["AssistantMessageItem"]
    baseToolMessageItem["baseToolMessageItem"]
    
    MessageItem -.-> UserMessageItem
    MessageItem -.-> AssistantMessageItem
    MessageItem -.-> baseToolMessageItem
    
    ToolMessageItem["ToolMessageItem"]
    baseToolMessageItem --> ToolMessageItem
    
    BashToolMessageItem["BashToolMessageItem"]
    EditToolMessageItem["EditToolMessageItem"]
    ViewToolMessageItem["ViewToolMessageItem"]
    
    ToolMessageItem -.-> BashToolMessageItem
    ToolMessageItem -.-> EditToolMessageItem
    ToolMessageItem -.-> ViewToolMessageItem
```
Sources: [internal/ui/chat/messages.go:53-57](), [internal/ui/chat/user.go:25-34](), [internal/ui/chat/assistant.go:172-190](), [internal/ui/chat/tools.go:43-55]()

## Natural Language to Code Entity Space: Markdown & Highlighting

The following mapping associates high-level markdown and highlighting capabilities with their underlying Go symbols.

Title: "Markdown and Highlighting Subsystem Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        StandardMarkdown["Standard Markdown Rendering"]
        UserInputMarkdown["User Prompt Markdown"]
        QuietMarkdown["Quiet Text Styling"]
        CodeSyntaxHighlight["Code Syntax Highlighting"]
    end

    subgraph "Code Entity Space"
        MarkdownRenderer["common.MarkdownRenderer()"]
        UserMarkdownRenderer["common.UserMarkdownRenderer()"]
        QuietMarkdownRenderer["common.QuietMarkdownRenderer()"]
        SyntaxHighlight["common.SyntaxHighlight()"]
    end

    StandardMarkdown --> MarkdownRenderer
    UserInputMarkdown --> UserMarkdownRenderer
    QuietMarkdown --> QuietMarkdownRenderer
    CodeSyntaxHighlight --> SyntaxHighlight
```
Sources: [internal/ui/common/markdown.go:143-167](), [internal/ui/common/markdown.go:169-180](), [internal/ui/common/highlight.go:17-28]()

## Markdown Renderers & Syntax Highlighting

Crush utilizes Glamour (`charm.land/glamour/v2`) wrapped via helper functions in [internal/ui/common/markdown.go]() to render markdown text.

- **`MarkdownRenderer`**: Configured with theme markdown styles, word wrapping, and the custom `"crush"` Chroma formatter [internal/ui/common/markdown.go:143-167]().
- **`UserMarkdownRenderer`**: Configured with `glamour.WithPreservedNewLines()` so that raw newlines typed by users in textareas remain preserved rather than collapsed into soft breaks [internal/ui/common/markdown.go:169-180]().
- **Code Block Slots**: To avoid data races in Chroma's global registry during parallel rendering, code blocks utilize a pinned array of placeholder styles assigned round-robin [internal/ui/common/markdown.go:41-70]().

Syntax highlighting is executed via [internal/ui/common/highlight.go]() using Chroma (`github.com/alecthomas/chroma/v2`). `SyntaxHighlight` matches file extensions to lexers, falls back to content analysis or a default fallback lexer, and formats tokens using terminal color capabilities [internal/ui/common/highlight.go:17-28]().

Sources: [internal/ui/common/markdown.go:41-180](), [internal/ui/common/highlight.go:17-64]()

## Streaming Markdown Optimization

To maintain 60fps performance during active assistant response streaming, `streamingMarkdown` ([internal/ui/chat/streaming_markdown.go:35-54]()) caches stable prefix renders.

- **Safe Boundaries**: Detects safe parsing boundaries immediately after blank lines where no markdown constructs (such as fenced code blocks, lists, or tables) remain open [internal/ui/chat/streaming_markdown.go:11-24]().
- **Incremental Glue**: Reuses the pre-rendered stable prefix (`stablePrefixRender`) and only computes the render for the trailing delta chunk, concatenating them without incurring full-document re-parsing costs [internal/ui/chat/streaming_markdown.go:120-158]().

Sources: [internal/ui/chat/streaming_markdown.go:35-158]()

## User and Assistant Message Renderers

### User Message Rendering
`UserMessageItem` manages user inputs [internal/ui/chat/user.go:25-34]():
- Renders text via `UserMarkdownRenderer` [internal/ui/chat/user.go:76-80]().
- Handles attached files and skills [internal/ui/chat/user.go:69-74](), [internal/ui/chat/user.go:163-174]().

### Assistant Message Rendering
`AssistantMessageItem` renders assistant outputs, reasoning blocks, and refusal states [internal/ui/chat/assistant.go:175-191]():
- **Thinking View Modes**: Implements a three-state toggle machine (`thinkingCollapsed`, `thinkingTailWindow`, `thinkingFullExpanded`) for long reasoning traces [internal/ui/chat/assistant.go:59-65]().
- **Sectioned Caching**: Employs `assistantSection` per-block caches keyed by FNV-64 hashes of source strings and dimensions, ensuring that live content updates do not invalidate static thinking blocks [internal/ui/chat/assistant.go:77-106]().

Sources: [internal/ui/chat/user.go:25-174](), [internal/ui/chat/assistant.go:59-191]()

## Tool Message Rendering (`ToolRenderer` & `baseToolMessageItem`)

Tool calls are rendered via implementations of the `ToolRenderer` interface [internal/ui/chat/tools.go:134-137]().

Title: "Tool Rendering Data Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        ToolExecution["Tool Execution Lifecycle"]
        ToolRendering["Tool Message Rendering"]
    end

    subgraph "Code Entity Space"
        ToolRenderOpts["chat.ToolRenderOpts"]
        ToolRenderer["chat.ToolRenderer"]
        BaseToolMessageItem["chat.baseToolMessageItem"]
        BashToolRenderContext["chat.BashToolRenderContext"]
    end

    ToolExecution --> ToolRenderOpts
    ToolRendering --> ToolRenderer
    ToolRenderer -.implemented by.-> BashToolRenderContext
    BaseToolMessageItem --> ToolRenderer
```
Sources: [internal/ui/chat/tools.go:43-137](), [internal/ui/chat/bash.go:43-48]()

The `baseToolMessageItem` embedded struct provides shared state management:
- **`ToolStatus`**: Tracks progress (`ToolStatusAwaitingPermission`, `ToolStatusRunning`, `ToolStatusSuccess`, `ToolStatusError`, `ToolStatusCanceled`) [internal/ui/chat/tools.go:43-52]().
- **Animations**: Integrates with `anim.Anim` for active spinners [internal/ui/chat/tools.go:168-171]().
- **Width Capping**: Enforces capped width restrictions for standard tools while allowing full-width rendering for diff views [internal/ui/chat/tools.go:183-184]().

Sources: [internal/ui/chat/tools.go:43-184]()

## Specific Tool Message Types & Truncation/Expansion

Crush provides dedicated render contexts for each tool type:

| Tool Name | Message Item / Renderer | Key Rendering Features |
|-----------|------------------------|------------------------|
| `bash` | `BashToolMessageItem` / `BashToolRenderContext` | Command syntax highlighting, background job status, and truncated output bodies [internal/ui/chat/bash.go:22-48]() |
| `job_output` | `JobOutputToolMessageItem` / `JobOutputToolRenderContext` | Background shell job stream output rendering [internal/ui/chat/bash.go:185-208]() |
| `view` | `ViewToolMessageItem` / `ViewToolRenderContext` | Pretty path display, syntax-highlighted code chunks, and image rendering via MIME types [internal/ui/chat/file.go:18-36]() |
| `write` / `edit` | `WriteToolMessageItem` / `EditToolMessageItem` | Full-width unified diff views for edits, error metadata handling, and content previews [internal/ui/chat/file.go:104-191]() |
| `glob` / `grep` / `ls` | `GlobToolMessageItem`, `GrepToolMessageItem`, `LSToolMessageItem` | Pattern parameter formatting, path abbreviation, and plain content body wrapping [internal/ui/chat/search.go:16-207]() |
| `mcp` | `MCPToolMessageItem` / `MCPToolRenderContext` | Namespace splitting (`mcp_server_tool`), parameter json formatting, and result text rendering [internal/ui/chat/mcp.go:12-30]() |
| `todos` | `TodosToolMessageItem` / `TodosToolRenderContext` | Todo completion ratios, active task notes, status sorting, and item list formatting [internal/ui/chat/todos.go:20-38]() |
| `diagnostics` | `DiagnosticsToolMessageItem` / `DiagnosticsToolRenderContext` | Project or file path diagnostics formatting and output body rendering [internal/ui/chat/diagnostics.go:16-35]() |

Sources: [internal/ui/chat/bash.go:22-208](), [internal/ui/chat/file.go:18-191](), [internal/ui/chat/search.go:16-207](), [internal/ui/chat/mcp.go:12-30](), [internal/ui/chat/todos.go:20-38](), [internal/ui/chat/diagnostics.go:16-35]()

---

# Page: Mouse Interaction

# Mouse Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/clipboard/clipboard.go](internal/clipboard/clipboard.go)
- [internal/clipboard/clipboard_not_supported.go](internal/clipboard/clipboard_not_supported.go)
- [internal/clipboard/clipboard_supported.go](internal/clipboard/clipboard_supported.go)
- [internal/ui/attachments/attachments.go](internal/ui/attachments/attachments.go)
- [internal/ui/attachments/attachments_test.go](internal/ui/attachments/attachments_test.go)
- [internal/ui/chat/prefix_cache_test.go](internal/ui/chat/prefix_cache_test.go)
- [internal/ui/chat/version_bump_test.go](internal/ui/chat/version_bump_test.go)
- [internal/ui/common/common.go](internal/ui/common/common.go)
- [internal/ui/dialog/dialog.go](internal/ui/dialog/dialog.go)
- [internal/ui/dialog/overlay_test.go](internal/ui/dialog/overlay_test.go)
- [internal/ui/dialog/quit.go](internal/ui/dialog/quit.go)
- [internal/ui/model/attachments_mouse_test.go](internal/ui/model/attachments_mouse_test.go)
- [internal/ui/model/permission_test.go](internal/ui/model/permission_test.go)
- [internal/ui/model/textarea_selection_test.go](internal/ui/model/textarea_selection_test.go)

</details>



This page documents how the crush TUI handles mouse events: the event types processed, routing priority between dialogs and chat, coordinate translation, click-timing logic for text highlighting and clipboard copy, attachment hit-testing, and focus management.

For context on the broader TUI model and focus states, see page [5.1 TUI Architecture](). For the chat component that receives translated mouse coordinates, see page [5.2 Chat Display]().

---

## Overview

Mouse handling is orchestrated within `UI.Update()` in `internal/ui/model/ui.go`. The `UI` struct intercepts Bubble Tea mouse message types — such as `tea.MouseClickMsg`, `tea.MouseMotionMsg`, `tea.MouseReleaseMsg`, and `tea.MouseWheelMsg` — along with internal messages like `DelayedClickMsg`. All raw mouse types follow a strict priority rule where active modal dialogs managed by the overlay stack absorb mouse events first, while the chat area only receives events when no dialog is open and the UI state is set to chat mode.

Sources: [internal/ui/model/ui.go:581-700](), [internal/ui/model/chat.go:27-33]()

---

## Event Routing Priority

The routing pipeline ensures that modal dialogs have the highest priority, followed by focus determination, and finally sub-component interaction.

```mermaid
graph TD
    RawEvent["tea.MouseClickMsg / tea.MouseMotionMsg / tea.MouseReleaseMsg / tea.MouseWheelMsg"] --> HasDialog["overlay.HasDialogs()"]
    HasDialog -- "yes" --> DialogUpdate["overlay.Update(msg)"]
    HasDialog -- "no" --> StateCheck{"m.state == uiChat"}
    StateCheck -- "no" --> Ignored["Ignore Event"]
    StateCheck -- "yes" --> FocusHandler["m.handleClickFocus(msg)"]
    FocusHandler --> CoordAdjust["Translate to Local Space"]
    CoordAdjust --> ChatHandler["Chat.HandleMouseDown / Drag / Up or ScrollByAndAnimate"]
```
*Figure 5.4.1: Code Entity Mapping for Mouse Event Routing Flow (`internal/ui/model/ui.go` and `internal/ui/model/chat.go`)*

Sources: [internal/ui/model/ui.go:581-700](), [internal/ui/model/ui.go:967-983](), [internal/ui/model/chat.go:27-33]()

---

## Message Types and Their Handlers

| Bubble Tea message | Condition guard | Primary action |
|---|---|---|
| `tea.MouseClickMsg` | Not in dialog, state `uiChat` | `handleClickFocus`, then `Chat.HandleMouseDown(x, y)` |
| `tea.MouseMotionMsg` | Not in dialog, state `uiChat` | Edge-scroll detection, then `Chat.HandleMouseDrag(x, y)` |
| `tea.MouseReleaseMsg` | Not in dialog, state `uiChat` | `Chat.HandleMouseUp(x, y)`, schedule highlight copy check |
| `tea.MouseWheelMsg` | Not in dialog, state `uiChat` | `Chat.ScrollByAndAnimate(±MouseScrollThreshold)` |
| `DelayedClickMsg` | None | `Chat.HandleDelayedClick(msg)` |

Sources: [internal/ui/model/ui.go:581-700](), [internal/ui/model/chat.go:27-33]()

---

## Coordinate Translation

The chat component occupies a specific sub-region of the terminal defined by the layout. Before forwarding mouse positions to the `Chat` model, `UI.Update()` translates terminal coordinates into the chat's local coordinate space by subtracting the origin of the main layout rectangle.

```mermaid
graph LR
    Terminal["TerminalCoords\nmsg.X, msg.Y"] --> SidebarCheck{"image.Pt(msg.X, msg.Y).In(m.layout.sidebar)"}
    SidebarCheck -- "yes" --> Skip["Skip Processing"]
    SidebarCheck -- "no" --> Subtract["x = msg.X - layout.main.Min.X\ny = msg.Y - layout.main.Min.Y"]
    Subtract --> ChatCall["Chat.HandleMouseDown(x, y)\nChat.HandleMouseDrag(x, y)\nChat.HandleMouseUp(x, y)"]
```
*Figure 5.4.2: Code Entity Mapping for Coordinate Translation (`internal/ui/model/ui.go`)*

Sidebar clicks are explicitly filtered out using `image.Pt(msg.X, msg.Y).In(m.layout.sidebar)`, decoupling the `Chat` component from global terminal coordinates.

Sources: [internal/ui/model/ui.go:593-606](), [internal/ui/model/ui.go:639-643](), [internal/ui/model/ui.go:654-659]()

---

## Focus Management on Click

The `handleClickFocus` function determines which sub-component (`uiFocusEditor` or `uiFocusMain`) receives keyboard focus based on the click location.

```mermaid
graph TD
    ClickMsg["tea.MouseClickMsg"] --> NotChat{"m.state != uiChat"}
    NotChat -- "yes" --> NoOp["return nil"]
    NotChat -- "no" --> InSidebar{"Pt in layout.sidebar"}
    InSidebar -- "yes" --> NoOp
    InSidebar -- "no" --> InEditor{"Pt in layout.editor\n&& focus != uiFocusEditor"}
    InEditor -- "yes" --> FocusEditor["m.focus = uiFocusEditor\ntextarea.Focus()\nChat.Blur()"]
    InEditor -- "no" --> InMain{"Pt in layout.main\n&& focus != uiFocusMain"}
    InMain -- "yes" --> FocusMain["m.focus = uiFocusMain\ntextarea.Blur()\nChat.Focus()"]
    InMain -- "no" --> NoOp
```
*Figure 5.4.3: Focus Management Logic on Mouse Click (`internal/ui/model/ui.go`)*

Focus transitions call `.Focus()` or `.Blur()` on the `textarea` and `Chat` models to update internal states and visual styles.

Sources: [internal/ui/model/ui.go:967-983](), [internal/ui/model/ui.go:92-104]()

---

## Attachment Hit-Testing

The `attachments.Attachments` component handles mouse clicks on file attachment chips shown within the editor area. The `HandleClick(x)` method performs a hit-test against the `bounds` of the remove buttons (`✕`) recorded during the most recent render frame [internal/ui/attachments/attachments.go:86-96]().

```mermaid
graph LR
    Click["tea.MouseClickMsg"] --> InEditor{"Pt in layout.editor"}
    InEditor -- "yes" --> YCheck{"msg.Y == layout.editor.Min.Y"}
    YCheck -- "yes" --> HitTest["Renderer.HitTestRemove(m.list, x)"]
    HitTest -- "idx >= 0" --> Remove["slices.Delete(m.list, idx, idx+1)"]
```
*Figure 5.4.4: Attachment Hit-Testing Flow (`internal/ui/attachments/attachments.go`)*

Attachment clicks are ignored when an inline form dialog or prompt is active, ensuring input separation [internal/ui/model/attachments_mouse_test.go:43-62](). Additionally, hit-testing strictly validates that the click originates from the left mouse button [internal/ui/model/attachments_mouse_test.go:64-91]().

Sources: [internal/ui/attachments/attachments.go:81-96](), [internal/ui/attachments/attachments.go:219-228](), [internal/ui/model/attachments_mouse_test.go:43-91]()

---

## Text Highlight, Multi-Click, and Clipboard Copy

Crush implements single, double, and triple-click detection to facilitate text selection and copying within the chat display.

1. **Click Timing**: Double-click thresholds are configured to prevent selection conflicts [internal/ui/model/chat.go:21-33]().
2. **Highlight Selection**: Drag operations update the selection range, processed via `list.HighlightContent` in `internal/ui/list/highlight.go`. Markdown formatting elements such as codespan padding and non-breaking spaces are handled specifically during extraction to ensure the copied text matches raw source semantics.
3. **Clipboard Integration**: Once text is highlighted and released, the content is dispatched to the system clipboard via `clipboard.WriteText` [internal/clipboard/clipboard.go:36-42](), backed by platform-specific safeguards [internal/clipboard/clipboard_supported.go:34-48]().

```mermaid
sequenceDiagram
    participant User
    participant UI as "UI.Update()"
    participant Chat as "Chat"
    participant Tick as "tea.Tick"

    User->>UI: tea.MouseClickMsg
    UI->>UI: "m.lastClickTime = time.Now()"
    UI->>Chat: "HandleMouseDown(x, y)"

    User->>UI: tea.MouseReleaseMsg
    UI->>Chat: "HandleMouseUp(x, y)"
    Chat-->>UI: "handled=true"
    UI->>Chat: "HasHighlight()"
    Chat-->>UI: "true"
    UI->>Tick: "tea.Tick(doubleClickThreshold, fn)"

    Tick-->>UI: "timer fires"
    UI->>UI: "time.Since(lastClickTime) >= doubleClickThreshold?"
    alt "single click"
        UI->>UI: "return copyChatHighlightMsg{}"
    else "double-click"
        UI->>UI: "return nil (suppress copy)"
    end
```
*Figure 5.4.5: Selection and Clipboard Copy Sequence (`internal/ui/model/ui.go` and `internal/clipboard/clipboard.go`)*

Sources: [internal/ui/model/ui.go:646-667](), [internal/ui/model/chat.go:21-33](), [internal/clipboard/clipboard.go:36-42](), [internal/clipboard/clipboard_supported.go:34-48]()

---

## Mouse Wheel Scrolling

The `Chat` component handles scrolling via `tea.MouseWheelMsg`. Scrolling activity toggles scrollbar visibility and triggers dismissal timeouts.

| Button | Action |
|---|---|
| `tea.MouseWheelUp` | `Chat.list.ScrollUp()` |
| `tea.MouseWheelDown` | `Chat.list.ScrollDown()` |

Sources: [internal/ui/chat/prefix_cache_test.go:1-191](), [internal/ui/model/ui.go:668-700]()

---

# Page: Dialog System

# Dialog System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/clipboard/clipboard.go](internal/clipboard/clipboard.go)
- [internal/clipboard/clipboard_not_supported.go](internal/clipboard/clipboard_not_supported.go)
- [internal/clipboard/clipboard_supported.go](internal/clipboard/clipboard_supported.go)
- [internal/ui/common/common.go](internal/ui/common/common.go)
- [internal/ui/dialog/actions.go](internal/ui/dialog/actions.go)
- [internal/ui/dialog/api_key_input.go](internal/ui/dialog/api_key_input.go)
- [internal/ui/dialog/commands.go](internal/ui/dialog/commands.go)
- [internal/ui/dialog/commands_item.go](internal/ui/dialog/commands_item.go)
- [internal/ui/dialog/common.go](internal/ui/dialog/common.go)
- [internal/ui/dialog/dialog.go](internal/ui/dialog/dialog.go)
- [internal/ui/dialog/models.go](internal/ui/dialog/models.go)
- [internal/ui/dialog/models_item.go](internal/ui/dialog/models_item.go)
- [internal/ui/dialog/notifications.go](internal/ui/dialog/notifications.go)
- [internal/ui/dialog/overlay_test.go](internal/ui/dialog/overlay_test.go)
- [internal/ui/dialog/quit.go](internal/ui/dialog/quit.go)
- [internal/ui/dialog/reasoning.go](internal/ui/dialog/reasoning.go)
- [internal/ui/dialog/sessions.go](internal/ui/dialog/sessions.go)
- [internal/ui/dialog/sessions_item.go](internal/ui/dialog/sessions_item.go)
- [internal/ui/model/permission_test.go](internal/ui/model/permission_test.go)

</details>



This wiki page covers the modal dialog infrastructure in crush's TUI (`internal/ui/dialog/`), detailing the `Dialog` interface, the `Overlay` stack manager, the `Action` result type, and layout/rendering utilities. For specific dialog implementations such as Commands, Models, Sessions, and Permissions, refer to [5.6 Commands and Models Dialogs](). For the wider TUI architecture hosting the overlay, see [5.1 TUI Architecture]().

---

## Overview

All modal dialogs in crush reside in the `internal/ui/dialog` package. The system is responsible for three core requirements:

1. **Interface Contract** (`Dialog`) — Enforces that every modal panel implements uniform methods for identity, message handling, and drawing. [internal/ui/dialog/dialog.go:35-44]()
2. **Stack Management** (`Overlay`) — Manages an ordered stack of modal dialogs, routing Bubble Tea messages exclusively to the frontmost dialog while supporting features like input grace periods. [internal/ui/dialog/dialog.go:70-150]()
3. **Layout & Composition Utilities** — Provides rendering helpers, sizing calculators (`sizeDialogList`, `dialogInputTextWidth`), and layout composition utilities to build structured frames with titles, inputs, lists, scrollbars, and help footers. [internal/ui/dialog/common.go:23-130]()

The main TUI model owns a single `*dialog.Overlay` instance, intercepting Bubble Tea messages, delegating updates to the overlay stack, and translating returned `Action` values into commands or state mutations.

Sources: [internal/ui/dialog/dialog.go:35-91](), [internal/ui/dialog/common.go:23-130]()

---

## The `Dialog` Interface

**Source:** [internal/ui/dialog/dialog.go:35-44]()

```go
type Dialog interface {
	ID() string
	HandleMsg(msg tea.Msg) Action
	Draw(scr uv.Screen, area uv.Rectangle) *tea.Cursor
}
```

| Method | Purpose |
| :--- | :--- |
| `ID() string` | Returns a unique string identifier used to locate, bring-to-front, or close a specific dialog type in the stack. [internal/ui/dialog/dialog.go:37-37]() |
| `HandleMsg(msg tea.Msg) Action` | Processes a Bubble Tea message and returns an `Action` (or `nil`). The `Overlay` calls this only on the frontmost dialog. [internal/ui/dialog/dialog.go:38-40]() |
| `Draw(scr uv.Screen, area uv.Rectangle) *tea.Cursor` | Renders the dialog into a `uv.Screen` within the specified rectangle and returns the desired terminal cursor coordinate. [internal/ui/dialog/dialog.go:41-43]() |

An optional companion interface, `LoadingDialog`, extends `Dialog` with `StartLoading() tea.Cmd` and `StopLoading()` to handle asynchronous tasks like API verification. [internal/ui/dialog/dialog.go:47-50]()

Sources: [internal/ui/dialog/dialog.go:35-50]()

---

## The `Overlay` Stack

**Source:** [internal/ui/dialog/dialog.go:65-214]()

`Overlay` encapsulates a slice of `Dialog` instances (`dialogs []Dialog`). The last element in the slice acts as the active, frontmost modal dialog. [internal/ui/dialog/dialog.go:65-66]()

### Overlay Lifecycle Methods

| Method | Behavior |
| :--- | :--- |
| `NewOverlay(dialogs ...Dialog)` | Constructs an `Overlay` instance with an optional initial stack of dialogs. [internal/ui/dialog/dialog.go:87-92]() |
| `OpenDialog(dialog Dialog)` | Appends a new dialog to the back of the stack, promoting it to the active front dialog. [internal/ui/dialog/dialog.go:120-125]() |
| `OpenDialogWithGrace(dialog Dialog)` | Appends a dialog with an input grace period. Keystrokes are absorbed until the input has been quiet for `graceQuietPeriod` (425ms) or `graceMaxDelay` (1500ms) elapses. [internal/ui/dialog/dialog.go:60-68](), [internal/ui/dialog/dialog.go:137-150]() |
| `CloseDialog(dialogID string)` | Removes any dialog matching the given ID from the stack. [internal/ui/dialog/dialog.go:167-175]() |
| `CloseFrontDialog()` | Removes the current top (front) dialog from the stack. [internal/ui/dialog/dialog.go:177-183]() |
| `Dialog(dialogID string) Dialog` | Retrieves a dialog by its unique ID string, or `nil` if absent. [internal/ui/dialog/dialog.go:203-210]() |
| `HasDialogs() bool` | Reports whether any dialogs are currently open. [internal/ui/dialog/dialog.go:94-97]() |
| `ContainsDialog(dialogID string) bool` | Checks if a specific dialog ID is present in the stack. [internal/ui/dialog/dialog.go:110-118]() |

### Input Grace Period and Re-open Window
To protect asynchronous modals (such as permissions prompts) from capturing lingering keystrokes from a previously focused text editor or view, `OpenDialogWithGrace` initiates a quiet timer (`graceQuietPeriod` = 425ms, `graceMaxDelay` = 1500ms). During this grace interval, keystrokes are ignored. [internal/ui/dialog/dialog.go:60-68](), [internal/ui/dialog/dialog.go:137-150]()

However, if a dialog is closed and immediately reopened within `reopenGraceWindow` (500ms) with the same dialog ID (e.g., sequential permission requests), the grace period is bypassed to prevent input lag. [internal/ui/dialog/dialog.go:137-146](), [internal/ui/dialog/dialog.go:185-188]()

Sources: [internal/ui/dialog/dialog.go:65-212]()

---

## Dialog Stack Flow Diagram

Title: "Dialog Overlay Message Routing and Action Dispatch"

```mermaid
graph TD
    subgraph "Code Entity Space: internal/ui/model"
        UI["UI struct"]
        Update["Update(msg tea.Msg)"]
    end
    subgraph "Code Entity Space: internal/ui/dialog/dialog.go"
        Overlay["Overlay struct\n(dialogs []Dialog)"]
        D1["Dialog 1\n(bottom)"]
        DN["Dialog N\n(front/active)"]
    end
    subgraph "Code Entity Space: internal/ui/dialog/actions.go"
        Action["Action type\n(any)"]
    end

    UI -->|"m.dialog.Update(msg)"| Overlay
    Overlay -->|"HandleMsg(msg)"| DN
    DN -->|"Returns"| Action
    Update -->|"Switch action type"| Action
    Overlay --- D1
    Overlay --- DN
```

Sources: [internal/ui/dialog/dialog.go:65-212](), [internal/ui/dialog/actions.go:23-208]()

---

## The `Action` Type

**Source:** [internal/ui/dialog/actions.go:23-153]()

`Action` is defined as a general type alias: `type Action any`. Dialogs return actions upon processing messages, which the parent TUI model matches and executes. [internal/ui/dialog/dialog.go:31-32]()

| Action Type | Code Reference & Purpose |
| :--- | :--- |
| `ActionClose` | [internal/ui/dialog/actions.go:24-25]() — Signals the overlay to close the current dialog. |
| `ActionCmd` | [internal/ui/dialog/actions.go:229-234]() — Carries a `tea.Cmd` to be returned to the Bubble Tea runtime loop. |
| `ActionSelectSession` | [internal/ui/dialog/actions.go:35-38]() — Indicates a session has been chosen from `Session` (`sessions.go`). |
| `ActionSelectModel` | [internal/ui/dialog/actions.go:40-46]() — Updates the active provider/model in the configuration store (`models.go`). |
| `ActionPermissionResponse` | [internal/ui/dialog/actions.go:109-112]() — Submits user permission decisions (`permissions.go`). |
| `ActionRunCustomCommand` | [internal/ui/dialog/actions.go:131-137]() — Executes a user-defined custom command or skill. |
| `ActionRunMCPPrompt` | [internal/ui/dialog/actions.go:144-152]() — Triggers an MCP server prompt. |
| `ActionQuit` | [internal/ui/dialog/actions.go:27-28]() — Exits the application via `tea.QuitMsg`. |

Sources: [internal/ui/dialog/actions.go:23-234](), [internal/ui/dialog/dialog.go:31-32]()

---

## Layout and Composition Utilities

The `dialog` package provides helpers for screen positioning and content measurement:

* **`DrawCenter`** — Renders a string view centered inside a target `uv.Rectangle`. [internal/ui/dialog/quit.go:210-210]()
* **`DrawCenterCursor`** — Centers the dialog view and translates cursor coordinates relative to screen placement. [internal/ui/dialog/reasoning.go:207-209]()
* **`dialogInputTextWidth`** — Computes the width for a text input field, subtracting prompt widths, frame borders, and cursor padding. [internal/ui/dialog/common.go:23-29]()
* **`sizeDialogList`** — Calculates optimal filterable list dimensions, reserving scrollbar columns only when content overflows. [internal/ui/dialog/common.go:52-70]()
* **`joinScrollbar`** — Appends a vertical scrollbar using `common.Scrollbar` when content exceeds viewport bounds. [internal/ui/dialog/common.go:76-81]()
* **`InputCursor`** — Adjusts `tea.Cursor` positions to align correctly within padded dialog input elements. [internal/ui/dialog/common.go:177-179]()

Sources: [internal/ui/dialog/common.go:23-179](), [internal/ui/dialog/reasoning.go:188-205](), [internal/ui/dialog/quit.go:210-210]()

---

## Concrete Dialogs Architecture

Title: "Dialog Hierarchy and Concrete Implementations"

```mermaid
classDiagram
    class Dialog {
        <<interface>>
        +ID() string
        +HandleMsg(tea.Msg) Action
        +Draw(uv.Screen, uv.Rectangle) *tea.Cursor
    }
    class Commands {
        +ID() "commands"
    }
    class Models {
        +ID() "models"
    }
    class Session {
        +ID() "session"
    }
    class APIKeyInput {
        +ID() "api_key_input"
    }
    class Reasoning {
        +ID() "reasoning"
    }
    class Quit {
        +ID() "quit"
    }

    Dialog <|.. Commands
    Dialog <|.. Models
    Dialog <|.. Session
    Dialog <|.. APIKeyInput
    Dialog <|.. Reasoning
    Dialog <|.. Quit
```

Sources: [internal/ui/dialog/commands.go:20-44](), [internal/ui/dialog/models.go:70-76](), [internal/ui/dialog/sessions.go:21-36](), [internal/ui/dialog/api_key_input.go:31-35](), [internal/ui/dialog/reasoning.go:18-27](), [internal/ui/dialog/quit.go:15-16]()

---

# Page: Commands and Models Dialogs

# Commands and Models Dialogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/ui/dialog/actions.go](internal/ui/dialog/actions.go)
- [internal/ui/dialog/api_key_input.go](internal/ui/dialog/api_key_input.go)
- [internal/ui/dialog/auth_method.go](internal/ui/dialog/auth_method.go)
- [internal/ui/dialog/auth_method_test.go](internal/ui/dialog/auth_method_test.go)
- [internal/ui/dialog/commands.go](internal/ui/dialog/commands.go)
- [internal/ui/dialog/commands_item.go](internal/ui/dialog/commands_item.go)
- [internal/ui/dialog/common.go](internal/ui/dialog/common.go)
- [internal/ui/dialog/filepicker.go](internal/ui/dialog/filepicker.go)
- [internal/ui/dialog/inline_editor.go](internal/ui/dialog/inline_editor.go)
- [internal/ui/dialog/models.go](internal/ui/dialog/models.go)
- [internal/ui/dialog/models_item.go](internal/ui/dialog/models_item.go)
- [internal/ui/dialog/notifications.go](internal/ui/dialog/notifications.go)
- [internal/ui/dialog/oauth.go](internal/ui/dialog/oauth.go)
- [internal/ui/dialog/oauth_copilot.go](internal/ui/dialog/oauth_copilot.go)
- [internal/ui/dialog/oauth_hyper.go](internal/ui/dialog/oauth_hyper.go)
- [internal/ui/dialog/question_bar_wrap_test.go](internal/ui/dialog/question_bar_wrap_test.go)
- [internal/ui/dialog/question_choice_base.go](internal/ui/dialog/question_choice_base.go)
- [internal/ui/dialog/question_choice_base_test.go](internal/ui/dialog/question_choice_base_test.go)
- [internal/ui/dialog/question_confirm.go](internal/ui/dialog/question_confirm.go)
- [internal/ui/dialog/question_editor.go](internal/ui/dialog/question_editor.go)
- [internal/ui/dialog/question_form.go](internal/ui/dialog/question_form.go)
- [internal/ui/dialog/question_freetext.go](internal/ui/dialog/question_freetext.go)
- [internal/ui/dialog/question_multi.go](internal/ui/dialog/question_multi.go)
- [internal/ui/dialog/question_single.go](internal/ui/dialog/question_single.go)
- [internal/ui/dialog/reasoning.go](internal/ui/dialog/reasoning.go)
- [internal/ui/dialog/sessions.go](internal/ui/dialog/sessions.go)
- [internal/ui/dialog/sessions_item.go](internal/ui/dialog/sessions_item.go)
- [internal/ui/image/image.go](internal/ui/image/image.go)
- [internal/ui/image/image_test.go](internal/ui/image/image_test.go)

</details>



This page documents concrete dialog implementations located in `internal/ui/dialog/`: the Commands palette (`Commands`), Models picker (`Models`), Sessions manager (`Session`), API Key input (`APIKeyInput`), Reasoning effort selector (`Reasoning`), File picker with image preview (`FilePicker`), Permissions dialog with diff view (`Permissions`), auth method selection, OAuth device flows (`OAuth`), MCP authentication, and Question forms. It also details the `ListItem` interface and its concrete implementations (`SessionItem`, `ModelItem`, `CommandItem`, `ReasoningItem`), alongside the `Action` type routing mechanism.

For the base `Dialog` interface, modal overlay stack, and `RenderContext` layout utility, see **5.5 Dialog System**. For the searchable/filterable list components (`FilterableList`, `GroupedList`) used inside dialog viewports, see **5.7 List Components**.

---

## Purpose and Scope

Dialogs in Crush run as modal elements managed by the `Overlay` stack within the Bubble Tea application loop [internal/ui/dialog/commands.go:21-81](). They intercept keyboard and mouse messages via `HandleMsg(tea.Msg) Action` [internal/ui/dialog/actions.go:23-234](), modify local component state or return an `Action` instructing the parent UI model to perform workspace updates, configuration saves, or state transitions.

---

## Dialog Inventory

Each concrete dialog implements the `Dialog` interface and exposes a unique string constant ID used by the overlay stack to push, pop, or query instances.

| Struct | ID Constant | ID Value | Source File |
|---|---|---|---|
| `Commands` | `CommandsID` | `"commands"` | [internal/ui/dialog/commands.go:20-22]() |
| `Models` | `ModelsID` | `"models"` | [internal/ui/dialog/models.go:70-71]() |
| `Session` | `SessionsID` | `"session"` | [internal/ui/dialog/sessions.go:21-22]() |
| `APIKeyInput` | `APIKeyInputID` | `"api_key_input"` | [internal/ui/dialog/api_key_input.go:31-32]() |
| `Reasoning` | `ReasoningID` | `"reasoning"` | [internal/ui/dialog/reasoning.go:19-21]() |
| `FilePicker` | `FilePickerID` | `"filepicker"` | [internal/ui/dialog/filepicker.go:24]() |
| `Permissions` | `PermissionsID` | `"permissions"` | [internal/ui/dialog/permissions.go:22-23]() |
| `OAuth` | `OAuthID` | `"oauth"` | [internal/ui/dialog/oauth.go:49-50]() |

Sources: [internal/ui/dialog/commands.go:20-22](), [internal/ui/dialog/models.go:70-71](), [internal/ui/dialog/sessions.go:21-22](), [internal/ui/dialog/api_key_input.go:31-32](), [internal/ui/dialog/reasoning.go:19-21](), [internal/ui/dialog/filepicker.go:24](), [internal/ui/dialog/permissions.go:22-23](), [internal/ui/dialog/oauth.go:49-50]()

---

## Dialog Architecture & Code Entity Bridge (Bridge Diagram 1)

This diagram bridges user-facing dialog abstractions (Natural Language Space) to their exact Go struct definitions, interfaces, and file paths in the codebase (Code Entity Space).

```mermaid
classDiagram
    class UserFacingConcept["User-Facing Modal Dialogs"] {
        <<Concept>>
        +PaletteCommands
        +ModelSelection
        +SessionManagement
        +APIKeyCollection
        +OAuthDeviceFlow
        +ToolPermissions
    }

    class DialogInterface {
        <<interface>>
        +ID() string
        +HandleMsg(tea.Msg) Action
        +Draw(uv.Screen, uv.Rectangle) *tea.Cursor
    }

    class Commands {
        +com *common.Common
        +list *list.FilterableList
        +selected CommandType
        +ID() string "commands"
        +HandleMsg(msg) Action
    }

    class Models {
        +com *common.Common
        +modelType ModelType
        +list *ModelsList
        +ID() string "models"
        +HandleMsg(msg) Action
    }

    class Session {
        +com *common.Common
        +sessions []session.Session
        +sessionsMode sessionsMode
        +ID() string "session"
        +HandleMsg(msg) Action
    }

    class APIKeyInput {
        +com *common.Common
        +state APIKeyInputState
        +provider catwalk.Provider
        +ID() string "api_key_input"
        +HandleMsg(msg) Action
    }

    class OAuth {
        +com *common.Common
        +State OAuthState
        +oAuthProvider OAuthProvider
        +ID() string "oauth"
        +HandleMsg(msg) Action
    }

    UserFacingConcept --> DialogInterface : "implements"
    DialogInterface <|.. Commands : "internal/ui/dialog/commands.go"
    DialogInterface <|.. Models : "internal/ui/dialog/models.go"
    DialogInterface <|.. Session : "internal/ui/dialog/sessions.go"
    DialogInterface <|.. APIKeyInput : "internal/ui/dialog/api_key_input.go"
    DialogInterface <|.. OAuth : "internal/ui/dialog/oauth.go"
```

Sources: [internal/ui/dialog/commands.go:44-79](), [internal/ui/dialog/models.go:76-95](), [internal/ui/dialog/sessions.go:36-63](), [internal/ui/dialog/api_key_input.go:35-53](), [internal/ui/dialog/oauth.go:53-85]()

---

## Action Type System & Execution Bridge (Bridge Diagram 2)

Dialogs do not execute side effects directly; instead, they return an `Action` (`type Action any`) from their `HandleMsg` method [internal/ui/dialog/actions.go:23-234](). The parent UI loop type-switches on these actions to orchestrate state updates, database persistence, and network tasks.

```mermaid
graph TD
    UserAction["User Interaction (Key/Mouse)"] --> DialogHandleMsg["Dialog.HandleMsg(tea.Msg)"]
    DialogHandleMsg -->|Returns| ActionType["Action (any) type"]

    ActionType -->|ActionClose| PopOverlay["overlay.Pop()"]
    ActionType -->|ActionSelectModel| UpdateConfig["config.Store & Provider Update"]
    ActionType -->|ActionSelectSession| LoadSession["Workspace.LoadSession()"]
    ActionType -->|ActionChangeAPIKeyState| VerifyKey["APIKeyInput.verifyAPIKey()"]
    ActionType -->|ActionInitiateOAuth| StartPoller["OAuthProvider.startPolling()"]
    ActionType -->|ActionPermissionResponse| PermService["permission.Service.Resolve()"]

    subgraph "Code Entity Space"
        DialogHandleMsg
        PopOverlay
        UpdateConfig
        LoadSession
        VerifyKey
        StartPoller
        PermService
    end

    subgraph "Natural Language Space"
        UserAction
    end
```

Sources: [internal/ui/dialog/actions.go:23-234](), [internal/ui/dialog/models.go:170-210](), [internal/ui/dialog/sessions.go:150-216](), [internal/ui/dialog/api_key_input.go:104-139](), [internal/ui/dialog/oauth.go:154-245]()

---

## Commands Palette

`Commands` (ID: `"commands"`) provides a unified searchable palette for system actions, user-defined custom commands, and MCP prompts [internal/ui/dialog/commands.go:20-37]().

### Command Categories & Navigation
Users switch between command categories using `Tab` or `Shift+Tab` [internal/ui/dialog/commands.go:212-226]():
- **System**: Internal application commands (e.g., New Session, Toggle Thinking, YOLO mode) [internal/ui/dialog/commands.go:34]().
- **User**: Custom shell/prompt commands defined in user configuration [internal/ui/dialog/commands.go:35]().
- **MCP**: Prompts exposed by connected Model Context Protocol servers [internal/ui/dialog/commands.go:36]().

The dialog checks Docker MCP availability asynchronously via `dockerMCPAvailabilityCheckedMsg` to conditionally include Docker-related system commands [internal/ui/dialog/commands.go:40-42](), [internal/ui/dialog/commands.go:163-184]().

Sources: [internal/ui/dialog/commands.go:20-79](), [internal/ui/dialog/commands.go:163-245]()

---

## Models Dialog

`Models` (ID: `"models"`) is the provider model selector. It supports filtering models and toggling between large and small task model configurations [internal/ui/dialog/models.go:20-68](), [internal/ui/dialog/models.go:211-222]().

### Selection & Re-Authentication
Selecting a model returns an `ActionSelectModel` containing the selected `catwalk.Provider`, model identifier, and `config.SelectedModelType` [internal/ui/dialog/models.go:205-210](). Pressing `ctrl+e` triggers re-authentication by setting `ReAuthenticate: true` in the action payload [internal/ui/dialog/models.go:128-131](), [internal/ui/dialog/models.go:203-210]().

Sources: [internal/ui/dialog/models.go:20-68](), [internal/ui/dialog/models.go:128-222]()

---

## Sessions Manager Dialog

`Session` (ID: `"session"`) allows browsing, searching, switching, renaming, and deleting chat sessions within the workspace [internal/ui/dialog/sessions.go:21-63]().

### Operational Modes
The dialog operates in three distinct states [internal/ui/dialog/sessions.go:26-33]():
- `sessionsModeNormal`: Default browsing, filtering, and session selection mode [internal/ui/dialog/sessions.go:30]().
- `sessionsModeDeleting`: Confirmation prompt triggered via `ctrl+x` [internal/ui/dialog/sessions.go:31](), [internal/ui/dialog/sessions.go:189-194]().
- `sessionsModeUpdating`: Inline title renaming triggered via `ctrl+r` [internal/ui/dialog/sessions.go:32](), [internal/ui/dialog/sessions.go:186-188]().

Double-clicking an item in the list immediately selects and opens the corresponding session [internal/ui/dialog/sessions.go:24-25](), [internal/ui/dialog/sessions.go:211-215]().

Sources: [internal/ui/dialog/sessions.go:21-63](), [internal/ui/dialog/sessions.go:150-215]()

---

## Permissions Dialog

The `Permissions` dialog (ID: `"permissions"`) handles interactive authorization for tool execution requests.

### Diff and Split Views
When a tool call involves file modifications, the permissions dialog renders a structured diff view:
- **Split Mode**: Automatically enabled if terminal width exceeds `splitModeMinWidth` (140 columns) [internal/ui/dialog/permissions.go:47]().
- **Layout Toggling**: Users can switch between unified and split diff layouts using `t` [internal/ui/dialog/permissions.go:131-134]().
- **Fullscreen Toggle**: Users can toggle fullscreen inspection mode using `f` [internal/ui/dialog/permissions.go:135-138]().

Sources: [internal/ui/dialog/permissions.go:22-79](), [internal/ui/dialog/permissions.go:131-138]()

---

## API Key Input Dialog

`APIKeyInput` (ID: `"api_key_input"`) collects and verifies provider API keys [internal/ui/dialog/api_key_input.go:31-53]().

### Verification State Machine
1. **Initial**: User types or pastes an API key into `textinput.Model` [internal/ui/dialog/api_key_input.go:25](), [internal/ui/dialog/api_key_input.go:75-79]().
2. **Verifying**: State transitions to `APIKeyInputStateVerifying`, running a spinner and `verifyAPIKey` command [internal/ui/dialog/api_key_input.go:26](), [internal/ui/dialog/api_key_input.go:109-111]().
3. **Verified / Error**: On success, transitions to `APIKeyInputStateVerified` to persist the key; on failure, transitions to `APIKeyInputStateError` [internal/ui/dialog/api_key_input.go:27-29](), [internal/ui/dialog/api_key_input.go:220-224]().

Sources: [internal/ui/dialog/api_key_input.go:22-53](), [internal/ui/dialog/api_key_input.go:104-154]()

---

## Question Form Dialogs

The question subsystem presents structured forms prompted by the agent's question tool [internal/ui/dialog/question_form.go:32-65]().

### Question Types & Components
Each tab embeds an implementation of the underlying question responder [internal/ui/dialog/question_form.go:21-26]():
- `YesNo`: Boolean confirmation choice.
- `SingleChoice`: Single selection list.
- `MultiChoice`: Multiple selection list.
- `FreeText`: Freetext input handled via `InlineEditor`.

For multi-question workflows, a review confirmation component (`ConfirmComponent`) is automatically appended as the final tab [internal/ui/dialog/question_form.go:96-117]().

Sources: [internal/ui/dialog/question_form.go:21-117]()

---

## File Picker and Image Preview

`FilePicker` (ID: `"filepicker"`) provides a filesystem navigator for selecting file and image attachments [internal/ui/dialog/filepicker.go:24]().

### Capabilities & Transmission
- **Terminal Capabilities**: Detects terminal support for kitty graphics and inline image protocols [internal/ui/image/image.go:32-36]().
- **Image Resizing**: Resizes images to fit the preview viewport bounds and transmits bytes via `fimage.Encoding.Transmit` [internal/ui/image/image.go:127-189]().
- **Caching**: Utilizes an `imageKey` cache to prevent redundant image re-encoding [internal/ui/image/image.go:37-69]().

Sources: [internal/ui/dialog/filepicker.go:24](), [internal/ui/image/image.go:28-189]()

---

## OAuth Dialogs and MCP Authentication

The `OAuth` dialog handles device-flow authentication and integrates with `mcpoauth.Handler` for MCP server authorization [internal/ui/dialog/oauth.go:50-85]() [internal/oauth/mcp/handler.go:71-97]().

### Device Flow Data Flow

```mermaid
graph TD
    OAuthDialog["dialog.OAuth"] -->|Initiates Device Auth| OAuthHandler["mcpoauth.Handler"]
    OAuthHandler -->|Starts Loopback Listener| LoopbackServer["HTTP Callback Server"]
    LoopbackServer -->|Captures Authorization Code| TokenExchange["oauth2.Config.Exchange()"]
    TokenExchange -->|Saves Secure Token| SavingStore["NewSavingTokenSource"]
    SavingStore -->|Dispatches ActionCompleteOAuth| OAuthDialog

    subgraph "Code Entity Space"
        OAuthDialog
        OAuthHandler
        LoopbackServer
        TokenExchange
        SavingStore
    end
```

Sources: [internal/ui/dialog/oauth.go:53-85](), [internal/oauth/mcp/handler.go:71-177]()

---

## ListItem Interface

The `ListItem` interface defines requirements for items rendered inside filterable dialog lists [internal/ui/dialog/sessions_item.go:35-42]().

```go
type ListItem interface {
	list.FilterableItem
	list.Focusable
	list.MatchSettable

	// ID returns the unique identifier of the item.
	ID() string
}
```

### Implementations
- **`SessionItem`**: Wraps `session.Session`, rendering title, relative timestamp (`humanize.Time`), and supporting inline renaming [internal/ui/dialog/sessions_item.go:45-55](), [internal/ui/dialog/sessions_item.go:110]().
- **`ModelItem`**: Wraps `catwalk.Model` and provider information for model picking [internal/ui/dialog/models_item.go:69-81]().
- **`CommandItem`**: Wraps command identifiers, descriptions, and keyboard shortcut hints [internal/ui/dialog/commands_item.go:14-27]().
- **`ReasoningItem`**: Wraps reasoning effort levels for reasoning-capable models [internal/ui/dialog/reasoning.go:43-52]().

Sources: [internal/ui/dialog/sessions_item.go:35-55](), [internal/ui/dialog/models_item.go:69-81](), [internal/ui/dialog/commands_item.go:14-27](), [internal/ui/dialog/reasoning.go:43-52]()

---

# Page: List Components

# List Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/convert_test.go](internal/agent/convert_test.go)
- [internal/agent/tools/mcp/tools_test.go](internal/agent/tools/mcp/tools_test.go)
- [internal/cmd/root_test.go](internal/cmd/root_test.go)
- [internal/stringext/string.go](internal/stringext/string.go)
- [internal/stringext/string_test.go](internal/stringext/string_test.go)
- [internal/ui/common/inlinecode_copy_test.go](internal/ui/common/inlinecode_copy_test.go)
- [internal/ui/completions/completions.go](internal/ui/completions/completions.go)
- [internal/ui/completions/completions_test.go](internal/ui/completions/completions_test.go)
- [internal/ui/completions/item.go](internal/ui/completions/item.go)
- [internal/ui/dialog/models_list.go](internal/ui/dialog/models_list.go)
- [internal/ui/list/filterable.go](internal/ui/list/filterable.go)
- [internal/ui/list/focus.go](internal/ui/list/focus.go)
- [internal/ui/list/highlight.go](internal/ui/list/highlight.go)
- [internal/ui/list/highlight_test.go](internal/ui/list/highlight_test.go)
- [internal/ui/list/item.go](internal/ui/list/item.go)
- [internal/ui/list/list.go](internal/ui/list/list.go)
- [internal/ui/list/list_test.go](internal/ui/list/list_test.go)
- [internal/ui/styles/theme_test.go](internal/ui/styles/theme_test.go)

</details>



This page documents Crush's TUI list component system, providing a flexible architecture for displaying, scrolling, and filtering vertical collections of items with memoized lazy rendering, fuzzy search, selection state, and highlighting capabilities.

---

## Overview and Architecture

The list system centers around `list.List` [internal/ui/list/list.go:10-60](), which manages viewport-based vertical rendering using an F6-level per-item render cache. Items conform to the `list.Item` interface [internal/ui/list/item.go:9-39](). Specialized layers build upon this core: `FilterableList` [internal/ui/list/filterable.go:22-26]() adds fuzzy searching via `sahilm/fuzzy`, `completions.Completions` [internal/ui/completions/completions.go:48-70]() manages file and MCP resource suggestions, and `dialog.ModelsList` [internal/ui/dialog/models_list.go:14-20]() handles AI model selection and grouping.

**Diagram: List Subsystem Architecture and Code Entities**

```mermaid
graph TB
    subgraph "Code Entity Space"
        Item["Item interface<br/>internal/ui/list/item.go"]
        List["List struct<br/>internal/ui/list/list.go"]
        FilterableItem["FilterableItem interface<br/>internal/ui/list/filterable.go"]
        FilterableList["FilterableList struct<br/>internal/ui/list/filterable.go"]
        Completions["Completions struct<br/>internal/ui/completions/completions.go"]
        ModelsList["ModelsList struct<br/>internal/ui/dialog/models_list.go"]
    end

    Item --> List
    FilterableItem -- "Extends" --> Item
    List -- "Embedded in" --> FilterableList
    FilterableList -- "Used by" --> Completions
    List -- "Embedded in" --> ModelsList
    
    subgraph "Natural Language Space"
        "Lazy Rendering" --> List
        "Fuzzy Search" --> FilterableList
        "File Autocomplete" --> Completions
        "Model Picker" --> ModelsList
    end
```

Sources: [internal/ui/list/list.go:10-60](), [internal/ui/list/item.go:9-39](), [internal/ui/list/filterable.go:22-26](), [internal/ui/completions/completions.go:48-70](), [internal/ui/dialog/models_list.go:14-20]()

---

## Core List and Item Interface

The `List` struct manages a slice of items [internal/ui/list/list.go:15]() stacked vertically with optional gaps [internal/ui/list/list.go:18]() and reverse rendering support [internal/ui/list/list.go:21]().

### Item Contract

Items implement the `Item` interface, participating in a list-level render memo (F6) keyed by item pointer, viewport width, and version [internal/ui/list/item.go:9-39]():

- `Render(width int) string`: Returns the string representation of the item for the specified width [internal/ui/list/item.go:24]().
- `Version() uint64`: Returns a monotonic counter tracking mutations [internal/ui/list/item.go:30]().
- `Finished() bool`: Reports whether the item has reached a terminal state and its cache entry can be frozen [internal/ui/list/item.go:38]().

The embeddable `Versioned` struct provides version incrementing logic (`Bump()`) for item mutations [internal/ui/list/item.go:50-70]().

Sources: [internal/ui/list/item.go:9-71]()

### Caching and Memoization

The list maintains a cache map (`map[Item]*listCacheEntry`) storing rendered content, line slices, heights, and invalidation keys [internal/ui/list/list.go:51-70](). 
- A width change via `SetSize` invalidates the entire cache since line wraps shift [internal/ui/list/list.go:104-110]().
- Height-only modifications preserve cached entries [internal/ui/list/list.go:104-110]().
- `Prewarm` renders batches of items incrementally across frames to avoid main-thread blocking [internal/ui/list/list.go:198-207]().

Sources: [internal/ui/list/list.go:51-110](), [internal/ui/list/list.go:198-207]()

---

## Filterable Lists and Fuzzy Filtering

`FilterableList` wraps `List` to support query-based filtering [internal/ui/list/filterable.go:22-26](). Items implement `FilterableItem` to provide a searchable string [internal/ui/list/filterable.go:8-12](), and optionally `MatchSettable` to receive match index metadata for highlighting [internal/ui/list/filterable.go:16-18]().

**Diagram: Filtering Flow and Code Entities**

```mermaid
graph TB
    subgraph "Code Entity Space"
        FL["FilterableList struct<br/>internal/ui/list/filterable.go"]
        FZ["fuzzy.FindFrom<br/>github.com/sahilm/fuzzy"]
        MS["MatchSettable interface<br/>internal/ui/list/filterable.go"]
        CI["CompletionItem struct<br/>internal/ui/completions/item.go"]
    end

    FL -- "Calls" --> FZ
    FZ -- "Returns matches" --> FL
    FL -- "Updates matches" --> MS
    MS -. "Implemented by" .-> CI

    subgraph "Natural Language Space"
        "Set Filter Query" --> FL
        "Fuzzy Search Execution" --> FZ
        "Highlight Indexes Assignment" --> MS
    end
```

Sources: [internal/ui/list/filterable.go:22-125](), [internal/ui/completions/item.go:78-86]()

---

## Specialized Implementations

### Completions Component

The `Completions` component uses a reverse-rendered `FilterableList` (`SetReverse(true)`) to present file and MCP resource suggestions [internal/ui/completions/completions.go:48-70](), [internal/ui/completions/completions.go:100-103]().
- **Tiered Sorting**: Results are sorted via `namePriorityTier` rules giving priority to exact basename/stem matches (`tierExactName`), prefix basename matches (`tierPrefixName`), path segment matches (`tierPathSegment`), and fallbacks [internal/ui/completions/completions.go:26-30](), [internal/ui/completions/completions.go:245-266]().

Sources: [internal/ui/completions/completions.go:20-111](), [internal/ui/completions/completions.go:245-266]()

### Models List

`ModelsList` displays model providers, headers, and model items [internal/ui/dialog/models_list.go:14-20]().
- **Selective Focus**: Navigation methods (`SelectNext`, `SelectPrev`, `SelectFirst`, `SelectLast`) skip non-selectable group headers and spacers, ensuring only `ModelItem` instances receive focus [internal/ui/dialog/models_list.go:65-154]().
- **Grouped Filtering**: `VisibleItems` re-filters matching model items while retaining parent group headers only if they contain at least one matching item [internal/ui/dialog/models_list.go:175-253]().

Sources: [internal/ui/dialog/models_list.go:14-253]()

---

## Highlighting, Interaction, and Viewport Mechanics

### Highlighting and Mouse Interactivity
- **`Highlightable`**: Interface defining `SetHighlight` and `Highlight` for range-based selections [internal/ui/list/item.go:87-93]().
- **`MouseClickable`**: Interface allowing items to process mouse button clicks at local coordinates [internal/ui/list/item.go:95-100]().
- **`HighlightContent`**: Renders content into an `uv.ScreenBuffer` and extracts styled rows using word-wrap detection (`isWordWrap`) and codespan backtick restoration [internal/ui/list/highlight.go:26-161]().

Sources: [internal/ui/list/item.go:74-100](), [internal/ui/list/highlight.go:26-161]()

### Scrolling and Viewport Mechanics
- **Offsets**: Viewport positioning uses `offsetIdx` (first visible item index) and `offsetLine` (scrolled lines out of view on that item) [internal/ui/list/list.go:27-32]().
- **`AtBottom()`**: Calculates whether the viewport is scrolled to the end by summing item heights dynamically from `offsetIdx` [internal/ui/list/list.go:123-148]().

Sources: [internal/ui/list/list.go:27-32](), [internal/ui/list/list.go:123-148]()

---

# Page: Styling System

# Styling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/config/theme_config_test.go](internal/config/theme_config_test.go)
- [internal/ui/chat/tool_result_content_test.go](internal/ui/chat/tool_result_content_test.go)
- [internal/ui/chat/user_render_test.go](internal/ui/chat/user_render_test.go)
- [internal/ui/common/capabilities.go](internal/ui/common/capabilities.go)
- [internal/ui/common/chromastyle.go](internal/ui/common/chromastyle.go)
- [internal/ui/common/diff.go](internal/ui/common/diff.go)
- [internal/ui/common/highlight.go](internal/ui/common/highlight.go)
- [internal/ui/common/markdown.go](internal/ui/common/markdown.go)
- [internal/ui/common/theme_test.go](internal/ui/common/theme_test.go)
- [internal/ui/diffview/diffview.go](internal/ui/diffview/diffview.go)
- [internal/ui/diffview/udiff_test.go](internal/ui/diffview/udiff_test.go)
- [internal/ui/logo/example/main.go](internal/ui/logo/example/main.go)
- [internal/ui/logo/letterforms.go](internal/ui/logo/letterforms.go)
- [internal/ui/logo/logo.go](internal/ui/logo/logo.go)
- [internal/ui/logo/rand.go](internal/ui/logo/rand.go)
- [internal/ui/model/mode_banner_test.go](internal/ui/model/mode_banner_test.go)
- [internal/ui/model/skills_test.go](internal/ui/model/skills_test.go)
- [internal/ui/model/status.go](internal/ui/model/status.go)
- [internal/ui/model/status_test.go](internal/ui/model/status_test.go)
- [internal/ui/model/status_ttl_test.go](internal/ui/model/status_ttl_test.go)
- [internal/ui/model/ui_test.go](internal/ui/model/ui_test.go)
- [internal/ui/notification/bell.go](internal/ui/notification/bell.go)
- [internal/ui/notification/icon_darwin.go](internal/ui/notification/icon_darwin.go)
- [internal/ui/notification/icon_other.go](internal/ui/notification/icon_other.go)
- [internal/ui/notification/native.go](internal/ui/notification/native.go)
- [internal/ui/notification/noop.go](internal/ui/notification/noop.go)
- [internal/ui/notification/notification.go](internal/ui/notification/notification.go)
- [internal/ui/notification/notification_test.go](internal/ui/notification/notification_test.go)
- [internal/ui/notification/osc.go](internal/ui/notification/osc.go)
- [internal/ui/styles/grad.go](internal/ui/styles/grad.go)
- [internal/ui/styles/themes.go](internal/ui/styles/themes.go)
- [internal/ui/util/util.go](internal/ui/util/util.go)
- [internal/ui/xchroma/chroma.go](internal/ui/xchroma/chroma.go)
- [internal/ui/xchroma/chroma_test.go](internal/ui/xchroma/chroma_test.go)
- [internal/ui/xchroma/zod_test.go](internal/ui/xchroma/zod_test.go)

</details>



## Purpose and Scope

This page documents the visual styling infrastructure for the crush TUI: the `styles.Styles` struct, the `charmtone`-based color themes, quick-style option mappings (`quickStyleOpts`), gradient rendering utilities, terminal capability detection, and the notification subsystem. These primitives are consumed by every UI component described in the user interface sections.

For how TUI components render using these styles, see TUI Architecture [internal/ui/model/status.go:1-196](). For dialog-specific layout helpers, see Dialog System [internal/ui/common/markdown.go:1-184]().

Sources: [internal/ui/styles/styles.go:1-2](), [internal/ui/styles/themes.go:1-46]()

---

## Key Files

| File | Role |
|---|---|
| [internal/ui/styles/styles.go]() | Defines the `Styles` struct, icon/symbol constants, and component style definitions. |
| [internal/ui/styles/themes.go]() | Implements provider-based theme selection via `ThemeForProvider` and `ThemeForKey` [internal/ui/styles/themes.go:13-45](). |
| [internal/ui/styles/quickstyle.go]() | Semantic palette abstraction for rapid theme building via `quickStyleOpts` and `quickStyle`. |
| [internal/ui/styles/grad.go]() | Gradient rendering logic using `go-colorful` and `uniseg`. |
| [internal/ui/logo/logo.go]() | Stylized "Crush" wordmark rendering with letterform stretching (`logo.Render`, `logo.SmallRender`) [internal/ui/logo/logo.go:1-165](). |
| [internal/ui/common/markdown.go]() | Glamour-based Markdown rendering with shared cache, mutexes, and custom Chroma formatters (`MarkdownRenderer`, `UserMarkdownRenderer`) [internal/ui/common/markdown.go:1-184](). |
| [internal/ui/diffview/diffview.go]() | `DiffView` component for rendering file diffs with unified/split layouts and syntax highlighting [internal/ui/diffview/diffview.go:1-250](). |
| [internal/ui/model/status.go]() | Implements the status bar, mode badges, and notifications banner (`model.Status`) [internal/ui/model/status.go:24-196](). |

Sources: [internal/ui/styles/styles.go:1-2](), [internal/ui/styles/themes.go:1-45](), [internal/ui/diffview/diffview.go:1-86](), [internal/ui/model/status.go:24-196]()

---

## The `Styles` Struct and Code Entities

`Styles` is the central style repository holding `lipgloss.Style` objects for every UI element, raw `color.Color` values for gradients, and configuration for Markdown and Diff views [internal/ui/styles/styles.go:1-2](). It includes an `ANSI` array of 16 colors used to remap raw terminal output (like shell tool output) onto legible, on-brand colors [internal/ui/styles/themes.go:102-121]().

Diagram: Code Entity Mapping for Styling System
```mermaid
graph TD
    subgraph "styles Package"
    StylesStruct["styles.Styles"]
    ThemeForProvider["styles.ThemeForProvider(providerID string)"]
    CharmtonePantera["styles.CharmtonePantera()"]
    quickStyle["styles.quickStyle(opts quickStyleOpts)"]
    end

    subgraph "logo Package"
    LogoRender["logo.Render(base lipgloss.Style, version string, compact bool, o Opts)"]
    SmallRender["logo.SmallRender(t *styles.Styles, width int, o Opts)"]
    end

    subgraph "diffview Package"
    DiffViewStruct["diffview.DiffView"]
    DiffNew["diffview.New()"]
    end

    subgraph "common Package"
    MarkdownRenderer["common.MarkdownRenderer(sty *styles.Styles, width int)"]
    end

    ThemeForProvider -->|"calls"| CharmtonePantera
    CharmtonePantera -->|"calls"| quickStyle
    quickStyle -->|"populates"| StylesStruct
    StylesStruct --> MarkdownRenderer
    StylesStruct --> SmallRender
    LogoRender --> StylesStruct
    DiffNew --> DiffViewStruct
```
Sources: [internal/ui/styles/themes.go:13-51](), [internal/ui/logo/logo.go:42-165](), [internal/ui/common/markdown.go:154-167](), [internal/ui/diffview/diffview.go:76-86]()

---

## Theme System

Crush uses a theme system based on `charmtone` [internal/ui/styles/themes.go:47-51](). Themes are constructed using the `quickStyle` helper, which maps a semantic palette of colors (`quickStyleOpts`) to the complex `Styles` struct [internal/ui/styles/quickstyle.go:1-173]().

### Provider-Based Themes
The system selects themes based on the active LLM provider via `ThemeForProvider` [internal/ui/styles/themes.go:31-33]():
- **Hyper**: Returns `HypercrushObsidiana()` [internal/ui/styles/themes.go:40-41]().
- **Default**: Returns `CharmtonePantera()` for all other providers [internal/ui/styles/themes.go:43-44]().

### Semantic Palette (`quickStyleOpts`)
Themes are defined using semantic roles in `quickStyleOpts`:
- `primary`/`secondary`: Brand accents used for gradients and cursors [internal/ui/styles/themes.go:57-58]().
- `fgBase`/`bgBase`: Primary text and window background [internal/ui/styles/themes.go:62-69]().
- `error`/`warning`/`success`: Status colors for diagnostics and tool results [internal/ui/styles/themes.go:76-88]().
- **ANSI Palette**: 16 colors used to remap raw terminal output onto on-brand colors [internal/ui/styles/themes.go:102-121]().

Diagram: Theme Architecture Flow
```mermaid
graph TD
    ThemeForProvider["styles.ThemeForProvider"] -->|"providerID == hyper"| HypercrushObsidiana["styles.HypercrushObsidiana"]
    ThemeForProvider -->|"default"| CharmtonePantera["styles.CharmtonePantera"]
    CharmtonePantera --> charmtoneOpts["styles.charmtoneOpts"]
    HypercrushObsidiana --> CharmtonePantera
    charmtoneOpts --> quickStyle["styles.quickStyle"]
    quickStyle --> Styles["styles.Styles"]
```
Sources: [internal/ui/styles/themes.go:13-51](), [internal/ui/styles/quickstyle.go:1-173]()

---

## Logo Rendering

The `logo` package renders the stylized "Crush" wordmark (`logo.Render` and `logo.SmallRender`) [internal/ui/logo/logo.go:42-165](). It supports two modes:
1. **Wide Render**: Used on the landing screen; features diagonal "fields" and a randomly stretched letterform [internal/ui/logo/logo.go:42-147]().
2. **Small Render**: A compact version used in the sidebar or header that combines "Charm™" with a gradient wordmark [internal/ui/logo/logo.go:151-165]().

Sources: [internal/ui/logo/logo.go:42-165]()

---

## Gradient and Markdown Rendering

### Foreground Gradients
`internal/ui/styles/grad.go` provides utilities for interpolating colors across strings. It uses `go-colorful` for linear interpolation and `uniseg` to ensure that multi-byte grapheme clusters are treated as single units.

### Markdown and Chroma Caching
Markdown is rendered using `glamour` [internal/ui/common/markdown.go:12-19](). To maintain performance, Crush implements a shared renderer cache (`MarkdownRenderer`, `UserMarkdownRenderer`) indexed by terminal width [internal/ui/common/markdown.go:135-184]().
- **Concurrency**: Because `glamour` is not safe for concurrent `Render` calls, callers serialize via dedicated locks or run single-threaded within the TUI event loop [internal/ui/common/markdown.go:148-154]().
- **Code Block Formatting**: Custom formatters via `xchroma.Formatter` and placeholder slotting (`codeBlockSlots`) avoid data races across theme switches [internal/ui/common/markdown.go:33-70]().

Sources: [internal/ui/common/markdown.go:1-184](), [internal/ui/xchroma/chroma.go:47-87]()

---

## Status Bar and Notification Banners

The `model.Status` component (`NewStatus`, `Draw`) manages both the bottom help bar and temporary notification/status banners (`util.InfoMsg`) [internal/ui/model/status.go:24-196]().

- **Mode Badges**: Renders badges for Plan mode, YOLO mode, or Sysadmin mode using styles defined in `styles.Styles` [internal/ui/model/status.go:79-95]().
- **Notification Banners**: Renders transitory messages (`util.InfoTypePlan`, `util.InfoTypeYolo`, `util.InfoTypeError`, `util.InfoTypeSuccess`, etc.) over the help view with automatic TTL expiration via `tea.Tick` [internal/ui/model/status.go:53-64, 142-196]().

Sources: [internal/ui/model/status.go:24-196](), [internal/ui/util/util.go:28-78]()

---

## DiffView Component

The `DiffView` component (`diffview.New`, `Unified`, `Split`, `Before`, `After`, `ChromaStyle`, `String`) renders file differences [internal/ui/diffview/diffview.go:36-86]().

- **Layouts**: Supports unified (`layoutUnified`) and side-by-side split (`layoutSplit`) layouts [internal/ui/diffview/diffview.go:29-35, 88-98]().
- **Caching**: Employs an internal `syntaxCache` hashing content and background color to avoid re-highlighting unchanged chunks during scroll [internal/ui/diffview/diffview.go:70-73, 186-201]().

Sources: [internal/ui/diffview/diffview.go:36-238]()

---

# Page: Sidebar, Header, and Onboarding Views

# Sidebar, Header, and Onboarding Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/db/messages_role_index_test.go](internal/db/messages_role_index_test.go)
- [internal/db/migrations/20260912000000_add_messages_role_index.sql](internal/db/migrations/20260912000000_add_messages_role_index.sql)
- [internal/gitutil/branch.go](internal/gitutil/branch.go)
- [internal/gitutil/branch_test.go](internal/gitutil/branch_test.go)
- [internal/message/history_limit_test.go](internal/message/history_limit_test.go)
- [internal/ui/common/elements.go](internal/ui/common/elements.go)
- [internal/ui/model/header.go](internal/ui/model/header.go)
- [internal/ui/model/history.go](internal/ui/model/history.go)
- [internal/ui/model/history_test.go](internal/ui/model/history_test.go)
- [internal/ui/model/landing.go](internal/ui/model/landing.go)
- [internal/ui/model/lsp.go](internal/ui/model/lsp.go)
- [internal/ui/model/mcp.go](internal/ui/model/mcp.go)
- [internal/ui/model/mcp_auth.go](internal/ui/model/mcp_auth.go)
- [internal/ui/model/mcp_refresh_test.go](internal/ui/model/mcp_refresh_test.go)
- [internal/ui/model/onboarding.go](internal/ui/model/onboarding.go)
- [internal/ui/model/session.go](internal/ui/model/session.go)
- [internal/ui/model/sidebar.go](internal/ui/model/sidebar.go)
- [internal/ui/model/skills.go](internal/ui/model/skills.go)
- [internal/ui/model/truncate.go](internal/ui/model/truncate.go)
- [internal/ui/model/truncate_test.go](internal/ui/model/truncate_test.go)

</details>



This page documents the user interface components responsible for peripheral layout, contextual orientation, and status reporting in Crush's terminal user interface (TUI). Specifically, it covers the chat sidebar (comprising LSP, MCP, skills, and file status panels), the top header, the landing view, the onboarding project initialization flow, and the shared UI element helpers located across `internal/ui/model`, `internal/ui/common`, `internal/ui/logo`, `internal/ui/styles`, and `internal/gitutil`.

---

## 1. Sidebar and Status Panels

The chat sidebar provides a consolidated overview of the active session context, working directory, selected model, and diagnostic sub-panels. It is managed by `UI` methods in `internal/ui/model/sidebar.go`.

When space allows, `(*UI).updateSidebarScrollState()` calculates virtual scrolling parameters, measuring text line counts and fitting the content into the available sidebar height `[internal/ui/model/sidebar.go:63-140]()`. 

Title rendering uses `t.Sidebar.SessionTitle` `[internal/ui/model/sidebar.go:79]`, working directory path formatting utilizes `common.PrettyPathWithBranch` `[internal/ui/model/sidebar.go:80]`, and model details rely on `(*UI).modelInfo()` `[internal/ui/model/sidebar.go:111]`.

Title: Sidebar Content Pipeline and Virtual Scrolling Layout
```mermaid
graph TD
    UIUpdate["UI.updateSidebarScrollState()"] -->|Measure Lines| Content["Build Scrollable Content"]
    Content --> Title["Session Title & CWD"]
    Content --> Model["UI.modelInfo()"]
    Content --> Files["Files Section (fileChangeCount)"]
    Content --> LSP["LSP Section (lspInfo)"]
    Content --> MCP["MCP Section (mcpInfo)"]
    Content --> Skills["Skills Section (skillsInfo)"]
    UIUpdate --> Draw["UI.drawSidebar()"]
    Draw --> RenderLogo["Render Fixed Logo (sidebarDrawLogo)"]
    Draw --> RenderContent["Render Virtual Sliced Content (visibleLines)"]
    Draw --> RenderScrollbar["Draw Auto-Hiding Scrollbar (common.Scrollbar)"]
```
*Figure 1: Sidebar content pipeline and virtual scrolling layout computation associating UI methods with layout steps.*

Sources: `[internal/ui/model/sidebar.go:63-198]()`

---

## 2. LSP and MCP Status Subsystems

### LSP Status Panel
The Language Server Protocol (LSP) integration surfaces background language server status and diagnostic counts. Because workspace probes can involve synchronous network or IPC calls in client/server mode, `UI` uses an asynchronous refresh pattern (`requestLSPRefresh()`, `dispatchLSPRefresh()`, and `applyLSPStates()`) to avoid blocking the Bubble Tea render loop `[internal/ui/model/lsp.go:44-88]()`.

* `lspStatesMsg` delivers states and diagnostic counts off-thread `[internal/ui/model/lsp.go:30-33]()`.
* `lspInfo()` formats summary rows with icons corresponding to server states (`lsp.StateReady`, `lsp.StateStarting`, `lsp.StateError`, etc.) `[internal/ui/model/lsp.go:105-133]()`.

### MCP Status Panel
The Model Context Protocol (MCP) status panel renders connected servers, capabilities, and errors. `mcpInfo()` queries sorted MCP configurations and matches them against `mcpStates` `[internal/ui/model/mcp.go:16-52]()`.
* `mcpList()` iterates over clients, displaying connection states (`mcp.StateConnected`, `mcp.StateNeedsAuth`, `mcp.StateError`, etc.) and aggregated tool, prompt, and resource counts via `mcpCounts()` `[internal/ui/model/mcp.go:165-191]().`
* Exponential backoff retry loops (`mcpStartingRetryBackoff`) handle servers that remain in `StateStarting` without dropping events `[internal/ui/model/mcp.go:43-52]()`.

Title: LSP Asynchronous State Retrieval Pipeline
```mermaid
graph TD
    UIUpdate["UI.Update() Event"] -->|Trigger Refresh| ReqLSP["UI.requestLSPRefresh()"]
    ReqLSP -->|Async Cmd| Dispatch["UI.dispatchLSPRefresh()"]
    Dispatch -->|Workspace IPC| LSPStates["workspace.LSPGetStates()"]
    LSPStates -->|Deliver Msg| ApplyMsg["UI.applyLSPStates(lspStatesMsg)"]
    ApplyMsg --> StoreState["Update m.lspStates & m.lspDiagnostics"]
    StoreState --> RenderSidebar["UI.updateSidebarScrollState()"]
```
*Figure 2: LSP asynchronous state retrieval pipeline linking TUI event loops to workspace diagnostic probes via code entities.*

Sources: `[internal/ui/model/lsp.go:44-182]()`, `[internal/ui/model/mcp.go:16-191]()`

---

## 3. Skills View

The skills subsystem discovers and lists available user and built-in agent skills. Managed via `internal/ui/model/skills.go`, `(*UI).skillsInfo()` renders discovered skill states and filters out disabled items `[internal/ui/model/skills.go:38-54]()`.

* `cachedBuiltinSkills()` initializes a process-wide cache using `sync.Once` to call `skills.DiscoverBuiltin()` `[internal/ui/model/skills.go:24-34]()`.
* `(*UI).skillStatusItems()` gathers runtime skill states from `m.skillStates`, sorts them alphabetically, removes any entries present in `DisabledSkills`, and falls back to built-in discoveries `[internal/ui/model/skills.go:56-120]()`.

Sources: `[internal/ui/model/skills.go:1-132]()`

---

## 4. Header Component and Git Branch Handling

The header component manages the application banner, window title, and metadata display. Implemented in `internal/ui/model/header.go`, the `header` struct caches branding art and responds to terminal width changes and compact view toggles `[internal/ui/model/header.go:25-62]().`

* `drawHeader()` handles wide banner rendering or compact metadata strings containing diagonal filler separators (`headerDiag`), LSP error badges, context window token percentages, Hypercredits balances, and working directory short paths via `renderHeaderDetails()` `[internal/ui/model/header.go:67-180]()`.
* Git branch information is queried via `gitutil.CurrentBranch()`, which reads branch names directly from the repository's `HEAD` file or worktree pointers for efficiency `[internal/gitutil/branch.go:11-44]()`.

Sources: `[internal/ui/model/header.go:25-180]()`, `[internal/gitutil/branch.go:11-83]()`

---

## 5. Landing View

When no active session is focused or when first entering the application workspace, the TUI displays the landing page view (`internal/ui/model/landing.go`).

`(*UI).landingView()` constructs a multi-section layout containing:
1. Shortened working directory path with branch info (`common.PrettyPathInline`) `[internal/ui/model/landing.go:30]()`.
2. Current large model details (`(*UI).modelInfo()`) `[internal/ui/model/landing.go:36]()`.
3. A multi-horizontal split displaying LSP, MCP, and Skills status summaries side-by-side (`mcpLspSectionWidth`) `[internal/ui/model/landing.go:45-60]()`.

Title: Landing View Component Composition Flow
```mermaid
graph TD
    RootUI["UI.View()"] --> SelectView{UI State}
    SelectView -->|uiLanding| Landing["UI.landingView()"]
    Landing --> WorkingDir["common.PrettyPathInline()"]
    Landing --> ModelInfo["UI.modelInfo()"]
    Landing --> Columns["lipgloss.JoinHorizontal()"]
    Columns --> LSP["UI.lspInfo()"]
    Columns --> MCP["UI.mcpInfo()"]
    Columns --> Skills["UI.skillsInfo()"]
```
*Figure 3: Component composition flow from UI rendering state down to individual landing view sections using function identifiers.*

Sources: `[internal/ui/model/landing.go:17-60]()`, `[internal/ui/model/sidebar.go:20-61]()`

---

## 6. Onboarding Flow and Project Initialization

When opening an uninitialized repository, Crush prompts the user to generate an initialization context file (such as `.crush.json` or `.crush/`). This is governed by `internal/ui/model/onboarding.go`.

* `initializeView()` renders a centered prompt box with option buttons ("Yep!" vs "Nope") detailing the configured `InitializeAs` filename `[internal/ui/model/onboarding.go:81-117]()`.
* `updateInitializeView()` processes key events (`keyMap.Initialize.Enter`, `Switch`, `Yes`, `No`) `[internal/ui/model/onboarding.go:32-48]()`.
* `initializeProject()` triggers codebase scanning via `m.com.Workspace.InitializePrompt()` and feeds the resulting prompt into the chat session queue `[internal/ui/model/onboarding.go:51-71]()`.
* `skipInitializeProject()` bypasses codebase scanning, sets the state to `uiLanding`, and executes `markProjectInitializedCmd()` `[internal/ui/model/onboarding.go:74-79]()`.

Sources: `[internal/ui/model/onboarding.go:1-117]()`

---

## 7. Shared UI Elements and Styling Helpers

Common UI elements are shared across panels and views via helper packages:

* **`internal/ui/common/elements.go`**: Provides utility functions such as `PrettyPath` and `PrettyPathWithBranch` for home-directory path shortening, `ModelInfo` for rendering token usage and cost tracking blocks, `FormatCredits` for thousands-separator formatting, and `Status` for generic icon/title/description rows `[internal/ui/common/elements.go:19-202]()`.
* **`internal/ui/logo/logo.go`**: Renders large ASCII/Unicode Crush and Hypercrush wordmarks (`logo.Render`, `logo.SmallRender`) with randomized character stretching and gradient fill support.
* **`internal/ui/styles/styles.go`**: Defines structures for UI themes, color palettes, markdown style configurations, and icon constants (`CheckIcon`, `SpinnerIcon`, `ModelIcon`, `HypercreditIcon`, etc.) `[internal/ui/styles/styles.go:22-200]()`.

Sources: `[internal/ui/common/elements.go:19-202]()`, `[internal/ui/styles/styles.go:22-200]()`

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/empty_media.go](internal/agent/empty_media.go)
- [internal/agent/empty_media_test.go](internal/agent/empty_media_test.go)
- [internal/agent/tools/context_test.go](internal/agent/tools/context_test.go)
- [internal/agent/tools/download.go](internal/agent/tools/download.go)
- [internal/agent/tools/edit.go](internal/agent/tools/edit.go)
- [internal/agent/tools/fetch.go](internal/agent/tools/fetch.go)
- [internal/agent/tools/fetch_test.go](internal/agent/tools/fetch_test.go)
- [internal/agent/tools/glob_test.go](internal/agent/tools/glob_test.go)
- [internal/agent/tools/ls.go](internal/agent/tools/ls.go)
- [internal/agent/tools/mcp/empty_media_test.go](internal/agent/tools/mcp/empty_media_test.go)
- [internal/agent/tools/multiedit.go](internal/agent/tools/multiedit.go)
- [internal/agent/tools/multiedit_test.go](internal/agent/tools/multiedit_test.go)
- [internal/agent/tools/rg.go](internal/agent/tools/rg.go)
- [internal/agent/tools/sourcegraph.go](internal/agent/tools/sourcegraph.go)
- [internal/agent/tools/tools.go](internal/agent/tools/tools.go)
- [internal/agent/tools/view.go](internal/agent/tools/view.go)
- [internal/agent/tools/view_test.go](internal/agent/tools/view_test.go)
- [internal/agent/tools/write.go](internal/agent/tools/write.go)
- [internal/agent/tools/write_permission_test.go](internal/agent/tools/write_permission_test.go)
- [internal/filepathext/filepath.go](internal/filepathext/filepath.go)
- [internal/filepathext/filepath_test.go](internal/filepathext/filepath_test.go)

</details>



## Purpose and Scope

The Tool System provides the mechanism by which AI agents interact with code, files, shell commands, and external services. Tools are structured functions that agents can invoke during conversation turns, enabling autonomous code editing, diagnostics retrieval, web scraping, and other operations. This page covers the core tool architecture, registration lifecycle, execution model, and permission integration. 

For specific tool implementations, see the child pages:
- [Shell Tool](#6.1)
- [File System Tools](#6.2)
- [Search Tools](#6.3)
- [LSP Integration](#6.4)
- [MCP Integration](#6.5)
- [Network Tools](#6.6)
- [Agent Tool](#6.7)
- [Task Management Tool](#6.8)
- [Question Tool](#6.9)
- [Diagnostic Tools](#6.10)

Sources: [internal/agent/tools/tools.go:1-70]()

---

## Core Architecture

Tools in Crush implement the `fantasy.AgentTool` interface from the Fantasy AI framework [internal/agent/tools/edit.go:63-64](). The coordinator (`internal/agent/coordinator.go`) is responsible for building and filtering tools based on agent configuration, while `SessionAgent` instances receive tools during initialization and invoke them when the LLM requests tool use.

```mermaid
graph TB
    subgraph "Code Entity Space: Tool Construction"
        Coordinator["coordinator.buildTools"]
        AgentCfg["config.Agent"]
        NewBashTool["NewBashTool"]
        NewEditTool["NewEditTool"]
        NewViewTool["NewViewTool"]
    end

    subgraph "Code Entity Space: Framework Interface"
        AgentTool["fantasy.AgentTool"]
        Info["Info"]
        Execute["Execute"]
    end

    subgraph "Code Entity Space: Services & Context"
        Permissions["permission.Service"]
        LSPManager["lsp.Manager"]
        FileTracker["filetracker.Service"]
        CtxKeys["SessionIDContextKey"]
    end

    Coordinator --> AgentCfg
    Coordinator --> NewBashTool
    Coordinator --> NewEditTool
    Coordinator --> NewViewTool
    NewBashTool --> Permissions
    NewEditTool --> LSPManager
    NewEditTool --> FileTracker
    
    NewBashTool --> AgentTool
    NewEditTool --> AgentTool
    NewViewTool --> AgentTool

    AgentTool --> Info
    AgentTool --> Execute
    Execute --> CtxKeys
    Execute --> Permissions
```
*Figure 1: Bridging natural language concept of tool orchestration to code entities like `coordinator.buildTools`, `fantasy.AgentTool`, and `permission.Service`.*

Sources: [internal/agent/coordinator.go:401-491](), [internal/agent/tools/tools.go:14-29](), [internal/agent/tools/edit.go:57-104]()

---

## Tool Registration Lifecycle

Tool registration occurs during coordinator initialization and can be updated dynamically via model management methods. The coordinator maintains separate tool sets for different agent types, integrating native tools alongside dynamically discovered Model Context Protocol (MCP) tools (`[internal/agent/tools/mcp-tools.go:23-38]()`).

```mermaid
sequenceDiagram
    participant App
    participant Coordinator as "coordinator"
    participant Builder as "buildTools"
    participant Constructors as "ToolConstructors"
    participant Agent as "SessionAgent"

    App->>Coordinator: "NewCoordinator"
    Coordinator->>Builder: "buildAgent"
    Builder->>Builder: "buildTools"
    Builder->>Constructors: "NewBashTool / NewEditTool / NewViewTool"
    Builder->>Builder: "Filter by AllowedTools"
    Builder->>Builder: "Append GetMCPTools"
    Builder-->>Coordinator: "[]fantasy.AgentTool"
    Coordinator->>Agent: "SetTools"
```
*Figure 2: Tool registration sequence showing how `buildTools` instantiates and filters tool instances before assignment to the session agent.*

Sources: [internal/agent/coordinator.go:77-116](), [internal/agent/coordinator.go:401-491](), [internal/agent/tools/mcp-tools.go:23-38]()

---

## Tool Execution Model & Context Propagation

Tools execute in response to LLM tool call requests during the agent streaming loop. The agent handles tool calls through Fantasy's callback system, updating persistence stores with tool call records and results. Tools receive contextual information through Go's `context.Context` mechanism (`SessionIDContextKey`, `MessageIDContextKey`, `SupportsImagesContextKey`, `ModelNameContextKey`, `ChannelContextKey`) defined in `[internal/agent/tools/tools.go:14-33]()`.

```mermaid
graph LR
    subgraph "Code Entity Space: Execution Flow"
        Run["sessionAgent.Run"]
        PrepareStep["PrepareStep"]
        Ctx["context.Context"]
        Execute["AgentTool.Execute"]
    end

    subgraph "Code Entity Space: Context Helpers"
        GetSession["GetSessionFromContext"]
        GetMsg["GetMessageFromContext"]
        GetImg["GetSupportsImagesFromContext"]
        GetModel["GetModelNameFromContext"]
        GetChannel["GetChannelFromContext"]
    end

    Run --> PrepareStep
    PrepareStep --> Ctx
    Ctx --> Execute
    Execute --> GetSession
    Execute --> GetMsg
    Execute --> GetImg
    Execute --> GetModel
    Execute --> GetChannel
```
*Figure 3: Context propagation from session runner to tool execution via helper getters.*

Sources: [internal/agent/agent.go:227-305](), [internal/agent/tools/tools.go:14-62]()

---

## Permission Integration

Tools that perform potentially dangerous operations integrate with the permission system via `permission.Service` (`[internal/permission/permission.go]()`). When a tool requires authorization, it calls `permissions.Request()`. If the user denies the request via the UI, the tool returns a standard denied response (`[internal/agent/tools/tools.go:80-84]()`).

```mermaid
graph TD
    Request["permission.Service.Request"]
    Skip["Skip Mode Active?"]
    Allowlist["Tool Allowed?"]
    Hook["Hook Approved?"]
    Session["Session Auto-Approved?"]
    Prompt["Publish PermissionRequest to UI"]

    Request --> Skip
    Skip -- "Yes" --> Grant["Granted = true"]
    Skip -- "No" --> Allowlist
    Allowlist -- "Yes" --> Grant
    Allowlist -- "No" --> Hook
    Hook -- "Yes" --> Grant
    Hook -- "No" --> Session
    Session -- "Yes" --> Grant
    Session -- "No" --> Prompt
```
*Figure 4: Permission evaluation flow in `permission.Service`.*

Sources: [internal/permission/permission.go:181-242](), [internal/agent/tools/tools.go:78-84]()

---

## Summary of Tool Categories

For detailed information on each tool subsystem, refer to the respective child pages:
- **Shell Tool**: Bash execution, background jobs, POSIX emulation (`[internal/agent/tools/bash.go]()`, see [Shell Tool](#6.1))
- **File System Tools**: View, write, edit, multiedit, download (`[internal/agent/tools/edit.go]()`, see [File System Tools](#6.2))
- **Search Tools**: Glob, grep, ripgrep (`[internal/agent/tools/rg.go]()`, see [Search Tools](#6.3))
- **LSP Integration**: Diagnostics, references, symbols, definition (`[internal/agent/tools/lsp.go]()`, see [LSP Integration](#6.4))
- **MCP Integration**: Model Context Protocol servers and resources (`[internal/agent/tools/mcp/tools.go]()`, see [MCP Integration](#6.5))
- **Network Tools**: HTTP fetch, web fetch, web search (`[internal/agent/tools/fetch.md.tpl]()`, see [Network Tools](#6.6))
- **Agent Tool**: Sub-agent spawning and agentic fetch (`[internal/agent/tools/agent.go]()`, see [Agent Tool](#6.7))
- **Task Management Tool**: Todo list tracking (`[internal/agent/tools/todos.go]()`, see [Task Management Tool](#6.8))
- **Question Tool**: Interactive question forms (`[internal/agent/tools/question.go]()`, see [Question Tool](#6.9))
- **Diagnostic Tools**: `crush_info` and `crush_logs` (`[internal/agent/tools/info.go]()`, see [Diagnostic Tools](#6.10))

Sources: [internal/agent/coordinator.go:401-491](), [internal/agent/tools/tools.go:1-119]()

---

# Page: Shell Tool

# Shell Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/builtin-skills/SKILL.md](.agents/skills/builtin-skills/SKILL.md)
- [.agents/skills/shell-builtins/SKILL.md](.agents/skills/shell-builtins/SKILL.md)
- [internal/agent/tools/bash.go](internal/agent/tools/bash.go)
- [internal/agent/tools/bash.md.tpl](internal/agent/tools/bash.md.tpl)
- [internal/agent/tools/bash_test.go](internal/agent/tools/bash_test.go)
- [internal/agent/tools/job_kill.go](internal/agent/tools/job_kill.go)
- [internal/agent/tools/job_kill.md](internal/agent/tools/job_kill.md)
- [internal/agent/tools/job_output.go](internal/agent/tools/job_output.go)
- [internal/agent/tools/job_output.md](internal/agent/tools/job_output.md)
- [internal/agent/tools/job_test.go](internal/agent/tools/job_test.go)
- [internal/agent/tools/safe.go](internal/agent/tools/safe.go)
- [internal/agent/tools/safe_config_test.go](internal/agent/tools/safe_config_test.go)
- [internal/agent/tools/safe_test.go](internal/agent/tools/safe_test.go)
- [internal/config/update_model_bench_test.go](internal/config/update_model_bench_test.go)
- [internal/permission/grant_scope_test.go](internal/permission/grant_scope_test.go)
- [internal/permission/permission.go](internal/permission/permission.go)
- [internal/permission/permission_test.go](internal/permission/permission_test.go)
- [internal/shell/background.go](internal/shell/background.go)
- [internal/shell/background_test.go](internal/shell/background_test.go)
- [internal/shell/builtins_registry.go](internal/shell/builtins_registry.go)
- [internal/shell/capped_buffer.go](internal/shell/capped_buffer.go)
- [internal/shell/capped_buffer_test.go](internal/shell/capped_buffer_test.go)
- [internal/shell/command_block_test.go](internal/shell/command_block_test.go)
- [internal/shell/coreutils.go](internal/shell/coreutils.go)
- [internal/shell/dispatch.go](internal/shell/dispatch.go)
- [internal/shell/exec_unix.go](internal/shell/exec_unix.go)
- [internal/shell/exec_windows.go](internal/shell/exec_windows.go)
- [internal/shell/expand.go](internal/shell/expand.go)
- [internal/shell/expand_test.go](internal/shell/expand_test.go)
- [internal/shell/isolation_unix_test.go](internal/shell/isolation_unix_test.go)
- [internal/shell/jq.go](internal/shell/jq.go)
- [internal/shell/jq_test.go](internal/shell/jq_test.go)
- [internal/shell/run.go](internal/shell/run.go)
- [internal/shell/run_test.go](internal/shell/run_test.go)
- [internal/shell/shell.go](internal/shell/shell.go)
- [internal/shell/stream.go](internal/shell/stream.go)
- [internal/skills/builtin/jq/SKILL.md](internal/skills/builtin/jq/SKILL.md)

</details>



## Purpose and Scope

This document covers the `bash` tool and its underlying `shell.Shell` component, which provides cross-platform shell command execution capabilities with POSIX emulation and security controls. It also details the `BackgroundShellManager` for long-running processes, the management tools `job_output` and `job_kill`, variable expansion via `shell.ExpandValue`, builtins registry/coreutils/jq, script dispatch handlers, and the integration of shell hooks for pre-execution validation.

Sources: [internal/shell/shell.go:1-116](), [internal/agent/tools/bash.go:1-56](), [internal/shell/run.go:1-17](), [internal/shell/expand.go:61-133](), [internal/shell/dispatch.go:29-51]()

## Overview

The shell tool is implemented as `NewBashTool` [internal/agent/tools/bash.go:197-201]() and uses the `shell.Shell` component for command execution. Key features include:

- **POSIX Shell Emulation**: Uses `mvdan.cc/sh/v3` for consistent cross-platform behavior, even on Windows [internal/shell/shell.go:6-9]().
- **State Persistence**: Maintains working directory and environment variables across command executions via the `Shell` struct [internal/shell/shell.go:64-71]().
- **Security Controls**: `BlockFunc` mechanism to prevent dangerous command execution [internal/shell/shell.go:61-62]().
- **Background Execution**: Support for long-running jobs that can be explicitly backgrounded or automatically backgrounded after a timeout (default 60s) [internal/agent/tools/bash.go:28-29, 53]().
- **Streaming Support**: Real-time output streaming for long-running commands via `ExecStream` [internal/shell/shell.go:127-132]().
- **Builtin Utilities**: Includes Go-native implementation of common coreutils [internal/shell/run.go:13-16]() and a specialized `jq` implementation via `execHandlerOption` [internal/shell/run.go:207-208]().
- **Script Dispatch Middleware**: Intercepts script paths to handle shebang lines, binary magic numbers, or fallback in-process shell execution [internal/shell/dispatch.go:29-51]().
- **Crush Environment Markers**: Unconditionally sets `CRUSH=1`, `AGENT=crush`, and `AI_AGENT=crush` so child processes can detect the agent [internal/shell/shell.go:43-49]().
- **Shell Variable Expansion**: The `ExpandValue` utility provides full Bash-style variable and command substitution for configuration values [internal/shell/expand.go:61-133]().

Sources: [internal/shell/shell.go:1-116](), [internal/agent/tools/bash.go:1-56](), [internal/shell/run.go:1-17](), [internal/shell/expand.go:61-133](), [internal/shell/dispatch.go:29-51]()

## Shell Component Architecture

The `shell.Shell` struct is the core abstraction for command execution, providing a stateful shell environment with security controls.

### Code Entity Mapping: Shell Execution

```mermaid
graph TB
    subgraph "Natural Language Space"
        A["Stateful Agent Shell"] --> B["Command Execution & Routing"]
        B --> C["POSIX & Coreutils Emulation"]
    end

    subgraph "Code Entity Space"
        Shell[""Shell struct"\ninternal/shell/shell.go"]
        Env[""env []string"\ninternal/shell/shell.go"]
        CWD[""cwd string"\ninternal/shell/shell.go"]
        BlockFuncs[""blockFuncs []BlockFunc"\ninternal/shell/shell.go"]
        Mutex[""mu sync.Mutex"\ninternal/shell/shell.go"]
        
        Exec[""Exec() / ExecStream()"\ninternal/shell/shell.go"]
        NewInterp[""newInterp()"\ninternal/shell/shell.go"]
        UpdateState[""updateShellFromRunner()"\ninternal/shell/shell.go"]
        ExecHandler[""execHandlerOption()"\ninternal/shell/run.go"]
        Dispatch[""scriptDispatchHandler()"\ninternal/shell/dispatch.go"]

        Runner[""mvdan.cc/sh/v3/interp"\ninterp.Runner"]
        CoreUtils[""Go Coreutils & jq"\ninternal/shell/coreutils.go"]
    end

    A --> Shell
    Shell --> Mutex
    Shell --> Env
    Shell --> CWD
    Shell --> BlockFuncs
    B --> Exec
    Exec --> NewInterp
    NewInterp --> Runner
    Runner --> ExecHandler
    ExecHandler --> Dispatch
    Dispatch --> CoreUtils
    ExecHandler --> UpdateState
    UpdateState --> Shell
```

**Key Components**:

| Component | Type | Purpose |
|-----------|------|---------|
| `Shell` | struct | Main shell execution context [internal/shell/shell.go:65-71]() |
| `env` | `[]string` | Environment variables in `KEY=VALUE` format [internal/shell/shell.go:66]() |
| `cwd` | `string` | Current working directory [internal/shell/shell.go:67]() |
| `blockFuncs` | `[]BlockFunc` | Security filters for command blocking [internal/shell/shell.go:70]() |
| `Run` | function | Stateless shell execution used by hooks [internal/shell/run.go:62-93]() |
| `ExpandValue` | function | Expands `$VAR` and `$(cmd)` in strings [internal/shell/expand.go:61-133]() |
| `scriptDispatchHandler` | function | Middleware for shebang, binary, and script dispatch [internal/shell/dispatch.go:29-51]() |

Sources: [internal/shell/shell.go:65-116](), [internal/shell/run.go:62-93](), [internal/shell/expand.go:61-133](), [internal/shell/dispatch.go:29-51]()

## Command Execution Flow and POSIX Emulation

The shell supports both buffered and streaming command execution. After each command, it synchronizes the internal state (CWD and Env) with the interpreter's final state via `updateShellFromRunner` [internal/shell/shell.go:248-256]().

1. **Locking**: The `Shell` uses a `sync.Mutex` to ensure that state updates (CWD/Env) are thread-safe [internal/shell/shell.go:120-121]().
2. **Interpreter Setup**: `newInterp` constructs an `interp.Runner` configured with standard handlers (builtins, block list, coreutils, jq, script dispatch) [internal/shell/run.go:186-195]().
3. **Execution**: `execCommon` handles parsing and execution, ensuring the state is updated even if the command fails [internal/shell/shell.go:259-266]().
4. **State Management**: `updateShellFromRunner` iterates through `runner.Vars` and persists exported variables back to the `Shell` instance [internal/shell/shell.go:248-256]().

Crush provides a consistent shell environment across OSs by using a pure-Go interpreter (`mvdan.cc/sh/v3`) with built-in coreutils, `jq`, and script dispatch middleware.

Sources: [internal/shell/shell.go:118-132](), [internal/shell/shell.go:248-266](), [internal/shell/run.go:186-208](), [internal/shell/dispatch.go:29-51]()

## Security, Command Blocking, and Permission Integration

Security is enforced via `BlockFunc`, which inspects command arguments before the interpreter reaches the exec layer [internal/shell/shell.go:61-62, 114]().

### Helper Blockers

- **`CommandsBlocker(cmds []string)`**: Creates a filter that blocks exact matches of the primary command name using a lookup set [internal/shell/shell.go:189-202]().
- **`ArgumentsBlocker(cmd, args, flags)`**: A granular filter that blocks specific subcommands or flags by performing subset matching [internal/shell/shell.go:205-221]().

### Banned Commands List
The `bash` tool includes a comprehensive list of banned commands including network tools (`curl`, `ssh`, `wget`), system administration (`sudo`, `su`), and package managers (`apt`, `pacman`, `yum`) [internal/agent/tools/bash.go:75-146](). These are wired into the shell via `blockFuncs()` [internal/agent/tools/bash.go:165-195]().

### Permission Integration
Unless a command is in the `safeCommands` list (e.g., `ls`, `pwd`, `git status`) [internal/agent/tools/safe.go:6-37](), the `bash` tool requests user permission via `permissions.Request` [internal/agent/tools/bash.go:228-239](). The tool also checks for command chaining (`;`, `|`, `&&`, etc.) via AST traversal and token matching to prevent bypassing safety checks [internal/agent/tools/safe.go:6-75]().

Sources: [internal/agent/tools/bash.go:75-239](), [internal/shell/shell.go:189-221](), [internal/agent/tools/safe.go:6-75]()

## Variable and Command Expansion

The `ExpandValue` function provides full Bash-style variable and command substitution for configuration fields (such as provider API keys, MCP environment variables, and LSP options).

- **Supported Constructs**: `$VAR`, `${VAR}`, `${VAR:-default}`, `${VAR:+alt}`, `${VAR:?msg}`, and `$(command)` with full quoting and nesting [internal/shell/expand.go:40-42]().
- **Strict Mode**: Unset variables expand to empty strings by default (matching bash), but strict checking can be triggered with `${VAR:?msg}` or globally via `shell.NoUnset` [internal/shell/expand.go:50-54]().
- **Fast Path**: Values containing no shell metacharacters (`$` `` ` `` `\` `"` `'`) return immediately without parsing [internal/shell/expand.go:67-69]().

Sources: [internal/shell/expand.go:61-133]()

## Background Shell Management

For long-running processes, Crush uses the `BackgroundShellManager` [internal/shell/background.go:63-65]().

### Code Entity Mapping: Background Jobs

```mermaid
graph LR
    subgraph "Natural Language Space"
        L1["Background Job Tracking"] --> L2["Job Output & Termination"]
    end

    subgraph "Code Entity Space"
        BGM[""BackgroundShellManager"\ninternal/shell/background.go"]
        Map[""shells map[string]*BackgroundShell"\ninternal/shell/background.go"]
        BS[""BackgroundShell struct"\ninternal/shell/background.go"]
        OutStdout[""stdout *syncBuffer"\ninternal/shell/background.go"]
        OutStderr[""stderr *syncBuffer"\ninternal/shell/background.go"]
        Done[""done chan struct{}"\ninternal/shell/background.go"]
        ID[""ID string"\ninternal/shell/background.go"]

        Bash[""NewBashTool (run_in_background=true)"\ninternal/agent/tools/bash.go"]
        JobOut[""job_output tool"\ninternal/agent/tools/job_output.go"]
        JobKill[""job_kill tool"\ninternal/agent/tools/job_kill.go"]
    end

    L1 --> BGM
    BGM --> Map
    Map --> BS
    BS --> OutStdout
    BS --> OutStderr
    BS --> Done
    BS --> ID
    Bash --> BGM
    JobOut --> BS
    JobKill --> BGM
```

### Background Logic
- **`Start`**: Launches a command in a separate goroutine using `ExecStream`. It returns a unique 3-digit hex ID generated from an atomic counter [internal/shell/background.go:89-129]().
- **`MaxBackgroundJobs`**: Limited to a configurable maximum of concurrent jobs [internal/shell/background.go:91-93]().
- **`Cleanup`**: Automatically removes completed jobs after 8 hours (`CompletedJobRetention`) [internal/shell/background.go:21, 139-146]().
- **`KillAll`**: Gracefully terminates all active background shells during application shutdown [internal/shell/background.go:216-233]().

Sources: [internal/shell/background.go:15-130](), [internal/shell/background.go:175-233](), [internal/agent/tools/bash.go:24-48]()

## Management Tools (`job_output` and `job_kill`)

### job_output
Retrieves output from a background shell. It can optionally wait for the process to complete.
- **Implementation**: Calls `GetOutput()` on the `BackgroundShell` which returns `stdout`, `stderr`, and the `done` status [internal/shell/background.go:236-243]().
- **Tool Wrapper**: Implemented in `internal/agent/tools/job_output.go`.

### job_kill
Terminates a background process.
- **Implementation**: Calls `Kill(id)` on the `BackgroundShellManager`, which invokes the shell's `cancel()` function [internal/shell/background.go:190-198]().
- **Tool Wrapper**: Wrapped as `NewJobKillTool` for agent use [internal/agent/tools/job_kill.go]().

Sources: [internal/shell/background.go:190-198](), [internal/shell/background.go:236-243](), [internal/agent/tools/job_output.go](), [internal/agent/tools/job_kill.go]()

---

# Page: File System Tools

# File System Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/templates/summary.md](internal/agent/templates/summary.md)
- [internal/agent/tools/download.go](internal/agent/tools/download.go)
- [internal/agent/tools/edit.go](internal/agent/tools/edit.go)
- [internal/agent/tools/edit.md](internal/agent/tools/edit.md)
- [internal/agent/tools/edit_whitespace.go](internal/agent/tools/edit_whitespace.go)
- [internal/agent/tools/edit_whitespace_test.go](internal/agent/tools/edit_whitespace_test.go)
- [internal/agent/tools/fetch.go](internal/agent/tools/fetch.go)
- [internal/agent/tools/fetch_test.go](internal/agent/tools/fetch_test.go)
- [internal/agent/tools/ls.go](internal/agent/tools/ls.go)
- [internal/agent/tools/multiedit.go](internal/agent/tools/multiedit.go)
- [internal/agent/tools/multiedit.md](internal/agent/tools/multiedit.md)
- [internal/agent/tools/multiedit_test.go](internal/agent/tools/multiedit_test.go)
- [internal/agent/tools/sourcegraph.go](internal/agent/tools/sourcegraph.go)
- [internal/agent/tools/view.go](internal/agent/tools/view.go)
- [internal/agent/tools/view_test.go](internal/agent/tools/view_test.go)
- [internal/agent/tools/write.go](internal/agent/tools/write.go)
- [internal/agent/tools/write_permission_test.go](internal/agent/tools/write_permission_test.go)
- [internal/diff/diff.go](internal/diff/diff.go)

</details>



## Purpose and Scope

This document details the file system manipulation tools available within Crush's agent toolkit. These tools empower AI agents to inspect, create, modify, and download files and directory structures safely, respecting working directory boundaries, file modification staleness, and user permission policies. The primary tools covered in this section are:

- `view` — Reads text or image file contents with configurable line ranges and pagination limits [internal/agent/tools/view.go:47-51](), [internal/agent/tools/view.go:76-79]().
- `edit` — Applies targeted find-and-replace string substitutions to existing files or creates new files, complete with unified diff generation [internal/agent/tools/edit.go:24-29](), [internal/agent/tools/edit.go:122-126]().
- `multiedit` — Executes batch sequential edit operations on a single file with atomic-style pre-validation and partial success reporting [internal/agent/tools/multiedit.go:21-30](), [internal/agent/tools/multiedit.go:79-83]().
- `write` — Overwrites or creates files entirely with built-in staleness detection and parent directory provisioning [internal/agent/tools/write.go:27-30](), [internal/agent/tools/write.go:75-79](), [internal/agent/tools/write.go:178-183]().
- `download` — Retrieves remote resources via HTTP/HTTPS and saves them directly to local file system paths [internal/agent/tools/download.go:21-25](), [internal/agent/tools/download.go:81-84]().

Sources: [internal/agent/tools/view.go:47-79](), [internal/agent/tools/edit.go:24-126](), [internal/agent/tools/multiedit.go:21-83](), [internal/agent/tools/write.go:27-183](), [internal/agent/tools/download.go:21-84]()

---

## Tool Implementation Architecture

File system tools are implemented as `fantasy.AgentTool` instances registered with session agents [internal/agent/tools/view.go:90-97](), [internal/agent/tools/edit.go:57-67](), [internal/agent/tools/write.go:46-52](). They interact closely with the permission service [internal/permission/service.go](), the file history tracker [internal/history/service.go](), and LSP diagnostic management [internal/lsp/manager.go]().

Title: File System Tools Architecture Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["'Show me lines 1-100 of main.go'"]
        NL2["'Update the connection string in config.json'"]
        NL3["'Download the schema file from URL'"]
    end

    subgraph "Code Entity Space (internal/agent/tools)"
        T1["NewViewTool()"]
        T2["NewEditTool()"]
        T3["NewDownloadTool()"]
        
        subgraph "Supporting Subsystems"
            S1["diff.GenerateDiff()"]
            S2["permission.Service.Request()"]
            S3["history.Service.CreateVersion()"]
            S4["filetracker.Service.RecordRead()"]
        end
    end

    NL1 --> T1
    NL2 --> T2
    NL3 --> T3

    T1 --> S4
    T2 --> S1
    T2 --> S2
    T2 --> S3
    T3 --> S2
```

Sources: [internal/agent/tools/view.go:90-97](), [internal/agent/tools/edit.go:57-67](), [internal/agent/tools/download.go:53-65](), [internal/diff/diff.go:10-29]()

---

## View Tool (`view`)

The `view` tool reads text and image files, parsing parameters into `ViewParams` [internal/agent/tools/view.go:47-51]().

### Key Mechanisms
- **Line Ranges & Truncation:** Respects `Offset` and `Limit` parameters [internal/agent/tools/view.go:47-51](). Individual lines exceeding `MaxLineLength` (2000 characters) are truncated with an ellipsis [internal/agent/tools/view.go:78-79]().
- **Size Bounds:** Enforces `MaxViewSize` (200KB) to prevent context exhaustion, while permitting line-ranged reads on larger files provided the returned section fits within limits [internal/agent/tools/view.go:76-77]().
- **Image Inspection:** Automatically detects image MIME types via `getImageMimeType` and validates model support before passing image contents to the agent [internal/agent/tools/view.go:203-211]().
- **Skill Resolution:** Intercepts paths starting with the `crush:` prefix to read built-in skill files directly from the skill tracker [internal/agent/tools/view.go:106-110]().
- **Tracking:** Records file reads through `filetracker.Service` to support subsequent edit staleness verifications [internal/agent/tools/view.go:93]().

Sources: [internal/agent/tools/view.go:47-211]()

---

## Edit and Multi-Edit Tools (`edit`, `multiedit`)

The `edit` tool performs targeted string replacements using `EditParams` [internal/agent/tools/edit.go:24-29](), whereas `multiedit` sequences multiple `MultiEditOperation` entries against a single file target [internal/agent/tools/multiedit.go:21-30]().

### Execution Flow
1. **Validation & Resolution:** Resolves file paths relative to the working directory using `filepathext.SmartJoin` [internal/agent/tools/edit.go:72](). For `multiedit`, all operations are pre-validated to ensure only the first edit contains an empty `OldString` (denoting file creation) [internal/agent/tools/multiedit.go:79-83](), [internal/agent/tools/multiedit.go:115-123]().
2. **Matching & Whitespace Fallback:** Searches for `OldString`. If an exact match fails, it invokes whitespace-tolerant matching rules [internal/agent/tools/edit.go:187-192]().
3. **Permission Interception:** Generates a unified diff using `diff.GenerateDiff` and submits a permission request via `permission.Service` [internal/agent/tools/edit.go:122-142]().
4. **History & Persistence:** Writes changes to disk and records version increments in `history.Service` [internal/agent/tools/history.go](), [internal/agent/tools/edit.go:162-173]().
5. **Partial Success Reporting (`multiedit`):** If intermediate edits fail during a multi-edit session, successful operations are retained, and failures are detailed within `MultiEditResponseMetadata` [internal/agent/tools/multiedit.go:44-51](), [internal/agent/tools/multiedit.go:128-145]().

Sources: [internal/agent/tools/edit.go:24-173](), [internal/agent/tools/multiedit.go:21-145]()

---

## Diff Generation and Whitespace-Tolerant Edits

Changes made via `edit` or `write` rely heavily on the `internal/diff` package and robust string matching algorithms.

### Unified Diffs (`internal/diff`)
The function `diff.GenerateDiff` accepts `beforeContent`, `afterContent`, and `fileName`, leveraging `github.com/aymanbagabas/go-udiff` to construct a standard unified diff string alongside exact addition and removal integer counts [internal/diff/diff.go:10-29]().

### Whitespace-Tolerant Matching
When precise string lookup fails, `findAndReplace` evaluates content blocks while ignoring minor indentation or whitespace divergences. If a whitespace fallback is utilized, the edit tool flags the modification so users can review the re-indented blocks [internal/agent/tools/edit.go:187-200]().

Sources: [internal/diff/diff.go:10-29](), [internal/agent/tools/edit.go:187-200]()

---

## Write and Download Tools (`write`, `download`)

### Write Tool (`write`)
The `write` tool replaces or initializes files entirely using `WriteParams` [internal/agent/tools/write.go:27-30]().
- **Staleness Protection:** Compares file modification time (`ModTime`) against the `LastReadTime` recorded by `filetracker`, rejecting writes if the file has been altered externally since the agent last read it [internal/agent/tools/write.go:74-79]().
- **Parent Provisioning:** Automatically provisions missing directory hierarchies with `0o755` permissions via `ensureParentDir` [internal/agent/tools/write.go:178-183]().

### Download Tool (`download`)
The `download` tool fetches remote assets over HTTP/HTTPS given `DownloadParams` [internal/agent/tools/download.go:21-25]().
- **Timeout Management:** Enforces strict request timeouts (defaulting up to 5 minutes, capped at 10 minutes) using context cancellation [internal/agent/tools/download.go:53-64](), [internal/agent/tools/download.go:110-117]().
- **Permission & Output:** Gated by `permission.Service` before streaming content through an `io.Copy` buffer into local paths created via `ensureParentDir` [internal/agent/tools/download.go:90-106](), [internal/agent/tools/download.go:141-155]().

Sources: [internal/agent/tools/write.go:27-183](), [internal/agent/tools/download.go:21-155]()

---

## LSP Diagnostics and Notification Flow

Following any mutation (`edit`, `multiedit`, or `write`), tools notify active Language Server Protocol clients to maintain real-time code quality feedback loops [internal/agent/tools/edit.go:96-100](), [internal/agent/tools/write.go:159-163]().

Title: LSP Notification and Diagnostics Pipeline

```mermaid
graph LR
    subgraph "Tool Mutation (internal/agent/tools)"
        E["edit.go"]
        W["write.go"]
        M["multiedit.go"]
    end

    subgraph "Diagnostics Dispatch"
        N["notifyLSPs()"]
        GD["getDiagnostics()"]
    end

    subgraph "LSP Core (internal/lsp)"
        Mgr["lsp.Manager"]
        Cl["lsp.Client"]
        Srv["LSP Server"]
    end

    E --> N
    W --> N
    M --> N
    N --> Mgr
    Mgr --> Cl
    Cl -- "didChange" --> Srv
    Srv -- "publishDiagnostics" --> Cl
    Cl --> GD
    GD --> E
```

Sources: [internal/agent/tools/edit.go:96-100](), [internal/agent/tools/write.go:159-163](), [internal/agent/tools/diagnostics.go:90-128]()

---

## Summary of Constraints and Limits

| Tool | Constraint Name | Default Limit | Source Reference |
| :--- | :--- | :--- | :--- |
| `view` | Max View Section Size | 200 KB | [internal/agent/tools/view.go:76]() |
| `view` | Default Read Line Limit | 200 lines | [internal/agent/tools/view.go:77]() |
| `view` | Max Line Length | 2000 characters | [internal/agent/tools/view.go:78]() |
| `download` | Max Download Timeout | 600 seconds | [internal/agent/tools/download.go:49]() |
| `sourcegraph` | Max Results Count | 20 results | [internal/agent/tools/sourcegraph.go:46]() |

Sources: [internal/agent/tools/view.go:76-78](), [internal/agent/tools/download.go:49](), [internal/agent/tools/sourcegraph.go:46]()

---

# Page: Search Tools

# Search Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/empty_media.go](internal/agent/empty_media.go)
- [internal/agent/empty_media_test.go](internal/agent/empty_media_test.go)
- [internal/agent/prompt/git_test.go](internal/agent/prompt/git_test.go)
- [internal/agent/prompt/prompt.go](internal/agent/prompt/prompt.go)
- [internal/agent/templates/agent_status_tool.md](internal/agent/templates/agent_status_tool.md)
- [internal/agent/templates/agentic_fetch.md](internal/agent/templates/agentic_fetch.md)
- [internal/agent/templates/coder.md.tpl](internal/agent/templates/coder.md.tpl)
- [internal/agent/tools/context_test.go](internal/agent/tools/context_test.go)
- [internal/agent/tools/glob.go](internal/agent/tools/glob.go)
- [internal/agent/tools/glob_test.go](internal/agent/tools/glob_test.go)
- [internal/agent/tools/grep.go](internal/agent/tools/grep.go)
- [internal/agent/tools/grep_test.go](internal/agent/tools/grep_test.go)
- [internal/agent/tools/mcp/empty_media_test.go](internal/agent/tools/mcp/empty_media_test.go)
- [internal/agent/tools/rg.go](internal/agent/tools/rg.go)
- [internal/agent/tools/tools.go](internal/agent/tools/tools.go)
- [internal/filepathext/filepath.go](internal/filepathext/filepath.go)
- [internal/filepathext/filepath_test.go](internal/filepathext/filepath_test.go)
- [internal/fsext/fileutil.go](internal/fsext/fileutil.go)
- [internal/fsext/fileutil_test.go](internal/fsext/fileutil_test.go)
- [internal/fsext/ignore_test.go](internal/fsext/ignore_test.go)
- [internal/fsext/lookup.go](internal/fsext/lookup.go)
- [internal/fsext/lookup_test.go](internal/fsext/lookup_test.go)
- [internal/fsext/ls.go](internal/fsext/ls.go)
- [internal/fsext/ls_test.go](internal/fsext/ls_test.go)
- [internal/fsext/owner_others.go](internal/fsext/owner_others.go)
- [internal/fsext/owner_windows.go](internal/fsext/owner_windows.go)

</details>



This page documents the search tools available to the Crush agent: **glob**, **grep**, **ls**, **sourcegraph**, and **rg** (integrated via ripgrep). These tools allow the agent to discover files, list directory contents, and search through code using both local utilities and remote APIs, guided by embedded prompt templates and the `fsext` file system helper utilities.

All search tools are implemented as `fantasy.AgentTool` instances and are protected by the agent permission system.

---

## Shared Infrastructure: `fsext`

The `internal/fsext` package provides the foundational logic for gitignore-aware file walking, directory listing, pattern matching, and tree traversal utilized by `glob`, `ls`, and `grep`.

### Ignore-Rule Layering

Crush implements a hierarchical ignore system that merges built-in metadata exclusions, global user configuration, git ignore rules, and local project-specific ignore files (`.gitignore`, `.crushignore`).

**Diagram: Ignore Rule Priority and Data Flow (Natural Language to Code Entities)**

```mermaid
flowchart TD
    subgraph Natural_Language_Space
    UserQuery["UserQuery_FindFilesAndCode"]
    end

    subgraph Code_Entity_Space
    DL["directoryLister_internal_fsext_ls"]
    FID["fastIgnoreDirs_internal_fsext_ls"]
    CIP["commonIgnorePatterns_internal_fsext_ls"]
    GIP["gitGlobalIgnorePatterns_internal_fsext_ls"]
    CGIP["crushGlobalIgnorePatterns_internal_fsext_ls"]
    GDP["getDirPatterns_internal_fsext_ls"]
    CM["getCombinedMatcher_internal_fsext_ls"]
    SSP["ShouldSkip_internal_fsext_fileutil"]
    SSPD["ShouldSkipDir_internal_fsext_fileutil"]
    end

    UserQuery --> DL
    DL --> FID
    FID -->|"O(1) Match"| SKIP["Skip_File_or_Dir"]
    FID -->|"No Match"| CM
    CM --> CIP
    CM --> GIP
    CM --> CGIP
    CM --> GDP
    GDP -->|"Match"| SKIP
    GDP -->|"No Match"| KEEP["Process_File_or_Dir"]

    DL -- uses --> SSP
    DL -- uses --> SSPD
```
Sources: [internal/fsext/ls.go:22-41](), [internal/fsext/ls.go:140-156](), [internal/fsext/ls.go:193-222](), [internal/fsext/fileutil.go:77-79](), [internal/fsext/fileutil.go:83-85]()

### Ignore Sources and Lookup Helpers
1. **Fast Ignore**: `fastIgnoreDirs` [internal/fsext/ls.go:22-41]() provides $O(1)$ rejection for common metadata directories like `.git`, `node_modules`, and `__pycache__`.
2. **Common Patterns**: `commonIgnorePatterns` [internal/fsext/ls.go:46-83]() includes wildcards for build artifacts (`*.o`, `*.exe`) and editor swap files.
3. **Git Global**: `gitGlobalIgnorePatterns` [internal/fsext/ls.go:87-109]() loads patterns from the user's `core.excludesFile`.
4. **Crush Global**: `crushGlobalIgnorePatterns` [internal/fsext/ls.go:113-124]() loads patterns from `~/.config/crush/ignore`.
5. **Project Rules**: `getDirPatterns` [internal/fsext/ls.go:169-188]() dynamically reads `.gitignore` and `.crushignore` from the current directory and all ancestors up to the search root.
6. **Lookup Utilities**: `fsext.Lookup` and `fsext.LookupClosest` [internal/fsext/lookup.go:19-83]() traverse upward through directory trees to locate project-level configuration or marker files.

Sources: [internal/fsext/ls.go:22-41](), [internal/fsext/ls.go:46-83](), [internal/fsext/ls.go:87-109](), [internal/fsext/ls.go:113-124](), [internal/fsext/ls.go:169-188](), [internal/fsext/lookup.go:19-83]()

---

## Glob Tool

The `glob` tool matches file paths against patterns. It attempts to use `ripgrep` (`rg`) for high-performance file traversal before falling back to a Go-native implementation.

### Implementation Details
- **Entry Point**: `NewGlobTool` [internal/agent/tools/glob.go:53-95]().
- **Ripgrep Integration**: If `rg` is available, `globFiles` invokes `runRipgrep` [internal/agent/tools/glob.go:124-189](). It streams results via `StdoutPipe` to avoid buffering massive file lists in memory [internal/agent/tools/glob.go:136-140]().
- **Fallback**: If `rg` execution fails or the binary is missing, it falls back to `fsext.GlobGitignoreAwareCtx` [internal/fsext/fileutil.go:101-103]().
- **Normalization**: All paths are converted to forward slashes via `normalizeFilePaths` [internal/agent/tools/glob.go:191-195]().
- **Prompt Template**: The tool description and constraints are embedded via `go:embed` on `glob.md.tpl` [internal/agent/tools/glob.go:25-26]() and rendered using `globDescription()` [internal/agent/tools/glob.go:37-41]().

**Diagram: Glob Tool Execution Path**

```mermaid
sequenceDiagram
    participant A as Agent
    participant GT as NewGlobTool_internal_agent_tools_glob
    participant RG as runRipgrep_internal_agent_tools_glob
    participant FE as GlobGitignoreAwareCtx_internal_fsext_fileutil
    participant FW as FastGlobWalker_internal_fsext_fileutil
    participant DL as directoryLister_internal_fsext_ls

    A->>GT: GlobParams{Pattern, Path}
    GT->>RG: getRgCmd(pattern)
    alt rg exists and succeeds
        RG-->>GT: []string matches
    else rg missing/fails
        GT->>FE: GlobGitignoreAwareCtx(pattern, searchPath, limit)
        FE->>FW: NewFastGlobWalker(searchPath)
        FW->>DL: NewDirectoryLister(searchPath)
        DL-->>FW: directoryLister
        FW-->>FE: FastGlobWalker
        FE->>FE: fastwalk.Walk (with FW.ShouldSkip/ShouldSkipDir)
        FE-->>GT: []string matches
    end
    GT-->>A: GlobResponseMetadata + Output
```
Sources: [internal/agent/tools/glob.go:25-95](), [internal/agent/tools/glob.go:97-122](), [internal/agent/tools/glob.go:124-189](), [internal/agent/tools/glob.go:191-195](), [internal/fsext/fileutil.go:69-178](), [internal/fsext/ls.go:150-156]()

---

## LS Tool

The `ls` tool provides a structured view of a directory's immediate children, leveraging the `fsext` directory lister helpers.

- **Concurrency**: It utilizes `csync.Slice` and concurrent directory walking primitives to safely collect results [internal/fsext/ls.go:14]().
- **Filtering**: Automatically excludes files and directories matching ignore rules via `directoryLister` [internal/fsext/ls.go:140-156]().

Sources: [internal/fsext/ls.go:1-156]()

---

## Grep and RG Tools

Crush provides content searching through the `grep` tool, which intelligently selects between an external `ripgrep` binary and a native Go regex fallback.

### Implementation: `NewGrepTool`
The tool [internal/agent/tools/grep.go:124-192]() processes regex patterns and supports an optional `LiteralText` mode [internal/agent/tools/grep.go:134-136]() which escapes special characters via `escapeRegexPattern` [internal/agent/tools/grep.go:113-122]().

- **Regex Caching**: To prevent unbounded memory growth, `regexCache` [internal/agent/tools/grep.go:30-53]() wraps a `csync.Map`. Caches can be cleared via `ResetCache()` [internal/agent/tools/grep.go:56-59]().
- **Search Logic**: `searchFiles` [internal/agent/tools/grep.go:194-213]() first attempts `searchWithRipgrep`. If that fails, it falls back to pure Go regex search routines via `searchFilesWithRegex`.
- **Ripgrep Integration**: `searchWithRipgrep` [internal/agent/tools/grep.go:215-228]() executes `rg` and parses output, automatically injecting `.gitignore` and `.crushignore` rule paths.
- **Prompt Template**: The description is loaded from `grep.md.tpl` via `go:embed` [internal/agent/tools/grep.go:94-95]() and rendered via `grepDescription()` [internal/agent/tools/grep.go:106-110]().

**Diagram: Grep Tool Execution Flow (Natural Language Space to Code Entity Space)**

```mermaid
flowchart TD
    subgraph Natural_Language_Space
    UserPrompt["UserPrompt_SearchCodebaseForPattern"]
    end

    subgraph Code_Entity_Space
    GT["NewGrepTool_internal_agent_tools_grep"]
    GP["GrepParams_internal_agent_tools_grep"]
    SF["searchFiles_internal_agent_tools_grep"]
    SRG["searchWithRipgrep_internal_agent_tools_grep"]
    RGC["regexCache_internal_agent_tools_grep"]
    RC["ResetCache_internal_agent_tools_grep"]
    end

    UserPrompt --> GT
    GT --> GP
    GT --> SF
    SF --> SRG
    SRG -.->|"Fallback on error"| RGC
    RGC --> RC
```
Sources: [internal/agent/tools/grep.go:30-67](), [internal/agent/tools/grep.go:94-110](), [internal/agent/tools/grep.go:113-192](), [internal/agent/tools/grep.go:194-228]()

### Result Formatting
Matches are grouped by file path [internal/agent/tools/grep.go:154-162](). Individual line outputs are truncated to a maximum of 500 characters (`maxGrepContentWidth`) to protect the LLM context window [internal/agent/tools/grep.go:89-92]().

Sources: [internal/agent/tools/grep.go:89-192]()

---

## Sourcegraph Tool

The `sourcegraph` tool queries the Sourcegraph GraphQL API to perform code searches across remote repositories.

- **Execution**: Supports configurable context limits and request timeouts.
- **Formatting**: Translates GraphQL JSON payloads into structured Markdown summaries for the agent context.

Sources: [internal/agent/tools/tools.go:1-119]()

---

## Prompt Templates Guiding Search Tools

Agent behavior when invoking search tools is heavily guided by system prompt templates, notably `coder.md.tpl` [internal/agent/templates/coder.md.tpl:1-116]() and individual tool templates.

- **Autonomy & Discovery**: The prompt instructs the agent to be autonomous, searching the codebase for relevant files before editing (`READ THE RELEVANT CONTEXT BEFORE EDITING`) [internal/agent/templates/coder.md.tpl:6-7]().
- **Tool Constraints**: The agent is restricted to documented tools and must avoid guessing URLs or using unverified patch mechanisms [internal/agent/templates/coder.md.tpl:15-18]().
- **Conciseness**: Output formatting rules keep tool responses and conversational replies succinct [internal/agent/templates/coder.md.tpl:23-35]().

Sources: [internal/agent/templates/coder.md.tpl:1-116]()

---

# Page: LSP Integration

# LSP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.golangci.yml](.golangci.yml)
- [internal/agent/tools/diagnostics.go](internal/agent/tools/diagnostics.go)
- [internal/agent/tools/fetch.md.tpl](internal/agent/tools/fetch.md.tpl)
- [internal/agent/tools/lsp_call_hierarchy.go](internal/agent/tools/lsp_call_hierarchy.go)
- [internal/agent/tools/lsp_call_hierarchy.md](internal/agent/tools/lsp_call_hierarchy.md)
- [internal/agent/tools/lsp_definition.md](internal/agent/tools/lsp_definition.md)
- [internal/agent/tools/lsp_rename.md](internal/agent/tools/lsp_rename.md)
- [internal/agent/tools/lsp_replace_symbol.go](internal/agent/tools/lsp_replace_symbol.go)
- [internal/agent/tools/lsp_replace_symbol.md](internal/agent/tools/lsp_replace_symbol.md)
- [internal/agent/tools/lsp_symbols.md](internal/agent/tools/lsp_symbols.md)
- [internal/agent/tools/references.go](internal/agent/tools/references.go)
- [internal/agent/tools/search.go](internal/agent/tools/search.go)
- [internal/agent/tools/search_test.go](internal/agent/tools/search_test.go)
- [internal/agent/tools/testdata/ddg_anomaly_202.html](internal/agent/tools/testdata/ddg_anomaly_202.html)
- [internal/agent/tools/todos.go](internal/agent/tools/todos.go)
- [internal/agent/tools/todos_test.go](internal/agent/tools/todos_test.go)
- [internal/agent/tools/web_fetch.go](internal/agent/tools/web_fetch.go)
- [internal/agent/tools/web_fetch.md.tpl](internal/agent/tools/web_fetch.md.tpl)
- [internal/agent/tools/web_search.go](internal/agent/tools/web_search.go)
- [internal/lsp/client.go](internal/lsp/client.go)
- [internal/lsp/client_test.go](internal/lsp/client_test.go)
- [internal/lsp/handlers.go](internal/lsp/handlers.go)
- [internal/lsp/manager.go](internal/lsp/manager.go)
- [internal/lsp/manager_test.go](internal/lsp/manager_test.go)
- [internal/lsp/util/edit.go](internal/lsp/util/edit.go)
- [internal/lsp/util/edit_test.go](internal/lsp/util/edit_test.go)

</details>



## Purpose and Scope

This document describes Crush's Language Server Protocol (LSP) integration, which provides code intelligence capabilities to AI agents. The LSP system manages connections to language servers, synchronizes file state, collects diagnostics, and exposes code analysis through tools. This integration allows agents to access the same code intelligence features developers use in their editors, including diagnostics, references, and type information.

The LSP subsystem is built around `lsp.Manager` for lifecycle orchestration and `lsp.Client` for individual server communication.

Sources: `[internal/lsp/manager.go:1-22]()`, `[internal/lsp/client.go:1-30]()`

---

## Architecture Overview

The LSP integration follows a manager-coordinator architecture where an `lsp.Manager` instance lazily starts and coordinates multiple LSP server clients. Each language server runs as an independent process managed by an `lsp.Client` instance. Clients communicate using the `powernap` library, which implements the LSP protocol over JSON-RPC 2.0.

### Code Entity Map: LSP Subsystem

| System Name | Code Entity | File Path |
| :--- | :--- | :--- |
| **LSP Manager** | `lsp.Manager` | `[internal/lsp/manager.go:27-35]()` |
| **LSP Client** | `lsp.Client` | `[internal/lsp/client.go:32-69]()` |
| **Server State** | `lsp.ServerState` | `[internal/lsp/client.go:68]()` |
| **Diagnostic Cache** | `csync.VersionedMap` | `[internal/lsp/client.go:57]()` |
| **Open File Tracker** | `csync.Map` | `[internal/lsp/client.go:65]()` |
| **Powernap Client** | `powernap.Client` | `[internal/lsp/client.go:33]()` |

```mermaid
graph TB
    subgraph "Natural Language Space: Application Architecture"
        N1["Application Runtime"]
        N2["LSP Manager Service"]
        N3["Individual LSP Client Process"]
        N4["Agent Tool Layer"]
    end

    subgraph "Code Entity Space: Internal Package Structures"
        App["app.App"]
        LSPManager["lsp.Manager<br/>internal/lsp/manager.go"]
        Clients["clients: csync.Map[string, *Client]"]
        PowernapConfigMgr["manager: powernapconfig.Manager"]
        Callback["callback: func(string, *Client)"]
        
        Client["lsp.Client<br/>internal/lsp/client.go"]
        ClientState["serverState: atomic.Value"]
        Diagnostics["diagnostics: csync.VersionedMap"]
        OpenFiles["openFiles: csync.Map"]
        PowernapClient["powernap.Client"]
        
        DiagnosticsTool["NewDiagnosticsTool<br/>internal/agent/tools/diagnostics.go"]
        ReferencesTool["NewReferencesTool"]
        ReplaceSymbolTool["NewReplaceSymbolTool"]
    end

    N1 --> App
    N2 --> LSPManager
    N3 --> Client
    N4 --> DiagnosticsTool

    App --> LSPManager
    LSPManager --> Clients
    LSPManager --> PowernapConfigMgr
    LSPManager --> Callback
    Clients --> Client
    Client --> ClientState
    Client --> Diagnostics
    Client --> OpenFiles
    Client --> PowernapClient

    DiagnosticsTool -.-> LSPManager
    ReferencesTool -.-> LSPManager
    ReplaceSymbolTool -.-> LSPManager
```

**Diagram: LSP Architecture Bridging Natural Language and Code Entity Spaces**

The `lsp.Manager` maintains a map of active clients and uses powernap's configuration manager to merge default LSP configurations with user settings `[internal/lsp/manager.go:38-62]()`. Each `lsp.Client` wraps a `powernap.Client` for protocol communication and maintains diagnostic caches, open file tracking, and server state `[internal/lsp/client.go:32-69]()`.

Sources: `[internal/lsp/manager.go:27-73]`, `[internal/lsp/client.go:32-69]()`

---

## Client Lifecycle & Server State Machine

### Initialization Sequence

LSP clients are initialized lazily when files are accessed. The `Manager.Start` method detects which servers should handle a file and starts them asynchronously.

```mermaid
stateDiagram-v2
    state "StateStopped" as StateStopped
    state "Manager.Start()" as StartCall
    state "StateStarting" as StateStarting
    state "Client.Initialize()" as InitCall
    state "StateReady" as StateReady
    state "StateError" as StateError
    state "Client.Kill() / Close()" as StopCall

    StateStopped --> StateStarting : StartCall
    StateStarting --> StateReady : InitCall Success
    StateStarting --> StateError : InitCall Failure
    StateReady --> StateError : Runtime Error
    StateReady --> StateStopped : StopCall
    StateError --> StateStopped : StopCall
```

**Diagram: LSP Client State Machine & Code Identifiers**

The initialization sequence is managed by `Manager.Start` `[internal/lsp/manager.go:104-119]()` and `Manager.startServer` `[internal/lsp/manager.go:153-251]()`:

1. **File Detection**: `Manager.Start` `[internal/lsp/manager.go:104-119]()` checks if the file path is within the working directory and iterates through configured servers.
2. **Command Validation**: For non-user-configured servers, the manager validates that the command exists using `exec.LookPath` `[internal/lsp/manager.go:181-183]()`. Generic commands like `node` or `python` are skipped for auto-start `[internal/lsp/manager.go:123-151]()`.
3. **Client Creation**: `lsp.New` `[internal/lsp/client.go:72-102]()` creates a `Client` instance, resolving the command and arguments via `VariableResolver` `[internal/lsp/client.go:191-194]()`.
4. **LSP Handshake**: `Client.Initialize` `[internal/lsp/client.go:105-138]()` calls the powernap `Initialize` method and registers standard handlers for diagnostics and workspace edits `[internal/lsp/client.go:231-236]()`.
5. **Ready Wait**: Clients transition through `StateStarting` to `StateReady` upon successful handshake.

Sources: `[internal/lsp/manager.go:104-251]`, `[internal/lsp/client.go:72-138]`, `[internal/lsp/client.go:231-236]()`

### Shutdown and Force Termination

The `Manager` provides methods to terminate clients:
- **StopAll**: Gracefully shuts down all active clients.
- **KillAll**: Forcefully terminates all client processes immediately.

Individual clients implement `Close(ctx)` `[internal/lsp/client.go:161-185]()` which attempts a graceful LSP shutdown with a 5-second timeout `[internal/lsp/client.go:141]()` before falling back to `Kill()` `[internal/lsp/client.go:144]()`.

Sources: `[internal/lsp/manager.go:343-386]`, `[internal/lsp/client.go:141-185]()`

---

## Core Client Operations

### File Synchronization

LSP servers operate on a synchronized view of files. The `Client` manages this through:
- **OpenFile**: Ensures a file is opened in the LSP server.
- **NotifyChange**: Sends text document change notifications when files are modified.
- **OpenFileOnDemand**: A helper used by tools to ensure a file is ready before performing analysis `[internal/lsp/client.go:481-502]()`.

Sources: `[internal/lsp/client.go:426-502]()`

### Diagnostics Handling

Diagnostics are received via notifications and cached in a `csync.VersionedMap`.

```mermaid
sequenceDiagram
    participant S as "protocol.PublishDiagnosticsParams"
    participant C as "lsp.Client"
    participant H as "HandleDiagnostics()"
    participant M as "csync.VersionedMap"
    
    S->>C: "textDocument/publishDiagnostics notification"
    C->>H: "HandleDiagnostics(client, params)"
    H->>M: "diagnostics.Set(URI, Diagnostics)"
    H->>C: "onDiagnosticsChanged(name, totalCount)"
```

**Diagram: Diagnostic Event Flow**

The `HandleDiagnostics` function `[internal/lsp/handlers.go:114-133]()` updates the client's internal cache and triggers a callback to notify the application of the new diagnostic count.

Sources: `[internal/lsp/handlers.go:114-133]`, `[internal/lsp/client.go:57-62]()`

---

## File Watcher Integration

LSP servers can register to watch files for changes dynamically. Crush handles these registrations through `HandleRegisterCapability` `[internal/lsp/handlers.go:29-55]()`:

1. The server sends `client/registerCapability` with `workspace/didChangeWatchedFiles` `[internal/lsp/handlers.go:38]()`.
2. `lsp.RegisterFileWatchHandler` `[internal/lsp/handlers.go:82-84]()` plugs in the filesystem watcher.
3. When the watcher detects modifications, it notifies the client via `notifyFileWatchRegistration` `[internal/lsp/handlers.go:87-91]()`.

Sources: `[internal/lsp/handlers.go:29-91]()`

---

## Workspace Edits and Utilities

Crush supports `workspace/applyEdit` requests from LSP servers, allowing servers to perform automated refactorings across files:
- **Handler**: `HandleApplyEdit` `[internal/lsp/handlers.go:58-73]()` unmarshals edit parameters and applies them via `util.ApplyWorkspaceEdit`.
- **Text Edits**: `applyTextEdits` `[internal/lsp/util/edit.go:14-87]()` handles low-level text string replacements, sorting edits in reverse document order to preserve offset validity during multi-edit operations `[internal/lsp/util/edit.go:49-57]()`. It supports UTF-8, UTF-16, and UTF-32 offset encodings `[internal/lsp/util/edit.go:102-120]()`.
- **Document Changes**: `applyDocumentChange` `[internal/lsp/util/edit.go:171-234]()` handles file creation, deletion, and renaming operations requested by language servers.

Sources: `[internal/lsp/handlers.go:58-73]`, `[internal/lsp/util/edit.go:14-120]`, `[internal/lsp/util/edit.go:171-234]()`

---

## LSP Agent Tools

Crush provides a comprehensive suite of tools for agents to query and manipulate code via LSP:

1. **`lsp_diagnostics`**: Exposes code diagnostics (errors, warnings, hints, information) to the agent. Implemented via `NewDiagnosticsTool` `[internal/agent/tools/diagnostics.go:27-37]()` and aggregates results using `getDiagnostics` `[internal/agent/tools/diagnostics.go:130-178]()`.
2. **`lsp_references`**: Finds all references to a symbol by name via `Client.FindReferences` `[internal/lsp/client.go:526-540]()` and `NewReferencesTool` `[internal/agent/tools/references.go:30-75]()`.
3. **`lsp_restart`**: Restarts a specific LSP server or all servers via `Client.Restart()` `[internal/lsp/client.go:246-300]()` and `NewRestartTool`.
4. **`lsp_symbols`**: Retrieves document symbols for a file using `Client.DocumentSymbols`.
5. **`lsp_definition`**: Finds the exact definition of a symbol via `Client.Definition`.
6. **`lsp_rename`**: Performs a workspace-wide symbol rename via `Client.Rename`.
7. **`lsp_replace_symbol`**: Replaces, inserts, or deletes an entire symbol (function, method, class) by name using LSP document symbols to determine exact line/character boundaries, bypassing raw string matching errors (`NewReplaceSymbolTool` in `[internal/agent/tools/lsp_replace_symbol.go:46-51]()`).
8. **`lsp_call_hierarchy`**: Explores incoming and outgoing function calls via `Client.PrepareCallHierarchy`.

Sources: `[internal/agent/tools/diagnostics.go:27-178]`, `[internal/agent/tools/references.go:30-75]`, `[internal/lsp/client.go:246-300]`, `[internal/lsp/client.go:526-540]`, `[internal/agent/tools/lsp_replace_symbol.go:46-51]()`

---

# Page: MCP Integration

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/tools/mcp-tools.go](internal/agent/tools/mcp-tools.go)
- [internal/agent/tools/mcp/init.go](internal/agent/tools/mcp/init.go)
- [internal/agent/tools/mcp/init_test.go](internal/agent/tools/mcp/init_test.go)
- [internal/agent/tools/mcp/lifecycle.go](internal/agent/tools/mcp/lifecycle.go)
- [internal/agent/tools/mcp/lifecycle_test.go](internal/agent/tools/mcp/lifecycle_test.go)
- [internal/agent/tools/mcp/process_unix_test.go](internal/agent/tools/mcp/process_unix_test.go)
- [internal/agent/tools/mcp/prompts.go](internal/agent/tools/mcp/prompts.go)
- [internal/agent/tools/mcp/resources.go](internal/agent/tools/mcp/resources.go)
- [internal/agent/tools/mcp/tools.go](internal/agent/tools/mcp/tools.go)
- [internal/config/docker_mcp.go](internal/config/docker_mcp.go)
- [internal/config/docker_mcp_test.go](internal/config/docker_mcp_test.go)
- [internal/config/mcp_resolved_url_test.go](internal/config/mcp_resolved_url_test.go)
- [internal/config/mcp_sessionless_test.go](internal/config/mcp_sessionless_test.go)
- [internal/config/recent_models_test.go](internal/config/recent_models_test.go)
- [internal/config/resolve_real_test.go](internal/config/resolve_real_test.go)
- [internal/config/scopeb_race_test.go](internal/config/scopeb_race_test.go)
- [internal/oauth/mcp/handler.go](internal/oauth/mcp/handler.go)
- [internal/oauth/mcp/handler_test.go](internal/oauth/mcp/handler_test.go)
- [internal/oauth/mcp/savingtokensource.go](internal/oauth/mcp/savingtokensource.go)
- [internal/proto/requests_test.go](internal/proto/requests_test.go)
- [internal/ui/dialog/mcp_auth.go](internal/ui/dialog/mcp_auth.go)

</details>



This page documents the Model Context Protocol (MCP) subsystem within Crush, covering `mcp.Initialize`, the client state machine, network and stdio transports, the event broker, tool, prompt, and resource retrieval, `RunTool`, Docker MCP integration, the OAuth subsystem (`mcpoauth.Handler`), and the `mcp-tools` adapter layer.

---

## 1. Overview & Architecture

MCP servers extend the Crush agent with external tools, prompts, and resources. Each configured server in the `mcp` block of `crush.json` is managed as an independent client session.

**Configuration Source:** `config.MCPConfig` [internal/config/config.go:166-186]()

| Field | Type | Purpose |
|---|---|---|
| `type` | `MCPType` | Transport protocol: `stdio`, `sse`, or `http` |
| `command` | `string` | Executable path for `stdio` servers |
| `args` | `[]string` | Command arguments for `stdio` servers |
| `env` | `map[string]string` | Environment variables (supports shell expansion) |
| `url` | `string` | Endpoint URL for `http` or `sse` servers |
| `headers` | `map[string]string` | HTTP headers (supports shell expansion) |
| `timeout` | `int` | Connection timeout in seconds (default: 15) |
| `disabled` | `bool` | Skips client initialization entirely |
| `enabled_tools` | `[]string` | Allowlist of tool names to expose |
| `disabled_tools` | `[]string` | Denylist of tool names to exclude |

### Package Layout

All core MCP runtime logic resides in `internal/agent/tools/mcp/`, while the adapter binding MCP tools into fantasy agent tools lives in `internal/agent/tools/mcp-tools.go`.

| File Path | Code Responsibility |
|---|---|
| `internal/agent/tools/mcp/init.go` | Initialization gates, `ClientSession`, states, and package-level broker [internal/agent/tools/mcp/init.go:1-78]() |
| `internal/agent/tools/mcp/tools.go` | Tool discovery, `RunTool`, filtering, and base64 normalization [internal/agent/tools/mcp/tools.go:1-110]() |
| `internal/agent/tools/mcp/prompts.go` | Prompt discovery and retrieval [internal/agent/tools/mcp/prompts.go:1-20]() |
| `internal/agent/tools/mcp/resources.go` | Resource discovery (`ListResources`) and reading (`ReadResource`) [internal/agent/tools/mcp/resources.go:1-56]() |
| `internal/agent/tools/mcp/channel.go` | Experimental `claude/channel` notification parser and renderer [internal/agent/tools/mcp/channel.go:1-150]() |
| `internal/agent/tools/mcp-tools.go` | `tools.Tool` implementation wrapping MCP tools for `fantasy.AgentTool` [internal/agent/tools/mcp-tools.go:1-157]() |

Sources: [internal/config/config.go:166-186](), [internal/agent/tools/mcp/init.go:1-78](), [internal/agent/tools/mcp/tools.go:1-110](), [internal/agent/tools/mcp/prompts.go:1-20](), [internal/agent/tools/mcp/resources.go:1-56](), [internal/agent/tools/mcp/channel.go:1-150](), [internal/agent/tools/mcp-tools.go:1-157]()

---

## 2. Client State Machine and Lifecycle

Each named MCP server transitions through a strict lifecycle tracked in package maps (`states` and `sessions`) [internal/agent/tools/mcp/init.go:73-75]().

### State Machine Diagram

Title: MCP Client State Machine

```mermaid
stateDiagram-v2
    direction LR
    [*] --> StateDisabled: "m.Disabled == true"
    [*] --> StateStarting: "Initialize() / InitializeSingle()"
    StateStarting --> StateConnected: "createSession() + getTools() ok"
    StateStarting --> StateNeedsAuth: "401 Unauthorized / OAuth required"
    StateStarting --> StateError: "transport or discovery failure"
    StateConnected --> StateError: "ping/reconnect failure in getOrRenewClient()"
    StateError --> StateConnected: "getOrRenewClient() recovery success"
```
Sources: [internal/agent/tools/mcp/init.go:68-159]()

### State Constants

| State Constant | Numeric Value | Description |
|---|---|---|
| `StateDisabled` | `0` | Server is disabled via configuration. |
| `StateStarting` | `1` | Connection and handshake are in flight. |
| `StateConnected` | `2` | Connected, initialized, and capabilities retrieved. |
| `StateError` | `3` | Connection broken, timed out, or faulted. |
| `StateNeedsAuth` | `4` | Requires interactive OAuth authorization. |

States are wrapped in the `ClientInfo` struct [internal/agent/tools/mcp/init.go:211-218](). Any state modification invokes `updateState`, publishing an `Event` to the package-level `broker` [internal/agent/tools/mcp/init.go:76](). `ArmInit` and `DisarmInit` manage synchronization gates during application startup [internal/agent/tools/mcp/init.go:119-134]().

### Natural Language to Code Entity Mapping: Initialization

Title: MCP Initialization Flow

```mermaid
graph TD
    NL1["Start Application Startup"] --> Code1["app.New() calls mcp.ArmInit()"]
    Code1 --> Code2["mcp.Initialize() launches goroutines"]
    Code2 --> Code3["mcp.initClient() executes"]
    Code3 --> Code4["mcp.createSession() instantiates transport"]
    Code4 --> Code5["mcp.registerSessionTools() queries tools"]
    Code5 --> Code6["mcp.updateState() transitions to StateConnected"]
```
Sources: [internal/agent/tools/mcp/init.go:76-134]()

---

## 3. Transports and Variable Resolution

Transports are constructed via `createTransport` [internal/agent/tools/mcp/init.go:429-497](), bridging configuration fields to the underlying `github.com/modelcontextprotocol/go-sdk/mcp` library.

### Transport Dispatch

Title: Transport Creation and Variable Resolution

```mermaid
flowchart TD
    CFG["config.MCPConfig"] --> DT{MCPType}
    DT -->|MCPStdio| ST["mcp.NewCommandTransport\nexec.CommandContext"]
    DT -->|MCPHttp| HT["mcp.NewStreamableClientTransport\nheaderRoundTripper"]
    DT -->|MCPSSE| SS["mcp.NewSSEClientTransport\nheaderRoundTripper"]

    ST --> RES1["VariableResolver.ResolveEnv()\nResolves shell templates in env/command/args"]
    HT --> RES2["VariableResolver.ResolveHeaders()\nResolves shell templates in headers/url"]
    SS --> RES2
```
Sources: [internal/agent/tools/mcp/init.go:429-497]()

- **Stdio**: Executes local commands with arguments and resolved environment variables via `VariableResolver` [internal/agent/tools/mcp/init.go:446-463]().
- **HTTP / SSE**: Wraps requests with `headerRoundTripper` to inject authenticated headers [internal/agent/tools/mcp/init.go:471-489]().

### Docker MCP Support

Crush provides built-in integration for Docker MCP. `IsDockerMCPAvailable` executes `docker mcp version` with a 5-second timeout [internal/config/docker_mcp.go:30-36](). If available, `DockerMCPConfig` defines a stdio transport running `docker mcp gateway run` [internal/config/docker_mcp.go:74-81]().

The `ConfigStore` exposes helpers such as `PrepareDockerMCPConfig`, `PersistDockerMCPConfig`, `EnableDockerMCP`, and `DisableDockerMCP` to manage Docker MCP settings dynamically [internal/config/docker_mcp.go:85-131]().

Sources: [internal/config/docker_mcp.go:30-131]()

---

## 4. Event Broker and Claude Channels

State updates, list modifications, and channel messages flow through a pubsub broker:

```go
var broker = pubsub.NewBroker[Event]()
```
[internal/agent/tools/mcp/init.go:76]()

### Event Types

- `EventStateChanged`: Triggered on state transitions [internal/agent/tools/mcp/init.go:181]().
- `EventToolsListChanged`: Triggered when tools change [internal/agent/tools/mcp/init.go:182]().
- `EventPromptsListChanged`: Triggered when prompts change [internal/agent/tools/mcp/init.go:183]().
- `EventResourcesListChanged`: Triggered when resources change [internal/agent/tools/mcp/init.go:184]().
- `EventChannelMessage`: Triggered when a channel server pushes `notifications/claude/channel` [internal/agent/tools/mcp/init.go:185-189]().

### Claude Channel Integration

Crush implements the experimental `claude/channel` capability, allowing servers to push unsolicited events directly into session context as `<channel>` XML elements [internal/agent/tools/mcp/channel.go:19-24]().

Sources: [internal/agent/tools/mcp/init.go:76-189](), [internal/agent/tools/mcp/channel.go:1-150]()

---

## 5. Tools, Prompts, and Resources Retrieval

### Tool Discovery and Execution

`getTools` invokes `session.ListTools` [internal/agent/tools/mcp/tools.go:154-163](). Retrieved tools are filtered through `filterTools` using `EnabledTools` (allowlist) and `DisabledTools` (denylist) [internal/agent/tools/mcp/tools.go:180-202]().

`RunTool` handles tool execution [internal/agent/tools/mcp/tools.go:41-61]() and normalizes media content:

Title: MCP Tool Execution Pipeline

```mermaid
graph TD
    RT["mcp.RunTool(ctx, cfg, name, toolName, input)"] --> UN["json.Unmarshal input arguments"]
    UN --> CL["Get or renew client session via getOrRenewClient()"]
    CL --> CT["session.CallTool()"]
    CT --> NC{Content Type}
    NC -->|TextContent| TX["Accumulate textParts"]
    NC -->|ImageContent| IM["Extract base64 or raw bytes via ensureRawBytes()"]
    NC -->|AudioContent| AU["Extract media bytes"]
    IM --> RES["Return ToolResult (text, image, or media)"]
    AU --> RES
    TX --> RES
```
Sources: [internal/agent/tools/mcp/tools.go:41-94]()

`ensureRawBytes` normalizes base64 data streams returned by non-standard transports (such as Docker containers) [internal/agent/tools/mcp/tools.go:204-227]().

### Resources and Prompts

- **Resources:** `ListResources` and `ReadResource` interact with server resource capabilities [internal/agent/tools/mcp/resources.go:27-56](). JSON-RPC `Method not found` errors are handled gracefully for servers lacking resource endpoints [internal/agent/tools/mcp/resources.go:93-107]().
- **Prompts:** `ListPrompts` and `GetPromptMessages` manage server-provided prompt templates [internal/agent/tools/mcp/prompts.go:1-46]().

Sources: [internal/agent/tools/mcp/tools.go:41-227](), [internal/agent/tools/mcp/resources.go:27-107](), [internal/agent/tools/mcp/prompts.go:1-46]()

---

## 6. OAuth Subsystem for MCP

MCP HTTP servers requiring authentication integrate with `mcpoauth.Handler` [internal/oauth/mcp/handler.go:72-98]().

### Handler Responsibilities

- Implements `auth.OAuthHandler` from the official MCP Go SDK [internal/oauth/mcp/handler.go:100]().
- Manages dynamic client registration and token exchange [internal/oauth/mcp/handler.go:111-180]().
- Persists tokens and captured client configurations via callback hooks (`onTokenRefresh`), avoiding repeated browser prompts across restarts [internal/oauth/mcp/handler.go:111-177]().
- Uses `callbackReceiver` to listen on localhost ports during the authorization code grant flow [internal/oauth/mcp/handler.go:120-154]().
- Supports non-interactive background startup via `ErrInteractiveAuthRequired` if user confirmation is missing [internal/oauth/mcp/handler.go:27-34]().

Sources: [internal/oauth/mcp/handler.go:27-180]()

---

## 7. The `mcp-tools` Adapter

The adapter layer binds discovered MCP tools into `fantasy.AgentTool` implementations consumed by the agent coordinator [internal/agent/tools/mcp-tools.go:23-38]().

### Natural Language to Code Entity Mapping: Tool Execution

Title: MCP Adapter Tool Execution

```mermaid
graph TD
    NL["User prompt triggers agent loop"] --> Code1["tools.GetMCPTools() iterates mcp.Tools()"]
    Code1 --> Code2["tools.Tool implements fantasy.AgentTool"]
    Code2 --> Code3["tools.Tool.Run() evaluates permission via permission.Service"]
    Code3 --> Code4["tools.Tool.Run() calls mcp.RunTool()"]
    Code4 --> Code5["mcp.RunTool() executes call and returns ToolResult"]
```
Sources: [internal/agent/tools/mcp-tools.go:23-157]()

### Adapter Structure and Whitelisting

Title: MCP Tool Structure and Inheritance

```mermaid
classDiagram
    class Tool {
        -mcpName string
        -tool *mcp.Tool
        -cfg *config.ConfigStore
        -permissions permission.Service
        -workingDir string
        +Name() string
        +Info() fantasy.ToolInfo
        +Run(ctx, params) fantasy.ToolResponse
    }
    class fantasyAgentTool {
        <<interface>>
        +Name() string
        +Info() ToolInfo
        +Run(ctx, ToolCall) ToolResponse
    }
    Tool ..|> fantasyAgentTool
```
Sources: [internal/agent/tools/mcp-tools.go:40-97]()

- **Naming Convention:** Tools are exposed as `mcp_{serverName}_{toolName}` [internal/agent/tools/mcp-tools.go:58-60]().
- **Permission Gating:** Tool executions require user authorization via `m.permissions.Request` [internal/agent/tools/mcp-tools.go:114-126]().
- **Docker Tool Whitelist:** Administrative Docker MCP tools (such as `mcp_docker_mcp-find`, `mcp_docker_mcp-add`, and `mcp_docker_code-mode`) bypass permission checks [internal/agent/tools/mcp-tools.go:15-21](), [internal/agent/tools/mcp-tools.go:113]().

Sources: [internal/agent/tools/mcp-tools.go:15-157]()

---

# Page: Network Tools

# Network Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.golangci.yml](.golangci.yml)
- [internal/agent/tools/diagnostics.go](internal/agent/tools/diagnostics.go)
- [internal/agent/tools/download.go](internal/agent/tools/download.go)
- [internal/agent/tools/edit.go](internal/agent/tools/edit.go)
- [internal/agent/tools/fetch.go](internal/agent/tools/fetch.go)
- [internal/agent/tools/fetch.md.tpl](internal/agent/tools/fetch.md.tpl)
- [internal/agent/tools/fetch_test.go](internal/agent/tools/fetch_test.go)
- [internal/agent/tools/ls.go](internal/agent/tools/ls.go)
- [internal/agent/tools/multiedit.go](internal/agent/tools/multiedit.go)
- [internal/agent/tools/multiedit_test.go](internal/agent/tools/multiedit_test.go)
- [internal/agent/tools/references.go](internal/agent/tools/references.go)
- [internal/agent/tools/search.go](internal/agent/tools/search.go)
- [internal/agent/tools/search_test.go](internal/agent/tools/search_test.go)
- [internal/agent/tools/sourcegraph.go](internal/agent/tools/sourcegraph.go)
- [internal/agent/tools/testdata/ddg_anomaly_202.html](internal/agent/tools/testdata/ddg_anomaly_202.html)
- [internal/agent/tools/view.go](internal/agent/tools/view.go)
- [internal/agent/tools/view_test.go](internal/agent/tools/view_test.go)
- [internal/agent/tools/web_fetch.go](internal/agent/tools/web_fetch.go)
- [internal/agent/tools/web_fetch.md.tpl](internal/agent/tools/web_fetch.md.tpl)
- [internal/agent/tools/web_search.go](internal/agent/tools/web_search.go)
- [internal/agent/tools/write.go](internal/agent/tools/write.go)
- [internal/agent/tools/write_permission_test.go](internal/agent/tools/write_permission_test.go)

</details>



This page documents the network-enabled tools in `crush`: the `fetch` tool for retrieving web content, the `agentic_fetch` tool for AI-powered web research, the `web_fetch` tool for sub-agents, and the `web_search` tool for DuckDuckGo integration. These tools allow the agent to access real-time information and documentation from the internet, converting complex formats like HTML into LLM-friendly Markdown.

---

## Overview

Network tools extend the agent's reach beyond the local file system. They handle the complexities of HTTP communication, content-type negotiation, and data transformation.

1.  **`fetch`**: A parallel-capable tool that retrieves a URL and converts HTML to Markdown [internal/agent/tools/fetch.go:21-43]().
2.  **`agentic_fetch`**: Spawns a sub-agent to search, fetch, and analyze web content to answer complex questions [internal/agent/agentic_fetch_tool.go:53-69]().
3.  **`web_search`**: Integration with DuckDuckGo to find relevant URLs, returning titles and snippets [internal/agent/tools/search.go:20-25]().
4.  **`web_fetch`**: A specialized version of fetch used by sub-agents that handles large content by saving to temp files [internal/agent/tools/web_fetch.go:25-80]().
5.  **`download`**: A tool specifically for saving remote assets to the local disk [internal/agent/tools/download.go:53-169]().
6.  **`sourcegraph`**: Queries the Sourcegraph GraphQL API for code search [internal/agent/tools/sourcegraph.go:50-155]().

Sources: [internal/agent/tools/fetch.go:21-43](), [internal/agent/agentic_fetch_tool.go:53-69](), [internal/agent/tools/download.go:53-169](), [internal/agent/tools/sourcegraph.go:50-155](), [internal/agent/tools/search.go:20-25]()

---

## The Fetch Tool (`fetch`)

The `fetch` tool is the primary mechanism for the agent to "read" a webpage. It is defined using `fantasy.NewParallelAgentTool`, allowing multiple fetch requests to execute concurrently [internal/agent/tools/fetch.go:45-61]().

### Request Options and Timeouts
The tool accepts `FetchParams` including the `URL`, a preferred `Format` (`text`, `markdown`, or `html`), and an optional `Timeout` [internal/agent/tools/fetch.go:62-69]().
- **Default Timeout**: 30 seconds (configured in the `http.Client`) [internal/agent/tools/fetch.go:52-56]().
- **Maximum Timeout**: 120 seconds [internal/agent/tools/fetch.go:99-100]().
- **User-Agent**: `crush/1.0` [internal/agent/tools/fetch.go:118-118]().

Sources: [internal/agent/tools/fetch.go:52-118]()

### Content-Type and Conversion Logic
The tool inspects the `Content-Type` header to determine how to process the body:

| Format Requested | Content-Type | Transformation Logic |
| :--- | :--- | :--- |
| `text` | `text/html` | Uses `goquery` to extract text from the `<body>` and collapses whitespace [internal/agent/tools/fetch.go:196-206](). |
| `markdown` | `text/html` | Uses `github.com/JohannesKaufmann/html-to-markdown` to convert DOM to Markdown [internal/agent/tools/fetch.go:208-217](). |
| `html` | `text/html` | Returns only the inner HTML of the `<body>` tag using `goquery` [internal/agent/tools/fetch.go:170-183](). |

Sources: [internal/agent/tools/fetch.go:145-184](), [internal/agent/tools/fetch.go:196-217]()

### Large Content Handling
To prevent context window overflow, `fetch` enforces a `MaxFetchSize` of **100KB** [internal/agent/tools/fetch.go:20-23]().
- The response body is read via `io.LimitReader` [internal/agent/tools/fetch.go:134-134]().
- If the final processed content exceeds this limit, it is truncated [internal/agent/tools/fetch.go:185-189]().

Sources: [internal/agent/tools/fetch.go:20-23](), [internal/agent/tools/fetch.go:134-134](), [internal/agent/tools/fetch.go:185-189]()

---

## Agentic Fetch and Web Search

The `agentic_fetch` tool provides a higher-level interface for research. It spawns a sub-agent equipped with specialized tools [internal/agent/agentic_fetch_tool.go:66-188]().

### Implementation of `agentic_fetch`
- **Sub-Agent Tools**: The sub-agent has access to `web_search`, `web_fetch`, `glob`, `grep`, `view`, and `sourcegraph` [internal/agent/agentic_fetch_tool.go:165-174]().
- **Modes**: 
    - **URL Mode**: Fetches the provided URL using fetch wrappers [internal/agent/agentic_fetch_tool.go:110-115]().
    - **Search Mode**: Instructs the agent to use `web_search` to find relevant info [internal/agent/agentic_fetch_tool.go:136-139]().
- **Large Content Redirection**: If content exceeds thresholds, it is saved to a temp file in a directory created via `os.MkdirTemp` within the data directory, and the agent is instructed to use `view` and `grep` on that file [internal/agent/agentic_fetch_tool.go:102-135]().

### Web Fetch (`web_fetch`)
Used primarily by sub-agents, `web_fetch` automatically converts HTML to Markdown and handles large content by saving it to a temporary file [internal/agent/tools/web_fetch.go:25-80]().
- If content exceeds limits, it creates a file using `os.CreateTemp` [internal/agent/tools/web_fetch.go:54-59]().
- It returns the path to the temp file and instructs the sub-agent to use `view` or `grep` [internal/agent/tools/web_fetch.go:69-71]().

### Web Search (`web_search`)
The `web_search` tool integrates with DuckDuckGo to find relevant information [internal/agent/tools/search.go:20-25]().
- **Parameters**: Accepts a `query` and an optional `max_results` (capped at 20) [internal/agent/tools/search.go:70-73]().
- **Implementation**: Calls `searchDuckDuckGo` which scrapes `lite.duckduckgo.com` with randomized headers [internal/agent/tools/search.go:70-113]().
- **Anomaly Detection**: The scraper detects DuckDuckGo's bot-detection pages (returning `errSearchRateLimited`) by checking for specific markers like `anomaly-modal` or `Unfortunately, bots use DuckDuckGo too` [internal/agent/tools/search.go:51-64](), [internal/agent/tools/search.go:105-110]().

Sources: [internal/agent/agentic_fetch_tool.go:102-174](), [internal/agent/tools/web_fetch.go:25-80](), [internal/agent/tools/search.go:51-113]()

---

## Data Flow: From URL to Agent

The following diagrams bridge the "Natural Language Space" (the agent's intent) to the "Code Entity Space" (the specific Go functions and types).

### Network Tool Execution Flow

```mermaid
flowchart TD
    title "Network Tool Execution Flow"
    A["LLM Tool Call: 'fetch https://example.com'"] --> B["fantasy.ToolCall"]
    B --> C["NewFetchTool handler"]
    C --> D["permission.Service.Request"]
    D -->|"Granted"| E["http.Client.Do"]
    E --> F["http.Response"]
    F --> G{"Content-Type?"}
    G -->|"text/html format=text"| H["extractTextFromHTML"]
    G -->|"text/html format=markdown"| I["convertHTMLToMarkdown"]
    G -->|"other"| J["Pass-through content"]
    H --> K["goquery.NewDocumentFromReader"]
    I --> L["md.NewConverter"]
    K --> M["fantasy.ToolResponse"]
    L --> M
    J --> M
    M --> N["SessionAgent Result Loop"]
```

Sources: [internal/agent/tools/fetch.go:45-97](), [internal/agent/tools/fetch.go:145-184](), [internal/agent/tools/fetch.go:196-217]()

### Agentic Fetch Architecture

```mermaid
flowchart TD
    title "Agentic Fetch Architecture"
    A["agentCoordinator.agenticFetchTool"] --> B["buildAgentModels"]
    B --> C["NewSessionAgent"]
    C --> D["runSubAgent"]
    D --> E["NewWebSearchTool"]
    D --> F["NewWebFetchTool"]
    D --> G["NewSourcegraphTool"]
    D --> H["NewGlobTool"]
    D --> I["NewGrepTool"]
    D --> J["NewViewTool"]
    F --> K{"Content Size > LargeContentThreshold?"}
    K -->|"Yes"| L["os.CreateTemp"]
    K -->|"No"| M["Return content directly"]
```

Sources: [internal/agent/agentic_fetch_tool.go:53-188](), [internal/agent/tools/web_fetch.go:25-80]()

---

## Download Tool (`download`)

The `download` tool saves data directly to the user's workspace [internal/agent/tools/download.go:21-31]().

- **Permissions**: It triggers a `permission.CreatePermissionRequest` with the action `download` [internal/agent/tools/download.go:90-100]().
- **Storage**: It uses `ensureParentDir` to ensure the destination path exists and `io.Copy` to stream the response body directly to a file [internal/agent/tools/download.go:141-155]().
- **Timeouts**: Supports an optional timeout up to 600 seconds [internal/agent/tools/download.go:110-118]().

Sources: [internal/agent/tools/download.go:53-106](), [internal/agent/tools/download.go:141-155]()

---

## Permission Gating

All network operations for the primary agent are gated by the `permission.Service`. Before any network request is dispatched, the tool must call `permissions.Request` [internal/agent/tools/fetch.go:80-94]().

**Permission Request Mapping**

| Tool | Action | Description in Request |
| :--- | :--- | :--- |
| `fetch` | `fetch` | `Fetch content from URL: <url>` [internal/agent/tools/fetch.go:87-89]() |
| `agentic_fetch` | `fetch` | `Fetch and analyze content from URL: <url>` or `Search the web...` [internal/agent/agentic_fetch_tool.go:76-81]() |
| `download` | `download` | `Download file from URL: <url> to <path>` [internal/agent/tools/download.go:96-98]() |

Sources: [internal/agent/tools/fetch.go:80-94](), [internal/agent/agentic_fetch_tool.go:75-94](), [internal/agent/tools/download.go:90-100]()

---

## Error Handling and Validation

- **URL Validation**: Tools verify that the URL starts with `http://` or `https://` [internal/agent/tools/fetch.go:71-73](), [internal/agent/tools/download.go:77-79]().
- **UTF-8 Safety**: `fetch` validates that the retrieved content is valid UTF-8 [internal/agent/tools/fetch.go:141-144]().
- **Session Context**: Tools retrieve the `sessionID` via `GetSessionFromContext(ctx)` [internal/agent/tools/fetch.go:75-78](), [internal/agent/agentic_fetch_tool.go:34-37]().

Sources: [internal/agent/tools/fetch.go:71-78](), [internal/agent/agentic_fetch_tool.go:34-37](), [internal/agent/tools/download.go:77-79]()

---

## Key Code Entities

| Entity | File Path | Role |
| :--- | :--- | :--- |
| `FetchToolName` | [internal/agent/tools/fetch.go:21-21]() | Constant for the `fetch` tool's name. |
| `MaxFetchSize` | [internal/agent/tools/fetch.go:22-22]() | Maximum size (100KB) for fetched content. |
| `extractTextFromHTML` | [internal/agent/tools/fetch.go:196-206]() | Extracts plain text from HTML using `goquery`. |
| `convertHTMLToMarkdown` | [internal/agent/tools/fetch.go:208-217]() | Converts HTML to Markdown using `html-to-markdown`. |
| `NewWebSearchTool` | [internal/agent/tools/web_search.go:23-62]() (implied) | Constructor for the `web_search` tool. |
| `NewWebFetchTool` | [internal/agent/tools/web_fetch.go:25-80]() (implied) | Constructor for the `web_fetch` tool. |
| `DownloadToolName` | [internal/agent/tools/download.go:33-33]() | Constant for the `download` tool's name. |
| `SourcegraphToolName` | [internal/agent/tools/sourcegraph.go:30-30]() | Constant for the `sourcegraph` tool's name. |
| `agenticFetchTool` | [internal/agent/agentic_fetch_tool.go:53-69]() | Method on coordinator that implements the research sub-agent tool. |
| `searchDuckDuckGo` | [internal/agent/tools/search.go:70-113]() | Low-level DuckDuckGo Lite scraper. |
| `errSearchRateLimited` | [internal/agent/tools/search.go:51-54]() | Error returned when DDG triggers a bot check. |

Sources: [internal/agent/tools/fetch.go](), [internal/agent/agentic_fetch_tool.go](), [internal/agent/tools/web_search.go](), [internal/agent/tools/web_fetch.go](), [internal/agent/tools/download.go](), [internal/agent/tools/sourcegraph.go](), [internal/agent/tools/search.go]()

---

# Page: Agent Tool

# Agent Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/agent_background.go](internal/agent/agent_background.go)
- [internal/agent/agent_background_test.go](internal/agent/agent_background_test.go)
- [internal/agent/agent_dispatch.go](internal/agent/agent_dispatch.go)
- [internal/agent/agent_dispatch_model.go](internal/agent/agent_dispatch_model.go)
- [internal/agent/agent_dispatch_model_test.go](internal/agent/agent_dispatch_model_test.go)
- [internal/agent/agent_dispatch_status.go](internal/agent/agent_dispatch_status.go)
- [internal/agent/agent_dispatch_test.go](internal/agent/agent_dispatch_test.go)
- [internal/agent/agent_tool.go](internal/agent/agent_tool.go)
- [internal/agent/agentic_fetch_tool.go](internal/agent/agentic_fetch_tool.go)
- [internal/agent/coordinator_test.go](internal/agent/coordinator_test.go)
- [internal/agent/host_context.go](internal/agent/host_context.go)
- [internal/agent/host_context_test.go](internal/agent/host_context_test.go)
- [internal/agent/shared_models.go](internal/agent/shared_models.go)
- [internal/agent/shared_models_test.go](internal/agent/shared_models_test.go)
- [internal/agent/templates/agent_dispatch_tool.md](internal/agent/templates/agent_dispatch_tool.md)
- [internal/agent/templates/agent_send_tool.md](internal/agent/templates/agent_send_tool.md)
- [internal/backend/agent.go](internal/backend/agent.go)
- [internal/backend/agent_runcomplete_test.go](internal/backend/agent_runcomplete_test.go)
- [internal/backend/agent_test.go](internal/backend/agent_test.go)
- [internal/backend/channels_test.go](internal/backend/channels_test.go)
- [internal/config/usable_models_test.go](internal/config/usable_models_test.go)
- [internal/server/agent_cancel_test.go](internal/server/agent_cancel_test.go)
- [internal/server/e2e_agent_test.go](internal/server/e2e_agent_test.go)
- [internal/server/e2e_test.go](internal/server/e2e_test.go)
- [internal/server/endpoints.go](internal/server/endpoints.go)
- [internal/server/sessions_isbusy_test.go](internal/server/sessions_isbusy_test.go)

</details>



The Agent Tool (`agent`) [internal/agent/agent_tool.go:26](), the Agentic Fetch Tool (`agentic_fetch`) [internal/agent/agentic_fetch_tool.go:67](), and the detached dispatch tools (`agent_dispatch`, `agent_send`, `agent_stop`, `agent_status`) [internal/agent/agent_dispatch.go:33-35](), [internal/agent/agent_dispatch_status.go:22]() are capabilities that allow a primary AI agent to delegate complex tasks, background sub-agents, or web research to isolated child sessions. These mechanisms are defined across `internal/agent/agent_tool.go`, `internal/agent/agentic_fetch_tool.go`, `internal/agent/agent_background.go`, and `internal/agent/agent_dispatch.go`.

Sources: [internal/agent/agent_tool.go:1-168](), [internal/agent/agentic_fetch_tool.go:1-202](), [internal/agent/agent_background.go:1-134](), [internal/agent/agent_dispatch.go:1-101]()

---

## Overview

Crush implements a hierarchical sub-agent execution architecture:
1. **Agent Tool (`agent`)**: Spawns a synchronous or auto-backgrounding task sub-agent using `config.AgentTask` to perform specific code inspection or editing tasks [internal/agent/agent_tool.go:23-41](), [internal/agent/agent_background.go:55-113]().
2. **Agentic Fetch Tool (`agentic_fetch`)**: Spawns a specialized sub-agent equipped with web search, fetch, glob, grep, sourcegraph, and view tools to answer research queries [internal/agent/agentic_fetch_tool.go:66-174]().
3. **Detached Dispatch (`agent_dispatch`)**: Allows explicit long-running background tasks with custom model overrides, interactive follow-ups via `agent_send`, status tracking via `agent_status`, and explicit termination via `agent_stop` [internal/agent/agent_dispatch.go:33-101](), [internal/agent/templates/agent_dispatch_tool.md:1-15]().

Sources: [internal/agent/agent_tool.go:23-41](), [internal/agent/agentic_fetch_tool.go:66-174](), [internal/agent/agent_dispatch.go:33-101]()

---

## Architecture and Data Flow

When a sub-agent tool is invoked, the Natural Language Space (the LLM tool call request) translates into Code Entity Space operations via `coordinator.agentTool` [internal/agent/agent_tool.go:129]() or `coordinator.agenticFetchTool` [internal/agent/agentic_fetch_tool.go:53](), routing through `coordinator.runSubAgentMaybeBackground` [internal/agent/agent_ background.go:55]().

### Diagram: Sub-Agent Spawning and Background Handoff

```mermaid
sequenceDiagram
    participant LLM as "fantasy.Agent"
    participant AT as "coordinator.agentTool"
    participant MB as "coordinator.runSubAgentMaybeBackground"
    participant DA as "dispatchedAgent"
    participant SA as "SessionAgent (Child)"

    LLM->>AT: "Invoke agent(prompt, access)"
    AT->>MB: "runSubAgentMaybeBackground(ctx, toolName, access, params)"
    MB->>DA: "newDispatchedAgent(label, access, childSessionID, parentID, agent)"
    MB->>DA: "runInline(gen)"
    alt Completes within 60s
        MB-->>AT: "fantasy.ToolResponse (Inline Result)"
    else Exceeds subAgentBackgroundAfter (60s)
        MB->>DA: "detach(gen)"
        MB-->>AT: "backgroundNotice(label, access, prompt, after)"
    end
    DA->>SA: "Run(ctx, SessionAgentCall)"
    SA-->>DA: "SubAgentReport (Delivered Later)"
```

Sources: [internal/agent/agent_tool.go:129-167](), [internal/agent/agent_background.go:55-134]()

---

## Implementation Details

### The Agent Tool (`agent`)
The `agent` tool delegates localized sub-tasks using the `config.AgentTask` configuration [internal/agent/agent_tool.go:36]().
* **Read-Only vs. Write Access**: Sub-agents can be run as `read` (inspecting/running without editing) or `write` (with code modification tools cloned from `config.AgentCoder`) [internal/agent/agent_tool.go:21-41](). Plan-mode parent agents force sub-agents to remain read-only [internal/agent/agent_tool.go:55-57]().
* **Execution**: It retrieves session and message identifiers from the context (`tools.GetSessionFromContext` and `tools.GetMessageFromContext`) and dispatches via `c.runSubAgentMaybeBackground` [internal/agent/agent_tool.go:148-165]().

### The Agentic Fetch Tool (`agentic_fetch`)
Designed for deep web research and multi-step fetching:
* **Modes**: Supports explicit URL fetching (converting HTML to Markdown via `tools.FetchURLAndConvert`) or autonomous web searching via `web_search` and `web_fetch` [internal/agent/agentic_fetch_tool.go:77-81](), [internal/agent/agentic_fetch_tool.go:112-138]().
* **Large Content Handling**: If content exceeds `tools.LargeContentThreshold`, it is written to a temporary directory file so the sub-agent can inspect it using `view` and `grep` [internal/agent/agentic_fetch_tool.go:117-135]().
* **Model Selection**: Executes on the lightweight model tier (`c.smallOnlyModels().Small`) [internal/agent/agentic_fetch_tool.go:150]().
* **Hook Bypassing**: Inner sub-agent tool calls execute without triggering hook interception multiple times [internal/agent/agentic_fetch_tool.go:173-176]().

Sources: [internal/agent/agent_tool.go:21-167](), [internal/agent/agentic_fetch_tool.go:53-190]()

---

## Background Sub-Agent Dispatch and Timeouts

Sub-agent tool calls that run interactively monitor an auto-background threshold (`subAgentBackgroundAfter = 60 * time.Second`) [internal/agent/agent_background.go:17]().

```mermaid
graph TD
    SR["coordinator.runSubAgentMaybeBackground"] --> IT{"Interactive Session?"}
    IT -- "No (Headless)" --> RU["coordinator.runSubAgent"]
    IT -- "Yes" --> DA["dispatchedAgent Registration"]
    DA --> TIMER["time.NewTimer(60s)"]
    TIMER --> FIN{"Finished within 60s?"}
    FIN -- "Yes" --> RES["Return Inline ToolResponse"]
    FIN -- "No (Timer Fires)" --> DET["entry.detach(gen)"]
    DET --> NOT["Return backgroundNotice() with AgentBackgroundMetadata"]
```

* **Auto-Backgrounding**: If a task takes longer than 60 seconds, the tool call returns a background notice immediately, converting the synchronous call into an asynchronous background agent trackable via `agent_status`, `agent_send`, and `agent_stop` [internal/agent/agent_background.go:94-113](), [internal/agent/agent_background.go:117-134]().
* **Metadata Attachment**: Results include `AgentBackgroundMetadata` containing the generated sub-agent label, access mode, and task prompt [internal/agent/agent_background.go:125-134]().

Sources: [internal/agent/agent_background.go:17-134]()

---

## Session and Message Relationship

Sub-agents execute within separate child sessions to isolate context windows from the parent session.

### Diagram: Child Session Entity Relationship

```mermaid
graph TD
    subgraph "Parent Session Scope"
        PS["session.Session (Parent)"]
        AM["message.Message (Assistant)"]
        TC["fantasy.ToolCall"]
    end

    subgraph "Child Session Scope"
        CS["session.Session (Child Session ID)"]
        CP["Prompt / Task Context"]
        CR["fantasy.AgentResult"]
    end

    PS --> AM
    AM --> TC
    TC -- "coordinator.runSubAgent" --> CS
    CP --> CS
    CS --> CR
    CR -- "SubAgentReport / Result" --> TC
```

| Entity / Function | Code Reference | Description |
| :--- | :--- | :--- |
| **Deterministic Child ID** | `CreateAgentToolSessionID` [internal/agent/agent_background.go:66]() | Derived from the parent message ID and tool call ID for idempotency across restarts. |
| **Dispatch Record History** | `dispatchHistory` [internal/agent/agent_dispatch_status.go:85]() | Replays parent transcripts to track active labels, open runs, and sub-agent state rehydration. |
| **Cost Propagation** | `runSubAgent` [internal/agent/coordinator_test.go:29]() | Aggregates child session cost metrics into the parent session upon completion. |

Sources: [internal/agent/agent_background.go:55-72](), [internal/agent/agent_dispatch_status.go:85-194]()

---

## UI Representation and Chat Surfacing

The user interface surfaces sub-agent activities through nested item containers in the chat transcript.

* **`AgentToolMessageItem` / `AgenticFetchToolMessageItem`**: Represent sub-agent tool invocations in the TUI [internal/ui/chat/agent.go:18-35]().
* **Tree Rendering**: Utilizes `tree.Root` and nested tool renderers to display child tool executions (such as inner `web_search` or `view` calls) hierarchically beneath the parent agent call [internal/ui/chat/agent.go:134-186]().
* **Animation & Caching**: Advanced animation ticks and cache invalidation functions (`Bump()`) ensure progress indicators update concurrently across parent and child tool wrappers [internal/ui/chat/agent.go:62-132]().

Sources: [internal/ui/chat/agent.go:18-206]()

---

## Comparison with Standard Network Tools

| Tool | UI Implementation | Behavior | Use Case |
| :--- | :--- | :--- | :--- |
| `fetch` | `FetchToolMessageItem` [internal/ui/chat/agent.go:207]() | Single HTTP GET with optional HTML-to-markdown conversion. | Quick, single-page retrieval. |
| `download` | `DownloadToolMessageItem` [internal/ui/chat/agent.go:208]() | Direct file stream download from URL to local storage. | Saving remote files locally. |
| `agentic_fetch` | `AgenticFetchToolMessageItem` [internal/ui/chat/agent.go:209]() | Spawns a child `SessionAgent` with search, fetch, and grep tools. | Multi-step web research and deep synthesis. |

Sources: [internal/ui/chat/agent.go:207-209](), [internal/agent/agentic_fetch_tool.go:53-190]()

---

# Page: Task Management Tool

# Task Management Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/.env.sample](internal/agent/.env.sample)
- [internal/agent/agent_test.go](internal/agent/agent_test.go)
- [internal/agent/common_test.go](internal/agent/common_test.go)
- [internal/agent/tools/lsp_call_hierarchy.go](internal/agent/tools/lsp_call_hierarchy.go)
- [internal/agent/tools/lsp_call_hierarchy.md](internal/agent/tools/lsp_call_hierarchy.md)
- [internal/agent/tools/lsp_definition.md](internal/agent/tools/lsp_definition.md)
- [internal/agent/tools/lsp_rename.md](internal/agent/tools/lsp_rename.md)
- [internal/agent/tools/lsp_replace_symbol.go](internal/agent/tools/lsp_replace_symbol.go)
- [internal/agent/tools/lsp_replace_symbol.md](internal/agent/tools/lsp_replace_symbol.md)
- [internal/agent/tools/lsp_symbols.md](internal/agent/tools/lsp_symbols.md)
- [internal/agent/tools/todos.go](internal/agent/tools/todos.go)
- [internal/agent/tools/todos_test.go](internal/agent/tools/todos_test.go)
- [internal/message/content_test.go](internal/message/content_test.go)
- [internal/ui/model/layout_test.go](internal/ui/model/layout_test.go)
- [internal/ui/model/pills.go](internal/ui/model/pills.go)
- [internal/ui/model/pills_queue_test.go](internal/ui/model/pills_queue_test.go)

</details>



The Task Management Tool provides a structured mechanism for the AI agent to track its objectives, progress, and pending operations within a session. It bridges high-level natural language goals with the discrete tool executions required to achieve them using the `todos` tool and the TUI "Pills" component.

## Overview

The system consists of a backend tracking mechanism within the session state and a front-end "Pills" UI component [internal/ui/model/pills.go:25-31](). The agent uses the `todos` tool defined in `internal/agent/tools/todos.go` to manage a list of `TodoItem` values, which are persisted via the session service and rendered in the TUI to give users real-time visibility into the agent's plan [internal/agent/tools/todos.go:17-34]().

### Data Flow: Natural Language to Task Tracking

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserPrompt["User: 'Refactor the login logic'"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Agent["internal/agent/agent_tool.go"]
        TodoTool["internal/agent/tools/todos.go: NewTodosTool"]
        Session["internal/session/session.go: Todo"]
        PillsUI["internal/ui/model/pills.go: todoPill"]
    end

    UserPrompt --> Agent
    Agent -->|"calls_tool"| TodoTool
    TodoTool -->|"saves_to"| Session
    Session -->|"renders_in"| PillsUI
```

Sources: [internal/agent/tools/todos.go:36-135](), [internal/ui/model/pills.go:66-107]()

## Task Data Structures and Parameters

Tasks are represented via `TodosParams` and `TodoItem` structs passed to the tool, and persisted as `session.Todo` entities within a session state [internal/agent/tools/todos.go:17-25]().

### Tool Parameters and Metadata

| Struct / Field | Type | Description |
| :--- | :--- | :--- |
| `TodosParams.Todos` | `[]TodoItem` | The updated list of tasks submitted by the model [internal/agent/tools/todos.go:17-19]() |
| `TodoItem.Content` | `string` | What needs to be done in imperative form [internal/agent/tools/todos.go:21-22]() |
| `TodoItem.Status` | `string` | Task status: `pending`, `in_progress`, or `completed` [internal/agent/tools/todos.go:23-23]() |
| `TodoItem.ActiveForm` | `string` | Present continuous form for UI spinners (e.g., "Running tests") [internal/agent/tools/todos.go:24-24]() |
| `TodosResponseMetadata.IsNew` | `bool` | Flag indicating if this is the first todo list initialization [internal/agent/tools/todos.go:27-28]() |
| `TodosResponseMetadata.JustCompleted` | `[]string` | Tasks that transitioned to completed during this invocation [internal/agent/tools/todos.go:30-30]() |
| `TodosResponseMetadata.JustStarted` | `string` | The active form of the task that just started execution [internal/agent/tools/todos.go:31-31]() |

Sources: [internal/agent/tools/todos.go:17-34]()

### Status Transitions and Validation

The agent manages status transitions by invoking the `todos` tool [internal/agent/tools/todos.go:40-133](). Each item status is validated against three permitted states: `pending`, `in_progress`, and `completed` [internal/agent/tools/todos.go:58-62](). 

If the model provides an invalid status (such as `"in-progress"` with a hyphen), `NewTodosTool` returns a text error response rather than a hard Go error [internal/agent/tools/todos_test.go:95-121](). This design allows the AI model to observe the error message in the feedback loop and self-correct its tool call arguments [internal/agent/tools/todos_test.go:95-121]().

Sources: [internal/agent/tools/todos.go:57-63](), [internal/agent/tools/todos_test.go:95-121]()

## TUI Implementation: The Pills Component

The "Pills" component (`internal/ui/model/pills.go`) renders active tasks and prompt queue states compactly at the bottom of the chat view, with options to expand into a full list [internal/ui/model/pills.go:66-112]().

### Component Architecture

```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
        Render["internal/ui/model/pills.go: UI.View()"]
        TodoPill["internal/ui/model/pills.go: todoPill()"]
        TodoList["internal/ui/model/pills.go: todoList()"]
        QueuePill["internal/ui/model/pills.go: queuePill()"]
        QueueList["internal/ui/model/pills.go: queueList()"]
        Toggle["internal/ui/model/pills.go: togglePillsExpanded()"]
        AutoExpand["internal/ui/model/pills.go: autoExpandPillsIfReasonable()"]
    end

    Render --> TodoPill
    Render --> QueuePill
    Toggle -->|"expands_or_collapses"| TodoList
    AutoExpand -->|"conditional_expansion"| Toggle
    TodoList --> FormatList["internal/ui/chat/todos.go: FormatTodosList()"]
```

Sources: [internal/ui/model/pills.go:51-112](), [internal/ui/model/pills.go:151-212]()

### Key Functions and Methods
- `todoPill`: Renders the summary pill showing completed-to-total ratio (e.g., `2/5`) and the current task name, truncated to `maxTaskDisplayLength` (40 characters) if necessary [internal/ui/model/pills.go:66-107]().
- `queuePill`: Renders queued prompt counts with a gradient triangle indicator using `styles.ForegroundGrad` [internal/ui/model/pills.go:51-63]().
- `togglePillsExpanded`: Toggles the expansion state of the pills panel and resets the focused section [internal/ui/model/pills.go:186-212]().
- `autoExpandPillsIfReasonable`: Automatically expands the panel if terminal height is at least `pillsHeightReasonableTerminalHeight` (40 lines) and incomplete todos or queued items are present [internal/ui/model/pills.go:145-183]().
- `switchPillSection`: Switches focus between todo and queue sections within the expanded panel [internal/ui/model/pills.go:215-221]().

Sources: [internal/ui/model/pills.go:16-112](), [internal/ui/model/pills.go:145-221]()

---

# Page: Question Tool

# Question Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/tools/question.go](internal/agent/tools/question.go)
- [internal/agent/tools/question.md](internal/agent/tools/question.md)
- [internal/agent/tools/question_test.go](internal/agent/tools/question_test.go)
- [internal/question/question.go](internal/question/question.go)
- [internal/ui/chat/question.go](internal/ui/chat/question.go)
- [internal/ui/chat/question_test.go](internal/ui/chat/question_test.go)
- [internal/ui/dialog/inline_editor.go](internal/ui/dialog/inline_editor.go)
- [internal/ui/dialog/question_bar_wrap_test.go](internal/ui/dialog/question_bar_wrap_test.go)
- [internal/ui/dialog/question_choice_base.go](internal/ui/dialog/question_choice_base.go)
- [internal/ui/dialog/question_choice_base_test.go](internal/ui/dialog/question_choice_base_test.go)
- [internal/ui/dialog/question_confirm.go](internal/ui/dialog/question_confirm.go)
- [internal/ui/dialog/question_editor.go](internal/ui/dialog/question_editor.go)
- [internal/ui/dialog/question_form.go](internal/ui/dialog/question_form.go)
- [internal/ui/dialog/question_freetext.go](internal/ui/dialog/question_freetext.go)
- [internal/ui/dialog/question_multi.go](internal/ui/dialog/question_multi.go)
- [internal/ui/dialog/question_single.go](internal/ui/dialog/question_single.go)
- [internal/ui/dialog/question_yesno.go](internal/ui/dialog/question_yesno.go)

</details>



The Question Tool enables the agent to interactively request information, clarification, or confirmation from the user through the terminal user interface (TUI). Unlike standard tool calls that return immediate file system or process execution data, the Question Tool blocks agent execution, publishes a structured request over an internal pub/sub service, and waits until the user completes the TUI dialog form.

Sources: [internal/agent/tools/question.go:1-12](), [internal/question/question.go:1-8]()

## Data Models and Types

The tool relies on a structured request-response model shared between the `question` package and the agent tools package.

### Question Parameters and Requests
*   **`tools.QuestionParams`**: Defines the parameters passed by the LLM when invoking `tools.QuestionToolName` (`"question"`). It holds a slice of `tools.QuestionItem` entries, a `ConfirmTitle`, and a `ConfirmDescription` [internal/agent/tools/question.go:20-25](). It implements a custom `UnmarshalJSON` method to handle LLMs that double-serialize the `questions` array as a JSON string [internal/agent/tools/question.go:29-55]().
*   **`question.Request`**: The internal service envelope published to the UI broker [internal/question/question.go:65-72](). A single question renders directly within the editor area, while multi-question batches render as a tabbed `dialog.QuestionForm` equipped with a dynamic **Confirm** tab [internal/ui/dialog/question_form.go:32-44]().

### Question Types
The system supports four distinct interaction types defined in `question.Type` [internal/question/question.go:26-31]():
| Type | Description | Component Implementation |
| :--- | :--- | :--- |
| `yes_no` | Binary affirmation or rejection (Accept/Reject). | `dialog.YesNo` [internal/ui/dialog/question_yesno.go:20-37]() |
| `single_choice` | Select a single option from a list, featuring a built-in `"Something else?"` fill-in textarea. | `dialog.SingleChoice` [internal/ui/dialog/question_single.go:16-25]() |
| `multi_choice` | Select one or more options from a list, supporting multiple selections and custom text. | `dialog.MultiChoice` [internal/ui/dialog/question_multi.go:16-27]() |
| `free_text` | Open-ended narrative text input without predefined choices. | `dialog.FreeText` [internal/ui/dialog/question_freetext.go:20-34]() |

Sources: [internal/agent/tools/question.go:20-55](), [internal/question/question.go:26-72](), [internal/ui/dialog/question_form.go:32-44](), [internal/ui/dialog/question_yesno.go:20-37](), [internal/ui/dialog/question_single.go:16-25](), [internal/ui/dialog/question_multi.go:16-27](), [internal/ui/dialog/question_freetext.go:20-34]()

## System Architecture and Pub/Sub Service

The Question subsystem uses a pub/sub pattern mirroring the permission architecture (`internal/question`). The `question.Service` interface acts as the bridge connecting background agent goroutines to the Bubble Tea TUI [internal/question/question.go:1-8]().

### Service Interface and Pub/Sub Broker
The `question.Service` interface extends `pubsub.Subscriber[Request]` and provides methods for asking questions, answering, cancelling, and subscribing to resolution notifications [internal/question/question.go:175-192]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Agent Calls Question Tool"]
        B["UI Subscribes to Request Stream"]
        C["User Submits Answers"]
    end

    subgraph "CodeEntitySpace"
        A --> Tool["internal/agent/tools.NewQuestionTool"]
        Tool --> Svc["internal/question.Service.Ask"]
        Svc --> Broker["internal/pubsub.Broker[Request]"]
        Broker -.-> UI["internal/ui/dialog.NewQuestionForm"]
        UI --> B
        UI --> Submit["internal/question.Service.Answer"]
        Submit --> Svc
        Svc --> Tool
    end
```
*Figure 1: Natural language interaction mapped to code entities during a question lifecycle.*

Sources: [internal/question/question.go:1-8](), [internal/question/question.go:175-192](), [internal/agent/tools/question.go:83-137]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Prompt["User evaluates prompt batch"]
        Resolve["Answers returned to execution loop"]
    end

    subgraph "CodeEntitySpace"
        Req["internal/question.Request"] --> Broker["internal/pubsub.Broker[Request]"]
        Broker --> Sub["internal/pubsub.Subscriber[Request]"]
        Sub --> Form["internal/ui/dialog.QuestionForm"]
        Form --> Answers["[]internal/question.Answer"]
        Answers --> SvcAns["internal/question.questionService.Answer"]
        SvcAns --> Block["Blocked Ask() Goroutine"]
    end
```
*Figure 2: Data flow bridge for pub/sub request distribution and answer unblocking.*

Sources: [internal/question/question.go:65-72](), [internal/question/question.go:175-192](), [internal/ui/dialog/question_form.go:32-65]()

Sources: [internal/question/question.go:1-192](), [internal/agent/tools/question.go:83-137]()

## UI Implementation: QuestionForm

The `dialog.QuestionForm` struct implements `InlineEditor` and `CollapsibleInlineEditor` interfaces, replacing the chat input textarea when an agent question is active [internal/ui/dialog/question_form.go:32-67]().

### Tabbed Navigation and Confirmations
For multi-question batches, the form manages a collection of `questionResponder` elements alongside a `dialog.ConfirmComponent` [internal/ui/dialog/question_form.go:32-44]().
*   **Tab Switching**: Users switch tabs using `[` and `]` or `Ctrl+Left/Right` bindings [internal/ui/dialog/question_form.go:133-140]().
*   **State Preservation**: Responses are dynamically gathered via `Response()` when switching away from a tab, avoiding data loss [internal/ui/dialog/question_form.go:99](), [internal/ui/dialog/question_single.go:106-108]().
*   **Confirmation Tab**: The `dialog.ConfirmComponent` aggregates answers into summary bullets and requires confirmation before final submission [internal/ui/dialog/question_confirm.go:18-51]().

### Component Hierarchy

```mermaid
classDiagram
    class InlineEditor {
        <<interface>>
        HandleKey()
        Draw()
    }
    class questionResponder {
        <<interface>>
        Response()
        SetHover()
        HandleMouseClick()
    }
    class questionEditor {
        fillIn: textarea.Model
        noteEditor: textarea.Model
        notes: map[string]string
    }
    class choiceList {
        cursorIdx: int
        scrollOffset: int
    }
    class QuestionForm {
        questions: []questionResponder
        confirmComp: ConfirmComponent
        activeIdx: int
        HandleKey()
    }

    InlineEditor <|-- QuestionForm
    questionResponder <|-- YesNo
    questionResponder <|-- SingleChoice
    questionResponder <|-- MultiChoice
    questionResponder <|-- FreeText
    questionResponder <|-- ConfirmComponent
    
    questionEditor <|-- choiceList
    questionEditor <|-- YesNo
    choiceList <|-- SingleChoice
    choiceList <|-- MultiChoice
    
    QuestionForm o-- questionResponder
```
*Figure 3: Component hierarchy for QuestionForm and its responder implementations.*

Sources: [internal/ui/dialog/question_form.go:21-65](), [internal/ui/dialog/question_editor.go:42-53](), [internal/ui/dialog/question_choice_base.go:40-64](), [internal/ui/dialog/question_yesno.go:20-37](), [internal/ui/dialog/question_single.go:19-25](), [internal/ui/dialog/question_multi.go:19-27](), [internal/ui/dialog/question_freetext.go:20-34](), [internal/ui/dialog/question_confirm.go:18-51]()

## Execution and Answer Return Path

1.  **Agent Invocation**: The agent executes the tool via `tools.NewQuestionTool`, passing validated `tools.QuestionParams` [internal/agent/tools/question.go:83-87]().
2.  **Service Publishing**: `question.Service.Ask` builds a `question.Request`, publishes it across the pub/sub broker, and blocks on its completion channel [internal/question/question.go:182-184]().
3.  **UI Rendering**: The TUI layer receives the event, constructs a `dialog.QuestionForm` using `dialog.NewQuestionForm`, and focuses the active tab [internal/ui/dialog/question_form.go:69-159]().
4.  **Collection**: The user interacts with the form using keyboard navigation or mouse clicks [internal/ui/dialog/question_form.go:203-227](), [internal/ui/dialog/question_single.go:164-196]().
5.  **Answer Routing**: Upon user confirmation, the UI invokes `question.Service.Answer`, delivering the `[]question.Answer` payload back to the waiting `Ask` call [internal/question/question.go:186-187](), [internal/ui/dialog/question_form.go:57]().
6.  **Tool Response Formatting**: `formatAnswers` translates the structured answers into a string response for the LLM execution loop [internal/agent/tools/question.go:148-161]().

Sources: [internal/agent/tools/question.go:83-161](), [internal/question/question.go:182-187](), [internal/ui/dialog/question_form.go:57-159]()

## Validation and Hard Limits

To keep payloads within model context windows and guarantee reliable UI rendering, `question.Request` and `question.Question` enforce strict validation rules [internal/question/question.go:76-140]():
*   **Max Questions**: Maximum of 5 questions per batch [internal/question/question.go:164]().
*   **Max Choices**: Maximum of 5 choices per choice question (at least 2 required for single/multi choice) [internal/question/question.go:111](), [internal/question/question.go:163]().
*   **Length Restrictions**:
    *   Question text: Maximum 240 characters [internal/question/question.go:159]().
    *   Description: Maximum 600 characters [internal/question/question.go:160]().
    *   Choice labels and descriptions: Maximum 200 characters each [internal/question/question.go:161-162]().

Sources: [internal/question/question.go:76-140](), [internal/question/question.go:158-165]()

---

# Page: Diagnostic Tools

# Diagnostic Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/tools/crush_info.go](internal/agent/tools/crush_info.go)
- [internal/agent/tools/crush_info.md](internal/agent/tools/crush_info.md)
- [internal/agent/tools/crush_info_test.go](internal/agent/tools/crush_info_test.go)
- [internal/agent/tools/crush_logs_test.go](internal/agent/tools/crush_logs_test.go)
- [internal/cmd/logs.go](internal/cmd/logs.go)
- [internal/skills/diagnostics_test.go](internal/skills/diagnostics_test.go)
- [internal/skills/embed.go](internal/skills/embed.go)
- [internal/skills/skills.go](internal/skills/skills.go)
- [internal/skills/skills_test.go](internal/skills/skills_test.go)
- [internal/skills/tracker.go](internal/skills/tracker.go)
- [internal/skills/tracker_test.go](internal/skills/tracker_test.go)

</details>



Diagnostic tools provide the agent with self-introspection capabilities, allowing it to query its own configuration, runtime status, and execution logs. These tools are essential for the agent to troubleshoot environment issues, verify connectivity to external services (`lsp.Manager`, `mcp`), and understand its current permission boundaries and active skills `[internal/agent/tools/crush_info.md:1-9]()`.

## crush_info

The `crush_info` tool reports the comprehensive runtime state of the application. It aggregates data from `config.ConfigStore`, service managers, and skill trackers to provide a snapshot of the agent's environment `[internal/agent/tools/crush_info.go:25-40]()`.

### Implementation Details
The tool is defined via `NewCrushInfoTool` in `[internal/agent/tools/crush_info.go:26-40]()` and implemented via the `buildCrushInfo` function in `[internal/agent/tools/crush_info.go:42-59]()`. It requires access to `config.ConfigStore`, `lsp.Manager`, and skill-related components `[internal/agent/tools/crush_info.go:26-32]()`.

The output is organized into several sections:
*   **`[config_files]`**: Lists all loaded configuration file paths via `cfg.LoadedPaths()` `[internal/agent/tools/crush_info.go:61-68]`.
*   **`[config]`**: Reports the "staleness" or "dirty" state of the configuration using `cfg.ConfigStaleness()`, indicating if files have changed on disk since loading `[internal/agent/tools/crush_info.go:70-98]`.
*   **`[model]` & `[providers]`**: Displays currently active large/small models and which AI providers are enabled, including model counts per provider `[internal/agent/tools/crush_info.go:100-138]`.
*   **`[lsp]` & `[mcp]`**: Reports the status of Language Server Protocol and Model Context Protocol clients, including connection states, tool counts, and supported file types `[internal/agent/tools/crush_info.go:140-254]()`.
*   **`[skills]`**: Lists available skills and tracks which ones have been loaded during the current session using `skills.Tracker` `[internal/agent/tools/crush_info.go:51]()`.
*   **`[permissions]`**: Shows the current permission mode (e.g., `mode = yolo` if `SkipPermissionRequests` is true) and explicitly allowed tools `[internal/agent/tools/crush_info_test.go:154-193]()`.
*   **`[hooks]`**: Reports configured hook events and whether the hook runner is active `[internal/agent/tools/crush_info.go:52]()`.

### Skill Tracking
The `skills.Tracker` monitors which `SKILL.md` files the agent has accessed `[internal/skills/tracker.go:8-19]()`. This helps diagnose whether the agent is correctly utilizing project-specific instructions. The tracker is name-based and ensures that only active (non-overridden) skills are marked as loaded `[internal/skills/tracker.go:36-46]()`.

### LSP/MCP State Mapping
The tool maps internal state enums to human-readable strings for the agent:
*   **LSP States**: `ready`, `starting`, `error`, `not_started` `[internal/agent/tools/crush_info.go:140-209]()`.
*   **MCP States**: `connected`, `error`, `starting` derived from `mcp.State` `[internal/agent/tools/crush_info.go:211-254]()`.

Sources: `[internal/agent/tools/crush_info.go:17-59]`, `[internal/agent/tools/crush_info_test.go:20-194]`, `[internal/skills/tracker.go:8-46]`, `[internal/agent/tools/crush_info.md:1-19]()`

## crush_logs

The `crush_logs` tool allows the agent to read its own execution logs to debug errors or unexpected behavior. This is separate from the `crush logs` CLI command, though they share underlying concepts for processing `crush.log` `[internal/cmd/logs.go:23-71]()`.

### CLI vs Tool Implementation
*   **CLI Command**: The `crush logs` command `[internal/cmd/logs.go:23-71]()` supports following logs in real-time using `tail.TailFile` `[internal/cmd/logs.go:78-131]()`.
*   **Agent Tool**: The `crush_logs` tool provides a point-in-time snapshot of recent logs to the LLM.

### Sensitive Data Redaction
To prevent leaking credentials into the LLM context, the logging and log-reading tooling supports scanning fields for sensitive keys (e.g., `authorization`, `api_key`, `token`, `password`, `secret`) and redacting their values `[internal/agent/tools/crush_logs_test.go:228-229]()`.

### Log Processing Flow
1.  **Read**: The tool reads the JSON-formatted log file from the path provided at initialization, typically located in `logs/crush.log` within the data directory `[internal/cmd/logs.go:58-59]()`.
2.  **Filter**: It retrieves the last $N$ lines (default 50, max capped) `[internal/agent/tools/crush_logs_test.go:86-122]()`.
3.  **Parse**: Each line is parsed as JSON `[internal/cmd/logs.go:168-171]()`.
4.  **Format**: The log entry is flattened into a single string line: `TIMESTAMP LEVEL SOURCE:LINE MESSAGE fields...` `[internal/cmd/logs.go:181-216]()`.

Sources: `[internal/cmd/logs.go:23-216]`, `[internal/agent/tools/crush_logs_test.go:1-229]()`

## Data Flow: Introspection and Entity Mapping

The following diagrams illustrate how introspection tools bridge the natural language space of the agent with internal code entities by querying configuration stores, LSP managers, MCP client states, and skill trackers.

Title: "Introspection Aggregation Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SessionAgentPrompt"] --> B["NewCrushInfoTool"]
    end

    subgraph "CodeEntitySpace"
        B --> C["config.ConfigStore"]
        B --> D["lsp.Manager"]
        B --> E["mcp.ClientInfo"]
        B --> F["skills.Tracker"]
        C --> G["ConfigStaleness()"]
        D --> H["Clients()"]
        E --> I["GetStates()"]
        F --> J["LoadedNames()"]
    end

    B --> K["buildCrushInfo()"]
    K --> L["FormattedTextResponse"]
```
Sources: `[internal/agent/tools/crush_info.go:26-58]`, `[internal/agent/tools/crush_info_test.go:20-46]()`

Title: "Skill Processing and Discovery Pipeline"
```mermaid
graph LR
    subgraph "StorageSpace"
        A["BuiltinFS"] --> C["DiscoverBuiltin()"]
        B["LocalFilesystem"] --> D["fastwalk"]
    end

    subgraph "CodeEntitySpace"
        C --> E["ParseContent()"]
        D --> E
        E --> F["Validate()"]
        F --> G["Tracker"]
        G --> H["MarkLoaded()"]
    end
```
Sources: `[internal/skills/tracker_test.go:9-32]`, `[internal/agent/tools/crush_info.go:42-59]`, `[internal/skills/skills.go:117-146]()`

## Summary Table of Diagnostic Tools

| Tool | Purpose | Key Code Entities | Redaction |
| :--- | :--- | :--- | :--- |
| `crush_info` | Environment Snapshot | `config.ConfigStore`, `lsp.Manager`, `mcp.ClientInfo`, `skills.Tracker` `[internal/agent/tools/crush_info.go:27-31]()` | No (Structural info only) |
| `crush_logs` | Error Debugging | `slog` JSON logs, `tail.TailFile`, `json.Unmarshal` `[internal/cmd/logs.go:17-19]()` | Yes (Keys like `api_key`, `secret`) `[internal/agent/tools/crush_logs_test.go:228-229]()` |

Sources: `[internal/agent/tools/crush_info.go:17-40]`, `[internal/agent/tools/crush_logs_test.go:51-56]`, `[internal/cmd/logs.go:167-216]()`

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/agenttest/coordinator.go](internal/agent/agenttest/coordinator.go)
- [internal/agent/hooked_tool.go](internal/agent/hooked_tool.go)
- [internal/agent/hooked_tool_test.go](internal/agent/hooked_tool_test.go)
- [internal/agent/hooks_test.go](internal/agent/hooks_test.go)
- [internal/agent/turn_hooks.go](internal/agent/turn_hooks.go)
- [internal/app/hooks.go](internal/app/hooks.go)
- [internal/app/hooks_test.go](internal/app/hooks_test.go)
- [internal/config/hooks.go](internal/config/hooks.go)
- [internal/config/hooks_test.go](internal/config/hooks_test.go)
- [internal/config/reload_hooks_test.go](internal/config/reload_hooks_test.go)
- [internal/config/resolve.go](internal/config/resolve.go)
- [internal/config/resolve_test.go](internal/config/resolve_test.go)
- [internal/env/env.go](internal/env/env.go)
- [internal/env/env_test.go](internal/env/env_test.go)
- [internal/hooks/config.go](internal/hooks/config.go)
- [internal/hooks/events.go](internal/hooks/events.go)
- [internal/hooks/hooks.go](internal/hooks/hooks.go)
- [internal/hooks/hooks_test.go](internal/hooks/hooks_test.go)
- [internal/hooks/input.go](internal/hooks/input.go)
- [internal/hooks/runner.go](internal/hooks/runner.go)
- [internal/shell/comparison_test.go](internal/shell/comparison_test.go)
- [internal/shell/doc.go](internal/shell/doc.go)

</details>



This section collects topics that extend beyond typical day-to-day usage of Crush. These are important for power users, contributors, and developers integrating Crush into complex workflows.

For detailed coverage of specific advanced subsystems, see the child pages linked below.

## Variable Resolution

Crush supports dynamic configuration values through a variable resolution system. The `VariableResolver` interface [internal/config/resolve.go:16-18]() and its primary implementation `shellVariableResolver` [internal/config/resolve.go:52-55]() resolve environment variables and shell commands within `ProviderConfig`, `MCP`, and `LSP` fields via `shell.ExpandValue` [internal/config/resolve.go:68]() and pluggable custom resolvers.

**Diagram: Configuration Variable Resolution**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        "EnvironmentVariable"
        "CommandSubstitution"
    end

    subgraph "CodeEntitySpace"
        [VariableResolver] --> [shellVariableResolver]
        [shellVariableResolver] --> [shell.ExpandValue]
    end
```
Sources: [internal/config/resolve.go:16-18](), [internal/config/resolve.go:52-55](), [internal/config/resolve.go:68]()

For details, see [Variable Resolution](#7.1).

## Cross-Platform Support

Crush provides first-class support across macOS, Linux, and Windows by abstracting platform-specific behaviors. This includes POSIX shell emulation on Windows via `mvdan.cc/sh`, bundled coreutils, line-ending normalization in `fsext`, named pipes versus Unix sockets, clipboard variations, notification backends, DNS fallback, and the `CGO_ENABLED=0` build strategy for fully static binaries.

Sources: [internal/config/load.go:14-14]()

For details, see [Cross-Platform Support](#7.2).

## Telemetry and Analytics

Crush includes an event telemetry subsystem handled via `event.Init`, `event.Send`, and `event.Error`. It integrates with PostHog, respects the `DisableMetrics` configuration flag, collects usage data, and supports the `crush stats` command paired with an interactive HTML dashboard.

Sources: [schema.json:1-938]()

For details, see [Telemetry and Analytics](#7.3).

## Project Initialization and Skills

Crush manages project onboarding flows and project detection using the `projects` package, supporting `initializeProject` prompts and the `InitializeAs` option. It also implements Agent Skills via the `SKILL.md` format, discovery through configured `skills_paths`, builtin skills, tracking, and validation subsystems.

**Diagram: Project Initialization and Skills Discovery**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "SkillDefinitionFile"
        "OnboardingPrompt"
    end

    subgraph "CodeEntitySpace"
        [projects.Service] --> [InitializeAs]
        [projects.Service] --> [AgentSkills]
        [AgentSkills] --> [skills_paths]
    end
```
Sources: [internal/config/config.go:25-25]()

For details, see [Project Initialization and Skills](#7.4).

## Hooks System

The PreToolUse and PostToolUse hook systems allow defining shell-based hooks using `Hook` and `HookConfig` types. Hooks are managed by a runner execution model (`Runner` defined in [internal/hooks/runner.go:40-47]()) that processes input payloads (`Payload` defined in [internal/hooks/input.go:25-40]()), output envelopes, exit code semantics, timeouts, and wraps agent tools via `hookedTool` [internal/agent/hooked_tool.go:18-21]() to integrate with permissions.

**Diagram: Hook Execution and Tool Interception**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        "HookCommandScript"
        "ToolExecutionPayload"
    end

    subgraph "CodeEntitySpace"
        [Runner] --> [Payload]
        [hookedTool] --> [Runner]
    end
```
Sources: [internal/hooks/runner.go:40-47](), [internal/hooks/input.go:25-40](), [internal/agent/hooked_tool.go:18-21]()

For details, see [Hooks System](#7.5).

## Herdr Integration and Updates

Crush integrates with the `herdr` terminal multiplexer by reporting agent state over a Unix socket using a defined event vocabulary and app wiring. Additionally, it implements self-update checks via `internal/update`.

Sources: [internal/config/store.go:1-26]()

For details, see [Herdr Integration and Updates](#7.6).

## Authentication and OAuth Flows

Crush provides login and logout TUIs and manages OAuth flows for providers such as OpenAI, GitHub Copilot, Hyper, and MCP servers. It runs local callback servers for auth redirects and handles token storage, refresh, and single-flighting within `ConfigStore` [internal/config/store.go:117-118]().

Sources: [internal/config/load.go:108-110](), [internal/config/store.go:117-118]()

For details, see [Authentication and OAuth Flows](#7.7).

---

# Page: Variable Resolution

# Variable Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/config/config.go](internal/config/config.go)
- [internal/config/load.go](internal/config/load.go)
- [internal/config/load_test.go](internal/config/load_test.go)
- [internal/config/resolve.go](internal/config/resolve.go)
- [internal/config/resolve_test.go](internal/config/resolve_test.go)
- [internal/config/store.go](internal/config/store.go)
- [internal/config/store_test.go](internal/config/store_test.go)
- [internal/env/env.go](internal/env/env.go)
- [internal/env/env_test.go](internal/env/env_test.go)
- [internal/shell/comparison_test.go](internal/shell/comparison_test.go)
- [internal/shell/doc.go](internal/shell/doc.go)
- [schema.json](schema.json)

</details>



## Purpose and Scope

This document details Crush's variable resolution subsystem, which processes environment variable expansions, shell command substitutions, and templated credentials across configurations. The `VariableResolver` interface enables secure secret management by deferring evaluation to runtime, allowing configs to reference external secrets managers or dynamic environment contexts rather than embedding sensitive keys.

Sources: [internal/config/resolve.go:16-18](), [internal/config/resolve.go:52-55]()

---

## Overview

Crush supports two primary resolution patterns within configuration strings:
1. **Environment Variable Expansion**: `$VAR` or `${VAR}` syntax (including defaults like `${VAR:-default}` and strict error checks like `${VAR:?error}`) [internal/config/resolve.go:76-80]().
2. **Shell Command Substitution**: `$(command)` syntax, executing shell commands to capture stdout dynamically (e.g. fetching tokens via helper scripts or keychain lookups) [internal/config/resolve.go:78]().

The central abstraction is the `VariableResolver` interface, implemented by production shell executors and identity pass-through resolvers.

Sources: [internal/config/resolve.go:16-32](), [internal/config/resolve.go:52-74]()

---

## VariableResolver Interface and Implementations

The `VariableResolver` interface defines a single method for evaluating string templates [internal/config/resolve.go:16-18]():

```go
type VariableResolver interface {
	ResolveValue(value string) (string, error)
}
```

### Implementations

| Implementation | Scope & Behavior | Used In |
| :--- | :--- | :--- |
| `shellVariableResolver` | Production resolver evaluating shell expansions, environment variables, and `$(cmd)` substitutions via `shell.ExpandValue` [internal/config/resolve.go:52-68](). | [internal/config/resolve.go:65-74]() |
| `identityResolver` | No-op pass-through resolver returning input strings verbatim. Used when variable resolution is delegated server-side [internal/config/resolve.go:20-26](). | [internal/config/resolve.go:28-32]() |

### Variable Resolution Architecture (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    NL_Env["Environment Variables<br/>(e.g., $API_KEY)"]
    NL_Cmd["Shell Commands<br/>(e.g., $(cat secret))"]
    NL_Literal["Literal Strings<br/>(e.g., https://api.com)"]
    end

    subgraph "CodeEntitySpace"
    VR["config.VariableResolver"]
    SR["config.shellVariableResolver<br/>(internal/config/resolve.go)"]
    IR["config.identityResolver<br/>(internal/config/resolve.go)"]
    Exp["shell.ExpandValue<br/>(internal/shell/)"]
    EnvSrc["env.Env<br/>(internal/env/env.go)"]
    end

    NL_Env --> VR
    NL_Cmd --> VR
    NL_Literal --> VR

    VR --> SR
    VR --> IR

    SR --> Exp
    SR --> EnvSrc
    
    Exp --> Output["Resolved String Value"]
    IR --> Output
```
Sources: [internal/config/resolve.go:16-74](), [internal/env/env.go:7-10]()

---

## Subsystem Integration Points

Variable resolution is applied across multiple core subsystems during startup and client initialization:

### 1. Provider Configuration
Provider fields such as `APIKey`, `BaseURL`, and extra headers are processed through the resolver when establishing provider connections and authentication tokens [internal/config/config.go:98-120]().

### 2. Language Server Protocol (LSP) Clients
When initializing an LSP client, command strings, arguments, and environment variables undergo resolution to support dynamic binary discovery or scoped credentials based on `schema.json`.
* **Command Expansion**: Resolved via `VariableResolver.ResolveValue`
* **Argument Expansion**: Iterating and resolving argument slices
* **Environment Expansion**: Resolving key-value maps via `ResolvedEnv`

If expansion fails (e.g. a command substitution returns a non-zero exit status), initialization immediately errors out and prevents client startup.

### 3. Model Context Protocol (MCP) Transports
MCP server configurations (`stdio`, `http`, or `sse`) resolve their URLs, executable commands, arguments, and environment variables through the active resolver before establishing transport streams [internal/config/resolve.go:76-105]().

### MCP Transport Resolution Flow (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    ConfigField["MCPConfig Fields<br/>(Command, Args, Env, URL)"]
    end

    subgraph "CodeEntitySpace"
    CreateTransport["mcp.createTransport<br/>(internal/agent/tools/mcp)"]
    ResolvedURL["MCPConfig.ResolvedURL()<br/>(internal/config/resolve.go)"]
    ResolvedEnv["MCPConfig.ResolvedEnv()<br/>(internal/config/resolve.go)"]
    Resolver["config.VariableResolver"]
    end

    ConfigField --> CreateTransport
    CreateTransport --> ResolvedURL
    CreateTransport --> ResolvedEnv
    ResolvedURL --> Resolver
    ResolvedEnv --> Resolver
    Resolver --> Transport["Ready Transport Stream"]
```
Sources: [internal/config/resolve.go:76-105](), [schema.json:172-234]()

---

## Error Sanitization and Security Boundaries

If resolution fails, `sanitizeResolveError` wraps the error with the original template and a bounded, scrubbed rendering of the inner message (preventing sensitive resolved outputs or excessive stack traces from leaking) [internal/config/resolve.go:129-153]().

- **Timeout Bounds**: Bounded by `resolveTimeout` (5 minutes) during `ResolveValue` calls [internal/config/resolve.go:12-14]().
- **Message Scrubbing**: `scrubErrorMessage` truncates inner errors to `maxResolveErrBytes` (512 bytes) and replaces non-printable characters with `?` while preserving tabs and newlines [internal/config/resolve.go:111-174]().

Sources: [internal/config/resolve.go:12-14](), [internal/config/resolve.go:111-174]()

---

## Environment Layering

To allow isolated configuration overrides without altering global environment state, Crush supports environment layering utilities in the `env` package via `env.Env`, `osEnv`, and `mapEnv` implementations [internal/env/env.go:7-53]().

Sources: [internal/env/env.go:7-53]()

---

# Page: Cross-Platform Support

# Cross-Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [internal/client/dial_other.go](internal/client/dial_other.go)
- [internal/client/dial_windows.go](internal/client/dial_windows.go)
- [internal/clipboard/clipboard.go](internal/clipboard/clipboard.go)
- [internal/clipboard/clipboard_not_supported.go](internal/clipboard/clipboard_not_supported.go)
- [internal/clipboard/clipboard_supported.go](internal/clipboard/clipboard_supported.go)
- [internal/cmd/root_other.go](internal/cmd/root_other.go)
- [internal/cmd/root_windows.go](internal/cmd/root_windows.go)
- [internal/config/atomicwrite.go](internal/config/atomicwrite.go)
- [internal/config/atomicwrite_test.go](internal/config/atomicwrite_test.go)
- [internal/config/atomicwrite_windows_test.go](internal/config/atomicwrite_windows_test.go)
- [internal/config/fileretry.go](internal/config/fileretry.go)
- [internal/config/fileretry_unix.go](internal/config/fileretry_unix.go)
- [internal/config/fileretry_windows.go](internal/config/fileretry_windows.go)
- [internal/config/fileretry_windows_test.go](internal/config/fileretry_windows_test.go)
- [internal/server/net_other.go](internal/server/net_other.go)
- [internal/server/net_windows.go](internal/server/net_windows.go)
- [internal/server/socket_test.go](internal/server/socket_test.go)
- [internal/shell/coreutils_exec.go](internal/shell/coreutils_exec.go)
- [internal/shell/coreutils_exec_stub.go](internal/shell/coreutils_exec_stub.go)
- [internal/ui/common/common.go](internal/ui/common/common.go)
- [internal/ui/dialog/dialog.go](internal/ui/dialog/dialog.go)
- [internal/ui/dialog/overlay_test.go](internal/ui/dialog/overlay_test.go)
- [internal/ui/dialog/quit.go](internal/ui/dialog/quit.go)
- [internal/ui/model/permission_test.go](internal/ui/model/permission_test.go)
- [internal/ui/notification/native_beeep.go](internal/ui/notification/native_beeep.go)
- [internal/ui/notification/native_stub.go](internal/ui/notification/native_stub.go)

</details>



## Purpose and Scope

Crush is designed to operate seamlessly across multiple operating systems (Linux, macOS, Windows, FreeBSD, OpenBSD, NetBSD, Android) and architectures (amd64, arm64, 386, arm). This page details the low-level abstractions, platform-specific build tags, and runtime behaviors that bridge host operating system discrepancies—covering POSIX shell emulation on Windows, Go-native coreutils, path normalization, atomic configuration persistence, IPC socket routing, clipboard verification, and pure-Go `CGO_ENABLED=0` compilation strategies.

Sources: [internal/home/home.go:1-31](), [internal/server/net_other.go:1-12]()

---

## POSIX Shell Emulation on Windows

To guarantee that AI-generated shell scripts and tool execution commands exhibit identical syntax and behavior across host operating systems, Crush delegates script interpretation to the `mvdan.cc/sh/v3` interpreter package (`internal/shell`). 

On Windows, where a native POSIX shell is absent, Crush initializes an independent execution context via `NewShell`:
- **Environment Injection**: Crush injects platform-agnostic environment markers (`CRUSH=1`, `AGENT=crush`, `AI_AGENT=crush`) into every spawned shell via `CrushEnvMarkers()` so tools and scripts can dynamically detect agent invocation.
- **Security Interception**: Subcommands and arguments are filtered through `BlockFunc` predicates (such as `CommandsBlocker` and `ArgumentsBlocker`) to prevent unsafe operations (e.g., global package installations).

```mermaid
graph TB
    subgraph "Natural Language Space"
        WinCmd["Windows Command Execution"]
        POSIXShell["POSIX Shell Semantics"]
    end

    subgraph "Code Entity Space - internal/shell"
        NewShell["*shell.Shell NewShell(opts *Options)"]
        Exec["Exec(ctx context.Context, cmd string)"]
        Runner["interp.Runner (mvdan.cc/sh/v3)"]
        Block["BlockFunc / ArgumentsBlocker"]
    end

    WinCmd --> NewShell
    POSIXShell --> NewShell
    NewShell --> Exec
    Exec --> Block
    Block --> Runner
```
**POSIX Shell Abstraction Flow**

Sources: [internal/shell/shell.go:1-10](), [internal/shell/shell.go:37-49]()

---

## Coreutils Availability

When executing shell commands on platforms that lack standard Unix coreutils (such as default Windows installations), Crush can leverage a Go-native coreutils implementation provided by `mvdan.cc/sh/x/coreutils` [internal/shell/coreutils_exec.go:1-12]().

- Controlled by the `CRUSH_CORE_UTILS` environment variable (parsed via `strconv.ParseBool`).
- Defaults to `true` on Windows (`runtime.GOOS == "windows"`) and `false` elsewhere.
- Registered via `coreUtilsExecHandler` middleware during shell runner construction [internal/shell/coreutils_exec.go:1-12]().

Sources: [internal/shell/coreutils.go:1-19](), [internal/shell/coreutils_exec.go:1-12]()

---

## File System, Path, and Home Directory Handling

Crush normalizes path handling, environment lookups, and configuration persistence across disparate file systems:
- **Home & Path Resolution**: The `internal/home` package normalizes path lookups using `os.UserHomeDir()` and resolves configuration roots under `XDG_CONFIG_HOME` or `.config` [internal/home/home.go:12-31](). It supplies `Short()` and `Long()` helpers to handle tilde expansion safely across platforms [internal/home/home.go:33-59]().
- **Atomic Writes & Windows File Locking**: Configuration persistence relies on `atomicWriteFile`, which writes data to a unique temporary file within the target directory (`os.CreateTemp`) before renaming it into place [internal/config/atomicwrite.go:11-38](). On Windows, concurrent readers, search indexers, or antivirus scanners frequently lock file handles, causing `os.Rename` to fail with `ERROR_ACCESS_DENIED` or `ERROR_SHARING_VIOLATION`. To handle this, `renameFile` wraps the operation with transient failure retry logic (`retryTransient`) [internal/config/atomicwrite.go:40-46]().

Sources: [internal/home/home.go:1-59](), [internal/config/atomicwrite.go:1-46]()

---

## Named Pipes vs. Unix Sockets (Server Mode)

The server mode (`crush server`) abstracts local inter-process communication (IPC) through platform-specific network listeners managed by `listen()`:
- **POSIX (Linux/macOS/BSD)**: Binds to Unix domain sockets [internal/server/net_other.go:1-61](). The implementation features automated stale socket recovery: if a socket file exists on disk prior to binding, Crush probes it using a short 200ms dial timeout (`staleSocketDialTimeout`) [internal/server/net_other.go:13-35](). If the dial fails with a stale error (`IsStaleSocketErr`), the orphaned file is removed via `os.Remove` before calling `net.Listen` [internal/server/net_other.go:41-52]().
- **Windows**: Binds to Windows Named Pipes (`npipe`) using `github.com/Microsoft/go-winio` (`winio.ListenPipe`), providing message-mode IPC with configured buffer sizes (`InputBufferSize` and `OutputBufferSize` set to 64KB) [internal/server/net_windows.go:1-37]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        UnixIPC["POSIX Domain Sockets"]
        WindowsIPC["Windows Named Pipes"]
    end

    subgraph "Code Entity Space - internal/server"
        ListenFn["listen(network, address string)"]
        UnixFile["net.DialTimeout / os.Remove (net_other.go)"]
        WinPipe["winio.ListenPipe (net_windows.go)"]
    end

    UnixIPC --> ListenFn
    WindowsIPC --> ListenFn
    ListenFn --> UnixFile
    ListenFn --> WinPipe
```
**IPC Strategy Routing**

Sources: [internal/server/net_other.go:1-61](), [internal/server/net_windows.go:1-37](), [internal/server/socket_test.go:30-151]()

---

## Clipboard Variations

Clipboard access is managed via the `internal/clipboard` package using build tags to cleanly separate supported platforms from unsupported environments (such as iOS and Android) without requiring CGO [internal/clipboard/clipboard.go:1-49]().

- **Supported Platforms**: (`darwin || linux || windows || freebsd || openbsd || netbsd`) utilize `golang.design/x/clipboard` via build constraints in `internal/clipboard/clipboard_supported.go` [internal/clipboard/clipboard_supported.go:1-11]().
- **Unsupported Platforms**: Fall back to stub implementations returning `ErrUnsupported` in `internal/clipboard/clipboard_not_supported.go` [internal/clipboard/clipboard_not_supported.go:1-15]().
- **Write Verification**: `WriteText` guards against race conditions where external clipboard managers clear or overwrite buffers by performing multiple attempts (`writeAttempts = 3`, `retryDelay = 5ms`) and reading back the content (`clipboard.Read`) to confirm the write successfully landed [internal/clipboard/clipboard_supported.go:17-67]().

Sources: [internal/clipboard/clipboard.go:1-49](), [internal/clipboard/clipboard_supported.go:1-87](), [internal/clipboard/clipboard_not_supported.go:1-15]()

---

## DNS Fallback and Android/Termux Support

For sandboxed or containerized environments such as Android (Termux):
- Specialized DNS resolution adjustments guarantee that outbound agent network connections and AI provider API requests resolve correctly.
- Release targets explicitly package binaries for `android/arm64`.

Sources: [.goreleaser.yml:55-58]()

---

## Build Strategy: CGO_ENABLED=0

Crush enforces a strict pure-Go build policy across all distribution channels:
- **Taskfile**: Configures `CGO_ENABLED: 0` globally for all local build, test, and lint tasks [Taskfile.yaml:12]().
- **GoReleaser**: Compiles all cross-platform targets with `CGO_ENABLED=0`.
- **Architectural Benefits**: Eliminates runtime glibc and system dynamic library dependencies, enables static binary distribution across heterogeneous Linux/BSD distributions, and simplifies cross-compilation.

Sources: [Taskfile.yaml:12]()

---

# Page: Telemetry and Analytics

# Telemetry and Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/app/app.go](internal/app/app.go)
- [internal/app/resolve_session_test.go](internal/app/resolve_session_test.go)
- [internal/cmd/root.go](internal/cmd/root.go)
- [internal/cmd/run.go](internal/cmd/run.go)
- [internal/cmd/session.go](internal/cmd/session.go)
- [internal/cmd/session_test.go](internal/cmd/session_test.go)
- [internal/cmd/stats.go](internal/cmd/stats.go)
- [internal/cmd/stats/index.css](internal/cmd/stats/index.css)
- [internal/cmd/stats/index.html](internal/cmd/stats/index.html)
- [internal/cmd/stats/index.js](internal/cmd/stats/index.js)
- [internal/db/connect.go](internal/db/connect.go)
- [internal/db/connect_modernc.go](internal/db/connect_modernc.go)
- [internal/db/connect_ncruces.go](internal/db/connect_ncruces.go)
- [internal/event/all.go](internal/event/all.go)
- [internal/event/event.go](internal/event/event.go)
- [internal/event/event_test.go](internal/event/event_test.go)
- [internal/event/identifier.go](internal/event/identifier.go)
- [internal/event/logger.go](internal/event/logger.go)

</details>



## Purpose and Scope

This document details Crush's telemetry, analytics, logging, and statistics subsystems. It covers event capture via `event.Init()`, `event.send()`, and `event.Error()` [internal/event/event.go:54-120](), PostHog integration through self-hosted endpoints [internal/event/event.go:16-18](), metrics opt-out configuration handling [internal/cmd/stats.go:170-172](), the structured HTTP and system logging package (`internal/log`), and the `crush stats` command database dashboard implementation [internal/cmd/stats.go:46-136]().

---

## Event Telemetry Subsystem

Crush features an optional telemetry subsystem rooted in the `internal/event` package [internal/event/event.go:1-153](). It captures application lifecycle events, token usage, prompts, and exceptions.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        AppStart["Application Initialization"]
        ErrorCapture["Error Reporting"]
        EventDispatch["Event Transmission"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        InitFn["event.Init() [internal/event/event.go:54-65]"]
        SendFn["event.send() [internal/event/event.go:84-97]"]
        ErrorFn["event.Error() [internal/event/event.go:100-120]"]
        PostHogClient["posthog.Client [internal/event/event.go:27]"]
    end

    AppStart --> InitFn
    EventDispatch --> SendFn
    ErrorCapture --> ErrorFn
    InitFn --> PostHogClient
    SendFn --> PostHogClient
    ErrorFn --> PostHogClient
```
**Telemetry Event Pipeline (`internal/event`)**

Sources: [internal/event/event.go:27-120](), [internal/event/event_test.go:67-118]()

### Client Initialization and Metrics Control

The telemetry client initializes via `event.Init()`, establishing a connection to the Charm-managed PostHog endpoint using a project token [internal/event/event.go:54-65](). Metrics collection is gated by configuration checks, ensuring that if metrics are disabled, `event.Init()` is bypassed [internal/cmd/session.go:123-125](), [internal/cmd/stats.go:170-172]().

Events are dispatched using `event.send(event string, props ...any)`, which merges runtime metadata (`baseProps`) containing OS architecture, terminal type, shell name, and version identifiers with event-specific parameters and enqueues them into the `posthog.Client` instance [internal/event/event.go:29-97](). Errors are logged via `event.Error(errToLog any, props ...any)`, generating structured exception payloads with reflection-derived error types [internal/event/event.go:100-120](). Specific lifecycle helpers such as `event.AppInitialized()` and `event.AppExited()` track session durations and invocation parameters [internal/event/all.go:7-22]().

Sources: [internal/event/event.go:27-120](), [internal/event/all.go:7-22](), [internal/cmd/session.go:123-125](), [internal/cmd/stats.go:170-172]()

---

## The Logging Package and HTTP Tracing

Crush includes structured logging capabilities within the `internal/log` package, supporting JSON formatting and HTTP round-trip inspection. When debug logging is enabled via the global `--debug` flag [internal/cmd/root.go:61](), client requests, execution durations, and streamed response bodies are recorded with sensitive headers such as `Authorization`, `api-key`, `token`, and `secret` automatically filtered and redacted.

Sources: [internal/cmd/root.go:58-66]()

---

## Usage Statistics Command Dashboard (`crush stats`)

The `crush stats` command generates a comprehensive local HTML dashboard summarizing token counts, cost estimates, activity heatmaps, tool calls, and model distributions by querying the local SQLite database layer (`internal/db`) [internal/cmd/stats.go:46-136]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        StatsInvocation["CLI Command Execution"]
        DatabaseConnection["SQLite Storage Connection"]
        AggregationEngine["Metrics Aggregation"]
        DashboardRendering["HTML Asset Embedding"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        RunStats["cmd.runStats() [internal/cmd/stats.go:138-190]"]
        DBConnect["db.Connect() [internal/db/connect.go:83-172]"]
        GatherStats["cmd.gatherStats() [internal/cmd/stats.go:75-131]"]
        MergeStats["cmd.mergeStats() [internal/cmd/stats.go:195]"]
        EmbeddedUI["statsTemplate / statsCSS / statsJS [internal/cmd/stats.go:28-35]"]
    end

    StatsInvocation --> RunStats
    RunStats --> DBConnect
    DBConnect --> GatherStats
    GatherStats --> MergeStats
    MergeStats --> EmbeddedUI
```
**Stats Generation Pipeline (`runStats`)**

Sources: [internal/cmd/stats.go:28-195](), [internal/db/connect.go:83-172]()

### Aggregation Scopes and Data Structures

The stats dashboard supports three primary execution modes defined by CLI flags:
1. **Local Project Mode**: Queries the default `.crush/crush.db` in the current working directory [internal/cmd/stats.go:163-187]().
2. **Recursive Crawl Mode (`--crawl-dir`)**: Recursively crawls a specified file system path to discover and aggregate stats across all embedded project databases [internal/cmd/stats.go:54,152-156]().
3. **All Projects Mode (`--all`)**: Aggregates statistics from all known projects tracked in internal registry configurations [internal/cmd/stats.go:55,157-161]().

The underlying data model aggregates sessions, prompt tokens, completion tokens, costs, tool execution frequencies, and hourly/daily temporal heatmaps into the `Stats` struct [internal/cmd/stats.go:62-73](). UI components (`index.html`, `index.css`, `index.js`, and SVGs) are embedded directly into the binary using Go's `go:embed` directive, allowing the dashboard to render locally without external asset dependencies [internal/cmd/stats.go:28-44](), [internal/cmd/stats/index.css:1-286]().

Sources: [internal/cmd/stats.go:46-232](), [internal/cmd/stats/index.css:1-286]()

---

# Page: Project Initialization and Skills

# Project Initialization and Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/builtin-skills/SKILL.md](.agents/skills/builtin-skills/SKILL.md)
- [.agents/skills/shell-builtins/SKILL.md](.agents/skills/shell-builtins/SKILL.md)
- [internal/agent/tools/crush_info.go](internal/agent/tools/crush_info.go)
- [internal/agent/tools/crush_info.md](internal/agent/tools/crush_info.md)
- [internal/agent/tools/crush_info_test.go](internal/agent/tools/crush_info_test.go)
- [internal/agent/tools/crush_logs_test.go](internal/agent/tools/crush_logs_test.go)
- [internal/config/init.go](internal/config/init.go)
- [internal/shell/jq.go](internal/shell/jq.go)
- [internal/shell/jq_test.go](internal/shell/jq_test.go)
- [internal/skills/builtin/jq/SKILL.md](internal/skills/builtin/jq/SKILL.md)
- [internal/skills/diagnostics_test.go](internal/skills/diagnostics_test.go)
- [internal/skills/embed.go](internal/skills/embed.go)
- [internal/skills/skills.go](internal/skills/skills.go)
- [internal/skills/skills_test.go](internal/skills/skills_test.go)
- [internal/skills/tracker.go](internal/skills/tracker.go)
- [internal/skills/tracker_test.go](internal/skills/tracker_test.go)

</details>



## Purpose and Scope

This document covers Crush's project initialization subsystem and Agent Skills integration. It details the onboarding flow, project initialization detection (`internal/config/init.go`), the `initializeProject` prompt, the `InitializeAs` option (`AGENTS.md`), and the Agent Skills open standard (`SKILL.md` format, discovery via `skills_paths`, builtin skills, tracker, and validation).

For general configuration loading and merging, see **3.2 Configuration System**. For setting up AI providers and models, see **2.4 Provider Setup**.

Sources: [internal/config/init.go:1-128](), [internal/skills/skills.go:1-212](), [internal/ui/model/onboarding.go:1-117]()

---

## Overview

Project initialization and skill discovery in Crush serve three primary architectural goals:
1. **First-run detection**: Determining whether a project workspace has been used with Crush previously by checking for a persistent flag file managed via `config.ProjectNeedsInitialization()` and `config.MarkProjectInitialized()` [internal/config/init.go:30-65](), [internal/config/init.go:104-117]().
2. **Context file generation**: Guiding the agent to examine project structures and write a repository summary into a convention file specified by `Options.InitializeAs` (defaulting to `AGENTS.md`) [internal/ui/model/onboarding.go:58-65](), [internal/ui/model/onboarding.go:85-86]().
3. **Skill Discovery and Validation**: Scanning global and project-level directories for `SKILL.md` files conforming to the `agentskills.io` specification, validating their frontmatter via `Skill.Validate()`, and converting user-invocable skills into custom commands [internal/skills/skills.go:1-146]().

Sources: [internal/config/init.go:30-117](), [internal/skills/skills.go:1-146](), [internal/ui/model/onboarding.go:58-86]()

---

## Initialization Detection and Flow

### Decision Flow and Architecture

The diagram below bridges the natural language onboarding flow with the underlying code entities in `internal/config/init.go` and the TUI model.

```mermaid
flowchart TD
    Start["main.Execute"] --> CheckInit["config.ProjectNeedsInitialization"]
    CheckInit -->|"True"| Prompt["UI.initializeView"]
    CheckInit -->|"False"| Landing["UI.landingView"]
    
    Prompt -->|"User selects Yep"| Init["UI.initializeProject"]
    Prompt -->|"User selects Nope"| Skip["UI.skipInitializeProject"]
    
    Init --> GetPrompt["Workspace.InitializePrompt"]
    GetPrompt --> Agent["Agent analyzes codebase"]
    Agent --> SendMsg["sendMessageMsg"]
    SendMsg --> Mark["UI.markProjectInitializedCmd"]
    
    Skip --> MarkInit["config.MarkProjectInitialized"]
    MarkInit --> Landing
```
Sources: [internal/config/init.go:30-117](), [internal/ui/model/onboarding.go:18-117]()

### Initialization Prompting and Execution
When an uninitialized workspace is detected, the TUI renders `initializeView()` [internal/ui/model/onboarding.go:82-117]() allowing users to accept or decline onboarding. Accepting invokes `initializeProject()` [internal/ui/model/onboarding.go:51-71]():
1. A new session is initialized via `m.newSession()` [internal/ui/model/onboarding.go:54-56]().
2. `Workspace.InitializePrompt()` generates the codebase inspection prompt [internal/ui/model/onboarding.go:58-65]().
3. The prompt is dispatched as a `sendMessageMsg` [internal/ui/model/onboarding.go:65-65]().
4. `markProjectInitializedCmd()` runs asynchronously to invoke `config.MarkProjectInitialized()` [internal/config/init.go:104-117](), [internal/ui/model/onboarding.go:18-29]().

Sources: [internal/config/init.go:104-117](), [internal/ui/model/onboarding.go:18-117]()

---

## Agent Skills (`agentskills.io`)

Crush implements the **Agent Skills** open standard (`agentskills.io`) to ingest structured domain-specific instructions and tool guidelines.

### SKILL.md Format
A skill is defined by a `SKILL.md` file containing YAML frontmatter and Markdown instruction bodies [internal/skills/skills.go:22-50]().

| Field | Description | Constraints |
|-------|-------------|-------------|
| `name` | Unique identifier for the skill | Max 64 chars, alphanumeric with hyphens [internal/skills/skills.go:24](), [internal/skills/skills.go:124-132]() |
| `description` | Summary of skill capabilities | Max 1024 chars [internal/skills/skills.go:25](), [internal/skills/skills.go:135-138]() |
| `user-invocable` | Enables appearance in the command palette | Boolean [internal/skills/skills.go:41]() |
| `disable-model-invocation` | Restricts model-driven skill loading | Boolean [internal/skills/skills.go:42]() |
| `license` | License identifier | Optional string [internal/skills/skills.go:43]() |
| `compatibility` | Runtime requirements | Max 500 chars [internal/skills/skills.go:26](), [internal/skills/skills.go:140-142]() |
| `metadata` | Key-value pairs | Optional `map[string]string` [internal/skills/skills.go:45]() |
| `instructions` | Markdown payload | Extracted body text [internal/skills/skills.go:46]() |

The parser function `skills.Parse()` reads the file, calls `splitFrontmatter()` to isolate YAML frontmatter from Markdown body content, and unmarshals into the `Skill` struct [internal/skills/skills.go:38-50](), [internal/skills/skills.go:149-181](), [internal/skills/skills.go:184-210]().

Sources: [internal/skills/skills.go:22-50](), [internal/skills/skills.go:118-210]()

### Discovery, Tracker, and Validation
Skill discovery scans configured paths recursively using `fastwalk` [internal/skills/skills.go:17]().

```mermaid
flowchart TD
    subgraph "Filesystem and Config Space"
        GlobalDir["GlobalSkillsDirs"]
        ProjectDir["ProjectSkillsDirs"]
        ConfigPaths["Config.Options.SkillsPaths"]
    end

    subgraph "skills Code Entity Space"
        Disc["skills.DiscoverWithStates"]
        Parse["skills.Parse"]
        Valid["Skill.Validate"]
        Pub["skills.PublishStates"]
        Track["skills.NewTracker"]
    end

    GlobalDir --> Disc
    ProjectDir --> Disc
    ConfigPaths --> Disc
    Disc --> Parse
    Parse --> Valid
    Valid --> SkillStruct["skills.Skill"]
    SkillStruct --> Track
    SkillStruct --> Pub
```
Sources: [internal/skills/skills.go:70-146](), [internal/skills/skills.go:149-181]()

1. **Validation**: `Skill.Validate()` enforces that `name` and `description` are populated, string length limits are respected, and directory naming conventions match the skill identifier [internal/skills/skills.go:118-146]().
2. **State Tracking**: Discovery outcomes are wrapped in `SkillState` structs containing `DiscoveryState` enums (`StateNormal` or `StateError`) along with any parsing errors [internal/skills/skills.go:53-68]().
3. **PubSub Broker**: Discovered states are published through the package-level `pubsub.Broker[Event]` via `PublishStates()` and cached for synchronous retrieval through `GetLatestStates()` [internal/skills/skills.go:70-115]().
4. **Tracker and Introspection**: `skills.Tracker` tracks whether discovered skills have been loaded during an active session, while `crush_info` tool integration (`tools.NewCrushInfoTool`) surfaces current skill metadata, load state, and token diagnostics to the LLM [internal/agent/tools/crush_info.go:26-40](), [internal/agent/tools/crush_info.go:42-58]().

Sources: [internal/agent/tools/crush_info.go:26-58](), [internal/skills/skills.go:53-146]()

---

## Builtin Skills

Crush embeds a set of default skills directly into the binary via `internal/skills/builtin/` and `//go:embed builtin/*` in `internal/skills/embed.go`. These include:
- `crush-config`: Guidance on configuring Crush options and values.
- `crush-hooks`: Authoring, configuring, and debugging event hooks.
- `jq`: Documentation and query patterns for the embedded `gojq` json processor.

User-defined skills placed in workspace or global skill directories take precedence over builtins when names collide.

Sources: [.agents/skills/builtin-skills/SKILL.md:1-42](), [internal/skills/builtin/jq/SKILL.md:1-97]()

---

## TUI Implementation

- **Onboarding View**: Rendered via `initializeView()` [internal/ui/model/onboarding.go:82-117](), presenting target directories shortened via `home.Short()` [internal/ui/model/onboarding.go:84]() and referencing `InitializeAs` targets [internal/ui/model/onboarding.go:85-86]().
- **Landing View**: Renders the working directory path, model details, and discovered resources using skill inspectors, LSP managers, and MCP states.

Sources: [internal/ui/model/onboarding.go:82-117](), [internal/ui/model/landing.go:1-60]()

---

# Page: Hooks System

# Hooks System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/hooks/FUTURE.md](docs/hooks/FUTURE.md)
- [docs/hooks/README.md](docs/hooks/README.md)
- [internal/agent/agenttest/coordinator.go](internal/agent/agenttest/coordinator.go)
- [internal/agent/hooked_tool.go](internal/agent/hooked_tool.go)
- [internal/agent/hooked_tool_test.go](internal/agent/hooked_tool_test.go)
- [internal/agent/hooks_test.go](internal/agent/hooks_test.go)
- [internal/agent/turn_hooks.go](internal/agent/turn_hooks.go)
- [internal/app/hooks.go](internal/app/hooks.go)
- [internal/app/hooks_test.go](internal/app/hooks_test.go)
- [internal/config/hooks.go](internal/config/hooks.go)
- [internal/config/hooks_test.go](internal/config/hooks_test.go)
- [internal/config/reload_hooks_test.go](internal/config/reload_hooks_test.go)
- [internal/hooks/config.go](internal/hooks/config.go)
- [internal/hooks/events.go](internal/hooks/events.go)
- [internal/hooks/hooks.go](internal/hooks/hooks.go)
- [internal/hooks/hooks_test.go](internal/hooks/hooks_test.go)
- [internal/hooks/input.go](internal/hooks/input.go)
- [internal/hooks/runner.go](internal/hooks/runner.go)
- [internal/skills/builtin/crush-hooks/SKILL.md](internal/skills/builtin/crush-hooks/SKILL.md)

</details>



## Purpose and Scope

The Hooks system in Crush allows user-defined shell commands to intercept, validate, and modify agent behavior at key lifecycle events [docs/hooks/README.md:8-10](). This page documents the `PreToolUse`, `PostToolUse`, and related hook mechanisms, covering the `hooks.Runner` execution model, `config.HookConfig` types, input payloads, output envelopes, exit codes, timeouts, and integration with the permission subsystem [docs/hooks/README.md:15-24](), [internal/hooks/runner.go:40-47]().

Sources: [docs/hooks/README.md:8-24](), [internal/hooks/runner.go:40-47]()

## Overview

Hooks are external executables or inline shell commands that communicate with Crush via environment variables and JSON payloads over `stdin`/`stdout` [docs/hooks/README.md:15-18](). They execute through Crush's embedded POSIX shell interpreter (`mvdan.cc/sh`), ensuring consistent behavior across operating systems [docs/hooks/README.md:92-96]().

### Key Characteristics
* **Parallel Execution**: Matching hooks for an event run concurrently to minimize latency [internal/hooks/runner.go:79-86](), [docs/hooks/README.md:25]().
* **Deterministic Composition**: Results are aggregated in configuration order [internal/hooks/runner.go:81](), [docs/hooks/README.md:25-26]().
* **Cross-Platform**: Powered by `mvdan.cc/sh` for POSIX emulation [docs/hooks/README.md:92-96]().
* **Language Agnostic**: Hooks can be authored in any language (Bash, Python, Node, Rust) as long as they adhere to the stdio contract [docs/hooks/README.md:17-18]().

### Code Entity Map: Execution Flow

This diagram associates the conceptual execution flow with the underlying code entities in the `internal/agent` and `internal/hooks` packages.

Title: Hook Execution Lifecycle
```mermaid
graph TD
    subgraph "AgentLayer"
        A["agent.Coordinator"] -- "calls tool" --> B["agent.hookedTool"]
    end

    subgraph "HooksSubsystem"
        B -- "Invoke Run()" --> R["hooks.Runner"]
        R -- "spawn goroutines" --> RO["hooks.runOne()"]
        RO -- "exec" --> S["shell.Run()"]
        S -- "wait for" --> EC["ExitCode/Stdout"]
        EC -- "parse" --> PS["hooks.parseStdout()"]
        PS -- "combine" --> AGG["hooks.aggregate()"]
    end

    AGG -- "Decision (Allow/Deny)" --> B
    B -- "Proceed or Error" --> A
```
Sources: [internal/hooks/runner.go:67-114](), [internal/hooks/input.go:107-155](), [internal/agent/hooked_tool.go:54-107]()

## Configuration

Hooks are configured via `crush.json` or `.crush.json` under the `hooks` object, or via the `hook` builtin in the `crushrc` shell-based format [docs/hooks/README.md:130-136](). Configuration is validated by `config.ValidateHooks`, which normalizes event names and checks command presence and regex validity [internal/config/hooks.go:15-44]().

### HookConfig Schema
| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | `string` | Friendly name displayed in the TUI [docs/hooks/README.md:58](). |
| `matcher` | `string` | Regular expression tested against the tool name. Empty matches all tools [internal/hooks/runner.go:126-130](). |
| `command` | `string` | Shell command or path to script executed by the runner [internal/hooks/runner.go:184-191](). |
| `timeout` | `int` | Execution timeout in seconds (defaults to 30) [docs/hooks/README.md:59](). |

Sources: [internal/config/hooks.go:15-44](), [internal/hooks/runner.go:126-191](), [docs/hooks/README.md:58-59]()

## Execution Model and Payload

The `hooks.Runner` struct manages hook lifecycle execution [internal/hooks/runner.go:40-47](). When an event occurs, `Runner.Run` builds the execution environment and stdin payload [internal/hooks/runner.go:76-77]().

### 1. Input Payload (`hooks.Payload`)
Hooks receive data through two primary channels:
* **Environment Variables**: Constructed via `hooks.BuildEnv`, injecting `CRUSH_EVENT`, `CRUSH_SESSION_ID`, `CRUSH_CWD`, `CRUSH_PROJECT_DIR`, `CLAUDE_PROJECT_DIR`, and tool-specific fields like `CRUSH_TOOL_NAME`, `CRUSH_TOOL_INPUT_COMMAND`, and `CRUSH_TOOL_INPUT_FILE_PATH` [internal/hooks/input.go:77-99]().
* **JSON Stdin**: A serialized `Payload` struct containing `event`, `session_id`, `cwd`, `tool_name`, `tool_use_id`, and `tool_input` (parsed as a JSON object) [internal/hooks/input.go:25-40]().

### 2. Output Envelope and Parsing (`hooks.parseStdout`)
Hooks return data by writing JSON to `stdout` [internal/hooks/input.go:107](). `parseStdout` parses both the native Crush envelope and Claude Code compatible output forms [internal/hooks/input.go:107-155]():
* `decision`: `"allow"`, `"deny"`, or `"none"` [internal/hooks/input.go:115]().
* `reason`: String explanation for denials [internal/hooks/input.go:117]().
* `context`: String or array of strings injected into model context [internal/hooks/input.go:118]().
* `updated_input`: Shallow-merge patch against the tool input [internal/hooks/input.go:119]().
* `updated_output`: Replacement string for tool output (used in `PostToolUse`) [internal/hooks/input.go:120]().
* `halt`: Boolean flag to stop the turn [internal/hooks/input.go:116]().

### 3. Exit Codes
* **0**: Success; `stdout` is parsed for JSON envelope commands [internal/skills/builtin/crush-hooks/SKILL.md:108]().
* **2**: Deny/Block the tool call (stderr provides the reason) [internal/skills/builtin/crush-hooks/SKILL.md:109]().
* **49**: Halt the entire turn [internal/skills/builtin/crush-hooks/SKILL.md:110]().

### 4. Timeouts and Grace Periods
`Runner.runOne` enforces a context timeout derived from `hook.TimeoutDuration()` [internal/hooks/runner.go:177-178](). If a hook exceeds its timeout, the context is cancelled, and the runner waits for an `abandonGrace` period (`1s`) before abandoning the underlying shell goroutine [internal/hooks/runner.go:19-20](), [internal/hooks/runner.go:198-210]().

Sources: [internal/hooks/runner.go:40-210](), [internal/hooks/input.go:25-155](), [internal/skills/builtin/crush-hooks/SKILL.md:108-110]()

## Result Aggregation

When multiple hooks match an event, `aggregate` combines their `HookResult` outputs [internal/hooks/runner.go:92]().

### Aggregation Rules
1. **Halt**: Any hook returning `halt: true` or exit code `49` sets `AggregateResult.Halt = true` [internal/hooks/hooks_test.go:88-96]().
2. **Deny**: `deny` decisions take precedence over `allow`. Multiple denial reasons are concatenated with newlines [internal/hooks/hooks_test.go:48-67]().
3. **Allow**: If no hook denies, an `allow` decision permits execution [internal/hooks/hooks_test.go:79-86]().
4. **Input Rewrite**: The last hook in configuration order providing an `updated_input` wins.
5. **Context**: Context strings from all matching hooks are concatenated [internal/hooks/hooks_test.go:69-77]().

### Code Entity Map: Aggregation Logic

Title: Result Aggregation Logic
```mermaid
graph TD
    subgraph "AggregationLogic"
        Agg["hooks.aggregate()"]
        Halt{"Any Halt?"}
        Deny{"Any Deny?"}
        Allow{"Any Allow?"}
        Rewrite["Last updated_input"]
        Ctx["Concat Context"]
    end

    Agg --> Halt
    Halt -- "Yes" --> ResultHalt["Result.Halt = true"]
    Halt -- "No" --> Deny
    Deny -- "Yes" --> ResultDeny["Result.Decision = DecisionDeny"]
    Deny -- "No" --> Allow
    Allow -- "Yes" --> ResultAllow["Result.Decision = DecisionAllow"]
    Allow -- "No" --> ResultNone["Result.Decision = DecisionNone"]

    ResultDeny --> Ctx
    ResultAllow --> Rewrite
    Rewrite --> Ctx
```
Sources: [internal/hooks/runner.go:92](), [internal/hooks/hooks_test.go:28-107]()

## Integration with Permissions

Hooks integrate directly with the permission subsystem inside `agent.hookedTool` [internal/agent/hooked_tool.go:54-107]().
* **Pre-approval**: If a `PreToolUse` hook returns `DecisionAllow`, `hookedTool` stamps the context via `permission.WithHookApproval(ctx, call.ID)`, allowing the tool call to bypass interactive user prompts [internal/agent/hooked_tool.go:80-82]().
* **Early Denial**: If a hook blocks the call (`pre.Blocked()`), the inner tool is never executed, and an error response containing the reason is returned immediately [internal/agent/hooked_tool.go:62-73]().
* **Sub-agent Exclusion**: Sub-agents (such as those spawned by task tools or `agentic_fetch`) execute without wrapping tool hooks directly, preventing redundant hook executions on delegated loops [internal/agent/hooked_tool.go:27-34]().

Sources: [internal/agent/hooked_tool.go:27-107]()

## Post-Tool Use and Failure Handling

After a tool runs, `hookedTool.Run` triggers `PostToolUse` or `PostToolUseFailure` events depending on the tool response status [internal/agent/hooked_tool.go:84-87](), [internal/agent/hooked_tool.go:113-123]().
* **Output Replacement**: If a `PostToolUse` hook specifies `updated_output`, `resp.Content` is replaced with the new value [internal/agent/hooked_tool.go:88-90]().
* **Feedback Integration**: Context and denial reasons from post-hooks are appended to the tool response content as model feedback, since post-hooks cannot undo already executed tool actions [internal/agent/hooked_tool.go:99-106]().

Sources: [internal/agent/hooked_tool.go:84-123]()

---

# Page: Herdr Integration and Updates

# Herdr Integration and Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/app/app.go](internal/app/app.go)
- [internal/app/resolve_session_test.go](internal/app/resolve_session_test.go)
- [internal/cmd/root.go](internal/cmd/root.go)
- [internal/cmd/run.go](internal/cmd/run.go)
- [internal/event/event.go](internal/event/event.go)
- [internal/event/event_test.go](internal/event/event_test.go)
- [internal/event/identifier.go](internal/event/identifier.go)
- [internal/update/update.go](internal/update/update.go)
- [internal/update/update_test.go](internal/update/update_test.go)

</details>



## Purpose and Scope

This page documents two background operational subsystems in Crush:
1. **Herdr Integration (`internal/herdr`)**: Provides native integration with the `herdr` terminal multiplexer, reporting agent state (`idle`, `working`, `blocked`) and session identity over a Unix socket API so `herdr` can render accurate status indicators without screen scraping [internal/herdr/client.go:1-5]().
2. **Self-Update Checks (`internal/update`)**: Manages background release discovery by querying GitHub's API to notify users when a newer version of Crush is available [internal/update/update.go:57-73]().

---

## 1. Herdr Integration Subsystem

Crush provides native integration with the **herdr** terminal multiplexer. When running inside a `herdr`-managed pane, Crush reports agent state and session identity over a Unix socket API [internal/herdr/client.go:1-5]().

### Architecture Overview

The integration centers around `herdr.Client`, which manages the state machine and communicates with the `herdr` daemon via JSON-RPC over a Unix socket [internal/herdr/client.go:80-92]().

**Title: Event Translation and Transmission Architecture**
```mermaid
graph TD
    subgraph "Internal Event Space"
        ME["pubsub.Event_message_Message"]
        RC["pubsub.Event_notify_RunComplete"]
        PR["pubsub.Event_permission_PermissionRequest"]
        PN["pubsub.Event_permission_PermissionNotification"]
    end

    subgraph "Code Entity Space [internal/herdr]"
        T["herdr.Translate"]
        H["herdr.Client.HandleEvent"]
        S["herdr.sender"]
    end

    ME --> T
    RC --> T
    PR --> T
    PN --> T

    T -- "AssistantMessage" --> H
    T -- "RunComplete" --> H
    T -- "PermissionRequested" --> H
    T -- "PermissionResolved" --> H

    H --> S
    S -- "JSON-RPC over Unix Socket" --> HerdrDaemon["herdr daemon"]
```
Sources: [internal/herdr/client.go:36-78](), [internal/herdr/translate.go:17-55]()

### Environment Configuration & State Machine

The client activates only when specific environment variables are configured (`HERDR_ENV=1`, `HERDR_SOCKET_PATH`, and `HERDR_PANE_ID`) [internal/herdr/client.go:113-132](). If running under unit tests (`go test`), herdr integration is disabled via `flag.Lookup("test.v")` to prevent test binaries from hijacking the developer's live terminal pane [internal/herdr/client.go:119-122]().

The client tracks three primary states (`PaneAgentState`):
1. `idle`: Agent is waiting for input [internal/herdr/client.go:28]().
2. `working`: Agent is executing a tool, streaming output, or summarizing context [internal/herdr/client.go:29]().
3. `blocked`: Agent is waiting for permission approval [internal/herdr/client.go:30]().

Sources: [internal/herdr/client.go:26-31](), [internal/herdr/client.go:112-132]()

### Event Vocabulary

Crush translates internal domain events into herdr-specific types before passing them to `herdr.Client.HandleEvent`:

| Herdr Event Type | Source Domain Event | Effect on State |
| :--- | :--- | :--- |
| `AssistantMessage` | `message.Message` (Role: Assistant) | Transitions to `working` [internal/herdr/client.go:195-196](), [internal/herdr/client.go:219-229]() |
| `RunComplete` | `notify.RunComplete` | Transitions to `idle` [internal/herdr/client.go:197-198]() |
| `PermissionRequested` | `permission.PermissionRequest` | Transitions to `blocked` [internal/herdr/client.go:199-200]() |
| `PermissionResolved` | `permission.PermissionNotification` | Transitions to `working` or `idle` [internal/herdr/client.go:201-202]() |
| `Summarizing` | Context compaction event (`proto.AgentEvent`) | Transitions to `working` [internal/herdr/client.go:203-204]() |

Sources: [internal/herdr/client.go:36-71](), [internal/herdr/translate.go:17-55]()

### Application Wiring and Lifecycle

The initialization flow wires up event bridging via `herdr.BridgeLocal` and manages subscriptions using `herdr.forward` [internal/herdr/translate.go:97-150]().

**Title: Application Wiring and Bridging Flow**
```mermaid
classDiagram
    class herdr_Client {
        +Init() *Client
        +HandleEvent(ev Event)
        +SetSessionID(id string)
        +Close()
    }
    class BridgeSources {
        +PermRequests Subscriber
        +PermNotifications permNotificationSubscriber
        +RunCompletions Subscriber
        +Messages Subscriber
    }
    class herdr_BridgeLocal {
        +BridgeLocal(ctx, c, src)
        +forward(ctx, c, subscribe)
    }

    herdr_Client <-- herdr_BridgeLocal : calls HandleEvent
    BridgeSources --> herdr_BridgeLocal : provides channels
```
Sources: [internal/herdr/client.go:105-110](), [internal/herdr/translate.go:78-150]()

During shutdown, `herdr.Client.Close()` invokes `releaseAgent()`, which sends a `pane.release_agent` request directly over the Unix socket via `dialSend` to free the pane for subsequent agents [internal/herdr/client.go:167-186]().

Sources: [internal/herdr/client.go:105-110](), [internal/herdr/client.go:167-186](), [internal/herdr/translate.go:97-150]()

---

## 2. Self-Update Check Subsystem

Crush includes a self-update checking mechanism in `internal/update` that periodically checks GitHub releases to notify users of new versions [internal/update/update.go:57-73]().

### Core Data Structures & Interfaces

The update checker revolves around `update.Info`, the `update.Client` interface, and the `update.Release` metadata structure [internal/update/update.go:23-27](), [internal/update/update.go:75-84]().

- **`update.Info`**: Stores `Current`, `Latest`, and release `URL` strings [internal/update/update.go:23-27]().
- **`update.Client`**: Interface wrapping `Latest(ctx context.Context) (*Release, error)` [internal/update/update.go:81-84]().
- **`update.Default`**: Points to the production GitHub API implementation (`&github{}`) [internal/update/update.go:20]().

Sources: [internal/update/update.go:19-84]()

### Version & Development Detection

The `IsDevelopment()` method on `update.Info` determines whether the running binary is a development build or local install (e.g. `devel`, `unknown`, `dirty`, or matching `goInstallRegexp`) [internal/update/update.go:33-35]().

The `Available()` method evaluates whether an upgrade is necessary:
- Handles pre-release comparison rules (stable vs pre-release tags) [internal/update/update.go:43-55]().

Sources: [internal/update/update.go:29-55]()

### GitHub Release Client

The default `github` client queries the GitHub REST API endpoint with a custom user agent (`crush/1.0`) and 30-second timeout [internal/update/update.go:86-118]().

```go
const (
	githubApiUrl = "https://api.github.com/repos/charmbracelet/crush/releases/latest"
	userAgent    = "crush/1.0"
)
```
Sources: [internal/update/update.go:14-17](), [internal/update/update.go:89-118]()

---

# Page: Authentication and OAuth Flows

# Authentication and OAuth Flows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cmd/login.go](internal/cmd/login.go)
- [internal/cmd/login_test.go](internal/cmd/login_test.go)
- [internal/cmd/logout.go](internal/cmd/logout.go)
- [internal/cmd/logout_test.go](internal/cmd/logout_test.go)
- [internal/login/login.go](internal/login/login.go)
- [internal/login/styles.go](internal/login/styles.go)
- [internal/login/tui.go](internal/login/tui.go)
- [internal/oauth/copilot/oauth.go](internal/oauth/copilot/oauth.go)
- [internal/oauth/copilot/oauth_test.go](internal/oauth/copilot/oauth_test.go)
- [internal/oauth/copilot/urls.go](internal/oauth/copilot/urls.go)
- [internal/oauth/token.go](internal/oauth/token.go)
- [internal/oauth/token_test.go](internal/oauth/token_test.go)
- [internal/pinentry/gpg.go](internal/pinentry/gpg.go)
- [internal/pinentry/gpg_test.go](internal/pinentry/gpg_test.go)
- [internal/pinentry/message.go](internal/pinentry/message.go)
- [internal/pinentry/message_test.go](internal/pinentry/message_test.go)
- [internal/pinentry/prompt.go](internal/pinentry/prompt.go)
- [internal/pinentry/prompt_test.go](internal/pinentry/prompt_test.go)
- [internal/sshaskpass/ssh.go](internal/sshaskpass/ssh.go)
- [internal/sshaskpass/ssh_test.go](internal/sshaskpass/ssh_test.go)
- [internal/ui/dialog/oauth_openai.go](internal/ui/dialog/oauth_openai.go)

</details>



### Purpose and Scope
This document details the authentication, authorization, and credential-bridging subsystems within Crush. It covers command-line and Bubble Tea TUI entrypoints (`crush login`, `crush logout`, and `runTUI`), platform-specific OAuth flows for OpenAI/ChatGPT, GitHub Copilot, Charm Hyper, and MCP servers, local loopback callback server handlers, token expiration tracking and single-flighting via `oauth.Token`, and cross-process credential bridging for OpenSSH askpass (`sshaskpass`) and GnuPG pinentry (`pinentry`).

---

### 1. CLI and TUI Authentication Entrypoints

Authentication in Crush is initiated either via the command-line interface (`crush login` / `crush auth`), interactive Bubble Tea flows (`runTUI`), or through configuration store commands [internal/cmd/login.go:18-77](), [internal/login/tui.go:148-170]().

The `login` command accepts an optional platform argument (`hyper`, `copilot`, `openai`, `grok`) and dispatches to platform-specific handlers [internal/cmd/login.go:52-76](). Conversely, `logout` removes stored credentials from the global scope configuration [internal/cmd/logout.go:58-124]().

```mermaid
flowchart TD
    NL[""Natural Language Space: CLI Login and Logout Subsystem""] --> LoginCmd[""internal/cmd/login.go:loginCmd""]
    NL --> LogoutCmd[""internal/cmd/logout.go:logoutCmd""]
    NL --> LoginTUI[""internal/login/tui.go:runTUI""]
    NL --> AuthModel[""internal/login/tui.go:authModel""]
```
**Figure 1**: Natural Language to Code Entity Mapping for Authentication Entrypoints.
Sources: [internal/cmd/login.go:18-77](), [internal/cmd/logout.go:26-124](), [internal/login/tui.go:75-173]()

| Platform Argument | Handled Functions (Login) | Handled Functions (Logout) | Config Fields Cleared / Set |
| :--- | :--- | :--- | :--- |
| `hyper` | `loginHyper` [internal/cmd/login.go:83-108]() | `logoutHyper` [internal/cmd/logout.go:127-139]() | `providers.hyper.api_key`, `providers.hyper.oauth` |
| `copilot`, `github` | `loginCopilot` [internal/cmd/login.go:110-160]() | `logoutCopilot` [internal/cmd/logout.go:141-153]() | `providers.copilot.api_key`, `providers.copilot.oauth` |
| `openai`, `chatgpt` | `loginOpenAI` [internal/cmd/login.go:162-187]() | `logoutOpenAI` [internal/cmd/logout.go:155-172]() | `providers.openai.oauth`, `providers.openai.chatgpt_models`, `providers.openai.api_key` |
| `grok`, `xai` | `loginGrok` [internal/cmd/login.go:189-214]() | `logoutXAI` [internal/cmd/logout.go:174-190]() | `providers.xai.oauth`, `providers.xai.grok_models`, `providers.xai.api_key` |

Sources: [internal/cmd/login.go:18-214](), [internal/cmd/logout.go:26-190]()

---

### 2. OAuth Flow Architecture and TUI State Machine

Interactive OAuth flows in Crush are managed by `authModel`, which tracks authorization states from preparation through code entry and token exchange [internal/login/tui.go:75-108]().

```mermaid
flowchart TD
    subgraph CodeSpace ["Code Entity Space"]
        Intro["authStateIntro"]
        Preparing["authStatePreparing"]
        Waiting["authStateWaiting"]
        Exchanging["authStateExchanging"]
        Error["authStateError"]
    end

    Intro -->|"Continue key"| Preparing
    Preparing -->|"Ready Msg"| Waiting
    Waiting -->|"Loopback / Code Submit"| Exchanging
    Waiting -->|"Error Msg"| Error
```
**Figure 2**: OAuth TUI State Machine Transitions.
Sources: [internal/login/tui.go:23-32](), [internal/login/tui.go:180-234]()

The TUI coordinates browser launching, clipboard copying for user codes (`tea.SetClipboard`), and manual paste-code entry via `textinput.Model` when local loopback redirection is supplemented by out-of-band codes [internal/login/tui.go:180-204]().

Sources: [internal/login/tui.go:23-234]()

---

### 3. Platform-Specific OAuth Integrations

Crush implements tailored OAuth flows across its provider ecosystem:

```mermaid
flowchart TD
    NL2[""Natural Language Space: Platform Specific Integrations""] --> OpenAIInt[""internal/ui/dialog/oauth_openai.go:OAuthOpenAI""]
    NL2 --> CopilotInt[""internal/oauth/copilot/oauth.go:RequestDeviceCode""]
    NL2 --> CopilotPoll[""internal/oauth/copilot/oauth.go:PollForToken""]
    NL2 --> TokenStruct[""internal/oauth/token.go:Token""]
```
**Figure 3**: Natural Language to Code Entity Mapping for OAuth Integrations.
Sources: [internal/ui/dialog/oauth_openai.go:28-87](), [internal/oauth/copilot/oauth.go:35-98](), [internal/oauth/token.go:28-40]()

* **OpenAI / ChatGPT**: Uses `OAuthOpenAI` to initialize browser redirection workflows via `openai.StartBrowserFlow()` [internal/ui/dialog/oauth_openai.go:28-49]().
* **GitHub Copilot**: Implements device code authorization via `copilot.RequestDeviceCode` and `copilot.PollForToken`, falling back to disk token refreshing via `copilot.RefreshTokenFromDisk()` [internal/cmd/login.go:124-136](), [internal/oauth/copilot/oauth.go:35-98]().
* **Charm Hyper & Grok**: Uses standard device grant and authorization code flows returning `oauth.Token` structures.

Sources: [internal/cmd/login.go:124-136](), [internal/ui/dialog/oauth_openai.go:28-87](), [internal/oauth/copilot/oauth.go:35-98]()

---

### 4. Token Storage, Refresh, and Expiry Management

OAuth tokens are represented by `oauth.Token`, containing access tokens, refresh tokens, ID tokens, account IDs (required by ChatGPT backend headers), and absolute expiration epochs (`ExpiresAt`) [internal/oauth/token.go:28-40]().

```go
type Token struct {
	AccessToken  string `json:"access_token"`
	RefreshToken string `json:"refresh_token,omitempty"`
	IDToken      string `json:"id_token,omitempty"`
	AccountID    string `json:"account_id,omitempty"`
	ExpiresIn    int    `json:"expires_in"`
	ExpiresAt    int64  `json:"expires_at"`
	Client    *OAuthClient `json:"client,omitempty"`
}
```
* **Expiration Calculation**: `SetExpiresAt()` determines absolute Unix epochs from `ExpiresIn` or falls back to existing values [internal/oauth/token.go:48-65]().
* **Proactive Refresh**: `IsExpired()` implements a buffer (`max(expires_in/10, minRefreshBuffer)`) where `minRefreshBuffer = 30` seconds to trigger proactive token refreshing before hard expiration [internal/oauth/token.go:11-14](), [internal/oauth/token.go:67-73]().
* **Revocation Detection**: `TokenExchangeError.IsRefreshTokenRevoked()` inspects 401 HTTP statuses or `invalid_grant` OAuth errors to distinguish terminal credential invalidation from transient rate limits [internal/oauth/token.go:80-104]().

Sources: [internal/oauth/token.go:11-104]()

---

### 5. Pinentry and SSH-Askpass Bridging

Crush bridges local terminal authentication prompts for external tools like OpenSSH (`sshaskpass`) and GnuPG (`pinentry`) into its internal pubsub notification and TUI dialog services [internal/sshaskpass/ssh.go:16-51](), [internal/pinentry/prompt_test.go:31-60]().

* **SSH Askpass**: `sshaskpass.ClassifyPrompt()` and `ParsePrompt()` categorize OpenSSH prompt strings into credential kinds (`KindPassword`, `KindConfirm`, `KindTouch`), assigning human-readable dialog titles and helper messages [internal/sshaskpass/ssh.go:16-51]().
* **GnuPG Pinentry**: `pinentry.Runner` coordinates loopback passphrase entry, status file descriptor monitoring (`--status-fd`), retry counting (`maxPassphraseAttempts`), and credential caching [internal/pinentry/gpg_test.go:64-151]().
* **Pubsub Prompt Service**: `pinentry.Prompts` manages active prompt requests over a broker channel, permitting safe asynchronous response injection (`Respond()`) or cancellation (`Cancel()`) [internal/pinentry/prompt_test.go:31-80]().

Sources: [internal/sshaskpass/ssh.go:16-81](), [internal/pinentry/gpg_test.go:64-151](), [internal/pinentry/prompt_test.go:31-158]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [Taskfile.yaml](Taskfile.yaml)
- [internal/ui/AGENTS.md](internal/ui/AGENTS.md)
- [main.go](main.go)

</details>



This page serves as a high-level reference section for contributors covering how to build, test, release, and contribute to the `crush` codebase [AGENTS.md:1-10](). It outlines core developer workflows, build automation scripts, testing frameworks, and release pipelines. Detailed technical specifications for each sub-topic are delegated to dedicated child pages.

Sources: [Taskfile.yaml:1-202](), [AGENTS.md:1-134]()

---

## Prerequisites and Environment Setup

Local development relies on the Go toolchain and `Task` runner [Taskfile.yaml:1-3](). All build and test tasks enforce pure-Go builds and specific garbage collection configurations via environment variables set in `Taskfile.yaml` [Taskfile.yaml:11-13]():

```yaml
CGO_ENABLED: 0
GOEXPERIMENT: greenteagc
```

For complete details on toolchain versions, local task execution, profile targets, and flags, see [Build System](#8.1).

Sources: [Taskfile.yaml:11-13](), [Taskfile.yaml:21-21]()

---

## Task Execution and Build Flow

The `Taskfile.yaml` acts as the single source of truth for developer commands, coordinating tasks like compilation, linting, code generation, and profiling via `main.go` [Taskfile.yaml:1-202](), [main.go:15-26]().

**Development Task Execution Flow**

```mermaid
flowchart TD
    SubCode["Taskfile.yaml"]
    MainGo["main.go"]
    TaskBuild["Taskfile:build"]
    TaskTest["Taskfile:test"]
    TaskLint["Taskfile:lint"]
    TaskSchema["Taskfile:schema"]
    
    SubCode --> TaskBuild
    SubCode --> TaskTest
    SubCode --> TaskLint
    SubCode --> TaskSchema
    MainGo --> TaskBuild
```
Sources: [Taskfile.yaml:15-181](), [main.go:15-26]()

For advanced build configurations, schema generation tasks (`task schema`), hyper provider embedding (`task hyper`), and local profiling via `main.go` (`task dev`), refer to [Build System](#8.1).

Sources: [Taskfile.yaml:145-159](), [main.go:16-23]()

---

## Sub-Topics and Child Pages

### Build System
The build system is managed entirely via `Taskfile.yaml` and standard Go build directives [Taskfile.yaml:1-202](). It supports targets for linting (`task lint`), building (`task build`), running (`task run`), testing (`task test`), code formatting (`task fmt`), profiling (`task dev`), and code generation (`task schema`, `task hyper`, `task sqlc`) [Taskfile.yaml:15-202](). Version strings are dynamically injected via `-ldflags` using `git describe` [Taskfile.yaml:6-7]().

For detailed information on task definitions, `GOEXPERIMENT` flags, `CGO_ENABLED=0` constraints, and Nix flake integration, see [Build System](#8.1).

Sources: [Taskfile.yaml:1-202]()

---

### Release Process
Releases are orchestrated automatically using `goreleaser` driven by GitHub Actions when semver tags (`v*.*.*`) are pushed. The pipeline builds binaries across a multi-architecture matrix, generates SBOMs, applies `cosign` signatures and entitlements, and publishes packages to package managers.

For details on the goreleaser configuration, signing keys, and publication workflow, see [Release Process](#8.2).

Sources: [.goreleaser.yml:1-350](), [.github/workflows/release.yml:1-33]()

---

### CI/CD Workflows
GitHub Actions workflows validate pull requests and maintain repository health. The CI suite includes build matrices across operating systems, automated security scans, schema updates, snapshot builds, nightly releases, and automated labelers.

For a complete breakdown of all workflow definitions and triggers, see [CI/CD Workflows](#8.3).

Sources: [.github/workflows/release.yml:1-33]()

---

### Contributing
Contributions to `crush` require adherence to specific contribution standards [AGENTS.md:1-134](). Contributors must sign the project CLA via comment-based signing tracked in `.github/cla-signatures.json`. Code formatting strictly requires `gofumpt` and linting via `golangci-lint` [Taskfile.yaml:23-28](), [Taskfile.yaml:94-98](). Contributors should also follow the architectural patterns outlined in `AGENTS.md` [AGENTS.md:1-134]().

For guidelines on issue/PR labeling, code style rules, and local test execution, see [Contributing](#8.4).

Sources: [AGENTS.md:1-134](), [Taskfile.yaml:23-28](), [Taskfile.yaml:94-98]()

---

### Testing Infrastructure
Testing patterns within `crush` include golden/testdata fixtures, application and backend test helpers, `agenttest` coordinator fakes, server end-to-end and multi-client tests, benchmarks, and race-detector enabled runs [Taskfile.yaml:82-93](). VCR cassettes in `internal/agent/testdata` can be re-recorded using `task test:record` [Taskfile.yaml:87-93]().

For comprehensive documentation on test helpers and benchmarking targets, see [Testing Infrastructure](#8.5).

Sources: [Taskfile.yaml:82-93]()

---

### Configuration Schema
The JSON schema for `crush.json` is generated directly from the Go `config.Config` struct structure via `crush schema` (invoked through `task schema`) [Taskfile.yaml:145-152](). This ensures editor validation and autocomplete stay synchronized with code changes.

For details on schema generation, the `schema-update` workflow, and `schema.json` artifacts, see [Configuration Schema](#8.6).

Sources: [Taskfile.yaml:145-152]()

---

## Release and CI Pipeline Overview

The following diagram illustrates the relationship between GitHub Actions workflows and release deployment targets defined in configuration.

**Release Pipeline and CI Flow**

```mermaid
flowchart LR
    GitTag["GitTag:v*.*.*"]
    Workflow["ReleaseWorkflow"]
    Goreleaser["GoreleaserConfig"]
    Artifacts["BinariesAndSBOMs"]
    Managers["PackageManagers"]

    GitTag --> Workflow
    Workflow --> Goreleaser
    Goreleaser --> Artifacts
    Artifacts --> Managers
```
Sources: [.github/workflows/release.yml:1-33](), [.goreleaser.yml:1-350]()

---

## License

Crush is distributed under the **Functional Source License, Version 1.1, MIT Future License (`FSL-1.1-MIT`)**.

Sources: [LICENSE.md:1-134](), [.goreleaser.yml:13-13]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc](.envrc)
- [.gitignore](.gitignore)
- [Taskfile.yaml](Taskfile.yaml)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [main.go](main.go)

</details>



## Purpose and Scope

This page covers the local development build system for Crush, managed through [Task](https://taskfile.dev) (`Taskfile.yaml`), along with environment configuration, Nix flakes (`flake.nix`), and release build integrations. For CI/CD automation and GitHub Actions workflows, see page 8.3. For the goreleaser-driven release pipeline, see page 8.2.

Sources: [Taskfile.yaml:1-202](), [flake.nix:1-44]()

## Task Runner Architecture

Crush uses [Task](https://taskfile.dev) (`Taskfile.yaml`) as its build automation tool, providing a clean alternative to Make with cross-platform support. All development operations are defined in the root `Taskfile.yaml`.

### Environment Configuration

The build system configures several environment variables that affect compilation behavior:

| Variable | Value | Scope | Purpose |
|----------|-------|-------|---------|
| `CGO_ENABLED` | `0` | Global | Produces static binaries with no C dependencies across all builds and test runs [Taskfile.yaml:12](). |
| `GOEXPERIMENT` | `greenteagc` | Global | Enables the GreenTea garbage collector experiment [Taskfile.yaml:13](). |
| `GOTOOLCHAIN` | `go1.26.6` | `lint:install` | Pins the Go toolchain version for linter installation [Taskfile.yaml:21](). |

The system also uses dynamic task variables computed at startup:
- `VERSION`: Output of `git describe --long`, injected via `-ldflags` into `internal/version.Version` [Taskfile.yaml:6-7](), [Taskfile.yaml:46]().
- `RACE`: Set to `"1"` when `race.log` exists in the repo root; enables the `-race` flag on `build` and `run` [Taskfile.yaml:8-9]().

Sources: [Taskfile.yaml:5-22]()

**Diagram: Environment Variable and Variable Flow**

```mermaid
graph TB
    subgraph "TaskfileVariables"
        VERSION["VERSION\n(git describe --long)"]
        RACE["RACE\n(race.log exists?)"]
    end

    subgraph "EnvironmentVariables"
        CGO["CGO_ENABLED=0"]
        GOEXP["GOEXPERIMENT=greenteagc"]
        GOTOOL["GOTOOLCHAIN=go1.26.6"]
    end

    subgraph "TasksAndCodeEntities"
        Build["Taskfile.yaml:build"]
        Run["Taskfile.yaml:run"]
        Install["Taskfile.yaml:install"]
        LintInstall["Taskfile.yaml:lint:install"]
        Lint["Taskfile.yaml:lint"]
        VersionVar["internal/version.Version"]
    end

    VERSION -->|"-X internal/version.Version"| Build
    VERSION -->|"-X internal/version.Version"| Install
    RACE -->|"-race flag"| Build
    RACE -->|"2>race.log"| Run
    CGO --> Build
    CGO --> Run
    CGO --> Install
    GOEXP --> Build
    GOEXP --> Run
    GOTOOL --> LintInstall
    GOEXP -.->|"nullified"| Lint
    Build -->|"ldflags inject"| VersionVar
    Install -->|"ldflags inject"| VersionVar
```

Sources: [Taskfile.yaml:5-22](), [Taskfile.yaml:46-48]()

## Core Development Tasks

### Linting

The linting system uses `golangci-lint` with custom configuration and additional checks:

- **`lint:install`**: Installs `golangci-lint` using the specified Go 1.26.6 toolchain [Taskfile.yaml:16-21]().
- **`lint`**: Runs `golangci-lint` with `.golangci.yml` configuration [Taskfile.yaml:23-27](). Explicitly nullifies `GOEXPERIMENT` to avoid GreenTea GC during linting [Taskfile.yaml:29](). Includes `lint:log` as a prerequisite [Taskfile.yaml:26]().
- **`lint:log`**: Custom script check via `./scripts/check_log_capitalization.sh` to enforce that log messages start with capital letters [Taskfile.yaml:31-35]().
- **`lint:fix`**: Runs `golangci-lint` with the `--fix` flag for automatic correction of issues [Taskfile.yaml:36-42]().

Sources: [Taskfile.yaml:16-42]()

### Building and Version Injection

The `build` task compiles the main application binary with version information embedded:

- **`build`**: Output binary `crush` or `crush.exe` [Taskfile.yaml:43-57](). Includes race detector if `RACE=1` [Taskfile.yaml:48](). Injects version via ldflags `-X github.com/charmbracelet/crush/internal/version.Version={{.VERSION}}` [Taskfile.yaml:46](). Tracks source files including `**/*.go`, `go.mod`, agent markdown templates, and Hyper provider schemas [Taskfile.yaml:49-54]().

Sources: [Taskfile.yaml:43-57]()

**Diagram: Build Pipeline and Version Injection**

```mermaid
graph LR
    subgraph "SourceInputs"
        ToGoFiles["**/*.go"]
        ToGoMod["go.mod"]
        ToTemplates["internal/agent/**/*.md"]
        ToHyperJSON["internal/agent/hyper/provider.json"]
    end

    subgraph "BuildVariables"
        ToVersionVar["VERSION\n(git describe --long)"]
        ToRaceVar["RACE\n(race.log present?)"]
    end

    subgraph "CompilationEngine"
        ToLDFLAGS["-ldflags\n-X github.com/charmbracelet/crush/internal/version.Version"]
        ToRaceFlag["-race flag"]
        ToGoBuild["go build -v"]
    end

    subgraph "BuildOutput"
        ToBinary["crush / crush.exe"]
    end

    ToGoFiles --> ToGoBuild
    ToGoMod --> ToGoBuild
    ToTemplates --> ToGoBuild
    ToHyperJSON --> ToGoBuild
    ToVersionVar --> ToLDFLAGS --> ToGoBuild
    ToRaceVar -->|"if set"| ToRaceFlag --> ToGoBuild
    ToGoBuild --> ToBinary
```

Sources: [Taskfile.yaml:43-57]()

### Testing

- **`test`**: Runs all tests with race detection and fail-fast enabled (`go test -race -failfast ./...`) [Taskfile.yaml:82-86]().
- **`test:record`** (alias: `record`): Re-records VCR cassettes for HTTP mocking by removing `internal/agent/testdata` and running agent tests with an extended 1-hour timeout [Taskfile.yaml:87-93]().

Sources: [Taskfile.yaml:82-93]()

### Running

- **`run`**: Builds and executes the binary, forwarding `{{.CLI_ARGS}}`. Redirects stderr to `race.log` if `RACE=1` [Taskfile.yaml:58-63](). Additional variants include `run:catwalk` and `run:onboarding` [Taskfile.yaml:64-81]().

Sources: [Taskfile.yaml:58-81]()

## Code Quality and Formatting

- **`fmt`**: Runs `gofumpt -w .` on all Go files for strict formatting [Taskfile.yaml:94-98]().
- **`fmt:html`**: Formats stats UI static assets via prettier [Taskfile.yaml:99-103]().
- **`modernize`**: Applies Go modernization suggestions using `golang.org/x/tools/go/analysis/passes/modernize` [Taskfile.yaml:104-108]().

Sources: [Taskfile.yaml:94-108]()

## Profiling and Development

### Enabling Profiling

- **`dev`**: Runs the application with profiling enabled via `CRUSH_PROFILE=true` [Taskfile.yaml:109-115]().

In `main.go`, `main()` checks for this environment variable and starts a goroutine serving `pprof` endpoints via `http.ListenAndServe("localhost:6060", nil)` [main.go:15-26]().

### Profiling Tasks

Crush provides tasks to capture different profile types and serve them via a web UI on port `6061`:

| Task | Endpoint | Description |
|------|----------|-------------|
| `profile:cpu` | `/debug/pprof/profile?seconds=10` | 10-second CPU profile [Taskfile.yaml:130-134](). |
| `profile:heap` | `/debug/pprof/heap` | Current heap memory profile [Taskfile.yaml:135-139](). |
| `profile:allocs` | `/debug/pprof/allocs` | Memory allocations profile [Taskfile.yaml:140-144](). |

Sources: [main.go:15-26](), [Taskfile.yaml:130-144]()

**Diagram: Profiling Workflow**

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant TaskDev as "Taskfile.yaml:dev"
    participant MainGo as "main.go: main()"
    participant PProf as "net/http/pprof\nlocalhost:6060"
    participant Viewer as "go tool pprof\nlocalhost:6061"

    Dev->>TaskDev: "task dev"
    TaskDev->>TaskDev: "CRUSH_PROFILE=true"
    TaskDev->>MainGo: "go run ."
    MainGo->>MainGo: "os.Getenv(\"CRUSH_PROFILE\") != \"\""
    MainGo->>PProf: "http.ListenAndServe(\"localhost:6060\")"
    PProf-->>Dev: "Serving pprof at localhost:6060"

    Note over Dev,Viewer: "Application is running with profiling enabled"

    Dev->>TaskDev: "task profile:cpu"
    TaskDev->>PProf: "GET /debug/pprof/profile?seconds=10"
    PProf-->>TaskDev: "Profile data"
    TaskDev->>Viewer: "go tool pprof -http :6061"
    Viewer-->>Dev: "Interactive profile view in browser"
```

Sources: [main.go:15-26](), [Taskfile.yaml:130-144]()

## Advanced Tasks

- **`schema`**: Generates the JSON schema for configuration by executing `go run main.go schema > schema.json` [Taskfile.yaml:145-152]().
- **`hyper`**: Updates embedded Hyper provider definitions via `go generate ./internal/agent/hyper/...` [Taskfile.yaml:153-159]().
- **`sqlc`**: Generates Go code from SQL queries using `sqlc generate` [Taskfile.yaml:199-202]().
- **`release`**: Validates branch preconditions (`main`), git cleanliness, and CI workflow success before tagging and pushing semantic versions via `svu` [Taskfile.yaml:160-181]().
- **`deps`**: Updates Fantasy and Catwalk direct dependencies bypassing proxy caches [Taskfile.yaml:187-198]().

Sources: [Taskfile.yaml:145-202]()

## Nix Flake and Environment

Crush provides a reproducible development environment via `flake.nix`, `flake.lock`, and `.envrc`.

### Flake Configuration (`flake.nix`)
The flake defines `devShells.default` containing:
- Go toolchain (`go_1_27`) [flake.nix:21]().
- Language server (`gopls`), linter (`golangci-lint`), formatter (`gofumpt`), task runner (`go-task`), and debugger (`delve`) [flake.nix:24-28]().
- Utilities such as `git`, `gh`, `svu`, and `sqlc` [flake.nix:31-34]().
- Shell hook exporting `CGO_ENABLED=0` [flake.nix:37-40]().

### Direnv Integration (`.envrc`)
The repository includes `.envrc` which integrates with `direnv` to automatically load the Nix flake environment upon entering the project directory [._envrc:1-2]().

Sources: [flake.nix:1-44](), [flake.lock:1-61](), [.envrc:1]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/entitlements.plist](.github/entitlements.plist)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/schema-update.yml](.github/workflows/schema-update.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [.github/workflows/snapshot.yml](.github/workflows/snapshot.yml)
- [.goreleaser.yml](.goreleaser.yml)
- [CLA.md](CLA.md)
- [LICENSE.md](LICENSE.md)

</details>



## Purpose and Scope

This document describes the technical release process for Crush, detailing version tagging, multi-platform compilation matrices, static code analysis, code signing, entitlements, SBOM generation, metadata verification via Packslip, and distribution across multiple package managers. The entire pipeline is orchestrated via GitHub Actions workflows and driven by GoReleaser Pro.

For information about the continuous integration workflows that execute on every pull request and push (such as security auditing and schema generation), see **8.3 CI/CD Workflows**. For local development compilation tasks, see **8.1 Build System**.

Sources: [[.github/workflows/release.yml:1-34]](), [.goreleaser.yml:1-204]()

---

## Release Trigger and GitHub Actions Workflow

Releases are automatically triggered when a Git tag matching the semantic version pattern `v*.*.*` is pushed to the repository [[.github/workflows/release.yml:5-9]](.github/workflows/release.yml). The GitHub Actions workflow defined in `.github/workflows/release.yml` handles execution under concurrency controls that cancel in-progress redundant builds [[.github/workflows/release.yml:13-16]](.github/workflows/release.yml).

The workflow executes on high-performance runners (`blacksmith-16vcpu-ubuntu-2404`), provisioning Go `1.27.1`, `cosign`, `syft`, `nix`, QEMU, Docker buildx, and Node.js for npm registry authentication [[.github/workflows/release.yml:20-65]](.github/workflows/release.yml).

### Workflow Execution Flow

```mermaid
graph TD
    TagPush["Git Tag Push v*.*.* [.github/workflows/release.yml:5-9]"] --> ReleaseJob["Job: release [.github/workflows/release.yml:18-97]"]
    ReleaseJob --> GoReleaserRun["GoReleaser Pro Execution [.github/workflows/release.yml:75-80]"]
    GoReleaserRun --> UploadArtifact["Upload dist Artifact [.github/workflows/release.yml:99-106]"]
    UploadArtifact --> PackslipJob["Job: packslip [.github/workflows/release.yml:109-147]"]
    PackslipJob --> PublishPackslip["Job: publish-packslip [.github/workflows/release.yml:148-167]"]
```
Sources: [[.github/workflows/release.yml:5-167]]()

---

## GoReleaser Configuration and Project Metadata

The core release specification resides in `.goreleaser.yml`, utilizing GoReleaser v2 schema specifications [[.goreleaser.yml:1-3]](.goreleaser.yml).

### Project Metadata Table

| Field | Configuration Value | `.goreleaser.yml` Key / File Citation |
|-------|---------------------|---------------------------------------|
| Project Name | `crush` | `project_name` [[.goreleaser.yml:5]](.goreleaser.yml) |
| License | `FSL-1.1-MIT` | `metadata.license` [[.goreleaser.yml:21]](.goreleaser.yml) |
| Homepage | `https://charm.sh/crush` | `metadata.homepage` [[.goreleaser.yml:22]](.goreleaser.yml) |
| Description | Terminal-based AI assistant | `metadata.description` [[.goreleaser.yml:23-24]](.goreleaser.yml) |
| Maintainers | `kujtimiihoxha`, `caarlos0` | `metadata.maintainers` [[.goreleaser.yml:25-27]](.goreleaser.yml) |

The license enforces the Functional Source License 1.1 with an MIT future license grant effective two years post-release [LICENSE.md:1-110](), restricting commercial competing uses during the initial period.

Sources: [[.goreleaser.yml:1-28]](), [LICENSE.md:1-110]()

---

## Pre-Release Preparation and Artifact Generation

Before compiling binaries across architectures, the `before.hooks` block in `.goreleaser.yml` ensures dependencies are tidied and dynamic CLI assets (shell completion scripts and gzipped manual pages) are generated by invoking the freshly built binary [[.goreleaser.yml:37-48]](.goreleaser.yml).

### Hook Generation Sequence

```mermaid
graph TB
    subgraph "before.hooks [.goreleaser.yml:37-48]"
        ModTidy["go mod tidy [.goreleaser.yml:39]"]
        CleanDirs["rm/mkdir completions & manpages [.goreleaser.yml:40-43]"]
        GenBash["go run . completion bash > crush.bash [.goreleaser.yml:44]"]
        GenZsh["go run . completion zsh > crush.zsh [.goreleaser.yml:45]"]
        GenFish["go run . completion fish > crush.fish [.goreleaser.yml:46]"]
        GenMan["go run . man | gzip > crush.1.gz [.goreleaser.yml:47]"]
    end

    ModTidy --> CleanDirs
    CleanDirs --> GenBash
    GenBash --> GenZsh
    GenZsh --> GenFish
    GenFish --> GenMan
```
Sources: [[.goreleaser.yml:37-48]]()

---

## Multi-Platform Build Matrix and Link-Time Flags

The `builds` configuration compiles static binaries for diverse target operating systems and instruction set architectures [[.goreleaser.yml:52-84]](.goreleaser.yml).

### Build Matrix Table

| Target OS | Supported Architectures | Exclusions / Notes |
|---|---|---|
| Linux | `amd64`, `arm64`, `386`, `arm` (v7) | Full support [[.goreleaser.yml:56-68]](.goreleaser.yml) |
| Darwin (macOS) | `amd64`, `arm64` | Signed & notarized [[.goreleaser.yml:58]](.goreleaser.yml) |
| Windows | `amd64`, `arm64`, `386` | Zip archives, `arm` excluded [[.goreleaser.yml:59,78-79]](.goreleaser.yml) |
| FreeBSD | `amd64`, `arm64`, `386`, `arm` (v7) | Standard Go target [[.goreleaser.yml:60]](.goreleaser.yml) |
| OpenBSD | `amd64`, `arm64`, `386`, `arm` (v7) | Standard Go target [[.goreleaser.yml:61]](.goreleaser.yml) |
| NetBSD | `amd64`, `arm64`, `386`, `arm` (v7) | Standard Go target [[.goreleaser.yml:62]](.goreleaser.yml) |
| Android | `arm64` | Termux support; `amd64`/`386`/`arm` excluded [[.goreleaser.yml:63-79]](.goreleaser.yml) |

### Compilation Parameters

* **`CGO_ENABLED=0`**: Ensures completely static binary compilation without dynamic libc dependencies [[.goreleaser.yml:54]](.goreleaser.yml).
* **`GOEXPERIMENT=greenteagc`**: Enables the experimental Green Tea garbage collector runtime optimizations [[.goreleaser.yml:55]](.goreleaser.yml).
* **`ldflags`**: `-s -w -X github.com/charmbracelet/crush/internal/version.Version={{.Version}}` strips symbol tables and DWARF debugging data while injecting the semantic version string [[.goreleaser.yml:80-81]](.goreleaser.yml).
* **`flags`**: `-trimpath` removes absolute file system paths from compiled binaries to ensure reproducible builds [[.goreleaser.yml:82-83]](.goreleaser.yml).

Sources: [[.goreleaser.yml:52-84]]()

---

## Code Signing, Entitlements, and Notarization

macOS binaries require strict code signing and Apple notarization to execute without triggering Gatekeeper warnings.

### Code Signing and Entitlements Mapping

```mermaid
graph LR
    P12["Env: MACOS_SIGN_P12 [.github/workflows/release.yml:93]"] --> NotarizeBlock["GoReleaser notarize block [.goreleaser.yml:7-17]"]
    Password["Env: MACOS_SIGN_PASSWORD [.github/workflows/release.yml:94]"] --> NotarizeBlock
    EntitlementsFile["File: .github/entitlements.plist [.github/entitlements.plist:1-8]"] --> NotarizeBlock
    NotaryKeys["Env: MACOS_NOTARY_KEY_* [.github/workflows/release.yml:96-98]"] --> NotarizeBlock
    NotarizeBlock --> NotarizedApp["Notarized macOS Binary Artifact"]
```
Sources: [[.goreleaser.yml:7-17]](), [[.github/workflows/release.yml:93-98]](), [[.github/entitlements.plist:1-8]]()

The entitlement configuration file `.github/entitlements.plist` explicitly enables unsigned executable memory allowances (`com.apple.security.cs.allow-unsigned-executable-memory`), which are required by Go's runtime dynamic code generation structures on Apple Silicon [[.github/entitlements.plist:1-8]](.github/entitlements.plist).

Sources: [[.github/entitlements.plist:1-8]](), [[.goreleaser.yml:7-18]]()

---

## Distribution Channels and Package Managers

Archives are structured with wrapper directories containing the binary, README, LICENSE, manual pages, and shell completion scripts [[.goreleaser.yml:85-99]](.goreleaser.yml). Windows distributions override the default archive format to `.zip` [[.goreleaser.yml:100-103]](.goreleaser.yml).

### Publisher Integrations

* **Homebrew (`brews`)**: Publishes formula updates automatically to the `charmbracelet/homebrew-tap` repository, invoking custom installation steps for man pages and completions [[.goreleaser.yml:194-204]](.goreleaser.yml).
* **Arch User Repository (`aur_sources` / `aurs`)**: Manages both source-based building (`aur_sources`) and precompiled binary redistribution (`aurs`) targeting `ssh://aur@aur.archlinux.org/crush.git` and `crush-bin.git` [[.goreleaser.yml:107-188]](.goreleaser.yml).
* **Gemfury (`furies`)**: Uploads packages to Gemfury using `FURY_TOKEN` credentials for alternative package repository consumers [[.goreleaser.yml:189-193]](.goreleaser.yml).

Sources: [[.goreleaser.yml:85-204]]()

---

## Post-Release Metadata Signing and Packslip

Following successful publication by GoReleaser, the `packslip` workflow job downloads the generated artifact directory and signs the release metadata using `jdx/packslip` integrated with Sigstore OIDC keyless signing [[.github/workflows/release.yml:109-147]](.github/workflows/release.yml). The resulting Sigstore signature bundle (`packslip.sigstore.json`) is uploaded directly to the GitHub release via the `publish-packslip` job [[.github/workflows/release.yml:148-167]](.github/workflows/release.yml).

Sources: [[.github/workflows/release.yml:109-167]]()

---

## Snapshot and Nightly Release Pipelines

In addition to official semantic version tags, automated pipelines handle continuous deployment channels:

* **Snapshot Builds (`.github/workflows/snapshot.yml`)**: Triggered on pushes to `main`, executing `goreleaser build --snapshot --clean` with version templates resolving to `0.0.0-{{ .Timestamp }}` [[.github/workflows/snapshot.yml:1-45]](.github/workflows/snapshot.yml).
* **Nightly Releases (`.github/workflows/nightly.yml`)**: Scheduled via cron at midnight UTC, checking commit uniqueness before running `goreleaser release --clean --nightly` to maintain a rolling pre-release stream (`{{ incminor .Version }}-nightly`) [[.goreleaser.yml:29-33]](.goreleaser.yml), [[.github/workflows/nightly.yml:1-68]](.github/workflows/nightly.yml).

Sources: [[.goreleaser.yml:29-33]](), [[.github/workflows/nightly.yml:1-68]](), [[.github/workflows/snapshot.yml:1-45]]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/entitlements.plist](.github/entitlements.plist)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/schema-update.yml](.github/workflows/schema-update.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [.github/workflows/snapshot.yml](.github/workflows/snapshot.yml)
- [.golangci.yml](.golangci.yml)
- [.goreleaser.yml](.goreleaser.yml)
- [CLA.md](CLA.md)
- [LICENSE.md](LICENSE.md)
- [internal/agent/tools/diagnostics.go](internal/agent/tools/diagnostics.go)
- [internal/agent/tools/fetch.md.tpl](internal/agent/tools/fetch.md.tpl)
- [internal/agent/tools/references.go](internal/agent/tools/references.go)
- [internal/agent/tools/search.go](internal/agent/tools/search.go)
- [internal/agent/tools/search_test.go](internal/agent/tools/search_test.go)
- [internal/agent/tools/testdata/ddg_anomaly_202.html](internal/agent/tools/testdata/ddg_anomaly_202.html)
- [internal/agent/tools/web_fetch.go](internal/agent/tools/web_fetch.go)
- [internal/agent/tools/web_fetch.md.tpl](internal/agent/tools/web_fetch.md.tpl)
- [internal/agent/tools/web_search.go](internal/agent/tools/web_search.go)
- [internal/shell/coreutils_exec.go](internal/shell/coreutils_exec.go)
- [internal/shell/coreutils_exec_stub.go](internal/shell/coreutils_exec_stub.go)
- [internal/ui/notification/native_beeep.go](internal/ui/notification/native_beeep.go)
- [internal/ui/notification/native_stub.go](internal/ui/notification/native_stub.go)

</details>



This page documents the GitHub Actions workflows, linting setups, release configurations, and dependency management policies used in the `crush` repository (`https://github.com/charmbracelet/crush`) to automate testing, security analysis, schema generation, packaging, and contribution tracking.

## Workflow Overview

The CI/CD pipeline consists of specialized workflows triggered by code pushes, pull requests, scheduled cron jobs, and manual dispatches.

| Workflow File | Trigger | Purpose |
| :--- | :--- | :--- |
| `[ .github/workflows/build.yml ]()` | `push`, `pull_request` | Cross-platform matrix testing across Ubuntu, macOS, and Windows. |
| `[ .github/workflows/lint.yml ]()` | `push`, `pull_request` | Static analysis across a multi-OS matrix via `golangci-lint` `[ .github/workflows/lint.yml:1-17 ]()`. |
| `[ .github/workflows/security.yml ]()` | `push`, `pull_request`, `schedule` | Comprehensive vulnerability scanning (CodeQL, Grype, govulncheck, dependency review) `[ .github/workflows/security.yml:1-9 ]()`. |
| `[ .github/workflows/schema-update.yml ]()` | `push` (main), `workflow_dispatch` | Auto-generates `schema.json` and provider bindings, committing changes back `[ .github/workflows/schema-update.yml:1-10 ]()`. |
| `[ .github/workflows/snapshot.yml ]()` | `push` (main) | Builds development snapshots using GoReleaser Pro on high-performance runners `[ .github/workflows/snapshot.yml:1-18 ]()`. |
| `[ .github/workflows/nightly.yml ]()` | `schedule`, `workflow_dispatch` | Triggers a nightly release if new commits are present `[ .github/workflows/nightly.yml:1-7 ]()`. |
| `[ .github/workflows/release.yml ]()` | tag push (`v*.*.*`) | Production GoReleaser build, code signing, SBOM generation, and publishing `[ .github/workflows/release.yml:1-9 ]()`. |
| `[ .github/workflows/cla.yml ]()` | `issue_comment`, `pull_request_target` | Validates Contributor License Agreements against `.github/cla-signatures.json` `[ .github/workflows/cla.yml:1-8 ]()`. |
| `[ .github/labeler.yml ]()` | `issues`, `pull_request_target` | Auto-labels issues and PRs using regex patterns `[ .github/labeler.yml:1-82 ]()`. |
| `[ .github/dependabot.yml ]()` | `schedule` (monthly) | Automates dependency updates for Go modules and GitHub Actions `[ .github/dependabot.yml:1-38 ]()`. |

Sources: `[ .github/workflows/build.yml:1-31 ]()`, `[ .github/workflows/lint.yml:1-31 ]()`, `[ .github/workflows/security.yml:1-93 ]()`, `[ .github/workflows/schema-update.yml:1-33 ]()`, `[ .github/workflows/snapshot.yml:1-33 ]()`, `[ .github/workflows/nightly.yml:1-69 ]()`, `[ .github/workflows/release.yml:1-158 ]()`, `[ .github/workflows/cla.yml:1-37 ]()`, `[ .github/labeler.yml:1-82 ]()`, `[ .github/dependabot.yml:1-38 ]()`

---

## Build and Matrix Testing

The primary CI validation gate is defined in `[ .github/workflows/build.yml ]()`. It executes concurrently across Ubuntu, macOS, and Windows to catch platform-specific regressions.

Title: "Build Matrix Execution Pipeline"
```mermaid
graph TD
    Trigger["PushOrPullRequest"] --> Matrix["MatrixJob:build"]
    subgraph "Code Entity Space [.github/workflows/build.yml]"
        Matrix --> Ubuntu["os: ubuntu-latest"]
        Matrix --> MacOS["os: macos-latest"]
        Matrix --> Windows["os: windows-latest"]
        Ubuntu --> Checkout["actions/checkout@v7"]
        MacOS --> Checkout
        Windows --> Checkout
        Checkout --> SetupGo["actions/setup-go@v7"]
        SetupGo --> Tidy["go mod tidy"]
        Tidy --> Diff["git diff --exit-code"]
        Diff --> Build["go build -race ./..."]
        Build --> Test["go test -race -failfast ./..."]
    end
    Test --> Status["WorkflowStatus"]
```

### Implementation Details
- **Race Detector:** Both `go build` and `go test` enforce the `-race` flag to detect concurrent data access anomalies across background workers and services `[ .github/workflows/build.yml:29-30 ]()`.
- **Dependency Integrity:** Runs `go mod tidy` and verifies that `go.mod` and `go.sum` remain unmodified via `git diff --exit-code` `[ .github/workflows/build.yml:27-28 ]()`.
- **Fail-Fast Behavior:** Uses `-failfast` in the test suite to abort test execution immediately upon encountering the first failure `[ .github/workflows/build.yml:30 ]()`.
- **Concurrency Grouping:** Automatically cancels redundant in-progress runs for the same pull request or branch using a dynamic concurrency group key `[ .github/workflows/build.yml:10-12 ]()`.

Sources: `[ .github/workflows/build.yml:1-31 ]()`

---

## Linting Workflows

Static analysis and formatting checks are executed across operating systems via `[ .github/workflows/lint.yml ]()`.

### Implementation Details
- **OS Matrix:** Runs `golangci-lint` across `ubuntu-latest`, `macos-latest`, and `windows-latest` `[ .github/workflows/lint.yml:14-17 ]()`.
- **Line Ending Normalization:** On Windows runners, Git line-ending conversion is explicitly set to `git config --global core.autocrlf input` to prevent spurious formatting violations caused by CRLF conversions `[ .github/workflows/lint.yml:19-21 ]()`.
- **GolangCI-Lint Integration:** Uses `golangci/golangci-lint-action` (v9.3.0) with configuration file `.golangci.yml`, a 10-minute timeout, and linter version `v2.13.1` `[ .github/workflows/lint.yml:26-30 ]()`.

Sources: `[ .github/workflows/lint.yml:1-31 ]()`

---

## Security Scanning

The `[ .github/workflows/security.yml ]()` workflow establishes a multi-tier vulnerability inspection pipeline.

### Scanners and Analysis Jobs
1. **CodeQL Analysis:** Scans Go source code and GitHub Actions workflows using language matrices (`go`, `actions`) and uploads SARIF reports to GitHub Security `[ .github/workflows/security.yml:18-38 ]()`.
2. **Grype Container and Filesystem Scan:** Invokes `anchore/scan-action` to inspect the project root, failing builds on `critical` vulnerabilities and uploading SARIF results `[ .github/workflows/security.yml:39-58 ]()`.
3. **Go Vulnerability Check (`govulncheck`):** Installs `golang.org/x/vuln/cmd/govulncheck` to analyze dependencies against known vulnerabilities relevant to reachable call paths, generating a SARIF report `[ .github/workflows/security.yml:59-79 ]()`.
4. **Dependency Review:** Executes on pull requests to block introduction of unapproved licenses or vulnerable dependencies (`fail-on-severity: critical`), permitting standard open-source licenses such as `MIT`, `Apache-2.0`, `BSD-2-Clause`, `BSD-3-Clause`, `ISC`, and `MPL-2.0` `[ .github/workflows/security.yml:80-92 ]()`.

Sources: `[ .github/workflows/security.yml:1-93 ]()`

---

## Automated Schema and Artifact Updates

The `[ .github/workflows/schema-update.yml ]()` workflow keeps configuration schemas synchronized with Go struct definitions.

Title: "Schema Generation Data Flow"
```mermaid
sequenceDiagram
    participant GH as "GitHubActions [.github/workflows/schema-update.yml]"
    participant Config as "internal/config/Config"
    participant CLI as "go run . schema"
    participant Repo as "Repository main branch"

    GH->>Config: "Trigger on push to internal/config/** or internal/agent/hyper/**"
    GH->>CLI: "Execute schema generation"
    Note over CLI: "Reflects struct definitions to schema.json"
    CLI-->>GH: "Updated schema.json"
    GH->>GH: "go generate ./internal/agent/hyper/..."
    GH->>Repo: "stefanzweifel/git-auto-commit-action"
```

### Implementation Details
- **Triggers:** Automatically runs on pushes to `main` affecting `internal/config/**` or `internal/agent/hyper/**`, or via manual `workflow_dispatch` `[ .github/workflows/schema-update.yml:4-9 ]()`.
- **Schema Reflection:** Executes `go run . schema > ./schema.json` to regenerate JSON validation schemas from configuration structs `[ .github/workflows/schema-update.yml:24 ]()`.
- **Hyper Codegen:** Runs `go generate ./internal/agent/hyper/...` to update provider definitions `[ .github/workflows/schema-update.yml:25 ]()`.
- **Automated Commit:** Pushes updates back to `main` using `stefanzweifel/git-auto-commit-action` under the `Charm` bot identity `[ .github/workflows/schema-update.yml:26-32 ]()`.

Sources: `[ .github/workflows/schema-update.yml:1-33 ]()`

---

## Release, Snapshot, and Nightly Workflows

Releases and snapshots are managed using GoReleaser Pro configured in `[ .goreleaser.yml ]()` and driven by GitHub Actions workflows.

### Snapshot Builds
- **Workflow:** `[ .github/workflows/snapshot.yml ]()` runs on every push to `main` `[ .github/workflows/snapshot.yml:1-6 ]()`.
- **Execution:** Uses `goreleaser-pro` with `version: "nightly"` and arguments `build --snapshot --clean` on high-performance runners (`blacksmith-8vcpu-ubuntu-2404`) to test compilation across all target platforms `[ .github/workflows/snapshot.yml:16-30 ]()`.

### Nightly Releases
- **Workflow:** `[ .github/workflows/nightly.yml ]()` runs daily at midnight or via manual dispatch `[ .github/workflows/nightly.yml:1-7 ]()`.
- **Check Job:** Verifies via `gh run list` whether `HEAD` has already been built successfully to prevent duplicate releases `[ .github/workflows/nightly.yml:12-31 ]()`.
- **Release Execution:** Uses `goreleaser-pro` with `--release --clean --nightly` to publish nightly builds with SBOMs and cosign signing `[ .github/workflows/nightly.yml:33-59 ]()`.

### Production Releases
- **Workflow:** `[ .github/workflows/release.yml ]()` triggers on semantic version tags (`v*.*.*`) `[ .github/workflows/release.yml:1-9 ]()`.
- **Environment & Signing:** Configures Go 1.27.1, Sigstore `cosign`, Nix, Syft (for SBOMs), QEMU, Docker buildx, and authenticates against `ghcr.io` and Docker Hub `[ .github/workflows/release.yml:34-57 ]()`.
- **GoReleaser Pro:** Executes `release --clean` with enterprise environment tokens (`GORELEASER_KEY`, `AUR_KEY`, `FURY_TOKEN`, macOS signing P12 certificates, and notarization keys) `[ .github/workflows/release.yml:66-89 ]()`.
- **Packslip Signing:** The secondary `packslip` job signs release metadata and uploads `packslip.sigstore.json` to the GitHub release `[ .github/workflows/release.yml:100-158 ]()`.

Sources: `[ .goreleaser.yml:1-392 ]()`, `[ .github/workflows/snapshot.yml:1-33 ]()`, `[ .github/workflows/nightly.yml:1-69 ]()`, `[ .github/workflows/release.yml:1-158 ]()`

---

## Contribution Management

### CLA Assistant
The `[ .github/workflows/cla.yml ]()` workflow automates Contributor License Agreement validation on pull request events and issue comments `[ .github/workflows/cla.yml:1-8 ]()`. Signatures are logged in `.github/cla-signatures.json` `[ .github/workflows/cla.yml:29 ]()`. Bots and designated maintainers (`charmcli`, `charmcrush`, `dependabot[bot]`, `Copilot`) are allowlisted `[ .github/workflows/cla.yml:32 ]()`.

### Labeler
The `[ .github/labeler.yml ]()` configuration automatically categorizes issues and pull requests based on path and title regex patterns:
- **Functional Areas:** Matches paths/titles such as `/lsp/i`, `/mcp/i`, `/shell/i`, `/permission/i` to assign labels like `area: lsp`, `area: mcp`, `area: shell`, and `area: permissions` `[ .github/labeler.yml:4-35 ]()`.
- **LLM Providers:** Maps patterns like `/(openai|gpt)/i`, `/(anthropic|claude)/i`, and `/copilot/i` to provider-specific labels `[ .github/labeler.yml:46-79 ]()`.
- **Operating Systems:** Assigns `os: linux`, `os: macos`, or `os: windows` based on OS mentions `[ .github/labeler.yml:36-43 ]()`.

Sources: `[ .github/workflows/cla.yml:1-37 ]()`, `[ .github/labeler.yml:1-82 ]()`

---

## Dependabot Configuration

Dependabot automates dependency maintenance as defined in `[ .github/dependabot.yml ]()`:
- **Ecosystems:** Monitors `gomod` and `github-actions` on a monthly schedule `[ .github/dependabot.yml:4, 25 ]()`.
- **Grouping:** Groups all package updates into a single PR per ecosystem using the `*` pattern `[ .github/dependabot.yml:13-16, 35-38 ]()`.
- **Ignores:** Excludes unstable pre-releases (such as `v2.0.0-beta1`) for `github.com/charmbracelet/bubbletea/v2` and `github.com/charmbracelet/lipgloss/v2` `[ .github/dependabot.yml:17-24 ]()`.

Sources: `[ .github/dependabot.yml:1-38 ]()`

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/cla-signatures.json](.github/cla-signatures.json)
- [.github/labeler.yml](.github/labeler.yml)
- [AGENTS.md](AGENTS.md)
- [internal/ui/AGENTS.md](internal/ui/AGENTS.md)

</details>



## Purpose and Scope

This page documents the contribution workflow for `crush`, covering the Contributor License Agreement (CLA) requirement, automated labeling via GitHub Actions, code style standards (`gofumpt`, `golangci-lint`), architectural conventions specified in `AGENTS.md` [AGENTS.md:1-12]() and `internal/ui/AGENTS.md` [internal/ui/AGENTS.md:1-20](), and local testing procedures. For details on the CI/CD pipeline, see [8.3](); for build tasks, see [8.1](); for releases, see [8.2]().

---

## Contributor License Agreement

All contributors must sign a Contributor License Agreement (CLA) before pull requests can be merged. The legal text resides in `CLA.md` [CLA.md:1-10](). Automation is handled via the CLA Assistant GitHub Action configured in `.github/workflows/cla.yml` and tracked in the signed ledger file `.github/cla-signatures.json` [.github/cla-signatures.json:1-10]().

### CLA Workflow

```mermaid
sequenceDiagram
    participant "Contributor" as C
    participant "PullRequest" as PR
    participant "CLAAssistantAction" as A
    participant "cla-signatures.json" as S

    C->>PR: "SubmitPullRequest"
    A->>PR: "CheckSignedContributorsList"
    PR-->>C: "RequestCLASignature"
    C->>PR: "CommentSignPhrase"
    A->>S: "AppendToSignedContributors"
    A->>PR: "UpdateCheckStatus"
```

Sources: [.github/workflows/cla.yml](), [.github/cla-signatures.json:1-10](), [CLA.md:1-18]()

### Signing Process

1. Open a pull request targeting `charmbracelet/crush`.
2. The automation workflow verifies your GitHub handle against the `signedContributors` array in [.github/cla-signatures.json:2-10]().
3. If unsigned, the status check fails and a prompt is posted [.github/workflows/cla.yml:1-35]().
4. Post the exact sign phrase as a comment:
   ```
   I have read the Contributor License Agreement (CLA) and hereby sign the CLA.
   ```
5. The CLA Assistant records your signature in [.github/cla-signatures.json:2-10]().

Sources: [.github/workflows/cla.yml](), [.github/cla-signatures.json:1-10](), [CLA.md:1-18]()

---

## Issue and PR Labeling

Incoming issues and pull requests are automatically labeled based on title regex matching via `.github/labeler.yml` [.github/labeler.yml:1-81]().

### Label Taxonomy

| Label | Trigger Pattern (Regex) |
| :--- | :--- |
| `area: ci` | `/^ci: /i` [.github/labeler.yml:4-5]() |
| `area: crush run` | `/crush run/i`, `/headless/i`, `/non-interactive/i` [.github/labeler.yml:6-9]() |
| `area: diff` | `/diff/i` [.github/labeler.yml:10-11]() |
| `area: docs` | `/(docs\|documentation\|readme)/i` [.github/labeler.yml:12-13]() |
| `area: lsp` | `/lsp/i` [.github/labeler.yml:16-17]() |
| `area: mcp` | `/mcp/i` [.github/labeler.yml:18-19]() |
| `area: mouse` | `/(mouse\|scroll)/i` [.github/labeler.yml:20-21]() |
| `area: onboarding` | `/(onboarding)/i` [.github/labeler.yml:22-23]() |
| `area: permissions` | `/permission/i` [.github/labeler.yml:24-25]() |
| `area: releasing` | `/(release\|releasing\|aur\|brew\|nix\|npm\|scoop\|termux\|winget)/i` [.github/labeler.yml:26-27]() |
| `area: session` | `/session/i` [.github/labeler.yml:28-29]() |
| `area: shell` | `/shell/i` [.github/labeler.yml:30-31]() |
| `area: themes` | `/theme/i` [.github/labeler.yml:32-33]() |
| `area: tools` | `/tool/i` [.github/labeler.yml:34-35]() |
| `os: linux` | `/(linux\|fedora\|debian\|ubuntu)/i` [.github/labeler.yml:38-39]() |
| `os: macos` | `/(macos\|osx\|darwin)/i` [.github/labeler.yml:40-41]() |
| `os: windows` | `/(windows\|win10\|win11\|win32\|wsl\|scoop\|winget)/i` [.github/labeler.yml:42-43]() |
| `panic / crash` | `/(panic\|crash\|segfault)/i` [.github/labeler.yml:44-45]() |
| `provider: anthropic claude` | `/(anthropic\|claude)/i` [.github/labeler.yml:46-47]() |
| `provider: openai chatgpt` | `/(openai\|gpt)/i` [.github/labeler.yml:68-69]() |
| `provider: ollama` | `/llama/i` [.github/labeler.yml:66-67]() |

Sources: [.github/labeler.yml:1-81]()

---

## Code Style and Conventions

Crush enforces strict code standards via `gofumpt`, `golangci-lint`, and architectural rules documented in `AGENTS.md` [AGENTS.md:118-132]() and `internal/ui/AGENTS.md` [internal/ui/AGENTS.md:1-19]().

### Style Guidelines
* **Formatting**: Use `gofumpt` (stricter than `gofmt`) via `task fmt` or `gofumpt -w .` [AGENTS.md:113]().
* **Linting**: Run `golangci-lint` fixes via `task lint:fix` [AGENTS.md:112]().
* **Error Handling**: Return errors explicitly and wrap them using `fmt.Errorf` [AGENTS.md:128-129]().
* **Context**: Always pass `context.Context` as the first parameter for operations [AGENTS.md:130-131]().
* **TUI State**: Never perform I/O or expensive work inside `Update`; always use a `tea.Cmd` [internal/ui/AGENTS.md:9](). Never change model state inside a command; use messages instead [internal/ui/AGENTS.md:10-11]().

Sources: [AGENTS.md:118-132](), [internal/ui/AGENTS.md:1-19]()

---

## Building and Testing Locally

Contributors can execute test suites and build binaries locally matching CI specifications.

### Running Tests
Run tests with the race detector enabled to catch concurrency bugs in agent loops and TUI message handlers [AGENTS.md:105-106]():
```sh
go test -race -failfast ./...
```

### Schema Generation
When modifying configuration structs in `internal/config`, regenerate the JSON schema artifact:
```sh
go run . schema > ./schema.json
```

Sources: [AGENTS.md:102-117](), [.github/workflows/schema-update.yml:1-30]()

---

## Contribution Lifecycle Mapping

**Natural Language to Code Space Mapping: Contribution Mechanics**

```mermaid
flowchart TD
    PullRequestEvent["PullRequestEvent"]
    labelerYml["labeler.yml_github/issue-labeler"]
    claYml["cla.yml_CLAAssistantAction"]
    claSignaturesJson["cla-signatures.json_signedContributors"]
    golangciLint["golangci-lint_gofumpt"]
    goTestRace["goTestRace_goTestRun"]
    PullRequestMerged["PullRequestMerged"]

    PullRequestEvent --> labelerYml
    PullRequestEvent --> claYml
    claYml -->|"VerifyUser"| claSignaturesJson
    PullRequestEvent --> golangciLint
    PullRequestEvent --> goTestRace
    labelerYml -->|"ApplyLabels"| PullRequestMerged
    claSignaturesJson -->|"StatusPass"| PullRequestMerged
    golangciLint -->|"LintPass"| PullRequestMerged
    goTestRace -->|"TestsPass"| PullRequestMerged
```

Sources: [.github/workflows/cla.yml](), [.github/labeler.yml](), [.github/cla-signatures.json](), [AGENTS.md]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/.env.sample](internal/agent/.env.sample)
- [internal/agent/agent_test.go](internal/agent/agent_test.go)
- [internal/agent/common_test.go](internal/agent/common_test.go)
- [internal/agent/testdata/TestCoderAgent/deepseek-v4/bash_tool.yaml](internal/agent/testdata/TestCoderAgent/deepseek-v4/bash_tool.yaml)
- [internal/agent/testdata/TestCoderAgent/deepseek-v4/download_tool.yaml](internal/agent/testdata/TestCoderAgent/deepseek-v4/download_tool.yaml)
- [internal/agent/testdata/TestCoderAgent/deepseek-v4/fetch_tool.yaml](internal/agent/testdata/TestCoderAgent/deepseek-v4/fetch_tool.yaml)
- [internal/agent/testdata/TestCoderAgent/deepseek-v4/glob_tool.yaml](internal/agent/testdata/TestCoderAgent/deepseek-v4/glob_tool.yaml)
- [internal/agent/testdata/TestCoderAgent/deepseek-v4/grep_tool.yaml](internal/agent/testdata/TestCoderAgent/deepseek-v4/grep_tool.yaml)
- [internal/agent/testdata/TestCoderAgent/deepseek-v4/ls_tool.yaml](internal/agent/testdata/TestCoderAgent/deepseek-v4/ls_tool.yaml)
- [internal/agent/testdata/TestCoderAgent/deepseek-v4/multiedit_tool.yaml](internal/agent/testdata/TestCoderAgent/deepseek-v4/multiedit_tool.yaml)
- [internal/agent/testdata/TestCoderAgent/deepseek-v4/parallel_tool_calls.yaml](internal/agent/testdata/TestCoderAgent/deepseek-v4/parallel_tool_calls.yaml)
- [internal/agent/testdata/TestCoderAgent/deepseek-v4/read_a_file.yaml](internal/agent/testdata/TestCoderAgent/deepseek-v4/read_a_file.yaml)
- [internal/agent/testdata/TestCoderAgent/deepseek-v4/simple_test.yaml](internal/agent/testdata/TestCoderAgent/deepseek-v4/simple_test.yaml)
- [internal/agent/testdata/TestCoderAgent/deepseek-v4/sourcegraph_tool.yaml](internal/agent/testdata/TestCoderAgent/deepseek-v4/sourcegraph_tool.yaml)
- [internal/agent/testdata/TestCoderAgent/deepseek-v4/write_tool.yaml](internal/agent/testdata/TestCoderAgent/deepseek-v4/write_tool.yaml)
- [internal/backend/backend.go](internal/backend/backend.go)
- [internal/backend/backend_test.go](internal/backend/backend_test.go)
- [internal/backend/events.go](internal/backend/events.go)
- [internal/backend/prompts_test.go](internal/backend/prompts_test.go)
- [internal/message/content_test.go](internal/message/content_test.go)
- [internal/server/events_filter_test.go](internal/server/events_filter_test.go)
- [internal/ui/model/layout_test.go](internal/ui/model/layout_test.go)
- [internal/ui/model/pills.go](internal/ui/model/pills.go)
- [internal/ui/model/pills_queue_test.go](internal/ui/model/pills_queue_test.go)

</details>



The testing infrastructure of `crush` provides robust patterns for unit testing, state-machine validation, in-process end-to-end server orchestration, mock agent coordination, and performance benchmarking. This infrastructure allows complex subsystems (such as the SQLite database, pub/sub event brokers, multi-workspace backends, and Bubble Tea TUI components) to be tested in isolation or through integrated HTTP/SSE pipelines without requiring live LLM API keys or network access.

---

## 1. Test Fixtures and Golden Data (`testdata`)

Crush uses file-system fixtures located in `testdata` directories across various packages for golden-file testing, parsing regression tests, and schema validations. Golden tests compare actual output against expected output stored in version-controlled reference files.

*   **Config & Schema Fixtures**: Validate deserialization of `crush.json` and shell-based `crushrc` files under various legacy and current formats.
*   **Agent Prompt & Tool Fixtures**: Validate agent interactions, tool calls (such as `fetch_tool.yaml`, `grep_tool.yaml`, `bash_tool.yaml`, `sourcegraph_tool.yaml`, `glob_tool.yaml`), and response parsing against recorded VCR provider outputs [internal/agent/testdata/TestCoderAgent/deepseek-v4/sourcegraph_tool.yaml:1-77]().
*   **Diff & Diffs Detection**: Test fuzzy whitespace tolerance, multi-file edits, and patch application against known file states.
*   **TUI Frame Caching**: Validate virtual terminal rendering against captured frame sequences (`framecache` goldens).

```mermaid
graph TD
    sub5[""Test Execution Space""] -->|Reads Fixtures| code1["internal/agent/testdata/TestCoderAgent/deepseek-v4/sourcegraph_tool.yaml"]
    sub5 -->|Runs Recording| code2["vcr.NewRecorder(t)"]
    code2 -->|Mocks Provider Calls| code3["openaicompat.New()"]

    sub "Code Entity Space"
        code1
        code2
        code3
    end
```
Title: "Test Fixture and VCR Cassette Flow"

Sources: `internal/agent/testdata/TestCoderAgent/deepseek-v4/sourcegraph_tool.yaml:1-77()`, `internal/agent/agent_test.go:44-53()`

---

## 2. App and Backend Testing Helpers

Testing core components requires bootstrapping dependencies like SQLite databases, event brokers, and permission services. Crush provides dedicated test helpers in `app` and `backend` packages to bypass heavy initialization.

### Application Testing Helpers (`app.NewForTest`)
`app.NewForTest` constructs a minimal `App` instance equipped with a working event broker, permission service, question service, and fan-in routing, avoiding real config loading, database connections, LSP clients, or MCP processes. Its counterpart `ShutdownForTest` tears down the broker and background goroutines cleanly.

### Backend & Workspace Testing Helpers (`backend`)
The `backend` package exposes constructors and inserters to wire synthetic workspaces without spawning production infrastructure [internal/backend/backend_test.go:25-59()]:
*   `newTestBackend(t)`: Sets up a lightweight `Backend` with a mock shutdown counter [internal/backend/backend_test.go:28-39()].
*   `insertTestWorkspace(t, b, key)`: Installs a synthetic `Workspace` into a test backend with a mock shutdown counter and initialized run contexts [internal/backend/backend_test.go:44-59()].

```mermaid
graph TD
    sub6[""Test Execution Space""]
    sub6 -->|Calls| code4["newTestBackend(t)"]
    sub6 -->|Calls| code5["insertTestWorkspace(t, b, key)"]
    
    code4 -->|Initializes| code6["*Backend"]
    code5 -->|Inserts| code7["*Workspace"]

    sub "Code Entity Space"
        code4
        code5
        code6
        code7
    end
```
Title: "Backend and Workspace Helper Initialization Flow"

Sources: `internal/backend/backend_test.go:25-59()`

---

## 3. Agent Coordinator Fakes (`agenttest`)

To test agent-driven interactions (such as tool execution, prompt cancellations, and model switching) without invoking real AI providers, crush uses `agenttest` and synthetic coordinator structs [internal/agent/common_test.go:64-100(), internal/agent/agent_test.go:36-53()].

### `fakeEnv` and Test Environments
Test runner environments are initialized using `testEnv(t)` [internal/agent/common_test.go:64-100()], which establishes an isolated temporary working directory, a temporary SQLite database connection via `db.Connect` [internal/agent/common_test.go:71-71()], session and message services [internal/agent/common_test.go:75-76()], and an auto-approved permission service operating in `PermissionModeSysadmin` [internal/agent/common_test.go:78-81()].

### Stub Coordinators and Coder Agents
Unit tests for agents use `coderAgent` [internal/agent/common_test.go:127-185()] combined with VCR recorders to replay deterministic responses for tools like bash, edit, write, and view.

```mermaid
graph TD
    sub7[""Agent Test Harness""]
    sub7 -->|Calls| code8["testEnv(t)"]
    sub7 -->|Calls| code9["coderAgent(r, env, large, small)"]
    
    code8 -->|Creates| code10["fakeEnv"]
    code9 -->|Returns| code11["SessionAgent"]

    sub "Code Entity Space"
        code8
        code9
        code10
        code11
    end
```
Title: "Agent Test Double Wiring"

Sources: `internal/agent/common_test.go:64-185()`, `internal/agent/agent_test.go:36-53()`

---

## 4. Server End-to-End and Multi-Client Testing

Integration testing for the backend state machine, workspace allocation, client registration, and stream holding relies on test suites in the `backend` package [internal/backend/backend_test.go:103-196()].

*   `TestRegisterClient_Idempotent`: Verifies client connection state stability under duplicate registrations [internal/backend/backend_test.go:103-118()].
*   `TestAttachClient_ConsumesHold`: Validates that attaching a client to a workspace cancels the creation grace timeout [internal/backend/backend_test.go:120-140()].
*   `TestDetachClient_LastStreamTearsDown`: Ensures stream drop refcounting triggers clean workspace and server teardown [internal/backend/backend_test.go:181-196()].

```mermaid
graph TD
    sub8[""Server State Machine Test Space""] -->|Calls| code12["b.registerClient(ws, cid)"]
    sub8 -->|Calls| code13["b.AttachClient(ws.ID, cid)"]
    sub8 -->|Calls| code14["b.DetachClient(ws.ID, cid)"]
    code14 -->|Triggers| code15["ws.shutdownFn()"]

    sub "Code Entity Space"
        code12
        code13
        code14
        code15
    end
```
Title: "Backend Client Lifecycle Test Flow"

Sources: `internal/backend/backend_test.go:103-196()`

---

## 5. Performance Benchmarks

Crush maintains specialized benchmark suites to prevent regressions in terminal rendering, view caching, and load handling.

*   **`renderbench`**: Measures string generation and Lipgloss style application overhead across complex message hierarchies.
*   **`framecache`**: Benchmarks virtual terminal frame caching strategies, verifying oracle parity and rendering throughput under rapid updates.
*   **`load_bench`**: Simulates concurrent HTTP requests and multi-client SSE fan-out against the backend server.

Sources: `internal/agent/agent_test.go:1-35()`

---

## 6. Race-Detection & Concurrency Testing

Because crush manages concurrent state across background agent loops, SSE event brokers, and `csync` wrapper collections (`csync.Map`, `csync.Slice`), all automated tests are executed with the Go race detector enabled (`go test -race ./...`).

*   **Concurrency Primitives**: `csync` packages are subjected to concurrent read/write stress tests to ensure lock safety.
*   **Config Scope Races**: Exercises copy-on-write `ConfigStore` mutations under parallel access to verify atomic updates and isolated memory views.
*   **Event Broker Concurrency**: Unit tests verify subscriber fan-in under concurrent publishers without data races.

Sources: `internal/backend/backend_test.go:1-24()`

---

# Page: Configuration Schema

# Configuration Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crush.json](crush.json)
- [internal/cmd/dirs.go](internal/cmd/dirs.go)
- [internal/cmd/schema.go](internal/cmd/schema.go)
- [internal/config/config.go](internal/config/config.go)
- [internal/config/load.go](internal/config/load.go)
- [internal/config/load_test.go](internal/config/load_test.go)
- [internal/config/store.go](internal/config/store.go)
- [internal/config/store_test.go](internal/config/store_test.go)
- [internal/discover/enricher.go](internal/discover/enricher.go)
- [schema.json](schema.json)

</details>



This page documents the JSON schema for `crush.json` configuration files: how it is generated from Go source types via `crush schema`, how the CI pipeline maintains it, and how to utilize it in editors for validation and autocomplete. For configuration loading semantics, see [internal/config/config.go:1-21](), and for command configuration details, see [internal/cmd/schema.go:15-31]().

---

## Overview

Crush exposes its configuration structure as a JSON Schema (Draft 2020-12) stored at the repository root [schema.json:1-5](). The schema is derived directly from the Go `Config` struct using struct-tag annotations and the `github.com/invopop/jsonschema` reflector [internal/cmd/schema.go:21-22](). This enables real-time validation and autocomplete across editors supporting JSON Schema (VS Code, JetBrains IDEs, Neovim with `jsonls`).

The canonical artifacts are:
- `schema.json`: The machine-generated schema at the repository root [schema.json:1-5]().
- `.github/crush-schema.json`: Distributed copy used for web-hosted schema validation references.

Sources: [schema.json:1-5](), [internal/cmd/schema.go:21-22]()

---

## Schema Generation Pipeline

The schema is produced by the hidden `crush schema` subcommand defined in `internal/cmd/schema.go`. It bridges static Go type definitions with a dynamic JSON schema by invoking `jsonschema.Reflector.Reflect` on `config.Config` [internal/cmd/schema.go:21-22](). Furthermore, `setProviderTypeEnum` dynamically injects registered provider types (including catwalk types, Charm Hyper, and locally discovered enrichers) into the schema definition [internal/cmd/schema.go:33-60]().

### Diagram: Schema Generation Pipeline

```mermaid
flowchart LR
    subgraph CodeEntitySpace["Code Entity Space"]
        A["internal/config/config.go"]
        B["internal/cmd/schema.go:schemaCmd"]
        D["internal/discover:RegisteredProviderTypes"]
    end

    subgraph FileSpace["Natural Language / File Space"]
        C["jsonschema struct tags"]
        E["schema.json"]
    end

    A -->|"Annotated with"| C
    C -->|"Processed by"| B
    D -->|"Enriches types"| B
    B -->|"Outputs formatted JSON"| E
```

Sources: [internal/config/config.go:1-146](), [schema.json:1-5](), [internal/cmd/schema.go:15-60]()

---

## Config Struct Hierarchy and Annotations

The JSON schema mirrors the Go struct hierarchy defined in `internal/config/config.go`. Struct fields use `json` tags for serialization keys and `jsonschema` tags for validation metadata, descriptions, enums, defaults, and examples [internal/config/config.go:1-146]().

### Diagram: Configuration Entity Mapping

```mermaid
classDiagram
    class Config {
        +map SelectedModel models
        +map ProviderConfig providers
        +MCPs mcp
        +LSPs lsp
        +Options options
        +Permissions permissions
        +Tools tools
        +map HookConfig hooks
        +map string env
    }
    class SelectedModel {
        +string model
        +string provider
        +int64 max_tokens
        +float64 temperature
        +string reasoning_effort
    }
    class ProviderConfig {
        +string id
        +string name
        +string base_url
        +catwalk.Type type
    }
    class HookConfig {
        +string name
        +string matcher
        +string command
        +int timeout
    }

    Config *-- SelectedModel : "models"
    Config *-- ProviderConfig : "providers"
    Config *-- HookConfig : "hooks"
```

Sources: [internal/config/config.go:1-146](), [schema.json:54-139]()

---

## Top-Level Schema Fields

The root `Config` schema object defines the primary configuration categories [schema.json:54-113]():

| JSON Key | Go Type | Description |
|:---|:---|:---|
| `$schema` | `string` | URI reference for editor JSON schema validation [schema.json:56-58](). |
| `models` | `map[string]SelectedModel` | Preferred large and small model configurations [schema.json:59-65](). |
| `providers` | `map[string]ProviderConfig` | AI provider credentials and endpoint options [schema.json:66-72](). |
| `mcp` | `MCPs` | Model Context Protocol server parameters [schema.json:73-76](). |
| `lsp` | `LSPs` | Language Server Protocol server configurations [schema.json:77-80](). |
| `options` | `*Options` | General application behavior settings [schema.json:81-84](). |
| `permissions` | `*Permissions` | Security and tool auto-approval rules [schema.json:85-88](). |
| `tools` | `*Tools` | Individual tool execution limits [schema.json:89-92](). |
| `hooks` | `map[string][]HookConfig` | Event-driven shell command hooks (e.g., `PreToolUse`) [schema.json:93-102](). |
| `env` | `map[string]string` | Environment variables injected on startup [schema.json:103-109](). |

Sources: [internal/config/config.go:1-146](), [schema.json:54-113]()

---

## Automated CI Maintenance

Crush uses a GitHub Actions workflow to ensure `schema.json` and embedded provider definitions never drift from Go source implementations. 

When modifications occur in `internal/config/**` or `internal/agent/hyper/**`, the CI workflow executes `go run . schema > ./schema.json` alongside `go generate ./internal/agent/hyper/...`, committing any diffs back to the repository.

Sources: [internal/cmd/schema.go:15-30](), [schema.json:1-5]()

---

## Editor Validation and Autocomplete Usage

To activate schema validation in local configuration files (`crush.json` or `.crush.json`), reference the remote or local schema URI in the `$schema` property [crush.json:1-3]():

```json
{
  "$schema": "https://raw.githubusercontent.com/charmbracelet/crush/main/schema.json",
  "lsp": {
    "gopls": {
      "options": {
        "gofumpt": true
      }
    }
  }
}
```

- **VS Code**: Automatically reads the `$schema` property to provide autocompletion and hover descriptions.
- **JetBrains IDEs**: Associates `crush.json` via JSON Schema mapping configurations.
- **Neovim**: Parsed automatically via `jsonls` configurations pointing to the schema file.

Sources: [internal/config/config.go:1-146](), [schema.json:1-5](), [crush.json:1-4]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/agent/agent.go](internal/agent/agent.go)
- [internal/agent/coordinator.go](internal/agent/coordinator.go)
- [internal/app/testing.go](internal/app/testing.go)
- [internal/backend/session.go](internal/backend/session.go)
- [internal/client/proto.go](internal/client/proto.go)
- [internal/config/config.go](internal/config/config.go)
- [internal/config/load.go](internal/config/load.go)
- [internal/config/load_test.go](internal/config/load_test.go)
- [internal/config/store.go](internal/config/store.go)
- [internal/config/store_test.go](internal/config/store_test.go)
- [internal/message/content.go](internal/message/content.go)
- [internal/proto/message.go](internal/proto/message.go)
- [internal/proto/proto.go](internal/proto/proto.go)
- [internal/pubsub/events.go](internal/pubsub/events.go)
- [internal/server/events.go](internal/server/events.go)
- [internal/server/proto.go](internal/server/proto.go)
- [internal/ui/chat/assistant.go](internal/ui/chat/assistant.go)
- [internal/ui/chat/messages.go](internal/ui/chat/messages.go)
- [internal/ui/chat/tools.go](internal/ui/chat/tools.go)
- [internal/ui/chat/user.go](internal/ui/chat/user.go)
- [internal/ui/model/chat.go](internal/ui/model/chat.go)
- [internal/ui/model/keys.go](internal/ui/model/keys.go)
- [internal/ui/model/ui.go](internal/ui/model/ui.go)
- [internal/ui/styles/quickstyle.go](internal/ui/styles/quickstyle.go)
- [internal/ui/styles/styles.go](internal/ui/styles/styles.go)
- [internal/workspace/app_workspace.go](internal/workspace/app_workspace.go)
- [internal/workspace/client_workspace.go](internal/workspace/client_workspace.go)
- [internal/workspace/workspace.go](internal/workspace/workspace.go)
- [schema.json](schema.json)

</details>



This glossary defines codebase-specific terms, technical jargon, abbreviations, and domain concepts used across Crush. It serves as an onboarding reference mapping high-level architectural concepts to precise Go source code entities, file paths, and runtime data flows for agent, TUI, configuration, tools, LSP, MCP, hooks, herdr, and infrastructure components.

Sources: [go.mod:1-78](), [internal/agent/agent.go:1-8]()

---

## System-Wide & Core Infrastructure Terms

### Agent
The high-level orchestration layer responsible for processing user prompts, managing conversation state, executing tool loops, and interacting with LLM providers via the `fantasy` framework.
*   **Code Entities:** `internal/agent.Coordinator` [internal/agent/coordinator.go:111-142](), `internal/agent.SessionAgentCall` [internal/agent/agent.go:84-161]().
*   **Implementation:** Crush uses a `Coordinator` to manage conversation sessions across the application [internal/agent/coordinator.go:144-177](). Each active session is driven by session agent logic which executes the reasoning loop, manages prompt queues, handles token limits, and integrates security hooks.

### App
The central orchestrator struct that wires together core persistence services, background workers, event brokers, and the application runtime lifecycle.
*   **Code Entities:** `internal/app.App` [internal/app/app.go:55-91]().
*   **Implementation:** The `App` struct owns database connections, the agent coordinator, the LSP manager, skills discovery, and a `pubsub.Broker` for distributing Bubble Tea messages and run notifications.

### Session
A persistent conversation context stored in SQLite. Sessions track prompt history, file attachments, and active token states, supporting child sessions spawned via agent delegation.
*   **Code Entities:** `internal/session.Service` [internal/agent/coordinator.go:146]().
*   **Implementation:** Sessions are managed through database access patterns over SQLite (`ncruces/modernc` or `modernc.org/sqlite`) [go.mod:52,75](). The coordinator tracks busy states and execution queues per session ID.

### Tool
An executable capability provided to the Agent to interact with the execution environment (e.g., file system manipulation, shell execution, language servers, or remote MCP tools).
*   **Code Entities:** `fantasy.AgentTool` [internal/agent/agent.go:30](), `internal/ui/chat.ToolMessageItem` [internal/ui/chat/tools.go:56-67]().
*   **Implementation:** Tools implement the `fantasy.AgentTool` interface. Execution is gated by permission services, which evaluate auto-approval rules, hooks, and security bypasses.

### ConfigStore
A thread-safe runtime wrapper around the static `Config` struct that manages dynamic variable resolution, provider setup, disk persistence, and hot-reload watchers.
*   **Code Entities:** `internal/config.Config` [internal/config/config.go:70-129](), `internal/config.ProviderConfig` [internal/config/config.go:93-147]().
*   **Implementation:** Manages configuration layering (global, workspace, and project-local overrides) with copy-on-write semantics protected by concurrency primitives.

### VariableResolver
An interface responsible for expanding environment variables, secrets, and shell commands embedded within configuration fields (such as MCP headers or provider API keys).
*   **Code Entities:** `internal/config.ProviderConfig.ExtraHeaders` [internal/config/config.go:114-120]().

### YOLO Mode
A security bypass configuration flag that instructs the permission service to automatically approve all tool execution requests without prompting the user.
*   **Code Entities:** `internal/ui/model.uiInputMode` [internal/ui/model/ui.go:133-139]().

### csync
A utility package providing concurrency-safe data structures (maps, slices, lazy containers, and atomic values) used across agent loops and state stores.
*   **Code Entities:** `internal/csync.Value` [internal/agent/coordinator.go:167]().
*   **Implementation:** Used extensively inside coordination layers to safely coordinate concurrent worker states, message queues, and active context tokens across goroutines.

Sources: [internal/agent/coordinator.go:111-177](), [internal/config/config.go:70-147](), [internal/ui/model/ui.go:133-139]()

---

## Subsystem & Domain Jargon

### LSP (Language Server Protocol)
The protocol used by Crush to provide code intelligence (diagnostics, references, definitions) to agents and tools.
*   **Code Entities:** `internal/lsp.Manager`, `internal/config.LSPConfig` [schema.json:172-234]().
*   **Implementation:** Managed by `lsp.Manager`, tracking server life cycles and file watchers using transport libraries.

### MCP (Model Context Protocol)
An open standard for connecting AI models to external data sources, prompts, and tools via `stdio`, `sse`, or `http` transports.
*   **Code Entities:** `internal/config.MCPs` [schema.json:89-92](), `internal/agent/tools/mcp` [go.mod:51]().
*   **Implementation:** Initialization is asynchronous and guarded by synchronization primitives to prevent race conditions during startup.

### Hyper
Charm's hosted AI provider and gateway service, offering unified multi-model access, billing management, and zero data retention (ZDR).
*   **Code Entities:** `internal/agent/hyper` [internal/agent/coordinator.go:25](), `internal/config.ProviderConfig` [internal/config/config.go:93-147]().
*   **Implementation:** Embeds default model configurations and supports automated OAuth token refreshing.

### Hooks
User-defined shell scripts or commands that execute prior to tool invocation (`PreToolUse`) to inspect, modify, or block tool inputs.
*   **Code Entities:** `internal/config.HookConfig` [schema.json:146-171]().
*   **Implementation:** Validated during configuration loading and evaluated dynamically before tool runners execute.

### Herdr
A terminal multiplexer integration layer that reports real-time agent execution state and event notifications over Unix sockets or named pipes.
*   **Code Entities:** `github.com/charmbracelet/crush` [go.mod:1]().
*   **Implementation:** Initialized when running inside a herdr-managed pane to bridge permission requests, notifications, and run completions.

### Bubble Tea TUI
The terminal user interface architecture built on Bubble Tea v2, managing view states, focus redirection, layout rendering, and input event routing.
*   **Code Entities:** `charm.land/bubbletea/v2` [go.mod:7](), `internal/ui/model.uiState` [internal/ui/model/ui.go:123-131]().
*   **Implementation:** The `UI` struct handles modal overlay dialogs, chat viewports, and background event subscriptions.

Sources: [go.mod:7-51](), [internal/config/config.go:93-147](), [schema.json:89-92,146-234]()

---

## Technical Mapping Diagrams

### Agent Execution Logic Mapping
This diagram maps high-level user prompt processing to specific Go functions and types across the agent coordination layer, bridging natural language concepts to the codebase.

Title: "Agent Execution Logic Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        A[""User submits prompt in TUI or CLI""]
        B[""Agent coordinates tool execution loop""]
        C[""Results returned and stored in history""]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        A1["internal/agent.Coordinator.Run"]
        A2["internal/agent.SessionAgentCall"]
        B1["charm.land/fantasy.Agent"]
        B2["internal/ui/chat.ToolMessageItem"]
        C1["internal/config.ConfigStore"]
    end

    A --> A1
    A1 --> A2
    B --> B1
    B1 --> B2
    C --> C1
    
    A2 -- "Dispatches" --> B1
    B1 -- "Invokes" --> B2
    B2 -- "PersistsVia" --> C1
```
Sources: [internal/agent/coordinator.go:111-142](), [internal/agent/agent.go:84-161]()

### Configuration Loading & Initialization Mapping
This diagram bridges the concept of bootstrapping Crush to its underlying initialization functions and configuration stores.

Title: "Configuration Loading and Initialization Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        Start[""User executes crush command""]
        Cfg[""Load and merge configuration files""]
        Init[""Initialize app services and databases""]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        E1["internal/config.Load"]
        E2["internal/config.ConfigStore"]
        E3["internal/config.ProviderConfig"]
        E4["internal/config.SelectedModel"]
    end

    Start --> E1
    Cfg --> E2
    Init --> E3
    
    E1 -- "Calls" --> E2
    E2 -- "Populates" --> E3
    E3 -- "Configures" --> E4
```
Sources: [internal/config/config.go:49-91](), [internal/config/load.go:56-149]()

---

## Abbreviations Table

| Abbreviation | Full Term | Context | Code Pointer |
| :--- | :--- | :--- | :--- |
| **TUI** | Terminal User Interface | Bubble Tea interface layer | `charm.land/bubbletea/v2` [go.mod:7]() |
| **LSP** | Language Server Protocol | Code intelligence integration | `internal/lsp` [schema.json:93-96]() |
| **MCP** | Model Context Protocol | External tool and data standard | `internal/agent/tools/mcp` [go.mod:51]() |
| **CWD** | Current Working Directory | Workspace directory context | `internal/config` [internal/config/config.go:25]() |
| **VCR** | Video Cassette Recorder | LLM HTTP testing recorder | `charm.land/x/vcr` [go.mod:14]() |
| **ZDR** | Zero Data Retention | Privacy mode for Hyper | `internal/agent/hyper` [internal/agent/coordinator.go:25]() |
| **YOLO** | You Only Look Once | Auto-approval permission mode | `internal/ui/model` [internal/ui/model/ui.go:133-139]() |

Sources: [go.mod:7-14](), [internal/config/config.go:25](), [internal/ui/model/ui.go:133-139](), [schema.json:93-96]()