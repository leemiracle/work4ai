# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ar.md](README.ar.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [docs/Project-Restructured.md](docs/Project-Restructured.md)
- [internal/plugins/ai/openai_compatible/direct_models_call.go](internal/plugins/ai/openai_compatible/direct_models_call.go)
- [internal/plugins/ai/openai_compatible/providers_config.go](internal/plugins/ai/openai_compatible/providers_config.go)
- [internal/plugins/ai/openai_compatible/providers_config_test.go](internal/plugins/ai/openai_compatible/providers_config_test.go)
- [scripts/pattern_descriptions/README_Pattern_Descriptions_and_Tags_MGT.md](scripts/pattern_descriptions/README_Pattern_Descriptions_and_Tags_MGT.md)

</details>



## Purpose and Scope

Fabric is an open-source AI augmentation framework designed to integrate AI capabilities into daily workflows through standardized, reusable prompts called **Patterns** [README.md:19-30](). This document provides a high-level technical overview of Fabric's architecture, core capabilities, and design philosophy, serving as a map for the system's structure and component interactions.

This is a parent page. For detailed information about specific subsystems, refer to the child pages:
- [Installation and Getting Started](#1.1) — Guide users through installation methods (Go install, Nix, pre-built binaries, one-line installer scripts, Windows Scoop), initial setup, and first commands.
- [Core Architecture and Design](#1.2) — Explain the overall system architecture, the `Chatter` orchestrator, plugin registry, and data flow patterns.
- [Key Concepts](#1.3) — Define essential terminology: Patterns, Contexts, Sessions, Vendors, Models, Strategies, and how they interrelate.

Sources: [README.md:19-30](), [README.md:55-68]()

---

## Core Philosophy

Fabric addresses AI's **integration problem** rather than its capabilities problem [README.md:62-63](). The framework organizes AI prompts by real-world tasks, enabling users to collect, organize, and execute AI solutions consistently across multiple interfaces and providers.

**Key Design Principles:**

| Principle | Implementation | Code Reference |
|-----------|----------------|----------------|
| **Task-oriented Patterns** | Prompts organized by use case (e.g., `summarize`, `extract_wisdom`) | [README.md:65-67]() |
| **Provider Abstraction** | Unified interface (`ai.Vendor`) supporting multi-provider AI backends | [README.md:29-30]() |
| **Multi-interface Access** | CLI, SvelteKit Web UI, REST API, and Ollama-compatible server | [README.md:44-46]() |
| **Session Continuity** | Conversation history preserved in file-system database | [README.md:66-68]() |
| **Extensibility** | Plugin architecture for vendors, templates, and extensions | [internal/plugins/ai/openai_compatible/providers_config.go:22-47]() |

Sources: [README.md:55-68](), [internal/plugins/ai/openai_compatible/providers_config.go:22-47]()

---

## High-Level Architecture

### System Component Map (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph "User Access Layer"
        CLI["CLI Binary <cmd/fabric/main.go>"]
        WebUI["SvelteKit Frontend <web/>"]
        RestAPI["REST API Server <internal/server/server.go>"]
    end
    
    subgraph "Core Orchestration"
        Chatter["Chatter Engine <internal/chat/chat.go>"]
        PluginRegistry["Plugin Registry <internal/plugins/plugins.go>"]
    end
    
    subgraph "Plugin and Vendor Layer"
        VendorInterface["Vendor Interface <internal/plugins/ai/ai.go>"]
        OpenAIPlugin["OpenAI Plugin <internal/plugins/ai/openai/>"]
        AnthropicPlugin["Anthropic Plugin <internal/plugins/ai/anthropic/>"]
        OpenAICompatible["OpenAI Compatible <internal/plugins/ai/openai_compatible/>"]
    end
    
    subgraph "Data Storage"
        FSDB["File System DB <internal/plugins/db/fsdb/fsdb.go>"]
        PatternFiles["Pattern Storage <~/.config/fabric/patterns/>"]
        SessionFiles["Session Storage <~/.config/fabric/sessions/>"]
    end
    
    CLI --> PluginRegistry
    PluginRegistry --> Chatter
    WebUI --> RestAPI
    RestAPI --> Chatter
    Chatter --> FSDB
    Chatter --> VendorInterface
    
    VendorInterface -.implements.- OpenAIPlugin
    VendorInterface -.implements.- AnthropicPlugin
    VendorInterface -.implements.- OpenAICompatible
    
    FSDB --> PatternFiles
    FSDB --> SessionFiles
```

Sources: [README.md:19-30](), [docs/Project-Restructured.md:29-47]()

---

## Core Components

### Chatter: The Orchestration Engine

The `Chatter` struct orchestrates all AI interactions. It coordinates session building, vendor communication, and response handling across supported models.

For architectural details, see [Core Architecture and Design](#1.2).

Sources: [README.md:83-101]()

### Plugin Registry: Managing Vendors and Tools

Fabric initializes all storage plugins, pattern loaders, language helpers, and AI vendor integrations (including OpenAI, Anthropic, Gemini, Ollama, Codex, and 150+ OpenAI-compatible providers) through its plugin registry framework.

Sources: [internal/plugins/ai/openai_compatible/providers_config_test.go:16-39]()

---

## Data Flow Architecture

### Request Processing Pipeline (Natural Language to Code Entity Space)

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "CLI Binary <cmd/fabric/main.go>"
    participant Chatter as "Chatter Engine <internal/chat/chat.go>"
    participant Vendor as "Vendor Plugin <internal/plugins/ai/ai.go>"
    
    User->>CLI: "fabric -p summarize"
    CLI->>Chatter: "Execute Request via registry.GetChatter()"
    Chatter->>Chatter: "BuildChatRequest() & BuildChatOptions()"
    Chatter->>Vendor: "SendStream() or Send()"
    loop Stream / Response
        Vendor-->>Chatter: "domain.StreamUpdate"
        Chatter-->>User: "Print result / write output file"
    end
```

Sources: [docs/Project-Restructured.md:29-47]()

---

## AI Provider Layer

Fabric supports a diverse multi-provider AI architecture via the `ai.Vendor` interface and plugin registry [README.md:29-30](). The plugin system abstracts provider-specific APIs, allowing seamless integration across native cloud SDKs, local execution runtimes, and specialized CLI tools.

### Provider Categories

- **Native SDKs**: OpenAI, Anthropic Claude (including Claude Opus 4.7), Google Gemini [README.md:86-97]().
- **Local Runtimes**: Ollama, LM Studio, Apple Foundation Models, llama.cpp [README.md:99-109]().
- **Specialized Integrations**: OpenAI Codex plugin, Microsoft 365 Copilot, Azure AI Gateway, AWS Bedrock [README.md:87-90]().
- **OpenAI-Compatible Providers**: 150+ providers managed via `openai_compatible` [internal/plugins/ai/openai_compatible/providers_config_test.go:16-98](). This includes providers like Abacus, Z AI, OpenCode Zen, OpenCode Go, TrustedRouter, OrcaRouter, Eden AI, Infermatic, MiniMax, Aliyun DashScope, Zhipu AI, ByteDance Ark, and llmman [internal/plugins/ai/openai_compatible/providers_config_test.go:16-98]().

For details on configuration and usage, see [Key Concepts](#1.3).

Sources: [README.md:86-102](), [internal/plugins/ai/openai_compatible/providers_config_test.go:16-98]()

---

## Summary

Fabric's architecture consists of four primary layers:
1. **Access Layer**: Multi-interface support via CLI binaries, REST API servers, and Web UIs [README.md:44-46]().
2. **Orchestration Layer**: The `Chatter` component coordinating messages, prompts, and sessions.
3. **Plugin Layer**: Abstracted AI vendors initialized via the plugin registry [internal/plugins/ai/openai_compatible/providers_config_test.go:16-39]().
4. **Data Layer**: File-system-based persistence.

For deeper details, proceed to [Core Architecture and Design](#1.2), [Key Concepts](#1.3), or [Installation and Getting Started](#1.1).

Sources: [README.md:44-68](), [internal/plugins/ai/openai_compatible/providers_config_test.go:16-39]()

---

# Page: Installation and Getting Started

# Installation and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc](.envrc)
- [README.ar.md](README.ar.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [docs/Go-Updates-September-2025.md](docs/Go-Updates-September-2025.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [internal/plugins/ai/openai_compatible/direct_models_call.go](internal/plugins/ai/openai_compatible/direct_models_call.go)
- [internal/plugins/ai/openai_compatible/providers_config.go](internal/plugins/ai/openai_compatible/providers_config.go)
- [internal/plugins/ai/openai_compatible/providers_config_test.go](internal/plugins/ai/openai_compatible/providers_config_test.go)
- [nix/pkgs/fabric/default.nix](nix/pkgs/fabric/default.nix)
- [nix/shell.nix](nix/shell.nix)
- [nix/treefmt.nix](nix/treefmt.nix)
- [scripts/docker/Dockerfile](scripts/docker/Dockerfile)
- [scripts/docker/README.md](scripts/docker/README.md)

</details>



## Purpose and Scope

This page guides users through installing Fabric across various operating systems and distribution channels, performing initial setup, configuring AI provider credentials, and executing their first pattern. Fabric is an open-source framework designed to augment human capabilities by organizing prompts into modular, reusable units called patterns [README.md:19-67]().

Sources: [README.md:19-67]()

---

## Installation Methods

Fabric can be installed through multiple methods depending on your environment, package manager preferences, or containerization requirements. The installation delivers the `fabric` binary and sets up necessary workspace paths.

### Installation Decision Flow

Title: "Installation Decision Flow"
```mermaid
flowchart TD
    Start["ChooseInstallationMethod"]
    QuickStart["WantQuickSetup"]
    Platform["WhatPlatform"]
    PackageManager["UsePackageManager"]
    HasGo["GoInstalled"]
    Docker["UseDocker"]
    
    OneLineBash["OneLineInstallerBashScript script/installer/install.sh"]
    OneLinePwsh["OneLineInstallerPowerShellScript script/installer/install.ps1"]
    
    Homebrew["Homebrew brew install fabric-ai"]
    Winget["Winget winget install danielmiessler.Fabric"]
    AUR["ArchLinuxAUR yay -S fabric-ai"]
    Scoop["Scoop scoop install fabric"]
    
    GoInstall["GoInstall nix/pkgs/fabric/default.nix"]
    ManualBinary["ManualBinaryDownload GitHubReleases"]
    DockerImage["DockerContainer scripts/docker/Dockerfile"]
    NixFlake["NixFlake flake.nix"]
    
    Start --> QuickStart
    QuickStart -->|Yes| Platform
    QuickStart -->|No| PackageManager
    
    Platform -->|Unix/Linux/macOS| OneLineBash
    Platform -->|Windows| OneLinePwsh
    
    PackageManager -->|Yes| Homebrew
    PackageManager -->|Yes| Winget
    PackageManager -->|Yes| AUR
    PackageManager -->|Yes| Scoop
    PackageManager -->|No| HasGo
    
    HasGo -->|Yes| GoInstall
    HasGo -->|No| Docker
    
    Docker -->|Yes| DockerImage
    Docker -->|No| ManualBinary
    
    Homebrew -.->|Advanced| NixFlake
    
    OneLineBash --> Done["ProceedToSetup"]
    OneLinePwsh --> Done
    Homebrew --> Done
    Winget --> Done
    AUR --> Done
    Scoop --> Done
    GoInstall --> Done
    ManualBinary --> Done
    DockerImage --> Done
    NixFlake --> Done
```
Sources: [README.md:44-51](), [flake.nix:1-107](), [scripts/docker/Dockerfile:1-58]()

---

### Nix Installation

Fabric provides a complete Nix Flake configuration for reproducible builds and container or local setups. The `flake.nix` file exposes multiple outputs [flake.nix:20-106]():

- **`fabric`**: The full application package bundle including runtime dependencies such as `yt-dlp` [flake.nix:81-97]().
- **`fabric-slim`**: A minimal application-only build [flake.nix:102-102](), constructed via `buildGoApplication` [nix/pkgs/fabric/default.nix:9-44]().
- **`devShells`**: A development environment containing Go, `gopls`, `gomod2nix`, and shell helpers like `update-mod` [nix/shell.nix:9-31](), [flake.nix:59-69]().

Run Fabric directly using Nix:
```bash
nix run github:danielmiessler/fabric -- --help
```

Install to your Nix profile:
```bash
nix profile install github:danielmiessler/fabric
```

Sources: [flake.nix:71-105](), [nix/shell.nix:1-32](), [nix/pkgs/fabric/default.nix:9-44]()

---

### One-Line Installer Scripts

Automated installation scripts are available for Unix-like systems (`scripts/installer/install.sh`) and Windows PowerShell (`scripts/installer/install.ps1`). These scripts determine the operating system and architecture, download the appropriate GitHub release archive, and install the binary into your PATH.

#### Windows (PowerShell)
```powershell
iwr -useb https://raw.githubusercontent.com/danielmiessler/fabric/main/scripts/installer/install.ps1 | iex
```

#### Linux/macOS (Bash)
```bash
curl -fsSL https://raw.githubusercontent.com/danielmiessler/fabric/main/scripts/installer/install.sh | bash
```

Sources: [README.zh.md:129-130]()

---

### Package Managers and Scoop

Fabric is distributed via several package managers across platforms:

- **macOS (Homebrew)**: `brew install fabric-ai`
- **Arch Linux (AUR)**: `yay -S fabric-ai`
- **Windows (Winget)**: `winget install danielmiessler.Fabric`
- **Windows (Scoop)**: `scoop install fabric`

Sources: [README.zh.md:131-135]()

---

### From Source (Go Install)

Building from source requires the Go toolchain. The compilation process strips symbols and injects version data via `ldflags` [nix/pkgs/fabric/default.nix:18-21]():

```bash
go install github.com/danielmiessler/fabric@latest
```

Sources: [nix/pkgs/fabric/default.nix:18-21]()

---

### Docker Container

Fabric provides a multi-stage Dockerfile (`scripts/docker/Dockerfile`) running on Alpine Linux [scripts/docker/Dockerfile:1-58]() with optional environment mounting (`scripts/docker/README.md`) [scripts/docker/README.md:13-39]().

```bash
docker build -t fabric -f scripts/docker/Dockerfile .
docker run --rm -it -v $HOME/.fabric-config:/root/.config/fabric fabric --setup
```

Sources: [scripts/docker/Dockerfile:1-58](), [scripts/docker/README.md:1-53]()

---

## Initial Setup and Configuration

### Setup Process Overview

Running `fabric --setup` invokes an interactive configuration wizard that provisions the configuration environment, handles API key credentials for selected AI vendors (including OpenAI, Anthropic, Gemini, and OpenAI-compatible plugins defined in `openai_compatible.ProviderConfig` [internal/plugins/ai/openai_compatible/providers_config.go:23-47]()), and populates pattern repositories. Fabric includes localized setup prompts supporting internationalization across multiple languages [README.md:91-91]().

### Setup Architecture Flow

Title: "Setup Architecture Flow"
```mermaid
sequenceDiagram
    participant User
    participant CLI as "cmd/fabric"
    participant I18n as "internal/i18n"
    participant Chatter as "ai.Vendor"
    participant DB as "fsdb"

    User->>CLI: "fabric --setup"
    CLI->>I18n: "DetectLocale()"
    I18n-->>CLI: "LocalizedPromptStrings"
    CLI->>Chatter: "NewClient()"
    Chatter->>DB: "PopulateDB()"
    DB-->>Chatter: "ConfigAndPatternRegistryReady"
    CLI-->>User: "SetupCompleteOutput"
```
Sources: [README.md:91-91](), [internal/plugins/ai/openai_compatible/providers_config.go:23-72]()

---

## First Pattern Execution

### Execution Flow: Code-Level View

The following diagram maps CLI execution to specific code entities across the package architecture when a user executes a pattern, connecting CLI parsing logic to `openai.Client` and `openai_compatible.Client` [internal/plugins/ai/openai_compatible/providers_config.go:49-72]().

Title: "Execution Flow Code Level View"
```mermaid
sequenceDiagram
    participant User
    participant Flags as "cmd/fabric"
    participant Chatter as "openai_compatible.Client"
    participant DB as "fsdb"
    participant Vendor as "openai.Client"
    
    User->>Flags: "fabric -p summarize"
    Flags->>Chatter: "Chatter.Send(ctx, request, opts)"
    
    Chatter->>Chatter: "ListModels(ctx)"
    Chatter->>DB: "fsdbAccess"
    DB-->>Chatter: "PatternAndSessionData"
    
    Chatter->>Vendor: "SendStream(ctx, msgs, opts, channel)"
    
    Vendor-->>Chatter: "StreamUpdate"
    Chatter->>DB: "SaveSession(session)"
    Chatter-->>Flags: "Result"
    Flags-->>User: "OutputToStdout"
```
Sources: [README.md:19-67](), [internal/plugins/ai/openai_compatible/providers_config.go:49-108]()

---

## Shell Completions

Fabric generates shell auto-completions for Bash, Zsh, and Fish, allowing users to tab-complete patterns, vendors, and models [nix/pkgs/fabric/default.nix:32-34]().

- **Nix**: Auto-installed via `installShellFiles` and `installShellCompletion` [nix/pkgs/fabric/default.nix:30-35]().
- **Bash**: Source `completions/fabric.bash` in your profile configuration.
- **Zsh**: Move `completions/_fabric` into a directory included in `$fpath`.
- **Fish**: Place `completions/fabric.fish` into `~/.config/fish/completions/`.

Sources: [nix/pkgs/fabric/default.nix:30-35]()

---

## Advanced Getting Started: Transcription

Fabric supports native audio and video transcription using providers such as OpenAI. Large media files are handled via automatic splitting using `ffmpeg` [README.md:100-100]().

Commands:
```bash
# Transcribe a media file with a specific transcription model
fabric --transcribe-file meeting.mp3 --transcribe-model whisper-1

# Automatically split large files via ffmpeg to conform with API payload limits
fabric --transcribe-file large_video.mp4 --split-media-file
```

Sources: [README.md:100-100]()

---

# Page: Core Architecture and Design

# Core Architecture and Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cli/chat.go](internal/cli/chat.go)
- [internal/cli/output.go](internal/cli/output.go)
- [internal/cli/output_test.go](internal/cli/output_test.go)
- [internal/core/chatter.go](internal/core/chatter.go)
- [internal/core/chatter_test.go](internal/core/chatter_test.go)
- [internal/core/plugin_registry.go](internal/core/plugin_registry.go)
- [internal/core/plugin_registry_test.go](internal/core/plugin_registry_test.go)
- [internal/core/vendor_configuration_warning_test.go](internal/core/vendor_configuration_warning_test.go)
- [internal/domain/domain.go](internal/domain/domain.go)
- [internal/plugins/ai/perplexity/perplexity.go](internal/plugins/ai/perplexity/perplexity.go)
- [internal/plugins/plugin.go](internal/plugins/plugin.go)
- [internal/plugins/plugin_test.go](internal/plugins/plugin_test.go)

</details>



## Purpose and Scope

This wiki page documents the core system architecture of Fabric, detailing the orchestration responsibilities of `core.Chatter` [internal/core/chatter.go:23-32](), the dependency injection and initialization handled by `core.PluginRegistry` [internal/core/plugin_registry.go:144-162](), request-response routing through domain types [internal/domain/domain.go:15-62](), and local file-system persistence via `fsdb.Db`.

---

## Architectural Overview

Fabric separates user interaction interfaces, execution orchestration, dynamic plugin management, and file-system persistence. Entrypoints from the command-line interface [internal/cli/chat.go:20-134](), REST API handlers, and the SvelteKit frontend all route through the unified execution pipeline centered on `core.Chatter` [internal/core/chatter.go:23-32]() and `ai.Vendor` plugins.

Title: "FabricSystemArchitectureCodeEntityMapping"
```mermaid
graph TB
    subgraph UserInterfaces["User Interfaces"]
        CLI["internal/cli/chat.go:handleChatProcessing"]
        WebUI["web/src/routes/chat:ChatService"]
        RestAPI["internal/server/chat.go:ChatHandler"]
    end
    
    subgraph CoreFabric["Core Fabric System"]
        Chatter["internal/core/chatter.go:Chatter"]
        PluginRegistry["internal/core/plugin_registry.go:PluginRegistry"]
        FsDb["internal/plugins/db/fsdb/Db"]
    end
    
    subgraph AIVendors["AI Vendor Plugins"]
        VendorMgr["internal/plugins/ai/vendors.go:VendorsManager"]
        OpenAI["internal/plugins/ai/openai/openai.go:Client"]
        Anthropic["internal/plugins/ai/anthropic/anthropic.go:Client"]
        Gemini["internal/plugins/ai/gemini/gemini.go:Client"]
        Ollama["internal/plugins/ai/ollama/ollama.go:Client"]
        Others["openai_compatible.Client"]
    end
    
    subgraph Supporting["Supporting Systems"]
        I18N["internal/i18n/i18n.go"]
        PatternLoader["internal/tools/patterns_loader.go:PatternsLoader"]
        TemplateEngine["internal/plugins/template/extension_manager.go:ExtensionManager"]
        StrategyLoader["internal/plugins/strategy/strategy.go:StrategiesManager"]
        YouTube["internal/tools/youtube/youtube.go:YouTube"]
    end
    
    CLI --> Chatter
    WebUI --> RestAPI
    RestAPI --> Chatter
    
    Chatter --> PluginRegistry
    Chatter --> FsDb
    PluginRegistry --> VendorMgr
    
    VendorMgr --> OpenAI
    VendorMgr --> Anthropic
    VendorMgr --> Gemini
    VendorMgr --> Ollama
    VendorMgr --> Others
    
    Chatter --> PatternLoader
    Chatter --> TemplateEngine
    Chatter --> StrategyLoader
    PluginRegistry --> YouTube
    FsDb --> PatternLoader
```
Sources: `[internal/core/chatter.go:23-32]()`, `[internal/core/plugin_registry.go:54-131]()`, `[internal/core/plugin_registry.go:144-162]()`, `[internal/cli/chat.go:20-134]()`

**Core Design Principles:**
1. **Unified Execution Core**: All client requests resolve to `core.Chatter` [internal/core/chatter.go:23-32](), managing prompt assembly, model resolution, and session persistence.
2. **Modular Plugin Registry**: AI providers implement `ai.Vendor` [internal/plugins/plugin.go:19-26]() and register dynamically via `PluginRegistry` [internal/core/plugin_registry.go:54-131]().
3. **File-System Backed Persistence**: The `fsdb.Db` layer stores patterns, contexts, and sessions on disk without relational database engines [internal/core/plugin_registry.go:54-56]().

Sources: `[internal/core/chatter.go:23-32]()`, `[internal/core/plugin_registry.go:54-131]()`, `[internal/plugins/plugin.go:19-26]()`

---

## Request and Options System

Fabric decouples structural prompt and context parameters from LLM runtime options. `domain.ChatRequest` configures input messages, pattern selections, and variable substitutions, while `domain.ChatOptions` controls sampling temperatures, tokens, streaming, and tool enablement [internal/domain/domain.go:15-62]().

Title: "RequestObjectConstructionAndFlow"
```mermaid
graph TB
    subgraph CLIParsingLayer["CLI Parsing Layer"]
        CLIFlags["internal/cli/flags.go:Flags"]
    end
    
    subgraph Builders["Builders"]
        BuildRequest["internal/cli/chat.go:BuildChatRequest"]
        BuildOptions["internal/cli/chat.go:BuildChatOptions"]
    end
    
    subgraph DomainStructures["Domain Structures"]
        ChatReq["internal/domain/domain.go:ChatRequest"]
        ChatOpts["internal/domain/domain.go:ChatOptions"]
    end
    
    subgraph ExecutionCore["Execution Core"]
        ChatterSend["internal/core/chatter.go:Chatter.Send"]
    end
    
    CLIFlags --> BuildRequest
    CLIFlags --> BuildOptions
    
    BuildRequest --> ChatReq
    BuildOptions --> ChatOpts
    
    ChatReq --> ChatterSend
    ChatOpts --> ChatterSend
```
Sources: `[internal/domain/domain.go:15-62]()`, `[internal/cli/chat.go:33-44]()`, `[internal/core/chatter.go:73-88]()`

---

## Chatter: The Request Orchestrator

The `Chatter` struct coordinates model execution, streaming updates, and persistent state management [internal/core/chatter.go:23-32]().

**Key Orchestration Functions:**
* `Send`: Manages end-to-end execution, checking raw mode requirements via `vendor.NeedsRawMode` [internal/core/chatter.go:68-70](), acquiring per-session storage locks [internal/core/chatter.go:81-88](), assembling sessions via `BuildSession` [internal/core/chatter.go:91](), and executing blocking calls or streaming loops [internal/core/chatter.go:131-214]().
* `recordFirstStreamError`: Captures the initial streaming error in a thread-safe channel while discarding subsequent redundant stream failures [internal/core/chatter.go:41-51]().
* Message Normalization: `domain.NormalizeMessages` strips empty messages and enforces proper role alternation (`User-Assistant-User`) required by providers like Anthropic [internal/domain/domain.go:64-83]().

Sources: `[internal/core/chatter.go:23-51]()`, `[internal/core/chatter.go:68-214]()`, `[internal/domain/domain.go:64-83]()`

---

## Plugin Registry and Vendor Management

The `PluginRegistry` struct acts as the central dependency injection and configuration container for vendors, external tool clients, pattern loaders, and local storage [internal/core/plugin_registry.go:144-162]().

### Vendor Registration and Base Plugins

`NewPluginRegistry` initializes native vendor integrations (such as OpenAI, Anthropic, Gemini, Ollama, Bedrock, and Azure) alongside a dynamic loop over `openai_compatible.ProviderMap` which incorporates over 150 compatible providers [internal/core/plugin_registry.go:54-121](). Each vendor inherits configuration primitives from `PluginBase` and `NewVendorPluginBase` [internal/plugins/plugin.go:28-51]().

Sources: `[internal/core/plugin_registry.go:54-131]()`, `[internal/core/plugin_registry.go:144-162]()`, `[internal/plugins/plugin.go:28-51]()`

---

## Data Management and Storage

Fabric avoids traditional database servers by utilizing `fsdb`, an abstraction layer built on top of the local file system [internal/core/plugin_registry.go:54-56]().

* **Session Persistence**: Completed turns are serialized and written out via `o.db.Sessions.SaveSession(session)` [internal/core/chatter.go:112]().
* **Environment Synchronization**: Settings collected during interactive setup or via flags are written back to the `.env` configuration file using `PluginRegistry.SaveEnvFile()` [internal/core/plugin_registry.go:164-185]().

Sources: `[internal/core/plugin_registry.go:54-56]()`, `[internal/core/plugin_registry.go:164-185]()`, `[internal/core/chatter.go:112]()`

---

## Data Flow Patterns

The sequence below illustrates the execution path from a CLI invocation through the `Chatter` orchestrator to the AI vendor streaming interface and local storage backend.

Title: "EndToEndDataFlowSequence"
```mermaid
sequenceDiagram
    participant User
    participant CLI as "internal/cli/chat.go:handleChatProcessing"
    participant Chatter as "internal/core/chatter.go:Chatter.Send"
    participant Vendor as "ai.Vendor"
    participant API as "AI Provider API"
    
    User->>CLI: fabric -p summarize < input.txt
    CLI->>Chatter: Send(request, options)
    
    Chatter->>Chatter: BuildSession()
    
    Chatter->>Vendor: SendStream(messages, options, channel)
    
    loop Streaming Tokens
        Vendor->>API: HTTP Request (SSE)
        API-->>Vendor: Data Chunk
        Vendor-->>Chatter: domain.StreamUpdate
        Chatter-->>User: Output Token (stdout)
    end
    
    Chatter->>Chatter: SaveSession()
```
Sources: `[internal/core/chatter.go:73-214]()`, `[internal/cli/chat.go:20-134]()`

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ar.md](README.ar.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [data/patterns/concall_summary/system.md](data/patterns/concall_summary/system.md)
- [data/patterns/eisenhower_matrix/system.md](data/patterns/eisenhower_matrix/system.md)
- [data/patterns/generate_code_rules/system.md](data/patterns/generate_code_rules/system.md)
- [data/patterns/pattern_explanations.md](data/patterns/pattern_explanations.md)
- [data/patterns/suggest_pattern/system.md](data/patterns/suggest_pattern/system.md)
- [data/patterns/suggest_pattern/user.md](data/patterns/suggest_pattern/user.md)
- [internal/plugins/ai/openai_compatible/direct_models_call.go](internal/plugins/ai/openai_compatible/direct_models_call.go)
- [internal/plugins/ai/openai_compatible/providers_config.go](internal/plugins/ai/openai_compatible/providers_config.go)
- [internal/plugins/ai/openai_compatible/providers_config_test.go](internal/plugins/ai/openai_compatible/providers_config_test.go)
- [scripts/pattern_descriptions/extract_patterns.py](scripts/pattern_descriptions/extract_patterns.py)
- [scripts/pattern_descriptions/pattern_descriptions.json](scripts/pattern_descriptions/pattern_descriptions.json)
- [scripts/pattern_descriptions/pattern_extracts.json](scripts/pattern_descriptions/pattern_extracts.json)
- [web/src/lib/store/strategy-store.ts](web/src/lib/store/strategy-store.ts)
- [web/static/strategies/strategies.json](web/static/strategies/strategies.json)

</details>



## Purpose and Scope

This page defines the fundamental concepts that comprise the Fabric framework's architecture. Understanding these concepts is essential for using Fabric effectively and extending its capabilities. Each concept represents a distinct component of the system with specific responsibilities, data structures, and interactions.

Fabric is designed to solve the "integration problem" of AI by organizing the fundamental units of AI—prompts, contexts, sessions, and vendor integrations—into a structured Go framework [`README.md:55-68`]().

Sources: `[README.md:55-68]()`

---

## Core Concepts Overview

Fabric's architecture centers around several primary concepts that work together to orchestrate AI interactions. The system manages the flow from user input to AI response by resolving patterns, contexts, and sessions through underlying storage and execution layers.

### Concept Relationship Diagram

This diagram bridges the "Natural Language Space" (user-facing concepts) to the "Code Entity Space" (Go structs and interfaces).

```mermaid
graph TB
    subgraph NaturalLanguageSpace
        UserInput["UserInput"]
        PatternMD["Pattern(system.md)"]
        ContextMD["Context(.md)"]
        StrategyJSON["Strategy(.json)"]
    end

    subgraph CodeEntitySpace
        Flags["cli.Flags"]
        ChatRequest["domain.ChatRequest"]
        ChatOptions["domain.ChatOptions"]
        Chatter["chat.Chatter"]
        VendorInterface["ai.Vendor"]
    end

    UserInput --> Flags
    Flags --> ChatRequest
    PatternMD --> Chatter
    ContextMD --> Chatter
    StrategyJSON --> Chatter
    
    ChatRequest --> Chatter
    Chatter --> ChatOptions
    
    ChatOptions --> VendorInterface
    VendorInterface --> ExternalAPI["ExternalAPI"]
```

Sources: `[README.md:55-68]()`, `[internal/plugins/ai/openai_compatible/providers_config.go:23-47]()`

### Key Concepts Summary Table

| Concept | Purpose | Code Entity | Storage Location | CLI Flag |
|---------|---------|-------------|------------------|----------|
| **Pattern** | Reusable AI prompt template | `string` (name) | `~/.config/fabric/patterns/*/system.md` | `-p`, `--pattern` |
| **Context** | Background knowledge snippet | `string` (name) | `~/.config/fabric/contexts/*.md` | `-C`, `--context` |
| **Session** | Conversation history | `string` (name) | `~/.config/fabric/sessions/*.json` | `--session` |
| **Vendor** | AI provider implementation | `ai.Vendor` interface | `internal/plugins/ai/` | `-V`, `--vendor` |
| **Model** | Specific AI model identifier | `string` (name) | Configuration in `.env` or `config.yaml` | `-m`, `--model` |
| **Strategy** | Prompting technique overlay | `string` (name) | `~/.config/fabric/strategies/*.json` | `--strategy` |
| **Variable** | Template substitution value | `map[string]string` | N/A | `-v`, `--variable` |

Sources: `[README.md:55-68]()`, `[internal/plugins/db/fsdb/db.go:16-36]()`

---

## Patterns

**Patterns** are the fundamental building blocks of Fabric—reusable AI prompt templates designed to solve specific tasks. Each pattern is stored in a directory containing a `system.md` file that defines the AI's identity, purpose, steps, and output format (`fsdb.PatternsEntity`).

### Pattern Storage and Loading

Patterns are organized via the filesystem database layer (`internal/plugins/db/fsdb/db.go`), where `Db` initializes `PatternsEntity` pointing to the patterns directory [`internal/plugins/db/fsdb/db.go:22-27`](). Custom pattern directories can also be configured via `CUSTOM_PATTERNS_DIRECTORY` [`internal/plugins/db/fsdb/db.go:59-67`]().

Sources: `[internal/plugins/db/fsdb/db.go:16-67]()`

---

## Contexts

**Contexts** provide persistent background information that enhances AI responses across multiple requests. Unlike patterns (which define behavioral prompts), contexts supply domain-specific reference material.

Contexts are managed via `fsdb.ContextsEntity` [`internal/plugins/db/fsdb/db.go:32-33`]() and stored as individual `.md` files in the contexts storage folder with private permissions enforced via `StorageEntity.MakePrivate` [`internal/plugins/db/fsdb/storage.go:25-31`]().

Sources: `[internal/plugins/db/fsdb/storage.go:25-31]()`, `[internal/plugins/db/fsdb/db.go:32-33]()`

---

## Sessions

**Sessions** maintain conversation history, enabling multi-turn interactions with context awareness. A session encapsulates the conversation state, including user messages and assistant responses.

### Session Implementation & Persistence

Sessions are managed programmatically via `fsdb.SessionsEntity` and represented as JSON files stored in the sessions directory [`internal/plugins/db/fsdb/db.go:29-30`](). The `StorageEntity` implementation handles atomic saves [`internal/plugins/db/fsdb/storage.go:140-160`]() and secure file permissions (`MakePrivate`) [`internal/plugins/db/fsdb/storage.go:34-56`]().

Sources: `[internal/plugins/db/fsdb/storage.go:34-56]()`, `[internal/plugins/db/fsdb/storage.go:140-160]()`, `[internal/plugins/db/fsdb/db.go:29-30]()`

---

## Vendors and Models

**Vendors** are AI provider implementations conforming to the `ai.Vendor` interface. Fabric supports a multi-provider architecture including OpenAI, Anthropic, Gemini, Azure, AWS Bedrock, and OpenAI-compatible endpoints configured through `openai_compatible.ProviderConfig` [`internal/plugins/ai/openai_compatible/providers_config.go:23-47`].

**Models** are specific AI model identifiers. The `openai_compatible.Client` handles listing models, including fetching dynamic lists from custom endpoints or fallback static lists defined in `providers_config.go` [`internal/plugins/ai/openai_compatible/providers_config.go:86-108`].

### Vendor Plugin Architecture

This diagram bridges Natural Language Space vendor definitions to code implementations.

```mermaid
classDiagram
    direction LR
    subgraph NaturalLanguageSpace
        VendorName["VendorProviderName"]
        ModelID["ModelIdentifier"]
    end

    subgraph CodeEntitySpace
        class VendorInterface {
            <<interface>>
            +GetName() string
            +GetSetupDescription() string
            +IsConfigured() bool
            +Configure() error
            +Setup() error
            +ListModels(ctx context.Context) []string
            +NeedsRawMode(modelName string) bool
        }
        
        class ProviderConfig {
            +Name string
            +BaseURL string
            +ModelsURL string
            +ImplementsResponses bool
            +WebSearchToolName string
            +EnableXSearch bool
            +SessionHeader string
            +UserAgent string
            +ApiKeyOptional bool
        }

        class OpenAICompatibleClient {
            +Client *openai.Client
            +modelsURL string
            +NewClient(ProviderConfig) *Client
            +ListModels(ctx context.Context) []string
            +fetchAbacusModels(ctx context.Context) []string
            +getStaticModels(modelsKey string) []string
        }

        VendorInterface <|-- OpenAICompatibleClient : "Implements"
        OpenAICompatibleClient *-- ProviderConfig : "Uses"
    end

    VendorName --> VendorInterface
    ModelID --> VendorInterface
```

Sources: `[internal/plugins/ai/openai_compatible/providers_config.go:23-72]()`, `[internal/plugins/ai/openai_compatible/providers_config.go:86-108]()`

---

## Strategies and Variables

**Strategies** apply additional prompting techniques (such as Chain of Thought, Tree of Thought, or Reflexion) stored as JSON files under the strategies directory.

**Variables** enable template substitution within patterns using syntax like `{{#var}}`, passed via CLI flags (`-v`, `--variable`) or environment configurations.

Sources: `[README.md:55-68]()`

---

## Data Flow and Orchestration

The system orchestrates the assembly of requests from storage entities (Patterns, Contexts, Sessions) before dispatching them to the vendor plugin [`internal/plugins/ai/openai_compatible/providers_config.go:55-72`]().

### Execution Flow Sequence

This sequence diagram connects invocation parameters in Natural Language Space to execution handlers in Code Entity Space.

```mermaid
sequenceDiagram
    participant User as "UserInput"
    participant Storage as "fsdb.StorageEntity"
    participant Chatter as "ChatterOrchestrator"
    participant Vendor as "openai_compatible.Client"
    participant ExternalAPI as "ExternalAIAPI"
    
    User->>Storage: "Load Pattern/Context/Session"
    Storage-->>Chatter: "Raw Content Bytes"
    Chatter->>Chatter: "BuildSession & Normalize Messages"
    Chatter->>Vendor: "Chat(ctx, chatRequest, chatOptions)"
    Vendor->>ExternalAPI: "API Request (/v1/chat/completions)"
    ExternalAPI-->>Vendor: "AI Response Stream"
    Vendor-->>Chatter: "StreamUpdate / Final Response"
    Chatter-->>User: "Formatted Output"
```

Sources: `[internal/plugins/db/fsdb/storage.go:162-171]()`, `[internal/plugins/ai/openai_compatible/providers_config.go:55-72]()`

---

# Page: Command-Line Interface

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

# Page: Basic Usage and Flags

# Basic Usage and Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [completions/_fabric](completions/_fabric)
- [completions/fabric.bash](completions/fabric.bash)
- [completions/fabric.fish](completions/fabric.fish)
- [internal/cli/flags.go](internal/cli/flags.go)
- [internal/cli/flags_test.go](internal/cli/flags_test.go)
- [internal/server/headers.go](internal/server/headers.go)
- [internal/server/headers_test.go](internal/server/headers_test.go)
- [internal/server/recovery.go](internal/server/recovery.go)
- [internal/server/recovery_test.go](internal/server/recovery_test.go)
- [internal/server/serve.go](internal/server/serve.go)

</details>



This page documents the core CLI flags for pattern selection, model and vendor choice, streaming, and basic execution options in Fabric. It details the `Flags` struct defined in `internal/cli/flags.go` [internal/cli/flags.go:28-74]() and the `go-flags` command-line parsing library integration [internal/cli/flags.go:20](), covering runtime configuration merging, localized help generation, and dynamic shell completions.

Sources: [internal/cli/flags.go:20-74]()

---

## Command Invocation Syntax and Input Channels

Fabric follows standard POSIX command-line conventions, accepting global configuration flags, subcommand flags, and optional input data:

```bash
fabric [FLAGS] [POSITIONAL_ARGUMENTS]
```

Input data can be supplied to the CLI through several input channels:
- **Piped Stdin**: Stream data directly into the application, e.g., `echo "input text" | fabric --pattern summarize` [internal/cli/flags.go:28-38]()
- **Positional Arguments**: Pass inline text arguments, e.g., `fabric --pattern summarize "input text"` [internal/cli/flags.go:28-48]()
- **Attachments**: Pass files or URLs via `--attachment` (`-a`) for multi-modal context [internal/cli/flags.go:34]()
- **Web Scraping**: Extract and convert web pages via `--scrape_url` (`-u`) [internal/cli/flags.go:72]()
- **YouTube Integration**: Grab transcripts and comments via `--youtube` (`-y`) [internal/cli/flags.go:60-68]()

Sources: [internal/cli/flags.go:28-72]()

---

## Flag Structure and Parsing Architecture

All command-line arguments are mapped to fields within the `Flags` struct inside `internal/cli/flags.go` using `go-flags` struct tags (`short`, `long`, `yaml`, `description`, `default`) [internal/cli/flags.go:28-74](). The `go-flags` library (`github.com/jessevdk/go-flags`) automatically handles flag parsing, type conversion, slice accumulation, and localized help text generation [internal/cli/flags.go:20]().

During initialization, the CLI parser can optionally ingest a YAML configuration file via the `--config` flag, overriding or merging default values before applying explicit command-line flags [internal/cli/flags_test.go:146-177]().

### Natural Language to Code Entity Space: Flag Parsing and Routing Architecture

The following diagram associates user invocation inputs with the underlying Go code entities responsible for parsing, validating, and routing execution.

Title: "CLI Flag Parsing and Routing Architecture"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_UserCMD["User CLI Command & Flags (-p, -m, -s)"]
        NL_Config["YAML Configuration Files"]
    end

    subgraph "CodeEntitySpace"
        Parser["go-flags Parser Library"]
        FlagsStruct["cli.Flags Struct"]
    end

    subgraph "ExecutionRoutingSpace"
        PluginReg["core.PluginRegistry"]
        FabricDb["fsdb.Db"]
    end

    NL_UserCMD --> Parser
    NL_Config --> Parser
    Parser --> FlagsStruct
    FlagsStruct --> FabricDb
    FlagsStruct --> PluginReg
```

Sources: [internal/cli/flags.go:20-74](), [internal/cli/flags_test.go:146-177]()

---

## Pattern Selection and Management

### Pattern Selection (`--pattern`)
The `--pattern` (short: `-p`) flag instructs Fabric to load a prompt template by name from the storage backend via `fabricDb.Patterns` [internal/cli/flags.go:29](). Pattern template variables are injected using the `--variable` (`-v`) flag [internal/cli/flags.go:31]().

```bash
# Select a pattern by name
fabric --pattern summarize < article.txt

# Pass structured variables to a pattern
fabric -p extract_wisdom -v=#role:expert -v=#points:30 < transcript.txt
```

Sources: [internal/cli/flags.go:29-31]()

### Discovery and Inspection Flags
- **`--listpatterns` (`-l`)**: Lists all available pattern names using the pattern storage loader [internal/cli/flags.go:42]().
- **`--readpattern`**: Prints the raw contents of the named pattern to the terminal [internal/cli/flags.go:43]().
- **`--latest` (`-n`)**: Limits listing output to the specified number of most recent patterns [internal/cli/flags.go:58]().

Sources: [internal/cli/flags.go:42-58]()

---

## Model and Vendor Selection

### Model (`--model`) and Vendor (`--vendor`)
Fabric supports multi-vendor AI providers. The `--model` (`-m`) flag selects the target model [internal/cli/flags.go:50](), while `--vendor` (`-V`) specifies the provider namespace [internal/cli/flags.go:51]().

- **`--listmodels` (`-L`)**: Queries registered vendors to display available models [internal/cli/flags.go:44]().

### Natural Language to Code Entity Space: Model Discovery and Resolution

Title: "Model Discovery and Resolution Flow"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Query["User requests model list (-L)"]
        NL_ModelSelect["User selects model (-m) and vendor (-V)"]
    end

    subgraph "CodeEntitySpace"
        FlagsStruct["cli.Flags Struct"]
        PluginRegistry["core.PluginRegistry"]
    end

    NL_Query --> FlagsStruct
    FlagsStruct --> PluginRegistry

    NL_ModelSelect --> FlagsStruct
    FlagsStruct --> PluginRegistry
```

Sources: [internal/cli/flags.go:44-51]()

---

## Output and Generation Parameters

### Sampling and Behavior Tuning
Generation parameters map directly to model configuration requests during runtime execution via `Flags` fields [internal/cli/flags.go:36-41]().

| CLI Flag | Struct Field | Default | Description |
|---|---|---|---|
| `-t`, `--temperature` | `Temperature` | `0.7` | Controls generation randomness [internal/cli/flags.go:36](). |
| `-T`, `--topp` | `TopP` | `0.9` | Nucleus sampling probability threshold [internal/cli/flags.go:37](). |
| `-P`, `--presencepenalty` | `PresencePenalty` | `0.0` | Penalizes repeated tokens [internal/cli/flags.go:39](). |
| `-F`, `--frequencypenalty` | `FrequencyPenalty` | `0.0` | Penalizes frequent tokens [internal/cli/flags.go:41](). |
| `-r`, `--raw` | `Raw` | `false` | Bypasses parameter normalization for OpenAI-compatible providers [internal/cli/flags.go:40](). |

Sources: [internal/cli/flags.go:36-41]()

### Output Handling Flags
- **`--stream` (`-s`)**: Enables real-time streaming updates from the model [internal/cli/flags.go:38]().
- **`--output` (`-o`)**: Redirects output persistence to a designated file path [internal/cli/flags.go:54]().
- **`--copy` (`-c`)**: Copies the final generated response text to the system clipboard [internal/cli/flags.go:49]().

Sources: [internal/cli/flags.go:38](), [internal/cli/flags.go:49](), [internal/cli/flags.go:54]()

---

## Shell Completion and Dynamic Querying

Fabric includes integration for bash, zsh, and fish shells [completions/_fabric:1-127](), [completions/fabric.fish:1-113](), [completions/fabric.bash:1-144](). These completion scripts query the CLI at runtime utilizing the hidden `--shell-complete-list` flag [completions/fabric.bash:20-24]() to dynamically fetch lists of available patterns, models, vendors, contexts, and sessions.

Sources: [completions/_fabric:1-127](), [completions/fabric.fish:1-113](), [completions/fabric.bash:1-144]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [completions/_fabric](completions/_fabric)
- [completions/fabric.bash](completions/fabric.bash)
- [completions/fabric.fish](completions/fabric.fish)
- [docs/YouTube-Processing.md](docs/YouTube-Processing.md)
- [docs/images/svelte-preview.png](docs/images/svelte-preview.png)
- [internal/cli/configuration.go](internal/cli/configuration.go)
- [internal/cli/extensions.go](internal/cli/extensions.go)
- [internal/cli/flags.go](internal/cli/flags.go)
- [internal/cli/management.go](internal/cli/management.go)
- [internal/cli/setup_server.go](internal/cli/setup_server.go)
- [internal/cli/setup_server_test.go](internal/cli/setup_server_test.go)

</details>



## Purpose and Scope

This page documents Fabric's configuration system, detailing how settings are prioritized, loaded, and merged across command-line arguments, persistent YAML configuration files, environment variables, and per-pattern model mappings. It covers core implementation mechanics including type conversion routines (`assignWithConversion`), YAML merging logic, setup workflows via `cli.Flags` [internal/cli/flags.go:28-74](), and environment initialization handlers.

Sources: [internal/cli/flags.go:28-74]()

---

## Configuration Priority Hierarchy

Fabric resolves configuration settings through a strictly defined precedence hierarchy. Higher priority sources override lower ones during initialization.

### Configuration Resolution Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLIArgs["CLI Arguments"]
        ConfigFile["YAML Configuration File"]
        EnvFile[".env Environment File"]
        Defaults["Hardcoded System Defaults"]
    end

    subgraph "CodeEntitySpace"
        CLIArgs --> ParseFlags["go-flags parsing"]
        ParseFlags --> FlagsStruct["cli.Flags Struct"]
        
        ConfigFile --> LoadYAML["loadYAMLConfig()"]
        LoadYAML --> Unmarshal["yaml.Unmarshal()"]
        
        EnvFile --> LoadEnv["os.Getenv()"]
        LoadEnv --> ServerEnv["setup_server.go Fallbacks"]
        
        Defaults --> StructTags["struct tags default"]
        StructTags --> FlagsStruct
        
        LoadYAML --> MergeLogic["assignWithConversion()"]
        FlagsStruct --> MergeLogic
        MergeLogic --> FinalFlags["Finalized cli.Flags"]
    end

    FinalFlags --> Chatter["Chatter.Send()"]
```
*Figure 1: Architecture bridging natural language configuration inputs to `cli.Flags` and execution code entities.*

**Precedence Order:**
1. **CLI Flags**: Parsed directly from `os.Args` via the `go-flags` library into the `cli.Flags` struct [internal/cli/flags.go:28-74]().
2. **YAML Configuration File**: Loaded via configuration loaders from either default or custom paths, mapped using struct tags.
3. **Environment Variables**: Loaded from the `.env` file during initialization or read via `os.Getenv` fallbacks [internal/cli/setup_server.go:31-36]().
4. **Hardcoded Defaults**: Defined via `default` struct tags on the `cli.Flags` struct [internal/cli/flags.go:28-74]().

Sources: [internal/cli/flags.go:28-74](), [internal/cli/setup_server.go:31-36]()

---

## YAML Merging and Type Conversion (`assignWithConversion`)

When Fabric initializes, it tracks which flags were explicitly set via command-line arguments. For any flag *not* explicitly provided on the CLI, the configuration loader checks the parsed YAML configuration mapping and merges values using type-safe conversion routines.

### Initialization and Merging Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserCmd["User Command Line Input"]
        YAMLData["YAML Configuration Map"]
    end

    subgraph "CodeEntitySpace"
        UserCmd --> ScanArgs["reflect.TypeOf(cli.Flags{}) and os.Args Scan"]
        ScanArgs --> TrackUsed["Populate usedFlags map"]
        
        YAMLData --> UnmarshalYAML["yaml.Unmarshal()"]
        UnmarshalYAML --> LoopFields["Iterate Flags struct fields"]
        
        LoopFields --> CheckUsed{"Field in usedFlags?"}
        CheckUsed -- Yes --> SkipYAML["Retain CLI Value"]
        CheckUsed -- No --> CallConvert["assignWithConversion()"]
        
        CallConvert --> CastTypes["Cast YAML interface to target type"]
        CastTypes --> AssignField["Populate Flags struct field"]
    end

    SkipYAML --> Finalize["Return cli.Flags"]
    AssignField --> Finalize
```
*Figure 2: Data flow for YAML merging and type conversion into the `cli.Flags` structure.*

### Implementation Details
*   **Type Conversion (`assignWithConversion`)**: Because YAML unmarshals values into generic `interface{}` maps, type conversion routines inspect destination field types and safely cast integers, floats, booleans, and strings defined across fields in `cli.Flags` [internal/cli/flags.go:28-74]().
*   **Flag Tracking via Reflection**: Reflection scans ensure that user-provided CLI arguments take absolute precedence over persistent YAML entries or default values.

Sources: [internal/cli/flags.go:28-74]()

---

## Per-Pattern Model Mapping and Defaults

Fabric supports per-pattern configurations and model overrides, enabling users to bind specific AI models, vendors, or parameters (such as temperature and top-p) to individual patterns. 

These mappings are managed through default configurations and pattern-specific metadata, allowing workflows to dynamically adjust provider behavior without explicit command-line repetition. Users can interactively modify default model mappings via `registry.Defaults.Setup()` [internal/cli/configuration.go:19-25]().

Sources: [internal/cli/flags.go:28-74](), [internal/cli/configuration.go:7-28]()

---

## Environment Variables and Setup Process

Sensitive credentials, server properties, and provider endpoints are managed via environment variables stored in `~/.config/fabric/.env`. The application validates and ensures the presence of this file during early initialization. 

Runtime environment updates fallback gracefully if parameters are omitted from command flags [internal/cli/setup_server.go:31-36](). For instance, server API keys and CORS origins verify `os.Getenv` parameters when corresponding command-line flags are left blank [internal/cli/setup_server.go:31-36]().

Sources: [internal/cli/flags.go:28-74](), [internal/cli/setup_server.go:31-36]()

---

## Configuration and Management Commands

Targeted flags allow users to reconfigure specific subsystems without running the full interactive setup:
*   `--setup`: Triggers initialization and environment checks via `registry.Setup()` [internal/cli/setup_server.go:19-22]().
*   `--serve` / `--serveOllama`: Binds and runs the REST API server with custom configurations [internal/cli/setup_server.go:44-54]().
*   `--updatepatterns`: Populates the database with updated patterns via `registry.PatternsLoader.PopulateDB()` [internal/cli/configuration.go:10-17]().
*   `--changeDefaultModel`: Interactively modifies default model mappings via `registry.Defaults.Setup()` [internal/cli/configuration.go:19-25]().

Sources: [internal/cli/flags.go:28-74](), [internal/cli/setup_server.go:19-54](), [internal/cli/configuration.go:7-28]()

---

# Page: Output Options and Notifications

# Output Options and Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/chatfmt/messages.go](internal/chatfmt/messages.go)
- [internal/chatfmt/messages_test.go](internal/chatfmt/messages_test.go)
- [internal/cli/chat.go](internal/cli/chat.go)
- [internal/cli/output.go](internal/cli/output.go)
- [internal/cli/output_test.go](internal/cli/output_test.go)
- [internal/cli/prompt_export.go](internal/cli/prompt_export.go)
- [internal/cli/prompt_export_test.go](internal/cli/prompt_export_test.go)
- [internal/core/chatter.go](internal/core/chatter.go)
- [internal/core/chatter_test.go](internal/core/chatter_test.go)
- [internal/core/plugin_registry_test.go](internal/core/plugin_registry_test.go)
- [internal/domain/domain.go](internal/domain/domain.go)
- [internal/plugins/ai/perplexity/perplexity.go](internal/plugins/ai/perplexity/perplexity.go)

</details>



## Purpose and Scope
This page documents all output destinations available in the Fabric CLI and REST API after a model response is received: `stdout` streaming, file writing, clipboard copying, audio (TTS) file output, prompt exports, desktop notifications, automated file modifications, and result formatting. It covers the relevant flags, their implementation, and the notification system configuration.
Sources: `[internal/cli/chat.go:77-134]()`, `[internal/cli/output.go:15-70]()`

---

## Overview of Output Dispatch

After `core.Chatter.Send` returns a result, `handleChatProcessing` (`[internal/cli/chat.go:20-134]()`) dispatches that result to one or more output destinations in a fixed sequence. Each destination is controlled by a dedicated flag.

**Output dispatch order in `handleChatProcessing`:**

1. **Print to stdout**: Occurs if the content was not already streamed or if thinking was suppressed `[internal/cli/chat.go:91-99]()`.
2. **Copy to clipboard (`-c`)**: Uses the system clipboard via `CopyToClipboard` `[internal/cli/output.go:15-20]()`.
3. **Write to file (`-o`)**: Writes text or binary audio data to a specified path via `CreateOutputFile` or `CreateAudioOutputFile` `[internal/cli/output.go:22-63]()`.
4. **Send desktop notification (`--notification`)**: Triggers a system alert or custom command via `sendNotification` `[internal/cli/chat.go:126-131]()`.

Title: "FabricCLIOutputDispatchFlow"
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        N1["OutputResult"]
        N2["StreamOutput"]
        N3["ClipboardCopy"]
        N4["FileWrite"]
        N5["NotificationAlert"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        C1["session.GetLastMessage"]
        C2["core.Chatter.Send"]
        C3["cli.CopyToClipboard"]
        C4["cli.CreateOutputFile"]
        C5["cli.sendNotification"]
    end

    N1 --> C1
    N2 --> C2
    N3 --> C3
    N4 --> C4
    N5 --> C5
```
Sources: `[internal/cli/chat.go:77-134]()`, `[internal/cli/output.go:15-63]()`

---

## Flag Reference and Code Mapping

Output-related flags determine how responses are rendered and delivered.

| Flag | Short | Type | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `--output` | `-o` | `string` | `""` | Write result to a file path `[internal/cli/chat.go:107]()` |
| `--output-session` | — | `bool` | `false` | Write entire session history instead of just last message `[internal/cli/chat.go:108]()` |
| `--copy` | `-c` | `bool` | `false` | Copy result to system clipboard `[internal/cli/chat.go:101]()` |
| `--print-prompt` | `-p` | `bool` | `false` | Export the fully rendered prompt instead of running inference `[internal/cli/prompt_export.go:17]()` |
| `--notification` | — | `bool` | `false` | Send desktop notification on completion `[internal/cli/chat.go:126]()` |
| `--notification-command` | — | `string` | `""` | Custom shell command for notifications `[internal/cli/chat.go:175]()` |
| `--stream` | `-s` | `bool` | `false` | Stream response to stdout `[internal/core/chatter.go:26]()` |
| `--quiet` | — | `bool` | `false` | Suppress all output except the final result `[internal/domain/domain.go:55]()` |

Title: "AssociationOfCLIFlagsToCodeEntities"
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        F1["OutputFlag"]
        F2["CopyFlag"]
        F3["OutputSessionFlag"]
        F4["NotificationFlag"]
        F5["NotificationCommandFlag"]
        F6["PrintPromptFlag"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        H1["cli.CreateOutputFile"]
        H2["cli.CreateAudioOutputFile"]
        H3["cli.CopyToClipboard"]
        H4["cli.sendNotification"]
        H5["cli.handlePromptExport"]
    end

    F1 --> H1
    F1 --> H2
    F2 --> H3
    F3 --> H1
    F4 --> H4
    F5 --> H4
    F6 --> H5
```
Sources: `[internal/cli/output.go:15-70]()`, `[internal/cli/chat.go:101-131]()`, `[internal/cli/prompt_export.go:15-35]()`

---

## Standard Output and Streaming

When streaming is active (`--stream`), token-by-token printing to `stdout` is managed directly during generation in `core.Chatter.Send` `[internal/core/chatter.go:131-200]()`. Content chunks are printed unless `Quiet` mode or thinking suppression is active `[internal/core/chatter.go:167-173]()`.

### Thinking Suppression
If `SuppressThink` is active, the `Chatter` filters thinking blocks from real-time display chunks `[internal/core/chatter.go:167-173]()`. The CLI then prints the cleaned result at conclusion `[internal/cli/chat.go:91-99]()`.

Sources: `[internal/core/chatter.go:131-200]()`, `[internal/cli/chat.go:91-99]()`

---

## File Output (`-o` / `--output`)

`handleChatProcessing` manages file creation via `CreateOutputFile` or `CreateAudioOutputFile` `[internal/cli/chat.go:107-124]()`.

### Text and Session Output
`CreateOutputFile` `[internal/cli/output.go:22-42]()` handles standard text responses.
* **Overwrite Protection**: Prevents accidental overwrites by checking `os.Stat` `[internal/cli/output.go:23-26]()`.
* **Formatting**: Appends a trailing newline if missing `[internal/cli/output.go:33-35]()`.
* **Session History**: The `--output-session` flag serializes the entire conversation history via `session.String()` to the file `[internal/cli/chat.go:108-110]()`.

### Audio Output (TTS)
If a Text-to-Speech (TTS) model is detected via `isTTSModel` `[internal/cli/chat.go:47]()` and an audio format extension (e.g., `.wav`) is provided in `--output` `[internal/cli/output.go:65-70]()`, the system switches to binary output mode.
* **Validation**: Fabric ensures a TTS model is used when an audio output file is specified `[internal/cli/chat.go:49-57]()`.
* **Binary Writing**: `CreateAudioOutputFile` `[internal/cli/output.go:45-63]()` writes raw bytes to disk, defaulting to `.wav` if no extension is present `[internal/cli/output.go:46-48]()`.

Sources: `[internal/cli/output.go:22-70]()`, `[internal/cli/chat.go:46-124]()`

---

## Prompt Export (`--print-prompt`)

When `--print-prompt` (`-p`) is specified, Fabric bypasses network inference entirely and renders the complete prompt message sequence that would have been sent to the LLM.

### Implementation Flow
* **Flag Validation**: `validatePromptExportFlags` ensures that incompatible flags (such as `--dry-run`, `--output-session`, `--workflow`, or audio output extensions) are rejected `[internal/cli/prompt_export.go:37-51]()`.
* **Prompt Assembly**: `renderPromptExport` builds the chat request, resolves patterns and contexts, and formats the resultant message objects `[internal/cli/prompt_export.go:53-85]()`.
* **Formatting**: Messages are formatted using `chatfmt.FormatMessages`, which renders role headers (`System:`, `User:`, `Assistant:`) followed by content sections `[internal/chatfmt/messages.go:12-37]()`.
* **Destination Dispatch**: `handlePromptExport` writes the rendered prompt to `stdout`, or optionally to a file via `CreateOutputFile` and/or the system clipboard if `--copy` is passed `[internal/cli/prompt_export.go:15-35]()`.

Sources: `[internal/cli/prompt_export.go:15-85]()`, `[internal/chatfmt/messages.go:12-37]()`

---

## Clipboard (`-c` / `--copy`)

`CopyToClipboard` `[internal/cli/output.go:15-20]()` utilizes `github.com/atotto/clipboard` to write text to the host system's clipboard. It runs as a post-processing step following stdout printing or prompt exporting `[internal/cli/chat.go:101-105]()`, `[internal/cli/prompt_export.go:31-33]()`.

Sources: `[internal/cli/output.go:15-20]()`, `[internal/cli/chat.go:101-105]`, `[internal/cli/prompt_export.go:31-33]()`

---

## Notifications and Configuration

The notification system provides cross-platform desktop alerts or custom command execution upon completion `[internal/cli/chat.go:154-197]()`.

### Custom Commands (`--notification-command`)
The `--notification-command` flag executes custom shell scripts via `exec.Command("sh", "-c", ...)` `[internal/cli/chat.go:182]()`.
* **Arguments**: The title is passed as `$1` and the message as `$2` `[internal/cli/chat.go:182]()`.
* **Security**: Title and message are passed through sanitization to prevent command injection `[internal/cli/chat.go:180-182]()`.

### Notification Content Logic
* **Title**: Uses localized strings like `fabric_command_complete` or incorporates the pattern name if specified `[internal/cli/chat.go:155-159]()`.
* **Message**: Truncated at 100 code points with newlines replaced by spaces `[internal/cli/chat.go:161-173]()`.

Sources: `[internal/cli/chat.go:154-197]()`

---

# Page: Internationalization and Language Support

# Internationalization and Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/i18n-variants.md](docs/i18n-variants.md)
- [docs/i18n.md](docs/i18n.md)
- [internal/i18n/i18n.go](internal/i18n/i18n.go)
- [internal/i18n/i18n_variants_test.go](internal/i18n/i18n_variants_test.go)
- [internal/i18n/locales/ar-BH.json](internal/i18n/locales/ar-BH.json)
- [internal/i18n/locales/ar-SA.json](internal/i18n/locales/ar-SA.json)
- [internal/i18n/locales/de.json](internal/i18n/locales/de.json)
- [internal/i18n/locales/en.json](internal/i18n/locales/en.json)
- [internal/i18n/locales/es.json](internal/i18n/locales/es.json)
- [internal/i18n/locales/fa.json](internal/i18n/locales/fa.json)
- [internal/i18n/locales/fr.json](internal/i18n/locales/fr.json)
- [internal/i18n/locales/it.json](internal/i18n/locales/it.json)
- [internal/i18n/locales/ja.json](internal/i18n/locales/ja.json)
- [internal/i18n/locales/pl.json](internal/i18n/locales/pl.json)
- [internal/i18n/locales/pt-BR.json](internal/i18n/locales/pt-BR.json)
- [internal/i18n/locales/pt-PT.json](internal/i18n/locales/pt-PT.json)
- [internal/i18n/locales/tr.json](internal/i18n/locales/tr.json)
- [internal/i18n/locales/zh.json](internal/i18n/locales/zh.json)

</details>



This page explains Fabric's internationalization (i18n) system, detailing its multi-language translation framework, supported languages, locale detection priority, BCP 47 normalization, error handling, and language-specific response enforcement.

---

## Overview and Scope

Fabric's i18n system provides multi-language support for all user-facing text, ensuring a native experience across global environments. It translates:
- CLI flag descriptions and help messages `[internal/cli/help.go:16-102]()`
- Setup prompts during configuration commands `[internal/i18n/locales/en.json:53-84]()`
- Error messages and operational warnings `[internal/i18n/locales/en.json:93-107]()`
- Status messages and CLI notifications `[internal/i18n/locales/en.json:101-103]()`
- Plugin configuration prompts for vendors (e.g., Azure, Bedrock, Anthropic) `[internal/i18n/locales/en.json:19-51]()`
- Stream updates and token usage metadata displays `[internal/i18n/locales/en.json:103]()`

The framework supports multiple languages with intelligent fallback chains and regional variant handling.

Sources: `[internal/i18n/locales/en.json:1-103]`, `[internal/cli/help.go:16-102]`, `[internal/i18n/locales/zh.json:1-104]`

---

## Supported Languages

Fabric defines its translations within dedicated JSON locale files embedded directly into the Go binary.

| Language Code | Language Name | Locale File | Default Regional Variant |
|--------------|---------------|-------------|--------------------------|
| `en` | English | `en.json` | `en-US` |
| `es` | Spanish | `es.json` | `es-ES` |
| `fr` | French | `fr.json` | `fr-FR` |
| `de` | German | `de.json` | `de-DE` |
| `it` | Italian | `it.json` | `it-IT` |
| `pt-BR` | Brazilian Portuguese | `pt-BR.json` | `pt-BR` (Default for `pt`) |
| `pt-PT` | European Portuguese | `pt-PT.json` | `pt-PT` |
| `ja` | Japanese | `ja.json` | `ja-JP` |
| `zh` | Chinese | `zh.json` | `zh-CN` |
| `fa` | Persian (Farsi) | `fa.json` | `fa-IR` |
| `pl` | Polish | `pl.json` | `pl-PL` |
| `tr` | Turkish | `tr.json` | `tr-TR` |

Sources: `[internal/i18n/i18n.go:30-42]`, `[internal/i18n/locales/pt-BR.json:1-10]`, `[internal/i18n/locales/pt-PT.json:1-10]`, `[internal/i18n/locales/fa.json:1-10]`, `[internal/i18n/locales/tr.json:1-10]`

---

## I18n System Architecture

The `i18n` package handles translation lookup, initialization, and runtime fallback logic.

### Implementation Details
- **Embedded Locales**: All translation dictionaries are located in `internal/i18n/locales/*.json` and bundled using Go's `go:embed` directive into `localeFS` `[internal/i18n/i18n.go:20-21]()`.
- **Initialization & Thread Safety**: The `Init` function normalizes the locale and loads the required messages `[internal/i18n/i18n.go:51-61]()`. Thread-safe initialization is enforced using `sync.Once` via `initOnce` `[internal/i18n/i18n.go:105-112]()`.
- **Translation Lookup**: The `T()` function retrieves localized strings by `messageID`. The `TranslatedHelpWriter` leverages this mapping to render translated flag descriptions `[internal/cli/help.go:103-142]()`.
- **Dynamic Retrieval**: If a requested locale is missing from the embedded assets, `downloadLocale` fetches the bundle from remote sources into the local configuration path `[internal/i18n/i18n.go:85-91]()`, `[internal/i18n/i18n.go:124-141]()`.

### Translation System Architecture and Data Flow

Title: "TranslationSystemArchitectureAndDataFlow"
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UI_Flags["CLI Flags & Setup Prompts"]
        LocStrings["Localized Messages"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        TFunc["i18n.T()"]
        Loader["i18n.Init()"]
        Embedded["i18n.localeFS"]
        InitOnce["i18n.initOnce"]
        HelpWriter["cli.TranslatedHelpWriter"]
        BedrockPlugin["bedrock.RunSetup()"]
    end
    
    subgraph LocaleFiles["Locale Files"]
        EN["internal/i18n/locales/en.json"]
        ES["internal/i18n/locales/es.json"]
        ZH["internal/i18n/locales/zh.json"]
        PTBR["internal/i18n/locales/pt-BR.json"]
        PL["internal/i18n/locales/pl.json"]
    end
    
    UI_Flags --> TFunc
    LocStrings --> TFunc
    
    TFunc --> InitOnce
    InitOnce --> Loader
    Loader --> Embedded
    Embedded --> EN
    Embedded --> ES
    Embedded --> ZH
    Embedded --> PTBR
    Embedded --> PL
    
    HelpWriter -->|"calls i18n.T()"| TFunc
    BedrockPlugin -->|"calls i18n.T()"| TFunc
```
*Figure 1: Bridging Natural Language Space to Code Entity Space for I18n Translation Flow*

Sources: `[internal/i18n/i18n.go:20-112]`, `[internal/cli/help.go:101-112]`, `[internal/i18n/locales/en.json:1-100]`

---

## Language Selection and Detection

### Locale Detection Priority
When no explicit language flag is provided, `getPreferredLocale` scans environment variables in the following sequence `[internal/i18n/i18n.go:49-53]()`:
1. `LC_ALL`
2. `LC_MESSAGES`
3. `LANG`

### User-Specified Language Override
Users can explicitly select a language via the `--language` or `-g` flag `[internal/cli/help.go:56]()`. Inputs pass through `normalizeToBCP47` to standardize casing, underscores, and hyphens `[internal/i18n/i18n.go:182-206]()`.

### Normalization and Fallback Chain
Regional fallbacks are managed via `defaultLanguageVariants` (e.g., mapping base Portuguese `pt` to `pt-BR`) `[internal/i18n/i18n.go:30-31]()`. 

The resolution order executed by `getLocaleCandidates` follows `[internal/i18n/i18n.go:207]()`:
1. Specific locale variant (e.g., `pt-PT`).
2. Base language identifier (e.g., `pt`).
3. Default regional mapping (e.g., `pt-BR`).
4. Hardcoded fallback to English (`en`).

Sources: `[internal/i18n/i18n.go:30-55]`, `[internal/i18n/i18n.go:182-207]`, `[internal/cli/help.go:56]`

---

## Language-Specific Response Enforcement

Fabric can compel downstream AI models to generate output in the user's selected language regardless of pattern prompt language by appending an enforcement directive during session generation.

### Response Language Enforcement and Code Entities

Title: "LanguageEnforcementFlow"
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserInput["User Input --language ja"]
        TargetLang["Target Language Instruction"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        BuildSession["chatter.BuildSession()"]
        I18nLookup["i18n.T('chatter_prompt_enforce_response_language')"]
        PromptBuilder["Prompt Construction Engine"]
        AIVendor["ai.Vendor Interface"]
    end
    
    UserInput --> BuildSession
    BuildSession --> I18nLookup
    I18nLookup -->|"Injects enforcement string"| PromptBuilder
    PromptBuilder --> AIVendor
    AIVendor -->|"Returns localized response"| UserInput
```
*Figure 2: Bridging Natural Language Space to Code Entity Space for Language Enforcement*

The localization template ensures section headers and structural titles are also localized, as demonstrated by the Chinese enforcement template:
`"chatter_prompt_enforce_response_language": "%s\n\n重要：首先，请使用用户输入执行此提示中提供的指令。其次，请确保您的整个最终回复（包括执行指令时生成的任何章节标题或标题）仅使用 %s 语言撰写。"` `[internal/i18n/locales/zh.json:104]()`

Sources: `[internal/i18n/locales/en.json:104]`, `[internal/i18n/locales/ja.json:104]`, `[internal/i18n/locales/zh.json:104]`

---

## Translation Key Structure

Translation keys are grouped into functional domain prefixes. The CLI flag translation mapping is defined in `flagDescriptionMap` `[internal/cli/help.go:16-102]()`.

| Prefix | Functional Domain | Example Key |
|--------|------------------|-------------|
| `chatter_` | Core Chat Engine | `chatter_error_empty_response` `[internal/i18n/locales/en.json:93]()` |
| `bedrock_` | AWS Bedrock Plugin | `bedrock_setup_choose_region` `[internal/i18n/locales/en.json:74]()` |
| `azure_` | Azure AI Plugin | `azure_api_key_required` `[internal/i18n/locales/en.json:19]()` |
| `azureaigateway_` | Azure APIM Gateway | `azureaigateway_gateway_url_required` `[internal/i18n/locales/en.json:40]()` |
| `attachment_`| File Handling | `attachment_file_not_exist` `[internal/i18n/locales/en.json:10]()` |
| `codex_` | Codex/ChatGPT Plugin | `codex_auth_base_url_question` `[internal/i18n/locales/en.json:115]()` |

Sources: `[internal/i18n/locales/en.json:10-115]`, `[internal/cli/help.go:16-102]`

---

## Error and Status Handling

Runtime errors leverage `getErrorMessage` to safely resolve strings during startup phases, falling back safely to English if lookups fail `[internal/i18n/i18n.go:146-167]()`.

### Localized Error Examples

| Key | English | Chinese (`zh`) | Polish (`pl`) |
|-----|---------|----------------|---------------|
| `chatter_error_find_context` | `"could not find context %s: %v"` `[internal/i18n/locales/en.json:94]()` | `"找不到上下文 %s：%v"` `[internal/i18n/locales/zh.json:94]()` | `"nie można znaleźć kontekstu %s: %v"` `[internal/i18n/locales/pl.json:94]()` |
| `attachment_file_not_exist` | `"file %s does not exist"` `[internal/i18n/locales/en.json:10]()` | `"文件 %s 不存在"` `[internal/i18n/locales/zh.json:10]()` | `"plik %s nie istnieje"` `[internal/i18n/locales/pl.json:10]()` |
| `anthropic_stream_error` | `"Stream error: %v"` `[internal/i18n/locales/en.json:5]()` | `"流式传输错误：%v"` `[internal/i18n/locales/zh.json:5]()` | `"Błąd strumienia: %v"` `[internal/i18n/locales/pl.json:5]()` |

Sources: `[internal/i18n/i18n.go:146-167]`, `[internal/i18n/locales/en.json:5-94]`, `[internal/i18n/locales/zh.json:5-94]`, `[internal/i18n/locales/pl.json:5-94]`

---

# Page: Advanced CLI Features

# Advanced CLI Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cli/listing.go](internal/cli/listing.go)
- [internal/cli/transcribe.go](internal/cli/transcribe.go)
- [internal/domain/think.go](internal/domain/think.go)
- [internal/domain/think_test.go](internal/domain/think_test.go)
- [internal/domain/thinking.go](internal/domain/thinking.go)
- [internal/plugins/ai/azure/azure.go](internal/plugins/ai/azure/azure.go)
- [internal/plugins/ai/azure/azure_test.go](internal/plugins/ai/azure/azure_test.go)
- [internal/plugins/ai/azure_entra/azure_entra.go](internal/plugins/ai/azure_entra/azure_entra.go)
- [internal/plugins/ai/dryrun/dryrun.go](internal/plugins/ai/dryrun/dryrun.go)
- [internal/plugins/ai/models.go](internal/plugins/ai/models.go)
- [internal/plugins/ai/models_test.go](internal/plugins/ai/models_test.go)
- [internal/plugins/ai/openai/chat_completions.go](internal/plugins/ai/openai/chat_completions.go)
- [internal/util/groups_items.go](internal/util/groups_items.go)
- [internal/util/utils.go](internal/util/utils.go)

</details>



This page covers advanced Fabric CLI features that provide fine-grained control over AI interactions, debugging capabilities, pattern inspection, reasoning controls, model discovery caching, file management parsing, and auxiliary listing functions. For basic CLI usage, see [Basic Usage and Flags](). For configuration management fundamentals, see [Configuration System]().

---

## Debug and Development Features

### Dry Run Mode

The `--dry-run` flag allows users to preview the exact prompt and configuration that would be sent to the AI model without consuming API credits or making network requests. This is invaluable for debugging patterns, verifying input formatting, and testing variable substitution.

```bash
echo "test input" | fabric --dry-run -p summarize
```

**Implementation Flow:**

Title: "DryRunModeExecutionFlow"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserAction["UserDryRunRequest"]
    end

    subgraph "CodeEntitySpace"
        Flags["cli.Flags"]
        DryRunClient["dryrun.Client"]
        ConstructRequest["dryrun.Client.constructRequest"]
        FormatOptions["dryrun.Client.formatOptions"]
        SendStream["dryrun.Client.SendStream"]
    end
    
    UserAction --> Flags
    Flags -- "internal/cli/flags.go" --> SendStream
    SendStream --> ConstructRequest
    ConstructRequest --> FormatOptions
    ConstructRequest -- "internal/plugins/ai/dryrun/dryrun.go" --> DryRunClient
```

The dry-run check occurs in the execution layer. When dry-run is enabled, the system routes requests to `dryrun.Client` defined in `internal/plugins/ai/dryrun/dryrun.go` [internal/plugins/ai/dryrun/dryrun.go:18-24](). 

The `dryrun.Client` implements `Send` and `SendStream` to return a simulated response [internal/plugins/ai/dryrun/dryrun.go:72-102](). It formats the request components into a human-readable string via `constructRequest` [internal/plugins/ai/dryrun/dryrun.go:63-70]() and `formatOptions` [internal/plugins/ai/dryrun/dryrun.go:30-61](), including options like `Model`, `Temperature`, `TopP`, `PresencePenalty`, `FrequencyPenalty`, `ModelContextLength`, `Search`, `SearchLocation`, `ImageFile`, `Thinking`, and `SuppressThink` parameters [internal/plugins/ai/dryrun/dryrun.go:34-58]().

Sources: [internal/plugins/ai/dryrun/dryrun.go:1-110]()

### Pattern Content Inspection

The `--readpattern` flag allows users to print the raw contents of a specific pattern directly to the terminal without executing it [internal/cli/listing.go:32-35]().

```bash
fabric --readpattern summarize
```

This feature inspects pattern storage via `handleListingCommands` in `internal/cli/listing.go` [internal/cli/listing.go:17-36]() and prints system instructions and pattern structure before execution.

Sources: [internal/cli/listing.go:17-36]()

---

## Reasoning and "Thinking" Control

Modern LLMs support internal reasoning or "thinking" steps. Fabric provides flags to control how these steps are requested and displayed.

### Thinking Levels

Fabric defines a `ThinkingLevel` type and associated token budgets to request specific reasoning depths from supporting vendors [internal/domain/thinking.go:3-11]().

*   **`--thinking`**: Sets the reasoning level (`off`, `low`, `medium`, `high`) [internal/domain/thinking.go:7-11]().
*   **Token Budgets**: Standardized token budgets are mapped to levels: `low` (`1024`), `medium` (`2048`), and `high` (`4096`) tokens [internal/domain/thinking.go:15-29](). These are stored in the `ThinkingBudgets` map [internal/domain/thinking.go:25-29]().

The `openai.Client` converts the `ThinkingLevel` from `domain.ChatOptions` into a `ReasoningEffort` parameter for the OpenAI API request if the `Raw` option is not set [internal/plugins/ai/openai/chat_completions.go:107-109]().

Sources: [internal/domain/thinking.go:1-29](), [internal/plugins/ai/openai/chat_completions.go:107-109]()

### Thinking Suppression

Users can prevent internal reasoning blocks from appearing in the final output using `--suppress-think`, along with thinking tags.

**Thinking Block Removal Logic:**
When thinking suppression is enabled, the system uses `StripThinkBlocks` [internal/domain/think.go:16-32](). This function utilizes a cached regular expression stored in `regexCache` under a `sync.Mutex` lock (`cacheMutex`) to identify and remove content between start and end tags [internal/domain/think.go:8-32]().

Title: "ThinkingSuppressionLogicAndCodeEntities"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ThinkTagRemoval["ThinkingTagRemovalRequest"]
    end

    subgraph "CodeEntitySpace"
        StripThinkBlocks["domain.StripThinkBlocks"]
        RegexCache["domain.regexCache"]
        CacheMutex["domain.cacheMutex"]
    end

    ThinkTagRemoval --> StripThinkBlocks
    StripThinkBlocks -- "internal/domain/think.go" --> CacheMutex
    CacheMutex --> RegexCache
```

Sources: [internal/domain/think.go:1-32](), [internal/domain/think_test.go:1-19]()

---

## Image Generation and Listing Commands

Fabric supports image generation through integrated AI providers when configured with appropriate flags specifying output file paths and parameters.

*   **`--image-file <path>`**: Specifies the output path for the generated image [internal/plugins/ai/dryrun/dryrun.go:48-50]().
*   **Listing Commands**: Commands like `--list-vendors`, `--list-all-models`, `--list-gemini-voices`, and `--list-transcription-models` handle discovery and listing of supported auxiliary options [internal/cli/listing.go:95-109]().

Sources: [internal/plugins/ai/dryrun/dryrun.go:48-50](), [internal/cli/listing.go:95-112]()

---

## Model Discovery and Caching

Fabric implements a model discovery and caching architecture managed by `VendorsModels` and `GroupsItemsSelector` to retrieve, sort, and cache available models across all configured AI providers [internal/plugins/ai/models.go:12-18](), [internal/util/groups_items.go:35-40]().

### Architecture of Model Discovery

When listing models or resolving names, the system aggregates available models into `VendorsModels` [internal/plugins/ai/models.go:12-18](). It supports case-insensitive queries via `FindModelNameCaseInsensitive` [internal/plugins/ai/models.go:38-47]() and vendor filtering via `FilterByVendor` [internal/plugins/ai/models.go:23-32]().

Title: "ModelDiscoveryAndCachingFlow"
```mermaid
sequenceDiagram
    participant CLI as cli.handleListingCommands
    participant VM as ai.VendorsModels
    participant Selector as util.GroupsItemsSelector

    CLI->>VM: FilterByVendor(vendor)
    VM->>Selector: GetSortedGroupsItems()
    Selector-->>VM: GroupItems
    VM-->>CLI: VendorsModels
```

Sources: [internal/plugins/ai/models.go:12-47](), [internal/util/groups_items.go:35-69]()

---

## Metadata and Observability

### Usage Metadata and Notifications

Token usage statistics (input, output, and total tokens) can be exposed using observability flags. Usage metadata is captured during chat interactions and returned in stream updates [internal/plugins/ai/dryrun/dryrun.go:87-94](). The dry-run client simulates this by providing structured usage data (`InputTokens`, `OutputTokens`, `TotalTokens`) via `domain.UsageMetadata` [internal/plugins/ai/dryrun/dryrun.go:88-93]().

Sources: [internal/plugins/ai/dryrun/dryrun.go:72-96]()

---

# Page: Shell Completion

# Shell Completion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [completions/_fabric](completions/_fabric)
- [completions/fabric.bash](completions/fabric.bash)
- [completions/fabric.fish](completions/fabric.fish)
- [completions/setup-completions.sh](completions/setup-completions.sh)
- [docs/Shell-Completions.md](docs/Shell-Completions.md)
- [internal/cli/flags.go](internal/cli/flags.go)

</details>



This page documents Fabric's shell completion system, which provides tab completion for commands, flags, and dynamic values (patterns, models, vendors, contexts, sessions, strategies, extensions, and transcription/voice parameters) in Bash, Zsh, and Fish shells [docs/Shell-Completions.md:1-3](). For information about CLI flags, see [Basic Usage and Flags](2.1). For configuration, see [Configuration System](2.2).

Sources: `[docs/Shell-Completions.md:1-3]()`, `[completions/fabric.bash:1-130]()`, `[completions/_fabric:1-129]()`, `[completions/fabric.fish:1-114]()`

## Overview

Shell completion allows users to press `Tab` to auto-complete Fabric commands, flag names, and flag values across supported shells [docs/Shell-Completions.md:3](). It combines static completions for standard flag options with dynamic completions that query the local environment or remote vendors via the CLI binary using flags like `--shell-complete-list` [completions/fabric.bash:23-25]().

### Key Features
- **Dynamic Completions**: Real-time querying of patterns, models, vendors, contexts, sessions, strategies, extensions, Gemini voices, and transcription models [docs/Shell-Completions.md:111-123]().
- **Context-Aware Suggestions**: Adapts recommendations based on the active flag (e.g., model lists follow `-m` or `--model`) [docs/Shell-Completions.md:111-117]().
- **Multi-Shell Support**: Native implementations for Bash [completions/fabric.bash:1-130](), Zsh [completions/_fabric:1-129](), and Fish [completions/fabric.fish:1-114]().
- **Binary Alias Resilience**: Works seamlessly whether the binary is invoked as `fabric` or `fabric-ai` [docs/Shell-Completions.md:33]().
- **Automated Setup Script**: Uses `setup-completions.sh` for robust shell and binary detection [completions/setup-completions.sh:1-212]().

Sources: `[completions/fabric.fish:1-53]()`, `[completions/_fabric:1-68]`, `[completions/fabric.bash:1-115]()`, `[completions/setup-completions.sh:1-212]`, `[docs/Shell-Completions.md:1-128]()`

## Installation Methods

### Automated Installation
Fabric provides a shell-agnostic installation script (`setup-completions.sh`) that inspects the current environment, downloads missing completion files from GitHub if necessary, and registers them in standard system or user directories [docs/Shell-Completions.md:5-39]().

```bash
# Automated setup (no-clone install)
curl -fsSL https://raw.githubusercontent.com/danielmiessler/Fabric/refs/heads/main/completions/setup-completions.sh | sh

# Dry-run mode to inspect actions
curl -fsSL https://raw.githubusercontent.com/danielmiessler/Fabric/refs/heads/main/completions/setup-completions.sh | sh -s -- --dry-run
```

The script execution logic follows these steps:
1. Detects whether `fabric` or `fabric-ai` is installed in the system `PATH` [docs/Shell-Completions.md:33]().
2. Identifies the active shell environment (`bash`, `zsh`, or `fish`) [docs/Shell-Completions.md:33]().
3. Verifies local completion files or retrieves them using `curl` or `wget` [completions/setup-completions.sh:89-98]().
4. Copies files to appropriate target directories with automatic `sudo` fallback on permission failure [completions/setup-completions.sh:161-209]().

Sources: `[completions/setup-completions.sh:1-212]()`, `[docs/Shell-Completions.md:5-39]()`

### Manual Installation

#### Zsh
Place `_fabric` into a directory listed in `$fpath`:
```bash
sudo cp completions/_fabric /usr/local/share/zsh/site-functions/
sudo ln -s /usr/local/share/zsh/site-functions/_fabric /usr/local/share/zsh/site-functions/_fabric-ai
autoload -U compinit && compinit
```
Sources: `[completions/_fabric:1-5]()`, `[docs/Shell-Completions.md:45-63]()`

#### Bash
Copy `fabric.bash` to system or user completion paths:
```bash
sudo cp completions/fabric.bash /etc/bash_completion.d/
sudo ln -s /etc/bash_completion.d/fabric.bash /etc/bash_completion.d/fabric-ai.bash
source ~/.bashrc
```
Sources: `[completions/fabric.bash:1-10]()`, `[docs/Shell-Completions.md:65-92]()`

#### Fish
Copy `fabric.fish` to the Fish configuration directory:
```bash
mkdir -p ~/.config/fish/completions
cp completions/fabric.fish ~/.config/fish/completions/
ln -s ~/.config/fish/completions/fabric.fish ~/.config/fish/completions/fabric-ai.fish
```
Sources: `[completions/fabric.fish:1-8]()`, `[docs/Shell-Completions.md:94-108]()`

Sources: `[completions/setup-completions.sh:1-212]`, `[completions/_fabric:1-5]`, `[completions/fabric.bash:1-10]`, `[completions/fabric.fish:1-8]`, `[docs/Shell-Completions.md:43-108]`

## Architecture and Data Flow

When a user triggers shell completion, the shell execution context invokes the corresponding completion function, which queries the CLI binary using the `--shell-complete-list` flag combined with listing flags (such as `--listpatterns` or `--listmodels`) [completions/fabric.fish:10-13](), [completions/_fabric:6-11](), [completions/fabric.bash:23-25]().

### Shell Completion Execution Sequence
```mermaid
sequenceDiagram
    participant User as "User"
    participant Shell as "Shell"
    participant Script as "CompletionScript"
    participant CLI as "FabricBinary"

    User->>Shell: "PressTab"
    Shell->>Script: "InvokeCompletionHandler"
    Script->>CLI: "fabric --listpatterns --shell-complete-list"
    CLI-->>Script: "RawItemsNewlineDelimited"
    Script-->>User: "DisplaySuggestions"
```
Sources: `[completions/fabric.fish:10-13]()`, `[completions/_fabric:6-11]()`, `[completions/fabric.bash:23-25]()`

### Completion Mapping Data Flow
Title: "Completion Mapping Data Flow (Natural Language to Code Entity Space)"
```mermaid
graph TB
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        FishFunc["__fabric_get_patterns"]
        ZshFunc["_fabric_patterns"]
        BashFunc["_fabric_get_list"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        ShellListFlag["--shell-complete-list"]
        PatternLoader["Pattern System"]
        ModelPlugin["Vendor Registry"]
    end

    FishFunc --> ShellListFlag
    ZshFunc --> ShellListFlag
    BashFunc --> ShellListFlag

    ShellListFlag --> PatternLoader
    ShellListFlag --> ModelPlugin
```
Sources: `[completions/fabric.fish:10-53]()`, `[completions/_fabric:6-67]()`, `[completions/fabric.bash:23-88]()`

### Resource Discovery Mapping
Title: "Resource Discovery Mapping (Natural Language to Code Entity Space)"
```mermaid
graph TB
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        UserTab["UserTabCompletion"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        ListModels["--listmodels"]
        ListVendors["--listvendors"]
        ListContexts["--listcontexts"]
        ListSessions["--listsessions"]
    end

    UserTab --> ListModels
    UserTab --> ListVendors
    UserTab --> ListContexts
    UserTab --> ListSessions
```
Sources: `[completions/fabric.fish:15-33]()`, `[completions/_fabric:13-39]()`, `[completions/fabric.bash:47-62]()`

Sources: `[completions/fabric.fish:10-53]`, `[completions/_fabric:6-67]`, `[completions/fabric.bash:23-88]`

## Available Completions and Mappings

### Dynamic Completion Mapping

| Flag / Option | Listing Flag | Source Function / Command |
| :--- | :--- | :--- |
| `-p`, `--pattern`, `--readpattern` | `--listpatterns` | `__fabric_get_patterns` / `_fabric_patterns` [completions/fabric.fish:10](), [completions/_fabric:6]() |
| `-m`, `--model` | `--listmodels` | `__fabric_get_models` / `_fabric_models` [completions/fabric.fish:15](), [completions/_fabric:13]() |
| `-V`, `--vendor` | `--listvendors` | `__fabric_get_vendors` / `_fabric_vendors` [completions/fabric.fish:20](), [completions/_fabric:20]() |
| `-C`, `--context`, `-w`, `--printcontext` | `--listcontexts` | `__fabric_get_contexts` / `_fabric_contexts` [completions/fabric.fish:25](), [completions/_fabric:27]() |
| `--session`, `-W`, `--printsession` | `--listsessions` | `__fabric_get_sessions` / `_fabric_sessions` [completions/fabric.fish:30](), [completions/_fabric:34]() |
| `--strategy` | `--liststrategies` | `__fabric_get_strategies` / `_fabric_strategies` [completions/fabric.fish:35](), [completions/_fabric:41]() |
| `--rmextension` | `--listextensions` | `__fabric_get_extensions` / `_fabric_extensions` [completions/fabric.fish:40](), [completions/_fabric:48]() |
| `--voice` | `--list-gemini-voices` | `__fabric_get_gemini_voices` / `_fabric_gemini_voices` [completions/fabric.fish:45](), [completions/_fabric:55]() |
| `--transcribe-model` | `--list-transcription-models` | `__fabric_get_transcription_models` / `_fabric_transcription_models` [completions/fabric.fish:50](), [completions/_fabric:62]() |

Sources: `[completions/fabric.fish:10-53]()`, `[completions/_fabric:6-67]()`, `[completions/fabric.bash:23-88]()`

### Static and Path Completions
- **Static Values**: `--thinking` (`off`, `low`, `medium`, `high`), `--image-size` (`1024x1024`, `1536x1024`, `1024x1536`, `auto`), `--image-quality` (`low`, `medium`, `high`, `auto`), `--image-background` (`opaque`, `transparent`), `--debug` (`0`, `1`, `2`, `3`, `4`) [completions/fabric.bash:65-106](), [completions/fabric.fish:80-86]().
- **File Paths**: Standard file completion for `-a`, `-o`, `--config`, `--addextension`, `--image-file`, and `--transcribe-file`, with extension filtering applied in Fish [completions/fabric.fish:90-93](), [completions/fabric.bash:90-93]().

Sources: `[completions/fabric.bash:65-106]()`, `[completions/fabric.fish:80-94]()`

---

# Page: Pattern System

# Pattern System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/patterns/concall_summary/system.md](data/patterns/concall_summary/system.md)
- [data/patterns/eisenhower_matrix/system.md](data/patterns/eisenhower_matrix/system.md)
- [data/patterns/generate_code_rules/system.md](data/patterns/generate_code_rules/system.md)
- [data/patterns/pattern_explanations.md](data/patterns/pattern_explanations.md)
- [data/patterns/suggest_pattern/system.md](data/patterns/suggest_pattern/system.md)
- [data/patterns/suggest_pattern/user.md](data/patterns/suggest_pattern/user.md)
- [scripts/pattern_descriptions/extract_patterns.py](scripts/pattern_descriptions/extract_patterns.py)
- [scripts/pattern_descriptions/pattern_descriptions.json](scripts/pattern_descriptions/pattern_descriptions.json)
- [scripts/pattern_descriptions/pattern_extracts.json](scripts/pattern_descriptions/pattern_extracts.json)

</details>



## Purpose and Scope

The Pattern System is Fabric's core mechanism for organizing, discovering, and reusing AI prompts. Patterns are structured templates that define how AI models should process input, what perspective they should take, and what format their output should follow. This system transforms raw LLM capabilities into discrete, task-oriented tools.

As a parent page, this document provides a high-level overview of the pattern architecture. For detailed implementations and advanced workflows, see the following child pages:
- [Pattern Management and Loading](#3.2) — Document pattern storage locations, updating patterns, listing available patterns, and the pattern loading mechanism (`PatternsEntity`, `PopulateDB`, path migration, loaded marker).
- [Pattern Variables and Substitution](#3.5) — Explain variable syntax (`{{#var}}`), passing variables via CLI, and dynamic pattern customization using the template engine.
- [Strategies](#3.6) — Document the strategy system for applying additional prompting techniques (Chain of Thought, Tree of Thought, Reflexion) stored as JSON files.
- [Pattern Discovery with suggest_pattern](#3.7) — Explain the AI-powered `suggest_pattern` feature for finding appropriate patterns based on user intent, including the category taxonomy and ranked output format.
- [Pattern Metadata and Registry](#3.8) — Document the pattern catalog system (`pattern_descriptions.json`, `pattern_extracts.json`), `extract_patterns.py`, notable pattern families (`generate_frontmatter`, commerce intelligence patterns, `t_*` telos patterns), and maintenance tooling.
- [Workflows: Chaining Patterns](#3.9) — Document the `--workflow` flag, YAML/JSON workflow file format, step execution and output passing (`internal/cli/workflow.go`), and the example workflows in `docs/examples`.

Sources: [internal/plugins/db/fsdb/patterns.go:15-39]()

---

## Pattern Structure and Format

### The system.md File

Every pattern is organized as a directory containing a `system.md` file that defines the pattern's behavior. This file serves as the system message prepended to user input when the pattern is invoked. The `PatternsEntity` in the `fsdb` package specifically looks for the filename defined in `SystemPatternFile` (defaulting to `system.md`) when loading patterns from storage [internal/plugins/db/fsdb/patterns.go:15-20](), [internal/plugins/db/fsdb/patterns.go:125-145]().

```text
~/.config/fabric/patterns/
├── summarize/
│   └── system.md
├── extract_wisdom/
│   └── system.md
└── analyze_claims/
    └── system.md
```

### Standard Pattern Sections

Patterns follow a conventional structure to ensure high-quality LLM outputs. Standard sections include:

| Section | Purpose | Code Reference |
|---------|---------|----------------|
| `# IDENTITY and PURPOSE` | Defines the AI's role and objective | [data/patterns/suggest_pattern/system.md:1-3]() |
| `# STEPS` | Lists the sequential processing steps | [data/patterns/suggest_pattern/system.md:7-15]() |
| `# OUTPUT INSTRUCTIONS` | Specifies format, constraints, and structure | [data/patterns/suggest_pattern/system.md:58-69]() |
| `# INPUT` | Marks the delimiter where user data is inserted | [scripts/pattern_descriptions/pattern_extracts.json:5-6]() |

Sources: [data/patterns/suggest_pattern/system.md:1-69](), [scripts/pattern_descriptions/pattern_extracts.json:5-6]()

---

## Pattern Discovery and Metadata System

Pattern discovery bridges natural language user intent with structured catalog data. The metadata subsystem extracts excerpts and descriptions to power discovery tools like `suggest_pattern` [data/patterns/suggest_pattern/system.md:3-4](), [scripts/pattern_descriptions/extract_patterns.py:27-32]().

Title: "Natural Language Space to Code Entity Space: Pattern Discovery and Metadata Flow"
```mermaid
graph TD
    UserQuery["UserNaturalLanguageQuery"] --> SuggestPatternPrompt["data/patterns/suggest_pattern/system.md"]
    SuggestPatternPrompt --> ExtractScript["scripts/pattern_descriptions/extract_patterns.py"]
    ExtractScript --> ExtractMethod["extract_patterns.py:get_pattern_extract()"]
    ExtractMethod --> ExtractsJSON["scripts/pattern_descriptions/pattern_extracts.json"]
    ExtractScript --> InfoMethod["extract_patterns.py:extract_pattern_info()"]
    InfoMethod --> DescriptionsJSON["scripts/pattern_descriptions/pattern_descriptions.json"]
    ExtractsJSON --> RankedOutput["suggest_pattern Output Ranked Patterns"]
    DescriptionsJSON --> RankedOutput
```
Sources: [scripts/pattern_descriptions/extract_patterns.py:27-51](), [data/patterns/suggest_pattern/system.md:3-6](), [scripts/pattern_descriptions/pattern_extracts.json:1-28](), [scripts/pattern_descriptions/pattern_descriptions.json:1-235]()

For comprehensive details on metadata catalogs, extraction scripts, and categorization, see [Pattern Metadata and Registry](#3.8) and [Pattern Discovery with suggest_pattern](#3.7).

Sources: [scripts/pattern_descriptions/extract_patterns.py:27-51](), [data/patterns/suggest_pattern/system.md:3-6]()

---

## Pattern Storage and Loading

Fabric resolves patterns using the `PatternsEntity` component. It checks the custom directory `CustomPatternsDir` first, then falls back to the main patterns directory `Dir` [internal/plugins/db/fsdb/patterns.go:135-162](). Patterns can also be loaded directly from absolute or relative file paths [internal/plugins/db/fsdb/patterns.go:61-79]().

Title: "Natural Language Space to Code Entity Space: Pattern Resolution and Loading Architecture"
```mermaid
graph TD
    CLIEntryPoint["HandlersAndCLIEntrypoint"] --> LoadPatternMethod["fsdb.PatternsEntity.loadPattern()"]
    LoadPatternMethod --> CheckPathFunc["fsdb.LooksLikePatternFilePath()"]
    CheckPathFunc -->|True| GetFromFileMethod["fsdb.PatternsEntity.getFromFile()"]
    CheckPathFunc -->|False| GetFromDBMethod["fsdb.PatternsEntity.getFromDB()"]
    GetFromDBMethod --> CustomCheck["fsdb.PatternsEntity.CustomPatternsDir"]
    GetFromDBMethod --> MainFallback["fsdb.StorageEntity.Dir"]
```
Sources: [internal/plugins/db/fsdb/patterns.go:61-162]()

For detailed documentation on storage locations, synchronization, and the loader lifecycle, see [Pattern Management and Loading](#3.2).

Sources: [internal/plugins/db/fsdb/patterns.go:61-162]()

---

## Pattern Variables and Substitution

Patterns support dynamic customization through template variables. The template engine processes placeholders while protecting user input via sentinel tokens [internal/plugins/db/fsdb/patterns.go:102-122]().

- **Input Guarantee**: If a pattern lacks a `{{input}}` placeholder, `applyInput` automatically handles embedding [internal/plugins/db/fsdb/patterns.go:94-97]().
- **Variable Substitution**: `applyVariables` integrates user-supplied variables into the pattern before merging input [internal/plugins/db/fsdb/patterns.go:99-123]().

For detailed syntax (`{{#var}}`), CLI flag usage, and template engine behavior, see [Pattern Variables and Substitution](#3.5).

Sources: [internal/plugins/db/fsdb/patterns.go:94-123]()

---

## Strategies

In addition to standard patterns, Fabric supports advanced prompting strategies (such as Chain of Thought, Tree of Thought, and Reflexion) stored as configuration structures [internal/plugins/db/fsdb/patterns.go:11-13](). These techniques can be layered onto pattern executions to guide complex reasoning paths.

For full details on strategy implementation and JSON configuration files, see [Strategies](#3.6).

Sources: [internal/plugins/db/fsdb/patterns.go:11-13]()

---

## Workflows: Chaining Patterns

Fabric allows users to chain multiple patterns together into a workflow, enabling complex, multi-step AI operations. Workflows are defined in YAML or JSON files and executed using the `--workflow` CLI flag. Each step in a workflow can pass its output as input to the next step, facilitating sophisticated automation.

For detailed information on workflow file formats, execution logic, and examples, see [Workflows: Chaining Patterns](#3.9).

Sources: [internal/plugins/db/fsdb/patterns.go:15-39]()

---

# Page: Pattern Management and Loading

# Pattern Management and Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cli/cli.go](internal/cli/cli.go)
- [internal/cli/initialization.go](internal/cli/initialization.go)
- [internal/cli/tools.go](internal/cli/tools.go)
- [internal/plugins/db/fsdb/patterns.go](internal/plugins/db/fsdb/patterns.go)
- [internal/plugins/db/fsdb/patterns_test.go](internal/plugins/db/fsdb/patterns_test.go)
- [internal/tools/patterns_loader.go](internal/tools/patterns_loader.go)
- [internal/tools/patterns_loader_test.go](internal/tools/patterns_loader_test.go)
- [internal/tools/youtube/timestamp_test.go](internal/tools/youtube/timestamp_test.go)
- [internal/tools/youtube/youtube.go](internal/tools/youtube/youtube.go)

</details>



This page documents Fabric's pattern management, storage locations, update workflows, listing capabilities, and the pattern loading mechanism (`PatternsLoader`, `PopulateDB`, path migration, and the loaded marker). Patterns are reusable prompt templates stored in the file system and accessed through the `fsdb.PatternsEntity` interface [internal/plugins/db/fsdb/patterns.go:15-26]().

## Purpose and Scope
The purpose of this subsystem is to manage the lifecycle of prompt patterns within Fabric. This includes discovering, loading, evaluating, persisting custom user modifications, synchronizing global patterns from remote Git repositories via `PatternsLoader` [internal/tools/patterns_loader.go:22-45](), and supporting path migration and listing capabilities.

Sources:
- `PatternsLoader` definition: [internal/tools/patterns_loader.go:22-45]()
- `PatternsEntity` definition: [internal/plugins/db/fsdb/patterns.go:15-26]()

---

## Pattern Storage and Discovery Structure

Patterns reside in file system directories under the configuration path (`~/.config/fabric/patterns/`) as individual folders containing a system pattern file, typically named `system.md` [internal/plugins/db/fsdb/patterns.go:17](). The system supports both default patterns (synchronized from GitHub) and custom user patterns, where custom directories take precedence over default ones [internal/plugins/db/fsdb/patterns.go:135-145]().

### Storage Entities and Configuration
- **`fsdb.PatternsEntity`**: Manages file system operations for patterns, including path resolution, custom directory overrides, and variable injection [internal/plugins/db/fsdb/patterns.go:15-26]().
- **Custom Patterns Directory**: Defined via `CustomPatternsDir`, allowing users to maintain local or modified prompts that are preserved across global updates [internal/plugins/db/fsdb/patterns.go:19-20](), [internal/plugins/db/fsdb/patterns.go:135-145]().

Title: "Pattern Discovery and Resolution Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserRequestsPattern["UserRequestsPattern"]
    end

    subgraph "CodeEntitySpace"
        CheckPath["fsdb.LooksLikePatternFilePath"]
        LoadFile["fsdb.getFromFile"]
        LoadDB["fsdb.getFromDB"]
        CustomCheck["fsdb.PatternsEntity.CustomPatternsDir"]
        DefaultCheck["fsdb.StorageEntity.Dir"]
        ReadMD["os.ReadFile"]
    end

    UserRequestsPattern --> CheckPath
    CheckPath -- "Yes" --> LoadFile
    CheckPath -- "No" --> LoadDB
    
    LoadDB --> CustomCheck
    CustomCheck -- "Found" --> ReadMD
    CustomCheck -- "Not Found" --> DefaultCheck
    DefaultCheck --> ReadMD
    LoadFile --> ReadMD
```
Sources:
- `PatternsEntity` definition: [internal/plugins/db/fsdb/patterns.go:15-26]()
- `LooksLikePatternFilePath`: [internal/plugins/db/fsdb/patterns.go:70-75]()
- `loadPattern`: [internal/plugins/db/fsdb/patterns.go:77-92]()
- `getFromDB`: [internal/plugins/db/fsdb/patterns.go:125-169]()

---

## Pattern Loading and Template Processing Mechanism

When a pattern is requested, Fabric loads the text and processes any embedded template variables or input placeholders.

### Loading Pipeline Functions
1. **Source Evaluation**: `loadPattern` determines whether the source string represents a file path (using `LooksLikePatternFilePath`) or a database pattern name [internal/plugins/db/fsdb/patterns.go:77-92]().
2. **Input Injection**: `applyInput` replaces the `{{input}}` placeholder with the provided input string [internal/plugins/db/fsdb/patterns.go:94-97]().
3. **Variable Substitution**: `applyVariables` processes template variables using `template.ApplyTemplate` while protecting the `{{input}}` token via a sentinel value (`template.InputSentinel`) [internal/plugins/db/fsdb/patterns.go:99-123]().

Title: "Template Processing Sequence"
```mermaid
sequenceDiagram
    participant CLI as "internal/cli"
    participant PE as "fsdb.PatternsEntity"
    participant T as "template.ApplyTemplate"
    participant FS as "os"

    CLI->>PE: "GetApplyVariables(source, variables, input)"
    PE->>PE: "loadPattern(source)"
    PE->>FS: "os.ReadFile(patternPath)"
    FS-->>PE: "pattern bytes"
    PE->>PE: "applyInput(pattern, input)"
    PE->>T: "ApplyTemplate(withSentinel, variables, input)"
    T-->>PE: "processed string"
    PE->>PE: "Replace InputSentinel with input"
    PE-->>CLI: "return *Pattern"
```
Sources:
- `GetApplyVariables`: [internal/plugins/db/fsdb/patterns.go:39-48]()
- `loadPattern`: [internal/plugins/db/fsdb/patterns.go:77-92]()
- `applyInput`: [internal/plugins/db/fsdb/patterns.go:94-97]()
- `applyVariables`: [internal/plugins/db/fsdb/patterns.go:99-123]()

---

## Pattern Updating, Path Migration, and Management (`PatternsLoader`)

The lifecycle, synchronization, path migration, and downloading of remote patterns are managed by the `PatternsLoader` plugin [internal/tools/patterns_loader.go:22-45]().

### Population and Git Sync
- **Default Repo & Folder**: Patterns are pulled from `https://github.com/danielmiessler/fabric.git` under the `data/patterns` folder by default [internal/tools/patterns_loader.go:19-20]().
- **`PopulateDB`**: Handles temporary directory creation, cloning, custom pattern preservation, path migration checks, and moving files into the active configuration directory [internal/tools/patterns_loader.go:87-122]().
- **Path Migration**: During `PopulateDB()`, changes in `DefaultFolder.Value` relative to `originalPath` are detected and persisted into configuration updates [internal/tools/patterns_loader.go:101-110]().
- **`PersistPatterns`**: Scans the existing local pattern directory and preserves any custom user patterns (directories not present in the new remote download) by copying them into the temporary sync staging folder [internal/tools/patterns_loader.go:125-163]().
- **Loaded Marker**: Upon successful pattern population, an empty file named `loaded` is created at `loadedFilePath` within the patterns directory to signal that initialization has completed [internal/tools/patterns_loader.go:26-27](), [internal/tools/patterns_loader.go:198-201]().

| Component / Function | Role and File Location |
| :--- | :--- |
| `NewPatternsLoader` | Instantiates the loader plugin and binds setup questions [internal/tools/patterns_loader.go:22-45]() |
| `PopulateDB()` | Orchestrates cloning, temp directory lifecycle, path migration, and pattern migration [internal/tools/patterns_loader.go:87-122]() |
| `PersistPatterns()` | Safeguards user-created custom patterns during updates [internal/tools/patterns_loader.go:125-163]() |
| `movePatterns()` | Finalizes copying to `o.Patterns.Dir` and creates the `loaded` marker [internal/tools/patterns_loader.go:165-205]() |

Sources:
- `NewPatternsLoader`: [internal/tools/patterns_loader.go:22-45]()
- `PopulateDB`: [internal/tools/patterns_loader.go:87-122]()
- `PersistPatterns`: [internal/tools/patterns_loader.go:125-163]()
- `movePatterns`: [internal/tools/patterns_loader.go:165-205]()

---

## Pattern Interaction Architecture

This diagram maps user-facing pattern actions and CLI commands to their corresponding code implementations across packages.

Title: "Pattern Interaction Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UpdateCmd["FabricUpdateOrSetup"]
        ListCmd["FabricListPatterns"]
        ReadCmd["FabricReadPattern"]
        LatestCmd["FabricLatestPatterns"]
    end

    subgraph "CodeEntitySpace"
        CLI["cli.Cli"]
        Loader["tools.PatternsLoader"]
        PopDB["tools.PatternsLoader.PopulateDB"]
        Listing["cli.handleListingCommands"]
        Entity["fsdb.PatternsEntity"]
    end

    UpdateCmd --> CLI
    CLI --> Loader
    Loader --> PopDB

    ListCmd --> CLI
    CLI --> Listing
    Listing --> Entity
    Entity -->|"GetNames"| Listing
    Entity -->|"ListNames"| Listing

    ReadCmd --> CLI
    CLI --> Listing
    Listing --> Entity
    Entity -->|"PrintPattern"| Listing

    LatestCmd --> CLI
    CLI --> Listing
    Listing --> Entity
    Entity -->|"PrintLatestPatterns"| Listing
```
Sources:
- CLI orchestration: [internal/cli/cli.go:38-70]()
- `PatternsLoader` setup and population: [internal/tools/patterns_loader.go:75-84]()
- `PatternsEntity` methods: [internal/plugins/db/fsdb/patterns.go:171-196]()
- `handleListingCommands`: [internal/cli/listing.go:1-120]()
- `PatternsEntity.PrintPattern`: [internal/plugins/db/fsdb/patterns.go:171-180]()
- `PatternsEntity.PrintLatestPatterns`: [internal/plugins/db/fsdb/patterns.go:182-196]()

---

# Page: Pattern Variables and Substitution

# Pattern Variables and Substitution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/log/log.go](internal/log/log.go)
- [internal/plugins/ai/openai/openai_audio.go](internal/plugins/ai/openai/openai_audio.go)
- [internal/plugins/template/Examples/README.md](internal/plugins/template/Examples/README.md)
- [internal/plugins/template/Examples/openai.yaml](internal/plugins/template/Examples/openai.yaml)
- [internal/plugins/template/constants.go](internal/plugins/template/constants.go)
- [internal/plugins/template/extension_registry.go](internal/plugins/template/extension_registry.go)
- [internal/plugins/template/fetch.go](internal/plugins/template/fetch.go)
- [internal/plugins/template/template.go](internal/plugins/template/template.go)
- [internal/plugins/template/template_extension_mixed_test.go](internal/plugins/template/template_extension_mixed_test.go)
- [internal/plugins/template/template_extension_multiple_test.go](internal/plugins/template/template_extension_multiple_test.go)
- [internal/plugins/template/template_sentinel_test.go](internal/plugins/template/template_sentinel_test.go)

</details>



## Purpose and Scope
This page documents Fabric's pattern variable substitution and template engine system. It covers variable syntax (`{{variable}}` and `{{#var}}`), passing variables via the CLI, internal plugins, external extensions, security considerations, and the internal sentinel mechanism used to prevent recursive evaluation issues during prompt preparation.

Sources: [internal/plugins/template/template.go:71-100](), [internal/plugins/template/constants.go:1-5]()

---

## Overview

Fabric implements a dynamic pattern variable substitution system that allows runtime parameterization of prompts. The system uses a template engine to replace placeholders in pattern files with user-supplied values, environment data, or the results of external tool calls [internal/plugins/template/template.go:71-90]().

**Core Components:**
- **Template Syntax**: Double-brace placeholders used in pattern files, supporting standard variables (`{{variable}}`), shorthand forms (`{{#var}}`), and nested tokens [internal/plugins/template/template.go:122-152]().
- **Template Engine**: The `ApplyTemplate` function in the `template` package handles variable resolution, plugin execution, and extension calls [internal/plugins/template/template.go:71-73]().
- **Extension Manager**: Orchestrates the lifecycle of external extensions, including registration and execution [internal/plugins/template/extension_registry.go:43-48]().

Sources: [internal/plugins/template/template.go:71-90](), [internal/plugins/template/extension_registry.go:43-48]()

---

## Variable Syntax and Reserved Keys

Pattern files use double-curly-brace delimiters. Placeholders follow standard formats like `{{variable_name}}`, shorthand notations like `{{#var}}`, or dynamic execution hooks.

### Reserved and Automatic Variables

| Placeholder | Description | Data Source |
|-------------|-------------|-------------|
| `{{input}}` | The primary user message or piped data. | `InputSentinel` replacement [internal/plugins/template/template.go:133-135](), [internal/plugins/template/constants.go:3-5]() |
| `{{plugin:...}}` | Dynamic data from internal plugins. | `template.ApplyTemplate` [internal/plugins/template/template.go:94-129]() |
| `{{ext:...}}` | Data from external extensions. | `template.ApplyTemplate` [internal/plugins/template/template.go:76-91]() |

### Variable Substitution Logic
1. **Standard Variables**: Any key provided via CLI or API is substituted into matching `{{variable}}` or `{{#var}}` placeholders [internal/plugins/template/template.go:103-167]().
2. **Input Protection**: To prevent recursive resolution issues, the engine utilizes `InputSentinel` during processing [internal/plugins/template/constants.go:3-5]().
3. **Extension Input Passing**: If an extension call includes `{{input}}` in its value argument, the sentinel is replaced with the actual input string before the extension executes [internal/plugins/template/template_sentinel_test.go:70-115]().

Sources: [internal/plugins/template/template.go:103-167](), [internal/plugins/template/constants.go:3-5](), [internal/plugins/template/template_sentinel_test.go:70-115]()

---

## CLI Usage and Substitution Control

### Supplying Variables
Variables are passed into the pattern context and populated into the variable map consumed by `ApplyTemplate` [internal/plugins/template/template.go:71-73]().

```bash
fabric -p translate -v=lang_code:fr
fabric -p report -v=#role:expert -v=#detail:high
```

### Dynamic Customization with Extensions
Extensions are processed only when used within pattern files, not via direct piping to the `fabric` binary [internal/plugins/template/Examples/README.md:4-16]().

```markdown
# Inside a pattern file
OpenAI Response:
{{ext:openai:chat:{{input}}}}

Claude Response:
{{ext:claude:chat:{{input}}}}
```

Sources: [internal/plugins/template/Examples/README.md:4-16](), [internal/plugins/template/template.go:71-73]()

---

## Technical Implementation and Data Flow

The template system matches tokens using regular expressions and resolves them in a single pass from left to right [internal/plugins/template/template.go:63-73]().

### Code Entity Mapping: Token Resolution Architecture

This diagram bridges natural language concepts to code entities within the `template` package, illustrating how `ApplyTemplate` dispatches tokens to extension registries and internal plugins.

Title: "Template Processing and Extension Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Tmpl["PatternTemplateFile"]
        NL_Ext["ExternalExtensionCall"]
        NL_Plug["InternalPluginCall"]
    end

    subgraph "CodeEntitySpace"
        T["template.ApplyTemplate"]
        TP["template.pluginPattern"]
        M["template.matchTriple"]
        ER["template.ExtensionRegistry"]
        EX["template.ExtensionDefinition"]
        TX["template.TextPlugin"]
        DT["template.DateTimePlugin"]
        FL["template.FilePlugin"]
        FT["template.FetchPlugin"]
        SY["template.SysPlugin"]
    end

    NL_Tmpl --> T
    NL_Ext --> EX
    NL_Plug --> TX

    T --> TP
    TP --> M
    M --> TX
    M --> DT
    M --> FL
    M --> FT
    M --> SY
    ER --> EX
```

Sources: [internal/plugins/template/template.go:34-61](), [internal/plugins/template/template.go:71-90](), [internal/plugins/template/extension_registry.go:17-30]()

### Code Entity Mapping: Variable Parsing Pipeline

This diagram maps input arguments and pattern variables to internal Go structures and execution flows.

Title: "Variable Parsing and Substitution Pipeline"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI_Flag["CommandLineVariableFlag"]
        Pattern_File["PatternTemplateContent"]
    end

    subgraph "CodeEntitySpace"
        Apply_Tmpl["template.ApplyTemplate"]
        Resolve_Token["template.resolveToken"]
        Map_Vars["map[string]string"]
        Sentinel["template.InputSentinel"]
    end

    CLI_Flag --> Map_Vars
    Pattern_File --> Apply_Tmpl
    Map_Vars --> Resolve_Token
    Apply_Tmpl --> Resolve_Token
    Sentinel --> Resolve_Token
```

Sources: [internal/plugins/template/template.go:103-174](), [internal/plugins/template/constants.go:3-5]()

### Substitution Sequence

This sequence diagram illustrates the step-by-step token resolution and sentinel replacement flow inside `ApplyTemplate`.

Title: "Variable and Sentinel Substitution Sequence"
```mermaid
sequenceDiagram
    participant T as "template.ApplyTemplate"
    participant RT as "template.resolveToken"
    participant EX as "template.ExtensionRegistry"
    participant PL as "template.FetchPlugin"

    Note over T: "1. Parse template string tokens"
    
    loop Until no more tokens
        T->>RT: "resolveToken(body, src, variables, input, mode)"
        alt is Extension "{{ext:name:op:val}}"
            RT->>EX: "GetExtension(name)"
            EX-->>RT: "ExtensionDefinition"
        else is Plugin "{{plugin:fetch:get:url}}"
            RT->>PL: "Apply(operation, value)"
            PL-->>RT: "result string"
        else is Variable "{{var}}" or "{{#var}}"
            RT->>RT: "Lookup in variables map"
        end
        RT-->>T: "Replaced literal text"
    end
    
    Note over T: "2. Return Final Content"
```

Sources: [internal/plugins/template/template.go:103-181](), [internal/plugins/template/fetch.go:45-56]()

---

## Internal Plugins and External Extensions

### Internal Plugins
Internal plugins provide utility functions built into the Go binary [internal/plugins/template/template.go:14-20]().

| Namespace | Example Operation | Description |
|-----------|-------------------|-------------|
| `text` | `{{plugin:text:upper:value}}` | String transformations (upper, lower, title, trim). |
| `datetime` | `{{plugin:datetime:now}}` | Current date and time formatting. |
| `file` | `{{plugin:file:read:path}}` | Reads local file content into the prompt. |
| `fetch` | `{{plugin:fetch:get:url}}` | Fetches remote content safely with validation [internal/plugins/template/fetch.go:45-56](). |
| `sys` | `{{plugin:sys:env:VAR}}` | Accesses system environment variables. |

Sources: [internal/plugins/template/template.go:14-20](), [internal/plugins/template/fetch.go:45-56]()

### External Extensions
Extensions allow Fabric to execute external binaries. They must be registered via `fabric --addextension` [internal/plugins/template/extension_registry.go:98-143]().

- **Registry**: Managed by `ExtensionRegistry`, stored at `~/.config/fabric/extensions/extensions.yaml` [internal/plugins/template/extension_registry.go:43-48](), [internal/plugins/template/extension_registry.go:223-225]().
- **Verification**: Uses SHA-256 hashes to verify both the configuration file and the executable before execution [internal/plugins/template/extension_registry.go:126-130](), [internal/plugins/template/extension_registry.go:195-212]().
- **Output Methods**: Supports `stdout` and `file` based output [internal/plugins/template/extension_registry.go:51-67]().
- **Timeouts**: Extensions support configurable timeouts (e.g., `30s`), validated via `time.ParseDuration` [internal/plugins/template/extension_registry.go:156-160]().

Sources: [internal/plugins/template/extension_registry.go:43-76](), [internal/plugins/template/extension_registry.go:98-143](), [internal/plugins/template/extension_registry.go:156-160](), [internal/plugins/template/extension_registry.go:195-212](), [internal/plugins/template/extension_registry.go:223-225]()

---

## The Sentinel Mechanism

To prevent recursive variable resolution bugs (where user input might contain strings that look like template variables), Fabric uses a sentinel system.

1. **Definition**: `InputSentinel` (`__FABRIC_INPUT_SENTINEL_TOKEN__`) protects the substitution pipeline during initial processing [internal/plugins/template/constants.go:3-5]().
2. **Replacement**: When `ApplyTemplate` processes extension parameters containing nested inputs, the sentinel is swapped with the actual user input [internal/plugins/template/template_sentinel_test.go:70-115]().
3. **Testing**: This behavior is verified by tests ensuring complex inputs are passed correctly to extensions instead of the raw sentinel string, supporting mixed inputs and multiple extensions [internal/plugins/template/template_sentinel_test.go:70-115](), [internal/plugins/template/template_extension_mixed_test.go:10-71](), [internal/plugins/template/template_extension_multiple_test.go:10-70]().

Sources: [internal/plugins/template/constants.go:3-5](), [internal/plugins/template/template_sentinel_test.go:70-115](), [internal/plugins/template/template_extension_mixed_test.go:10-71](), [internal/plugins/template/template_extension_multiple_test.go:10-70]()

---

# Page: Strategies

# Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cli/chat.go](internal/cli/chat.go)
- [internal/cli/output.go](internal/cli/output.go)
- [internal/cli/output_test.go](internal/cli/output_test.go)
- [internal/core/chatter.go](internal/core/chatter.go)
- [internal/core/chatter_test.go](internal/core/chatter_test.go)
- [internal/core/plugin_registry_test.go](internal/core/plugin_registry_test.go)
- [internal/domain/domain.go](internal/domain/domain.go)
- [internal/plugins/ai/perplexity/perplexity.go](internal/plugins/ai/perplexity/perplexity.go)
- [web/src/lib/store/strategy-store.ts](web/src/lib/store/strategy-store.ts)
- [web/static/strategies/strategies.json](web/static/strategies/strategies.json)

</details>



## Purpose and Scope

Strategies are prompt modifiers that prepend specialized reasoning instructions to AI requests. They allow users to apply different thinking frameworks (e.g., Chain of Thought, Tree of Thought, Reflexion) to any pattern without modifying the underlying pattern. This system decouples modular thinking styles from specific tasks (`Pattern`) or background data (`Context`).

This document details the strategy implementation within the orchestrator (`[internal/core/chatter.go]()`), request options (`[internal/domain/domain.go]()`), plugin-based management, and the frontend store (`[web/src/lib/store/strategy-store.ts]()`).

Sources: `[internal/domain/domain.go:15-26]`, `[web/static/strategies/strategies.json:1-11]`, `[web/src/lib/store/strategy-store.ts:1-31]()`

---

## Strategy Architecture and Data Flow

Strategies are stored as JSON files containing metadata and prompt instructions. During execution, the strategy name is passed via `ChatRequest.StrategyName`, loaded from disk, and injected into the system prompt construction phase.

### Core Implementation Components

| Entity | Role | Source |
|:---|:---|:---|
| `ChatRequest.StrategyName` | Field holding the identifier of the requested strategy. | `[internal/domain/domain.go:25-25]()` |
| `strategies` store | Svelte store tracking available strategies and active selection in the web interface. | `[web/src/lib/store/strategy-store.ts:7-13]()` |
| `fetchStrategies()` | Frontend asynchronous function retrieving the strategy registry. | `[web/src/lib/store/strategy-store.ts:19-31]()` |
| `strategies.json` | Static asset listing supported strategies (AoT, CoT, ToT, Reflexion, etc.). | `[web/static/strategies/strategies.json:1-11]()` |

Sources: `[internal/domain/domain.go:15-26]`, `[web/static/strategies/strategies.json:1-11]`, `[web/src/lib/store/strategy-store.ts:1-31]()`

### Code Entity Space Mapping: Request Pipeline

Title: "Strategy Request Pipeline"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Strat[""UserStrategyRequest('--strategy cot')""] --> F_Strat
    end

    subgraph "Code_Entity_Space"
        F_Strat[""internal/cli.Flags.Strategy""] --> CR_Strat
        CR_Strat[""internal/domain.ChatRequest.StrategyName""] --> BS_Func
        BS_Func[""internal/core.Chatter.BuildSession()""] --> LS_Func
        LS_Func[""internal/plugins/strategy.LoadStrategy()""] --> FS_JSON[""web/static/strategies/strategies.json""]
        LS_Func --> BS_Func
        BS_Func --> Final_Sys[""Final System Message""]
    end
```
Sources: `[internal/domain/domain.go:15-26]`, `[web/static/strategies/strategies.json:1-11]`, `[web/src/lib/store/strategy-store.ts:1-31]()`

---

## Message Construction Pipeline

Fabric follows a strict hierarchy when assembling system messages to ensure reasoning frameworks take precedence over task patterns and context data.

### Assembly Order
1. **Strategy Prompt:** Injected at the top of the system instructions.
2. **Context Content:** Appended following the strategy.
3. **Pattern Content:** Appended after the context.
4. **Language Enforcement:** Applied globally if a non-English locale is requested.

Title: "System Message Assembly Logic"
```mermaid
flowchart TD
    Start[""BuildSessionStart""] --> CheckStrat["request.StrategyName != ''"]
    CheckStrat --> LoadStrat["strategy.LoadStrategy(name)"]
    LoadStrat --> PrependStrat["systemMessage = Strategy.Prompt + systemMessage"]
    PrependStrat --> CheckLang["Language set?"]
    CheckLang --> WrapLang["i18n.T('chatter_prompt_enforce_response_language')"]
    WrapLang --> Final["FinalSystemMessage"]
```
Sources: `[internal/core/chatter.go:36-93]`, `[internal/domain/domain.go:15-26]()`

---

## Strategy Management and Discovery

Strategies are synchronized and loaded dynamically, supporting both CLI interactions and web-based execution.

### Available Strategy Registry
The built-in strategies provided across interfaces include:

| Name | Description | Source |
|:---|:---|:---|
| `aot` | Atom-of-Thought (AoT) | `[web/static/strategies/strategies.json:2-2]()` |
| `cod` | Chain-of-Draft (CoD) | `[web/static/strategies/strategies.json:3-3]()` |
| `cot` | Chain-of-Thought (CoT) Prompting | `[web/static/strategies/strategies.json:4-4]()` |
| `ltm` | Least-to-Most Prompting | `[web/static/strategies/strategies.json:5-5]()` |
| `reflexion` | Reflexion Prompting | `[web/static/strategies/strategies.json:6-6]()` |
| `self-consistent` | Self-Consistency Prompting | `[web/static/strategies/strategies.json:7-7]()` |
| `self-refine` | Self-Refinement | `[web/static/strategies/strategies.json:8-8]()` |
| `standard` | Standard Prompting | `[web/static/strategies/strategies.json:9-9]()` |
| `tot` | Tree-of-Thoughts (ToT) | `[web/static/strategies/strategies.json:10-10]()` |

Sources: `[web/static/strategies/strategies.json:1-11]()`

### Web Store Integration
In the SvelteKit application, strategies are fetched asynchronously via `fetchStrategies()` and bound to Svelte stores:
* `strategies`: Writable store holding the array of strategy metadata (`{ name, description }`) `[web/src/lib/store/strategy-store.ts:7-7]()`.
* `selectedStrategy`: Writable store tracking the active selection in the UI `[web/src/lib/store/strategy-store.ts:13-13]()`.

Sources: `[web/src/lib/store/strategy-store.ts:1-31]()`

---

## Technical Implementation Details

### CLI Discovery and Shell Completion Mapping

Title: "CLI Discovery and Shell Completion Space"
```mermaid
graph LR
    subgraph "Natural_Language_Shell_Space"
        F_FISH["completions/fabric.fish"]
        F_ZSH["completions/_fabric"]
        F_BASH["completions/fabric.bash"]
    end

    subgraph "Code_Entity_Space"
        LS_FLAG["--liststrategies"]
        SCL_FLAG["--shell-complete-list"]
        SM_LIST["internal/plugins/strategy.StrategiesManager.ListStrategies()"]
        STRATEGY_FLAG["internal/cli.Flags.Strategy"]
        HANDLE_LISTING["internal/cli.handleListingCommands()"]
    end

    F_FISH --> SCL_FLAG
    F_ZSH --> SCL_FLAG
    F_BASH --> SCL_FLAG
    SCL_FLAG --> SM_LIST
    LS_FLAG --> HANDLE_LISTING
    HANDLE_LISTING --> SM_LIST
    STRATEGY_FLAG --> Chatter_BuildSession["internal/core.Chatter.BuildSession()"]
```
Sources: `[internal/core/chatter.go:36-93]`, `[web/static/strategies/strategies.json:1-11]`, `[web/src/lib/store/strategy-store.ts:1-31]()`

---

## Summary of Strategy-Related Code Entities

| Code Symbol | File Path | Description |
|:---|:---|:---|
| `ChatRequest.StrategyName` | `[internal/domain/domain.go:25-25]()` | Request parameter carrying the active strategy identifier. |
| `strategies` | `[web/src/lib/store/strategy-store.ts:7-7]()` | Svelte store holding available strategy metadata. |
| `selectedStrategy` | `[web/src/lib/store/strategy-store.ts:13-13]()` | Svelte store tracking currently selected strategy. |
| `fetchStrategies` | `[web/src/lib/store/strategy-store.ts:19-31]()` | Frontend service fetching strategy definitions. |
| `strategies.json` | `[web/static/strategies/strategies.json:1-11]()` | Static JSON asset defining available strategy entries. |

Sources: `[internal/domain/domain.go:15-26]`, `[web/static/strategies/strategies.json:1-11]`, `[web/src/lib/store/strategy-store.ts:1-31]()`

---

# Page: Pattern Discovery with suggest_pattern

# Pattern Discovery with suggest_pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/patterns/concall_summary/system.md](data/patterns/concall_summary/system.md)
- [data/patterns/create_bd_issue/system.md](data/patterns/create_bd_issue/system.md)
- [data/patterns/eisenhower_matrix/system.md](data/patterns/eisenhower_matrix/system.md)
- [data/patterns/extract_all_quotes/system.md](data/patterns/extract_all_quotes/system.md)
- [data/patterns/extract_bd_ideas/system.md](data/patterns/extract_bd_ideas/system.md)
- [data/patterns/generate_code_rules/system.md](data/patterns/generate_code_rules/system.md)
- [data/patterns/pattern_explanations.md](data/patterns/pattern_explanations.md)
- [data/patterns/suggest_gt_command/system.md](data/patterns/suggest_gt_command/system.md)
- [data/patterns/suggest_pattern/system.md](data/patterns/suggest_pattern/system.md)
- [data/patterns/suggest_pattern/user.md](data/patterns/suggest_pattern/user.md)
- [scripts/pattern_descriptions/.vscode/settings.json](scripts/pattern_descriptions/.vscode/settings.json)
- [scripts/pattern_descriptions/extract_patterns.py](scripts/pattern_descriptions/extract_patterns.py)
- [scripts/pattern_descriptions/pattern_descriptions.json](scripts/pattern_descriptions/pattern_descriptions.json)
- [scripts/pattern_descriptions/pattern_extracts.json](scripts/pattern_descriptions/pattern_extracts.json)

</details>



## Purpose and Scope

This document details Fabric's pattern discovery system, which assists users in locating appropriate patterns from the catalog of available patterns. The `suggest_pattern` feature processes user intent via natural language analysis and recommends the most suitable patterns to accomplish their objectives [data/patterns/suggest_pattern/system.md:1-5](). For additional information regarding pattern design and custom contributions, refer to [Creating and Contributing Patterns](). For details on the pattern registry and metadata schema, refer to [Pattern Metadata and Registry]().

Sources: [data/patterns/suggest_pattern/system.md:1-5](), [data/patterns/suggest_pattern/user.md:89-92]()

## Overview

Pattern discovery resolves a core usability challenge within AI augmentation frameworks: given hundreds of distinct prompt patterns, users often lack knowledge of which pattern fits a specific task. The `suggest_pattern` system functions as an intelligent recommendation engine that maps natural language intents to executable `fabric` CLI commands [data/patterns/suggest_pattern/system.md:9-15](), utilizing a strictly defined category taxonomy [data/patterns/suggest_pattern/system.md:16-43]() and a ranked output specification [data/patterns/suggest_pattern/system.md:64]().

Sources: [data/patterns/suggest_pattern/system.md:1-85](), [data/patterns/suggest_pattern/user.md:1-36]()

## Pattern Catalog Architecture (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserQuery["UserNaturalLanguageIntent"]
        IntentAnalysis["AIIntentInterpretation"]
        UserQuery --> IntentAnalysis
    end
    
    subgraph "CodeEntitySpace"
        PatternsDir["DirectoryDataPatterns"]
        SystemMD["FileSystemMd"]
        ExtractScript["ScriptExtractPatternsPy"]
        CatalogExtracts["JSONPatternExtracts"]
        CatalogDesc["JSONPatternDescriptions"]
        
        PatternsDir --> SystemMD
        PatternsDir --> ExtractScript
        ExtractScript --> CatalogExtracts
        ExtractScript --> CatalogDesc
    end
    
    subgraph "ExecutionBridge"
        SuggestPatternPattern["FileSuggestPatternSystemMd"]
        CatalogExtracts -.-> SuggestPatternPattern
        CatalogDesc -.-> SuggestPatternPattern
        IntentAnalysis --> SuggestPatternPattern
        SuggestPatternPattern --> ResultOutput["RankedRecommendations"]
    end
```

**Pattern Catalog Architecture Diagram**

This diagram bridges the Natural Language Space (representing user intents and queries) to the Code Entity Space (representing filesystem paths under `data/patterns/`, JSON descriptors, and Python extraction utilities under `scripts/pattern_descriptions/`).

Sources: [scripts/pattern_descriptions/extract_patterns.py:1-126](), [data/patterns/suggest_pattern/system.md:1-85](), [data/patterns/suggest_pattern/user.md:1-36]()

## Catalog Metadata Files

The pattern discovery system relies on metadata files generated and maintained by `scripts/pattern_descriptions/extract_patterns.py` [scripts/pattern_descriptions/extract_patterns.py:47-51]().

### pattern_extracts.json

Stores the first 500 words of each pattern's `system.md` file, allowing the AI engine to evaluate underlying pattern logic without parsing full directory trees [scripts/pattern_descriptions/extract_patterns.py:27-32](). 

```json
{
  "patterns": [
    {
      "patternName": "agility_story",
      "pattern_extract": "# IDENTITY and PURPOSE\n\nYou are an expert..."
    }
  ]
}
```

Sources: [scripts/pattern_descriptions/pattern_extracts.json:1-6](), [scripts/pattern_descriptions/extract_patterns.py:27-32]()

### pattern_descriptions.json

Maintains concise pattern descriptions and category tags [scripts/pattern_descriptions/pattern_descriptions.json:1-8]() used for structured taxonomy matching [data/patterns/suggest_pattern/system.md:16-43]().

```json
{
  "patterns": [
    {
      "patternName": "ai",
      "description": "Provide concise, insightful answers in brief bullets focused on core concepts.",
      "tags": ["AI", "ANALYSIS"]
    }
  ]
}
```

Sources: [scripts/pattern_descriptions/pattern_descriptions.json:1-17](), [scripts/pattern_descriptions/extract_patterns.py:35-51]()

## Pattern Category Taxonomy

```mermaid
graph LR
    subgraph "TaxonomyCategories"
        AI_CAT["AiCategory"]
        ANALYSIS_CAT["AnalysisCategory"]
        SECURITY_CAT["SecurityCategory"]
        DEVELOPMENT_CAT["DevelopmentCategory"]
        WRITING_CAT["WritingCategory"]
        EXTRACT_CAT["ExtractCategory"]
        SUMMARIZE_CAT["SummarizeCategory"]
        BUSINESS_CAT["BusinessCategory"]
    end
```

**Pattern Category Taxonomy Diagram**

The `suggest_pattern` prompt enforces a standardized category taxonomy [data/patterns/suggest_pattern/system.md:16-43]() to classify incoming user requests [data/patterns/suggest_pattern/system.md:9-15]().

| Category | Example Patterns | Typical Use Cases |
|----------|------------------|-------------------|
| **SECURITY** | `analyze_threat_report`, `analyze_malware`, `create_command` | Security analysis, threat modeling, vulnerability assessment [data/patterns/suggest_pattern/system.md:36]() |
| **ANALYSIS** | `analyze_claims`, `analyze_prose`, `analyze_presentation` | Content evaluation, quality assessment [data/patterns/suggest_pattern/system.md:21]() |
| **WRITING** | `create_summary`, `improve_writing`, `clean_text` | Content creation and stylistic refinement [data/patterns/suggest_pattern/system.md:42]() |
| **EXTRACT** | `extract_wisdom`, `extract_ideas`, `extract_references` | Information extraction across unstructured content types [data/patterns/suggest_pattern/system.md:30]() |
| **DEVELOPMENT** | `explain_code`, `review_code`, `create_prd` | Software development, project design, coding workflows [data/patterns/suggest_pattern/system.md:28]() |
| **BUSINESS** | `extract_affiliate_products`, `analyze_monetization_opportunities`, `extract_video_commerce_entities` | Identifying revenue, sponsorship, and monetization strategies [data/patterns/suggest_pattern/system.md:23]() |

Sources: [data/patterns/suggest_pattern/system.md:18-42](), [scripts/pattern_descriptions/pattern_descriptions.json:1-235](), [data/patterns/pattern_explanations.md:1-48]()

## The suggest_pattern Execution Pipeline (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["UserNaturalLanguageRequest"]
    end

    subgraph "PipelineExecution"
        Step1["AnalyzeUserInputCommand"]
        Step2["CategorizeRequestCommand"]
        Step3["SuggestPatternsCommand"]
        Step4["ProvideContextCommand"]

        Step1 --> Step2
        Step2 --> Step3
        Step3 --> Step4
    end

    subgraph "CodeEntitySpace"
        SystemPromptFile["FileSuggestPatternSystemMd"]
        PatternMetadataFiles["FilesPatternDescriptionsJson"]
        FabricCLIExecution["ExecutableFabricPattern"]
    end

    UserPrompt --> SystemPromptFile
    SystemPromptFile --> Step1
    PatternMetadataFiles -. "informs lookup" .-> Step3
    Step4 --> FabricCLIExecution
```

**suggest_pattern Execution Pipeline Diagram**

This execution pipeline connects natural language user inputs to the core prompt file (`data/patterns/suggest_pattern/system.md`), metadata lookups (`pattern_descriptions.json`), and executable CLI pattern targets (`fabric --pattern`).

Sources: [data/patterns/suggest_pattern/system.md:7-68](), [scripts/pattern_descriptions/pattern_descriptions.json:1-235]()

## Pattern Discovery Workflow

```mermaid
sequenceDiagram
    participant User as User
    participant CLI as fabric_CLI
    participant AI as AIVendorPlugin
    participant Catalog as MetadataRegistry

    User->>CLI: fabric --pattern suggest_pattern
    Note over User,CLI: User passes query via stdin
    
    CLI->>Catalog: Read system prompt
    Catalog-->>CLI: Return system prompt
    
    CLI->>AI: Send ChatRequest
    Note over AI: AI matches intent against taxonomy
    
    AI-->>CLI: Return ranked recommendations
    CLI-->>User: Output markdown recommendations
    
    User->>CLI: fabric --pattern recommended_pattern
    Note over CLI,AI: Execute chosen pattern
```

**Pattern Discovery Interaction Flow Diagram**

This sequence details the interaction loop from a user invocation of `suggest_pattern` through the `AIVendorPlugin` execution layer and back to an executable pattern command.

Sources: [data/patterns/suggest_pattern/system.md:1-85](), [data/patterns/suggest_pattern/user.md:1-36]()

## Catalog Maintenance Script: extract_patterns.py

The background synchronization of pattern metadata is governed by `scripts/pattern_descriptions/extract_patterns.py` [scripts/pattern_descriptions/extract_patterns.py:35-51]().

### Script Architecture

- **Scanning**: Iterates through local pattern directories (`data/patterns/` or `~/.config/fabric/patterns`) [scripts/pattern_descriptions/extract_patterns.py:40-44]().
- **Extraction**: Reads `system.md` and generates a 500-word extract via `get_pattern_extract()` [scripts/pattern_descriptions/extract_patterns.py:27-32]().
- **Persistence**: Updates `pattern_extracts.json` and `pattern_descriptions.json` incrementally [scripts/pattern_descriptions/extract_patterns.py:99-118]().

Sources: [scripts/pattern_descriptions/extract_patterns.py:1-126]()

## Usage Examples

### Example 1: Security Incident Analysis

**User Query**: "I need to analyze a security breach log and extract remediation steps."

**suggest_pattern Output Format**:
```markdown
# Recommended Patterns

## 1. analyze_incident (Primary)
**Why**: Efficiently extract and organize key details from cybersecurity breach articles [data/patterns/pattern_explanations.md:17]().
**Command**: `fabric --pattern analyze_incident < incident.log`

## 2. analyze_logs (Secondary)
**Why**: Analyze server logs to identify patterns and anomalies [data/patterns/pattern_explanations.md:19]().
**Command**: `fabric --pattern analyze_logs < incident.log`
```

Sources: [data/patterns/suggest_pattern/user.md:37-40](), [data/patterns/pattern_explanations.md:17-19]()

---

# Page: Pattern Metadata and Registry

# Pattern Metadata and Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/patterns/analyze_monetization_opportunities/system.md](data/patterns/analyze_monetization_opportunities/system.md)
- [data/patterns/audit_consent/system.md](data/patterns/audit_consent/system.md)
- [data/patterns/chinese_article_summary/system.md](data/patterns/chinese_article_summary/system.md)
- [data/patterns/chinese_article_summary/user.md](data/patterns/chinese_article_summary/user.md)
- [data/patterns/chinese_code_review/system.md](data/patterns/chinese_code_review/system.md)
- [data/patterns/chinese_contract_review/system.md](data/patterns/chinese_contract_review/system.md)
- [data/patterns/chinese_contract_review/user.md](data/patterns/chinese_contract_review/user.md)
- [data/patterns/chinese_news_translate/system.md](data/patterns/chinese_news_translate/system.md)
- [data/patterns/chinese_news_translate/user.md](data/patterns/chinese_news_translate/user.md)
- [data/patterns/chinese_poetry_analysis/system.md](data/patterns/chinese_poetry_analysis/system.md)
- [data/patterns/chinese_poetry_analysis/user.md](data/patterns/chinese_poetry_analysis/user.md)
- [data/patterns/concall_summary/system.md](data/patterns/concall_summary/system.md)
- [data/patterns/eisenhower_matrix/system.md](data/patterns/eisenhower_matrix/system.md)
- [data/patterns/extract_affiliate_products/system.md](data/patterns/extract_affiliate_products/system.md)
- [data/patterns/extract_video_commerce_entities/system.md](data/patterns/extract_video_commerce_entities/system.md)
- [data/patterns/generate_code_rules/system.md](data/patterns/generate_code_rules/system.md)
- [data/patterns/judge_ultimate_law/README.md](data/patterns/judge_ultimate_law/README.md)
- [data/patterns/judge_ultimate_law/system.md](data/patterns/judge_ultimate_law/system.md)
- [data/patterns/lens_deconstructive/system.md](data/patterns/lens_deconstructive/system.md)
- [data/patterns/lens_rhetorical/system.md](data/patterns/lens_rhetorical/system.md)
- [data/patterns/lens_stoic/system.md](data/patterns/lens_stoic/system.md)
- [data/patterns/pattern_explanations.md](data/patterns/pattern_explanations.md)
- [data/patterns/suggest_pattern/system.md](data/patterns/suggest_pattern/system.md)
- [data/patterns/suggest_pattern/user.md](data/patterns/suggest_pattern/user.md)
- [data/patterns/t_analyze_challenge_handling/system.md](data/patterns/t_analyze_challenge_handling/system.md)
- [data/patterns/t_check_metrics/system.md](data/patterns/t_check_metrics/system.md)
- [data/patterns/t_create_h3_career/system.md](data/patterns/t_create_h3_career/system.md)
- [data/patterns/t_create_opening_sentences/system.md](data/patterns/t_create_opening_sentences/system.md)
- [data/patterns/t_describe_life_outlook/system.md](data/patterns/t_describe_life_outlook/system.md)
- [data/patterns/t_extract_intro_sentences/system.md](data/patterns/t_extract_intro_sentences/system.md)
- [data/patterns/t_extract_panel_topics/system.md](data/patterns/t_extract_panel_topics/system.md)
- [data/patterns/t_find_blindspots/system.md](data/patterns/t_find_blindspots/system.md)
- [data/patterns/t_find_negative_thinking/system.md](data/patterns/t_find_negative_thinking/system.md)
- [data/patterns/t_find_neglected_goals/system.md](data/patterns/t_find_neglected_goals/system.md)
- [data/patterns/t_give_encouragement/system.md](data/patterns/t_give_encouragement/system.md)
- [data/patterns/ultimate_law_safety/system.md](data/patterns/ultimate_law_safety/system.md)
- [scripts/pattern_descriptions/extract_patterns.py](scripts/pattern_descriptions/extract_patterns.py)
- [scripts/pattern_descriptions/pattern_descriptions.json](scripts/pattern_descriptions/pattern_descriptions.json)
- [scripts/pattern_descriptions/pattern_extracts.json](scripts/pattern_descriptions/pattern_extracts.json)

</details>



This page documents the static metadata layer that describes Fabric's extensive pattern library. It details how metadata is generated, the structure of the registry files, specialized pattern families (commerce, telos, Chinese, lens, and ethics/audit patterns), and the automated extraction and maintenance tooling used to maintain pattern quality across the codebase.

---

## 1. Overview and Architecture

Fabric maintains a structured catalog of metadata for its patterns to enable discovery, categorization, and AI-powered suggestions. This system bridges the gap between raw Markdown files on the filesystem and the structured data required by the application's interfaces and CLI tooling.

| File | Location | Purpose |
|---|---|---|
| `pattern_descriptions.json` | `scripts/pattern_descriptions/` | Registry of pattern names, human-readable descriptions, and category tags. [scripts/pattern_descriptions/pattern_descriptions.json:1-9]() |
| `pattern_extracts.json` | `scripts/pattern_descriptions/` | Contains the first 500 words of each pattern's `system.md` for LLM context. [scripts/pattern_descriptions/pattern_extracts.json:1-10]() |
| `extract_patterns.py` | `scripts/pattern_descriptions/` | Utility to scan the patterns directory and update the JSON registries. [scripts/pattern_descriptions/extract_patterns.py:3-7]() |
| `pattern_explanations.md` | `data/patterns/` | A Markdown reference of one-line AI-generated summaries. [data/patterns/pattern_explanations.md:1-10]() |

Sources: [scripts/pattern_descriptions/pattern_descriptions.json:1-65](), [scripts/pattern_descriptions/pattern_extracts.json:1-30](), [scripts/pattern_descriptions/extract_patterns.py:1-7](), [data/patterns/pattern_explanations.md:1-50]()

Diagram: Metadata Processing Flow (Natural Language Space to Code Entity Space)
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        PatternMarkdownFiles["PatternMarkdownFiles"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        extract_patterns["scripts/pattern_descriptions/extract_patterns.py"]
        pattern_descriptions["scripts/pattern_descriptions/pattern_descriptions.json"]
        pattern_extracts["scripts/pattern_descriptions/pattern_extracts.json"]
        WebUIStaticData["WebUIStaticData"]
        suggest_pattern["data/patterns/suggest_pattern/system.md"]
    end

    PatternMarkdownFiles -->|"ScansAndTruncates"| extract_patterns
    extract_patterns -->|"AppendsNewEntries"| pattern_descriptions
    extract_patterns -->|"AppendsNewExtracts"| pattern_extracts
    pattern_descriptions -->|"StaticAsset"| WebUIStaticData
    pattern_descriptions -->|"ManualSync"| suggest_pattern
```
Sources: [scripts/pattern_descriptions/extract_patterns.py:35-102](), [data/patterns/suggest_pattern/system.md:70-90](), [scripts/pattern_descriptions/pattern_descriptions.json:1-100]()

---

## 2. `extract_patterns.py` Implementation

The `extract_patterns.py` script is the core utility for maintaining the registry. It implements incremental update logic to ensure existing manual descriptions and tags are preserved while new patterns are discovered [scripts/pattern_descriptions/extract_patterns.py:13-24]().

### Key Functions and Data Flow
- **`load_existing_file(filepath)`**: Safely loads existing JSON or returns a default structure if the file is missing or malformed to prevent data loss during script execution [scripts/pattern_descriptions/extract_patterns.py:13-24]().
- **`get_pattern_extract(pattern_path)`**: Reads the `system.md` file, splits the content into tokens, and returns the first 500 words [scripts/pattern_descriptions/extract_patterns.py:27-32]().
- **`extract_pattern_info()`**: Resolves the patterns directory (checking `data/patterns` in the repo or `~/.config/fabric/patterns`) and compares the filesystem against existing JSON entries [scripts/pattern_descriptions/extract_patterns.py:35-57]().
- **`save_pattern_files()`**: Serializes the updated pattern extracts and descriptions back to disk with standard indentation (`indent=2`) [scripts/pattern_descriptions/extract_patterns.py:105-118]().

Sources: [scripts/pattern_descriptions/extract_patterns.py:13-118]()

Diagram: Pattern Extraction Pipeline Sequence
```mermaid
sequenceDiagram
    participant PY as "scripts/pattern_descriptions/extract_patterns.py"
    participant FS as "PatternDirectories"
    participant PD as "scripts/pattern_descriptions/pattern_descriptions.json"
    participant PE as "scripts/pattern_descriptions/pattern_extracts.json"

    PY->>FS: "os.listdir(patterns_dir)"
    FS-->>PY: "PatternDirectories"
    PY->>PY: "load_existing_file(PD)"
    PY->>PY: "load_existing_file(PE)"
    loop For each pattern directory
        PY->>FS: "Check for system.md"
        alt system.md exists
            PY->>PY: "Check if pattern is new"
            alt New pattern
                PY->>PY: "get_pattern_extract(pattern_path)"
                PY->>PY: "Append to new_extracts"
                PY->>PY: "Append to new_descriptions"
            end
        else
            PY->>PY: "Log invalid directory"
        end
    end
    PY->>PD: "Save updated JSON"
    PY->>PE: "Save updated JSON"
```
Sources: [scripts/pattern_descriptions/extract_patterns.py:13-118]()

---

## 3. Pattern Auditing and Maintenance Tooling

The auditing and extraction utilities provide automated checks to ensure the health, consistency, and completeness of the pattern ecosystem.

### Maintenance Checks
- **Thin Patterns**: Identifies `system.md` files with insufficient instruction depth, signaling incomplete or stub patterns [scripts/pattern_descriptions/extract_patterns.py:62-66]().
- **Bloated Patterns**: Detects files exceeding token thresholds, preventing accidental embedding of large datasets or raw transcripts [scripts/pattern_descriptions/extract_patterns.py:27-32]().
- **Missing INPUT Marker**: Ensures every pattern contains a `# INPUT` section required for CLI data piping [scripts/pattern_descriptions/extract_patterns.py:64-66]().

Sources: [scripts/pattern_descriptions/extract_patterns.py:1-126]()

Diagram: Audit Script Analysis Routing (Natural Language Space to Code Entity Space)
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        PatternMarkdownFiles["PatternMarkdownFiles"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        extract_patterns["scripts/pattern_descriptions/extract_patterns.py"]
        flags_go["internal/cli/flags.go"]
        locales_json["internal/i18n/locales.json"]
    end

    PatternMarkdownFiles -->|"ValidatesLineCount"| extract_patterns
    flags_go -->|"ChecksConfiguration"| extract_patterns
    locales_json -->|"VerifiesLocaleKeys"| extract_patterns
```
Sources: [scripts/pattern_descriptions/extract_patterns.py:1-126](), [scripts/pattern_descriptions/pattern_descriptions.json:1-10]()

---

## 4. Registry JSON File Structures

### `pattern_descriptions.json`
This file serves as the primary catalog for the Web UI and `suggest_pattern`. It maps pattern names to human-readable metadata [scripts/pattern_descriptions/pattern_descriptions.json:1-10]().

| Field | Type | Description |
|---|---|---|
| `patternName` | string | The directory name of the pattern (e.g., `agility_story`) [scripts/pattern_descriptions/pattern_descriptions.json:4-5](). |
| `description` | string | A concise summary of the pattern's function [scripts/pattern_descriptions/pattern_descriptions.json:5-5](). |
| `tags` | string[] | Categories used for filtering (e.g., `DEVELOPMENT`, `BUSINESS`) [scripts/pattern_descriptions/pattern_descriptions.json:6-8](). |

Sources: [scripts/pattern_descriptions/pattern_descriptions.json:4-56](), [data/patterns/pattern_explanations.md:5-50]()

### `pattern_extracts.json`
This file contains truncated versions of the `system.md` prompts. It provides the "Identity and Purpose" context for LLM-based discovery tools without requiring the full pattern library to be loaded into a context window [scripts/pattern_descriptions/pattern_extracts.json:1-10]().

Sources: [scripts/pattern_descriptions/pattern_extracts.json:1-25]()

---

## 5. Notable Pattern Families

### Commerce Intelligence
Specialized patterns enhance the framework's ability to extract commercial value from transcripts:
- **`extract_affiliate_products`**: Differentiates between sponsored and organic affiliate opportunities, estimating commission tiers [data/patterns/extract_affiliate_products/system.md:1-10]().
- **`extract_video_commerce_entities`**: Identifies implicit product signals (gear worn, tools used) within video content and ranks top purchase candidates [data/patterns/extract_video_commerce_entities/system.md:1-10]().
- **`analyze_monetization_opportunities`**: Analyzes audience intent to suggest revenue quick wins [data/patterns/analyze_monetization_opportunities/system.md:1-15]().
- **`eisenhower_matrix`**: Parses unstructured task lists and classifies them into urgency/importance quadrants [data/patterns/eisenhower_matrix/system.md:1-15]().

Sources: [data/patterns/extract_affiliate_products/system.md:1-45](), [data/patterns/extract_video_commerce_entities/system.md:1-50](), [data/patterns/analyze_monetization_opportunities/system.md:1-52](), [data/patterns/eisenhower_matrix/system.md:1-49]()

### Telos Patterns (`t_*`)
A family of patterns prefixed with `t_` are designed for self-reflection and personal development, focusing on critical thinking and goal setting [data/patterns/suggest_pattern/system.md:76]().
- **`t_analyze_challenge_handling`**: Analyzes how challenges are handled [data/patterns/suggest_pattern/system.md:76]().
- **`t_check_dunning_kruger`**: Checks for Dunning-Kruger effect [data/patterns/suggest_pattern/system.md:76]().
- **`t_check_metrics`**: Evaluates personal metrics [data/patterns/suggest_pattern/system.md:76]().
- **`t_describe_life_outlook`**: Describes one's life outlook [data/patterns/suggest_pattern/system.md:76]().
- **`t_extract_intro_sentences`**: Extracts introductory sentences [data/patterns/suggest_pattern/system.md:76]().
- **`t_find_blindspots`**: Identifies personal blindspots [data/patterns/suggest_pattern/system.md:76]().
- **`t_find_negative_thinking`**: Detects negative thinking patterns [data/patterns/suggest_pattern/system.md:76]().
- **`t_red_team_thinking`**: Applies red team thinking to personal plans [data/patterns/suggest_pattern/system.md:76]().

Sources: [data/patterns/suggest_pattern/system.md:76]()

### Chinese Patterns (`chinese_*`)
Patterns designed for processing Chinese language content, handling translation, summarization, and analysis:
- **`chinese_article_summary`**: Summarizes Chinese articles [data/patterns/chinese_article_summary/system.md:1-5]().
- **`chinese_code_review`**: Reviews Chinese code [data/patterns/chinese_code_review/system.md:1-5]().
- **`chinese_contract_review`**: Reviews Chinese contracts [data/patterns/chinese_contract_review/system.md:1-10]().
- **`chinese_news_translate`**: Translates Chinese news [data/patterns/chinese_news_translate/system.md:1-10]().
- **`chinese_poetry_analysis`**: Analyzes Chinese poetry [data/patterns/chinese_poetry_analysis/system.md:1-10]().

Sources: [data/patterns/suggest_pattern/system.md:76](), [data/patterns/chinese_contract_review/system.md:1-10](), [data/patterns/chinese_news_translate/system.md:1-10](), [data/patterns/chinese_poetry_analysis/system.md:1-10]()

### Lens Patterns
Lens patterns provide specialized analytical viewpoints for reading and critiquing texts:
- **`lens_deconstructive`**: Examines texts through post-structuralist close reading, identifying binary oppositions, hierarchies, and self-undermining logic [data/patterns/lens_deconstructive/system.md:1-18]().
- **`lens_stoic`**: Evaluates input through classical Stoic philosophy and historical intellectual lineages [data/patterns/lens_stoic/system.md:1-18]().
- **`lens_rhetorical`**: Analyzes persuasive strategies, ethos, pathos, logos, and rhetorical devices [data/patterns/lens_rhetorical/system.md:1-18]().

Sources: [data/patterns/lens_deconstructive/system.md:1-18](), [data/patterns/lens_stoic/system.md:1-18](), [data/patterns/lens_rhetorical/system.md:1-18](), [data/patterns/suggest_pattern/system.md:76]()

### Ethics and Audit Patterns
Specialized frameworks designed to evaluate systemic transparency, decision fairness, and consent mechanisms:
- **`audit_consent`**: Evaluates whether consent in interactions or agreements is genuine or manufactured across a five-test framework [data/patterns/pattern_explanations.md:42-42]().
- **`audit_transparency`**: Audits decisions, systems, and algorithms for explainability across five dimensions [data/patterns/pattern_explanations.md:43-43]().
- **`check_falsifiability`**: Assesses arguments and models for empirical testability and scientific rigor.

Sources: [data/patterns/pattern_explanations.md:42-45]()

### PKM and Knowledge Management
- **`generate_frontmatter`**: Generates valid YAML frontmatter including `title`, `aliases`, `tags`, `type`, `status`, and `summary` for Markdown notes.
- **`generate_code_rules`**: Distills tutorials and transcripts into concise rules for AI-assisted coding tools [data/patterns/generate_code_rules/system.md:1-5]().

Sources: [data/patterns/generate_code_rules/system.md:1-10]()

---

## 6. Integration with `suggest_pattern`

The `suggest_pattern` feature relies on the metadata registry to provide recommendations.

- **`system.md`**: Defines a 23-category taxonomy (e.g., `AI`, `ANALYSIS`, `BILL`, `BUSINESS`, `CR THINKING`, `DEVOPS`) to match user requests [data/patterns/suggest_pattern/system.md:18-42]().
- **`user.md`**: Acts as a reference index, listing pattern names and descriptions by category to provide the LLM with a searchable map of the framework [data/patterns/suggest_pattern/user.md:35-212]().

Sources: [data/patterns/suggest_pattern/system.md:18-42](), [data/patterns/suggest_pattern/user.md:35-212]()

---

# Page: Workflows: Chaining Patterns

# Workflows: Chaining Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Using-Workflows.md](docs/Using-Workflows.md)
- [docs/examples/fact-checked-brief.yaml](docs/examples/fact-checked-brief.yaml)
- [docs/examples/meeting-followup.yaml](docs/examples/meeting-followup.yaml)
- [docs/examples/study-kit.yaml](docs/examples/study-kit.yaml)
- [internal/cli/workflow.go](internal/cli/workflow.go)
- [internal/cli/workflow_test.go](internal/cli/workflow_test.go)

</details>



Fabric's workflow system enables the composition of multiple AI patterns into sequential pipelines, where the output of one step is piped directly into the next. This page documents the `--workflow` flag, the YAML/JSON workflow file format, step execution and output passing mechanisms implemented in `[internal/cli/workflow.go]()`, and the built-in examples located in `[docs/examples/]`.

## Purpose and Scope

The workflow subsystem allows users to automate multi-stage AI tasks without resorting to manual shell pipelines (e.g., piping `fabric -p step1 | fabric -p step2`). By defining steps in a structured configuration file, users can orchestrate pattern execution, pass context or raw outputs between steps, override models and vendors per step, and apply localized variables. This document details the underlying Go data structures, validation logic, execution loop, and configuration rules.

Sources: `[internal/cli/workflow.go:1-32]`, `[docs/Using-Workflows.md:1-18]()`

## Workflow Definition and File Format

Workflows are declared using YAML or JSON files that specify an optional workflow name and an ordered sequence of steps `[internal/cli/workflow.go:21-32]`, `[docs/Using-Workflows.md:21-34]()`. The data structure is defined by the `Workflow` and `WorkflowStep` Go structs in `[internal/cli/workflow.go:21-32]`:

```yaml
name: my-workflow-name
steps:
  - pattern: first_pattern_name
    input: "Optional custom input for the first step"
    variables:
      key1: value1
    model: gpt-4o
    vendor: OpenAI
  - pattern: second_pattern_name
    model: claude-3-opus
    vendor: Anthropic
```

Each `WorkflowStep` supports fields such as `Pattern`, `Input`, `Variables`, `Model`, and `Vendor` `[internal/cli/workflow.go:26-32]`, `[docs/Using-Workflows.md:38-44]()`.

Sources: `[internal/cli/workflow.go:21-32]`, `[docs/Using-Workflows.md:21-45]()`

## Workflow Loading and Validation

Workflows are loaded via `LoadWorkflow(path string)` which resolves the filesystem path, reads the file, and unmarshals its content into a `Workflow` pointer `[internal/cli/workflow.go:47-63]()`. Before execution, pre-flight checks are performed by the `Validate(patterns patternResolver)` method `[internal/cli/workflow.go:74-100]()`. This ensures that at least one step is defined, pattern names are non-empty, consecutive duplicate patterns are avoided, and named patterns resolve against the underlying store via `patternResolver` (`[internal/cli/workflow.go:34-37]`, `[internal/cli/workflow.go:74-100]()`).

Title: Workflow Validation Architecture
```mermaid
graph TD
    UserCommand["UserCommand"] -->|"--workflow path"| LoadWorkflow["cli.LoadWorkflow(path)"]
    LoadWorkflow -->|Read file & Unmarshal| WorkflowStruct["cli.Workflow struct"]
    WorkflowStruct -->|Calls| ValidateMethod["cli.Workflow.Validate(patternResolver)"]
    ValidateMethod -->|Check non-empty steps| CheckSteps["len(wf.Steps) > 0"]
    ValidateMethod -->|Check pattern names| CheckNames["step.Pattern != ''"]
    ValidateMethod -->|Check consecutive duplicates| CheckDupes["name != prev"]
    ValidateMethod -->|Check pattern store| CheckStore["fsdb.PatternResolver.GetRaw(name)"]
    CheckSteps & CheckNames & CheckDupes & CheckStore -->|Success| Ready["Workflow ready for cli.runWorkflow"]
    CheckStore -->|Failure| ErrorPath["Return validation error"]
```
**Diagram: Workflow Validation Architecture**
Sources: `[internal/cli/workflow.go:34-100]`, `[internal/cli/workflow_test.go:14-24]()`

Sources: `[internal/cli/workflow.go:34-100]`, `[internal/cli/workflow_test.go:14-24]()`

## Workflow Execution and Step Output Passing

The core execution logic resides in `runWorkflow(...)` `[internal/cli/workflow.go:104-197]()`. It iterates through each `WorkflowStep`, resolves inputs and overrides, instantiates execution components through `core.PluginRegistry` (`[internal/cli/workflow.go:105]`), and pipes assistant outputs between steps (`[internal/cli/workflow.go:193-194]()`).

Title: Execution Pipeline Data Flow
```mermaid
graph TD
    RunWorkflow["cli.runWorkflow(registry, wf, input, flags, chatOptions)"] --> LoopSteps["Iterate cli.WorkflowStep"]
    LoopSteps --> ResolveInput["cli.resolveStepInputWithOverride(step, input)"]
    ResolveInput --> ResolveConfig["Resolve model, vendor, and variables"]
    ResolveConfig --> InitChatter["core.PluginRegistry.GetChatter(...)"]
    InitChatter --> BuildReq["Construct domain.ChatRequest"]
    BuildReq --> SendChatter["core.Chatter.Send(...)"]
    SendChatter --> GetSession["Returns *fsdb.Session"]
    GetSession --> ExtractOutput["cli.extractStepOutput(session)"]
    ExtractOutput -->|Output becomes next input| LoopSteps
    ExtractOutput -->|Last step output| FinalResult["Return final result string"]
```
**Diagram: Workflow Execution Pipeline**
Sources: `[internal/cli/workflow.go:104-212]()`

### Step Execution Mechanics
1. **Input Resolution**: `resolveStepInputWithOverride` determines whether to use custom step input or the piped output of the previous step `[internal/cli/workflow.go:125-128]()`.
2. **Configuration Overrides**: Step-specific `Model` and `Vendor` override global flags if defined `[internal/cli/workflow.go:133-140]()`. Variables are merged via `mergeVars` with step variables taking precedence over global variables `[internal/cli/workflow.go:159]()`.
3. **Chatter Initialization**: `registry.GetChatter` initializes a `core.Chatter` instance for the step `[internal/cli/workflow.go:145-149]()`. Streaming (`--stream`) is restricted to the final step only (`[internal/cli/workflow.go:143]()`).
4. **Output Extraction**: `extractStepOutput` extracts, trims, and validates the assistant response from the `fsdb.Session` (`[internal/cli/workflow.go:186-189]`, `[internal/cli/workflow.go:201-212]()`).

Sources: `[internal/cli/workflow.go:104-212]()`

## CLI Integration and Flag Propagation

Workflows are executed via the `--workflow` CLI flag (`[docs/Using-Workflows.md:14]()`):

```bash
cat transcript.txt | fabric --workflow docs/examples/meeting-followup.yaml --copy
fabric --workflow docs/examples/study-kit.yaml -o cards.md
```

### Flag Rules during Workflows
* **Global Flags**: `-m`, `-V`, `-v`, `-C`, `--strategy`, and `-g` apply across all steps unless overridden locally (`[docs/Using-Workflows.md:59-65]()`).
* **Output Flags**: `-c` (copy) and `-o` (file output) apply exclusively to the final result of the last step (`[docs/Using-Workflows.md:66]()`).
* **Streaming**: `--stream` is scoped strictly to the final step (`[internal/cli/workflow.go:143]`, `[docs/Using-Workflows.md:69]()`).
* **Ignored Flags**: `--session` is ignored during workflow execution (`[docs/Using-Workflows.md:73]()`).

Sources: `[internal/cli/workflow.go:143]`, `[docs/Using-Workflows.md:14-74]()`

## Example Workflows

Fabric provides pre-configured examples under `[docs/examples/]`:

### Meeting Follow-up (`meeting-followup.yaml`)
Summarizes a meeting transcript and turns it into a formal email (`[docs/examples/meeting-followup.yaml:1-9]()`):
```yaml
name: meeting-followup
steps:
  - pattern: summarize_meeting
  - pattern: create_formal_email
```

### Study Kit (`study-kit.yaml`)
Converts long-form transcripts or notes into lecture summaries and flashcards (`[docs/examples/study-kit.yaml:1-10]()`):
```yaml
name: study-kit
steps:
  - pattern: summarize_lecture
  - pattern: create_flash_cards
```

### Fact-Checked Brief (`fact-checked-brief.yaml`)
Demonstrates heterogeneous model assignment across steps (e.g., using a high-capability model for analytical reasoning and a faster model for summarization) (`[docs/examples/fact-checked-brief.yaml:1-18]()`):
```yaml
name: fact-checked-brief
steps:
  - pattern: analyze_claims
    vendor: Anthropic
    model: claude-opus-5-5
  - pattern: create_5_sentence_summary
    vendor: Anthropic
    model: claude-haiku-4-5
```

Sources: `[docs/examples/meeting-followup.yaml:1-9]`, `[docs/examples/study-kit.yaml:1-10]`, `[docs/examples/fact-checked-brief.yaml:1-18]`, `[docs/Using-Workflows.md:88-121]()`

---

# Page: AI Provider Integration

# AI Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/plugins/ai/vendors.go](internal/plugins/ai/vendors.go)
- [internal/plugins/ai/vendors_race_test.go](internal/plugins/ai/vendors_race_test.go)
- [internal/plugins/ai/vendors_test.go](internal/plugins/ai/vendors_test.go)
- [internal/plugins/plugin.go](internal/plugins/plugin.go)
- [internal/plugins/plugin_test.go](internal/plugins/plugin_test.go)

</details>



## Purpose and Scope

This page documents Fabric's plugin-based AI provider integration system, which abstracts multiple AI vendors behind a unified architecture. The system handles diverse communication protocols, from native SDKs to local HTTP servers and CLI wrappers, while providing a consistent interface for the application [internal/plugins/ai/vendors.go:23-44]().

The architecture consists of:
- **Vendors Manager** (`ai.VendorsManager`) — Manages vendor lifecycle, discovery, concurrency locks, and case-insensitive lookup [internal/plugins/ai/vendors.go:23-44]().
- **Vendor Interface** (`ai.Vendor`) — Defines the core contract implemented by all AI providers [internal/plugins/ai/vendors_test.go:13-34]().
- **Plugin Registry** (`PluginRegistry`) — The central hub for initializing and configuring available vendors, supporting OpenAI-compatible and native integration tiers.

The system supports several integration tiers:
1. **Native plugins** — Full SDK integration (Anthropic, Gemini, Vertex AI, Bedrock, Copilot).
2. **OpenAI-compatible** — Generic HTTP client supporting dynamic and static model lists across 150+ providers.
3. **Local models & CLI Wrappers** — Self-hosted servers (Ollama, LM Studio, llama.cpp) and local subscription integrations like the Claude Code CLI plugin.
4. **Enterprise Gateways** — Azure AI Gateway and Entra ID authenticated backends.

For details on specific implementations, see:
- Plugin Architecture and Vendor Interface: [Plugin Architecture and Vendor Interface](#4.1)
- Vendor Configuration and Selection: [Vendor Configuration and Selection](#4.2)
- OpenAI and compatible providers: [OpenAI and Compatible Providers](#4.3)
- Anthropic (Claude): [Anthropic Integration](#4.4)
- Gemini and Vertex AI: [Gemini and Vertex AI Integration](#4.5)
- Azure, Ollama, Bedrock, and others: [Azure, Ollama, Bedrock, and Other Providers](#4.6)
- Chat Processing and Message Flow: [Chat Processing and Message Flow](#4.7)
- Advanced Model Features: [Advanced Model Features](#4.8)

Sources: [internal/plugins/ai/vendors.go:23-44](), [internal/plugins/ai/vendors_test.go:13-34]()

---

## Provider Architecture Overview

Fabric's AI provider system is organized into integration tiers that manage concurrency, model catalog caching, and request dispatching across multiple vendors using `ai.VendorsManager` [internal/plugins/ai/vendors.go:23-44]().

### Diagram: High-Level Orchestration and Plugin Manager

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserIntent["UserIntentAndCLIFlags"] --> VendorSelection["VendorSelectionLogic"]
    end

    subgraph "CodeEntitySpace"
        VM["ai.VendorsManager"]
        AI_Vendor["ai.Vendor"]
        ModelsResult["ai.VendorsModels"]

        VM -- "ManagesCollectionOf" --> AI_Vendor
        VM -- "CachesModelsVia" --> ModelsResult
        VendorSelection -- "FindsByName" --> AI_Vendor
        VendorSelection -- "GetModels" --> VM
    end

    UserIntent --> VendorSelection
```

**Diagram: Natural Language to Code Entity Mapping for Vendor Management**

The `ai.VendorsManager` struct holds collections of configured vendors and manages thread-safe model fetching (`GetModels`) using `sync.Mutex` [internal/plugins/ai/vendors.go:23-29](). Adding new vendors automatically invalidates cached models to ensure dynamic updates [internal/plugins/ai/vendors.go:34-43](), [internal/plugins/ai/vendors_test.go:38-56](). Concurrent access is protected against data races during model discovery [internal/plugins/ai/vendors_race_test.go:37-59]().

Sources: [internal/plugins/ai/vendors.go:23-44](), [internal/plugins/ai/vendors_test.go:38-56](), [internal/plugins/ai/vendors_race_test.go:37-59]()

---

## Vendor Plugin Lifecycle and Concurrency

### Plugin Base and Configuration

All AI vendor plugins embed `plugins.PluginBase` [internal/plugins/plugin.go:28-37](), which provides common functionality for configuration, setup questions, and environment variable management. The `NewVendorPluginBase` function centralizes the initialization pattern for AI vendor plugins, setting up the plugin name, environment variable prefix, and a custom configuration function [internal/plugins/plugin.go:44-51](), [internal/plugins/plugin_test.go:11-27](). This base handles adding settings, setup questions, and managing sensitive values like API keys [internal/plugins/plugin.go:60-104](), [internal/plugins/plugin.go:161-170]().

### Model Discovery and Thread Safety

Vendors are registered via `AddVendors`, which stores them with lowercase keys for case-insensitive lookup using `FindByName` [internal/plugins/ai/vendors.go:34-44](), [internal/plugins/ai/vendors.go:84-86](). When model lists are requested through `GetModels`, a thread-safe lock (`modelsMu`) ensures that model fetching (`readModels`) executes safely across multiple concurrent callers [internal/plugins/ai/vendors.go:59-69](), [internal/plugins/ai/vendors_race_test.go:37-59]().

### Diagram: Concurrent Model Fetching Workflow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RequestModels["RequestModelsConcurrently"] --> FetchCall["FetchModelsFromVendors"]
    end

    subgraph "CodeEntitySpace"
        GetModelsMethod["GetModels"]
        ReadModelsFunc["readModels"]
        FetchVendorModelsFunc["fetchVendorModels"]
        MutexLock["modelsMu"]
        PluginBase["plugins.PluginBase"]

        GetModelsMethod -- "Locks" --> MutexLock
        GetModelsMethod -- "Invokes" --> ReadModelsFunc
        ReadModelsFunc -- "Spawns" --> FetchVendorModelsFunc
        FetchVendorModelsFunc -- "CallsListModels" --> AI_Vendor_Interface["ai.Vendor.ListModels"]
        AI_Vendor_Interface -- "Implements" --> PluginBase
    end

    RequestModels --> GetModelsMethod
```

**Diagram: Mapping Concurrent Model Requests to Code Entities**

Model fetching utilizes goroutines and channels (`resultsChan`) to query each vendor concurrently while respecting context cancellation [internal/plugins/ai/vendors.go:88-135]().

Sources: [internal/plugins/plugin.go:28-51](), [internal/plugins/plugin_test.go:11-27](), [internal/plugins/ai/vendors.go:59-135](), [internal/plugins/ai/vendors_race_test.go:37-59]()

---

## Child Pages Reference

For detailed documentation on specific provider groups and advanced capabilities, refer to the following child pages:

- **[Plugin Architecture and Vendor Interface](#4.1)** — Explain the `ai.Vendor` interface, `PluginBase`, `NewVendorPluginBase`, and how the plugin system enables multi-provider support.
- **[Vendor Configuration and Selection](#4.2)** — Document setup process, API key configuration, model selection, vendor prefix parsing, `PluginRegistry`, and the stale model cache for rate-limited providers.
- **[OpenAI and Compatible Providers](#4.3)** — Document OpenAI integration, the `openai_compatible` system supporting 150+ providers, static model lists, the Codex OAuth plugin with token persistence, DigitalOcean/Exolab, and GrokAI search grounding.
- **[Anthropic Integration](#4.4)** — Document Anthropic Claude integration, message normalization, role alternation, citation handling, beta headers, sampling parameter guards, OAuth, and the Claude Code CLI plugin.
- **[Gemini and Vertex AI Integration](#4.5)** — Document Google Gemini integration, Vertex AI multi-model support (Claude via Vertex), and TTS/voice capabilities.
- **[Azure, Ollama, Bedrock, and Other Providers](#4.6)** — Document AWS Bedrock (3-tier auth, Guardrails), Azure, Azure AI Gateway, Ollama, LMStudio, Perplexity, and Copilot integrations.
- **[Chat Processing and Message Flow](#4.7)** — Explain the `Chatter` component, `BuildSession`, message normalization, domain types (`ChatRequest`, `ChatOptions`, `StreamUpdate`), and the flow from input to AI response.
- **[Advanced Model Features](#4.8)** — Document streaming with `StreamUpdate`/`UsageMetadata`, thinking levels, web search, image generation, audio transcription, and TTS.

Sources: [internal/plugins/ai/vendors.go:23-44](), [internal/plugins/ai/vendors_test.go:13-34]()

---

# Page: Plugin Architecture and Vendor Interface

# Plugin Architecture and Vendor Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/plugins/ai/vendors.go](internal/plugins/ai/vendors.go)
- [internal/plugins/ai/vendors_race_test.go](internal/plugins/ai/vendors_race_test.go)
- [internal/plugins/ai/vendors_test.go](internal/plugins/ai/vendors_test.go)
- [internal/plugins/plugin.go](internal/plugins/plugin.go)
- [internal/plugins/plugin_test.go](internal/plugins/plugin_test.go)

</details>



## Purpose and Scope

This page documents Fabric's plugin architecture and the `ai.Vendor` interface, which abstracts and unifies multi-provider AI interactions across cloud and local backends. It details the foundational `plugins.Plugin` interface, the `plugins.PluginBase` struct, the `plugins.NewVendorPluginBase` factory pattern, configuration handling via `plugins.Setting`, interactive prompts via `plugins.SetupQuestion`, and multi-vendor lifecycle orchestration through `ai.VendorsManager`.

For related configuration and selection patterns, see Vendor Configuration and Selection (4.2). For specific implementations, see OpenAI and Compatible Providers (4.3), Anthropic Integration (4.4), Gemini and Vertex AI Integration (4.5), and Azure, Ollama, Bedrock, and Other Providers (4.6).

Sources: `[internal/plugins/plugin.go:15-51]`, `[internal/plugins/ai/vendors.go:16-29]`

---

## Core Plugin System

### Plugin Interface

Fabric establishes a unified lifecycle contract for all plugins via the `plugins.Plugin` interface. This interface dictates how plugins declare their identity, check their configuration state, initialize configuration values, execute interactive setups, and serialize their environment settings.

The interface requires the following methods:
- `GetName() string`: Returns the unique name of the plugin [internal/plugins/plugin.go:20]().
- `GetSetupDescription() string`: Returns a descriptive string for setup prompts [internal/plugins/plugin.go:21]().
- `IsConfigured() bool`: Validates whether all required settings are populated [internal/plugins/plugin.go:22]().
- `Configure() error`: Loads and validates settings from environment variables or configuration stores [internal/plugins/plugin.go:23]().
- `Setup() error`: Triggers the interactive setup flow [internal/plugins/plugin.go:24]().
- `SetupFillEnvFileContent(*bytes.Buffer)`: Appends active configuration values to an environment file buffer [internal/plugins/plugin.go:25]().

Sources: `[internal/plugins/plugin.go:19-26]()`

### PluginBase Structure

The `plugins.PluginBase` struct provides a standardized implementation backbone for plugins, encapsulating configuration settings and interactive questions.

| Field | Type | Purpose |
|-------|------|---------|
| `Name` | `string` | Identifier for the plugin (e.g., `"OpenAI"`, `"Anthropic"`) |
| `SetupDescription` | `string` | Optional detailed description rendered during setup |
| `EnvNamePrefix` | `string` | Automatically computed environment variable prefix (e.g., `"OPENAI_"`) |
| `ConfigureCustom` | `func() error` | Vendor-specific initialization or post-configuration hook |
| `Settings` | `Settings` | Collection of `*Setting` entities managing configuration variables |
| `SetupQuestions` | `SetupQuestions` | Collection of `*SetupQuestion` prompts for interactive configuration |

`PluginBase` implements core interface behaviors such as `GetName()` [internal/plugins/plugin.go:39-41](), `GetSetupDescription()` [internal/plugins/plugin.go:53-58](), and coordinates environment loading through `Configure()` [internal/plugins/plugin.go:106-115]().

Sources: `[internal/plugins/plugin.go:28-37]`, `[internal/plugins/plugin.go:39-41]`, `[internal/plugins/plugin.go:53-58]`, `[internal/plugins/plugin.go:106-115]()`

### NewVendorPluginBase Factory

AI vendor plugins utilize `plugins.NewVendorPluginBase` to instantiate a standardized `PluginBase` instance with an automatically computed environment variable prefix [internal/plugins/plugin.go:44-51]().

This factory function ensures that vendor names (such as `"LM Studio"`) are cleanly normalized into uppercase environment prefixes (such as `"LM_STUDIO_"`) and binds any custom validation or setup logic via the `configure` closure.

Sources: `[internal/plugins/plugin.go:44-51]`, `[internal/plugins/plugin_test.go:11-49]()`

---

## Settings and SetupQuestions

### Setting Structure

Each configuration parameter managed by a plugin is represented by a `plugins.Setting` struct [internal/plugins/plugin.go:153-159]().

Settings support validation via `IsValid()` [internal/plugins/plugin.go:181-187](), formatting to environment file contents via `FillEnvFileContent()` [internal/plugins/plugin.go:198-210](), and console printing via `Print()` [internal/plugins/plugin.go:189-196](). Boolean settings are parsed using `ParseBool()` [internal/plugins/plugin.go:217-225](). Sensitive settings (e.g., API keys) are masked in output via `DisplayValue()` [internal/plugins/plugin.go:174-179]() and identified by `isSensitiveName()` [internal/plugins/plugin.go:163-171]().

Sources: `[internal/plugins/plugin.go:153-225]`, `[internal/plugins/plugin_test.go:94-140]()`

### SetupQuestion Structure

Interactive setup prompts are managed via `plugins.SetupQuestion`, which embeds `*Setting` and pairs it with a localized prompt string [internal/plugins/plugin.go:227-230]().

Vendors configure questions using helper methods on `PluginBase`:
- `AddSetting(name, required)`: Registers a raw setting with the vendor's prefix [internal/plugins/plugin.go:60-65]().
- `AddSetupQuestion(name, required)`: Creates a standard input prompt [internal/plugins/plugin.go:67-69]().
- `AddSetupQuestionCustom(name, required, question)`: Creates a prompt with custom phrasing [internal/plugins/plugin.go:71-79]().
- `AddSetupQuestionBool(name, required)`: Creates a boolean confirmation prompt [internal/plugins/plugin.go:91-93]().
- `AddSetupQuestionWithEnvName(envVarName, required, question)`: Binds a question to an explicit environment variable name [internal/plugins/plugin.go:81-89]().

During setup execution (`Ask()`), users can provide new values, accept defaults, or type `reset` (`plugins.AnswerReset`) to clear existing parameters [internal/plugins/plugin.go:232-241]().

Sources: `[internal/plugins/plugin.go:60-104]`, `[internal/plugins/plugin.go:227-241]`, `[internal/plugins/plugin_test.go:142-239]()`

---

## AI Vendor Interface and VendorsManager

### Dual-Layer Abstraction Architecture

Fabric separates configuration lifecycle management from AI model execution through a two-tier interface structure:

1. **Configuration Layer (`plugins.Plugin`)**: Manages environment variables, validation, and interactive CLI setup sequences [internal/plugins/plugin.go:19-26]().
2. **Execution Layer (`ai.Vendor`)**: Extends `plugins.Plugin` to provide concrete AI capabilities such as model enumeration, streaming chat completions, and standard chat completions [internal/plugins/ai/vendors_test.go:18-34]().

### VendorsManager Concurrency and Coordination

The `ai.VendorsManager` struct coordinates registered vendors, manages case-insensitive vendor lookup via `FindByName` [internal/plugins/ai/vendors.go:84-86](), and aggregates model lists concurrently using Go routines and synchronization primitives [internal/plugins/ai/vendors.go:88-122](). Safe concurrent access to model catalogs is enforced using `sync.Mutex` [internal/plugins/ai/vendors.go:28](). The `AddVendors` method invalidates the cached model catalog to ensure fresh data [internal/plugins/ai/vendors.go:34-43]().

Sources: `[internal/plugins/plugin.go:19-26]`, `[internal/plugins/ai/vendors.go:23-86]`, `[internal/plugins/ai/vendors_test.go:18-34]`, `[internal/plugins/ai/vendors_test.go:38-56]()`

---

## Plugin Architecture Diagrams

### Code Entity Relationship Diagram

```mermaid
graph TD
    PluginInterface["plugins.Plugin"]
    PluginBase["plugins.PluginBase"]
    Setting["plugins.Setting"]
    SetupQuestion["plugins.SetupQuestion"]
    NewVendorPluginBase["plugins.NewVendorPluginBase()"]
    BuildEnvVariablePrefix["plugins.BuildEnvVariablePrefix()"]
    VendorsManager["ai.VendorsManager"]
    VendorInterface["ai.Vendor"]

    PluginInterface -->|"implements"| PluginBase
    PluginBase -->|"contains"| Setting
    PluginBase -->|"contains"| SetupQuestion
    NewVendorPluginBase -->|"returns"| PluginBase
    NewVendorPluginBase -->|"calls"| BuildEnvVariablePrefix
    VendorsManager -->|"manages"| VendorInterface
    VendorInterface -->|"extends"| PluginInterface
```
Sources: `[internal/plugins/plugin.go:19-51]`, `[internal/plugins/ai/vendors.go:23-29]`

### Natural Language Space to Code Entity Space: Chat Request Execution Flow

```mermaid
sequenceDiagram
    autonumber
    participant CLI as "CLICommand"
    participant Manager as "ai.VendorsManager"
    participant Chatter as "chat.Chatter"
    participant Vendor as "ai.Vendor"

    CLI->>Manager: "FindByName(vendorName)"
    Manager-->>CLI: "ai.Vendor implementation"
    CLI->>Chatter: "Send(ctx, request, options)"
    Chatter->>Vendor: "Send(ctx, messages, options)"
    Vendor-->>Chatter: "response string"
    Chatter-->>CLI: "response string"
```
Sources: `[internal/plugins/ai/vendors.go:84-86]`, `[internal/plugins/ai/vendors_test.go:18-34]`

### Natural Language Space to Code Entity Space: Model Discovery and Resolution Flow

```mermaid
sequenceDiagram
    autonumber
    participant User as "UserQuery"
    participant Manager as "ai.VendorsManager"
    participant Vendor as "ai.Vendor"

    User->>Manager: "GetModels()"
    Manager->>Manager: "readModels()"
    Manager->>Vendor: "ListModels(ctx)"
    Vendor-->>Manager: "[]string models"
    Manager-->>User: "VendorsModels grouped catalog"
```
Sources: `[internal/plugins/ai/vendors.go:59-69]`, `[internal/plugins/ai/vendors.go:124-135]`

---

## Plugin Lifecycle and Concurrency

### Construction and Configuration Flow

1. **Construction**: A concrete vendor package calls `plugins.NewVendorPluginBase(name, configureFunc)` to instantiate its base configuration skeleton [internal/plugins/plugin.go:44-51]().
2. **Configuration**: Invoking `Configure()` iterates over registered `Setting` entities, checking environment variables via `os.Getenv` and executing `ConfigureCustom()` if defined [internal/plugins/plugin.go:106-115]().
3. **Interactive Setup**: Invoking `Setup()` prompts the user interactively through `SetupQuestion.Ask()`, validates input, updates settings, and writes configuration states out to environment files via `SetupFillEnvFileContent()` [internal/plugins/plugin.go:117-127]().
4. **Concurrent Model Caching**: `ai.VendorsManager` employs thread-safe lazy loading of model catalogs across multiple callers using `modelsMu` and worker pools [internal/plugins/ai/vendors.go:59-69](), [internal/plugins/ai/vendors_race_test.go:37-59](). The model cache is invalidated when new vendors are added [internal/plugins/ai/vendors.go:42-43]().

Sources: `[internal/plugins/plugin.go:44-139]`, `[internal/plugins/ai/vendors.go:59-122]`, `[internal/plugins/ai/vendors_race_test.go:37-59]()`

---

## Summary

The plugin architecture provides:
1. **Interface Segregation**: Clear separation between plugin configuration lifecycle (`plugins.Plugin`) and AI execution (`ai.Vendor`).
2. **Standardized Factory Initialization**: Centralized prefix derivation and custom configuration binding via `plugins.NewVendorPluginBase`.
3. **Declarative Settings & Prompts**: Automated environment mapping and interactive validation through `plugins.Setting` and `plugins.SetupQuestion`.
4. **Unified Multi-Vendor Support**: Seamless integration for cloud providers and local inference endpoints under the `ai.Vendor` contract, managed concurrently via `ai.VendorsManager`.

Sources: `[internal/plugins/plugin.go:19-51]`, `[internal/plugins/ai/vendors.go:23-122]`

---

# Page: Vendor Configuration and Selection

# Vendor Configuration and Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Microsoft-365-Copilot-Setup.md](docs/Microsoft-365-Copilot-Setup.md)
- [internal/cli/listing.go](internal/cli/listing.go)
- [internal/cli/transcribe.go](internal/cli/transcribe.go)
- [internal/core/plugin_registry.go](internal/core/plugin_registry.go)
- [internal/core/vendor_configuration_warning_test.go](internal/core/vendor_configuration_warning_test.go)
- [internal/plugins/ai/models.go](internal/plugins/ai/models.go)
- [internal/plugins/ai/models_test.go](internal/plugins/ai/models_test.go)
- [internal/plugins/ai/openai/direct_models.go](internal/plugins/ai/openai/direct_models.go)
- [internal/plugins/ai/openai/models_cache.go](internal/plugins/ai/openai/models_cache.go)
- [internal/plugins/ai/openai/models_cache_test.go](internal/plugins/ai/openai/models_cache_test.go)
- [internal/plugins/ai/openai/openai_models_test.go](internal/plugins/ai/openai/openai_models_test.go)
- [internal/util/groups_items.go](internal/util/groups_items.go)

</details>



This page covers how AI vendor plugins are configured, how the system determines which vendors are active at runtime, and how Fabric selects a specific vendor and model for a given request. It details the setup process, the `.env` file storage mechanism via `core.PluginRegistry`, the runtime selection logic, vendor prefix parsing, and the stale model cache for rate-limited providers.

Sources: [internal/core/plugin_registry.go:1-190]()

---

## PluginRegistry and Dual-Manager Architecture

`core.PluginRegistry` maintains two distinct `ai.VendorsManager` instances in separate struct fields [internal/core/plugin_registry.go:147-150](). This dual-manager pattern enables clear separation of discovery from runtime execution.

| Field | Type | Purpose | Population Point |
|---|---|---|---|
| `VendorsAll` | `*ai.VendorsManager` | All registered vendors (configured + unconfigured) | `NewPluginRegistry()` [internal/core/plugin_registry.go:58]() |
| `VendorManager` | `*ai.VendorsManager` | Only configured vendors with valid credentials | `Configure()` [internal/core/plugin_registry.go:57]() |

Title: "PluginRegistry Initialization and Configuration Flow"
```mermaid
flowchart TD
    NPR["core.NewPluginRegistry"] --> CREATE_VENDORS["Create vendor instances"]
    CREATE_VENDORS --> ADD_ALL["ai.VendorsManager.AddVendors"]
    ADD_ALL --> CONFIGURE["core.PluginRegistry.Configure"]
    CONFIGURE --> LOOP["for vendor in VendorsAll.Vendors"]
    LOOP --> VENDOR_CONFIG["ai.Vendor.Configure"]
    VENDOR_CONFIG --> IS_CONFIGURED["ai.Vendor.IsConfigured"]
    IS_CONFIGURED -->|"true"| ADD_ACTIVE["ai.VendorsManager.AddVendors"]
    IS_CONFIGURED -->|"false"| SKIP["Skip vendor"]
    SKIP --> LOOP
    ADD_ACTIVE --> LOOP
```
Sources: [internal/core/plugin_registry.go:54-68](), [internal/core/plugin_registry.go:127-129](), [internal/core/plugin_registry.go:149-150]()

---

## Vendor Registration, Setup, and API Key Configuration

All vendor instances are created in `NewPluginRegistry` and added to `VendorsAll` [internal/core/plugin_registry.go:54-127]().

### Native Vendor Instantiation
Native (first-party) vendors are created by calling their respective `NewClient()` constructors and appended to a local `vendors` slice [internal/core/plugin_registry.go:78-116]().

```go
// Native/first-party vendors
vendors = append(vendors,
    openai.NewClient(),
    digitalocean.NewClient(),
    ollama.NewClient(),
    azure.NewClient(),
    azureaigateway.NewClient(),
    azure_entra.NewClient(),
    gemini.NewClient(),
    anthropic.NewClient(),
    vertexai.NewClient(),
    lmstudio.NewClient(),
    lmstudio.NewClientCompatible("llama.cpp", "http://localhost:8080/v1", nil),
    exolab.NewClient(),
    perplexity.NewClient(),
    codexClient,
    copilot.NewClient(),
    bedrock.NewClient(),
    claudecode.NewClient(),
)
```

Sources: [internal/core/plugin_registry.go:78-116]()

### OpenAI-Compatible Providers
Providers such as Groq, Mistral, DeepSeek, xAI, and Perplexity are added by iterating the `openai_compatible.ProviderMap` [internal/core/plugin_registry.go:118-121]().

```go
for providerName := range openai_compatible.ProviderMap {
    provider, _ := openai_compatible.GetProviderByName(providerName)
    vendors = append(vendors, openai_compatible.NewClient(provider))
}
```

After collection, vendors are sorted alphabetically (case-insensitive) using `sort.Slice` to ensure deterministic ordering [internal/core/plugin_registry.go:123-125](). The configuration subsystem also validates endpoint security, warning operators if insecure endpoints (e.g., HTTP over LAN without appropriate bypass flags) are configured while omitting sensitive keys from logs [internal/core/vendor_configuration_warning_test.go:14-63]().

Sources: [internal/core/plugin_registry.go:118-125](), [internal/core/vendor_configuration_warning_test.go:14-63]()

### Environment File Persistence
After setup, `PluginRegistry.SaveEnvFile()` writes all configured settings to the filesystem database environment file at `~/.config/fabric/.env` [internal/core/plugin_registry.go:164-185]().

Title: "SaveEnvFile Collection and Storage Flow"
```mermaid
flowchart TD
    SAVE["core.PluginRegistry.SaveEnvFile"] --> BUFFER["bytes.Buffer"]
    BUFFER --> DEFAULTS["tools.Defaults.Settings.FillEnvFileContent"]
    DEFAULTS --> PATTERNS["tools.PatternsLoader.SetupFillEnvFileContent"]
    PATTERNS --> STRATEGIES["strategy.StrategiesManager.SetupFillEnvFileContent"]
    STRATEGIES --> LOOP["for vendor in VendorManager.Vendors"]
    LOOP --> VENDOR_FILL["ai.Vendor.SetupFillEnvFileContent"]
    VENDOR_FILL --> LOOP
    LOOP --> WRITE["fsdb.Db.SaveEnv"]
    WRITE --> FILE["EnvFileStore"]
```
Sources: [internal/core/plugin_registry.go:164-185]()

---

## Model Selection, Vendor Prefix Parsing, and Listing

### Vendor/Model Prefix Parsing
Fabric supports an explicit `vendor/model` syntax in the `--model` flag. This allows users to disambiguate models that exist on multiple providers (e.g., `ollama/llama3` vs `groq/llama3`). The `core.PluginRegistry` handles model prefix parsing and spelling verification via underlying helper utilities.

The `ai.VendorsModels.FindModelNameCaseInsensitive` method [internal/plugins/ai/models.go:38-47]() is used to find the canonical model name from available models, matching case-insensitively. This ensures that user input like "GPT-4O" correctly maps to "gpt-4o" for API calls.

Title: "Model Resolution and Prefix Parsing Code Entity Flow"
```mermaid
flowchart TD
    CLI_INPUT["cli.Flags.Model"] --> PARSE_PREFIX["core.PluginRegistry (Parse vendor/model)"]
    PARSE_PREFIX --> GET_MODELS["ai.VendorsManager.GetModels"]
    GET_MODELS --> FILTER_VENDOR["ai.VendorsModels.FilterByVendor"]
    FILTER_VENDOR --> FIND_NAME["ai.VendorsModels.FindModelNameCaseInsensitive"]
    FIND_NAME --> CANONICAL_MODEL["Canonical Model Name"]
```
Sources: [internal/core/plugin_registry.go:54-131](), [internal/plugins/ai/models.go:23-47](), [internal/cli/listing.go:62-78]()

### Listing Vendors and Models
Fabric provides CLI commands to inspect available vendors and their respective models.
- **List Vendors:** The `--listvendors` flag calls `PluginRegistry.ListVendors()`, which iterates `VendorsAll.Vendors` and prints every registered vendor name [internal/core/plugin_registry.go:133-142](). This is handled by `cli.handleListingCommands` [internal/cli/listing.go:95-98]().
- **List Models:** The `--listmodels` flag queries models from `VendorManager` using model resolution helpers. The `cli.handleListingCommands` function retrieves models via `registry.VendorManager.GetModels()` [internal/cli/listing.go:63-65](). If a `--vendor` flag is also provided, the models are filtered using `VendorsModels.FilterByVendor()` [internal/cli/listing.go:68-69](). The models are then printed using `VendorsModels.PrintWithVendor()` [internal/cli/listing.go:74-75](), which highlights the default vendor and model.

Sources: [internal/core/plugin_registry.go:133-142](), [internal/cli/listing.go:62-78](), [internal/plugins/ai/models.go:23-32](), [internal/plugins/ai/models.go:49-84]()

---

## Stale Model Cache for Rate-Limited Providers

To handle rate-limited providers (such as GitHub Models), Fabric implements a robust model discovery cache in the `openai` plugin package [internal/plugins/ai/openai/models_cache.go:1-89]().

### Cache Implementation Details
- **TTL:** 24 hours (`modelsCacheTTL`) [internal/plugins/ai/openai/models_cache.go:16]().
- **Location:** `~/.config/fabric/cache/models/` [internal/plugins/ai/openai/models_cache.go:21-27]().
- **Keying:** Cache files are named using a sanitized provider name and a SHA256 hash of the full request URL [internal/plugins/ai/openai/models_cache.go:39-44]().
- **Stale Fallback:** If a network request fails (e.g., HTTP 429 Too Many Requests or network errors), the system falls back to the stale cache even if the TTL has expired [internal/plugins/ai/openai/models_cache.go:68-88](), [internal/plugins/ai/openai/direct_models.go:67-82](). This behavior is tested in `TestFetchModelsDirectly_429ServesStaleCache` [internal/plugins/ai/openai/models_cache_test.go:103-118]().
- **Error Handling:** When a rate limit (HTTP 429) occurs without a cache, a concise error message is returned, avoiding the raw HTML body of the rate limit response [internal/plugins/ai/openai/direct_models.go:90-97](). This is verified in `TestFetchModelsDirectly_429NoCacheCleanError` [internal/plugins/ai/openai/models_cache_test.go:120-136]().

Title: "Model Discovery and Cache Flow"
```mermaid
flowchart TD
    FM["openai.FetchModelsDirectly"] --> READ_CACHE["openai.readModelsCache"]
    READ_CACHE -->|"Hit (fresh)"| CACHE_HIT["Return Cached Models"]
    READ_CACHE -->|"Miss (stale or no cache)"| CACHE_MISS["Perform Network Request"]
    CACHE_MISS --> REQ_SUCCESS["HTTP 200 OK"]
    REQ_SUCCESS --> WRITE_CACHE["openai.writeModelsCache"]
    WRITE_CACHE --> RETURN_MODELS["Return Models"]
    CACHE_MISS --> REQ_FAIL["HTTP 429 / Network Error"]
    REQ_FAIL --> READ_STALE["openai.readModelsCache (maxAge=0)"]
    READ_STALE -->|"Hit (stale)"| STALE_HIT["Return Stale Models"]
    READ_STALE -->|"Miss (no cache)"| STALE_FAIL["Return Error"]
```
Sources: [internal/plugins/ai/openai/models_cache.go:1-89](), [internal/plugins/ai/openai/direct_models.go:33-102](), [internal/plugins/ai/openai/models_cache_test.go:103-118](), [internal/plugins/ai/openai/models_cache_test.go:120-136]()

---

# Page: OpenAI and Compatible Providers

# OpenAI and Compatible Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ar.md](README.ar.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [internal/plugins/ai/codex/auth_transport.go](internal/plugins/ai/codex/auth_transport.go)
- [internal/plugins/ai/codex/codex.go](internal/plugins/ai/codex/codex.go)
- [internal/plugins/ai/codex/codex_test.go](internal/plugins/ai/codex/codex_test.go)
- [internal/plugins/ai/codex/errors.go](internal/plugins/ai/codex/errors.go)
- [internal/plugins/ai/codex/oauth.go](internal/plugins/ai/codex/oauth.go)
- [internal/plugins/ai/codex/token.go](internal/plugins/ai/codex/token.go)
- [internal/plugins/ai/exolab/exolab.go](internal/plugins/ai/exolab/exolab.go)
- [internal/plugins/ai/openai/openai.go](internal/plugins/ai/openai/openai.go)
- [internal/plugins/ai/openai/openai_test.go](internal/plugins/ai/openai/openai_test.go)
- [internal/plugins/ai/openai/responses_stream_test.go](internal/plugins/ai/openai/responses_stream_test.go)
- [internal/plugins/ai/openai_compatible/direct_models_call.go](internal/plugins/ai/openai_compatible/direct_models_call.go)
- [internal/plugins/ai/openai_compatible/providers_config.go](internal/plugins/ai/openai_compatible/providers_config.go)
- [internal/plugins/ai/openai_compatible/providers_config_test.go](internal/plugins/ai/openai_compatible/providers_config_test.go)
- [internal/plugins/endpoint.go](internal/plugins/endpoint.go)
- [internal/plugins/endpoint_test.go](internal/plugins/endpoint_test.go)
- [internal/util/httpclient.go](internal/util/httpclient.go)

</details>



This document details Fabric's multi-provider AI architecture centered around OpenAI, the `openai_compatible` system supporting over 150 third-party providers (such as Groq, DeepSeek, xAI, Perplexity, OpenCode, and MiniMax), static model lists, the subscription-backed Codex OAuth plugin, and specialized integrations like DigitalOcean, Exolab, and GrokAI search grounding.

Sources: [internal/plugins/ai/openai/openai.go:1-28](), [internal/plugins/ai/openai_compatible/providers_config.go:1-14](), [internal/plugins/ai/codex/codex.go:1-50]()

---

## 1. OpenAI Plugin Implementation

The native OpenAI plugin serves as the foundational client for LLM interactions in Fabric. It leverages the official `openai-go` SDK while providing fallback mechanisms for non-standard endpoints and supporting OpenAI's modern Responses API.

### Constructor and Client Structure

The plugin defines multiple constructor functions in `internal/plugins/ai/openai/openai.go` to handle varying initialization parameters:

| Constructor Function | Description | Sources |
|---|---|---|
| `NewClient()` | Initializes standard OpenAI with base URL `https://api.openai.com/v1` and the Responses API enabled. | [internal/plugins/ai/openai/openai.go:28-30]() |
| `NewClientCompatible(...)` | Configures third-party endpoints requiring setup questions without forcing the Responses API. | [internal/plugins/ai/openai/openai.go:32-40]() |
| `NewClientCompatibleWithResponses(...)` | Parameterized variant accepting an `implementsResponses` boolean flag. | [internal/plugins/ai/openai/openai.go:42-51]() |
| `NewClientCompatibleNoSetupQuestions(...)` | Programmatic initialization bypassing setup prompts (used by Codex). | [internal/plugins/ai/openai/openai.go:53-63]() |

The core `Client` struct integrates the official SDK handle with plugin configuration, session headers, and search overrides:

```go
type Client struct {
	*plugins.PluginBase
	ApiKey              *plugins.SetupQuestion
	ApiBaseURL          *plugins.SetupQuestion
	ApiClient           *openai.Client
	ImplementsResponses bool // Whether this provider supports the Responses API
	httpClient          *http.Client
	webSearchToolName   string
	enableXSearch       bool
	sessionHeaderName   string
	userAgent           string
}
```

Sources: [internal/plugins/ai/openai/openai.go:28-83]()

### API Dispatch: Responses vs Chat Completions

The `Client` evaluates `supportsResponsesAPI()` during `Send()` and `SendStream()` execution to dispatch requests to either the modern `Responses` API or the legacy `Chat Completions` API.

Title: OpenAI API Dispatch and Execution Flow

```mermaid
---
title: "OpenAI API Dispatch and Execution Flow"
---
flowchart TD
    subgraph NaturalLanguageSpace
        UserChatRequest["User Chat Request"] --> ClientSendStream["openai.Client.SendStream()"]
        UserChatRequest --> ClientSend["openai.Client.Send()"]
    end

    subgraph CodeEntitySpace
        ClientSendStream --> CheckStream["supportsResponsesAPI()"]
        CheckStream -->|"true"| StreamResponses["sendStreamResponses()"]
        CheckStream -->|"false"| StreamChat["sendStreamChatCompletions()"]

        ClientSend --> CheckSend["supportsResponsesAPI()"]
        CheckSend -->|"true"| ExecResponses["sendResponses()"]
        CheckSend -->|"false"| ExecChat["sendChatCompletions()"]

        StreamResponses --> SDKStream["openai.Client.Responses.NewStreaming()"]
        ExecResponses --> SDKExec["openai.Client.Responses.New()"]
        StreamChat --> SDKChatStream["openai.Client.Chat.Completions.NewStreaming()"]
        ExecChat --> SDKChatExec["openai.Client.Chat.Completions.New()"]
    end
```

Sources: [internal/plugins/ai/openai/openai.go:163-186]()

### Model Discovery and Fallback

`ListModels()` attempts model enumeration using the official SDK (`o.ApiClient.Models.List`). If the SDK fails due to non-standard JSON response shapes (common among third-party gateways), it falls back to `FetchModelsDirectly`.

Sources: [internal/plugins/ai/openai/openai.go:163-175](), [internal/plugins/ai/openai_compatible/direct_models_call.go:9-13]()

Sources: [internal/plugins/ai/openai/openai.go:28-188]()

---

## 2. OpenAI-Compatible Layer & 150+ Providers

The `openai_compatible` package wraps the OpenAI client structure to support over 150 third-party providers via a unified configuration abstraction.

### Provider Configuration

Each provider is instantiated using `ProviderConfig`, which specifies endpoints, session headers, user agent overrides, and capability flags:

```go
type ProviderConfig struct {
	Name                string
	BaseURL             string
	ModelsURL           string // Optional: Custom endpoint for listing models
	ImplementsResponses bool   // Whether the provider supports OpenAI's new Responses API
	WebSearchToolName   string
	EnableXSearch       bool
	SessionHeader       string
	UserAgent           string
	ApiKeyOptional      bool
}
```

Specialized providers like OpenCode Zen and OpenCode Go utilize `SessionHeader` set to `"x-opencode-session"` alongside custom user agents to optimize request routing and prompt caching. Local providers such as Apple Foundation Models set `ApiKeyOptional` to true, requiring only base URL validation enforced by `plugins.RequireSecureBaseURL`.

Sources: [internal/plugins/ai/openai_compatible/providers_config.go:22-47](), [internal/plugins/ai/openai_compatible/providers_config_test.go:183-210](), [internal/plugins/endpoint.go:18-41]()

### Static Model Lists and Dynamic Resolution

For providers lacking standard model discovery endpoints, `Client.ListModels()` delegates to `getStaticModels()` or dynamic endpoint callers like `fetchAbacusModels()`. Context cancellation is fully respected during model fetching operations.

Title: Compatible Provider Model Resolution Architecture

```mermaid
---
title: "Compatible Provider Model Resolution Architecture"
---
flowchart TD
    subgraph NaturalLanguageSpace
        ListModelsRequest["List Models Request"] --> CompatibleClientList["openai_compatible.Client.ListModels()"]
    end

    subgraph CodeEntitySpace
        CompatibleClientList --> CheckURL["c.modelsURL != ''"]
        CheckURL -->|"true"| CheckAbacus["c.modelsURL == 'static:abacus'"]
        CheckAbacus -->|"true"| AbacusFetch["fetchAbacusModels()"]
        CheckAbacus -->|"false"| CheckStatic["strings.HasPrefix(c.modelsURL, 'static:')"]
        CheckStatic -->|"true"| StaticModels["getStaticModels()"]
        StaticModels --> StaticModelList["List Models Array"]
        CheckStatic -->|"false"| DirectFetchURL["openai.FetchModelsDirectly()"]

        CheckURL -->|"false"| SDKList["openai.Client.ListModels()"]
        SDKList --> Fallback["SDK ListModels Error?"]
        Fallback -->|"yes"| DirectlyGetModels["DirectlyGetModels()"]
    end
```

Sources: [internal/plugins/ai/openai_compatible/providers_config.go:86-108](), [internal/plugins/ai/openai_compatible/providers_config_test.go:225-254]()

Sources: [internal/plugins/ai/openai_compatible/providers_config.go:1-208](), [internal/plugins/ai/openai_compatible/providers_config_test.go:1-258]()

---

## 3. GrokAI Search Grounding

Fabric supports search grounding for xAI and Grok models through the Responses API. By setting `WebSearchToolName` to `"web_search"` and enabling `EnableXSearch` in `ProviderConfig`, the parameter builder emits both search primitives:

1. A web search tool utilizing the provider-specific string.
2. An additional `"x_search"` tool entry for xAI live data grounding.

Sources: [internal/plugins/ai/openai/openai.go:70-103](), [internal/plugins/ai/openai_compatible/providers_config.go:28-35](), [internal/plugins/ai/openai/openai_test.go:157-183]()

---

## 4. Codex OAuth Plugin and Token Persistence

The `codex` package provides access to subscription-backed OpenAI models via an authenticated OAuth2 flow with PKCE.

### Token Lifecycle and Concurrency Safety

The `codex.Client` manages token persistence and thread safety through several mechanisms:
*   **Atomic In-Memory Fast Path**: `ensureAccessToken` checks tokens without acquiring disk locks if the token remains unexpired.
*   **Store Locking**: `WithStoreLock` serializes concurrent refresh and persistence actions across threads.
*   **Automatic Retry on Unauthorized**: `authTransport` intercepts `401 Unauthorized` responses, triggers token refreshment, and replays the HTTP request.
*   **Robust Error Mapping**: `mapRequestError` formats API failures and usage limits into user-friendly localized messages.

Sources: [internal/plugins/ai/codex/codex.go:48-65](), [internal/plugins/ai/codex/codex.go:144-178](), [internal/plugins/ai/codex/errors.go:60-93](), [internal/plugins/ai/codex/auth_transport.go:1-112]()

Sources: [internal/plugins/ai/codex/codex.go:1-211]()

---

## 5. DigitalOcean and Exolab Integration

Fabric includes purpose-built integrations for specialized cloud and enterprise platforms:
*   **DigitalOcean**: Integrates with DigitalOcean GenAI control planes via dedicated tokens and endpoint discovery. The `ListModels` method fetches models from the DigitalOcean control plane if a control token is provided; otherwise, it falls back to the base OpenAI client's model listing.
*   **Exolab**: Allows manual configuration of custom enterprise endpoints and static model assignments via setup questions.

Sources: [README.md:91](), [internal/plugins/ai/exolab/exolab.go:1-40]()

---

# Page: Anthropic Integration

# Anthropic Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/plugins/ai/anthropic/anthropic.go](internal/plugins/ai/anthropic/anthropic.go)
- [internal/plugins/ai/anthropic/anthropic_sampling_test.go](internal/plugins/ai/anthropic/anthropic_sampling_test.go)
- [internal/plugins/ai/anthropic/anthropic_stream_test.go](internal/plugins/ai/anthropic/anthropic_stream_test.go)
- [internal/plugins/ai/anthropic/anthropic_test.go](internal/plugins/ai/anthropic/anthropic_test.go)
- [internal/plugins/ai/claudecode/claudecode.go](internal/plugins/ai/claudecode/claudecode.go)
- [internal/plugins/ai/claudecode/claudecode_test.go](internal/plugins/ai/claudecode/claudecode_test.go)

</details>



## Purpose and Scope

This document details Fabric's integration with Anthropic's Claude models via the `internal/plugins/ai/anthropic` package, as well as the companion Claude Code CLI plugin (`internal/plugins/ai/claudecode`). The implementation utilizes the official Anthropic Go SDK (`github.com/anthropics/anthropic-sdk-go`) and handles message normalization, role alternation, citation handling, extended context beta headers, sampling parameter guards, reasoning/thinking budgets, and local subscription-based OAuth execution.

For general architecture concepts, see [Plugin Architecture and Vendor Interface](4.1). For configuration workflows, see [Vendor Configuration and Selection](4.2).

Sources: [go.mod:7](), [internal/plugins/ai/anthropic/anthropic.go:13-20](), [internal/plugins/ai/claudecode/claudecode.go:1-24]()

---

## Plugin Structure and Initialization

The Anthropic plugin implements Fabric's vendor abstraction through the `ai.Vendor` interface. The `Client` struct [internal/plugins/ai/anthropic/anthropic.go:118]() embeds `plugins.PluginBase` to manage configuration state and common question flows.

### Diagram: Natural Language to Code Entity Mapping: Anthropic Plugin Architecture

```mermaid
flowchart TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        PluginConcept["Anthropic AI Vendor Plugin"]
        BasePluginConcept["Shared Vendor Plugin Base"]
        InterfaceConcept["AI Vendor Interface"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        ClientStruct["anthropic.Client\n(internal/plugins/ai/anthropic/anthropic.go:118)"]
        PluginBaseStruct["plugins.PluginBase\n(internal/plugins/plugins.go)"]
        VendorInterface["ai.Vendor\n(internal/plugins/ai/vendor.go)"]
        NewClientFunc["anthropic.NewClient()\n(internal/plugins/ai/anthropic/anthropic.go:118-182)"]
    end

    PluginConcept --> ClientStruct
    BasePluginConcept --> PluginBaseStruct
    InterfaceConcept --> VendorInterface

    NewClientFunc -->|"Instantiates"| ClientStruct
    PluginBaseStruct -->|"Embedded in"| ClientStruct
    VendorInterface -->|"Implemented by"| ClientStruct
```

Sources: [internal/plugins/ai/anthropic/anthropic.go:118-182]()

### Initialization Defaults

The `NewClient()` function [internal/plugins/ai/anthropic/anthropic.go:118-182]() establishes default operational parameters:

| Configuration Item | Default Value | Purpose |
|-------------------|---------------|---------|
| `ApiBaseURL` | `https://api.anthropic.com/` | Base URL for Anthropic API requests [internal/plugins/ai/anthropic/anthropic.go:21]() |
| `ApiKey` | (user-provided) | Authentication secret key [internal/plugins/ai/anthropic/anthropic.go:127]() |
| `maxTokens` | 4096 | Default maximum output tokens per response [internal/plugins/ai/anthropic/anthropic.go:128]() |
| `defaultRequiredUserMessage` | "Hi" | Fallback prompt for role alternation constraints [internal/plugins/ai/anthropic/anthropic.go:129]() |
| `models` | Claude Model Array | Supported model IDs including Opus 5.5, Sonnet 5.5, and variants [internal/plugins/ai/anthropic/anthropic.go:130-150]() |
| `modelBetas` | Header Map | Extended context window support headers [internal/plugins/ai/anthropic/anthropic.go:163-179]() |

Sources: [internal/plugins/ai/anthropic/anthropic.go:21](), [internal/plugins/ai/anthropic/anthropic.go:127-179]()

---

## Configuration Workflow

The setup workflow relies on `PluginBase` interaction methods.

### Diagram: Configuration Execution Flow

```mermaid
flowchart TD
    NewClient["anthropic.NewClient()\n(internal/plugins/ai/anthropic/anthropic.go:118-182)"]
    Setup["anthropic.Client.Setup()\n(internal/plugins/ai/anthropic/anthropic.go:191-198)"]
    Ask["plugins.PluginBase.Ask()\n(internal/plugins/plugins.go)"]
    Configure["anthropic.Client.configure()\n(internal/plugins/ai/anthropic/anthropic.go:200-211)"]
    CreateClient["anthropic.NewClient() - SDK\n(github.com/anthropics/anthropic-sdk-go)"]
    IsConfigured["anthropic.Client.IsConfigured()\n(internal/plugins/ai/anthropic/anthropic.go:185-189)"]
    
    NewClient --> Setup
    Setup --> Ask
    Ask --> Configure
    Configure --> CreateClient
    CreateClient --> IsConfigured
    
    IsConfigured -->|"ApiKey.Value != ''"| Ready["Ready for use"]
    IsConfigured -->|"ApiKey.Value == ''"| NotReady["Not configured"]
```

Sources: [internal/plugins/ai/anthropic/anthropic.go:118-182](), [internal/plugins/ai/anthropic/anthropic.go:185-189](), [internal/plugins/ai/anthropic/anthropic.go:191-198](), [internal/plugins/ai/anthropic/anthropic.go:200-211]()

---

## Model Support, Beta Headers, and Parameter Guards

### Model Support and 1M-Token Context Beta Headers
Claude 5 and compatible 4.x models support extended 1-million-token context windows via the `context-1m-2025-08-07` beta header mapped in `modelBetas` [internal/plugins/ai/anthropic/anthropic.go:163-179](). If requests utilizing this header return errors, fallback routines retry without the header.

Sources: [internal/plugins/ai/anthropic/anthropic.go:130-179]()

### Sampling Parameter Guards
Certain models (`claude-opus-4-7`, `claude-opus-4-8`, `claude-opus-5`, `claude-sonnet-5`, `claude-haiku-5`, `claude-fable-5`, `claude-mythos`) reject non-default sampling parameters. The `ModelDisallowsSamplingParams` function [internal/plugins/ai/anthropic/anthropic.go:43-47]() checks these identifiers, and `SetSamplingParams` [internal/plugins/ai/anthropic/anthropic.go:51-62]() selectively omits `temperature` and `top_p`.

Sources: [internal/plugins/ai/anthropic/anthropic.go:27-62](), [internal/plugins/ai/anthropic/anthropic_sampling_test.go:11-36]()

### Adaptive Thinking and Reasoning Budgets
Newer models reject legacy budget-token structures in favor of `thinking.type=adaptive` with `output_config.effort`. The `effortForBudget` helper [internal/plugins/ai/anthropic/anthropic.go:107-116]() maps numeric budgets to `anthropic.OutputConfigEffort` levels.

Sources: [internal/plugins/ai/anthropic/anthropic.go:71-116]()

---

## Message Normalization and Parameter Construction

Anthropic APIs enforce strict message constraints: alternation between user and assistant roles, system prompts passed via top-level parameters, and non-empty content requirements.

### Diagram: Natural Language to Code Entity Mapping: Message Processing Flow

```mermaid
flowchart TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        RoleAlternation["Role Alternation Enforcement"]
        SamplingGuard["Sampling Parameter Guard"]
        ToolConfig["Web Search & Tool Configuration"]
        ThinkingConfig["Reasoning & Thinking Budget"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        ToMessagesFunc["anthropic.Client.toMessages()\n(internal/plugins/ai/anthropic/anthropic.go:469-555)"]
        DisallowFunc["anthropic.ModelDisallowsSamplingParams()\n(internal/plugins/ai/anthropic/anthropic.go:39-47)"]
        BuildParamsFunc["anthropic.Client.buildMessageParams()\n(internal/plugins/ai/anthropic/anthropic.go:262-316)"]
        ParseThinkingFunc["anthropic.Client.parseThinking()\n(internal/plugins/ai/anthropic/anthropic.go:231-246)"]
    end

    RoleAlternation --> ToMessagesFunc
    SamplingGuard --> DisallowFunc
    ToolConfig --> BuildParamsFunc
    ThinkingConfig --> ParseThinkingFunc
    DisallowFunc --> BuildParamsFunc
    ParseThinkingFunc --> BuildParamsFunc
```

Sources: [internal/plugins/ai/anthropic/anthropic.go:39-47](), [internal/plugins/ai/anthropic/anthropic.go:231-246](), [internal/plugins/ai/anthropic/anthropic.go:262-316](), [internal/plugins/ai/anthropic/anthropic.go:469-555]()

---

## Web Search and Citations

The plugin enables `web_search_20250305` capability [internal/plugins/ai/anthropic/anthropic.go:24-25]() for real-time retrieval. Retrieved citation sources are processed and formatted under a `## Sources` block [internal/plugins/ai/anthropic/anthropic.go:25-26]().

Sources: [internal/plugins/ai/anthropic/anthropic.go:23-26]()

---

## Claude Code CLI Plugin Integration (OAuth & Subscriptions)

The companion `claudecode` plugin (`internal/plugins/ai/claudecode`) runs requests through the local `claude` executable [internal/plugins/ai/claudecode/claudecode.go:26](). This routes requests through the user's local OAuth session without requiring an API key in configuration.

### Key Capabilities:
1. **Binary Discovery**: Verifies availability via `IsConfigured()` [internal/plugins/ai/claudecode/claudecode.go:36-40]().
2. **Model Sync**: Shares model schemas with the standard Anthropic plugin [internal/plugins/ai/claudecode/claudecode.go:43-45]().
3. **Environment Sanitization**: Strips `ANTHROPIC_` variables so child processes bill against the local subscription [internal/plugins/ai/claudecode/claudecode.go:183-185]().
4. **Directory Mounting**: Mounts temporary working and attachment paths via `--add-dir` parameters [internal/plugins/ai/claudecode/claudecode.go:145-179]().

Sources: [internal/plugins/ai/claudecode/claudecode.go:26](), [internal/plugins/ai/claudecode/claudecode.go:36-45](), [internal/plugins/ai/claudecode/claudecode.go:145-185]()

---

## Key Code Entities Reference

| Entity | Type | Purpose |
|--------|------|---------|
| `anthropic.Client` | struct | Core Anthropic vendor plugin implementation [internal/plugins/ai/anthropic/anthropic.go:118]() |
| `claudecode.Client` | struct | Claude Code CLI companion integration plugin [internal/plugins/ai/claudecode/claudecode.go:28]() |
| `NewClient()` | function | Factory initializing Anthropic defaults and questions [internal/plugins/ai/anthropic/anthropic.go:118]() |
| `ModelDisallowsSamplingParams()` | function | Guard checking if a model rejects temperature/top_p [internal/plugins/ai/anthropic/anthropic.go:43]() |
| `SetSamplingParams()` | function | Applies sampling parameters conditionally [internal/plugins/ai/anthropic/anthropic.go:51]() |
| `effortForBudget()` | function | Translates token counts to adaptive effort levels [internal/plugins/ai/anthropic/anthropic.go:107]() |
| `claudecode.command()` | function | Constructs CLI command and sanitizes environment [internal/plugins/ai/claudecode/claudecode.go:108]() |

Sources: [internal/plugins/ai/anthropic/anthropic.go:43](), [internal/plugins/ai/anthropic/anthropic.go:51](), [internal/plugins/ai/anthropic/anthropic.go:107](), [internal/plugins/ai/anthropic/anthropic.go:118](), [internal/plugins/ai/claudecode/claudecode.go:28](), [internal/plugins/ai/claudecode/claudecode.go:108]()

---

# Page: Gemini and Vertex AI Integration

# Gemini and Vertex AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Gemini-TTS.md](docs/Gemini-TTS.md)
- [docs/voices/README.md](docs/voices/README.md)
- [internal/plugins/ai/bedrock/bedrock.go](internal/plugins/ai/bedrock/bedrock.go)
- [internal/plugins/ai/bedrock/bedrock_test.go](internal/plugins/ai/bedrock/bedrock_test.go)
- [internal/plugins/ai/gemini/gemini.go](internal/plugins/ai/gemini/gemini.go)
- [internal/plugins/ai/gemini/gemini_stream_test.go](internal/plugins/ai/gemini/gemini_stream_test.go)
- [internal/plugins/ai/gemini/gemini_test.go](internal/plugins/ai/gemini/gemini_test.go)
- [internal/plugins/ai/gemini/voices.go](internal/plugins/ai/gemini/voices.go)
- [internal/plugins/ai/geminicommon/geminicommon.go](internal/plugins/ai/geminicommon/geminicommon.go)
- [internal/plugins/ai/geminicommon/geminicommon_test.go](internal/plugins/ai/geminicommon/geminicommon_test.go)
- [internal/plugins/ai/vertexai/models.go](internal/plugins/ai/vertexai/models.go)
- [internal/plugins/ai/vertexai/vertexai.go](internal/plugins/ai/vertexai/vertexai.go)
- [internal/plugins/ai/vertexai/vertexai_test.go](internal/plugins/ai/vertexai/vertexai_test.go)

</details>



## Purpose and Scope

This page documents Fabric's integration with Google's Gemini AI models and multi-model support via Vertex AI through two distinct plugins: the standalone **Gemini plugin** utilizing API key authentication `[internal/plugins/ai/gemini/gemini.go:48-57]()` and the **Vertex AI plugin** utilizing Google Cloud Application Default Credentials (ADC) `[internal/plugins/ai/vertexai/vertexai.go:29-41]()`. Both plugins provide native support for Gemini models alongside advanced features including web search grounding, thinking/reasoning budget configurations, text-to-speech (TTS) voice synthesis, and citation extraction.

For information regarding other AI provider implementations, consult [Anthropic Integration](4.4)() and [OpenAI and Compatible Providers](4.3)(). For architectural fundamentals, see [Plugin Architecture and Vendor Interface](4.1)().

Sources: `[internal/plugins/ai/gemini/gemini.go:48-57]`, `[internal/plugins/ai/vertexai/vertexai.go:29-41]`

---

## Architecture Overview

Fabric exposes two distinct execution pathways to interact with Google's AI ecosystem, satisfying different deployment constraints and authentication requirements:

| Plugin Package | Authentication Mechanism | Underlying Backend API | Primary Operational Scope |
|----------------|--------------------------|------------------------|---------------------------|
| `internal/plugins/ai/gemini` | API Key (`ApiKey`) | Gemini API (`genai.BackendGeminiAPI`) `[internal/plugins/ai/gemini/gemini.go:68]` | Direct developer access, single-vendor API key setup |
| `internal/plugins/ai/vertexai` | Google ADC / IAM | Vertex AI / Model Garden API `[internal/plugins/ai/vertexai/models.go:78-85]` | Enterprise deployments, cross-publisher multi-model routing (Gemini + Claude) |

Both implementations conform to the `ai.Vendor` contract and share normalization and extraction utilities provided by the `geminicommon` package `[internal/plugins/ai/geminicommon/geminicommon.go:1-10]`.

Title: "Natural Language to Code Entity Space: Provider Plugins"
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space: User Requests and Routing"]
        UserIntent["User AI Prompt Execution"]
        ChatterOrchestrator["Chatter Engine (internal/chat/chatter.go)"]
        Registry["Plugin Registry"]
    end

    subgraph CodeEntitySpace["Code Entity Space: Vendor Implementations"]
        GeminiClient["*gemini.Client (internal/plugins/ai/gemini/gemini.go)"]
        VertexClient["*vertexai.Client (internal/plugins/ai/vertexai/vertexai.go)"]
        CommonConv["geminicommon.ConvertMessages"]
        CommonExtract["geminicommon.ExtractTextWithCitations"]
        GenaiSDK["google.golang.org/genai.Client"]
        AnthropicSDK["github.com/anthropics/anthropic-sdk-go"]
    end

    UserIntent --> ChatterOrchestrator
    ChatterOrchestrator --> Registry
    Registry -->|Gemini Model| GeminiClient
    Registry -->|Vertex/Claude Model| VertexClient

    GeminiClient --> CommonConv
    GeminiClient --> GenaiSDK
    GeminiClient --> CommonExtract

    VertexClient --> CommonConv
    VertexClient --> AnthropicSDK
    VertexClient --> GenaiSDK
```

Sources: `[internal/plugins/ai/gemini/gemini.go:48-57]`, `[internal/plugins/ai/vertexai/vertexai.go:29-41]`, `[internal/plugins/ai/geminicommon/geminicommon.go:1-55]`

---

## Gemini Plugin (API Key Authentication)

The Gemini plugin defined at `[internal/plugins/ai/gemini/gemini.go:48-57]` communicates directly with the Google Gemini API using an explicit API key.

### Client Structure

```go
type Client struct {
	*plugins.PluginBase
	ApiKey *plugins.SetupQuestion
}
```

The `Client` struct embeds `plugins.PluginBase` and exposes a single interactive setup requirement via `ApiKey` `[internal/plugins/ai/gemini/gemini.go:59-62]`.

Sources: `[internal/plugins/ai/gemini/gemini.go:48-62]`

### Request Execution Flow and Code Mapping

Title: "Natural Language to Code Entity Space: Gemini Execution Flow"
```mermaid
sequenceDiagram
    participant CLI as "CLI / Chatter Engine"
    participant ClientStruct as "gemini.Client.Send()"
    participant ConfigBuilder as "client.buildGenerateContentConfig()"
    participant MsgConverter as "geminicommon.ConvertMessages()"
    participant GenaiSDK as "genai.Client"
    participant TextExtractor as "geminicommon.ExtractTextWithCitations()"
    
    CLI->>ClientStruct: "Send(ctx, msgs, opts)"
    
    alt TTS Model Selected
        ClientStruct->>ClientStruct: "isTTSModel(opts.Model)"
        ClientStruct->>ClientStruct: "generateTTSAudio(ctx, msgs, opts)"
    else Text Generation Model
        ClientStruct->>GenaiSDK: "genai.NewClient(ctx, ClientConfig)"
        ClientStruct->>MsgConverter: "ConvertMessages(msgs)"
        MsgConverter-->>ClientStruct: "[]*genai.Content"
        ClientStruct->>ConfigBuilder: "buildGenerateContentConfig(opts)"
        ConfigBuilder-->>ClientStruct: "*genai.GenerateContentConfig"
        ClientStruct->>GenaiSDK: "Models.GenerateContent(ctx, model, contents, cfg)"
        GenaiSDK-->>ClientStruct: "*genai.GenerateContentResponse"
        ClientStruct->>TextExtractor: "ExtractTextWithCitations(response)"
        TextExtractor-->>ClientStruct: "string"
    end
    
    ClientStruct-->>CLI: "Final Output String"
```

Sources: `[internal/plugins/ai/gemini/gemini.go:85-121]`, `[internal/plugins/ai/gemini/gemini.go:205-235]`, `[internal/plugins/ai/geminicommon/geminicommon.go:118-131]`

### Model Listing

The `ListModels()` implementation at `[internal/plugins/ai/gemini/gemini.go:64-83]` executes the following procedural steps:
1. Instantiates a new `genai.Client` using `genai.NewClient` with `genai.BackendGeminiAPI` `[internal/plugins/ai/gemini/gemini.go:66-69]`.
2. Fetches available models via `client.Models.List()` `[internal/plugins/ai/gemini/gemini.go:73]`.
3. Trims the leading `"models/"` prefix from each returned identifier for cleaner presentation `[internal/plugins/ai/gemini/gemini.go:79-80]`.
4. Returns a string slice of available models `[internal/plugins/ai/gemini/gemini.go:81-82]`.

Sources: `[internal/plugins/ai/gemini/gemini.go:64-83]`

### Text Generation with Advanced Features

#### Generation Configuration

The configuration helper `buildGenerateContentConfig()` creates a `genai.GenerateContentConfig` instance incorporating the following option mappings:

| Parameter Type | Field Assignment | Code Location |
|----------------|------------------|---------------|
| Temperature | `Temperature: &temperature` | `[internal/plugins/ai/gemini/gemini.go:213]` |
| TopP | `TopP: &topP` | `[internal/plugins/ai/gemini/gemini.go:214]` |
| MaxOutputTokens | `MaxOutputTokens: maxTokens` | `[internal/plugins/ai/gemini/gemini.go:215]` |
| Google Search Tool | `Tools: []*genai.Tool{{GoogleSearch: &genai.GoogleSearch{}}}` | `[internal/plugins/ai/gemini/gemini.go:219]` |
| Search Location | `ToolConfig.RetrievalConfig.LanguageCode` | `[internal/plugins/ai/gemini/gemini.go:223-225]` |
| Thinking Configuration | `parseThinkingConfig(opts.Thinking)` | `[internal/plugins/ai/gemini/gemini.go:232-234]` |

Sources: `[internal/plugins/ai/gemini/gemini.go:205-235]`

#### Web Search Grounding

When `opts.Search` evaluates to true, the Google Search tool is injected `[internal/plugins/ai/gemini/gemini.go:218-219]`. The optional `SearchLocation` field accepts timezone strings (`Continent/City`) or ISO language codes (`ll` or `ll-CC`) `[internal/plugins/ai/gemini/gemini.go:198-204]`. The utility functions validate and format strings by converting underscores to hyphens prior to API submission `[internal/plugins/ai/gemini/gemini.go:220-225]`.

Sources: `[internal/plugins/ai/gemini/gemini.go:198-235]`

#### Thinking and Reasoning Budgets

The function `parseThinkingConfig()` parses `domain.ThinkingLevel` parameters `[internal/plugins/ai/gemini/gemini.go:179-196]`. Named levels (`low`, `medium`, `high`) map to explicit token allocations via `domain.ThinkingBudgets`, whereas numeric strings are parsed directly into integer budgets `[internal/plugins/ai/gemini/gemini.go:181-193]`.

Sources: `[internal/plugins/ai/gemini/gemini.go:179-196]`

### Text-to-Speech (TTS) Support

Gemini models containing `"tts"`, `"preview-tts"`, or `"text-to-speech"` trigger audio output handling when `opts.AudioOutput` is enabled `[internal/plugins/ai/gemini/gemini.go:41-44]`, `[internal/plugins/ai/gemini/gemini.go:86-93]`.

#### WAV File Parameters

Generated audio conforms to strict container specifications:

| Audio Metric | Numeric Value | Constant Reference |
|--------------|---------------|-------------------|
| Channels | 1 (Mono) | `DefaultChannels` `[internal/plugins/ai/gemini/gemini.go:24]` |
| Sample Rate | 24,000 Hz | `DefaultSampleRate` `[internal/plugins/ai/gemini/gemini.go:25]` |
| Bits Per Sample | 16 bits | `DefaultBitsPerSample` `[internal/plugins/ai/gemini/gemini.go:26]` |
| Header Length | 44 bytes | `WAVHeaderSize` `[internal/plugins/ai/gemini/gemini.go:27]` |

#### Voice Catalog

Gemini text-to-speech supports over 30 distinct voices organized into stylistic traits `[internal/plugins/ai/gemini/voices.go:21-57]`. The function `GetGeminiVoices()` retrieves the slice of `GeminiVoice` objects `[internal/plugins/ai/gemini/voices.go:21-22]`, while `ListGeminiVoices()` formats them for CLI display or shell completion `[internal/plugins/ai/gemini/voices.go:95-103]`.

Sources: `[internal/plugins/ai/gemini/gemini.go:23-44]`, `[internal/plugins/ai/gemini/voices.go:21-103]`, `[docs/Gemini-TTS.md:41-61]`

---

## Vertex AI Plugin (Google Cloud ADC)

The Vertex AI plugin located at `[internal/plugins/ai/vertexai/vertexai.go:29-41]` offers multi-publisher support, dispatching requests either to native Gemini endpoints or to Anthropic Claude endpoints running inside Google Cloud.

### Dual-Mode Architecture

Title: "Vertex AI Multi-Model Routing Strategy"
```mermaid
graph TB
    subgraph VertexAIClient["vertexai.Client"]
        ProjectConfig["ProjectID"]
        RegionConfig["Region"]
        AnthropicClientInstance["client *anthropic.Client"]
    end
    
    subgraph DecisionEngine["Model Routing Logic"]
        ModelCheckFunc["vertexai.isGeminiModel(opts.Model)"]
    end
    
    subgraph GeminiExecutionPath["Gemini Execution Branch"]
        GenaiClientInit["genai.NewClient(Backend: VertexAI)"]
        SendGeminiFunc["vertexai.sendGemini()"]
    end
    
    subgraph ClaudeExecutionPath["Claude Execution Branch"]
        ToMessagesFunc["vertexai.toMessages()"]
        SendClaudeFunc["vertexai.sendClaude()"]
    end
    
    IncomingRequest["Send() / SendStream()"] --> ModelCheckFunc
    ModelCheckFunc -->|True| GenaiClientInit
    ModelCheckFunc -->|False| AnthropicClientInstance
    
    AnthropicClientInstance --> ToMessagesFunc
    ToMessagesFunc --> SendClaudeFunc
    GenaiClientInit --> SendGeminiFunc
```

Sources: `[internal/plugins/ai/vertexai/vertexai.go:114-119]`, `[internal/plugins/ai/vertexai/vertexai.go:128-163]`, `[internal/plugins/ai/vertexai/models.go:174-176]`

### Client Initialization

The `configure()` method initializes the Vertex-backed Anthropic client utilizing Google Application Default Credentials via `vertex.WithGoogleAuth()` with scope `https://www.googleapis.com/auth/cloud-platform` `[internal/plugins/ai/vertexai/vertexai.go:23-24]`, `[internal/plugins/ai/vertexai/vertexai.go:52-63]`.

Sources: `[internal/plugins/ai/vertexai/vertexai.go:23-24]`, `[internal/plugins/ai/vertexai/vertexai.go:52-63]`

### Multi-Publisher Model Discovery

The `ListModels()` function queries the Model Garden API across multiple publishers (`google`, `anthropic`) in parallel worker goroutines `[internal/plugins/ai/vertexai/vertexai.go:65-112]`, combines them with a curated static list of known Gemini models `[internal/plugins/ai/vertexai/models.go:160-168]`, filters out non-conversational models via `isConversationalModel()` `[internal/plugins/ai/vertexai/models.go:180-210]`, and sorts them prioritizing Gemini ahead of Claude using `sortModels()` `[internal/plugins/ai/vertexai/models.go:132-142]`.

Sources: `[internal/plugins/ai/vertexai/vertexai.go:65-112]`, `[internal/plugins/ai/vertexai/models.go:78-115]`, `[internal/plugins/ai/vertexai/models.go:132-142]`, `[internal/plugins/ai/vertexai/models.go:160-210]`

### Claude Integration via Vertex

When `isGeminiModel()` evaluates to false, requests route to `sendClaude()` `[internal/plugins/ai/vertexai/vertexai.go:114-119]`. Messages are converted to Anthropic SDK message structs before invoking `c.client.Messages.New()` `[internal/plugins/ai/vertexai/vertexai.go:133-146]`.

Sources: `[internal/plugins/ai/vertexai/vertexai.go:114-163]`, `[internal/plugins/ai/vertexai/models.go:174-176]`

---

## Shared Utilities (`geminicommon`)

The `geminicommon` package provides reusable functions utilized by both standalone and Vertex AI Gemini plugins `[internal/plugins/ai/geminicommon/geminicommon.go:1-10]`.

### Message Normalization

Because the Gemini API accepts strictly `"user"` and `"model"` message roles, `ConvertMessages()` maps extraneous roles (such as `system`, `developer`, `tool`, or `function`) to the `"user"` role while preserving content parts and multi-content segments `[internal/plugins/ai/geminicommon/geminicommon.go:19-55]`.

Sources: `[internal/plugins/ai/geminicommon/geminicommon.go:19-55]`

### Citation Extraction

When search grounding is active, responses include `GroundingMetadata`. The function `ExtractTextWithCitations()` parses these metadata blocks to append a standardized Markdown sources block (`## Sources`) containing unique web chunk citations `[internal/plugins/ai/geminicommon/geminicommon.go:118-131]`.

Sources: `[internal/plugins/ai/geminicommon/geminicommon.go:118-131]`

---

## Configuration and Setup

### Gemini Plugin Setup

The standalone Gemini plugin prompts interactively for an API key during initial configuration and initializes through `NewClient()` `[internal/plugins/ai/gemini/gemini.go:48-57]`.

### Vertex AI Plugin Setup

The Vertex AI plugin prompts for a Google Cloud `Project ID` and `Region` (defaulting to `"global"` or overridden to `"us-central1"` for Model Garden API calls) `[internal/plugins/ai/vertexai/vertexai.go:24-25]`, `[internal/plugins/ai/vertexai/vertexai.go:36-39]`, `[internal/plugins/ai/vertexai/models.go:21]`, relying on local environment ADC credentials (`GOOGLE_APPLICATION_CREDENTIALS`).

Sources: `[internal/plugins/ai/gemini/gemini.go:48-57]`, `[internal/plugins/ai/vertexai/vertexai.go:24-25]`, `[internal/plugins/ai/vertexai/vertexai.go:36-39]`, `[internal/plugins/ai/vertexai/models.go:21]`

---

# Page: Azure, Ollama, Bedrock, and Other Providers

# Azure, Ollama, Bedrock, and Other Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/domain/stream.go](internal/domain/stream.go)
- [internal/plugins/ai/azure/azure.go](internal/plugins/ai/azure/azure.go)
- [internal/plugins/ai/azure/azure_test.go](internal/plugins/ai/azure/azure_test.go)
- [internal/plugins/ai/azure_entra/azure_entra.go](internal/plugins/ai/azure_entra/azure_entra.go)
- [internal/plugins/ai/azureaigateway/azureaigateway.go](internal/plugins/ai/azureaigateway/azureaigateway.go)
- [internal/plugins/ai/azureaigateway/azureaigateway_test.go](internal/plugins/ai/azureaigateway/azureaigateway_test.go)
- [internal/plugins/ai/azureaigateway/backend_azure_openai.go](internal/plugins/ai/azureaigateway/backend_azure_openai.go)
- [internal/plugins/ai/azureaigateway/backend_bedrock.go](internal/plugins/ai/azureaigateway/backend_bedrock.go)
- [internal/plugins/ai/azureaigateway/backend_bedrock_sampling_test.go](internal/plugins/ai/azureaigateway/backend_bedrock_sampling_test.go)
- [internal/plugins/ai/azureaigateway/backend_vertex_ai.go](internal/plugins/ai/azureaigateway/backend_vertex_ai.go)
- [internal/plugins/ai/bedrock/bedrock_stream_test.go](internal/plugins/ai/bedrock/bedrock_stream_test.go)
- [internal/plugins/ai/copilot/copilot.go](internal/plugins/ai/copilot/copilot.go)
- [internal/plugins/ai/copilot/copilot_test.go](internal/plugins/ai/copilot/copilot_test.go)
- [internal/plugins/ai/digitalocean/digitalocean.go](internal/plugins/ai/digitalocean/digitalocean.go)
- [internal/plugins/ai/digitalocean/digitalocean_test.go](internal/plugins/ai/digitalocean/digitalocean_test.go)
- [internal/plugins/ai/dryrun/dryrun.go](internal/plugins/ai/dryrun/dryrun.go)
- [internal/plugins/ai/lmstudio/lmstudio.go](internal/plugins/ai/lmstudio/lmstudio.go)
- [internal/plugins/ai/lmstudio/lmstudio_test.go](internal/plugins/ai/lmstudio/lmstudio_test.go)
- [internal/plugins/ai/ollama/ollama.go](internal/plugins/ai/ollama/ollama.go)
- [internal/plugins/ai/ollama/ollama_test.go](internal/plugins/ai/ollama/ollama_test.go)
- [internal/plugins/ai/openai/chat_completions.go](internal/plugins/ai/openai/chat_completions.go)
- [internal/server/audit_test.go](internal/server/audit_test.go)
- [internal/server/bodylimit.go](internal/server/bodylimit.go)
- [internal/util/utils.go](internal/util/utils.go)

</details>



This page documents the native AI vendor plugins located in `internal/plugins/ai/` that operate independently of the primary OpenAI, Anthropic, Gemini, and Vertex AI integrations. Specifically, this covers **Ollama** (`internal/plugins/ai/ollama/`), **Amazon Bedrock** (`internal/plugins/ai/bedrock/`), **Microsoft 365 Copilot** (`internal/plugins/ai/copilot/`), **Azure OpenAI** (`internal/plugins/ai/azure/`), **Azure AI Gateway** (`internal/plugins/ai/azureaigateway/`), **Perplexity** (`internal/plugins/ai/perplexity/`), and **LM Studio** (`internal/plugins/ai/lmstudio/`).

For the shared `plugins.PluginBase` struct and `ai.Vendor` interface implemented by these plugins, see [Plugin Architecture and Vendor Interface](4.1). For vendor selection and the `vendors.VendorManager`, see [Vendor Configuration and Selection](4.2).

Sources: [internal/plugins/ai/ollama/ollama.go:1-224](), [internal/plugins/ai/copilot/copilot.go:1-139](), [internal/plugins/ai/azure/azure.go:1-65](), [internal/plugins/ai/lmstudio/lmstudio.go:1-52]()

---

## Provider Summary

| Provider | Package Path | Vendor Name | Auth Method | Model Discovery |
|---|---|---|---|---|
| Ollama | `internal/plugins/ai/ollama/` | `"Ollama"` | Optional Bearer token via `transport_sec` | Live query via `ListModels()` [internal/plugins/ai/ollama/ollama.go:201-220]() |
| Amazon Bedrock | `internal/plugins/ai/bedrock/` | `"Bedrock"` | 3-tier (ABSK token, IAM keys, or AWS SDK chain) | `ListFoundationModels` & Inference Profiles |
| M365 Copilot | `internal/plugins/ai/copilot/` | `"Copilot"` | OAuth2 / MSAL via `oauth2.Config` | Static single model `"microsoft-365-copilot"` [internal/plugins/ai/copilot/copilot.go:47-48]() |
| Azure OpenAI | `internal/plugins/ai/azure/` | `"Azure"` | API key with deployment path routing | User-defined deployments via `ApiDeployments` [internal/plugins/ai/azure/azure.go:19-34]() |
| Azure AI Gateway | `internal/plugins/ai/azureaigateway/` | `"AzureAIGateway"` | Subscription Key (APIM) | Backend-specific (Bedrock/Azure/Vertex) [internal/plugins/ai/azureaigateway/azureaigateway.go:1-54]() |
| Perplexity | `internal/plugins/ai/perplexity/` | `"Perplexity"` | API key (`API_KEY`) | Hardcoded list (`sonar`, `r1-1776`, etc.) |
| LM Studio | `internal/plugins/ai/lmstudio/` | `"LMStudio"` | Optional key via `addAuthorizationHeader` | Live query to `/models` endpoint [internal/plugins/ai/lmstudio/lmstudio.go:55-90]() |

Sources: [internal/plugins/ai/ollama/ollama.go:201-220](), [internal/plugins/ai/copilot/copilot.go:47-48](), [internal/plugins/ai/azure/azure.go:19-34](), [internal/plugins/ai/azureaigateway/azureaigateway.go:1-54](), [internal/plugins/ai/lmstudio/lmstudio.go:55-90]()

---

## Struct and Interface Relationships

The following diagram bridges natural language provider concepts to their concrete Go structs, interface definitions, and factory functions (`ai.Vendor`, `plugins.PluginBase`, `NewClient`) across the provider packages.

**Title: Vendor Plugin Architecture Mapping**

```mermaid
classDiagram
    class VendorInterface["ai.Vendor\n(internal/plugins/ai/vendor.go)"] {
        <<interface>>
        +Send(ctx, msgs, opts) string
        +SendStream(ctx, msgs, opts, channel) error
        +ListModels(ctx) []string
        +IsConfigured() bool
    }
    class PluginBase["plugins.PluginBase\n(internal/plugins/plugins.go)"] {
        +Name string
        +EnvNamePrefix string
        +ConfigureCustom func() error
        +AddSetupQuestion(name, required)
        +Configure() error
    }
    class OllamaClient["ollama.Client\n(internal/plugins/ai/ollama/ollama.go)"] {
        +ApiUrl *SetupQuestion
        +ApiKey *SetupQuestion
        -apiUrl *url.URL
        +NewClient() *Client
        +SendStream(...)
    }
    class BedrockClient["bedrock.BedrockClient\n(internal/plugins/ai/bedrock/bedrock.go)"] {
        -runtimeClient *bedrockruntime.Client
        -controlPlaneClient *bedrock.Client
        +NewClient() *BedrockClient
        +ListModels(...)
    }
    class AzureClient["azure.Client\n(internal/plugins/ai/azure/azure.go)"] {
        +ApiDeployments *SetupQuestion
        +ApiVersion *SetupQuestion
        +NewClient() *Client
    }
    class CopilotClient["copilot.Client\n(internal/plugins/ai/copilot/copilot.go)"] {
        +TenantID *SetupQuestion
        +ClientID *SetupQuestion
        -oauth2Config *oauth2.Config
        +NewClient() *Client
    }
    class LMStudioClient["lmstudio.Client\n(internal/plugins/ai/lmstudio/lmstudio.go)"] {
        +ApiUrl *SetupQuestion
        +ApiKey *SetupQuestion
        +HttpClient *http.Client
        +NewClient() *Client
    }
    PluginBase <|-- OllamaClient
    PluginBase <|-- BedrockClient
    PluginBase <|-- AzureClient
    PluginBase <|-- CopilotClient
    PluginBase <|-- LMStudioClient
    VendorInterface <|.. OllamaClient
    VendorInterface <|.. BedrockClient
    VendorInterface <|.. AzureClient
    VendorInterface <|.. CopilotClient
    VendorInterface <|.. LMStudioClient
```

Sources: [internal/plugins/plugins.go:1-50](), [internal/plugins/ai/ollama/ollama.go:26-52](), [internal/plugins/ai/bedrock/bedrock.go:1-65](), [internal/plugins/ai/azure/azure.go:16-34](), [internal/plugins/ai/copilot/copilot.go:50-100](), [internal/plugins/ai/lmstudio/lmstudio.go:41-46]()

---

## Ollama Provider

The Ollama plugin connects Fabric to local or remote Ollama instances. It avoids importing `github.com/ollama/ollama/api` directly to bypass vulnerability advisories, implementing its own domain types (`ollamaMessage`, `ollamaChatRequest`, `ollamaChatResponse`) [internal/plugins/ai/ollama/ollama.go:106-129]().

### Configuration and Setup
- **Factory**: `NewClient()` initializes the plugin, adding setup questions for `API URL` (defaulting to `http://localhost:11434`), `API key`, and `HTTP Timeout` (defaulting to `20m`) [internal/plugins/ai/ollama/ollama.go:28-44]().
- **Configuration Check**: `IsConfigured()` returns true only when the `OLLAMA_API_URL` environment variable is explicitly set [internal/plugins/ai/ollama/ollama.go:79-82]().
- **Transport Security**: Uses a custom `transport_sec` `http.RoundTripper` implementation to inject the Bearer token authorization header if `ApiKey` is configured [internal/plugins/ai/ollama/ollama.go:55-65]().
- **HTTP Client**: The `configure()` method parses the API URL and sets up an `http.Client` with a configurable timeout and the custom transport for API key handling [internal/plugins/ai/ollama/ollama.go:84-104]().

Sources: [internal/plugins/ai/ollama/ollama.go:28-44](), [internal/plugins/ai/ollama/ollama.go:55-65](), [internal/plugins/ai/ollama/ollama.go:79-82](), [internal/plugins/ai/ollama/ollama.go:84-104](), [internal/plugins/ai/ollama/ollama.go:106-129]()

### Request Execution and Streaming
- **`do` Function**: Sends HTTP requests to the Ollama server, marshaling payloads to JSON and handling error responses, including `StatusError` for HTTP status codes 400 or higher [internal/plugins/ai/ollama/ollama.go:146-175]().
- **`chat` Function**: Sends chat requests to the `api/chat` endpoint and processes streaming responses line by line, unmarshaling each line into an `ollamaChatResponse` [internal/plugins/ai/ollama/ollama.go:177-199]().
- **`SendStream`**: Prepares the `ollamaChatRequest` from Fabric's `ChatCompletionMessage` and `domain.ChatOptions`, handling image data and thinking flags. It translates `ollamaChatResponse` items into `domain.StreamUpdate` structs (content chunks and usage metadata) and closes the channel upon completion [internal/plugins/ai/ollama/ollama.go:115-121]().
- **Model Listing**: `ListModels()` queries the `api/tags` endpoint to retrieve available models [internal/plugins/ai/ollama/ollama.go:201-220]().
- **Context Cancellation**: `SendStream` honors context cancellation, ensuring that an in-flight Ollama generation aborts immediately if the caller's context is canceled [internal/plugins/ai/ollama/ollama_test.go:155-195]().

**Title: Ollama Provider Execution Sequence**

```mermaid
sequenceDiagram
    participant Chatter["internal/core.Chatter"]
    participant OllamaClient["ollama.Client\n(ollama.go)"]
    participant HTTPClient["http.Client\n(Standard Library)"]
    participant Server["Ollama HTTP Server"]

    Chatter->>OllamaClient: "SendStream(ctx, msgs, opts, channel)"
    OllamaClient->>OllamaClient: "buildChatRequest(msgs, opts)"
    OllamaClient->>OllamaClient: "do(ctx, POST, 'api/chat', req)"
    OllamaClient->>HTTPClient: "Do(req)"
    HTTPClient->>Server: "POST /api/chat"
    loop "streaming response"
        Server-->>HTTPClient: "chunk {message, done, prompt_eval_count, eval_count}"
        HTTPClient-->>OllamaClient: "resp.Body (stream)"
        OllamaClient->>OllamaClient: "chat(ctx, req, fn)"
        OllamaClient->>OllamaClient: "fn(ollamaChatResponse)"
        OllamaClient->>Chatter: "channel <- StreamUpdate{Type: Content/Usage}"
    end
    OllamaClient->>Chatter: "close(channel)"
```

Sources: [internal/plugins/ai/ollama/ollama.go:115-121](), [internal/plugins/ai/ollama/ollama.go:146-199](), [internal/plugins/ai/ollama/ollama.go:201-220](), [internal/plugins/ai/ollama/ollama_test.go:155-195]()

---

## Amazon Bedrock

The Bedrock integration provides access to AWS Bedrock foundation models using the AWS SDK for Go v2 (`github.com/aws/aws-sdk-go-v2/service/bedrockruntime`) [internal/plugins/ai/bedrock/bedrock.go:1-65]().

### Three-Tier Authentication
`BedrockClient.configure()` resolves credentials in priority order:
1. **Bearer Token (ABSK)**: Injected via `bearerTokenTransport` using `BEDROCK_API_KEY`.
2. **Static Credentials**: Explicit `BEDROCK_AWS_ACCESS_KEY_ID` and `BEDROCK_AWS_SECRET_ACCESS_KEY` configuration.
3. **Default AWS Credential Chain**: Standard resolution via IAM roles, shared config files, or environment variables (`AWS_PROFILE`, etc.).

### Model Discovery, Control Plane, and Guardrails
- **Control Plane Client**: Uses `controlPlaneClient` (`bedrock.Client`) to execute `ListFoundationModels` and retrieve inference profiles.
- **Region Catalog**: Fetches supported AWS regions dynamically from public endpoints catalog or falls back to default regions.
- **Guardrails**: The `BedrockClient` supports AWS Bedrock Guardrails by setting `opts.Guardrails` to `true` in `buildConverseInput`. This enables content moderation and safety features configured in AWS.

Sources: [internal/plugins/ai/bedrock/bedrock.go:1-65]()

---

## Microsoft 365 Copilot

The Copilot plugin integrates with the Microsoft 365 Copilot Chat API (`https://graph.microsoft.com/beta/copilot/conversations`), grounding responses in organization Microsoft Graph data [internal/plugins/ai/copilot/copilot.go:1-12]().

### Authentication & Permissions
- **OAuth2 Client Initialization**: `NewClient()` configures setup questions for `TenantID`, `ClientID`, `ClientSecret`, `AccessToken`, `RefreshToken`, `ApiBaseURL`, and `TimeZone` [internal/plugins/ai/copilot/copilot.go:50-83]().
- **OAuth2 Configuration**: The `configure()` method initializes an `oauth2.Config` with Microsoft authorization and token endpoints [internal/plugins/ai/copilot/copilot.go:103-116]().
- **Required Delegated Scopes**: Uses delegated permissions including `Sites.Read.All`, `Mail.Read`, `People.Read.All`, `OnlineMeetingTranscript.Read.All`, `Chat.Read`, `ChannelMessage.Read.All`, `ExternalItem.Read.All`, and `offline_access` [internal/plugins/ai/copilot/copilot.go:44-46]().
- **Token Management**: Supports pre-obtained access/refresh tokens and automatic token refresh via `oauth2.NewClient` [internal/plugins/ai/copilot/copilot.go:118-132]().

Sources: [internal/plugins/ai/copilot/copilot.go:44-46](), [internal/plugins/ai/copilot/copilot.go:50-83](), [internal/plugins/ai/copilot/copilot.go:103-132]()

### Chat Execution
- **Model Exposure**: Exposes a single pseudo-model identifier `microsoft-365-copilot` [internal/plugins/ai/copilot/copilot.go:47-48]().
- **Conversation Management**: `Send()` and `SendStream()` establish a conversation via `createConversation()` before executing chat messages [internal/plugins/ai/copilot/copilot.go:156-188]().
- **Message Building**: `buildMessageText()` aggregates chat messages into a single prompt string [internal/plugins/ai/copilot/copilot.go:191-201]().

Sources: [internal/plugins/ai/copilot/copilot.go:47-48](), [internal/plugins/ai/copilot/copilot.go:156-188](), [internal/plugins/ai/copilot/copilot.go:191-201]()

---

## Azure OpenAI and Azure AI Gateway

### Azure OpenAI (`internal/plugins/ai/azure/`)
The Azure OpenAI plugin extends the base OpenAI client implementation (`openai.Client`) with Azure deployment mapping [internal/plugins/ai/azure/azure.go:16-34]().
- **Client Initialization**: `NewClient()` creates an `openai.Client` compatible with Azure, adding setup questions for `ApiDeployments` and `ApiVersion` [internal/plugins/ai/azure/azure.go:16-25]().
- **Configuration**: The `configure()` method parses deployments, validates the API key and base URL, and initializes `openaiapi.NewClient` with `azure.WithEndpoint(baseURL, apiVersion)` and `azure.WithAPIKey(apiKey)` [internal/plugins/ai/azure/azure.go:35-65]().
- **Model Listing**: Returns user-configured deployments (`apiDeployments`) as available models [internal/plugins/ai/azure/azure.go:67-70]().

Sources: [internal/plugins/ai/azure/azure.go:16-70]()

### Azure AI Gateway (`internal/plugins/ai/azureaigateway/`)
The Azure AI Gateway plugin (`internal/plugins/ai/azureaigateway/azureaigateway.go`) provides a unified APIM gateway fronting multi-backend AI services [internal/plugins/ai/azureaigateway/azureaigateway.go:1-54]().

- **Backend Interface**: Defines `Backend` to abstract differences across providers [internal/plugins/ai/azureaigateway/backend_bedrock.go:21-24]():
  - `BedrockBackend`: Uses `Authorization: Bearer <subscription_key>` [internal/plugins/ai/azureaigateway/backend_bedrock.go:56-58]()
  - `AzureOpenAIBackend`: Uses `api-key: <subscription_key>`
  - `VertexAIBackend`: Uses `x-goog-api-key: <subscription_key>`
- **Bedrock Backend Request Preparation**: Converts Fabric's chat messages into the Anthropic Messages API format (`bedrock-2023-05-31`), extracting system messages into a top-level "system" field [internal/plugins/ai/azureaigateway/backend_bedrock.go:62-111]().

**Title: Azure AI Gateway Backend Mapping and Code Entities**

```mermaid
classDiagram
    class GatewayClient["azureaigateway.Client\n(azureaigateway.go)"] {
        +BackendType *SetupQuestion
        +GatewayURL *SetupQuestion
        +SubscriptionKey *SetupQuestion
        -backend Backend
        +Send(...)
    }
    class BackendInterface["azureaigateway.Backend\n(Interface)"] {
        +BuildEndpoint(baseURL, model) string
        +AuthHeader() (name, value string)
        +PrepareRequest(msgs, opts) byte[]
        +ParseResponse(body) string
    }
    class BedrockBackend["BedrockBackend\n(backend_bedrock.go)"] {
        +subscriptionKey string
        +AuthHeader() ("Authorization", "Bearer ...")
        +PrepareRequest(msgs, opts) byte[]
        +ParseResponse(body) string
    }
    class AzureOpenAIBackend["AzureOpenAIBackend\n(backend_azure_openai.go)"] {
        +AuthHeader() ("api-key", "...")
    }
    class VertexAIBackend["VertexAIBackend\n(backend_vertex_ai.go)"] {
        +AuthHeader() ("x-goog-api-key", "...")
    }
    GatewayClient --> BackendInterface
    BackendInterface <|.. BedrockBackend
    BackendInterface <|.. AzureOpenAIBackend
    BackendInterface <|.. VertexAIBackend
```

Sources: [internal/plugins/ai/azureaigateway/azureaigateway.go:1-54](), [internal/plugins/ai/azureaigateway/backend_bedrock.go:21-58](), [internal/plugins/ai/azureaigateway/backend_bedrock.go:62-135]()

---

## LM Studio Provider

The LM Studio plugin (`internal/plugins/ai/lmstudio/lmstudio.go`) connects to local LM Studio instances via an OpenAI-compatible REST API [internal/plugins/ai/lmstudio/lmstudio.go:21-38]().

- **Client Initialization**: `NewClient()` creates a default client, while `NewClientCompatible()` allows custom configuration [internal/plugins/ai/lmstudio/lmstudio.go:21-38]().
- **Model Discovery**: `ListModels()` queries the `${ApiUrl}/models` endpoint and parses `result.Data[].id` [internal/plugins/ai/lmstudio/lmstudio.go:55-90]().
- **Streaming & Completion**: `SendStream()` constructs an OpenAI-compatible request with `stream: true` and `include_usage: true`, parsing server-sent events (`data: `) and mapping usage/content chunks to `domain.StreamUpdate` [internal/plugins/ai/lmstudio/lmstudio.go:92-200]().

Sources: [internal/plugins/ai/lmstudio/lmstudio.go:21-244]()

---

## Perplexity Provider

The Perplexity plugin (`internal/plugins/ai/perplexity/perplexity.go`) wraps the `github.com/sgaunet/perplexity-go/v2` SDK.

- **Configuration**: Requires `API_KEY`, falling back to `FABRIC_PERPLEXITY_API_KEY`.
- **Static Models**: Exposes models including `sonar`, `sonar-pro`, `sonar-reasoning`, and `r1-1776`.
- **Citations**: Extracts web citations via `resp.GetCitations()` and appends formatted markdown to completions.

Sources: [internal/plugins/ai/perplexity/perplexity.go:1-50]()

---

# Page: Chat Processing and Message Flow

# Chat Processing and Message Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/chatfmt/messages.go](internal/chatfmt/messages.go)
- [internal/chatfmt/messages_test.go](internal/chatfmt/messages_test.go)
- [internal/cli/chat.go](internal/cli/chat.go)
- [internal/cli/output.go](internal/cli/output.go)
- [internal/cli/output_test.go](internal/cli/output_test.go)
- [internal/cli/prompt_export.go](internal/cli/prompt_export.go)
- [internal/cli/prompt_export_test.go](internal/cli/prompt_export_test.go)
- [internal/core/chatter.go](internal/core/chatter.go)
- [internal/core/chatter_test.go](internal/core/chatter_test.go)
- [internal/core/plugin_registry_test.go](internal/core/plugin_registry_test.go)
- [internal/domain/domain.go](internal/domain/domain.go)
- [internal/plugins/ai/perplexity/perplexity.go](internal/plugins/ai/perplexity/perplexity.go)

</details>



This page documents the core chat processing pipeline in Fabric (`[internal/core/chatter.go:21-218]()`), explaining how user input is transformed into AI provider requests, normalized, processed via session builders, and returned or streamed through application layers (`[internal/cli/chat.go:20-134]()`).

Sources: `[internal/core/chatter.go:21-218]`, `[internal/domain/domain.go:1-83]`, `[internal/cli/chat.go:20-134]`

---

## Core Components

### Chatter Orchestrator

The `Chatter` struct defined in `[internal/core/chatter.go:23-32]()` serves asईद the central orchestrator for all chat interactions. It coordinates pattern loading, context integration, session management, and vendor communication.

```go
type Chatter struct {
	db *fsdb.Db

	Stream bool
	DryRun bool

	model              string
	modelContextLength int
	vendor             ai.Vendor
}
```
`[internal/core/chatter.go:23-32]()`

**Key responsibilities:**
- **Session Construction**: Assembles complete chat sessions from patterns, contexts, and user input via `BuildSession` `[internal/core/chatter.go:90]()`.
- **Message Coordination**: Handles both streaming and non-streaming communication with AI vendors via `o.vendor.SendStream` or `o.vendor.Send` `[internal/core/chatter.go:141-212]()`.
- **Response Processing**: Manages output formatting, thinking suppression, and special pattern handling `[internal/core/chatter.go:165-197]()`.

Sources: `[internal/core/chatter.go:23-32]`, `[internal/core/chatter.go:73-218]`

### Domain Types (`ChatRequest`, `ChatOptions`, `StreamUpdate`)

The chat system relies on core domain models defined in `[internal/domain/domain.go:1-83]()` to pass parameters between components:

- **`ChatRequest`** (`[internal/domain/domain.go:15-26]()`): Encapsulates context names (`ContextName`), session names (`SessionName`), pattern selections (`PatternName`), variable maps (`PatternVariables`), raw message payloads (`Message`), target languages (`Language`), metadata (`Meta`), and prompting strategies (`StrategyName`).
- **`ChatOptions`** (`[internal/domain/domain.go:28-62]()`): Controls inference parameters (`Model`, `Temperature`, `TopP`, `PresencePenalty`, `FrequencyPenalty`, `Seed`, `MaxTokens`), raw mode flags (`Raw`), thinking/reasoning configurations (`Thinking`, `SuppressThink`, `ThinkStartTag`, `ThinkEndTag`), search capabilities (`Search`, `SearchLocation`), image/audio settings (`ImageFile`, `AudioOutput`, `Voice`), notifications, and streaming channels (`UpdateChan chan StreamUpdate`). The `SessionID` field is used internally for stable conversation identifiers, particularly for providers that route by session, and is explicitly excluded from the REST API surface `[internal/domain/domain.go:56-59]()`.
- **`StreamUpdate`**: Represents incremental payloads emitted during streaming execution, distinguishing between content deltas (`domain.StreamTypeContent`), usage metrics (`domain.StreamTypeUsage`), and errors (`domain.StreamTypeError`) `[internal/core/chatter.go:163-191]()`.

Sources: `[internal/domain/domain.go:15-62]`, `[internal/core/chatter.go:131-192]`

---

## Session Building Process

### `BuildSession` Method

The session building logic constructs a complete `fsdb.Session` by assembling system messages, patterns, contexts, and user input. It bridges natural language abstractions with code storage entities like `fsdb.Db` and `fsdb.Session`.

Title: "Session Construction Logic Bridging Natural Language and Code Entities"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserMsg["User Input Message"]
        PatternName["Pattern Name"]
        ContextName["Context Name"]
        StrategyName["Strategy Name"]
    end

    subgraph "CodeEntitySpace"
        Start["core.(*Chatter).Send"]
        BuildSess["core.(*Chatter).BuildSession"]
        LoadSession["fsdb.Db.Sessions.Get"]
        AddMeta["Add Meta Message"]
        LoadContext["fsdb.Db.Contexts.Get"]
        ProcessVars["template.ApplyTemplate"]
        LoadPattern["fsdb.Db.Patterns.GetApplyVariables"]
        LoadStrategy["strategy.LoadStrategy"]
        BuildSystemMsg["Assemble System Message"]
        AddLangInstr["Add Language Instruction"]
        RawMode{"ai.Vendor.NeedsRawMode"}
        RawMerge["joinPromptSections"]
        StandardMode["Separate System/User Roles"]
        AppendMsgs["fsdb.Session.Append"]
        ValidateSession{"fsdb.Session.IsEmpty"}
        ReturnSession["Return *fsdb.Session"]
        ErrorEmpty["Error: No messages"]
    end

    UserMsg --> Start
    PatternName --> BuildSess
    ContextName --> BuildSess
    StrategyName --> BuildSess

    Start --> BuildSess
    BuildSess --> LoadSession
    LoadSession --> AddMeta
    AddMeta --> LoadContext
    LoadContext --> ProcessVars
    ProcessVars --> LoadPattern
    LoadPattern --> LoadStrategy
    LoadStrategy --> BuildSystemMsg
    BuildSystemMsg --> AddLangInstr
    AddLangInstr --> RawMode
    RawMode -->|true| RawMerge
    RawMode -->|false| StandardMode
    RawMerge --> AppendMsgs
    StandardMode --> AppendMsgs
    AppendMsgs --> ValidateSession
    ValidateSession -->|false| ReturnSession
    ValidateSession -->|true| ErrorEmpty
```
Sources: `[internal/core/chatter.go:73-92]`, `[internal/domain/domain.go:15-26]`

### Raw Mode vs Standard Mode

The session builder operates in two modes based on the raw flag:

- **Standard Mode**: System messages are separated (`chat.ChatMessageRoleSystem`), followed by user messages (`chat.ChatMessageRoleUser`).
- **Raw Mode**: System messages are merged directly into the user prompt using `joinPromptSections` `[internal/core/chatter.go:53-64]()`. This mode is automatically engaged if `vendor.NeedsRawMode(model)` returns true `[internal/core/chatter.go:68-70]()`.

Sources: `[internal/core/chatter.go:53-64]`, `[internal/core/chatter.go:68-70]`

---

## Message Flow Sequence

### Complete Processing Pipeline

The following sequence diagram maps execution from entrypoints (`cli.handleChatProcessing`) through the `core.Chatter` orchestrator down to `ai.Vendor` integrations, explicitly mapping system components to code entities.

Title: "Request to AI Response Flow Entity Mapping"
```mermaid
sequenceDiagram
    participant CLI as "cli.handleChatProcessing"
    participant Chatter as "core.Chatter"
    participant BuildSession as "core.(*Chatter).BuildSession"
    participant FSDB as "fsdb.Db"
    participant Vendor as "ai.Vendor"
    participant API as "External AI Provider API"
    
    CLI->>Chatter: Send(ctx, domain.ChatRequest, domain.ChatOptions) [internal/cli/chat.go:77]()
    Chatter->>BuildSession: BuildSession(request, raw, true) [internal/core/chatter.go:90]()
    BuildSession->>FSDB: Sessions.Get() / Contexts.Get() / Patterns.GetApplyVariables()
    BuildSession-->>Chatter: *fsdb.Session
    Chatter->>Chatter: session.GetVendorMessages() [internal/core/chatter.go:99]()
    
    alt Stream Mode
        Chatter->>Vendor: SendStream(ctx, messages, opts, responseChan) [internal/core/chatter.go:141]()
        Vendor->>API: HTTP SSE Request
        loop Stream Updates
            API-->>Vendor: Data chunk
            Vendor-->>Chatter: domain.StreamUpdate
            Chatter-->>CLI: opts.UpdateChan / fmt.Print() [internal/core/chatter.go:153-162]()
        end
    else Non-Stream Mode
        Chatter->>Vendor: Send(ctx, messages, opts) [internal/core/chatter.go:210]()
        Vendor->>API: HTTP Request
        API-->>Vendor: Response string
        Vendor-->>Chatter: message string
    end
    
    Chatter->>Chatter: session.Append(assistantMessage)
    Chatter->>FSDB: Sessions.SaveSession(session) [internal/core/chatter.go:112]()
    Chatter-->>CLI: Return session
```
Sources: `[internal/core/chatter.go:73-216]`, `[internal/cli/chat.go:77]`

---

## Message Normalization and Validation

### Order and Role Validation

Fabric ensures message sequences sent to vendors conform to strict LLM alternating-role requirements (User/Assistant):

- **`NormalizeMessages`** (`[internal/domain/domain.go:64-83]()`): Filters out empty messages and guarantees that user messages occupy odd positions in the sequence. If an unexpected role appears, a default user message is inserted `[internal/domain/domain.go:75-78]()`. This is crucial as some AI providers, like Anthropic, reject empty messages `[internal/domain/domain.go:68-69]()`.
- **Language Instruction**: Non-English requests append locale instructions to align with the prompt context.
- **Model Normalization**: Case-insensitive model names are resolved within `Chatter` to guarantee accurate checks (e.g., `NeedsRawMode`) `[internal/core/chatter.go:68-70]()`.
- **Session ID**: A stable `SessionID` is generated or reused for each conversation, which can be forwarded as a header by providers supporting session-based routing `[internal/core/chatter.go:95-97]()`.

Sources: `[internal/domain/domain.go:64-83]`, `[internal/core/chatter.go:68-70]`, `[internal/core/chatter.go:95-97]`

---

## Response Processing and Automation

### Thinking Suppression

When `opts.SuppressThink` is active, `Chatter` filters internal model reasoning tags before returning output to consumers `[internal/core/chatter.go:166-172]()`.

Sources: `[internal/core/chatter.go:166-172]`

### Output Handling and Metadata

- **Streaming Updates**: `Chatter` emits `domain.StreamUpdate` instances across channels for content, usage stats, and errors `[internal/core/chatter.go:131-192]()`.
- **Metadata Reporting**: Token consumption stats print to `os.Stderr` when `ShowMetadata` is enabled `[internal/core/chatter.go:173-185]()`.
- **Error Capture**: Streaming execution logs initial failures via `recordFirstStreamError` `[internal/core/chatter.go:41-51]`, `[internal/core/chatter.go:186-191]()`.
- **Audio Output**: Text-to-Speech (TTS) models route through `cli.handleChatProcessing` `[internal/cli/chat.go:46-76]()` and write binary artifacts via `cli.CreateAudioOutputFile`.

Sources: `[internal/core/chatter.go:41-51]`, `[internal/core/chatter.go:131-192]`, `[internal/cli/chat.go:46-76]`

---

# Page: Advanced Model Features

# Advanced Model Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Gemini-TTS.md](docs/Gemini-TTS.md)
- [docs/voices/README.md](docs/voices/README.md)
- [internal/cli/chat_test.go](internal/cli/chat_test.go)
- [internal/domain/thinking.go](internal/domain/thinking.go)
- [internal/plugins/ai/gemini/voices.go](internal/plugins/ai/gemini/voices.go)
- [internal/plugins/ai/openai/openai_image.go](internal/plugins/ai/openai/openai_image.go)
- [internal/plugins/ai/openai/openai_image_test.go](internal/plugins/ai/openai/openai_image_test.go)

</details>



## Purpose and Scope

This document details advanced capabilities exposed by AI models through Fabric's vendor abstraction layer. These features include streaming with `StreamUpdate` and `UsageMetadata`, reasoning and thinking budgets, web search integration, image generation, text-to-speech (TTS), and audio transcription. It explains the implementation of these features within the `ai.Vendor` plugin system, CLI handlers, and domain types.

Sources: [internal/domain/thinking.go:1-11](), [internal/domain/thinking.go:13-29]()

---

## Streaming with StreamUpdate and UsageMetadata

Fabric uses a unified streaming mechanism across AI providers to deliver incremental text chunks and token usage metrics back to the caller or chat interface. 

### Implementation Mechanics

During streaming execution, vendors emit updates encapsulated in domain-specific structures defined in `internal/domain/stream.go`. The `StreamUpdate` type carries incremental content payloads (`StreamTypeContent`), error states (`StreamTypeError`), or metadata regarding token consumption (`StreamTypeUsage`) via `UsageMetadata` [internal/domain/stream.go:3-24](). This allows the CLI and web interface to track both real-time text generation and session token counts uniformly across different backends, such as Ollama [internal/plugins/ai/ollama/ollama_test.go:175-195]() and OpenAI.

Title: "Streaming Data Flow"
```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space"]
    UserPrompt["UserExecutesStreamingPrompt"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
    VendorClient["ai.Vendor.SendStream()"]
    StreamUpdate["domain.StreamUpdate"]
    UsageMeta["domain.UsageMetadata"]
    Chatter["Chatter.SendStream()"]
    end

    UserPrompt --> Chatter
    Chatter --> VendorClient
    VendorClient -->|"Yields chunks"| StreamUpdate
    StreamUpdate --> UsageMeta
    UsageMeta --> Output["ConsoleUIOutput"]
```
Sources: [internal/domain/stream.go:1-34](), [internal/plugins/ai/ollama/ollama_test.go:175-195]()

---

## Thinking and Reasoning Configuration

Fabric supports extended reasoning capabilities for models that offer deliberative thinking modes (e.g., Claude 3.7+, Gemini 2.0+, OpenAI o1/o3, and Ollama reasoning models). This feature allows models to show their reasoning process before generating final responses.

### Thinking Levels

Thinking can be configured using predefined levels or explicit token budgets. The levels map to token budgets defined in the `ThinkingBudgets` map [internal/domain/thinking.go:24-29]().

| Level | Token Budget | Description |
|-------|--------------|-------------|
| `off` | N/A | Disable thinking (default) [internal/domain/thinking.go:6]() |
| `low` | 1,024 tokens | Minimal reasoning (`TokenBudgetLow`) [internal/domain/thinking.go:17]() |
| `medium` | 2,048 tokens | Moderate reasoning (`TokenBudgetMedium`) [internal/domain/thinking.go:19]() |
| `high` | 4,096 tokens | Deep reasoning (`TokenBudgetHigh`) [internal/domain/thinking.go:21]() |

In providers like Ollama, chat requests incorporate a `Think` boolean flag inside `ollamaChatRequest` to instruct the model to execute its reasoning path [internal/plugins/ai/ollama/ollama.go:115-121]().

Sources: [internal/domain/thinking.go:1-29](), [internal/plugins/ai/ollama/ollama.go:115-121]()

---

## Web Search Integration

Models can perform real-time web searches during generation to ground responses in current information.

### Supported Vendors and Tools

| Vendor | Tool Name | Implementation Detail |
|--------|-----------|-----------------------|
| Gemini | `GoogleSearch` | Injected via `buildGenerateContentConfig` |
| OpenAI | `web_search` / `web_search_preview` | Enabled in `buildResponseParams` [internal/plugins/ai/openai/openai_image_test.go:87-114]() |
| xAI | `WebSearchToolName` | Enabled via `EnableXSearch` in `openai_compatible` plugin |

**OpenAI Search Configuration:**
The `buildResponseParams` function adds the web search tool alongside image generation tools when the `Search` option is enabled in `domain.ChatOptions` [internal/plugins/ai/openai/openai_image_test.go:103-114]().

Sources: [internal/plugins/ai/openai/openai_image_test.go:87-114]()

---

## Image Generation

Fabric supports AI-powered image generation via providers supporting specialized tool execution, such as OpenAI's Responses API and Image API.

### Implementation Detail

The `openai.Client` determines if image generation is required based on the presence of an `ImageFile` in `domain.ChatOptions` [internal/plugins/ai/openai/openai_image.go:88-90]().

**Image Tool Workflow:**
1.  **Tool Injection:** `addImageGenerationTool` [internal/plugins/ai/openai/openai_image.go:54-86]() appends the `image_generation` tool to the request parameter stack. It maps user-specified `ImageQuality`, `ImageSize`, `ImageBackground`, and `ImageCompression` to OpenAI tool options [internal/plugins/ai/openai/openai_image.go:66-81]().
2.  **Format Detection:** `getOutputFormatFromExtension` [internal/plugins/ai/openai/openai_image.go:34-52]() automatically derives the API output format (`png`, `webp`, `jpeg`) based on the file extension of `opts.ImageFile`.
3.  **Persistence:** `extractAndSaveImages` [internal/plugins/ai/openai/openai_image.go:92-124]() inspects the model response output items, decodes base64-encoded image payloads [internal/plugins/ai/openai/openai_image.go:100-103](), ensures parent directories exist [internal/plugins/ai/openai/openai_image.go:106-111](), and writes the image data to disk [internal/plugins/ai/openai/openai_image.go:113-115]().

**Supported OpenAI Models:**
Models supporting the `image_generation` tool are explicitly cataloged in `ImageGenerationSupportedModels`, including `gpt-5.6-luna`, `o3`, `gpt-5`, `gpt-5-nano`, and `gpt-5.2` [internal/plugins/ai/openai/openai_image.go:22-28](). Note that some models like `gpt-4o` and `gpt-4o-mini` are explicitly marked as *not* supporting image generation in tests [internal/plugins/ai/openai/openai_image_test.go:229-245]().

Title: "Image Generation Tool Flow"
```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space"]
    UserCLI["FabricImageGenerationCLI"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
    ChatOptions["domain.ChatOptions.ImageFile"]
    OpenAIClient["openai.Client"]
    AddTool["openai.addImageGenerationTool()"]
    SaveImg["openai.extractAndSaveImages()"]
    OS["os.WriteFile()"]
    end

    UserCLI --> ChatOptions
    ChatOptions --> OpenAIClient
    OpenAIClient --> AddTool
    AddTool -->|"ToolUnionParam"| API["OpenAIResponsesAPI"]
    API -->|"base64 result"| SaveImg
    SaveImg --> OS
```
Sources: [internal/plugins/ai/openai/openai_image.go:1-124](), [internal/plugins/ai/openai/openai_image_test.go:229-245]()

---

## Audio and Transcription Features

### Audio Transcription
Fabric supports high-performance audio transcription using OpenAI's Whisper API and compatible endpoints via `openai.Client.TranscribeFile`. The transcription handler handles file size limits by optionally splitting audio files into smaller chunks using `ffmpeg` if they exceed maximum limits. Supported audio formats include `.mp3`, `.mp4`, `.mpeg`, `.mpga`, `.m4a`, `.wav`, and `.webm`.

Title: "Audio Transcription Workflow"
```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space"]
    UserRequest["UserRequestsAudioTranscription"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
    CLI["fabricTranscribeFile"]
    TranscribeFile["openai.Client.TranscribeFile"]
    CheckFileSize["os.Stat"]
    SplitAudio["splitAudioFile"]
    FFmpeg["exec.Command"]
    OpenAudioChunk["os.Open"]
    APIClient["AudioTranscriptionsNew"]
    CollectResults["CollectResults"]
    BuildString["strings.Builder"]
    Output["ConsoleOutput"]
    end

    UserRequest --> CLI
    CLI --> TranscribeFile
    TranscribeFile --> CheckFileSize
    CheckFileSize -- "File > MaxSize" --> SplitAudio
    SplitAudio --> FFmpeg
    SplitAudio -- "Files" --> OpenAudioChunk
    CheckFileSize -- "File <= MaxSize" --> OpenAudioChunk
    OpenAudioChunk --> APIClient
    APIClient --> CollectResults
    CollectResults --> BuildString
    BuildString --> Output
```
Sources: [internal/plugins/ai/openai/openai_image.go:1-124]()

### Text-to-Speech (TTS)
Gemini and other configured models support high-quality TTS generation through diverse voice catalogs. Fabric provides voice listing, validation, and metadata management via dedicated plugin utilities.

Sources: [internal/plugins/ai/gemini/voices.go:1-172](), [docs/Gemini-TTS.md:1-155]()

---

# Page: Content Processing Tools

# Content Processing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cli/cli.go](internal/cli/cli.go)
- [internal/cli/initialization.go](internal/cli/initialization.go)
- [internal/cli/tools.go](internal/cli/tools.go)
- [internal/tools/patterns_loader.go](internal/tools/patterns_loader.go)
- [internal/tools/patterns_loader_test.go](internal/tools/patterns_loader_test.go)
- [internal/tools/youtube/timestamp_test.go](internal/tools/youtube/timestamp_test.go)
- [internal/tools/youtube/youtube.go](internal/tools/youtube/youtube.go)

</details>



Fabric's content processing tools extract and transform non-text inputs into markdown text before AI model invocation. These tools operate as pre-processing plugins that populate the user message with extracted content from YouTube videos, web pages, audio files, PDFs, and Spotify podcasts.

Each tool is implemented as a plugin extending `plugins.PluginBase` [internal/tools/youtube/youtube.go:70-74]() and registered on the core registry architecture.

> **Related Pages:** AI model selection and chat processing ([Chat Processing and Message Flow](#4.7)), CLI flags ([Basic Usage and Flags](#2.1)), output handling ([Output Options and Notifications](#2.3)).

---

## Available Tools

| Tool | CLI Flags | Code Entry Point | External Dependencies |
|---|---|---|---|
| YouTube transcript/comments/metadata | `-y`, `--youtube`, `--transcript`, `--transcript-with-timestamps`, `--comments`, `--metadata`, `--playlist`, `--yt-dlp-args` | [internal/tools/youtube/youtube.go:68-82]() | `yt-dlp` binary, YouTube Data API v3 (optional for comments/metadata) |
| Web scraping (URL) | `-u`, `--scrape_url` | [internal/cli/tools.go:62-88]() | Jina AI API |
| Web search (question) | `-q`, `--scrape_question` | [internal/cli/tools.go:62-88]() | Jina AI API |
| Web search (Serply) | `--serply` | [internal/cli/tools.go:90-106]() | Serply API |
| Web search (Firecrawl) | `--firecrawl` | [internal/cli/tools.go:108-124]() | Firecrawl API |
| HTML readability filter | `--readability` | [internal/cli/cli.go:90-96]() | `go-readability` library via `converter.HtmlReadability` |
| Audio/video transcription | `--transcribe-file`, `--transcribe-model`, `--split-media-file` | [internal/cli/cli.go:82-88]() | OpenAI Whisper API, `ffmpeg` (for files >25MB) |
| Spotify episode metadata | `--spotify` | [internal/cli/tools.go:126-144]() | Spotify Web API (OAuth2) |
| PDF to Markdown (Web UI) | File attachment in web interface | `web/src/lib/services/PdfConversionService.ts:1-50` | `@firecrawl/pdf-inspector-wasm` |

**Child Pages:**

- **[YouTube Integration](#5.1)** — Document YouTube transcript extraction, comment fetching, metadata retrieval, playlist processing using `yt-dlp`, and visual text extraction via FFmpeg and Tesseract OCR (`GrabVisual`). For details, see [YouTube Integration](#5.1).
- **[Web Scraping and Readability](#5.2)** — Document web scraping capabilities via Jina AI (`r.jina.ai`), Serply and Firecrawl search, HTML readability conversion using `go-readability`, and the `--scrape_url` flag. For details, see [Web Scraping and Readability](#5.2).
- **[PDF Processing](#5.3)** — Document PDF to Markdown conversion using the `@firecrawl/pdf-inspector-wasm` WASM worker in the web UI. Covers `PdfConversionService`, PDF type classification (`TextBased`, `Scanned`, `ImageBased`, `Mixed`), and worker crash recovery. For details, see [PDF Processing](#5.3).
- **[Audio and Video Transcription](#5.4)** — Document audio/video transcription using OpenAI Whisper API with automatic file splitting for large files via `ffmpeg`. Covers available models like `whisper-1`, `gpt-4o-transcribe`, and `gpt-4o-mini-transcribe`. For details, see [Audio and Video Transcription](#5.4).
- **[Spotify Integration](#5.5)** — Document Spotify integration for podcast and episode metadata retrieval using OAuth2 Client Credentials flow. For details, see [Spotify Integration](#5.5).

Sources: [internal/tools/youtube/youtube.go:68-82](), [internal/cli/tools.go:13-147]()

---

## CLI Pre-processing Pipeline

Content tools execute during the pre-processing phase in `Cli()` before the message is sent to the AI vendor. The CLI orchestrates YouTube, Jina, Serply, Firecrawl, and Spotify extractors, while transcription and HTML readability are handled directly in the CLI flow [internal/cli/tools.go:13-147]().

### Content Tool Execution Flow (Natural Language to Code Space)

```mermaid
flowchart TB
    subgraph NaturalLanguageInputs["Natural Language Flags and Inputs"]
        YTFlag["--youtube URL"]
        WebFlag["--scrape_url URL"]
        SearchFlag["--scrape_question query"]
        SerplyFlag["--serply query"]
        FirecrawlFlag["--firecrawl query"]
        AudioFlag["--transcribe-file path"]
        HTMLFlag["--readability + HTML"]
        SpotifyFlag["--spotify URL"]
    end

    subgraph CodeOrchestrator["Code Execution Entities"]
        TranscriptCall["cli.handleTranscription"]
        ReadabilityCall["converter.HtmlReadability"]
        ToolsCall["cli.handleToolProcessing"]
    end

    subgraph ToolMethods["Plugin Service Methods"]
        YouTubeProcess["processYoutubeVideo"]
        JinaScrape["Jina.ScrapeURL"]
        SerplySearch["Serply.Search"]
        FirecrawlSearch["Firecrawl.Search"]
        SpotifyGrabMetadata["Spotify.GrabMetadataForURL"]
    end

    subgraph FinalOutput["Message Assembly"]
        MessageTools["messageTools string"]
        FinalMessage["currentFlags.Message"]
    end

    AudioFlag --> TranscriptCall
    HTMLFlag --> ReadabilityCall
    YTFlag --> ToolsCall
    WebFlag --> ToolsCall
    SearchFlag --> ToolsCall
    SerplyFlag --> ToolsCall
    FirecrawlFlag --> ToolsCall
    SpotifyFlag --> ToolsCall

    TranscriptCall --> FinalMessage
    ReadabilityCall --> FinalMessage
    ToolsCall --> YouTubeProcess
    ToolsCall --> JinaScrape
    ToolsCall --> SerplySearch
    ToolsCall --> FirecrawlSearch
    ToolsCall --> SpotifyGrabMetadata
    
    YouTubeProcess --> MessageTools
    JinaScrape --> MessageTools
    SerplySearch --> MessageTools
    FirecrawlSearch --> MessageTools
    SpotifyGrabMetadata --> MessageTools
    
    MessageTools --> FinalMessage
```

Sources: [internal/cli/tools.go:13-147](), [internal/tools/youtube/youtube.go:141-147]()

---

## Tool Implementation Map

This diagram maps natural language feature names and CLI flags to their Go struct types and method implementations in the codebase, bridging natural language space to code entity space.

### Content Tool Code Entities Architecture

```mermaid
graph TB
    subgraph NaturalLanguageMapping["Feature Request Mapping"]
        NLYouTube["YouTube Feature Flags"]
        NLSerply["Serply Search Flag"]
        NLAudio["Audio Transcription Flag"]
        NLSpotify["Spotify Metadata Flag"]
    end

    subgraph YouTubeTool["internal/tools/youtube/youtube.go"]
        YouTubeStruct["youtube.YouTube struct"]
        GetVideoOrPlaylistId["GetVideoOrPlaylistId"]
        GrabTranscriptWithArgs["GrabTranscriptWithArgs"]
        GrabVisual["GrabVisual"]
        tryMethodYtDlp["tryMethodYtDlp"]
        GrabComments["GrabComments"]
        GrabMetadata["GrabMetadata"]
    end

    subgraph SerplyTool["internal/tools/serply/serply.go"]
        SerplyClient["serply.Client struct"]
        SerplySearch["Search"]
    end

    subgraph AudioTranscription["internal/plugins/ai/openai/openai_audio.go"]
        TranscribeFile["TranscribeFile"]
        splitAudioFile["splitAudioFile"]
        MaxAudioFileSize["MaxAudioFileSize"]
    end

    subgraph SpotifyTool["internal/tools/spotify/spotify.go"]
        SpotifyStruct["spotify.Spotify struct"]
        GrabMetadataForURL["GrabMetadataForURL"]
        ShowMetadata["ShowMetadata struct"]
        EpisodeMetadata["EpisodeMetadata struct"]
    end

    subgraph CLIOrchestration["internal/cli/"]
        handleToolProcessing["handleToolProcessing"]
        processYoutubeVideo["processYoutubeVideo"]
    end

    NLYouTube --> handleToolProcessing
    NLSerply --> handleToolProcessing
    NLAudio --> handleToolProcessing
    NLSpotify --> handleToolProcessing

    handleToolProcessing --> YouTubeStruct
    handleToolProcessing --> SerplyClient
    handleToolProcessing --> SpotifyStruct
    
    YouTubeStruct --> GetVideoOrPlaylistId
    processYoutubeVideo --> GrabTranscriptWithArgs
    processYoutubeVideo --> GrabVisual
    GrabTranscriptWithArgs --> tryMethodYtDlp
    processYoutubeVideo --> GrabComments
    processYoutubeVideo --> GrabMetadata
    
    SerplyClient --> SerplySearch

    TranscribeFile --> MaxAudioFileSize
    TranscribeFile --> splitAudioFile

    SpotifyStruct --> GrabMetadataForURL
    GrabMetadataForURL --> ShowMetadata
    GrabMetadataForURL --> EpisodeMetadata
```

Sources: [internal/tools/youtube/youtube.go:68-93](), [internal/cli/tools.go:13-147]()

---

## Tool Overviews and Child Page Links

### 5.1 YouTube Integration
Fabric extracts transcripts, comments, metadata, and visual text from YouTube videos and playlists using `yt-dlp` and the YouTube Data API v3. The `YouTube` struct [internal/tools/youtube/youtube.go:84-93]() manages the API key and `yt-dlp` arguments. Key functions include `GrabTranscript` [internal/tools/youtube/youtube.go:153-155]() for transcript extraction and video information retrieval. For detailed documentation on subtitle parsing, VTT cleaning, and OCR visual frame extraction, see [YouTube Integration](#5.1).

Sources: [internal/tools/youtube/youtube.go:1-179]()

### 5.2 Web Scraping and Readability
Web pages are scraped and cleaned via Jina AI (`r.jina.ai`), Serply, Firecrawl, or converted locally using `go-readability` through flags like `--scrape_url`, `--serply`, `--firecrawl`, and `--readability`. The `handleToolProcessing` function [internal/cli/tools.go:13-147]() orchestrates the scraping and search logic. For details on scraping behavior and response handling, see [Web Scraping and Readability](#5.2).

Sources: [internal/cli/tools.go:62-88]()

### 5.3 PDF Processing
PDF documents in the web UI are parsed and converted to Markdown using the `@firecrawl/pdf-inspector-wasm` WASM worker, categorizing layout types into text-based, scanned, or mixed structures. This functionality is primarily handled within the web frontend. For details, see [PDF Processing](#5.3).

Sources: [internal/cli/tools.go:13-147]()

### 5.4 Audio and Video Transcription
Media files are transcribed via the OpenAI Whisper API with automatic file segmentation via `ffmpeg` for files exceeding the 25MB limit. The transcription pipeline handles parsing and chunking large audio files. For details, see [Audio and Video Transcription](#5.4).

Sources: [internal/cli/tools.go:13-147]()

### 5.5 Spotify Integration
Podcast show and episode metadata are retrieved via the Spotify Web API using the OAuth2 Client Credentials flow. The `Spotify` struct manages authentication and API calls, with `GrabMetadataForURL` being the primary entry point for metadata retrieval. For details, see [Spotify Integration](#5.5).

Sources: [internal/cli/tools.go:126-144]()

---

# Page: YouTube Integration

# YouTube Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/YouTube-Processing.md](docs/YouTube-Processing.md)
- [docs/images/svelte-preview.png](docs/images/svelte-preview.png)
- [internal/cli/cli.go](internal/cli/cli.go)
- [internal/cli/configuration.go](internal/cli/configuration.go)
- [internal/cli/extensions.go](internal/cli/extensions.go)
- [internal/cli/initialization.go](internal/cli/initialization.go)
- [internal/cli/management.go](internal/cli/management.go)
- [internal/cli/setup_server.go](internal/cli/setup_server.go)
- [internal/cli/setup_server_test.go](internal/cli/setup_server_test.go)
- [internal/cli/tools.go](internal/cli/tools.go)
- [internal/tools/patterns_loader.go](internal/tools/patterns_loader.go)
- [internal/tools/patterns_loader_test.go](internal/tools/patterns_loader_test.go)
- [internal/tools/youtube/timestamp_test.go](internal/tools/youtube/timestamp_test.go)
- [internal/tools/youtube/youtube.go](internal/tools/youtube/youtube.go)
- [internal/tools/youtube/youtube_test.go](internal/tools/youtube/youtube_test.go)

</details>



This page documents YouTube transcript extraction, comment fetching, metadata retrieval, playlist processing using `yt-dlp`, and visual text extraction via FFmpeg and Tesseract OCR within Fabric [internal/tools/youtube/youtube.go:1-10]().

---

## Overview

The YouTube integration is implemented in `internal/tools/youtube/youtube.go` via the `YouTube` struct [internal/tools/youtube/youtube.go:84-93](). It functions as a plugin within the Fabric ecosystem, inheriting from `plugins.PluginBase` [internal/tools/youtube/youtube.go:73-77]().

### Backend Architecture Summary

| Feature | Implementation Method | API Key Required? |
| :--- | :--- | :--- |
| **Transcript Extraction** | `yt-dlp` (external process) [internal/tools/youtube/youtube.go:4-4]() | No |
| **Comments** | YouTube Data API v3 (`youtube.Service`) [internal/tools/youtube/youtube.go:7-8]() | Yes |
| **Metadata** | YouTube Data API v3 (`youtube.Service`) [internal/tools/youtube/youtube.go:7-8]() | Yes |
| **Playlist Processing** | YouTube Data API v3 & `yt-dlp` | Yes (for API methods) |
| **Visual Extraction** | FFmpeg & Tesseract OCR (`GrabVisual`) | No |

Sources: [internal/tools/youtube/youtube.go:1-10](), [internal/tools/youtube/youtube.go:73-93]()

---

## Prerequisites and Setup

| Requirement | Purpose | Validation |
| :--- | :--- | :--- |
| `yt-dlp` | Core transcript and video data extraction. | Required for transcript extraction [internal/tools/youtube/youtube.go:4-4]() |
| YouTube API Key | Required for comments, metadata, and playlists. | Verified in `initService` [internal/tools/youtube/youtube.go:95-106]() |
| `ffmpeg` | Required for visual text extraction and audio processing. | Used in `GrabVisual` and transcription logic. |
| `tesseract` | Required for OCR in visual text extraction. | Used in `GrabVisual` via subprocess. |

The `YouTube` struct is initialized via `NewYouTube()` [internal/tools/youtube/youtube.go:68-82]() and requires an API key for specific operations. While transcripts work without it, methods requiring the YouTube Data API fail if `ApiKey.Value` is empty [internal/tools/youtube/youtube.go:95-106](). Additionally, server-side wiring in `internal/cli/setup_server.go` propagates runtime flags like `YtDlpArgs` into the registry's `YouTube` instance [internal/cli/setup_server.go:24-27]().

Sources: [internal/tools/youtube/youtube.go:68-106](), [internal/cli/setup_server.go:24-27](), [docs/YouTube-Processing.md:5-22]()

---

## CLI Flags and Options

YouTube processing is controlled by flags defined in the CLI layer and documented in usage guides:

| Flag | Type | Description |
| :--- | :--- | :--- |
| `-y`, `--youtube` | `string` | The YouTube video or playlist URL. |
| `--transcript` | `bool` | Grab plain text transcript (default behavior). |
| `--transcript-with-timestamps` | `bool` | Grab transcript with `[HH:MM:SS]` markers. |
| `--comments` | `bool` | Fetch video comments (requires API key). |
| `--metadata` | `bool` | Fetch video metadata (JSON format, requires API key). |
| `--playlist` | `bool` | Prefer playlist processing if URL contains both IDs. |
| `--yt-dlp-args` | `string` | Pass custom arguments to the `yt-dlp` command [internal/tools/youtube/youtube.go:87-89](). |
| `--visual` | `bool` | Extract text visually from video frames via OCR. |
| `--visual-sensitivity` | `float64` | Set sensitivity for visual extraction. |
| `--visual-fps` | `int` | Set frames per second for visual extraction. |

Sources: [internal/tools/youtube/youtube.go:87-89](), [docs/YouTube-Processing.md:23-55]()

---

## System and Code Entity Mapping

### Request Flow: CLI to Code Entities

Title: "YouTube Request Processing Flow"
```mermaid
flowchart TD
    subgraph NaturalLanguageAndCLISpace
        User["fabric -y URL --transcript"]
    end

    subgraph CodeEntitySpaceInternalCli
        HTP["handleToolProcessing()"]
        PYV["processYoutubeVideo()"]
    end

    subgraph CodeEntitySpaceInternalToolsYoutube
        YT_Struct["YouTube struct"]
        GetID["GetVideoOrPlaylistId()"]
        GTWA["GrabTranscriptWithArgs()"]
        GC["GrabComments()"]
        GV["GrabVisual()"]
    end

    User --> HTP
    HTP --> GetID
    HTP --> PYV
    PYV --> GTWA
    PYV --> GC
    PYV --> GV
    GTWA --> YT_Struct
```
Sources: [internal/cli/cli.go:98-101](), [internal/cli/cli.go:124-183](), [internal/tools/youtube/youtube.go:108-123](), [internal/tools/youtube/youtube.go:153-164](), [internal/tools/youtube/youtube.go:206-210](), [internal/tools/youtube/youtube.go:212-216]()

### Visual Extraction Flow: Natural Language to Code

Title: "Visual Text Extraction Processing Flow"
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace
        CLI_Visual["fabric -y URL --visual"]
    end

    subgraph CodeEntitySpaceCli
        PYV["processYoutubeVideo()"]
    end

    subgraph CodeEntitySpaceYoutube
        GrabVisual["GrabVisual()"]
        FFmpeg_Sub["exec.Command ffmpeg"]
        Tesseract_Sub["exec.Command tesseract"]
    end

    CLI_Visual --> PYV
    PYV --> GrabVisual
    GrabVisual --> FFmpeg_Sub
    GrabVisual --> Tesseract_Sub
```
Sources: [internal/cli/cli.go:148-160](), [internal/tools/youtube/youtube.go:309-313](), [internal/tools/youtube/youtube.go:330-334]()

---

## Transcript Extraction via yt-dlp

### The yt-dlp Subprocess
Fabric executes `yt-dlp` as a subprocess to handle the complexities of YouTube's subtitle architecture.

1.  **ID Extraction**: `GetVideoOrPlaylistId` uses `videoPatternRegex` and `playlistPatternRegex` to isolate IDs from the URL [internal/tools/youtube/youtube.go:108-123](). Furthermore, `extractAndValidateVideoId` checks that a valid video ID exists and ensures the URL is not exclusively a playlist [internal/tools/youtube/youtube.go:125-139]().
2.  **Command Construction**: Fabric calls `GrabTranscriptWithArgs` or `GrabTranscriptWithTimestampsWithArgs` using fields like `YtDlpArgs` [internal/tools/youtube/youtube.go:153-179]().
3.  **Language Selection**: The system attempts to match the preferred language code to available subtitles via helper functions like `ytDlpLangArgs` [internal/tools/youtube/youtube_test.go:167-189]().
4.  **Custom Arguments**: User-supplied `--yt-dlp-args` take precedence, allowing advanced configurations such as browser cookie injection [docs/YouTube-Processing.md:59-95]().

### Processing VTT Files
Subtitles are typically retrieved in WebVTT format and processed:

-   **Cleaning**: Formatting tags are stripped using `vttTagRegex` [internal/tools/youtube/youtube.go:61-61]().
-   **Timestamp Parsing**: Timestamps are matched via `timestampRegex` [internal/tools/youtube/youtube.go:54-54]() and parsed into seconds via `parseSeconds` [internal/tools/youtube/youtube_test.go:8-79]() or `parseTimestampToSeconds` [internal/tools/youtube/timestamp_test.go:10-40]().
-   **Deduplication**: `shouldIncludeRepeat` governs repeat threshold rules using constants like `TimeGapForRepeats` (10 seconds) [internal/tools/youtube/youtube.go:50-50](), [internal/tools/youtube/timestamp_test.go:42-64]().

Sources: [internal/tools/youtube/youtube.go:42-66](), [internal/tools/youtube/youtube.go:108-179](), [internal/tools/youtube/youtube_test.go:8-189](), [internal/tools/youtube/timestamp_test.go:10-64]()

---

## YouTube Data API Integration

Operations for comments, metadata, and playlists utilize the `google.golang.org/api/youtube/v3` library [internal/tools/youtube/youtube.go:38-40]().

Title: "YouTube Data API Integration Flow"
```mermaid
flowchart LR
    subgraph CodeEntitySpaceInternalToolsYoutube
        init["initService()"]
        GM["GrabMetadata()"]
        GC["GrabComments()"]
        FPV["FetchPlaylistVideos()"]
        YT_Type["YouTube struct"]
    end

    subgraph GoogleYouTubeV3API
        V_List["youtube.Service.Videos.List"]
        C_List["youtube.Service.CommentThreads.List"]
        P_List["youtube.Service.PlaylistItems.List"]
        Service["youtube.Service"]
    end

    YT_Type --> Service
    init -->|"option.WithAPIKey"| Service
    GM --> V_List
    GC --> C_List
    FPV --> P_List
```
Sources: [internal/tools/youtube/youtube.go:38-40](), [internal/tools/youtube/youtube.go:95-106](), [internal/tools/youtube/youtube.go:206-224]()

### Metadata, Playlists, and Comments
-   **Metadata**: `GrabMetadata` retrieves structured video properties including title, description, and tags via the YouTube Data API.
-   **Playlists**: Playlist processing workflows iterate through items using `FetchPlaylistVideos` or save batch results.
-   **Comments**: `GrabComments` fetches comment threads using the initialized `youtube.Service` client [internal/tools/youtube/youtube.go:95-106]().

Sources: [internal/tools/youtube/youtube.go:84-106]()

---

## Visual Text Extraction (`GrabVisual`)

The `GrabVisual` method extracts text visually from video frames using external dependencies:

1.  **Invocation**: Triggered via the `--visual` flag during tool execution.
2.  **Parameters**: Utilizes sensitivity settings and frame rate configurations (`YouTubeVisualFps`, `YouTubeVisualSensitivity`).
3.  **Subprocess Execution**: Coordinates `ffmpeg` for frame extraction and `tesseract` for optical character recognition.

Sources: [internal/tools/youtube/youtube.go:4-6](), [docs/YouTube-Processing.md:23-55]()

---

## Error Handling and Validation

Fabric includes robust error detection for YouTube processing edge cases:

-   **URL Validation**: `extractAndValidateVideoId` guarantees that malformed URLs or playlist-only links return appropriate errors (`youtube_url_is_playlist_not_video`, `youtube_no_video_id_found`) [internal/tools/youtube/youtube.go:125-139](), [internal/tools/youtube/youtube_test.go:81-165]().
-   **Rate Limiting**: Identifies HTTP 429 errors from subtitle/API requests, recommending execution delays or browser cookie fallbacks [docs/YouTube-Processing.md:194-212]().
-   **API Key Checks**: `initService` validates the presence of `ApiKey.Value` before executing API-dependent requests [internal/tools/youtube/youtube.go:95-106]().

Sources: [internal/tools/youtube/youtube.go:95-106](), [internal/tools/youtube/youtube.go:125-139](), [internal/tools/youtube/youtube_test.go:81-165](), [docs/YouTube-Processing.md:194-212]()

---

# Page: Web Scraping and Readability

# Web Scraping and Readability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cli/cli.go](internal/cli/cli.go)
- [internal/cli/initialization.go](internal/cli/initialization.go)
- [internal/cli/tools.go](internal/cli/tools.go)
- [internal/tools/patterns_loader.go](internal/tools/patterns_loader.go)
- [internal/tools/patterns_loader_test.go](internal/tools/patterns_loader_test.go)
- [internal/tools/serply/serply.go](internal/tools/serply/serply.go)
- [internal/tools/serply/serply_test.go](internal/tools/serply/serply_test.go)
- [internal/tools/youtube/timestamp_test.go](internal/tools/youtube/timestamp_test.go)
- [internal/tools/youtube/youtube.go](internal/tools/youtube/youtube.go)

</details>



## Purpose and Scope

This page documents Fabric's web scraping, search capabilities, and HTML readability features, which enable users to extract and process web content for AI analysis. These capabilities allow Fabric to fetch web pages via Jina AI (`--scrape_url`), perform web searches via Serply and Firecrawl (`--serply_search`, `--firecrawl_search`), convert HTML, and safely fetch template URLs via `FetchPlugin` [internal/plugins/template/fetch.go:43-55](), [internal/tools/serply/serply.go:22-95]().

For extracting content from other sources, see [YouTube Integration](5.1) for video transcripts, [PDF Processing](5.3) for document handling, and [Audio and Video Transcription](5.4) for media files.

Sources: [internal/plugins/template/fetch.go:43-55](), [internal/tools/serply/serply.go:22-95]()

## Overview

Fabric provides primary mechanisms for processing web content and executing search queries via the CLI, coordinated within the `handleToolProcessing` function [internal/cli/tools.go:14-147](). These flags are parsed and managed during execution:

1.  **URL Scraping** (`--scrape_url` / `-u`): Fetches a specific URL via Jina AI and converts it to clean markdown [internal/cli/tools.go:67-73]().
2.  **Web Question/Search via Jina** (`--scrape_question` / `-q`): Queries Jina AI for web search results [internal/cli/tools.go:75-82]().
3.  **Serply Search** (`--serply_search`): Executes a Google search query via the Serply API and formats results as markdown [internal/cli/tools.go:90-106](), [internal/tools/serply/serply.go:58-95]().
4.  **Firecrawl Search** (`--firecrawl_search`): Executes web scraping/search operations using the Firecrawl service [internal/cli/tools.go:108-124]().
5.  **HTML Readability** (`--html_readability`): Converts HTML input into a more readable format, removing extraneous elements [internal/cli/cli.go:90-95]().

Sources: [internal/cli/tools.go:14-147](), [internal/tools/serply/serply.go:58-95](), [internal/cli/cli.go:90-95]()

## Jina AI Integration

### Service Architecture

Fabric integrates with Jina AI's Reader API to provide remote web scraping. Jina AI handles fetching web pages, parsing dynamic content, removing boilerplate (ads, navigation, footers), and converting results to clean markdown [internal/cli/tools.go:62-88]().

The implementation is driven by CLI flags processed within `handleToolProcessing` [internal/cli/tools.go:14-147](). These flags allow the user to provide a URL or search query which is processed by the Jina AI service before being passed to chat processing logic [internal/cli/tools.go:62-88]().

Sources: [internal/cli/tools.go:14-147]()

### Diagram: Jina AI and Search Tool Flow

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserInput["User CLI Input (--scrape_url --serply_search --firecrawl_search --html_readability)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CLI_Entry["internal/cli/cli.go:Cli()"]
        HandleToolProcessing["internal/cli/tools.go:handleToolProcessing()"]
        HtmlReadabilityFunc["internal/cli/cli.go:HtmlReadability()"]
        PluginRegistry["internal/core/core.go:PluginRegistry"]
        JinaClient["internal/plugins/ai/jina:Client"]
        SerplyClient["internal/tools/serply/serply.go:Client"]
        FirecrawlClient["internal/tools/firecrawl/firecrawl.go:Client"]
    end

    subgraph ExternalServices["External Services"]
        JinaAI_API["r.jina.ai / s.jina.ai"]
        SerplyAPI["api.serply.io/v1/search"]
        FirecrawlAPI["api.firecrawl.dev"]
    end

    UserInput --> CLI_Entry
    CLI_Entry --> HtmlReadabilityFunc
    HtmlReadabilityFunc --> HandleToolProcessing
    HandleToolProcessing --> PluginRegistry
    PluginRegistry --> JinaClient
    PluginRegistry --> SerplyClient
    PluginRegistry --> FirecrawlClient
    JinaClient -->|"ScrapeURL()"| JinaAI_API
    SerplyClient -->|"Search()"| SerplyAPI
    FirecrawlClient -->|"Search()"| FirecrawlAPI
    JinaAI_API -->|"Returns Markdown"| JinaClient
    SerplyAPI -->|"Returns JSON"| SerplyClient
    FirecrawlAPI -->|"Returns Markdown/Text"| FirecrawlClient
    JinaClient --> HandleToolProcessing
    SerplyClient --> HandleToolProcessing
    FirecrawlClient --> HandleToolProcessing
    HandleToolProcessing -->|"Appends to messageTools"| CLI_Entry
```

Sources: [internal/cli/tools.go:61-125](), [internal/tools/serply/serply.go:58-95](), [internal/cli/cli.go:90-95]()

### API Endpoints

Jina AI provides primary endpoints utilized by Fabric's tool processing logic:

| Endpoint | Purpose | Code Reference |
| :--- | :--- | :--- |
| `r.jina.ai/{url}` | URL scraping - converts any URL to markdown | [internal/cli/tools.go:67-73]() |
| `s.jina.ai/{query}` | Web search - returns search results as markdown | [internal/cli/tools.go:76-83]() |

Sources: [internal/cli/tools.go:61-89]()

## Serply and Firecrawl Search

### Serply Implementation

The Serply search integration is implemented in the `internal/tools/serply` package [internal/tools/serply/serply.go:1-95](). The `Client` struct embeds `*plugins.PluginBase` and manages configuration via setup questions and API keys [internal/tools/serply/serply.go:22-42](). The `IsConfigured` method checks if an API key is set [internal/tools/serply/serply.go:45-47]().

When `--serply_search` is passed, `handleToolProcessing` verifies that the Serply plugin is configured (`client.IsConfigured()`) [internal/cli/tools.go:90-94]() and calls `Client.Search(query)` [internal/tools/serply/serply.go:58-95]().

1.  **Request Construction**: Encodes query parameters `q` and `num=10` against `https://api.serply.io/v1/search` [internal/tools/serply/serply.go:59-62]().
2.  **Authentication**: Sets the `X-Api-Key` HTTP header using the configured API key [internal/tools/serply/serply.go:68]().
3.  **Response Parsing**: Decodes the JSON search response (`searchResponse` struct containing `results` with `title`, `link`, and `description`) and formats them into structured markdown sections (`## Title\nLink\n\nDescription`) [internal/tools/serply/serply.go:49-94]().

Sources: [internal/cli/tools.go:90-106](), [internal/tools/serply/serply.go:22-95](), [internal/tools/serply/serply_test.go:51-57]()

### Firecrawl Implementation

Firecrawl search is invoked via the `--firecrawl_search` flag [internal/cli/tools.go:108-124](). It verifies configuration via `registry.Firecrawl.IsConfigured()` [internal/cli/tools.go:109-112]() and executes a search request, appending the resulting markdown or text payload to the active message tool stack [internal/cli/tools.go:114-118]().

Sources: [internal/cli/tools.go:108-124]()

### Diagram: Serply Search Execution Flow

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserQuery["User Search Prompt (--serply_search)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CliEntry["internal/cli/cli.go:Cli()"]
        HandleToolProc["internal/cli/tools.go:handleToolProcessing()"]
        SerplyClient["internal/tools/serply/serply.go:Client"]
        SearchMethod["internal/tools/serply/serply.go:Search()"]
        HttpClient["internal/tools/serply/serply.go:httpClient"]
    end

    subgraph ExternalServices["External Services"]
        SerplyAPI["api.serply.io/v1/search"]
    end

    UserQuery --> CliEntry
    CliEntry --> HandleToolProc
    HandleToolProc --> SerplyClient
    SerplyClient --> SearchMethod
    SearchMethod --> HttpClient
    HttpClient -->|"HTTP GET with X-Api-Key"| SerplyAPI
    SerplyAPI -->|"JSON Response"| HttpClient
    HttpClient --> SearchMethod
    SearchMethod -->|"Formatted Markdown"| HandleToolProc
    HandleToolProc --> CliEntry
```

Sources: [internal/cli/tools.go:90-106](), [internal/tools/serply/serply.go:22-95]()

## HTML Readability Conversion

The `--html_readability` flag enables the conversion of HTML input into a more readable format. This is handled by the `HtmlReadability` function within `internal/cli/cli.go` [internal/cli/cli.go:90-95](). This function takes the current message (which is expected to be HTML content) and processes it to remove boilerplate, ads, and other non-essential elements, resulting in a cleaner, more focused text suitable for AI processing.

If an error occurs during the readability conversion, an error message is printed to the console [internal/cli/cli.go:91-92](). Otherwise, the cleaned message replaces the original `currentFlags.Message` [internal/cli/cli.go:93-94]().

Sources: [internal/cli/cli.go:90-95]()

## Template Fetch Plugin

Fabric includes a `FetchPlugin` [internal/plugins/template/fetch.go:43-43]() that provides secure HTTP fetching capabilities for use within the template system. This plugin is designed with several safety constraints to prevent abuse and ensure data integrity:

*   **Public IP Addresses Only**: Connections are restricted to public IP addresses, preventing access to internal network resources [internal/plugins/template/fetch.go:35-35]().
*   **Time and Redirect Limits**: Requests have a `fetchTimeout` of 30 seconds [internal/plugins/template/fetch.go:30-31]() and a redirect limit.
*   **Text Content Types Only**: Only text-based content types (e.g., `text/`, `application/json`, `application/xml`) are allowed [internal/plugins/template/fetch.go:59-79]().
*   **Size Limit**: Response bodies are limited to `MaxContentSize` (1MB) to prevent memory exhaustion [internal/plugins/template/fetch.go:23-23](), [internal/plugins/template/fetch.go:119-121](), [internal/plugins/template/fetch.go:136-138]().
*   **UTF-8 Validation**: Content is validated to ensure it is valid UTF-8 [internal/plugins/template/fetch.go:81-87]().
*   **Null Byte Checking**: Content is checked for null bytes, which can indicate binary data or malformed text [internal/plugins/template/fetch.go:89-91]().

The `Apply` method handles the `get` operation, which calls the `fetch` method to download the URL content [internal/plugins/template/fetch.go:46-52](). The `fetch` method constructs an HTTP request with a `User-Agent` header [internal/plugins/template/fetch.go:106-107]() and uses `util.NewPublicHTTPClient` [internal/plugins/template/fetch.go:101]() to enforce network restrictions.

Sources: [internal/plugins/template/fetch.go:1-146]()

## Comparison of Web and Search Tools

| Feature | `--scrape_url` | `--scrape_question` | `--serply_search` | `--firecrawl_search` | `--html_readability` | `FetchPlugin` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Backend Service** | Jina AI (`r.jina.ai`) | Jina AI (`s.jina.ai`) | Serply (`serply.io`) | Firecrawl | Local (Go library) | Local (Go `net/http`) |
| **Input Source** | Remote URL [internal/cli/tools.go:67]() | Search Question [internal/cli/tools.go:76]() | Search Query [internal/tools/serply/serply.go:59]() | Search Query [internal/cli/tools.go:115]() | HTML string (from `currentFlags.Message`) [internal/cli/cli.go:91]() | URL string [internal/plugins/template/fetch.go:52]() |
| **Output Format** | Markdown web content | Markdown search results | Structured Markdown (`## Title`) | Markdown/Text payload | Cleaned HTML/Text | Raw text content |
| **Logic Location** | `internal/cli/tools.go:67-73` | `internal/cli/tools.go:76-83` | `internal/tools/serply/serply.go:58-95` | `internal/cli/tools.go:108-124` | `internal/cli/cli.go:90-95` | `internal/plugins/template/fetch.go:97-146` |

Sources: [internal/cli/tools.go:61-125](), [internal/tools/serply/serply.go:58-95](), [internal/cli/cli.go:90-95](), [internal/plugins/template/fetch.go:97-146]()

## Internationalization Support

Fabric's scraping and search features are supported by the framework's internationalization system. The `i18n` package is initialized early in the CLI lifecycle to ensure that tool errors and descriptions are localized [internal/cli/cli.go:24-26]().

Localization files define help text and error messages for these tools across multiple languages. If a tool is invoked but its backing service is not configured, Fabric returns a localized error message (e.g., `scraping_not_configured`, `serply_not_configured`, `firecrawl_not_configured`) [internal/cli/tools.go:63-65, 91-93, 109-111](). For HTML readability, a generic `html_readability_error` is used [internal/cli/cli.go:92]().

### Localized Keys

| Locale | Scraping Config Error Key | Serply Config Error Key | Firecrawl Config Error Key | HTML Readability Error Key |
| :--- | :--- | :--- | :--- | :--- |
| **English (en)** | `scraping_not_configured` | `serply_not_configured` | `firecrawl_not_configured` | `html_readability_error` |
| **Chinese (zh)** | `scraping_not_configured` | `serply_not_configured` | `firecrawl_not_configured` | `html_readability_error` |
| **German (de)** | `scraping_not_configured` | `serply_not_configured` | `firecrawl_not_configured` | `html_readability_error` |
| **French (fr)** | `scraping_not_configured` | `serply_not_configured` | `firecrawl_not_configured` | `html_readability_error` |
| **Italian (it)** | `scraping_not_configured` | `serply_not_configured` | `firecrawl_not_configured` | `html_readability_error` |
| **Japanese (ja)** | `scraping_not_configured` | `serply_not_configured` | `firecrawl_not_configured` | `html_readability_error` |
| **Spanish (es)** | `scraping_not_configured` | `serply_not_configured` | `firecrawl_not_configured` | `html_readability_error` |
| **Portuguese (pt-BR)** | `scraping_not_configured` | `serply_not_configured` | `firecrawl_not_configured` | `html_readability_error` |
| **Persian (fa)** | `scraping_not_configured` | `serply_not_configured` | `firecrawl_not_configured` | `html_readability_error` |
| **Polish (pl)** | `scraping_not_configured` | `serply_not_configured` | `firecrawl_not_configured` | `html_readability_error` |

Sources: [internal/cli/tools.go:62-65](), [internal/cli/tools.go:90-94](), [internal/cli/tools.go:108-112](), [internal/cli/cli.go:92]()

---

# Page: PDF Processing

# PDF Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/pnpm-lock.yaml](web/pnpm-lock.yaml)
- [web/pnpm-workspace.yaml](web/pnpm-workspace.yaml)
- [web/src/lib/components/chat/read-file-content.test.ts](web/src/lib/components/chat/read-file-content.test.ts)
- [web/src/lib/components/chat/read-file-content.ts](web/src/lib/components/chat/read-file-content.ts)
- [web/src/lib/services/PdfConversionService.test.ts](web/src/lib/services/PdfConversionService.test.ts)
- [web/src/lib/services/PdfConversionService.ts](web/src/lib/services/PdfConversionService.ts)
- [web/vite.config.ts](web/vite.config.ts)

</details>



## Purpose and Scope

Fabric provides a browser-side pipeline for handling PDF documents within its Web UI. This system allows users to upload PDF files, which are converted to Markdown text locally in the browser via Web Workers and WebAssembly (WASM). This converted text is then fed into Fabric's pattern processing engine, enabling AI analysis of document content without requiring server-side PDF parsing.

Fabric uses a high-performance WASM-based worker utilizing `@firecrawl/pdf-inspector-wasm` [web/package.json:20-20]() [web/pnpm-lock.yaml:77-79](). This architecture improves processing speed, reliability, and provides advanced document classification (e.g., detecting scanned vs. text-based PDFs). In addition to browser-side Wasm parsing, command-line utilities or legacy binary helpers like `to_pdf` may be referenced in broader processing workflows, though client-side parsing relies fully on the Web Worker architecture.

**PDF Processing Architecture Overview**
```mermaid
%% PDF Processing Architecture Overview
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        UserPDF["User PDF File"]
        PdfConversionServiceConcept["PDF Conversion Service"]
        WorkerConcept["PDF Inspector Worker"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        UserPDFFile["File"] --> PdfConversionService["PdfConversionService.convertToMarkdown()"]
        PdfConversionService --> workerPost["worker.postMessage()"]
        workerPost --> pdfInspectorWorker["pdf-inspector.worker.ts"]
        pdfInspectorWorker --> processPdfWasm["processPdf() (@firecrawl/pdf-inspector-wasm)"]
        processPdfWasm --> pdfResult["PdfProcessResult"]
        pdfInspectorWorkerResponse["pdf-inspector.worker.ts Response"] <-- pdfResult
        pdfInspectorWorkerResponse --> PdfConversionService
        PdfConversionService --> interpretPdfResult["interpretPdfResult()"]
        interpretPdfResult --> readFileContent["readFileContent()"]
        readFileContent --> ChatInput["ChatInput.svelte"]
    end

    UserPDF --- UserPDFFile
    PdfConversionServiceConcept --- PdfConversionService
    WorkerConcept --- pdfInspectorWorker
```
Sources: [web/src/lib/services/PdfConversionService.ts:33-81](), [web/src/lib/components/chat/read-file-content.ts:6-17](), [web/package.json:20-20]()

## Web UI PDF Conversion Architecture

The PDF processing system utilizes a dedicated Web Worker to prevent the main UI thread from freezing during complex parsing tasks.

Sources: [web/src/lib/services/PdfConversionService.ts:33-82]()

### PdfConversionService

The `PdfConversionService` class manages the lifecycle of the worker, handles request queuing, and interprets the results for the UI [web/src/lib/services/PdfConversionService.ts:33-39]().

*   **Lazy Initialization**: The worker and its associated WASM module are only loaded when the first PDF is attached via `getWorker()`, reducing initial page load weight [web/src/lib/services/PdfConversionService.ts:53-81]().
*   **ArrayBuffer Transfer**: To optimize performance, the PDF data is sent to the worker as an `ArrayBuffer`. The service uses the Transferable Objects API in `postMessage()` to move memory ownership rather than cloning the data [web/src/lib/services/PdfConversionService.ts:41-50]().
*   **Crash Recovery**: If the worker script fails to load or crashes, the `onerror` handler rejects all pending requests in the `pending` map, terminates the broken worker, and resets the local reference to `null` to allow a fresh worker to be created on the next attempt [web/src/lib/services/PdfConversionService.ts:71-78]().

**Component Code Mapping**
```mermaid
%% Component Code Mapping
graph LR
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        ServiceLayer["PDF Conversion Service"]
        WorkerScript["PDF Inspector Worker"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        PdfConversionServiceClass["PdfConversionService"]
        getWorkerMethod["PdfConversionService.getWorker()"]
        convertToMarkdownMethod["PdfConversionService.convertToMarkdown()"]
        pdfInspectorWorkerTs["web/src/workers/pdf-inspector.worker.ts"]
    end

    ServiceLayer --- PdfConversionServiceClass
    PdfConversionServiceClass -- "Manages" --> getWorkerMethod
    PdfConversionServiceClass -- "Initiates conversion" --> convertToMarkdownMethod
    getWorkerMethod -- "Creates" --> pdfInspectorWorkerTs
    WorkerScript --- pdfInspectorWorkerTs
```
Sources: [web/src/lib/services/PdfConversionService.ts:33-81]()

### pdf-inspector.worker.ts

This worker serves as the bridge between the browser's JavaScript environment and the Rust-compiled WASM inspector.

*   **WASM Integration**: It imports modules from the `@firecrawl/pdf-inspector-wasm` package [web/package.json:20-20]() [web/pnpm-lock.yaml:77-79]().
*   **Processing**: It converts the input `ArrayBuffer` to a `Uint8Array` and invokes `processPdf()` with page markers enabled.

Sources: [web/src/lib/services/PdfConversionService.ts:33-82](), [web/package.json:20-20](), [web/pnpm-lock.yaml:77-79]()

## PDF Classification and Result Interpretation

Fabric uses the `interpretPdfResult` function to map raw WASM output to user-facing behavior. The system classifies PDFs into categories based on the `pdfType` field in `PdfProcessResult` [web/src/lib/services/PdfConversionService.ts:11-31]():

| Classification | Meaning | Fabric Behavior |
| :--- | :--- | :--- |
| `TextBased` | Standard machine-readable text. | Returns Markdown content directly [web/src/lib/services/PdfConversionService.ts:17-30](). |
| `Scanned` | Images of text with no text layer. | Throws Error: "OCR is necessary" [web/src/lib/services/PdfConversionService.ts:12-16](). |
| `ImageBased` | Primarily images (e.g., a photo PDF). | Throws Error: "OCR is necessary" [web/src/lib/services/PdfConversionService.ts:12-16](). |
| `Mixed` | Some pages have text, others are images. | Returns Markdown for text pages; provides warning listing specific pages needing OCR [web/src/lib/services/PdfConversionService.ts:22-26](). |

**Classification Logic Mapping**
```mermaid
%% Classification Logic Mapping
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        ResultInterpretation["Result Interpretation"]
        TypeErrorHandling["Type Error Handling"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        interpretPdfResultFn["interpretPdfResult(result, fileName)"] --> pdfTypeCheck["result.pdfType check"]
        pdfTypeCheck -- "Scanned / ImageBased" --> throwOcrError["throw Error('OCR is necessary...')"]
        pdfTypeCheck -- "TextBased" --> returnMarkdown["return { markdown }"]
        pdfTypeCheck -- "Mixed" --> addMixedWarning["Add warning for pagesNeedingOcr"]
        addMixedWarning -- "hasEncodingIssues" --> addEncodingWarning["Add warning for encoding issues"]
        addEncodingWarning --> returnMarkdownWithWarning["return { markdown, warning }"]
    end

    ResultInterpretation --- interpretPdfResultFn
    TypeErrorHandling --- throwOcrError
```
Sources: [web/src/lib/services/PdfConversionService.ts:11-31](), [web/src/lib/services/PdfConversionService.test.ts:22-93]()

## Integration with Chat UI

The conversion is integrated into the file attachment flow via `readFileContent()`. This function acts as a boundary that ensures file processing is decoupled from the actual chat submission logic.

*   **Detection**: It checks the file MIME type for `application/pdf` [web/src/lib/components/chat/read-file-content.ts:11-15]().
*   **Warning Propagation**: If the conversion service returns warnings (e.g., `pagesNeedingOcr` in a Mixed PDF or `hasEncodingIssues`), these are passed to a UI warning callback [web/src/lib/components/chat/read-file-content.ts:13](), [web/src/lib/services/PdfConversionService.ts:21-29]().
*   **Chat Boundary**: The architecture ensures that file processing (including PDF-to-Markdown) must complete before a chat request can be initiated [web/src/lib/components/chat/read-file-content.test.ts:46-65]().

Sources: [web/src/lib/components/chat/read-file-content.ts:6-17](), [web/src/lib/components/chat/read-file-content.test.ts:46-65](), [web/src/lib/services/PdfConversionService.ts:41-50]()

## Technical Specifications

### Data Structures

The communication between the service and worker uses the following interfaces:

| Interface | Properties | Role |
| :--- | :--- | :--- |
| `PdfRequest` | `id: number`, `buffer: ArrayBuffer` | Input to the worker [web/src/lib/services/PdfConversionService.ts:41-48]() |
| `PdfResponse` | `id: number`, `ok: boolean`, `result?`, `error?` | Output from the worker [web/src/lib/services/PdfConversionService.ts:58-67]() |
| `PdfConversion` | `markdown: string`, `warning?: string` | UI-ready conversion result [web/src/lib/services/PdfConversionService.ts:4-7]() |

### WASM Configuration and Helper Binaries

The worker invokes `processPdf()` with specific settings to optimize text extraction and track page metadata for warnings. In addition to the browser-side WASM pipeline, command-line utilities or legacy binary helpers like `to_pdf` may be referenced in broader processing workflows, though client-side parsing relies fully on `@firecrawl/pdf-inspector-wasm` [web/package.json:20-20]() [web/pnpm-lock.yaml:77-79]().

Sources: [web/src/lib/services/PdfConversionService.ts:4-7](), [web/package.json:20-20](), [web/pnpm-lock.yaml:77-79]()

---

# Page: Audio and Video Transcription

# Audio and Video Transcription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cli/listing.go](internal/cli/listing.go)
- [internal/cli/transcribe.go](internal/cli/transcribe.go)
- [internal/log/log.go](internal/log/log.go)
- [internal/plugins/ai/models.go](internal/plugins/ai/models.go)
- [internal/plugins/ai/models_test.go](internal/plugins/ai/models_test.go)
- [internal/plugins/ai/openai/openai_audio.go](internal/plugins/ai/openai/openai_audio.go)
- [internal/plugins/template/Examples/README.md](internal/plugins/template/Examples/README.md)
- [internal/plugins/template/Examples/openai.yaml](internal/plugins/template/Examples/openai.yaml)
- [internal/plugins/template/constants.go](internal/plugins/template/constants.go)
- [internal/plugins/template/extension_registry.go](internal/plugins/template/extension_registry.go)
- [internal/plugins/template/template.go](internal/plugins/template/template.go)
- [internal/plugins/template/template_extension_mixed_test.go](internal/plugins/template/template_extension_mixed_test.go)
- [internal/plugins/template/template_extension_multiple_test.go](internal/plugins/template/template_extension_multiple_test.go)
- [internal/plugins/template/template_sentinel_test.go](internal/plugins/template/template_sentinel_test.go)
- [internal/util/groups_items.go](internal/util/groups_items.go)

</details>



Fabric provides audio and video transcription capabilities primarily through OpenAI's Whisper and GPT-4o transcription models. This feature enables users to convert spoken content from media files into text, which can then be processed through Fabric's pattern system for analysis, summarization, or other transformations.

**Scope**: This page covers the CLI implementation, supported formats, file size handling, splitting logic via `ffmpeg`, and concurrent processing for audio/video transcription. For YouTube video transcription, see [YouTube Integration](5.1).

Sources: `[internal/plugins/ai/openai/openai_audio.go:30-189]()`, `[internal/cli/listing.go:108-131]()`, `[internal/cli/transcribe.go:1-38]()`

## Supported File Formats and Models

### Audio/Video Formats

The transcription system supports seven media file formats as defined in the `allowedAudioExtensions` map `[internal/plugins/ai/openai/openai_audio.go:38-46]()`:

| Extension | Format Type | Description |
|-----------|-------------|-------------|
| `.mp3` | Audio | MP3 audio files |
| `.mp4` | Video | MP4 video files (audio track extracted) |
| `.mpeg` | Video | MPEG video files |
| `.mpga` | Audio | MPEG audio files |
| `.m4a` | Audio | M4A audio files |
| `.wav` | Audio | WAV audio files |
| `.webm` | Video | WebM video files |

File extension validation occurs in `TranscribeFile()` via a check against this map `[internal/plugins/ai/openai/openai_audio.go:59-62]()`.

Sources: `[internal/plugins/ai/openai/openai_audio.go:38-46]()`, `[internal/plugins/ai/openai/openai_audio.go:59-62]()`

### Transcription Models

Three specific OpenAI models are supported for transcription, defined in the `AllowedTranscriptionModels` slice `[internal/plugins/ai/openai/openai_audio.go:32-36]()`. These are also explicitly listed in the CLI listing utility via `listTranscriptionModels()` `[internal/cli/listing.go:114-131]()`:

| Model | OpenAI Constant | Use Case |
|-------|-----------------|----------|
| `whisper-1` | `openai.AudioModelWhisper1` | General-purpose high-performance transcription |
| `gpt-4o-mini-transcribe` | `openai.AudioModelGPT4oMiniTranscribe` | Fast, cost-effective transcription |
| `gpt-4o-transcribe` | `openai.AudioModelGPT4oTranscribe` | Highest quality multimodal transcription |

The `TranscribeFile()` function validates the model parameter using `slices.Contains()` `[internal/plugins/ai/openai/openai_audio.go:55-57]()`. Available models can be listed via the CLI using `handleListingCommands()` which triggers `listTranscriptionModels()` `[internal/cli/listing.go:106-111]()`.

Sources: `[internal/plugins/ai/openai/openai_audio.go:32-36]()`, `[internal/plugins/ai/openai/openai_audio.go:55-57]()`, `[internal/cli/listing.go:106-131]()`

## CLI Flags and Usage

### Transcription Flags

The CLI configuration supports specific flags for managing transcription and media processing:
- `--transcribe-file`: Path to the audio or video file to transcribe.
- `--transcribe-model`: Model to use (e.g., `whisper-1`).
- `--split-media-file`: Enable automatic splitting of files > 25MB using `ffmpeg`.
- `--list-transcription-models`: List all available transcription models `[internal/cli/listing.go:106-109]()`.

### Transcription Handling Logic

The transcription process is invoked when the `--transcribe-file` flag is provided, routing through `internal/cli` command handlers (`handleTranscription()`) to invoke `TranscribeFile()` on the active AI vendor client `[internal/cli/transcribe.go:34-35]()`. The `handleTranscription` function first identifies the vendor (defaulting to "OpenAI" if not specified), retrieves the vendor plugin from the `PluginRegistry`, and then asserts that the vendor implements the `transcriber` interface `[internal/cli/transcribe.go:17-29]()`.

Sources: `[internal/cli/transcribe.go:16-38]()`, `[internal/cli/listing.go:106-109]()`, `[internal/plugins/ai/openai/openai_audio.go:50-53]()`

## File Size Constraints and Splitting

### Size Limit

OpenAI's Audio API enforces a **25MB maximum file size** for transcription uploads, defined as the `MaxAudioFileSize` constant `[internal/plugins/ai/openai/openai_audio.go:29]()`:

```go
const MaxAudioFileSize int64 = 25 * 1024 * 1024
```

Sources: `[internal/plugins/ai/openai/openai_audio.go:29]()`

### Automatic Splitting with ffmpeg

If the `split` boolean is true and a file exceeds the limit, `splitAudioFile()` is called `[internal/plugins/ai/openai/openai_audio.go:71-79]()`.

Diagram: File Size Detection and Splitting Flow (`TranscribeFile` to `splitAudioFile`)
```mermaid
flowchart TD
    Start["TranscribeFile"] --> CheckSize["os.Stat"]
    CheckSize --> CompareSize{"info.Size() > MaxAudioFileSize"}
    CompareSize -->|No| SingleFile["ProcessSingleFile"]
    CompareSize -->|Yes| CheckSplit{"split flag enabled"}
    CheckSplit -->|No| Error["ReturnSizeError"]
    CheckSplit -->|Yes| Split["splitAudioFile"]
    Split --> CreateTemp["os.MkdirTemp"]
    CreateTemp --> InitialSegment["segmentTime = 600s"]
    InitialSegment --> RunFFmpeg["exec.Command ffmpeg"]
    RunFFmpeg --> CheckChunks{"All chunks < MaxAudioFileSize"}
    CheckChunks -->|No| HalveTime["segmentTime /= 2"]
    HalveTime --> RemoveFiles["os.Remove oversized"]
    RemoveFiles --> CheckMinTime{"segmentTime <= 1"}
    CheckMinTime -->|Yes| SplitError["ReturnSplitError"]
    CheckMinTime -->|No| RunFFmpeg
    CheckChunks -->|Yes| ChunkList["ReturnFilesList"]
    ChunkList --> Concurrent["ConcurrentTranscriptionLoop"]
    SingleFile --> Transcribe["OpenAIAPIRequest"]
    Concurrent --> Success["ResultAssembly"]
    Transcribe --> Success
    Error --> End["End"]
    SplitError --> End
    Success --> End
```
Sources: `[internal/plugins/ai/openai/openai_audio.go:29]()`, `[internal/plugins/ai/openai/openai_audio.go:50-83]()`, `[internal/plugins/ai/openai/openai_audio.go:140-189]()`

### Adaptive Splitting Algorithm

The `splitAudioFile()` function implements an adaptive strategy to ensure chunks are small enough for the API `[internal/plugins/ai/openai/openai_audio.go:140-189]()`:
1. **ffmpeg availability check**: Uses `exec.LookPath("ffmpeg")` to verify installation `[internal/plugins/ai/openai/openai_audio.go:141-143]()`.
2. **Adaptive segmentation**: Initializes `segmentTime` to 600 seconds `[internal/plugins/ai/openai/openai_audio.go:151]()`.
3. **Iterative refinement**: If any resulting chunk exceeds `MaxAudioFileSize`, it deletes the chunks, halves the `segmentTime`, and retries `[internal/plugins/ai/openai/openai_audio.go:181-188]()`.
4. **Safety check**: Returns an error if `segmentTime` drops to 1 second without reaching target size `[internal/plugins/ai/openai/openai_audio.go:184-186]()`.

Sources: `[internal/plugins/ai/openai/openai_audio.go:140-189]()`

## Concurrent Processing Architecture

When a file is split into multiple chunks, Fabric processes them concurrently using goroutines to minimize total transcription time `[internal/plugins/ai/openai/openai_audio.go:84-114]()`.

Diagram: Concurrent Chunk Transcription Architecture (`Client` and `transcriptionResult`)
```mermaid
graph TB
    subgraph MainThreadClient ["Main Thread Client"]
        Files["files []string slice"]
        ResultsChan["resultsChan chan transcriptionResult"]
        WaitGroup["sync.WaitGroup synchronization"]
        Sort["sort.Slice by index ordering"]
        Assemble["strings.Builder join results"]
    end
    
    subgraph GoroutinePool ["Goroutine Pool Execution"]
        G1["GoRoutine index 0"]
        G2["GoRoutine index 1"]
        GN["GoRoutine index N"]
    end
    
    subgraph OpenAIAPI ["OpenAI API Endpoint"]
        API["ApiClient.Audio.Transcriptions.New request"]
    end
    
    Files --> WaitGroup
    WaitGroup --> G1
    WaitGroup --> G2
    WaitGroup --> GN
    
    G1 --> API
    G2 --> API
    GN --> API
    
    API --> ResultsChan
    ResultsChan --> Sort
    Sort --> Assemble
```
Sources: `[internal/plugins/ai/openai/openai_audio.go:84-137]()`

### Result Assembly

Each goroutine sends a `transcriptionResult` struct containing the original chunk index and the transcribed text to `resultsChan` `[internal/plugins/ai/openai/openai_audio.go:22-26]`, `[internal/plugins/ai/openai/openai_audio.go:109]()`. After all goroutines complete via `wg.Wait()`, the results are collected and sorted by `index` to ensure the final text is in the correct chronological order `[internal/plugins/ai/openai/openai_audio.go:124-126]()`.

Sources: `[internal/plugins/ai/openai/openai_audio.go:22-26]()`, `[internal/plugins/ai/openai/openai_audio.go:84-137]()`

## Implementation Details

### OpenAI Client Integration

The `Client` struct in the `openai` plugin implements file transcription methods `[internal/plugins/ai/openai/openai_audio.go:50]()`. 

Diagram: Transcription Code Entity Relationships
```mermaid
classDiagram
    class Client {
        +ApiClient *openai.Client
        +TranscribeFile(ctx, filePath, model, split) string
    }
    
    class transcriber {
        <<interface>>
        +TranscribeFile(ctx, filePath, model, split) string
    }

    class transcriptionResult {
        +index int
        +text string
        +err error
    }

    class CLI_Listing {
        <<module>>
        +listTranscriptionModels()
    }

    class CLI_Transcribe {
        <<module>>
        +handleTranscription()
    }
    
    transcriber <|.. Client : implements
    CLI_Listing ..> listTranscriptionModels : calls
    CLI_Transcribe --> transcriber : invokes
    Client ..> transcriptionResult : creates
    Client ..> splitAudioFile : calls
```
Sources: `[internal/plugins/ai/openai/openai_audio.go:50]()`, `[internal/cli/listing.go:114-131]()`, `[internal/cli/transcribe.go:12-38]()`

### Resource Management

- **Temporary Files**: `splitAudioFile()` creates a temporary directory using `os.MkdirTemp()` `[internal/plugins/ai/openai/openai_audio.go:146-148]()`. A cleanup function is returned and deferred in the caller to ensure `os.RemoveAll(dir)` is executed `[internal/plugins/ai/openai/openai_audio.go:79]`, `[internal/plugins/ai/openai/openai_audio.go:149]()`.
- **File Handles**: Each chunk is opened via `os.Open()` within its respective goroutine and closed via `defer chunk.Close()` `[internal/plugins/ai/openai/openai_audio.go:93-98]()`.
- **Context Handling**: Supports `context.Context` for cancellation and timeout propagation to the OpenAI API `[internal/plugins/ai/openai/openai_audio.go:50-53]`, `[internal/plugins/ai/openai/openai_audio.go:104]()`.

Sources: `[internal/plugins/ai/openai/openai_audio.go:50-149]()`

### Error Handling and Logging

The system provides detailed feedback for common failure modes:
- **ffmpeg missing**: Explicitly checks if `ffmpeg` is in the system PATH via `exec.LookPath()` and returns a localized error message `[internal/plugins/ai/openai/openai_audio.go:141-143]()`.
- **Model Validation**: Ensures the requested model is within `AllowedTranscriptionModels` `[internal/plugins/ai/openai/openai_audio.go:55-57]()`.
- **Logging**: Uses the internal logger (`debuglog.Log()`) to notify users when splitting or transcribing specific parts `[internal/plugins/ai/openai/openai_audio.go:75]`, `[internal/plugins/ai/openai/openai_audio.go:91]()`.

Sources: `[internal/plugins/ai/openai/openai_audio.go:50-189]()`, `[internal/cli/listing.go:106-131]()`

---

# Page: Spotify Integration

# Spotify Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/tools/spotify/spotify.go](internal/tools/spotify/spotify.go)

</details>



This page documents Fabric's Spotify integration for podcast and episode metadata retrieval using the OAuth2 Client Credentials flow.

---

## Overview

Fabric's Spotify integration provides metadata extraction capabilities for Spotify podcasts and episodes. The integration is invoked via the CLI flag `--spotify` and offers the following core features:

- **Extracts Show Metadata**: Retrieves podcast show information including title, description, publisher, and total episode count.
- **Extracts Episode Metadata**: Fetches individual episode details including title, description, duration, and release date.
- **Supports Chat Pipeline**: Metadata can be passed directly to AI models as context when combined with chat requests.
- **URL-Based Access**: Works with standard Spotify web URLs for shows and episodes using regex pattern matching.

**Note**: The Spotify Web API does **not** provide access to podcast transcripts. For transcript functionality, users should use Fabric's `--transcribe-file` feature with audio obtained from other sources [internal/tools/spotify/spotify.go:8-10]().

Sources: `[internal/tools/spotify/spotify.go:1-11]`, `[internal/tools/spotify/spotify.go:35-38]`, `[internal/tools/spotify/spotify.go:187-197]`, `[internal/tools/spotify/spotify.go:199-212]()`

---

## Architecture and Plugin Integration

Spotify is implemented in the `internal/tools/spotify` package. It extends `plugins.PluginBase` to handle setup questions and environment variable management [internal/tools/spotify/spotify.go:46-50]().

### Plugin Structure

```mermaid
flowchart TD
    subgraph Code_Entity_Space
        SpotifyStruct["Spotify"]
        NewSpotify["NewSpotify()"]
        InitClient["initClient()"]
        Refresh["refreshAccessToken()"]
        DoReq["doRequest()"]
        RegexS["showPatternRegex"]
        RegexE["episodePatternRegex"]
    end

    subgraph Natural_Language_Space
        UserIntent["Fetch Podcast Info"]
        SpotifyURL["Spotify URL"]
    end

    UserIntent --> NewSpotify
    NewSpotify --> SpotifyStruct
    SpotifyURL --> RegexS
    SpotifyURL --> RegexE
    RegexS --> GetID["GetShowOrEpisodeId"]
    RegexE --> GetID
    GetID --> DoReq
    DoReq --> InitClient
    InitClient --> Refresh
```
Sources: `[internal/tools/spotify/spotify.go:35-38]`, `[internal/tools/spotify/spotify.go:40-56]`, `[internal/tools/spotify/spotify.go:59-69]`, `[internal/tools/spotify/spotify.go:71-84]`, `[internal/tools/spotify/spotify.go:86-131]`, `[internal/tools/spotify/spotify.go:134-166]`, `[internal/tools/spotify/spotify.go:168-184]()`

### Key Components

The `Spotify` struct manages the client state, token caching, and API authentication [internal/tools/spotify/spotify.go:59-68]().

| Component | Purpose |
|-----------|---------|
| `NewSpotify()` | Constructor that initializes the plugin with i18n labels and setup questions [internal/tools/spotify/spotify.go:40-56]() |
| `initClient()` | Ensures the HTTP client is ready and checks if the token needs refreshing [internal/tools/spotify/spotify.go:71-84]() |
| `doRequest()` | Performs authenticated GET/POST requests to `apiBaseURL` [internal/tools/spotify/spotify.go:32](), [internal/tools/spotify/spotify.go:134-166]() |
| `GetShowOrEpisodeId()` | Uses regex to extract unique IDs from Spotify URLs [internal/tools/spotify/spotify.go:168-184]() |

Sources: `[internal/tools/spotify/spotify.go:31-33]`, `[internal/tools/spotify/spotify.go:40-56]`, `[internal/tools/spotify/spotify.go:59-84]`, `[internal/tools/spotify/spotify.go:134-184]()`

---

## OAuth2 Authentication Flow

The integration uses the **OAuth2 Client Credentials flow**, which is a machine-to-machine flow requiring a `Client ID` and `Client Secret`.

### Authentication Sequence

```mermaid
sequenceDiagram
    participant S as "Spotify"
    participant API as "accounts.spotify.com/api/token"

    S->>S: "initClient()"
    Note over S: "Check tokenExpiry via sync.RWMutex"
    
    alt "Token Expired or Empty"
        S->>API: "POST /api/token"
        Note right of S: "Basic Auth: base64(ID:Secret)"
        API-->>S: "200 OK"
        S->>S: "Update accessToken & tokenExpiry"
    end

    S->>S: "doRequest()"
    Note over S: "Add Header Authorization: Bearer"
```

Sources: `[internal/tools/spotify/spotify.go:71-84]`, `[internal/tools/spotify/spotify.go:86-131]`, `[internal/tools/spotify/spotify.go:147-149]()`

---

## Data Structures and URL Resolution

The integration maps Spotify API responses to internal Go structs for structured access [internal/tools/spotify/spotify.go:187-212]().

### Metadata Resolution Flow

```mermaid
flowchart TD
    subgraph Code_Entity_Space
        GetID["GetShowOrEpisodeId()"]
        DoReq["doRequest()"]
        ShowMeta["ShowMetadata"]
        EpMeta["EpisodeMetadata"]
    end

    subgraph Natural_Language_Space
        InputURL["Raw Spotify Podcast URL"]
        ParsedOutput["Structured Metadata JSON"]
    end

    InputURL --> GetID
    GetID --> DoReq
    DoReq --> ShowMeta
    DoReq --> EpMeta
    ShowMeta --> ParsedOutput
    EpMeta --> ParsedOutput
```
Sources: `[internal/tools/spotify/spotify.go:134-166]`, `[internal/tools/spotify/spotify.go:168-184]`, `[internal/tools/spotify/spotify.go:186-212]()`

### Show and Episode Metadata Structs

| Struct | Key Fields |
|--------|------------|
| `ShowMetadata` | `Id`, `Name`, `Publisher`, `TotalEpisodes`, `Languages`, `ExternalURL` [internal/tools/spotify/spotify.go:187-197]() |
| `EpisodeMetadata` | `Id`, `Name`, `Description`, `DurationMinutes`, `ReleaseDate`, `Language` [internal/tools/spotify/spotify.go:199-212]() |

Sources: `[internal/tools/spotify/spotify.go:186-212]()`

---

## Configuration and Setup

Spotify integration is optional and requires credentials from a Spotify Developer Account [internal/tools/spotify/spotify.go:3-6]().

### Setup Process
When running `fabric --setup`, the `NewSpotify` function registers two questions to populate the environment [internal/tools/spotify/spotify.go:40-56]():
1. **Client ID**: Stored via `AddSetupQuestionWithEnvName("Client ID", ...)` [internal/tools/spotify/spotify.go:52]()
2. **Client Secret**: Stored via `AddSetupQuestionWithEnvName("Client Secret", ...)` [internal/tools/spotify/spotify.go:53]()

The environment variables are prefixed using the standard Fabric plugin prefixing logic [internal/tools/spotify/spotify.go:49](). Localization for these prompts is handled via `internal/i18n` [internal/tools/spotify/spotify.go:47-48]().

Sources: `[internal/tools/spotify/spotify.go:26-26]`, `[internal/tools/spotify/spotify.go:40-56]()`

---

## Implementation Details

### Thread Safety
The client uses a `sync.RWMutex` (`tokenMutex`) to protect the `accessToken` and `tokenExpiry` fields, ensuring safe concurrent access when multiple requests are made simultaneously [internal/tools/spotify/spotify.go:64-66]().

### URL Parsing
The system uses two pre-compiled regular expressions to identify content types [internal/tools/spotify/spotify.go:35-38]():
- `showPatternRegex`: `spotify.com/show/([a-zA-Z0-9]+)` [internal/tools/spotify/spotify.go:36]()
- `episodePatternRegex`: `spotify.com/episode/([a-zA-Z0-9]+)` [internal/tools/spotify/spotify.go:37]()

### Request Handling
All API calls are routed through `doRequest`, which automatically handles [internal/tools/spotify/spotify.go:134-166]():
1. Token initialization/refresh [internal/tools/spotify/spotify.go:136]()
2. Base URL concatenation (`apiBaseURL` is `https://api.spotify.com/v1`) [internal/tools/spotify/spotify.go:32](), [internal/tools/spotify/spotify.go:140]()
3. Bearer token authorization header injection [internal/tools/spotify/spotify.go:146-148]()
4. Error status code checking and body reading [internal/tools/spotify/spotify.go:156-163]()

Sources: `[internal/tools/spotify/spotify.go:32-32]`, `[internal/tools/spotify/spotify.go:36-37]`, `[internal/tools/spotify/spotify.go:65-67]`, `[internal/tools/spotify/spotify.go:76-79]`, `[internal/tools/spotify/spotify.go:125-129]`, `[internal/tools/spotify/spotify.go:134-166]()`

---

# Page: Storage and Data Management

# Storage and Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/plugins/db/fsdb/db.go](internal/plugins/db/fsdb/db.go)
- [internal/plugins/db/fsdb/db_test.go](internal/plugins/db/fsdb/db_test.go)
- [internal/plugins/db/fsdb/storage.go](internal/plugins/db/fsdb/storage.go)

</details>



Fabric utilizes a file-system based storage architecture to manage its core data entities: **Patterns**, **Sessions**, and **Contexts**. This design prioritizes transparency and portability, allowing users to manage their AI augmentation data using standard file-system tools while providing a robust programmatic API through the `fsdb` package.

As a parent page, this section provides a high-level overview of the storage design philosophy, data flow, and core entities. For deep technical details, refer to the child pages:
- **[Storage Architecture Overview](#6.1)**
- **[File System Database](#6.2)**
- **[Pattern Storage and Discovery](#6.3)**

---

## Storage Design Philosophy

The storage layer is built around the `fsdb` (File System Database) package (`internal/plugins/db/fsdb/db.go`). Instead of a relational database, Fabric treats the directory structure as the primary source of truth. Each data type is managed by a specific entity (`PatternsEntity`, `SessionsEntity`, `ContextsEntity`) that coordinates CRUD operations and filesystem interactions [internal/plugins/db/fsdb/db.go:22-33](). The `StorageEntity` struct [internal/plugins/db/fsdb/storage.go:18-23]() provides foundational methods for file system operations like `GetNames` [internal/plugins/db/fsdb/storage.go:70-103](), `Save` [internal/plugins/db/fsdb/storage.go:140-160](), and `Load` [internal/plugins/db/fsdb/storage.go:162-171]().

### Core Data Entities

| Entity | Role | Code Symbol |
| :--- | :--- | :--- |
| **Patterns** | System and custom prompts used to guide AI behavior, supporting template variables and extensions. | `PatternsEntity` [internal/plugins/db/fsdb/db.go:22-27]() |
| **Sessions** | Persistent chat histories that allow for multi-turn conversations. | `SessionsEntity` [internal/plugins/db/fsdb/db.go:29-30]() |
| **Contexts** | Reusable blocks of information provided to the AI to ground its responses. | `ContextsEntity` [internal/plugins/db/fsdb/db.go:32-33]() |

Sources: [internal/plugins/db/fsdb/db.go:22-33](), [internal/plugins/db/fsdb/storage.go:18-23](), [internal/plugins/db/fsdb/storage.go:70-103](), [internal/plugins/db/fsdb/storage.go:140-171]()

---

## Data Flow and API Layer

Fabric exposes its storage through a unified API consumed by both the CLI and the REST API server. The `fsdb.Db` struct [internal/plugins/db/fsdb/db.go:38-48]() acts as the central access point, holding references to `Patterns`, `Sessions`, and `Contexts` entities. The `Configure` method [internal/plugins/db/fsdb/db.go:50-91]() initializes directories and sets appropriate file permissions to ensure data privacy [internal/plugins/db/fsdb/db.go:81-88]().

Diagram: Storage Initialization and Configuration
```mermaid
graph TD
    UserInvocation[""User Invocation""] --> NewDbFunc[""fsdb.NewDb(dir string)""]
    NewDbFunc --> DbStruct[""fsdb.Db""]
    DbStruct -- ""Manages"" --> PatternsRef[""fsdb.PatternsEntity""]
    DbStruct -- ""Manages"" --> SessionsRef[""fsdb.SessionsEntity""]
    DbStruct -- ""Manages"" --> ContextsRef[""fsdb.ContextsEntity""]
    ConfigCall[""db.Configure()""] --> MkdirOp[""os.MkdirAll(o.Dir, 0700)""]
    ConfigCall --> LoadEnv[""db.LoadEnvFile()""]
    ConfigCall --> PatConfig[""db.Patterns.Configure()""]
    ConfigCall --> SessConfig[""db.Sessions.Configure()""]
    ConfigCall --> ContConfig[""db.Contexts.Configure()""]
    ConfigCall --> SessPrivate[""db.Sessions.MakePrivate()""]
    ConfigCall --> ContPrivate[""db.Contexts.MakePrivate()""]
```
Sources: [internal/plugins/db/fsdb/db.go:16-36](), [internal/plugins/db/fsdb/db.go:50-91]()

For details on the database API layer, see **[Storage Architecture Overview](#6.1)**.

---

## Pattern Management

Patterns are a core entity in Fabric's storage system. They are managed by the `PatternsEntity` [internal/plugins/db/fsdb/db.go:22-27](), which handles their storage, retrieval, and organization. Patterns can be stored in a system-wide directory or a user-defined custom directory specified by the `CUSTOM_PATTERNS_DIRECTORY` environment variable [internal/plugins/db/fsdb/db.go:59-67](). The `StorageEntity` methods like `GetNames` [internal/plugins/db/fsdb/storage.go:70-103]() are used to discover available patterns.

Diagram: Pattern Storage Hierarchy
```mermaid
graph TD
    FabricDataDir[""Fabric Data Directory""] --> PatternsDir[""patterns/""]
    PatternsDir --> PatternItem1[""pattern_name_1/""]
    PatternsDir --> PatternItem2[""pattern_name_2/""]
    subgraph Custom Patterns
        CustomEnv[""CUSTOM_PATTERNS_DIRECTORY""] --> CustomPatternDir[""/path/to/my_custom_patterns/""]
        CustomPatternDir --> SystemFile[""my_pattern_name/system.md""]
    end
    PatternItem1 --> SystemMD1[""system.md""]
    PatternItem1 --> ExampleMD1[""example.md""]
    PatternItem2 --> SystemMD2[""system.md""]
```
Sources: [internal/plugins/db/fsdb/db.go:22-27](), [internal/plugins/db/fsdb/db.go:59-67](), [internal/plugins/db/fsdb/storage.go:70-103]()

For detailed documentation on how patterns are organized and discovered, see **[Pattern Storage and Discovery](#6.3)**.

---

## Session and Context Management

Sessions and Contexts are managed by `SessionsEntity` [internal/plugins/db/fsdb/db.go:29-30]() and `ContextsEntity` [internal/plugins/db/fsdb/db.go:32-33]() respectively. These entities leverage the underlying `StorageEntity` [internal/plugins/db/fsdb/storage.go:18-23]() to perform file-based operations. Crucially, session and context data, which can contain private text, are stored with strict file permissions (`0700` for directories, `0600` for files) to ensure user privacy. The `MakePrivate` method [internal/plugins/db/fsdb/storage.go:39-56]() is called during configuration to enforce these permissions [internal/plugins/db/fsdb/db.go:81-88]().

Sources: [internal/plugins/db/fsdb/db.go:29-33](), [internal/plugins/db/fsdb/db.go:81-88](), [internal/plugins/db/fsdb/storage.go:18-23](), [internal/plugins/db/fsdb/storage.go:39-56]()

For more information on the file-system implementation details, see **[File System Database](#6.2)**.

---

**Child Pages:**
* [Storage Architecture Overview](#6.1) — Explain the overall storage design philosophy, the db.go API layer, and how the fsdb package provides file-system backed persistence.
* [File System Database](#6.2) — Document the file-system based storage approach (fsdb) for patterns, sessions, and contexts, including the db.go API layer.
* [Pattern Storage and Discovery](#6.3) — Explain how patterns are stored, organized, and discovered in the file system, including the custom patterns directory.

---

# Page: Storage Architecture Overview

# Storage Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/plugins/db/fsdb/db.go](internal/plugins/db/fsdb/db.go)
- [internal/plugins/db/fsdb/db_test.go](internal/plugins/db/fsdb/db_test.go)
- [internal/plugins/db/fsdb/storage.go](internal/plugins/db/fsdb/storage.go)

</details>



## Purpose and Scope

This page explains Fabric's file-system-backed storage architecture (`fsdb` package). It covers the core design philosophy ("File-System as Database"), the underlying storage API layer (`StorageEntity`, `PatternsEntity`), and how persistence is managed for patterns, sessions, and contexts without relying on external database engines.

Sources: [internal/plugins/db/fsdb/db.go:22-27](), [internal/plugins/db/fsdb/storage.go:14-23]()

---

## Philosophy and Design

The core philosophy of Fabric's storage is **File-System as Database**. This approach ensures that:
1.  **Transparency**: Users can read, modify, and inspect patterns, sessions, and configurations directly using any standard text editor or CLI tool.
2.  **Portability**: Moving Fabric data between machines or environments is as simple as copying the configuration directory (`~/.config/fabric`).
3.  **Customization**: Users can override default system patterns by placing customized files in a dedicated custom directory (`CustomPatternsDir`).
4.  **Security**: Rigorous path traversal guards (`ValidateStorageName`) prevent access to unauthorized directories when resolving names by checking for `..` sequences, path separators, and reserved names [internal/plugins/db/fsdb/storage.go:201-227]().

Sources: [internal/plugins/db/fsdb/db.go:50-68](), [internal/plugins/db/fsdb/storage.go:201-227]()

---

## The Storage API Layer

The storage logic is abstracted through a common API layer in the `fsdb` package. Application logic interacts with persistence entities that wrap a base `StorageEntity` struct [internal/plugins/db/fsdb/storage.go:14-23]().

### Key Data Structures and Entities

| Struct Name | Code Location | Description |
| :--- | :--- | :--- |
| `StorageEntity` | [internal/plugins/db/fsdb/storage.go:14-23]() | Base filesystem-backed implementation encapsulating `Label`, `Dir`, `ItemIsDir`, and `FileExtension`. |
| `Db` | [internal/plugins/db/fsdb/db.go:38-48]() | The main database struct, holding references to `PatternsEntity`, `SessionsEntity`, and `ContextsEntity`. |
| `PatternsEntity` | [internal/plugins/db/fsdb/db.go:22-27]() | Manages pattern storage, custom directory fallbacks, file path parsing, and variable injection. |
| `SessionsEntity` | [internal/plugins/db/fsdb/db.go:29-31]() | Manages session storage. |
| `ContextsEntity` | [internal/plugins/db/fsdb/db.go:32-34]() | Manages context storage. |

Sources: [internal/plugins/db/fsdb/db.go:22-34](), [internal/plugins/db/fsdb/db.go:38-48](), [internal/plugins/db/fsdb/storage.go:14-23]()

---

## `fsdb` Package: File-System Persistence

The `fsdb` package implements storage interfaces by mapping logical entities to directory structures on disk.

### `StorageEntity` Core Methods

The `StorageEntity` type exposes standard CRUD and utility operations [internal/plugins/db/fsdb/storage.go:14-23]():
*   `Configure()`: Ensures the target directory exists via `os.MkdirAll` with secure permissions [internal/plugins/db/fsdb/storage.go:25-32]().
*   `MakePrivate()`: Removes group and other permission bits from the storage folder and its files, ensuring privacy [internal/plugins/db/fsdb/storage.go:39-56]().
*   `GetNames()`: Lists items within the directory, handling symlinks and file extensions [internal/plugins/db/fsdb/storage.go:70-103]().
*   `Delete(name string)`: Removes items recursively via `os.RemoveAll` [internal/plugins/db/fsdb/storage.go:105-114]().
*   `Exists(name string)`: Verifies item existence on disk [internal/plugins/db/fsdb/storage.go:116-124]().
*   `Rename(oldName, newName string)`: Renames storage entries [internal/plugins/db/fsdb/storage.go:126-138]().
*   `Save(name string, content []byte)`: Writes raw bytes to storage securely using `writeFileAtomic` [internal/plugins/db/fsdb/storage.go:140-160]().
*   `Load(name string)`: Reads raw bytes from storage [internal/plugins/db/fsdb/storage.go:162-171]().
*   `ListNames(shellCompleteList bool)`: Prints the names of stored items, optionally for shell completion [internal/plugins/db/fsdb/storage.go:173-190]().

Sources: [internal/plugins/db/fsdb/storage.go:14-190]()

### Diagram: Storage Entity Operations and Code Entity Space

Title: Storage Entity Operations and Code Entity Space
```mermaid
graph TD
    CallerRequest["Caller Request"] --> ValidateStorageName["fsdb.ValidateStorageName(name)"]
    ValidateStorageName -- "Invalid" --> InvalidError["*fsdb.InvalidStorageNameError"]
    ValidateStorageName -- "Valid" --> StorageEntity["fsdb.StorageEntity Method"]
    StorageEntity --> GetNames["fsdb.StorageEntity.GetNames()"]
    StorageEntity --> Save["fsdb.StorageEntity.Save()"]
    StorageEntity --> Load["fsdb.StorageEntity.Load()"]
    StorageEntity --> Delete["fsdb.StorageEntity.Delete()"]
    Save --> WriteFileAtomic["fsdb.writeFileAtomic()"]
    Load --> ReadFile["os.ReadFile()"]
    Delete --> RemoveAll["os.RemoveAll()"]
```
Sources: [internal/plugins/db/fsdb/storage.go:70-171](), [internal/plugins/db/fsdb/storage.go:201-227](), [internal/plugins/db/fsdb/db.go:177-200]()

---

## Pattern Storage and Loading Mechanics

The `PatternsEntity` structure extends storage capabilities specifically for AI prompt patterns [internal/plugins/db/fsdb/db.go:22-27]().

### Pattern Resolution Flow
When loading a pattern, the system evaluates whether the source string is a direct file path or a database name.

*   **File Paths**: If a pattern source starts with `\`, `/`, `~`, or `.`, the system resolves the absolute path and reads directly from the filesystem.
*   **Database Lookups**: Otherwise, it checks the `CustomPatternsDir` first (if configured), falling back to the main patterns directory `Dir`.

Sources: [internal/plugins/db/fsdb/db.go:50-68]()

### Diagram: Pattern Loading and Resolution Architecture

Title: Pattern Loading and Resolution Architecture
```mermaid
graph TD
    Call["fsdb.PatternsEntity.GetApplyVariables()"] --> LoadPat["fsdb.PatternsEntity.loadPattern(source)"]
    LoadPat --> CheckPath{"fsdb.LooksLikePatternFilePath(source)"}
    CheckPath -- "Yes" --> AbsPath["util.GetAbsolutePath(source)"]
    AbsPath --> GetFile["fsdb.PatternsEntity.getFromFile()"]
    CheckPath -- "No" --> GetDB["fsdb.PatternsEntity.getFromDB()"]
    GetDB --> CheckCustom{"CustomPatternsDir != ''?"}
    CheckCustom -- "Yes" --> ReadCustom["os.ReadFile(customPatternPath)"]
    CheckCustom -- "No" --> ReadMain["os.ReadFile(patternPath)"]
    GetFile --> ApplyVars["fsdb.PatternsEntity.applyVariables()"]
    ReadCustom --> ApplyVars
    ReadMain --> ApplyVars
```
Sources: [internal/plugins/db/fsdb/db.go:50-68]()

---

## Session and Context Management

The `fsdb` package manages user chat histories and persistence structures through filesystem mappings.

### Session and Context State and Filtering
`SessionsEntity` and `ContextsEntity` are initialized with `StorageEntity` instances pointing to their respective directories [internal/plugins/db/fsdb/db.go:29-34](). Upon configuration, these directories are created with `0700` permissions, and existing files within them are made private using `MakePrivate()` to ensure user data security [internal/plugins/db/fsdb/db.go:50-89]().

Sources: [internal/plugins/db/fsdb/db.go:29-34](), [internal/plugins/db/fsdb/db.go:50-89](), [internal/plugins/db/fsdb/storage.go:39-56]()

### Diagram: Session Lifecycle and Code Entity Space

Title: Session Lifecycle and Code Entity Space
```mermaid
graph TD
    SessionGet["fsdb.SessionsEntity.Load(name)"] --> CheckExists{"fsdb.SessionsEntity.Exists(name)"}
    CheckExists -- "Yes" --> LoadBytes["os.ReadFile(path)"]
    CheckExists -- "No" --> NewSession["Initialize Session Storage"]
    LoadBytes --> ParseJson["encoding/json.Unmarshal"]
    ParseJson --> SaveSession["fsdb.SessionsEntity.Save()"]
    SaveSession --> WriteFileAtomic["fsdb.writeFileAtomic()"]
```
Sources: [internal/plugins/db/fsdb/db.go:29-31](), [internal/plugins/db/fsdb/storage.go:116-124](), [internal/plugins/db/fsdb/storage.go:140-160](), [internal/plugins/db/fsdb/storage.go:162-171]()

---

## Environment Variable Management

The `fsdb` package also handles the persistence of environment variables in a `.env` file located within the Fabric data directory.

### `Db` Methods for Environment Variables
*   `EnvFilePath`: Stores the path to the `.env` file [internal/plugins/db/fsdb/db.go:20-20]().
*   `LoadEnvFile()`: Loads environment variables from the `.env` file into the process environment [internal/plugins/db/fsdb/db.go:93-98]().
*   `IsEnvFileExists()`: Checks if the `.env` file exists [internal/plugins/db/fsdb/db.go:100-104]().
*   `SaveEnv(content string)`: Atomically saves the provided content to the `.env` file with `0600` permissions [internal/plugins/db/fsdb/db.go:106-113]().
*   `ReadEnvFile()`: Reads the `.env` file and returns its contents as a map [internal/plugins/db/fsdb/db.go:115-124]().
*   `WithEnvLock(fn func() error)`: Executes a function with an exclusive file lock on `.env.lock` to prevent race conditions during updates [internal/plugins/db/fsdb/db.go:126-141]().
*   `UpdateEnvVars(updates map[string]string)`: Merges non-empty values into the `.env` file under a file lock, preserving existing variables [internal/plugins/db/fsdb/db.go:143-149]().
*   `ApplyEnvUpdates(updates map[string]string)`: Writes non-empty updates atomically to the `.env` file. This is called by `UpdateEnvVars` while holding the lock [internal/plugins/db/fsdb/db.go:151-167]().

The `writeFileAtomic` function is crucial for ensuring data integrity during file writes, preventing partial or corrupted files by writing to a temporary file and then renaming it [internal/plugins/db/fsdb/db.go:177-200]().

Sources: [internal/plugins/db/fsdb/db.go:20-20](), [internal/plugins/db/fsdb/db.go:93-167](), [internal/plugins/db/fsdb/db.go:177-200]()

### Diagram: Environment Variable Update Flow

Title: Environment Variable Update Flow
```mermaid
graph TD
    UpdateReq["Request to Update Env Vars"] --> UpdateEnvVars["fsdb.Db.UpdateEnvVars(updates)"]
    UpdateEnvVars --> WithEnvLock["fsdb.Db.WithEnvLock(fn)"]
    WithEnvLock --> AcquireLock["Acquire File Lock (.env.lock)"]
    AcquireLock --> ReadEnvFile["fsdb.Db.ReadEnvFile()"]
    ReadEnvFile --> MergeUpdates["Merge 'updates' into existing env map"]
    MergeUpdates --> WriteEnvFileAtomic["fsdb.writeEnvFileAtomic(path, env)"]
    WriteEnvFileAtomic --> WriteFileAtomic["fsdb.writeFileAtomic(path, content, perm)"]
    WriteFileAtomic --> ReleaseLock["Release File Lock"]
    ReleaseLock --> Success["Success"]
    AcquireLock -- "Error" --> Error["Error"]
```
Sources: [internal/plugins/db/fsdb/db.go:126-167](), [internal/plugins/db/fsdb/db.go:177-200]()

---

## Implementation Details: Security and Validation Policy

Storage validation rules ensure that names are safe and consistent across all operating systems. It explicitly rejects:
*   Empty names, `.`, and `..`.
*   Names containing directory separators `/`, `\`, or alternate data stream specifiers `:`.
*   Names ending with dots or spaces to prevent filesystem collision issues on Windows.
*   Windows reserved DOS device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1`-`COM9`, `LPT1`-`LPT9`) regardless of case or file extension suffixes [internal/plugins/db/fsdb/storage.go:219-225]().

HTTP handlers map `InvalidStorageNameError` to `400 Bad Request` responses, ensuring malformed or malicious storage identifiers do not bubble up as internal server errors [internal/plugins/db/fsdb/storage.go:204-215]().

Sources: [internal/plugins/db/fsdb/storage.go:204-215](), [internal/plugins/db/fsdb/storage.go:219-225]()

---

# Page: File System Database

# File System Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/rest-api.md](docs/rest-api.md)
- [internal/plugins/db/fsdb/db.go](internal/plugins/db/fsdb/db.go)
- [internal/plugins/db/fsdb/db_test.go](internal/plugins/db/fsdb/db_test.go)
- [internal/plugins/db/fsdb/storage.go](internal/plugins/db/fsdb/storage.go)
- [internal/server/auth.go](internal/server/auth.go)
- [internal/server/auth_limit_test.go](internal/server/auth_limit_test.go)
- [internal/server/chat.go](internal/server/chat.go)
- [internal/server/log_values_test.go](internal/server/log_values_test.go)
- [internal/server/ollama.go](internal/server/ollama.go)
- [internal/server/ollama_test.go](internal/server/ollama_test.go)
- [internal/server/patterns.go](internal/server/patterns.go)
- [internal/server/storage.go](internal/server/storage.go)

</details>



## Purpose and Scope

The File System Database (`fsdb`) is Fabric's lightweight, file-based persistence layer for storing patterns, sessions, contexts, and configuration data [internal/plugins/db/fsdb/db.go:38-48](), [internal/plugins/db/fsdb/storage.go:14-23](). Instead of relying on an external relational database engine, `fsdb` uses the local file system as its storage backend, organizing data in structured directories under `~/.config/fabric/`. This design guarantees that Fabric remains portable, human-readable, and completely self-contained.

This page documents the full technical implementation of the `fsdb` package, focusing on core storage primitives (`StorageEntity`), pattern management, session management (`SessionsEntity`, `Session`), input validation (`ValidateStorageName`), and configuration management via `.env` files [internal/plugins/db/fsdb/db.go:16-204](), [internal/plugins/db/fsdb/storage.go:14-23]().

Sources: [internal/plugins/db/fsdb/db.go:38-48](), [internal/plugins/db/fsdb/storage.go:14-23]()

---

## Architecture and Data Flow

The `fsdb` storage architecture relies on a base storage structure (`StorageEntity`) that provides generic filesystem CRUD operations, path resolution, and security guardrails [internal/plugins/db/fsdb/storage.go:14-23](). Specialized entities like `PatternsEntity` and `SessionsEntity` embed or extend these capabilities to parse template variables, handle custom pattern directories, and serialize structured chat histories.

### Natural Language Space to Code Entity Mapping

Title: "Natural Language to Code Entity Mapping"

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Patterns["Pattern Storage and Resolution"]
        NL_Sessions["Chat Session Persistence"]
        NL_Contexts["Context Storage"]
        NL_Config["Configuration (.env)"]
        NL_Validation["Path and Name Security"]
    end

    subgraph "Code_Entity_Space"
        DB["Db (internal/plugins/db/fsdb/db.go)"]
        PE["PatternsEntity (internal/plugins/db/fsdb/patterns.go)"]
        SE["SessionsEntity (internal/plugins/db/fsdb/sessions.go)"]
        CE["ContextsEntity (internal/plugins/db/fsdb/contexts.go)"]
        STE["StorageEntity (internal/plugins/db/fsdb/storage.go)"]
        Val["ValidateStorageName() (internal/plugins/db/fsdb/storage.go)"]
        LoadPat["loadPattern() / GetApplyVariables()"]
        LoadSess["Get() / Save()"]
        LoadCtx["Get() / Save()"]
        EnvOps["LoadEnvFile() / SaveEnv() / UpdateEnvVars()"]
    end

    NL_Patterns --> PE
    NL_Sessions --> SE
    NL_Contexts --> CE
    NL_Config --> DB
    NL_Validation --> Val
    
    DB --> PE
    DB --> SE
    DB --> CE
    PE -->|uses base| STE
    SE -->|uses base| STE
    CE -->|uses base| STE
    PE --> LoadPat
    SE --> LoadSess
    CE --> LoadCtx
    DB --> EnvOps
    PE -->|validates names via| Val
    SE -->|validates names via| Val
    CE -->|validates names via| Val
```

**Description:** High-level architectural mapping showing how abstract concepts translate into specific Go entities within the `fsdb` package.

Sources: [internal/plugins/db/fsdb/db.go:16-204](), [internal/plugins/db/fsdb/storage.go:14-23]()

---

## Core Components

### StorageEntity (`storage.go`)
The `StorageEntity` struct provides the foundational filesystem operations for all database entities [internal/plugins/db/fsdb/storage.go:14-23](). It handles directory initialization, absolute path resolution, and secure file I/O.

- **`Configure()`**: Ensures the base directory (`o.Dir`) exists on disk, creating private user directories with `0700` permissions recursively using `os.MkdirAll` [internal/plugins/db/fsdb/storage.go:25-32]().
- **`MakePrivate()`**: Iterates through the storage directory and its contents, tightening file permissions to `0600` for files and `0700` for directories (removing group and other write/execute bits) to ensure privacy. It skips symlinks [internal/plugins/db/fsdb/storage.go:39-67]().
- **`GetNames()`**: Scans the directory using absolute path resolution via `util.GetAbsolutePath`, filtering entries by whether they represent directories (`o.ItemIsDir`) or files with a specific extension (`o.FileExtension`). It correctly handles directory symlinks using `util.IsSymlinkToDir` [internal/plugins/db/fsdb/storage.go:70-103]().
- **`Delete()`**: Removes files or directories safely via `os.RemoveAll` [internal/plugins/db/fsdb/storage.go:105-114]().
- **`Exists()`**: Verifies disk presence without throwing errors on missing paths [internal/plugins/db/fsdb/storage.go:116-124]().
- **`Rename()`**: Relocates items using `os.Rename` [internal/plugins/db/fsdb/storage.go:126-138]().
- **`Save()` / `Load()`**: Persists and loads raw byte slices using atomic writes (`writeFileAtomic`) [internal/plugins/db/fsdb/storage.go:140-171]().

Sources: [internal/plugins/db/fsdb/storage.go:14-215]()

### Db (`db.go`)
The `Db` struct acts as the central entry point for all `fsdb` operations, holding references to `PatternsEntity`, `SessionsEntity`, and `ContextsEntity` [internal/plugins/db/fsdb/db.go:38-48](). It also manages the `.env` configuration file.

- **`NewDb(dir string)`**: Constructor that initializes the `Db` instance, setting up the base directory and creating instances of `PatternsEntity`, `SessionsEntity`, and `ContextsEntity` with their respective storage paths [internal/plugins/db/fsdb/db.go:16-36]().
- **`Configure()`**: Initializes all sub-entities (patterns, sessions, contexts) and loads the `.env` file [internal/plugins/db/fsdb/db.go:50-91](). Crucially, it calls `MakePrivate()` on `Sessions` and `Contexts` to ensure sensitive data is not world-readable [internal/plugins/db/fsdb/db.go:83-88]().
- **`LoadEnvFile()`**: Loads environment variables from the `.env` file using `godotenv.Load` [internal/plugins/db/fsdb/db.go:93-98]().
- **`IsEnvFileExists()`**: Checks if the `.env` file exists [internal/plugins/db/fsdb/db.go:100-104]().
- **`SaveEnv(content string)`**: Atomically writes content to the `.env` file with `0600` permissions, ensuring exclusive access via a file lock [internal/plugins/db/fsdb/db.go:106-113]().
- **`ReadEnvFile()`**: Reads and parses the `.env` file into a map [internal/plugins/db/fsdb/db.go:115-125]().
- **`WithEnvLock(fn func() error)`**: Provides a mechanism for safely performing operations on the `.env` file by acquiring an exclusive file lock (`.env.lock`) [internal/plugins/db/fsdb/db.go:127-141]().
- **`UpdateEnvVars(updates map[string]string)`**: Merges non-empty key-value pairs into the `.env` file, preserving existing entries and atomically writing the changes under an exclusive lock [internal/plugins/db/fsdb/db.go:143-149]().

Sources: [internal/plugins/db/fsdb/db.go:16-204]()

---

## Pattern Resolution and Variable Substitution

When a pattern is requested, `PatternsEntity` follows a precise execution path to resolve custom versus standard patterns and inject template variables.

Title: "Natural Language to Code Entity Space: Pattern Resolution and Variable Substitution"

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Resolve["Pattern Resolution & Variable Substitution"]
        NL_Custom["Custom Pattern Override Check"]
        NL_Template["Template Expansion"]
    end

    subgraph "Code_Entity_Space"
        Call["PatternsEntity.GetApplyVariables()"]
        CheckPath["LooksLikePatternFilePath()"]
        GetFile["getFromFile()"]
        GetDB["getFromDB()"]
        CheckCustom["CustomPatternsDir Check"]
        CheckMain["Dir Check"]
        ApplyVars["PatternsEntity.applyVariables()"]
        TemplateApp["template.ApplyTemplate()"]
    end

    NL_Resolve --> Call
    Call --> CheckPath
    CheckPath -->|true| GetFile
    CheckPath -->|false| GetDB
    GetDB --> CheckCustom
    CheckCustom -->|found| ReturnPat["Return *Pattern"]
    CheckCustom -->|not found| CheckMain
    CheckMain --> ReturnPat
    GetFile --> ReturnPat
    ReturnPat --> ApplyVars
    NL_Template --> ApplyVars
    ApplyVars --> TemplateApp
```

**Description:** Flowchart mapping natural language pattern resolution concepts to specific Go code entities within `PatternsEntity`.

Sources: [internal/plugins/db/fsdb/storage.go:14-23]()

---

## Session Lifecycle and Message Flow

The following sequence diagram illustrates how chat sessions are requested, validated, and loaded from the file system.

Title: "Session Loading Sequence"

```mermaid
sequenceDiagram
    participant CLI as "CLI / HTTP Handler"
    participant SE as "SessionsEntity"
    participant V as "ValidateStorageName()"
    participant S as "StorageEntity"

    CLI->>SE: Get(sessionName)
    SE->>V: ValidateStorageName(sessionName)
    V-->>SE: nil or InvalidStorageNameError
    SE->>S: Exists(sessionName)
    alt Exists
        S-->>SE: true
        SE->>S: Load(sessionName)
        S-->>SE: Messages Payload
    else Does Not Exist
        S-->>SE: false
        Note over SE: Initializes new empty Session
    end
    SE-->>CLI: Session Object
```

**Description:** Sequence of operations executed when loading or initializing a chat session through `SessionsEntity` [internal/plugins/db/fsdb/storage.go:81-136]().

Sources: [internal/plugins/db/fsdb/storage.go:81-136]()

---

## Summary of File System Structure

The following table summarizes how `fsdb` organizes and interprets subdirectories under the configuration root (`~/.config/fabric/`):

| Path | Entity Type | Logic / Purpose |
| :--- | :--- | :--- |
| `patterns/` | Directory | Each sub-folder represents a pattern containing a `system.md` definition file. Checked against custom directories first if configured [internal/plugins/db/fsdb/db.go:22-27](). |
| `sessions/` | Files | JSON files storing serialized message sequences managed by `SessionsEntity` with `0600` permissions [internal/plugins/db/fsdb/db.go:29-31](). |
| `contexts/` | Files | Text snippets stored via `StorageEntity` for augmenting prompts with private permissions [internal/plugins/db/fsdb/db.go:32-34](). |
| `.env` | File | Stores environment variables and API keys, managed by `Db` with atomic writes and file locking [internal/plugins/db/fsdb/db.go:106-141](). |
| `unique_patterns.txt` | File | Stores a list of unique patterns, used for features like pattern history tracking [internal/plugins/db/fsdb/db.go:25](). |

Sources: [internal/plugins/db/fsdb/db.go:22-34](), [internal/plugins/db/fsdb/db.go:106-141]()

---

# Page: Pattern Storage and Discovery

# Pattern Storage and Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/plugins/db/fsdb/patterns.go](internal/plugins/db/fsdb/patterns.go)
- [internal/plugins/db/fsdb/patterns_test.go](internal/plugins/db/fsdb/patterns_test.go)

</details>



This page explains how Fabric stores, organizes, and discovers patterns within the file system. It covers the directory hierarchy, the Go-based pattern loading logic, the priority mechanisms that enable custom pattern support, and the synchronization workflows.

## Purpose and Scope

The pattern storage and discovery subsystem bridges abstract prompt names and file system paths to concrete, executable system prompts. This page details the implementation of `PatternsEntity`, explaining how patterns are discovered, prioritized, synchronized from upstream repositories, and processed with template variables.

Sources: [internal/plugins/db/fsdb/patterns.go:15-27]()

## Pattern Directory Structure

Fabric patterns are organized in a two-tier directory hierarchy where each pattern resides in its own folder containing a mandatory `system.md` file [internal/plugins/db/fsdb/patterns.go:137-145]().

### Directory Locations

Fabric initializes its configuration and database in the user's home directory.

| Location Type | Path | Purpose |
| :--- | :--- | :--- |
| **Main Patterns** | `~/.config/fabric/patterns/` | Primary storage for downloaded and default patterns [internal/plugins/db/fsdb/patterns.go:147-150](). |
| **Custom Patterns** | Defined in `CustomPatternsDir` | A separate directory for user-created patterns to prevent overwrites during updates [internal/plugins/db/fsdb/patterns.go:15-20](), [internal/plugins/db/fsdb/patterns.go:135-145](). |

Sources: [internal/plugins/db/fsdb/patterns.go:15-20](), [internal/plugins/db/fsdb/patterns.go:135-150]()

### Pattern File Components

A valid pattern directory must contain a `system.md` file.

| Component | File Name | Role in Code |
| :--- | :--- | :--- |
| **System Prompt** | `system.md` | The core AI instructions loaded by `loadPattern` [internal/plugins/db/fsdb/patterns.go:77-89](), [internal/plugins/db/fsdb/patterns.go:137-140](). |
| **Unique Patterns** | `unique_patterns.txt` | A registry of unique pattern names used for listing recent additions [internal/plugins/db/fsdb/patterns.go:17-20](), [internal/plugins/db/fsdb/patterns.go:183-188](). |

Sources: [internal/plugins/db/fsdb/patterns.go:15-20](), [internal/plugins/db/fsdb/patterns.go:77-89](), [internal/plugins/db/fsdb/patterns.go:137-140](), [internal/plugins/db/fsdb/patterns.go:183-188]()

## Pattern Loading and Discovery Logic

The `PatternsEntity` struct in the `fsdb` package manages the retrieval and discovery of patterns from the file system [internal/plugins/db/fsdb/patterns.go:15-27]().

### Pattern Retrieval Flow

When a user requests a pattern via the CLI or API, the system follows a specific resolution order, supporting both direct file paths and named database patterns.

Title: "Pattern Resolution Sequence"
```mermaid
sequenceDiagram
    participant CLI as "CLI"
    participant PE as "fsdb.PatternsEntity"
    participant FS as "os/file"

    CLI->>PE: "GetApplyVariables(source, variables, input)"
    PE->>PE: "loadPattern(source)"
    alt "LooksLikePatternFilePath(source)"
        PE->>FS: "getFromFile(absPath)"
    else "Database Name Lookup"
        PE->>PE: "getFromDB(name)"
        Note over PE: "1. Check CustomPatternsDir"
        Note over PE: "2. Fallback to Main Dir"
    end
    PE->>PE: "applyVariables(pattern, variables, input)"
    PE-->>CLI: "Return *Pattern"
```

Sources: [internal/plugins/db/fsdb/patterns.go:39-92](), [internal/plugins/db/fsdb/patterns.go:99-123](), [internal/plugins/db/fsdb/patterns.go:125-170]()

### Key Discovery Functions

*   `GetApplyVariables()`: Main entry point for loading a pattern and executing variable substitution [internal/plugins/db/fsdb/patterns.go:39-48]().
*   `loadPattern()`: Routes execution between file path resolution and database retrieval depending on `LooksLikePatternFilePath` [internal/plugins/db/fsdb/patterns.go:77-92]().
*   `getFromDB()`: Checks `CustomPatternsDir` first, then falls back to the main directory [internal/plugins/db/fsdb/patterns.go:125-170]().
*   `PrintLatestPatterns()`: Reads `UniquePatternsFilePath` to output recent entries [internal/plugins/db/fsdb/patterns.go:182-197]().
*   `PrintPattern()`: Prints the raw content of a pattern, checking custom patterns first [internal/plugins/db/fsdb/patterns.go:171-180]().

Sources: [internal/plugins/db/fsdb/patterns.go:39-48](), [internal/plugins/db/fsdb/patterns.go:77-92](), [internal/plugins/db/fsdb/patterns.go:125-170](), [internal/plugins/db/fsdb/patterns.go:171-180](), [internal/plugins/db/fsdb/patterns.go:182-197]()

## Custom Patterns and Priority

Fabric implements a priority system where custom patterns can override built-in ones.

### Priority Resolution
In `getFromDB`, the system checks `CustomPatternsDir` before checking the main database directory [internal/plugins/db/fsdb/patterns.go:135-145](). If a match is found, it bypasses the main path entirely.

### Variable and Template Processing
Patterns support dynamic variable substitution via the template package.

1.  **Input Protection**: `{{input}}` is temporarily swapped with `template.InputSentinel` during variable evaluation [internal/plugins/db/fsdb/patterns.go:102-106]().
2.  **Variable Application**: `applyVariables` executes `template.ApplyTemplate` [internal/plugins/db/fsdb/patterns.go:99-123]().
3.  **Automatic Input Insertion**: `applyInput` replaces the `{{input}}` placeholder with the provided input string [internal/plugins/db/fsdb/patterns.go:94-97]().

Sources: [internal/plugins/db/fsdb/patterns.go:94-123](), [internal/plugins/db/fsdb/patterns.go:135-145]()

## System Architecture Mapping

To map user intent to concrete executable logic, the following diagrams bridge Natural Language Space to Code Entity Space.

Title: "Natural Language Request to Code Execution Entity Mapping"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        NL_Select["UserSelectsPatternName"]
        NL_Custom["UserModifiesCustomPrompt"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        CE_PatternsEntity["internal/plugins/db/fsdb/patterns.go:PatternsEntity"]
        CE_GetApplyVariables["internal/plugins/db/fsdb/patterns.go:GetApplyVariables"]
        CE_LoadPattern["internal/plugins/db/fsdb/patterns.go:loadPattern"]
        CE_GetFromFile["internal/plugins/db/fsdb/patterns.go:getFromFile"]
        CE_GetFromDB["internal/plugins/db/fsdb/patterns.go:getFromDB"]
        CE_ApplyVariables["internal/plugins/db/fsdb/patterns.go:applyVariables"]
        CE_LooksLikePatternFilePath["internal/plugins/db/fsdb/patterns.go:LooksLikePatternFilePath"]
    end

    NL_Select --> CE_GetApplyVariables
    NL_Custom --> CE_PatternsEntity

    CE_GetApplyVariables --> CE_LoadPattern
    CE_GetApplyVariables --> CE_ApplyVariables

    CE_LoadPattern --> CE_LooksLikePatternFilePath
    CE_LooksLikePatternFilePath -- "true" --> CE_GetFromFile
    CE_LooksLikePatternFilePath -- "false" --> CE_GetFromDB
```

Sources: [internal/plugins/db/fsdb/patterns.go:15-27](), [internal/plugins/db/fsdb/patterns.go:39-123](), [internal/plugins/db/fsdb/patterns.go:77-92](), [internal/plugins/db/fsdb/patterns.go:125-170]()

Title: "Pattern Synchronization and Update Flow Mapping"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        NL_Sync["UserTriggersSetupOrUpdate"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        CE_PatternsEntity["internal/plugins/db/fsdb/patterns.go:PatternsEntity"]
        CE_GetRaw["internal/plugins/db/fsdb/patterns.go:GetRaw"]
        CE_GetFromDB["internal/plugins/db/fsdb/patterns.go:getFromDB"]
        CE_PrintPattern["internal/plugins/db/fsdb/patterns.go:PrintPattern"]
        CE_PrintLatestPatterns["internal/plugins/db/fsdb/patterns.go:PrintLatestPatterns"]
    end

    NL_Sync --> CE_PatternsEntity
    CE_PatternsEntity --> CE_GetRaw
    CE_GetRaw --> CE_GetFromDB
    CE_PatternsEntity --> CE_PrintPattern
    CE_PatternsEntity --> CE_PrintLatestPatterns
```

Sources: [internal/plugins/db/fsdb/patterns.go:15-27](), [internal/plugins/db/fsdb/patterns.go:62-65](), [internal/plugins/db/fsdb/patterns.go:125-170](), [internal/plugins/db/fsdb/patterns.go:171-180](), [internal/plugins/db/fsdb/patterns.go:182-197]()

---

# Page: Web Interface and API

# Web Interface and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/rest-api.md](docs/rest-api.md)
- [internal/server/auth.go](internal/server/auth.go)
- [internal/server/auth_limit_test.go](internal/server/auth_limit_test.go)
- [internal/server/chat.go](internal/server/chat.go)
- [internal/server/log_values_test.go](internal/server/log_values_test.go)
- [internal/server/ollama.go](internal/server/ollama.go)
- [internal/server/ollama_test.go](internal/server/ollama_test.go)
- [internal/server/patterns.go](internal/server/patterns.go)
- [internal/server/storage.go](internal/server/storage.go)
- [web/README.md](web/README.md)
- [web/src/lib/components/ui/label/label.svelte](web/src/lib/components/ui/label/label.svelte)
- [web/src/lib/content/posts/obsidian.md](web/src/lib/content/posts/obsidian.md)
- [web/src/routes/about/README.md](web/src/routes/about/README.md)
- [web/src/routes/posts/+page.svelte](web/src/routes/posts/+page.svelte)
- [web/src/routes/posts/Search.svelte](web/src/routes/posts/Search.svelte)

</details>



This page provides a high-level overview of Fabric's web-based interfaces and REST API capabilities. The system allows users to interact with Fabric's pattern-based AI augmentation through a modern SvelteKit web application and a programmatic REST API [web/README.md:1-54](), [internal/server/ollama.go:207-219]().

---

## Overview and Architecture

Fabric's web ecosystem consists of a Go-based backend server (`internal/server`) and a SvelteKit-based frontend (`web/`). The backend server acts as the central orchestrator, providing RESTful access to patterns, sessions, and AI model providers via `gin.Engine` routes. It facilitates structured communication between the user interface and underlying AI vendor plugins via `core.PluginRegistry` [internal/server/ollama.go:45-49](), [web/README.md:48-54]().

Diagram: "System Architecture: Web and API Layers"
```mermaid
graph TD
    subgraph FrontendLayer ["Frontend Layer (web/)"]
        SvelteKitApp["SvelteKitApp"]
        ChatComponents["ChatComponents"]
        ObsidianIntegration["ObsidianIntegration"]
        ContentSite["ContentSite"]
    end

    subgraph BackendAPIIDF ["Backend API Layer (internal/server/)"]
        GinEngine["gin.Engine"]
        ChatHandler["restapi.ChatHandler"]
        OllamaAPIConvert["restapi.APIConvert"]
        PatternsHandler["restapi.PatternsHandler"]
        APIKeyMiddleware["restapi.APIKeyMiddleware"]
    end

    subgraph CoreLogic ["Core Logic (internal/)"]
        PluginRegistry["core.PluginRegistry"]
        AIVendorPlugins["ai.Vendor"]
        FSDbPatternStorage["fsdb.Pattern"]
    end

    SvelteKitApp --> ChatComponents
    SvelteKitApp --> ContentSite
    ContentSite --> ObsidianIntegration
    ChatComponents --> ChatHandler
    ChatHandler --> PluginRegistry
    OllamaAPIConvert --> PluginRegistry
    PatternsHandler --> FSDbPatternStorage
    GinEngine --> APIKeyMiddleware
    APIKeyMiddleware --> ChatHandler
    APIKeyMiddleware --> OllamaAPIConvert
    APIKeyMiddleware --> PatternsHandler
    PluginRegistry --> AIVendorPlugins
```
Sources: [internal/server/ollama.go:45-49](), [internal/server/auth.go:10-38](), [web/README.md:1-21](), [internal/server/patterns.go:36-51]()

---

## REST API Server

The Fabric backend provides a comprehensive REST API built with the `gin-gonic/gin` framework and documented via Swagger/OpenAPI [docs/rest-api.md:21-37](), [internal/server/chat.go:1-18](). Key endpoints handle chat streaming (`POST /chat`), pattern retrieval and execution (`GET /patterns/{name}`, `POST /patterns/{name}/apply`), and other storage operations [docs/rest-api.md:120-158](), [internal/server/patterns.go:42-50](). Authentication is enforced via `APIKeyMiddleware` [internal/server/auth.go:118-123]().

For details, see [REST API Server](#7.1).

Sources: [internal/server/chat.go:1-18](), [internal/server/auth.go:10-66](), [docs/rest-api.md:1-158](), [internal/server/patterns.go:36-132]()

---

## SvelteKit Frontend Overview

The primary web interface is a reactive application built using SvelteKit, Vite, and Tailwind CSS v4, integrated with Skeleton UI [web/README.md:1-6](). It utilizes `mdsvex` for Markdown processing and supports opening `web/src/lib/content/` as an Obsidian vault for synchronized note-taking [web/README.md:118-124]().

For details, see [SvelteKit Frontend Overview](#7.2).

Sources: [web/README.md:1-120](), [web/src/routes/about/README.md:1-7]()

---

## Chat Components and UI

The web UI provides structured AI interaction through components like `Chat.svelte`, `ChatInput.svelte`, and `ChatMessages.svelte`, supporting real-time streaming and session management. Backend responses distinguish types (`markdown`, `mermaid`, `plain`) for frontend rendering via `restapi.StreamResponse` [internal/server/chat.go:44-48]().

For details, see [Chat Components and UI](#7.3).

Sources: [internal/server/chat.go:44-48]()

---

## Environment Configuration

Web application configuration manages environment variables, API base setups, static assets, and deployment parameters to coordinate communication between the client and backend components [web/README.md:14-54]().

For details, see [Environment Configuration](#7.4).

Sources: [web/README.md:14-54]()

---

## Ollama Compatibility Mode

Fabric includes an Ollama-compatible API server activated via `--serveOllama`, managed by `restapi.APIConvert` [internal/server/ollama.go:44-49](), enabling Fabric to function as a drop-in replacement for Ollama clients [internal/server/ollama.go:207-219](). This mode handles requests and responses in a format compatible with Ollama's API, including message structures and options like `num_ctx` [internal/server/ollama.go:51-62](), [internal/server/ollama.go:89-187]().

For details, see [Ollama Compatibility Mode](#7.5).

Sources: [internal/server/ollama.go:44-62](), [internal/server/ollama.go:89-187](), [internal/server/ollama.go:207-219]()

---

## Content Site: Posts, Tags, and Static Pages

Beyond the chat interface, the SvelteKit application serves a content site featuring markdown blog posts, tag searches via `TagsInputField`, and static documentation [web/src/routes/posts/+page.svelte:1-49](), [web/src/lib/content/posts/obsidian.md:1-9](). The `web/src/routes/posts/+page.svelte` component handles the display of posts, filtering by tags and search queries [web/src/routes/posts/+page.svelte:14-40]().

For details, see [Content Site: Posts, Tags, and Static Pages](#7.6).

Sources: [web/src/routes/posts/+page.svelte:1-49](), [web/src/lib/content/posts/obsidian.md:1-9]()

---

## Data Flow and Compatibility

The frontend communicates with the Go backend via HTTP and Server-Sent Events [web/README.md:48-54](), [internal/server/chat.go:96-100]().

Diagram: "Data Flow: API Request Handling"
```mermaid
sequenceDiagram
    participant Client as "SvelteKitFrontend"
    participant Router as "gin.Engine"
    participant Auth as "restapi.APIKeyMiddleware"
    participant ChatH as "restapi.ChatHandler"
    participant Registry as "core.PluginRegistry"
    participant Vendor as "ai.Vendor"

    Client->>Router: "POST /chat (restapi.ChatRequest)"
    Router->>Auth: "Check X-API-Key Header"
    Auth->>ChatH: "HandleChat(gin.Context)"
    ChatH->>Registry: "GetChatter(model, contextLength, vendor, ...)"
    Registry-->>ChatH: "Chatter Instance"
    ChatH->>Vendor: "Send(context, chatReq, opts)"
    Vendor-->>ChatH: "domain.StreamUpdate (via channel)"
    ChatH->>Router: "Write SSE (restapi.StreamResponse)"
    Router-->>Client: "text/event-stream"
```
Sources: [internal/server/auth.go:10-66](), [web/README.md:48-54](), [internal/server/chat.go:72-157]()

---

# Page: REST API Server

# REST API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/docs.go](docs/docs.go)
- [docs/rest-api.md](docs/rest-api.md)
- [docs/swagger.json](docs/swagger.json)
- [docs/swagger.yaml](docs/swagger.yaml)
- [internal/cli/flags_test.go](internal/cli/flags_test.go)
- [internal/plugins/ai/dryrun/dryrun_test.go](internal/plugins/ai/dryrun/dryrun_test.go)
- [internal/server/auth.go](internal/server/auth.go)
- [internal/server/auth_limit_test.go](internal/server/auth_limit_test.go)
- [internal/server/chat.go](internal/server/chat.go)
- [internal/server/configuration.go](internal/server/configuration.go)
- [internal/server/headers.go](internal/server/headers.go)
- [internal/server/headers_test.go](internal/server/headers_test.go)
- [internal/server/log_values_test.go](internal/server/log_values_test.go)
- [internal/server/models.go](internal/server/models.go)
- [internal/server/ollama.go](internal/server/ollama.go)
- [internal/server/ollama_test.go](internal/server/ollama_test.go)
- [internal/server/patterns.go](internal/server/patterns.go)
- [internal/server/provider_error.go](internal/server/provider_error.go)
- [internal/server/recovery.go](internal/server/recovery.go)
- [internal/server/recovery_test.go](internal/server/recovery_test.go)
- [internal/server/serve.go](internal/server/serve.go)
- [internal/server/storage.go](internal/server/storage.go)
- [internal/server/youtube.go](internal/server/youtube.go)

</details>



The REST API Server provides programmatic HTTP access to Fabric's core functionality. It exposes endpoints for chat completions, pattern management, context snippets, session histories, available AI models, configuration management, and tooling integration like YouTube transcripts, enabling external clients, CLI integrations, and the SvelteKit web UI to interact with the engine.

---

## Server Architecture and Component Structure

The REST API is implemented using the [Gin web framework](https://github.com/gin-gonic/gin) and runs as an embedded HTTP server when the `--serve` flag is passed via `internal/server/serve.go` [docs/rest-api.md:42](). The server architecture coordinates requests through an authentication and middleware validation layer before dispatching them to domain-specific handlers [internal/server/chat.go:49-58](), [internal/server/patterns.go:35-51](), [internal/server/youtube.go]().

Title: "REST API Server Architecture and Entity Mapping"
```mermaid
graph TB
    HTTPRequest["HTTPRequest"] --> GinEngine["Serve()<br/>internal/server/serve.go"]
    
    subgraph "Middleware Layer"
        GinEngine --> SecurityHeadersMW["SecurityHeadersMiddleware()<br/>internal/server/headers.go"]
        SecurityHeadersMW --> LoggerMW["gin.LoggerWithConfig"]
        LoggerMW --> RecoveryMW["RedactingWriter<br/>internal/server/recovery.go"]
        RecoveryMW --> CORSMW["CORSMiddleware()<br/>internal/server/cors.go"]
        CORSMW --> AuthMW["APIKeyMiddleware()<br/>internal/server/auth.go"]
        AuthMW --> LoopbackSecurityMW["LoopbackSecurityMiddleware()<br/>internal/server/loopback.go"]
        LoopbackSecurityMW --> MaxBodyBytesMW["MaxBodyBytesMiddleware()<br/>internal/server/max_body.go"]
    end
    
    subgraph "Handler Layer"
        MaxBodyBytesMW --> ChatHandler["ChatHandler.HandleChat()<br/>internal/server/chat.go"]
        MaxBodyBytesMW --> YouTubeHandler["YouTubeHandler<br/>internal/server/youtube.go"]
        MaxBodyBytesMW --> ModelsHandler["ModelsHandler.GetModelNames()<br/>internal/server/models.go"]
        MaxBodyBytesMW --> PatternsHandler["PatternsHandler.ApplyPattern()<br/>internal/server/patterns.go"]
        MaxBodyBytesMW --> ConfigHandler["ConfigHandler.UpdateConfig()<br/>internal/server/configuration.go"]
        MaxBodyBytesMW --> StrategiesHandler["StrategiesHandler<br/>internal/server/strategies.go"]
        MaxBodyBytesMW --> ContextsHandler["StorageHandler[fsdb.Context]<br/>internal/server/storage.go"]
        MaxBodyBytesMW --> SessionsHandler["StorageHandler[fsdb.Session]<br/>internal/server/storage.go"]
        MaxBodyBytesMW --> SwaggerUI["Swagger UI Handler<br/>internal/server/serve.go"]
    end
    
    subgraph "Core and Storage Layer"
        ChatHandler --> Chatter["core.Chatter<br/>internal/core/chatter.go"]
        PatternsHandler --> PatternsEntity["fsdb.PatternsEntity<br/>internal/plugins/db/fsdb/patterns.go"]
        ConfigHandler --> DB["fsdb.Db<br/>internal/plugins/db/fsdb/db.go"]
        ModelsHandler --> VendorsManager["ai.VendorsManager<br/>internal/plugins/ai/vendors.go"]
        YouTubeHandler --> YouTube["youtube.YouTube<br/>internal/tools/youtube/youtube.go"]
        ContextsHandler --> ContextsEntity["fsdb.ContextsEntity<br/>internal/plugins/db/fsdb/contexts.go"]
        SessionsHandler --> SessionsEntity["fsdb.SessionsEntity<br/>internal/plugins/db/fsdb/sessions.go"]
    end
```

Sources: `[internal/server/serve.go:1-125]`, `[internal/server/chat.go:20-58]`, `[internal/server/auth.go:19-164]`, `[internal/server/patterns.go:15-51]`, `[internal/server/configuration.go:15-29]`

---

## Authentication, Security, and CORS

### API Key Middleware
When an API key is specified via `--api-key`, the server protects endpoints using `APIKeyMiddleware` [internal/server/auth.go:121-123](). 

- **Header Requirement**: Incoming requests must include the `X-API-Key` header [docs/rest-api.md:57](), defined by `APIKeyHeader` [internal/server/auth.go:19]().
- **Digest Comparison**: The middleware hashes both the configured key and the incoming header using SHA-256 (`crypto/sha256`) and compares them in constant time (`subtle.ConstantTimeCompare`) to mitigate timing attacks and prevent leaking key lengths [internal/server/auth.go:127-159]().
- **Rate Limiting**: The `authFailureLimiter` [internal/server/auth.go:44-48]() tracks failed authentication attempts per client IP. After `maxAuthFailures` (10) wrong keys within `authFailureWindow` (1 minute), the client is locked out for `authLockout` (1 minute), receiving `429 Too Many Requests` [internal/server/auth.go:29-33](), [internal/server/auth.go:137-140]().
- **Swagger Exemptions**: Swagger documentation endpoints under `/swagger/` are explicitly exempt from authentication to allow public inspection of the API specs [internal/server/auth.go:131-134]().
- **Bind Security**: `requireAPIKeyForBind` [internal/server/auth.go:104-116]() ensures that if the server binds to a non-loopback interface without an API key, startup is rejected to avoid insecure network exposures [internal/server/auth.go:111-116]().

Sources: `[internal/server/auth.go:15-164]`, `[docs/rest-api.md:53-72]`, `[internal/server/auth_limit_test.go:35-64]`

### Host and Origin Restrictions (Without API Key)
Without an API key, the server logs a warning and inspects request headers to prevent unauthorized cross-site access [docs/rest-api.md:73-78]():
- The `Host` header must be `localhost`, a loopback IP address or an approved CORS origin [docs/rest-api.md:75]().
- `POST`, `PUT`, `DELETE`, or `PATCH` requests carrying an `Origin` header must originate from a trusted source or development preview server (`localhost` or `127.0.0.1` on port `5173` or `4173`) with `Content-Type: application/json` [docs/rest-api.md:76]().

Sources: `[docs/rest-api.md:73-79]`

### CORS Configuration
Cross-Origin Resource Sharing is controlled via `--cors-origins` or the `FABRIC_CORS_ORIGINS` environment variable [docs/rest-api.md:88](). The `CORSMiddleware` handles setting appropriate `Access-Control-Allow-Origin` and other headers [internal/server/serve.go:67]().
- Preflight `OPTIONS` requests are handled prior to API key checks, accepting `Content-Type` and `X-API-Key` headers [docs/rest-api.md:90]().
- Setting `--cors-origins '*'` permits all origins but requires an explicit API key to be set; otherwise, the server refuses to boot [docs/rest-api.md:92]().

Sources: `[docs/rest-api.md:80-93]`, `[internal/server/serve.go:67]`

### Configuration Redaction
The configuration endpoint `GET /config` retrieves environment variables through `ConfigHandler.GetConfig` [internal/server/configuration.go:54-102](). To protect API keys from leaking to unauthorized clients, `maskAPIKey` [internal/server/configuration.go:37-45]() redacts active secret keys with a fixed placeholder (`maskedValue = "********"` [internal/server/configuration.go:32]()), while non-secret configuration items (such as service base URLs) are returned unmasked [internal/server/configuration.go:87-99](). When updating configuration via `POST /config/update`, submitted redacted masks (`********`) are ignored via `isRedacted` [internal/server/configuration.go:47-51]() to prevent overwriting stored credentials with placeholder text [internal/server/configuration.go:149-152]().

Sources: `[internal/server/configuration.go:31-184]`

### Provider Error Redaction
To prevent sensitive information (like prompts or patterns) from being exposed in error messages, the `publicError` function redacts provider-specific error messages. It replaces the original error text with a generic message like "provider error: status 400, code invalid_request_error" [docs/rest-api.md:108](). Full error details are only logged when the server is started with `--debug 1` or higher [docs/rest-api.md:108]().

Sources: `[docs/rest-api.md:107-108]`

### Security Headers and Recovery Middleware
- **Security Headers**: The `SecurityHeadersMiddleware` sets common security headers for all responses (`X-Content-Type-Options: nosniff`, `Cache-Control: no-store`) [internal/server/headers.go:13-20](). Handlers can override cache control if needed [internal/server/headers_test.go:58-72]().
- **Recovery and Redacting Writer**: The server uses `gin.RecoveryWithWriter(RedactingWriter{...})` to catch panics and redact sensitive traceback data from standard error logs [internal/server/serve.go:64]().
- **Request Body Limits**: The server enforces a maximum request body size (`MaxRequestBodyBytes`), returning `413 Request Entity Too Large` via `MaxBodyBytesMiddleware` [internal/server/serve.go:82]().

Sources: `[internal/server/serve.go:64-82]`, `[internal/server/headers.go:1-20]`, `[internal/server/headers_test.go:18-72]`

---

## Core Endpoints and Request Flows

### Chat Completions
- **Endpoint**: `POST /chat` [docs/rest-api.md:125]()
- **Content Type**: Requires `Content-Type: application/json` [docs/rest-api.md:96]().
- **Behavior**: Streams AI responses using Server-Sent Events (SSE) with `Content-Type: text/event-stream` [internal/server/chat.go:97](). It accepts a `ChatRequest` body containing prompts, model selections, and inference parameters [internal/server/chat.go:36-41]().
- **Flow**: The `ChatHandler.HandleChat` function processes the request [internal/server/chat.go:72-213](). For each prompt, it obtains a `core.Chatter` instance from the `core.PluginRegistry` [internal/server/chat.go:123-129]() and calls `chatter.Send` [internal/server/chat.go:151]() to initiate the AI interaction. Responses are streamed back to the client as `StreamResponse` objects [internal/server/chat.go:165-186]().

Title: "Chat Completion Execution Sequence"
```mermaid
sequenceDiagram
    participant APIClient as "APIClient"
    participant ChatHandler as "ChatHandler.HandleChat()<br/>internal/server/chat.go"
    participant PluginRegistry as "core.PluginRegistry"
    participant Chatter as "core.Chatter<br/>internal/core/chatter.go"
    participant Vendor as "ai.Vendor"

    APIClient->>ChatHandler: "POST /chat (ChatRequest)"
    ChatHandler->>ChatHandler: "c.BindJSON(&request)"
    ChatHandler->>ChatHandler: "Set SSE Headers"
    loop "for each prompt in request.Prompts"
        ChatHandler->>ChatHandler: "go func(p PromptRequest)"
        activate ChatHandler
        ChatHandler->>PluginRegistry: "GetChatter(p.Model, ...)"
        PluginRegistry-->>ChatHandler: "chatter instance"
        ChatHandler->>Chatter: "Send(c.Request.Context(), chatReq, opts)"
        Chatter->>Vendor: "SendStream(ctx, session.GetVendorMessages(), opts, streamChan)"
        Vendor-->>ChatHandler: "StreamUpdate (via streamChan)"
        ChatHandler->>ChatHandler: "writeSSEResponse(c.Writer, StreamResponse)"
        deactivate ChatHandler
    end
    ChatHandler-->>APIClient: "data: {\"type\":\"complete\"}"
```

Sources: `[internal/server/chat.go:71-213]`, `[internal/core/chatter.go:60-151]`, `[internal/server/chat.go:36-41]`, `[internal/server/chat.go:97]`, `[internal/server/chat.go:123-129]`, `[internal/server/chat.go:151]`, `[internal/server/chat.go:165-186]`

### Ollama Compatibility API
- **Endpoint**: `POST /api/chat` [internal/server/ollama.go]().
- **Behavior**: Fabric can run an Ollama-compatible API server using `ServeOllama` [internal/server/ollama.go:210-219](). This allows Fabric to act as a drop-in replacement for Ollama, accepting `OllamaRequestBody` [internal/server/ollama.go:51-57]() and returning `OllamaResponse` [internal/server/ollama.go:64-76]() objects.
- **`num_ctx` Parsing**: The `parseOllamaNumCtx` function handles extraction and validation of the `num_ctx` parameter from Ollama request options [internal/server/ollama.go:89-187]().

Sources: `[internal/server/ollama.go:51-76]`, `[internal/server/ollama.go:89-187]`, `[internal/server/ollama.go:210-219]`

### Patterns Management
- **Endpoints**: 
  - `GET /patterns/names` (lists all pattern names) [internal/server/patterns.go:43]()
  - `GET /patterns/:name` (retrieves a raw pattern) [internal/server/patterns.go:42]()
  - `POST /patterns/:name` (saves a pattern) [internal/server/patterns.go:47]()
  - `POST /patterns/:name/apply` (applies a pattern with variable substitution) [internal/server/patterns.go:49]()
  - `DELETE /patterns/:name` (deletes a pattern) [internal/server/patterns.go:44]()
  - `GET /patterns/exists/:name` (checks if a pattern exists) [internal/server/patterns.go:45]()
  - `PUT /patterns/rename/:oldName/:newName` (renames a pattern) [internal/server/patterns.go:46]()
- **Validation**: `rejectUnsafePatternName` checks pattern names against path traversal protection and validation rules [internal/server/patterns.go:24-34]().
- **Variable Substitution**: `PatternsHandler.ApplyPattern` merges query parameters and JSON request body variables (`PatternApplyRequest`) to execute template variable interpolation via `h.patterns.GetApplyVariables` [internal/server/patterns.go:80-132]().

Title: "Pattern Variable Application Data Flow"
```mermaid
graph TD
    Client["ClientRequest<br/>POST /patterns/:name/apply"] --> ApplyPattern["PatternsHandler.ApplyPattern()<br/>internal/server/patterns.go"]
    ApplyPattern --> RejectCheck["rejectUnsafePatternName()<br/>internal/server/patterns.go"]
    RejectCheck --> |"Valid"| ParseBody["ShouldBindJSON(&request)<br/>PatternApplyRequest"]
    ParseBody --> MergeVars["Merge Query Params & Body Variables"]
    MergeVars --> GetApplyVars["fsdb.PatternsEntity.GetApplyVariables()<br/>internal/plugins/db/fsdb/patterns.go"]
    GetApplyVars --> TemplateEngine["Template Interpolation ({{#var}})"]
    TemplateEngine --> CheckInput["Check Input Used"]
    CheckInput --> |"Not Used"| AppendInput["Append Input to Pattern"]
    CheckInput --> |"Used"| ReturnJSON["Return fsdb.Pattern JSON Response"]
    AppendInput --> ReturnJSON
```

Sources: `[internal/server/patterns.go:13-132]`, `[internal/plugins/db/fsdb/patterns.go]`

### Contexts, Sessions, and Models
- **Contexts**: Managed via `StorageHandler[fsdb.Context]` [internal/server/storage.go](), registered via `NewContextsHandler` [internal/server/serve.go:116]().
- **Sessions**: Managed via `StorageHandler[fsdb.Session]` [internal/server/storage.go](), registered via `NewSessionsHandler` [internal/server/serve.go:117]().
- **Models**: `ModelsHandler.GetModelNames` exposes `GET /models/names`, returning available models grouped by vendor via `ai.VendorsManager` [internal/server/models.go:29-39]().

Sources: `[internal/server/models.go]`, `[internal/server/storage.go]`, `[internal/server/serve.go:114-122]`

### Configuration and Tooling Endpoints
- **Configuration**: Managed via `ConfigHandler`, providing `GET /config` and `POST /config/update` to read and write active `.env` parameters [internal/server/configuration.go:20-28]().
- **YouTube Integration**: `YouTubeHandler` provides `POST /youtube/transcript`, parsing video URLs via `youtube.YouTube` [internal/server/youtube.go:11-34]().

Sources: `[internal/server/configuration.go:20-28]`, `[internal/server/youtube.go:11-34]`

---

## OpenAPI and Swagger Documentation

Fabric uses `swaggo` annotations embedded directly in handler source files to generate OpenAPI 2.0 specifications [docs/CONTRIBUTING.md:170-210](). The `docs` package contains the generated documentation [docs/docs.go:1-6]().

- **Swagger UI**: Accessible at `http://localhost:8080/swagger/index.html` [docs/rest-api.md:25]()
- **OpenAPI JSON**: Available at `http://localhost:8080/swagger/doc.json` [docs/rest-api.md:26]()
- **OpenAPI YAML**: Available at `http://localhost:8080/swagger/swagger.yaml` [docs/rest-api.md:27]()

The `newServeEngine` function sets up the `/swagger/*any` route to serve the Swagger UI and the generated `swagger.yaml` file [internal/server/serve.go:92-112]().

Sources: `[docs/rest-api.md:21-36]`, `[docs/docs.go:1-6]`, `[internal/server/serve.go:92-112]`

---

# Page: SvelteKit Frontend Overview

# SvelteKit Frontend Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [web/.prettierrc](web/.prettierrc)
- [web/eslint.config.js](web/eslint.config.js)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/pnpm-lock.yaml](web/pnpm-lock.yaml)
- [web/src/app.css](web/src/app.css)
- [web/src/lib/components/chat/SessionManager.svelte](web/src/lib/components/chat/SessionManager.svelte)
- [web/src/lib/services/PdfConversionService.ts](web/src/lib/services/PdfConversionService.ts)
- [web/src/lib/utils/error-message.test.ts](web/src/lib/utils/error-message.test.ts)
- [web/src/routes/+layout.svelte](web/src/routes/+layout.svelte)
- [web/src/routes/+layout.ts](web/src/routes/+layout.ts)
- [web/src/routes/+page.svelte](web/src/routes/+page.svelte)
- [web/src/routes/+page.ts](web/src/routes/+page.ts)
- [web/src/routes/about/+page.ts](web/src/routes/about/+page.ts)
- [web/src/routes/chat/+layout.svelte](web/src/routes/chat/+layout.svelte)
- [web/src/routes/chat/+page.svelte](web/src/routes/chat/+page.svelte)
- [web/src/routes/chat/+page.ts](web/src/routes/chat/+page.ts)
- [web/src/routes/contact/+page.ts](web/src/routes/contact/+page.ts)
- [web/src/themes/my-custom-theme.css](web/src/themes/my-custom-theme.css)
- [web/svelte.config.js](web/svelte.config.js)
- [web/vite.config.ts](web/vite.config.ts)

</details>



This document explains the web application architecture, build system, routing, styling, themes, and technology stack for Fabric's SvelteKit frontend (`web/`). The frontend provides a modernized browser interface for chat sessions, pattern executions, PDF inspection, and content management.

Sources: [web/package.json:1-87](), [web/vite.config.ts:1-93]()

---

## Technology Stack and Build Configuration

The frontend is built on a modern web technology stack using SvelteKit, Vite, TypeScript, Tailwind CSS v4, and Skeleton UI.

### Core Dependencies & Architecture

Title: "Frontend Framework and Build Dependencies"
```mermaid
graph TB
    subgraph CoreFrameworkLayer
        SvelteKit["@sveltejs/kit"]
        Svelte["svelte"]
        Vite["vite"]
    end
    
    subgraph UIAndStylingLayer
        Tailwind["tailwindcss"]
        Skeleton["@skeletonlabs/skeleton"]
        SkeletonSvelte["@skeletonlabs/skeleton-svelte"]
    end
    
    subgraph BuildAndProcessing
        VitePlugin["@sveltejs/vite-plugin-svelte"]
        PdfInspector["@firecrawl/pdf-inspector-wasm"]
        Mdsvex["mdsvex"]
        Shiki["shiki"]
    end
    
    SvelteKit --> Svelte
    Vite --> VitePlugin
    VitePlugin --> Svelte
    Tailwind --> Skeleton
    Skeleton --> SkeletonSvelte
    Mdsvex --> Shiki
```
Sources: [web/package.json:18-86](), [web/vite.config.ts:1-93]()

### Build and Vite Configuration
The build process is managed by Vite configured via `web/vite.config.ts`. Key configuration aspects include:
- **Tailwind CSS v4 Integration**: Uses the `@tailwindcss/vite` plugin preceding SvelteKit to process styles within components [web/vite.config.ts:18-19]().
- **API Proxying**: Proxies `/api` requests to the Go backend `FABRIC_BASE_URL` (default `http://localhost:8080`), rewriting routes with extended timeout options [web/vite.config.ts:44-59](). It also proxies specific endpoints like `/(patterns|models|sessions)/names` [web/vite.config.ts:60-73]().
- **Server File System Access**: Configured with `server.fs.allow: ['..']` to permit importing assets and patterns from the repository root [web/vite.config.ts:40-43]().
- **Client Constants**: Injects client-side configuration variables via `define` block for environment parameters, including `__FABRIC_CONFIG__` [web/vite.config.ts:20-34]().
- **Pre-build/Pre-dev scripts**: The `package.json` includes `prebuild` and `predev` scripts to copy `pattern_descriptions.json` into `static/data/` before build or development server startup [web/package.json:7-8]().

Sources: [web/vite.config.ts:1-93](), [web/package.json:1-87]()

---

## Styling and Theming

The frontend uses Tailwind CSS v4 for utility-first styling, integrated with Skeleton UI for pre-built components and theming.

### Tailwind CSS and Skeleton UI
- **Tailwind CSS v4**: Integrated as a Vite plugin (`@tailwindcss/vite`) [web/vite.config.ts:19](). It replaces the traditional PostCSS setup.
- **Skeleton UI**: Provides a comprehensive UI component library (`@skeletonlabs/skeleton`, `@skeletonlabs/skeleton-svelte`) [web/package.json:21-22](). Skeleton UI version 5 no longer includes an `AppShell` component, requiring custom layout implementations [web/src/routes/+layout.svelte:18-43]().
- **Theming**: Custom themes can be defined, for example, in `web/src/themes/my-custom-theme.css`. The main application styles are imported via `web/src/app.css` [web/src/app.css:1-111]().

Sources: [web/package.json:21-22](), [web/vite.config.ts:19]()

---

## PDF Processing Architecture

Fabric handles local PDF inspection and conversion to Markdown inside the browser using a Web Worker running WASM (`@firecrawl/pdf-inspector-wasm`) implemented in `PdfConversionService.ts`.

Title: "PDF Conversion Service Architecture"
```mermaid
graph LR
    subgraph BrowserMainThread
        ChatInputComp["ChatInput.svelte"]
        PdfService["PdfConversionService.ts"]
    end

    subgraph WorkerThread
        WorkerScript["pdf-inspector.worker.ts"]
        WasmModule["@firecrawl/pdf-inspector-wasm"]
    end

    ChatInputComp -->|convertToMarkdown| PdfService
    PdfService -->|postMessage({id, buffer})| WorkerScript
    WorkerScript --> WasmModule
    WasmModule -->|PdfProcessResult| WorkerScript
    WorkerScript -->|postMessage({id, ok, result/error})| PdfService
    PdfService -->|PdfConversion| ChatInputComp
```
Sources: [web/src/lib/services/PdfConversionService.ts:1-82](), [web/package.json:20-20]()

### Implementation Details
- **`PdfConversionService`**: Manages the lifecycle of the Web Worker, lazy-loading the WASM module upon the first PDF file attachment [web/src/lib/services/PdfConversionService.ts:33-82](). The `convertToMarkdown` method takes a `File` object, converts it to an `ArrayBuffer`, and sends it to the worker [web/src/lib/services/PdfConversionService.ts:41-50]().
- **`interpretPdfResult`**: Validates the conversion output, throwing an error if the document contains no machine-readable text (scanned or image-based PDFs) or returning markdown with warnings for mixed-type documents [web/src/lib/services/PdfConversionService.ts:11-31]().
- **Worker Communication**: The `PdfConversionService` uses a `Map` to track pending requests and their corresponding `resolve`/`reject` functions for promises, handling messages from the worker via `worker.onmessage` [web/src/lib/services/PdfConversionService.ts:36-40](), [web/src/lib/services/PdfConversionService.ts:58-68]().

Sources: [web/src/lib/services/PdfConversionService.ts:1-82]()

---

## Layout and Routing Architecture

The web application routing uses SvelteKit's filesystem-based router under `web/src/routes/`. 

- **Root Layout (`+layout.svelte`)**: Provides global toast notification infrastructure (`ToastContainer`), application headers, and page transition effects using Svelte's `fly` transition. It also initializes a welcome toast message on mount [web/src/routes/+layout.svelte:9-13](). The layout uses a fixed background gradient [web/src/routes/+layout.svelte:24]().
- **Chat Layout (`chat/+layout.svelte`)**: Disables SvelteKit's default scroll handling for the chat interface to manage its own scrolling behavior [web/src/routes/chat/+layout.svelte:5-7](). It sets up a fixed viewport container for the chat components [web/src/routes/chat/+layout.svelte:11-13]().
- **Landing Page (`+page.svelte`)**: Renders the core introduction, animated terminal interfaces, and connection background effects. It includes a dynamic "Human Flourishing via AI Augmentation" message that appears after a delay [web/src/routes/+page.svelte:10-13]().
- **Chat Page (`chat/+page.svelte`)**: Renders the main `Chat.svelte` component, which is the primary interface for AI interactions [web/src/routes/chat/+page.svelte:1-5]().

Sources: [web/src/routes/+layout.svelte:1-43](), [web/src/routes/chat/+layout.svelte:1-39](), [web/src/routes/+page.svelte:1-40](), [web/src/routes/chat/+page.svelte:1-5]()

---

## Code-to-System Mapping

The following diagrams bridge natural language concepts with code entities across the frontend architecture.

### System-to-Code Mapping: Services and Components
Title: "Services and Components Code Mapping"
```mermaid
graph LR
    subgraph NaturalLanguageSpace
        PDFConversion["PDF Conversion Service"]
        ChatInterface["Chat Page Route"]
        GlobalLayout["Global Layout Container"]
        LandingPageContent["Landing Page Content"]
    end

    subgraph CodeEntitySpace
        PdfService["web/src/lib/services/PdfConversionService.ts"]
        ChatPageRoute["web/src/routes/chat/+page.svelte"]
        RootLayout["web/src/routes/+layout.svelte"]
        LandingPage["web/src/routes/+page.svelte"]
    end

    PDFConversion --> PdfService
    ChatInterface --> ChatPageRoute
    GlobalLayout --> RootLayout
    LandingPageContent --> LandingPage
```
Sources: [web/src/lib/services/PdfConversionService.ts:33-82](), [web/src/routes/chat/+page.svelte:1-5](), [web/src/routes/+layout.svelte:1-43](), [web/src/routes/+page.svelte:1-40]()

### System-to-Code Mapping: Build and Configuration
Title: "Build and Configuration Code Mapping"
```mermaid
graph LR
    subgraph NaturalLanguageSpace
        ViteBuildServer["Vite Build & Proxy Config"]
        PackageManifest["NPM Dependencies & Scripts"]
    end

    subgraph CodeEntitySpace
        ViteConfig["web/vite.config.ts"]
        PackageJson["web/package.json"]
    end

    ViteBuildServer --> ViteConfig
    PackageManifest --> PackageJson
```
Sources: [web/vite.config.ts:1-93](), [web/package.json:1-87]()

---

# Page: Chat Components and UI

# Chat Components and UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/src/lib/components/chat/Chat.svelte](web/src/lib/components/chat/Chat.svelte)
- [web/src/lib/components/chat/Chat.test.ts](web/src/lib/components/chat/Chat.test.ts)
- [web/src/lib/components/chat/ChatInput.svelte](web/src/lib/components/chat/ChatInput.svelte)
- [web/src/lib/components/chat/ChatMessages.svelte](web/src/lib/components/chat/ChatMessages.svelte)
- [web/src/lib/components/chat/DropdownGroup.svelte](web/src/lib/components/chat/DropdownGroup.svelte)
- [web/src/lib/components/chat/ModelConfig.svelte](web/src/lib/components/chat/ModelConfig.svelte)
- [web/src/lib/components/chat/Models.svelte](web/src/lib/components/chat/Models.svelte)
- [web/src/lib/components/chat/Patterns.svelte](web/src/lib/components/chat/Patterns.svelte)
- [web/src/lib/components/chat/SessionSelector.svelte](web/src/lib/components/chat/SessionSelector.svelte)
- [web/src/lib/components/chat/Transcripts.svelte](web/src/lib/components/chat/Transcripts.svelte)
- [web/src/lib/components/home/Header.svelte](web/src/lib/components/home/Header.svelte)
- [web/src/lib/components/patterns/PatternList.svelte](web/src/lib/components/patterns/PatternList.svelte)
- [web/src/lib/components/patterns/TagFilterPanel.svelte](web/src/lib/components/patterns/TagFilterPanel.svelte)
- [web/src/lib/components/ui/button/button.svelte](web/src/lib/components/ui/button/button.svelte)
- [web/src/lib/components/ui/button/index.js](web/src/lib/components/ui/button/index.js)
- [web/src/lib/components/ui/help/HelpModal.svelte](web/src/lib/components/ui/help/HelpModal.svelte)
- [web/src/lib/components/ui/modal/Modal.svelte](web/src/lib/components/ui/modal/Modal.svelte)
- [web/src/lib/components/ui/modal/PatternTilesModal.svelte](web/src/lib/components/ui/modal/PatternTilesModal.svelte)
- [web/src/lib/components/ui/noteDrawer/NoteDrawer.svelte](web/src/lib/components/ui/noteDrawer/NoteDrawer.svelte)
- [web/src/lib/components/ui/select/select-label.svelte](web/src/lib/components/ui/select/select-label.svelte)
- [web/src/lib/components/ui/select/select-separator.svelte](web/src/lib/components/ui/select/select-separator.svelte)
- [web/src/lib/components/ui/select/select.svelte](web/src/lib/components/ui/select/select.svelte)
- [web/src/lib/components/ui/slider/slider.svelte](web/src/lib/components/ui/slider/slider.svelte)
- [web/src/lib/components/ui/spinner/spinner.svelte](web/src/lib/components/ui/spinner/spinner.svelte)
- [web/src/lib/components/ui/textarea/textarea.svelte](web/src/lib/components/ui/textarea/textarea.svelte)
- [web/src/lib/components/ui/tooltip/Tooltip.svelte](web/src/lib/components/ui/tooltip/Tooltip.svelte)
- [web/src/lib/components/ui/tooltip/Tooltip.test.ts](web/src/lib/components/ui/tooltip/Tooltip.test.ts)
- [web/src/lib/components/ui/tooltip/positioning.ts](web/src/lib/components/ui/tooltip/positioning.ts)
- [web/src/lib/interfaces/chat-interface.ts](web/src/lib/interfaces/chat-interface.ts)
- [web/src/lib/interfaces/pattern-interface.ts](web/src/lib/interfaces/pattern-interface.ts)
- [web/src/lib/services/ChatService.ts](web/src/lib/services/ChatService.ts)
- [web/src/lib/services/transcriptService.ts](web/src/lib/services/transcriptService.ts)
- [web/src/lib/store/chat-store.ts](web/src/lib/store/chat-store.ts)
- [web/src/lib/store/model-store.ts](web/src/lib/store/model-store.ts)
- [web/src/lib/store/note-store.ts](web/src/lib/store/note-store.ts)
- [web/src/lib/store/pattern-store.ts](web/src/lib/store/pattern-store.ts)
- [web/src/lib/store/session-store.ts](web/src/lib/store/session-store.ts)

</details>



## Purpose and Scope

This page documents the frontend chat subsystem of the Fabric web interface: the Svelte components, Svelte stores, TypeScript service layer, and interfaces that together implement the interactive chat experience. The scope covers user input handling, Server-Sent Events (SSE) stream parsing via `ChatService`, state management across Svelte stores, pattern/model/session selection, note-taking drawers, and robust error handling.

For the REST API endpoint that receives chat requests, see [7.1. REST API Server](). For the overall SvelteKit build pipeline and project structure, see [7.2. SvelteKit Frontend Overview](). For session and context persistence on disk, see [6.2. File System Database]().

Sources: [web/src/lib/components/chat/Chat.svelte:1-22](), [web/src/lib/services/ChatService.ts:39-87]()

---

## Component Hierarchy

The chat UI is organized into modular Svelte components located under `web/src/lib/components/chat/`. `Chat.svelte` acts as the primary layout orchestrator managing split-pane resizing and container sizing [web/src/lib/components/chat/Chat.svelte:24-143]().

**Diagram: Svelte Component Tree (UI to Code Mapping)**

```mermaid
graph TD
    ChatComponent["Chat.svelte"]
    DropdownGroup["DropdownGroup.svelte"]
    ChatInput["ChatInput.svelte"]
    ChatMessages["ChatMessages.svelte"]
    SessionSelector["SessionSelector.svelte"]
    Patterns["Patterns.svelte"]
    Models["Models.svelte"]
    ModelConfig["ModelConfig.svelte"]
    NoteDrawer["NoteDrawer.svelte"]

    ChatComponent --> DropdownGroup
    ChatComponent --> ChatInput
    ChatComponent --> ChatMessages
    ChatComponent --> NoteDrawer
    DropdownGroup --> Patterns
    DropdownGroup --> Models
    DropdownGroup --> ModelConfig
    DropdownGroup --> SessionSelector
```
Sources: [web/src/lib/components/chat/Chat.svelte:2-17](), [web/src/lib/components/chat/ChatMessages.svelte:1-14](), [web/src/lib/components/chat/DropdownGroup.svelte:1-5]()

---

## Svelte Stores and State Architecture

All chat and configuration states are managed via Svelte writable and derived stores. Components subscribe reactively using the `$` store syntax.

**Diagram: Store Ownership and Consumer Map (Natural Language to Code Entity Space)**

```mermaid
graph LR
    subgraph chatstore["chat-store.ts"]
        messageStore["messageStore\nwritable Message[]"]
        streamingStore["streamingStore\nwritable boolean"]
        errorStore["errorStore\nwritable string or null"]
        currentSession["currentSession\nwritable string or null"]
        chatState["chatState\nderived messages+isStreaming"]
    end

    subgraph patternstore["pattern-store.ts"]
        systemPrompt["systemPrompt\nwritable string"]
        selectedPatternName["selectedPatternName\nwritable string"]
        patternVariables["patternVariables\nwritable map"]
    end

    subgraph otherstores["other stores"]
        languageStore["languageStore\nwritable string"]
        selectedStrategy["selectedStrategy\nwritable string"]
        modelConfig["modelConfig\nwritable ModelConfig"]
    end

    messageStore --> chatState
    streamingStore --> chatState

    ChatInput["ChatInput.svelte"] -->|"writes"| messageStore
    ChatMessages["ChatMessages.svelte"] -->|"reads"| chatState
    SessionSelector["SessionSelector.svelte"] -->|"reads/writes"| currentSession
    ChatInput -->|"reads/writes"| languageStore
    ChatService["ChatService.ts"] -->|"reads"| systemPrompt
    ChatService -->|"reads"| selectedPatternName
    ChatService -->|"reads"| selectedStrategy
    ChatService -->|"reads"| modelConfig
    ChatService -->|"reads"| languageStore
    ChatService -->|"reads"| currentSession
    ChatService -->|"reads"| patternVariables
```
Sources: [web/src/lib/store/chat-store.ts:20-37](), [web/src/lib/services/ChatService.ts:1-18](), [web/src/lib/store/pattern-store.ts:4-15]()

### Store Summary Table

| Store Name | Source Module | Data Type | Persistence | Role / Purpose |
|---|---|---|---|---|
| `messageStore` | `chat-store.ts` | `Message[]` | `localStorage` | Active message sequence for the current conversation [web/src/lib/store/chat-store.ts:20-28]() |
| `streamingStore` | `chat-store.ts` | `boolean` | None | Indicates whether an SSE response stream is currently open [web/src/lib/store/chat-store.ts:21]() |
| `errorStore` | `chat-store.ts` | `string \| null` | None | Stores normalized error strings for UI banner rendering [web/src/lib/store/chat-store.ts:22]() |
| `currentSession` | `chat-store.ts` | `string \| null` | None | Active persistence session identifier sent with chat requests [web/src/lib/store/chat-store.ts:23]() |
| `systemPrompt` | `pattern-store.ts` | `string` | None | Resolved system instructions text for the active pattern [web/src/lib/store/pattern-store.ts:5]() |
| `selectedPatternName`| `pattern-store.ts` | `string` | None | Name of the active selected pattern [web/src/lib/store/pattern-store.ts:5]() |
| `patternVariables` | `pattern-store.ts` | `Record<string, any>` | None | Key-value variable map passed into the template engine [web/src/lib/store/pattern-store.ts:12]() |
| `languageStore` | `language-store.ts` | `string` | None | Active target ISO language code qualifier [web/src/lib/store/language-store.ts:1-12]() |

Sources: [web/src/lib/store/chat-store.ts:20-28](), [web/src/lib/store/pattern-store.ts:4-15]()

---

## ChatService and Streaming Architecture

`ChatService` (`web/src/lib/services/ChatService.ts`) handles network communication with the backend `/api/chat` route, decodes multi-byte UTF-8 streams using a persistent `TextDecoder`, parses Server-Sent Event (SSE) frames, and normalizes output.

**Diagram: ChatService Pipeline (Natural Language to Code Entity Space)**

```mermaid
flowchart TD
    UserInput["User Prompt / Input"] --> ChatServiceClass["ChatService.ts\n(ChatService)"]
    ChatServiceClass --> BuildReq["fetchStream(ChatRequest)\nPOST /api/chat"]
    BuildReq --> Reader["ReadableStreamDefaultReader<Uint8Array>"]
    Reader --> Decoder["TextDecoder()\n(Persistent UTF-8 chunk decoder)"]
    Decoder --> StreamParser["createMessageStream()\nSplits on '\\n\\n', trims 'data: '"]
    StreamParser --> ProcessResp["processResponse(StreamResponse)\n- Language enforcement\n- Format detection (markdown vs mermaid)"]
    ProcessResp --> Consumer["ReadableStream<StreamResponse>"]
```
Sources: [web/src/lib/services/ChatService.ts:39-206]()

### Core Service Methods

| Method | Signature | Functional Description |
|---|---|---|
| `fetchStream` | `(request: ChatRequest) → Promise<ReadableStream<StreamResponse>>` | Posts payload to `/api/chat`, handles HTTP failure codes, and extracts stream reader [web/src/lib/services/ChatService.ts:46-86]() |
| `cleanPatternOutput` | `(content: string) → string` | Strips markdown fences, `# OUTPUT` headers, and excessive newlines on complete output blocks [web/src/lib/services/ChatService.ts:92-105]() |
| `createMessageStream` | `(reader: ...) → ReadableStream<StreamResponse>` | Buffers chunks across multi-byte UTF-8 boundaries, strips SSE `data: ` prefixes, and parses JSON blocks [web/src/lib/services/ChatService.ts:107-206]() |

Sources: [web/src/lib/services/ChatService.ts:46-206]()

---

## UI Components and Supporting Services

### Chat.svelte Layout and Resizing
`Chat.svelte` (`web/src/lib/components/chat/Chat.svelte`) manages a dual-column layout with horizontal drag-to-resize functionality (constrained between 40% and 80% column width) and vertical resize handles for input/instruction vertical split panes [web/src/lib/components/chat/Chat.svelte:24-137]().

Sources: [web/src/lib/components/chat/Chat.svelte:24-143]()

### ChatInput.svelte
`ChatInput.svelte` (`web/src/lib/components/chat/ChatInput.svelte`) is the primary input component. It handles user text input, file uploads, and content extraction integrations.
- **Input Handling**: The input processing logic handles text submission and language qualifiers [web/src/lib/components/chat/ChatInput.svelte:43-82](). It also detects YouTube URLs to trigger transcript fetching [web/src/lib/components/chat/ChatInput.svelte:32-41]().
- **File Uploads**: File selections are processed and updated in the `messageStore` with status indicators. PDF files are converted using `PdfConversionService` [web/src/lib/components/chat/ChatInput.svelte:84-132]().
- **Obsidian Integration**: Optional saving to Obsidian vaults via `/obsidian` API routes when enabled in configuration [web/src/lib/components/chat/ChatInput.svelte:135-183]().

Sources: [web/src/lib/components/chat/ChatInput.svelte:1-208]()

### ChatMessages.svelte
`ChatMessages.svelte` (`web/src/lib/components/chat/ChatMessages.svelte`) displays the conversation history.
- **Message Rendering**: It iterates through `$chatState.messages` and renders them based on `role` (user, assistant, system) and `format` (markdown, mermaid, plain, loading) [web/src/lib/components/chat/ChatMessages.svelte:124-172]().
- **Markdown and Mermaid**: Assistant messages are rendered as Markdown using `renderMarkdown` unless their format is explicitly `mermaid` [web/src/lib/components/chat/ChatMessages.svelte:66-72](). The `ChatService.cleanPatternOutput` function is applied to assistant messages to remove pattern-specific formatting [web/src/lib/components/chat/ChatMessages.svelte:76-83]().
- **Scrolling**: Automatically scrolls to the bottom on new messages or when streaming ends, with a manual scroll-to-bottom button appearing when the user scrolls up [web/src/lib/components/chat/ChatMessages.svelte:24-45]().
- **Error Display**: Displays errors from `$errorStore` in a prominent banner [web/src/lib/components/chat/ChatMessages.svelte:111-117]().

Sources: [web/src/lib/components/chat/ChatMessages.svelte:1-181]()

### DropdownGroup and Selectors
`DropdownGroup.svelte` (`web/src/lib/components/chat/DropdownGroup.svelte`) groups selector components:
- **Patterns**: `Patterns.svelte` selects active prompt templates [web/src/lib/components/chat/DropdownGroup.svelte:2-49]() [web/src/lib/components/chat/Patterns.svelte:31-33]().
- **Models**: `Models.svelte` filters and selects models across registered vendors [web/src/lib/components/chat/DropdownGroup.svelte:3-52]() [web/src/lib/components/chat/Models.svelte:6-8]().
- **Language and Strategy**: Selects response language and prompting strategies (fetched via `fetchStrategies`) [web/src/lib/components/chat/DropdownGroup.svelte:8-74]().
- **Pattern Variables**: A dedicated JSON `textarea` parses custom key-value pairs into the `$patternVariables` store [web/src/lib/components/chat/DropdownGroup.svelte:26-38]() [web/src/lib/components/chat/DropdownGroup.svelte:76-86]().

Sources: [web/src/lib/components/chat/DropdownGroup.svelte:1-92](), [web/src/lib/components/chat/Patterns.svelte:1-46](), [web/src/lib/components/chat/Models.svelte:1-30]()

### NoteDrawer.svelte
`NoteDrawer.svelte` (`web/src/lib/components/ui/noteDrawer/NoteDrawer.svelte`) provides a side-panel note-taking interface bound to `$noteStore` [web/src/lib/components/ui/noteDrawer/NoteDrawer.svelte:4-114](). It features auto-resizing textareas, `Ctrl + S` / `Cmd + S` keyboard shortcuts, and unsaved-change confirmation guards [web/src/lib/components/ui/noteDrawer/NoteDrawer.svelte:15-62]() [web/src/lib/components/ui/noteDrawer/NoteDrawer.svelte:81-90]().

Sources: [web/src/lib/components/ui/noteDrawer/NoteDrawer.svelte:1-145]()

---

## Error Handling, Resilience, and Toast Notifications

1. **JSON Stream Fault Tolerance**: `createMessageStream` wraps JSON parsing of SSE data segments in `try-catch` blocks, preventing a single malformed token from crashing the entire stream connection [web/src/lib/services/ChatService.ts:162-175]().
2. **Normalized Errors**: Errors encountered prior to stream initialization are routed through `errorStore` for consistent UI presentation [web/src/lib/store/chat-store.ts:39-50]().
3. **Toast Notifications**: Non-intrusive feedback is dispatched via `toastStore` supporting success, warning, and error status toasts across asynchronous operations like note saving [web/src/lib/components/ui/noteDrawer/NoteDrawer.svelte:22-38]().

Sources: [web/src/lib/store/chat-store.ts:39-50](), [web/src/lib/services/ChatService.ts:162-175](), [web/src/lib/components/ui/noteDrawer/NoteDrawer.svelte:22-38]()

---

## End-to-End Data Flow

**Diagram: Message Submission and Streaming Lifecycle**

```mermaid
sequenceDiagram
    participant User as "User"
    participant ChatStore as "chat-store.ts"
    participant Service as "ChatService.ts"
    participant Backend as "/api/chat"
    participant UI as "ChatMessages.svelte"

    User->>ChatStore: Dispatch user message
    ChatStore->>ChatStore: Update messageStore (user role)
    ChatStore->>Service: streamChat(userInput, systemPrompt)
    Service->>Backend: POST /api/chat (ChatRequest payload)
    loop SSE Stream Iteration
        Backend-->>Service: ReadableStream binary chunks
        Service->>Service: TextDecoder + SSE line splitter
        Service-->>ChatStore: StreamResponse frame
        ChatStore->>ChatStore: Update messageStore (assistant chunk)
        ChatStore-->>UI: Reactive store notification & render
    end
```
Sources: [web/src/lib/store/chat-store.ts:71-148](), [web/src/lib/services/ChatService.ts:46-86]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/fabric-logo-gif.gif](docs/images/fabric-logo-gif.gif)
- [web/rollup.config.js](web/rollup.config.js)
- [web/src/lib/api/base.ts](web/src/lib/api/base.ts)
- [web/src/lib/api/config.ts](web/src/lib/api/config.ts)
- [web/src/lib/api/contexts.ts](web/src/lib/api/contexts.ts)
- [web/src/lib/api/models.ts](web/src/lib/api/models.ts)
- [web/src/lib/components/terminal/Terminal.svelte](web/src/lib/components/terminal/Terminal.svelte)
- [web/src/lib/components/ui/toc/Toc.svelte](web/src/lib/components/ui/toc/Toc.svelte)
- [web/src/lib/config/environment.ts](web/src/lib/config/environment.ts)
- [web/src/lib/interfaces/context-interface.ts](web/src/lib/interfaces/context-interface.ts)
- [web/src/lib/interfaces/model-interface.ts](web/src/lib/interfaces/model-interface.ts)
- [web/src/routes/chat/+server.ts](web/src/routes/chat/+server.ts)
- [web/src/routes/notes/+server.ts](web/src/routes/notes/+server.ts)
- [web/src/routes/obsidian/+server.ts](web/src/routes/obsidian/+server.ts)
- [web/static/brain.png](web/static/brain.png)
- [web/static/electric.png](web/static/electric.png)
- [web/static/fabric-logo.gif](web/static/fabric-logo.gif)
- [web/static/fabric-logo.png](web/static/fabric-logo.png)
- [web/static/fabric-summarize.png](web/static/fabric-summarize.png)
- [web/static/favicon.png](web/static/favicon.png)
- [web/static/obsidian-logo.png](web/static/obsidian-logo.png)

</details>



## Purpose and Scope

This page documents the build-time and runtime environment configuration for Fabric's SvelteKit web application (`web/`). It covers environment variable resolution, the centralized configuration module (`web/src/lib/config/environment.ts`), API base setup (`web/src/lib/api/base.ts`), and server-side request forwarding and file system integrations.

Sources: [web/src/lib/config/environment.ts:1-56](), [web/src/lib/api/base.ts:1-99](), [web/src/routes/chat/+server.ts:1-142]()

---

## Environment Variable Resolution

Configuration settings, particularly the Fabric backend base URL, are resolved dynamically across client-side and server-side boundaries through `web/src/lib/config/environment.ts`.

### Configuration Functions

*   **`getFabricBaseUrl()`**: Resolves the base URL for the Fabric backend. In server contexts, it inspects `process.env.FABRIC_BASE_URL`, falling back to `http://localhost:8080`. In client contexts, it checks `window.__FABRIC_CONFIG__.FABRIC_BASE_URL` before falling back to the default [web/src/lib/config/environment.ts:12-23]().
*   **`getFabricApiUrl()`**: Appends `/api` to the base URL if not already present, ensuring clean endpoint construction [web/src/lib/config/environment.ts:28-38]().
*   **`config`**: A readonly exported object containing `fabricBaseUrl` and `fabricApiUrl` for quick access across the application [web/src/lib/config/environment.ts:43-46]().
*   **Global Window Augmentation**: Declares `__FABRIC_CONFIG__` on the global `Window` interface to support runtime environment injection [web/src/lib/config/environment.ts:48-56]().

Sources: [web/src/lib/config/environment.ts:1-56]()

---

## API Base Setup and Client Configuration

The frontend API client is defined in `web/src/lib/api/base.ts`. It provides core HTTP methods and streaming generators that prefix routes appropriately.

### Client Helpers

*   **`api.fetch`**: Prepends `/api` to endpoint paths, ensures `Content-Type: application/json` headers are present, and normalizes error handling based on response status [web/src/lib/api/base.ts:13-27]().
*   **`api.stream`**: Implements an `AsyncGenerator` utilizing a persistent `TextDecoder` in streaming mode (`{ stream: true }`) to read streaming network chunks without corrupting multi-byte UTF-8 runes [web/src/lib/api/base.ts:34-57]().
*   **`createStorageAPI`**: A factory returning typed CRUD operations (`get`, `getNames`, `delete`, `exists`, `rename`, `save`) for storage entities [web/src/lib/api/base.ts:60-99]().
*   **`configApi`**: Implemented in `web/src/lib/api/config.ts` to fetch model configuration parameters from the backend with sensible fallback defaults [web/src/lib/api/config.ts:1-27]().

Sources: [web/src/lib/api/base.ts:1-99](), [web/src/lib/api/config.ts:1-27]()

---

## Configuration and Environment Resolution Flow

The following diagram bridges natural language configuration intent to the concrete code entities responsible for resolving environment variables and API bases.

Title: "ConfigurationResolutionFlow"
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        ResolveEnvironmentUrl["Resolve_Environment_URL"]
        GetClientConfig["Get_Client_Config"]
        FetchApiEndpoint["Fetch_API_Endpoint"]
    end

    subgraph CodeEntitySpace
        GetFabricBaseUrlFunc["getFabricBaseUrl_web/src/lib/config/environment.ts"]
        GetFabricApiUrlFunc["getFabricApiUrl_web/src/lib/config/environment.ts"]
        ApiFetchFunc["api:fetch_web/src/lib/api/base.ts"]
        ApiStreamFunc["api:stream_web/src/lib/api/base.ts"]
        WindowConfig["window.__FABRIC_CONFIG__"]
        ProcessEnv["process.env.FABRIC_BASE_URL"]
    end

    ResolveEnvironmentUrl --> GetFabricBaseUrlFunc
    GetFabricBaseUrlFunc --> ProcessEnv
    GetFabricBaseUrlFunc --> WindowConfig
    GetClientConfig --> GetFabricApiUrlFunc
    GetFabricApiUrlFunc --> GetFabricBaseUrlFunc
    FetchApiEndpoint --> ApiFetchFunc
    FetchApiEndpoint --> ApiStreamFunc
```

Sources: [web/src/lib/config/environment.ts:1-56](), [web/src/lib/api/base.ts:1-57]()

---

## Server-Side Routing and Environment Integration

Server routes in the SvelteKit application handle specialized requests, such as proxying chat traffic to the Fabric backend or safely persisting notes and exports to local storage.

*   **Chat Server Route (`web/src/routes/chat/+server.ts`)**: Uses `getFabricBaseUrl()` to forward requests to the Go backend (`/api/chat`), manages YouTube transcript extraction, and inspects SSE streams via `TransformStream` [web/src/routes/chat/+server.ts:5-76,101-118]().
*   **Notes Server Route (`web/src/routes/notes/+server.ts`)**: Saves notes into the local inbox directory using path sanitization (`basename`) and directory traversal checks (`CWE-22` protection) [web/src/routes/notes/+server.ts:9-34]().
*   **Obsidian Server Route (`web/src/routes/obsidian/+server.ts`)**: Formats markdown notes and writes them into `myfiles/Fabric_obsidian` with strict name validations [web/src/routes/obsidian/+server.ts:13-49]().

Sources: [web/src/routes/chat/+server.ts:1-142](), [web/src/routes/notes/+server.ts:1-44](), [web/src/routes/obsidian/+server.ts:1-77]()

---

## Content Processing and Route Mapping

This diagram illustrates how user-facing web requests interact with backend route handlers and filesystem security functions.

Title: "ContentProcessingAndRouteMapping"
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        ForwardChatRequest["Forward_Chat_Request"]
        SaveUserNote["Save_User_Note"]
        SaveObsidianExport["Save_Obsidian_Export"]
    end

    subgraph CodeEntitySpace
        ChatServer["web/src/routes/chat/+server.ts:POST"]
        NotesServer["web/src/routes/notes/+server.ts:POST"]
        ObsidianServer["web/src/routes/obsidian/+server.ts:POST"]
        GetFabricBaseUrl["getFabricBaseUrl"]
        WriteFile["fs/promises:writeFile"]
        Basename["path:basename"]
    end

    ForwardChatRequest --> ChatServer
    ChatServer --> GetFabricBaseUrl
    SaveUserNote --> NotesServer
    NotesServer --> Basename
    NotesServer --> WriteFile
    SaveObsidianExport --> ObsidianServer
    ObsidianServer --> Basename
    ObsidianServer --> WriteFile
```

Sources: [web/src/routes/chat/+server.ts:1-142](), [web/src/routes/notes/+server.ts:1-44](), [web/src/routes/obsidian/+server.ts:1-77](), [web/src/lib/config/environment.ts:1-23]()

---

# Page: Ollama Compatibility Mode

# Ollama Compatibility Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/rest-api.md](docs/rest-api.md)
- [internal/server/auth.go](internal/server/auth.go)
- [internal/server/auth_limit_test.go](internal/server/auth_limit_test.go)
- [internal/server/chat.go](internal/server/chat.go)
- [internal/server/log_values_test.go](internal/server/log_values_test.go)
- [internal/server/ollama.go](internal/server/ollama.go)
- [internal/server/ollama_test.go](internal/server/ollama_test.go)
- [internal/server/patterns.go](internal/server/patterns.go)
- [internal/server/storage.go](internal/server/storage.go)

</details>



## Purpose and Scope

Ollama Compatibility Mode enables Fabric to act as an Ollama-compatible server via the `--serveOllama` flag, invoked through `restapi.ServeOllama` `[internal/server/ollama.go:210-219]`. This allows external clients and tools designed for Ollama to interact directly with Fabric patterns and multi-provider AI capabilities without code modifications. The compatibility layer translates incoming Ollama API requests represented by `restapi.OllamaRequestBody` into Fabric's internal structures, exposes Fabric patterns as Ollama models (`restapi.OllamaModel`), and forwards execution through Fabric's routing engine `[internal/server/ollama.go:23-57]`.

This document covers the implementation details of the Ollama API compatibility layer in `internal/server/ollama.go`, including endpoint registration, request/response translation logic, context length parameter parsing via `restapi.parseOllamaNumCtx`, and model mapping `[internal/server/ollama.go:1-220]`. For general REST API server functionality, see section 7.1.

Sources: `[internal/server/ollama.go:1-220]`, `[internal/server/ollama_test.go:1-113]`

---

## Architecture Overview

The Ollama compatibility layer is implemented within the `restapi` package inside `internal/server/ollama.go` `[internal/server/ollama.go:1-220]`. It serves as a translation bridge between external Ollama-compatible clients and Fabric's internal core components `[internal/server/ollama.go:44-57]`.

Title: "Ollama Compatibility Data Flow"
```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Client Space"]
        OllamaClient["OllamaClient"]
    end
    
    subgraph CodeEntityServerLayer ["Code Entity Server Layer"]
        OllamaEndpoints["restapi.ServeOllama"]
        APIConvert["restapi.APIConvert"]
        BuildChatURL["restapi.buildFabricChatURL"]
        ParseNumCtx["restapi.parseOllamaNumCtx"]
    end
    
    subgraph CodeEntityCoreLayer ["Code Entity Core Layer"]
        RestAPI["restapi.ChatHandler"]
        CoreEngine["core.PluginRegistry"]
        PatternsDB["fsdb.PatternsEntity"]
    end
    
    OllamaClient -- "POST /api/chat restapi.OllamaRequestBody" --> OllamaEndpoints
    OllamaClient -- "GET /api/tags" --> OllamaEndpoints
    
    OllamaEndpoints --> APIConvert
    APIConvert --> ParseNumCtx
    APIConvert --> BuildChatURL
    
    APIConvert -- "ChatRequest" --> RestAPI
    RestAPI --> CoreEngine
    CoreEngine --> PatternsDB
    
    RestAPI -- "SSE restapi.FabricResponseFormat" --> APIConvert
    APIConvert -- "restapi.OllamaResponse NDJSON stream" --> OllamaClient
    
    PatternsDB -.-> "Pattern names as models" --> OllamaEndpoints
```
Sources: `[internal/server/ollama.go:44-57]`, `[internal/server/ollama.go:210-219]`

The entrypoint function `restapi.ServeOllama` validates parameters and initializes the routing engine via `newOllamaEngine` `[internal/server/ollama.go:210-219]`. The `restapi.APIConvert` struct maintains references to the `core.PluginRegistry`, the Gin engine `r`, bind address `addr`, and API key `apiKey` `[internal/server/ollama.go:44-49]`.

Sources: `[internal/server/ollama.go:44-49]`, `[internal/server/ollama.go:210-219]`

---

## Ollama API Endpoints

### GET /api/tags

Presents all available Fabric patterns as Ollama models. Each pattern name retrieved from the storage layer is mapped into an `restapi.OllamaModel` container populated with synthetic metadata (`format: "custom"`, `family: "fabric"`, `parameter_size: "42.0B"`, etc.) to satisfy Ollama client expectations `[internal/server/ollama.go:23-33]`.

Sources: `[internal/server/ollama.go:23-33]`

### GET /api/version

Returns the Fabric server version string in an Ollama-compatible format `[internal/server/ollama.go:210-219]`.

Sources: `[internal/server/ollama.go:210-219]`

### POST /api/chat

Accepts chat completion requests from Ollama clients using the `restapi.OllamaRequestBody` structure `[internal/server/ollama.go:51-57]`. The `model` field determines the target Fabric pattern name, while `messages` and `options` configure execution parameters `[internal/server/ollama.go:51-57]`.

Sources: `[internal/server/ollama.go:23-219]`

---

## Request Translation Flow

The translation layer converts Ollama-formatted structures into Fabric domain types before forwarding requests internally through `restapi.fabricChatClient` `[internal/server/ollama.go:194-205]`.

Title: "Request Translation and Entity Mapping"
```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Client Space"]
        OllamaPrompt["OllamaChatPrompt"]
    end

    subgraph RequestProcessingLogic ["Request Processing Logic"]
        OllamaBody["restapi.OllamaRequestBody"] --> ExtractVars["ExtractVariables"]
        OllamaBody --> ParseCtx["restapi.parseOllamaNumCtx"]
        OllamaBody --> ExtractPattern["ExtractPatternName"]
    end
    
    subgraph FabricDomainEntities ["Fabric Domain Entities"]
        PromptReq["restapi.PromptRequest"]
        ChatReq["restapi.ChatRequest"]
        MsgConcat["MessageConcatenation"]
    end
    
    subgraph InternalCommunication ["Internal Communication"]
        JsonMarshal["json.Marshal"] --> ChatClient["restapi.fabricChatClient"]
    end
    
    subgraph ResponseProcessing ["Response Processing"]
        Scanner["bufio.Scanner"] --> FabResp["restapi.FabricResponseFormat"]
        FabResp --> StrBuilder["strings.Builder"]
    end
    
    subgraph OutputFormatting ["Output Formatting"]
        OllamaResp["restapi.OllamaResponse"] --> NDJSON["NDJSONStream"]
    end
    
    OllamaPrompt --> OllamaBody
    ExtractVars --> PromptReq
    ParseCtx --> PromptReq
    ExtractPattern --> PromptReq
    
    OllamaBody --> MsgConcat
    MsgConcat --> PromptReq
    
    PromptReq --> ChatReq
    ChatReq --> JsonMarshal
    ChatClient --> Scanner
    
    StrBuilder --> OllamaResp
```
Sources: `[internal/server/ollama.go:51-57]`, `[internal/server/ollama.go:89-187]`

### Variable Extraction

Pattern variables can be provided in two locations:
1. The top-level `Variables` map in `restapi.OllamaRequestBody` `[internal/server/ollama.go:51-57]`.
2. The `options.variables` field inside `restapi.OllamaRequestBody` `[internal/server/ollama.go:51-57]`.

Top-level variables take precedence during extraction and mapping `[internal/server/ollama.go:51-57]`.

Sources: `[internal/server/ollama.go:51-57]`

### Context Length Parsing (`num_ctx`)

The helper function `restapi.parseOllamaNumCtx` validates and extracts the `num_ctx` parameter from the options map `[internal/server/ollama.go:89-187]`. 

**Validation Rules:**
- Returns `(0, nil)` if `num_ctx` is absent or explicitly `null` `[internal/server/ollama.go:94-101]`.
- Accepts multiple numeric and string representations: `int`, `int64`, `float32`, `float64` (checked for whole numbers and finiteness), `json.Number`, and `string` `[internal/server/ollama.go:108-172]`.
- Enforces strict positivity (`contextLength > 0`) and an upper bound limit (`maxContextLength = 1000000`) `[internal/server/ollama.go:177-185]`.

Sources: `[internal/server/ollama.go:89-187]`, `[internal/server/ollama_test.go:115-276]`

---

## Response Translation

### SSE Stream Parsing and Buffering

Fabric's internal chat endpoint communicates via Server-Sent Events (SSE). The compatibility handler processes this stream using `bufio.NewScanner` `[internal/server/ollama.go:4-16]`. 

Events are unmarshaled into `restapi.FabricResponseFormat` structs `[internal/server/ollama.go:78-82]`:
```go
type FabricResponseFormat struct {
    Type    string `json:"type"`
    Format  string `json:"format"`
    Content string `json:"content"`
}
```

The handler filters for `type: "content"` payloads while propagating any error messages back to the client `[internal/server/ollama.go:4-16]`.

Sources: `[internal/server/ollama.go:4-16]`, `[internal/server/ollama.go:78-82]`

### Streaming vs Non-Streaming Modes

- **Streaming (`stream: true`)**: Sets the response header to `application/x-ndjson` and writes serialized `restapi.OllamaResponse` chunks incrementally as they arrive `[internal/server/ollama.go:51-76]`.
- **Non-Streaming (`stream: false`)**: Accumulates incoming chunks and returns a single unified JSON response payload `[internal/server/ollama.go:51-76]`.

Sources: `[internal/server/ollama.go:51-76]`

---

## URL Construction and HTTP Client

Internal self-forwarding calls are executed via `restapi.fabricChatClient`, which uses a cloned `http.DefaultTransport` with proxy disabled (`transport.Proxy = nil`) and redirect checks disabled (`http.ErrUseLastResponse`) to ensure secure loopback forwarding `[internal/server/ollama.go:194-205]`.

Sources: `[internal/server/ollama.go:194-205]`, `[internal/server/ollama_test.go:20-113]`

---

## Limitations and Considerations

- **Pattern Namespace**: The `/api/tags` endpoint maps Fabric patterns rather than physical LLM weights `[internal/server/ollama.go:23-33]`.
- **Static Metadata**: Fields like `parameter_size` and `digest` are synthetic placeholders `[internal/server/ollama.go:23-33]`.
- **Token Limits**: Context windows are bounded by `maxContextLength = 1000000` via `restapi.parseOllamaNumCtx` `[internal/server/ollama.go:181-185]`.

Sources: `[internal/server/ollama.go:23-33]`, `[internal/server/ollama.go:181-185]`

---

# Page: Content Site: Posts, Tags, and Static Pages

# Content Site: Posts, Tags, and Static Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/legacy/Install-Guide.md](web/legacy/Install-Guide.md)
- [web/legacy/enhanced-pattern-selection-update.md](web/legacy/enhanced-pattern-selection-update.md)
- [web/legacy/language-options.md](web/legacy/language-options.md)
- [web/legacy/pattern-search-implementation.md](web/legacy/pattern-search-implementation.md)
- [web/legacy/pr-1284-update.md](web/legacy/pr-1284-update.md)
- [web/legacy/pr-1319_PDF_TO_MARKDOWN_README.md](web/legacy/pr-1319_PDF_TO_MARKDOWN_README.md)
- [web/src/lib/components/contact/Contact.svelte](web/src/lib/components/contact/Contact.svelte)
- [web/src/lib/components/home/Footer.svelte](web/src/lib/components/home/Footer.svelte)
- [web/src/lib/components/posts/PostCard.svelte](web/src/lib/components/posts/PostCard.svelte)
- [web/src/lib/components/posts/PostContent.svelte](web/src/lib/components/posts/PostContent.svelte)
- [web/src/lib/components/posts/PostLayout.svelte](web/src/lib/components/posts/PostLayout.svelte)
- [web/src/lib/components/posts/PostMeta.svelte](web/src/lib/components/posts/PostMeta.svelte)
- [web/src/lib/components/posts/post-interface.ts](web/src/lib/components/posts/post-interface.ts)
- [web/src/lib/components/ui/buymeacoffee/BuyMeCoffee.svelte](web/src/lib/components/ui/buymeacoffee/BuyMeCoffee.svelte)
- [web/src/lib/components/ui/cards/card.svelte](web/src/lib/components/ui/cards/card.svelte)
- [web/src/lib/components/ui/connections/Connections.svelte](web/src/lib/components/ui/connections/Connections.svelte)
- [web/src/lib/components/ui/connections/colors.ts](web/src/lib/components/ui/connections/colors.ts)
- [web/src/lib/components/ui/connections/particle.ts](web/src/lib/components/ui/connections/particle.ts)
- [web/src/lib/components/ui/tagSearch/TagList.svelte](web/src/lib/components/ui/tagSearch/TagList.svelte)
- [web/src/lib/components/ui/tagSearch/TagSearch.svelte](web/src/lib/components/ui/tagSearch/TagSearch.svelte)
- [web/src/lib/content/posts/extract_wisdom.md](web/src/lib/content/posts/extract_wisdom.md)
- [web/src/lib/content/posts/faq.md](web/src/lib/content/posts/faq.md)
- [web/src/lib/content/posts/opinion.md](web/src/lib/content/posts/opinion.md)
- [web/src/lib/content/posts/personal-story.md](web/src/lib/content/posts/personal-story.md)
- [web/src/lib/content/posts/product-review.md](web/src/lib/content/posts/product-review.md)
- [web/src/lib/content/posts/resources.md](web/src/lib/content/posts/resources.md)
- [web/src/lib/content/posts/tips-n-tricks.md](web/src/lib/content/posts/tips-n-tricks.md)
- [web/src/lib/content/posts/tutorial.md](web/src/lib/content/posts/tutorial.md)
- [web/src/lib/content/posts/using-svelte-in-markdown.md](web/src/lib/content/posts/using-svelte-in-markdown.md)
- [web/src/lib/content/posts/welcome.md](web/src/lib/content/posts/welcome.md)
- [web/src/lib/store/chat-config.ts](web/src/lib/store/chat-config.ts)
- [web/src/lib/store/toast-store.ts](web/src/lib/store/toast-store.ts)
- [web/src/lib/utils/markdown.ts](web/src/lib/utils/markdown.ts)
- [web/src/routes/about/+page.svelte](web/src/routes/about/+page.svelte)
- [web/src/routes/contact/+page.svelte](web/src/routes/contact/+page.svelte)
- [web/src/routes/contact/contact.md](web/src/routes/contact/contact.md)
- [web/src/routes/posts/+page.ts](web/src/routes/posts/+page.ts)
- [web/src/routes/posts/[slug]/+page.svelte](web/src/routes/posts/[slug]/+page.svelte)
- [web/src/routes/posts/[slug]/+page.ts](web/src/routes/posts/[slug]/+page.ts)
- [web/src/routes/tags/+page.svelte](web/src/routes/tags/+page.svelte)
- [web/src/routes/tags/+page.ts](web/src/routes/tags/+page.ts)

</details>



## Purpose and Scope

The content site subsystem enables Fabric to serve static documentation, blog posts, resource guides, and design specifications directly from the SvelteKit frontend without requiring a backend database for content. Content is stored as Markdown (`.md`) or Svelte (`.svx`) files and compiled dynamically at build or runtime via SvelteKit module loaders.

Sources:
- [web/src/lib/utils/markdown.ts]()
- [web/src/routes/posts/[slug]/+page.svelte]()

## Markdown Blog Posts

The Fabric web application supports displaying blog posts written in Markdown. These posts are stored as files within `web/src/lib/content/posts/` and are dynamically loaded and rendered by the SvelteKit frontend.

### Post Structure and Metadata

Each blog post includes frontmatter, which is a block of metadata at the beginning of the Markdown file defining properties such as title, description, date, tags, and author. An example of a post with frontmatter can be found in `web/src/lib/content/posts/welcome.md` [web/src/lib/content/posts/welcome.md:1-12]().

Sources:
- [web/src/lib/content/posts/welcome.md:1-12]()

### Post Loading and Rendering

Posts are loaded dynamically using `import.meta.glob` within SvelteKit `load` functions [web/src/routes/posts/+page.ts]() and [web/src/routes/posts/[slug]/+page.ts](). 

The `PostContent.svelte` component [web/src/lib/components/posts/PostContent.svelte:1-37]() renders the post content. It accepts a `Post` object containing metadata and the compiled Svelte component, rendering a table of contents via `Toc.svelte` and the prose body.

```svelte
<script lang="ts">
  import PostMeta from './PostMeta.svelte';
  import type { Post } from './post-interface'
  import Spinner from '$lib/components/ui/spinner/spinner.svelte';
  import Toc from '$lib/components/ui/toc/Toc.svelte';

  export let post: Post; 
</script>

<article class="py-6">
  {#if !post?.content || !post?.metadata}
    <div class="flex min-h-[400px] items-center justify-center">
      <div class="flex items-center gap-2">
        <Spinner class="h-6 w-6" />
        <span class="text-sm text-muted-foreground">Loading post...</span>
      </div>
    </div>
  {:else}
    <div class="space-y-4 pl-8 ml-8">
      <h1 class="inline-block text-4xl font-bold inherit-colors lg:text-5xl">{post.metadata.title}</h1>
      <PostMeta data={post.metadata} />
    </div> 
    <div class="items-center py-8 mx-auto gap-8 max-w-7xl relative prose prose-slate dark:prose-invert">
      {#if typeof post.content === 'function'}
        <Toc />
        <svelte:component this={post.content} />
      {:else if typeof post.content === 'string'}
        {post.content}
      {:else}
        <div class="flex gap-2">
          <Spinner class="h-8 w-8" />
          <span class="text-sm text-muted-foreground">Loading content...</span>
        </div>
      {/if}
    </div>
  {/if}
</article>
```

Sources:
- [web/src/lib/components/posts/PostContent.svelte:1-37]()
- [web/src/routes/posts/[slug]/+page.svelte]()

### Post Layouts

The `PostLayout.svelte` component [web/src/lib/components/posts/PostLayout.svelte:1-59]() provides a common structure for blog posts. It accepts frontmatter properties as props and wraps content inside an `<article>` element using Tailwind CSS typography extensions (`prose`) and component-level `@apply` directives.

Sources:
- [web/src/lib/components/posts/PostLayout.svelte:1-59]()

### Post Cards

Blog posts are displayed as cards via components like `PostCard.svelte` [web/src/lib/components/posts/PostCard.svelte:1-50]() and `card.svelte` [web/src/lib/components/ui/cards/card.svelte:1-40](). They render the post title, description, tags, and formatted date as an interactive card linking to the full post route.

Sources:
- [web/src/lib/components/posts/PostCard.svelte:1-50]()
- [web/src/lib/components/ui/cards/card.svelte:1-40]()

## Tag Search and Filtering

The web application provides mechanisms to browse and filter blog posts by tags.

### Tag Extraction and Aggregation

The `/tags` route page loader [web/src/routes/tags/+page.ts]() loads all markdown posts, extracts unique tags from frontmatter metadata, and builds a tag-to-post mapping index passed down to the Svelte components [web/src/routes/tags/+page.svelte:1-24]().

Sources:
- [web/src/routes/tags/+page.ts]()
- [web/src/routes/tags/+page.svelte:1-24]()

### Tag Listing and Filtering UI

The `TagSearch.svelte` component [web/src/lib/components/ui/tagSearch/TagSearch.svelte:1-60]() manages user interaction for tag filtering. It uses `TagsInputField.svelte` to collect input, validates tags against `allTags`, and filters posts using reactive declarations (`$:`) matching `selectedTags` and `searchQuery`.

Tag Search and Filtering Data Flow
```mermaid
graph TD
    PageLoader["web/src/routes/tags/+page.ts"] -->|LoadAllPosts| PostData["AllPostsMetadata"]
    PostData -->|ExtractUniqueTags| TagSet["TagSetCollection"]
    TagSet --> TagSearchComp["web/src/lib/components/ui/tagSearch/TagSearch.svelte"]
    InputComponent["web/src/lib/components/ui/tagsInput/TagsInputField.svelte"] -->|BindValue| SelectedTagsState["selectedTags State"]
    SelectedTagsState --> FilterLogic["filteredPosts Reactive Statement"]
    PostData --> FilterLogic
    FilterLogic --> SearchResults["searchResults Filter"]
    SearchResults --> PostCardComp["web/src/lib/components/posts/PostCard.svelte"]
```
Sources:
- [web/src/routes/tags/+page.ts]()
- [web/src/routes/tags/+page.svelte:1-24]()
- [web/src/lib/components/ui/tagSearch/TagSearch.svelte:1-60]()

## Static Pages

Static documentation and landing views like "About" and "Contact" are rendered by dedicated Svelte route components embedding Markdown files.

### About Page

The "About" page is rendered by `web/src/routes/about/+page.svelte`, which loads and parses static README and overview markdown files.

Sources:
- [web/src/routes/about/+page.svelte]()

### Contact Page

The "Contact" page is implemented via `web/src/routes/contact/+page.svelte` [web/src/routes/contact/+page.svelte:1-21](), which imports `contact.md` [web/src/routes/contact/contact.md]() and renders it dynamically using Svelte's `<svelte:component>` primitive.

```svelte
<script>
  import Content from './contact.md'
</script>

{#if Content}
  <div class="container max-w-3xl">
    <div class="space-y-4 mx-auto py-8">
      <svelte:component this={Content} />
    </div>
  </div>
{:else}
  <div class="container py-12">
    <h1 class="mb-8 text-3xl font-bold">Sorry</h1>
    <div class="flex min-h-[400px] items-center justify-center text-center">
      <p class="text-lg font-medium">Nothing found</p>
      <p class="mt-2 text-sm text-muted-foreground">Check back later for new content.</p>
    </div>
  </div>
{/if}
```

Sources:
- [web/src/routes/contact/+page.svelte:1-21]()
- [web/src/routes/contact/contact.md]()

## Legacy Design Documents

The `web/legacy` directory preserves historical design specifications, pull request summaries, and implementation guides in Markdown format. Notable legacy documents include:
- `web/legacy/pr-1284-update.md`
- `web/legacy/pr-1319_PDF_TO_MARKDOWN_README.md`
- `web/legacy/pattern-search-implementation.md`
- `web/legacy/language-options.md`
- `web/legacy/Install-Guide.md`
- `web/legacy/enhanced-pattern-selection-update.md`

Sources:
- [web/legacy/pattern-search-implementation.md]()
- [web/legacy/Install-Guide.md]()
- [web/legacy/language-options.md]()

## Overall Content Site Architecture

Content Site Code Entity Architecture
```mermaid
graph TD
    UserBrowser["UserBrowser"] --> SvelteKitRouter["SvelteKitFrontendRouter"]

    subgraph "SvelteKitRoutes"
        SvelteKitRouter --> PostsRoute["web/src/routes/posts/+page.ts"]
        SvelteKitRouter --> SlugRoute["web/src/routes/posts/[slug]/+page.ts"]
        SvelteKitRouter --> TagsRoute["web/src/routes/tags/+page.ts"]
        SvelteKitRouter --> AboutRoute["web/src/routes/about/+page.svelte"]
        SvelteKitRouter --> ContactRoute["web/src/routes/contact/+page.svelte"]
    end

    subgraph "ComponentsAndLayouts"
        SlugRoute --> PostContentComp["web/src/lib/components/posts/PostContent.svelte"]
        PostContentComp --> PostMetaComp["web/src/lib/components/posts/PostMeta.svelte"]
        PostContentComp --> TocComp["web/src/lib/components/ui/toc/Toc.svelte"]
        TagsRoute --> TagSearchComp["web/src/lib/components/ui/tagSearch/TagSearch.svelte"]
        TagSearchComp --> TagsInputComp["web/src/lib/components/ui/tagsInput/TagsInputField.svelte"]
        TagSearchComp --> PostCardComp["web/src/lib/components/posts/PostCard.svelte"]
        AboutRoute --> PostLayoutComp["web/src/lib/components/posts/PostLayout.svelte"]
        ContactRoute --> PostLayoutComp
    end

    subgraph "ContentStore"
        PostsRoute & SlugRoute & TagsRoute --> MarkdownFiles["web/src/lib/content/posts/*.md"]
        AboutRoute --> AboutMd["web/src/routes/about/+page.svelte"]
        ContactRoute --> ContactMd["web/src/routes/contact/contact.md"]
    end
```
Sources:
- [web/src/routes/posts/+page.ts]()
- [web/src/routes/posts/[slug]/+page.ts]()
- [web/src/routes/tags/+page.ts]()
- [web/src/routes/about/+page.svelte]()
- [web/src/routes/contact/+page.svelte]()
- [web/src/lib/components/posts/PostContent.svelte]()
- [web/src/lib/components/ui/tagSearch/TagSearch.svelte]()
- [web/src/lib/components/posts/PostLayout.svelte]()
- [web/src/routes/contact/contact.md]()

---

# Page: Automated Version Management and Release System

# Automated Version Management and Release System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [cmd/fabric/version.go](cmd/fabric/version.go)
- [cmd/generate_changelog/changelog.db](cmd/generate_changelog/changelog.db)
- [cmd/generate_changelog/internal/config/config.go](cmd/generate_changelog/internal/config/config.go)
- [cmd/generate_changelog/main.go](cmd/generate_changelog/main.go)
- [cmd/generate_changelog/util/token.go](cmd/generate_changelog/util/token.go)
- [docs/Automated-ChangeLog.md](docs/Automated-ChangeLog.md)
- [docs/Automated-Changelog-Usage.md](docs/Automated-Changelog-Usage.md)
- [nix/pkgs/fabric/gomod2nix.toml](nix/pkgs/fabric/gomod2nix.toml)
- [nix/pkgs/fabric/version.nix](nix/pkgs/fabric/version.nix)

</details>



This page documents Fabric's automated versioning, changelog generation, and release publication pipeline [cmd/generate_changelog/changelog.db:4-43](), [.github/workflows/update-version-and-create-tag.yml:1-135](). This system coordinates multiple complex components—Git history walking (`git.Walker`), GitHub API integration (`github.Client`), SQLite-based cache management (`cache.Cache`), AI-powered summarization (`SummarizeVersionContent`), and multi-phase CI/CD workflows—to transform every merge into `main` into a versioned, documented, and published release without manual intervention [cmd/fabric/version.go:3-3](), [nix/pkgs/fabric/version.nix:1-1]().

The system's complexity stems from:
- **Stateful cache synchronization** — A SQLite database (`changelog.db`) maintains version history, PR metadata, and commit mappings [cmd/generate_changelog/changelog.db:1-43]().
- **Two-phase PR workflow** — PRs are pre-processed via `--incoming-pr` into an `incoming/` directory, then aggregated during release via `--process-prs`, coordinating file system state with git operations [.github/workflows/update-version-and-create-tag.yml:92-97]().
- **Dual version source** — Version strings propagate from computed git tags through `cmd/fabric/version.go` (Go source) and `nix/pkgs/fabric/version.nix` (Nix package) [cmd/fabric/version.go:3-3](), [nix/pkgs/fabric/version.nix:1-1]().
- **CI/CD Event Chaining** — A `repository_dispatch` pattern connects the version-bumping workflow to the binary release workflow [.github/workflows/release.yml:4-5]().

For detailed treatment of individual subsystems, see the child pages:
- [Version System Overview](#8.1) — Explain the multi-ecosystem version management (Go, Nix) and automatic patch increment workflow. Current version is `v1.4.567` [cmd/fabric/version.go:3-3](), [nix/pkgs/fabric/version.nix:1-1]().
- [Changelog Generation Architecture](#8.2) — Document the `generate_changelog` tool architecture, CLI entrypoint and config, data collection strategies, and the dual-phase workflow (incoming vs. release).
- [Git History Processing](#8.3) — Explain the `git.Walker` component, commit parsing, version detection, and merge commit handling.
- [GitHub API Integration](#8.4) — Document GitHub API usage for PR data fetching (REST and GraphQL), token handling, rate limiting, and fork handling.
- [Changelog Caching System](#8.5) — Document the SQLite-based cache (`changelog.db`), its schema, and the incremental update strategy [cmd/generate_changelog/changelog.db:4-43]().
- [Incoming PR Workflow](#8.6) — Explain the pre-processing workflow for individual PRs (`--incoming-pr`), the `incoming/*.txt` file system, `commitAndPushIncoming`, and the `--closed-ok` flag.
- [Release Aggregation and AI Summarization](#8.7) — Document the `--process-prs` workflow, AI-powered summarization via `SummarizeVersionContent`, `unreleased_content_hash` deduplication, and release description updates.
- [CI/CD Workflows](#8.8) — Document the GitHub Actions workflows for version updates, tag creation, automated releases, and pattern artifact packaging [.github/workflows/update-version-and-create-tag.yml:1-135](), [.github/workflows/release.yml:1-57]().

Sources: [cmd/fabric/version.go:1-3](), [nix/pkgs/fabric/version.nix:1-1](), [cmd/generate_changelog/changelog.db:4-43](), [.github/workflows/update-version-and-create-tag.yml:1-135]()

---

## End-to-End Release Pipeline

Every non-trivial push to `main` triggers a fully automated chain from version bump through binary publication. The `update-version-and-create-tag.yml` workflow handles versioning and changelog aggregation, dispatches an event that triggers `release.yml`, which runs GoReleaser and then updates the GitHub Release body via `ReleaseManager` [.github/workflows/update-version-and-create-tag.yml:127-135](), [.github/workflows/release.yml:1-57]().

Title: "Complete release pipeline: trigger path from PR merge through binary publication"
```mermaid
flowchart TD
    PRMERGE["PR_merged_to_main"]
    VERSIONWF["update-version-and-create-tag.yml"]
    CHECKOUT["actions/checkout@v6"]
    GITCONFIG["git_config_user.name/email"]
    GETTAG["git_tag_sort"]
    INCRPATCH["Increment_patch_version"]
    WRITEVGO["Update_cmd/fabric/version.go"]
    WRITEVNIX["Update_nix/pkgs/fabric/version.nix"]
    CHANGELOGCMD["go_run_generate_changelog"]
    GITCOMMIT["git_commit_chore"]
    GITTAG["git_tag_vX.Y.Z"]
    DISPATCH["curl_repository_dispatch"]
    RELEASEWF["release.yml"]
    GORELEASER["goreleaser_release"]
    LDFLAGS["ldflags_embed"]
    GHRELEASE["GitHub_Release_created"]
    UPDATEDESC["update_release_description"]
    GHRELEASEBODY["GitHub_Release_body_updated"]

    PRMERGE --> VERSIONWF
    VERSIONWF --> CHECKOUT
    CHECKOUT --> GITCONFIG
    GITCONFIG --> GETTAG
    GETTAG --> INCRPATCH
    INCRPATCH --> WRITEVGO
    INCRPATCH --> WRITEVNIX
    WRITEVGO --> CHANGELOGCMD
    WRITEVNIX --> CHANGELOGCMD
    CHANGELOGCMD --> GITCOMMIT
    GITCOMMIT --> GITTAG
    GITTAG --> DISPATCH
    DISPATCH --> RELEASEWF
    RELEASEWF --> GORELEASER
    GORELEASER --> LDFLAGS
    LDFLAGS --> GHRELEASE
    GHRELEASE --> UPDATEDESC
    UPDATEDESC --> GHRELEASEBODY
```

Sources: [.github/workflows/update-version-and-create-tag.yml:31-135](), [.github/workflows/release.yml:30-57](), [cmd/fabric/version.go:3-3](), [nix/pkgs/fabric/version.nix:1-1]()

---

## Version String Propagation

The canonical version string is computed from the latest git tag by incrementing its patch component [.github/workflows/update-version-and-create-tag.yml:57-73](). It is then written to two files by the version bump workflow and embedded in the compiled binary by GoReleaser at link time [.goreleaser.yaml:20-26](). The current project version is defined in `cmd/fabric/version.go` as `v1.4.567` [cmd/fabric/version.go:3-3]() and in `nix/pkgs/fabric/version.nix` [nix/pkgs/fabric/version.nix:1-1](). For details, see [Version System Overview](#8.1).

Title: "Version string flow from git tag to binary and Nix package"
```mermaid
flowchart LR
    CALCTAG["Computed_new_tag_vX.Y.Z"]
    VERSIONGO["cmd/fabric/version.go"]
    VERSIONNIX["nix/pkgs/fabric/version.nix"]
    LDFLAGS[".goreleaser.yaml_ldflags"]
    BINARY["fabric_binary"]
    NIXPKG["Nix_package_flake.nix"]

    CALCTAG --> VERSIONGO
    CALCTAG --> VERSIONNIX
    VERSIONGO --> LDFLAGS
    LDFLAGS --> BINARY
    VERSIONNIX --> NIXPKG
```

The GoReleaser `ldflags` embed version metadata into the binary:

| ldflag variable | GoReleaser template value [.goreleaser.yaml:20-26]() |
|---|---|
| `main.version` | `{{.Version}}` |
| `main.commit` | `{{.ShortCommit}}` |
| `main.date` | `{{.Date}}` |
| `main.tag` | `{{.Tag}}` |

Sources: [cmd/fabric/version.go:1-3](), [nix/pkgs/fabric/version.nix:1-1](), [.goreleaser.yaml:20-26]()

---

## The `generate_changelog` Tool

`cmd/generate_changelog` is a standalone CLI utility defined in `cmd/generate_changelog` that runs in multiple modes during release operations [.github/workflows/update-version-and-create-tag.yml:96](). It manages the local `CHANGELOG.md` file by prepending new version blocks and managing the SQLite cache (`changelog.db`) [cmd/generate_changelog/changelog.db:4-43](). For details on its architecture and operating modes, see [Changelog Generation Architecture](#8.2), [Incoming PR Workflow](#8.6), and [Release Aggregation and AI Summarization](#8.7).

Sources: [cmd/generate_changelog/changelog.db:4-43](), [.github/workflows/update-version-and-create-tag.yml:96]()

---

## Code Entity Space to System Architecture

This diagram maps specific code components to their roles within the automated release architecture, bridging natural language spaces to code entities.

Title: "Code Entity Space to System Architecture"
```mermaid
flowchart TD
    subgraph GitGitHubInteraction["Git and GitHub Interaction"]
        GitWalker["git.Walker"]
        GitHubClient["github.Client"]
    end

    subgraph ChangelogGenerationCore["Changelog Generation Core"]
        Generator["changelog.Generator"]
        Cache["cache.Cache"]
        Config["config.Config"]
    end

    subgraph AIReleaseManagement["AI and Release Management"]
        SummarizeVersionContent["changelog.SummarizeVersionContent"]
        ReleaseManager["changelog.ReleaseManager"]
    end

    Config --> Generator
    GitWalker --> Generator
    GitHubClient --> Generator
    Cache --> Generator
    SummarizeVersionContent --> Generator
    Generator --> ReleaseManager
```

Sources: [cmd/generate_changelog/changelog.db:4-43]()

---

## GitHub Actions Workflows Orchestration

Three primary GitHub Actions workflows coordinate to implement the automated release pipeline. For comprehensive configuration details, see [CI/CD Workflows](#8.8).

| Workflow | File | Trigger condition | Concurrency |
|---|---|---|---|
| Version Bump & Tag | `.github/workflows/update-version-and-create-tag.yml` | `push` to `main` (path-filtered) [.github/workflows/update-version-and-create-tag.yml:4-15]() | `group: version-update` [.github/workflows/update-version-and-create-tag.yml:20-22]() |
| Go Release | `.github/workflows/release.yml` | `repository_dispatch` or `v*` tag push [.github/workflows/release.yml:3-8]() | Default |
| Go Build (CI) | `.github/workflows/ci.yml` | `push` or `pull_request` to `main` [.github/workflows/ci.yml:3-10]() | Default |
| Patterns Artifact | `.github/workflows/patterns.yaml` | `push` to `data/patterns/**` [.github/workflows/patterns.yaml:3-6]() | Default |

Sources: [.github/workflows/update-version-and-create-tag.yml:1-23](), [.github/workflows/release.yml:1-10](), [.github/workflows/ci.yml:1-15](), [.github/workflows/patterns.yaml:1-8]()

---

# Page: Version System Overview

# Version System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [cmd/fabric/version.go](cmd/fabric/version.go)
- [cmd/generate_changelog/changelog.db](cmd/generate_changelog/changelog.db)
- [nix/pkgs/fabric/gomod2nix.toml](nix/pkgs/fabric/gomod2nix.toml)
- [nix/pkgs/fabric/version.nix](nix/pkgs/fabric/version.nix)

</details>



This document explains Fabric's multi-ecosystem version management architecture, which coordinates version tracking across Go and Nix build environments, and outlines the automated patch increment and changelog workflow. The system anchors its runtime state and package derivations around the current version string `v1.4.567`.

---

## Dual Version Storage Architecture

Fabric maintains version state in two distinct configuration ecosystems to support native Go compilation and reproducible Nix flake derivations.

Title: "VersionStorageAndBuildIntegration"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        GoVersionConcept["GoRuntimeVersion"]
        NixDerivationConcept["NixPackageVersion"]
    end

    subgraph "CodeEntitySpace"
        GoVersionFile["cmd/fabric/version.go"]
        NixVersionFile["nix/pkgs/fabric/version.nix"]
        GoReleaserConfig[".goreleaser.yaml"]
        ChangelogTool["cmd/generate_changelog"]
    end

    subgraph "OutputArtifacts"
        Binary["fabric_binary"]
        Derivation["nix_derivation"]
        ReleaseDoc["CHANGELOG.md"]
    end

    GoVersionConcept -->|"stored_in"| GoVersionFile
    NixDerivationConcept -->|"stored_in"| NixVersionFile
    GoVersionFile -->|"injected_via_ldflags"| GoReleaserConfig
    GoReleaserConfig -->|"builds"| Binary
    NixVersionFile -->|"defines_name"| Derivation
    ChangelogTool -->|"updates"| ReleaseDoc
```

Sources:
- [nix/pkgs/fabric/version.nix:1-1]()
- [cmd/fabric/version.go:1-3]()

---

## Go Version Storage

The Go runtime version is tracked as a package-level variable within `cmd/fabric/version.go` [cmd/fabric/version.go:1-3](). Keeping this file isolated from execution logic allows external CI/CD workflows and release tooling to update version strings cleanly.

The version string bound to `version` in `cmd/fabric/version.go`:
- Is embedded directly into compiled binaries at build time [cmd/fabric/version.go:3]().
- Can be overridden via `-X main.version` linker flags specified in GoReleaser configuration [.goreleaser.yaml:22]().
- Serves as the primary source of truth during CLI version queries (`fabric --version`).

Sources:
- [cmd/fabric/version.go:1-3]()
- [.goreleaser.yaml:20-27]()

---

## Nix Version Storage and Ecosystem Synchronization

Nix package definitions store the version string without the standard `v` prefix in `nix/pkgs/fabric/version.nix` [nix/pkgs/fabric/version.nix:1-1](). This file is consumed by the Nix Flake to construct package derivations.

Dependency hashes and precise Go module mapping are maintained in `gomod2nix.toml`, which guarantees reproducible builds [.github/workflows/update-version-and-create-tag.yml:88-91]().

### Go Version Requirements
The Nix ecosystem configuration pins the necessary Nixpkgs release to satisfy `go.mod` requirements, ensuring compatibility across build targets [.github/workflows/update-version-and-create-tag.yml:36-38]().

Sources:
- [nix/pkgs/fabric/version.nix:1-1]()
- [nix/pkgs/fabric/gomod2nix.toml:1-155]()
- [.github/workflows/update-version-and-create-tag.yml:36-91]()

---

## Automated Version Management and Release Workflow

Version bumps and changelog aggregation are driven by the `generate_changelog` tooling, which persists commit history and PR mappings in an embedded SQLite store (`cmd/generate_changelog/changelog.db`). The orchestration of version updates, tagging, and release descriptions is automated via GitHub Actions workflows [.github/workflows/update-version-and-create-tag.yml:1-135]().

Title: "ChangelogDatabaseAndReleaseManager"
```mermaid
erDiagram
    "versions" ||--o{ "commits" : "contains"
    "pull_requests" ||--o{ "commits" : "linked_to"
    "pull_requests" ||--o{ "commit_pr_mapping" : "maps"
    
    "versions" {
        TEXT name PK
        DATETIME date
        TEXT ai_summary
    }
    "commits" {
        TEXT sha PK
        TEXT version FK
        INTEGER pr_number FK
        TEXT message
    }
    "pull_requests" {
        INTEGER number PK
        TEXT title
        TEXT author
    }

    "ReleaseManager" {
        cache cache_pointer
        string githubToken
        string owner
        string repo
    }

    "ReleaseManager" o-- "versions" : "UpdateReleaseDescription"
```

Sources:
- [cmd/generate_changelog/changelog.db:1-43]()

### Database Schema Details
The persistent layer located at `cmd/generate_changelog/changelog.db` organizes version history using relational tables:
- `versions`: Tracks version identifiers, release timestamps, and stored AI summaries [cmd/generate_changelog/changelog.db:33-40]().
- `commits`: Links individual commit hashes to specific versions and pull request numbers [cmd/generate_changelog/changelog.db:22-33]().
- `pull_requests`: Records merged PR metadata such as authors, titles, and URLs [cmd/generate_changelog/changelog.db:10-22]().
- `commit_pr_mapping`: Maintains fast index lookups between `commit_sha` and `pr_number` [cmd/generate_changelog/changelog.db:4-9]().

Recent release milestones include adding StandardCompute as an OpenAI-compatible provider in v1.4.567 [CHANGELOG.md:3-10](), adding llm.buzz as an OpenAI-compatible provider in v1.4.566 [CHANGELOG.md:11-16](), and adding UberLLM as an OpenAI-compatible provider in v1.4.565 [CHANGELOG.md:17-24]().

Sources:
- [cmd/generate_changelog/changelog.db:1-43]()
- [CHANGELOG.md:1-25]()

---

## Summary of Version Files

| File Path | Role | Format |
|-----------|------|--------|
| `cmd/fabric/version.go` | Runtime version display | Go variable assignment `var version = "v1.4.567"` [cmd/fabric/version.go:1-3]() |
| `nix/pkgs/fabric/version.nix` | Nix package definition | Plain string `"1.4.567"` [nix/pkgs/fabric/version.nix:1-1]() |
| `CHANGELOG.md` | Human-readable release ledger | Markdown headers and bullet lists [CHANGELOG.md:1-10]() |
| `cmd/generate_changelog/changelog.db` | Release automation state | Relational SQLite database [cmd/generate_changelog/changelog.db:1-43]() |

Sources:
- [cmd/fabric/version.go:1-3]()
- [nix/pkgs/fabric/version.nix:1-1]()
- [CHANGELOG.md:1-10]()
- [cmd/generate_changelog/changelog.db:1-43]()

---

# Page: Changelog Generation Architecture

# Changelog Generation Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/generate_changelog/internal/cache/cache.go](cmd/generate_changelog/internal/cache/cache.go)
- [cmd/generate_changelog/internal/changelog/generator.go](cmd/generate_changelog/internal/changelog/generator.go)
- [cmd/generate_changelog/internal/changelog/merge_detection_test.go](cmd/generate_changelog/internal/changelog/merge_detection_test.go)
- [cmd/generate_changelog/internal/changelog/processing.go](cmd/generate_changelog/internal/changelog/processing.go)
- [cmd/generate_changelog/internal/config/config.go](cmd/generate_changelog/internal/config/config.go)
- [cmd/generate_changelog/internal/git/walker.go](cmd/generate_changelog/internal/git/walker.go)
- [cmd/generate_changelog/internal/github/client.go](cmd/generate_changelog/internal/github/client.go)
- [cmd/generate_changelog/internal/github/email_test.go](cmd/generate_changelog/internal/github/email_test.go)
- [cmd/generate_changelog/internal/github/types.go](cmd/generate_changelog/internal/github/types.go)
- [cmd/generate_changelog/main.go](cmd/generate_changelog/main.go)
- [cmd/generate_changelog/util/token.go](cmd/generate_changelog/util/token.go)
- [docs/Automated-ChangeLog.md](docs/Automated-ChangeLog.md)
- [docs/Automated-Changelog-Usage.md](docs/Automated-Changelog-Usage.md)

</details>



## Purpose and Scope

This page describes the technical architecture of the `generate_changelog` tool [cmd/generate_changelog/main.go:1-28](). It covers how the tool's core subsystems—including `changelog.Generator` [cmd/generate_changelog/internal/changelog/generator.go:18-25](), `git.Walker` [cmd/generate_changelog/internal/git/walker.go:32-34](), `cache.Cache` [cmd/generate_changelog/internal/cache/cache.go:15-17](), and `github.Client` [cmd/generate_changelog/internal/github/client.go:17-23]()—are instantiated at the `main.go` entry point [cmd/generate_changelog/main.go:105-117](), how CLI flags route to distinct code paths, and how the dual-phase workflow (`--incoming-pr` vs. `--process-prs`) manages pull request data collection, caching, and release aggregation.

Sources: [cmd/generate_changelog/main.go:1-28](), [cmd/generate_changelog/internal/changelog/generator.go:18-25](), [cmd/generate_changelog/internal/git/walker.go:32-34](), [cmd/generate_changelog/internal/cache/cache.go:15-17](), [cmd/generate_changelog/internal/github/client.go:17-23](), [cmd/generate_changelog/main.go:105-117]()

---

## Tool Overview and Operational Modes

`generate_changelog` is a standalone Go utility that parses git commit history, communicates with the GitHub REST and GraphQL APIs, and maintains `CHANGELOG.md` [cmd/generate_changelog/main.go:20-28](). The architecture implements a **dual-phase workflow** that separates individual PR pre-processing from bulk release aggregation, preventing merge conflicts during concurrent development [docs/Automated-Changelog-Usage.md:5-7]().

### Operational Modes (Mutually Exclusive CLI Flags)

| Mode | Flag | Entry Function | Phase |
|---|---|---|---|
| Regenerate full changelog | *(none)* | `generator.Generate()` [cmd/generate_changelog/internal/changelog/generator.go:63-73]() | — |
| Pre-process one PR | `--incoming-pr <number>` [cmd/generate_changelog/main.go:42]() | `generator.ProcessIncomingPR()` [cmd/generate_changelog/internal/changelog/processing.go:72-116]() | Phase 1 |
| Aggregate PRs into a release | `--process-prs <version>` [cmd/generate_changelog/main.go:43]() | `generator.CreateNewChangelogEntry()` [cmd/generate_changelog/internal/changelog/processing.go:118-210]() | Phase 2 |
| Sync/validate SQLite DB | `--sync-db` [cmd/generate_changelog/main.go:46]() | `generator.SyncDatabase()` [cmd/generate_changelog/main.go:75-77]() | — |
| Update GitHub release text | `--release <version>` [cmd/generate_changelog/main.go:47]() | `releaseManager.UpdateReleaseDescription()` [cmd/generate_changelog/main.go:79-86]() | — |

Sources: [cmd/generate_changelog/main.go:30-49](), [cmd/generate_changelog/internal/changelog/processing.go:72-116](), [cmd/generate_changelog/internal/changelog/processing.go:118-210](), [cmd/generate_changelog/internal/changelog/generator.go:63-73]()

---

## Dual-Phase Workflow Architecture

The tool splits changelog generation into two distinct workflows:

1. **Phase 1: Pre-processing (`--incoming-pr`)**
   * Developers run `generate_changelog --incoming-pr NNNN` on feature branches [docs/Automated-Changelog-Usage.md:15-23]().
   * Validates PR existence, open state, and mergeability via `GetPRValidationDetails()` [cmd/generate_changelog/internal/github/client.go:104-119]().
   * The `--closed-ok` flag bypasses open-state checks when processing already closed or merged PRs [cmd/generate_changelog/main.go:48](), [cmd/generate_changelog/internal/config/config.go:21]().
   * Formats the PR entry and optionally summarizes via `SummarizeVersionContent()` [cmd/generate_changelog/internal/changelog/processing.go:90-96]().
   * Writes the resulting markdown snippet to `incoming/{PR#}.txt` [cmd/generate_changelog/internal/changelog/processing.go:102-109]().

2. **Phase 2: Release Aggregation (`--process-prs`)**
   * CI/CD workflows invoke `generate_changelog --process-prs vX.Y.Z` during release tagging [docs/Automated-Changelog-Usage.md:93-98]().
   * Scans and reads all files matching `incoming/*.txt` [cmd/generate_changelog/internal/changelog/processing.go:120-138]().
   * Fetches underlying commit information via `github.Client.GetPRWithCommits()` [cmd/generate_changelog/internal/github/client.go:122-130]().
   * Appends direct commits since the last release via `getDirectCommitsSinceLastRelease()` [cmd/generate_changelog/internal/changelog/processing.go:167-170]().
   * Prepends the structured version block to `CHANGELOG.md` [cmd/generate_changelog/internal/changelog/processing.go:189-194]().

### Diagram: Dual-Phase Changelog Workflow (Natural Language to Code Entity Space)

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant PR1 as "PRBranch1640"
    participant CI as "CICDWorkflow"
    participant Main as "MainBranch"
    participant Gen as "changelog.Generator"
    participant DB as "cache.Cache"

    Dev->>PR1: "git checkout -b feature-1640"
    Dev->>PR1: "generate_changelog --incoming-pr 1640 --closed-ok"
    PR1->>Gen: "ProcessIncomingPR(1640)"
    Gen->>Gen: "validatePRState(1640)"
    Gen->>Gen: "validateGitStatus()"
    Gen->>Gen: "ghClient.GetPRWithCommits(1640)"
    Gen->>Gen: "formatPR(pr)"
    Gen->>Gen: "SummarizeVersionContent(content)"
    Gen->>PR1: "os.WriteFile(incoming/1640.txt)"
    Gen->>Gen: "commitAndPushIncoming(1640, filename)"
    PR1->>Main: "Merge PR #1640 (includes incoming/1640.txt)"

    CI->>Main: "generate_changelog --process-prs v1.4.262"
    Main->>Gen: "CreateNewChangelogEntry(v1.4.262)"
    Gen->>Gen: "filepath.Glob(incoming/*.txt)"
    Gen->>Gen: "os.ReadFile(file)"
    Gen->>Gen: "ghClient.GetPRWithCommits(prNum)"
    Gen->>Gen: "getDirectCommitsSinceLastRelease()"
    Gen->>Gen: "calculateVersionDate(fetchedPRs)"
    Gen->>Gen: "insertVersionAtTop(entry)"
    Gen->>DB: "SavePRBatch(fetchedPRs)"
    Gen->>DB: "SaveCommitPRMappings(fetchedPRs)"
    Gen->>DB: "SaveCommit(commit, version)"
    Gen->>Gen: "cleanIncomingDir()"
    Gen->>Gen: "commitAndPushRelease(version)"
    Gen->>Main: "Remove incoming/*.txt files"
```

Sources: [cmd/generate_changelog/internal/changelog/processing.go:72-210](), [docs/Automated-Changelog-Usage.md:1-150](), [cmd/generate_changelog/main.go:48](), [cmd/generate_changelog/internal/cache/cache.go:114-155]()

---

## Entry Point (`main.go`) and Configuration System

The `main` package uses `spf13/cobra` to configure the command-line interface [cmd/generate_changelog/main.go:13](). Flags are bound directly to fields on the `config.Config` struct [cmd/generate_changelog/internal/config/config.go:3-22]().

### Flag-to-Config Field Mapping

| CLI Flag | Config Field | Default Value | Purpose |
|---|---|---|---|
| `--repo` [cmd/generate_changelog/main.go:31]() | `RepoPath` [cmd/generate_changelog/internal/config/config.go:4]() | `.` | Target git repository path |
| `--output` [cmd/generate_changelog/main.go:32]() | `OutputFile` [cmd/generate_changelog/internal/config/config.go:5]() | `""` (stdout) | Destination markdown file |
| `--cache` [cmd/generate_changelog/main.go:36]() | `CacheFile` [cmd/generate_changelog/internal/config/config.go:9]() | `./cmd/generate_changelog/changelog.db` | SQLite cache path |
| `--token` [cmd/generate_changelog/main.go:39]() | `GitHubToken` [cmd/generate_changelog/internal/config/config.go:12]() | `""` | GitHub personal access token |
| `--ai-summarize` [cmd/generate_changelog/main.go:41]() | `EnableAISummary` [cmd/generate_changelog/internal/config/config.go:14]() | `false` | Invoke Fabric AI summary |
| `--incoming-pr` [cmd/generate_changelog/main.go:42]() | `IncomingPR` [cmd/generate_changelog/internal/config/config.go:15]() | `0` | Pre-process specific PR number |
| `--process-prs` [cmd/generate_changelog/main.go:43]() | `ProcessPRsVersion` [cmd/generate_changelog/internal/config/config.go:16]() | `""` | Aggregate incoming files for version |
| `--incoming-dir` [cmd/generate_changelog/main.go:44]() | `IncomingDir` [cmd/generate_changelog/internal/config/config.go:17]() | `./cmd/generate_changelog/incoming` | Directory storing incoming txt files |
| `--closed-ok` [cmd/generate_changelog/main.go:48]() | `ClosedOK` [cmd/generate_changelog/internal/config/config.go:21]() | `false` | Allow closed/merged PR processing |

Token resolution checks explicit flags, followed by `GITHUB_TOKEN` and `GH_TOKEN` environment variables via `util.GetTokenFromEnv()` [cmd/generate_changelog/util/token.go:23-31]().

Sources: [cmd/generate_changelog/main.go:30-49](), [cmd/generate_changelog/internal/config/config.go:3-22](), [cmd/generate_changelog/util/token.go:23-31]()

---

## Command Routing and Execution Flow

The `run` function validates flag exclusivity before instantiating the `changelog.Generator` [cmd/generate_changelog/main.go:51-66]().

### Diagram: CLI Command Routing Logic (Natural Language to Code Entity Space)

```mermaid
flowchart TD
    run["run(cmd,args)"]
    ex1{"cfg.IncomingPR > 0 AND cfg.ProcessPRsVersion != \"\""}
    errMutex["return error: mutually exclusive"]
    checkIncoming{"cfg.IncomingPR > 0"}
    checkProcess{"cfg.ProcessPRsVersion != \"\""}
    checkSync{"cfg.SyncDB"}
    checkRelease{"cfg.Release != \"\""}

    ProcessIncomingPR["generator.ProcessIncomingPR()"]
    CreateNewChangelogEntry["generator.CreateNewChangelogEntry()"]
    SyncDatabase["generator.SyncDatabase()"]
    UpdateReleaseDescription["releaseManager.UpdateReleaseDescription()"]
    Generate["generator.Generate()"]

    run --> ex1
    ex1 -->|"true"| errMutex
    ex1 -->|"false"| checkIncoming
    checkIncoming -->|"yes"| ProcessIncomingPR
    checkIncoming -->|"no"| checkProcess
    checkProcess -->|"yes"| CreateNewChangelogEntry
    checkProcess -->|"no"| checkSync
    checkSync -->|"yes"| SyncDatabase
    checkSync -->|"no"| checkRelease
    checkRelease -->|"yes"| UpdateReleaseDescription
    checkRelease -->|"no"| Generate
```

Sources: [cmd/generate_changelog/main.go:51-103]()

---

## Core Subsystem Architecture and Code Entities

### `changelog.Generator`
The core orchestrator defined in `generator.go` [cmd/generate_changelog/internal/changelog/generator.go:18-25](). It coordinates data collection, repository walking, and cache synchronization. `changelog.New()` initializes the git walker, GitHub client, and SQLite cache [cmd/generate_changelog/internal/changelog/generator.go:27-61]().

### `git.Walker`
Wraps repository introspection via `go-git` [cmd/generate_changelog/internal/git/walker.go:32-34](). It retrieves tags, walks commit history, and parses version update patterns.
* `GetLatestTag()`: Returns the most recent tag by committer date [cmd/generate_changelog/internal/git/walker.go:46-84]().
* `WalkCommitsSinceTag(tagName)`: Walks commits from a given tag to HEAD [cmd/generate_changelog/internal/git/walker.go:87-160]().
* `WalkHistory()`: Builds a full map of versions and associated commits [cmd/generate_changelog/internal/git/walker.go:162-233]().

### `cache.Cache`
A SQLite-backed persistence layer located at `cache.Cache` [cmd/generate_changelog/internal/cache/cache.go:15-17](). It caches versions, commits, pull request payloads, and metadata tables (`metadata`, `versions`, `commits`, `pull_requests`, `commit_pr_mapping`) [cmd/generate_changelog/internal/cache/cache.go:37-86]().

### `github.Client`
Encapsulates GitHub REST and GraphQL interactions using `go-github` and `go-graphql-client` [cmd/generate_changelog/internal/github/client.go:17-23](). It provides concurrent batch fetching for pull requests and lightweight state validation [cmd/generate_changelog/internal/github/client.go:52-119]().

Sources: [cmd/generate_changelog/internal/changelog/generator.go:18-61](), [cmd/generate_changelog/internal/git/walker.go:32-233](), [cmd/generate_changelog/internal/cache/cache.go:15-86](), [cmd/generate_changelog/internal/github/client.go:17-130]()

---

## Subsystem Assembly Diagram

### Diagram: Data Flow Architecture with Code Entities

```mermaid
graph TB
    subgraph "EntryPoint"
        mainGo["main.go"]
        ConfigStruct["config.Config"]
    end

    subgraph "CoreOrchestrator"
        GeneratorStruct["changelog.Generator"]
        collectData["Generator.collectData()"]
        fetchPRs["Generator.fetchPRs()"]
        ProcessIncomingPR["Generator.ProcessIncomingPR()"]
        CreateNewChangelogEntry["Generator.CreateNewChangelogEntry()"]
    end

    subgraph "DataCollectionLayer"
        GitWalkerStruct["git.Walker"]
        WalkHistory["Walker.WalkHistory()"]
        WalkCommitsSinceTag["Walker.WalkCommitsSinceTag()"]
        GetLatestTag["Walker.GetLatestTag()"]
        GHClientStruct["github.Client"]
        FetchPRsMethod["Client.FetchPRs()"]
        GetPRWithCommits["Client.GetPRWithCommits()"]
        GetPRValidationDetails["Client.GetPRValidationDetails()"]
    end

    subgraph "PersistenceLayer"
        CacheStruct["cache.Cache"]
        GetVersions["Cache.GetVersions()"]
        SaveVersion["Cache.SaveVersion()"]
        GetPR["Cache.GetPR()"]
        SavePRBatch["Cache.SavePRBatch()"]
        SaveCommitPRMappings["Cache.SaveCommitPRMappings()"]
        SaveCommit["Cache.SaveCommit()"]
        SetLastProcessedTag["Cache.SetLastProcessedTag()"]
    end

    subgraph "ExternalSystems"
        SQLiteDB["changelog.db"]
        GitHubAPI["api.github.com"]
        GitRepo["Local Git Repository"]
    end

    subgraph "FileSystemOutputs"
        IncomingDir["incoming/{PR}.txt"]
        ChangelogMD["CHANGELOG.md"]
    end

    mainGo --> ConfigStruct
    mainGo --> GeneratorStruct
    GeneratorStruct --> GitWalkerStruct
    GeneratorStruct --> GHClientStruct
    GeneratorStruct --> CacheStruct
    
    collectData --> GitWalkerStruct
    collectData --> CacheStruct
    collectData --> WalkHistory
    collectData --> GetVersions
    collectData --> WalkCommitsSinceTag
    collectData --> GetLatestTag
    collectData --> SaveVersion
    collectData --> SaveCommit
    collectData --> SetLastProcessedTag

    fetchPRs --> CacheStruct
    fetchPRs --> GHClientStruct
    fetchPRs --> GetPR
    fetchPRs --> FetchPRsMethod
    fetchPRs --> GetPRWithCommits
    fetchPRs --> SavePRBatch
    
    ProcessIncomingPR --> GHClientStruct
    ProcessIncomingPR --> GetPRValidationDetails
    ProcessIncomingPR --> GetPRWithCommits
    ProcessIncomingPR --> IncomingDir
    
    CreateNewChangelogEntry --> IncomingDir
    CreateNewChangelogEntry --> GHClientStruct
    CreateNewChangelogEntry --> GetPRWithCommits
    CreateNewChangelogEntry --> ChangelogMD
    CreateNewChangelogEntry --> CacheStruct
    CreateNewChangelogEntry --> SavePRBatch
    CreateNewChangelogEntry --> SaveCommitPRMappings
    CreateNewChangelogEntry --> SaveCommit

    GitWalkerStruct --> GitRepo
    GHClientStruct --> GitHubAPI
    CacheStruct --> SQLiteDB
    GeneratorStruct -.writes.-> IncomingDir
    GeneratorStruct -.writes.-> ChangelogMD
```

Sources: [cmd/generate_changelog/internal/changelog/generator.go:18-194](), [cmd/generate_changelog/internal/cache/cache.go:19-95](), [cmd/generate_changelog/internal/github/client.go:17-50](), [cmd/generate_changelog/main.go:1-117](), [cmd/generate_changelog/internal/changelog/processing.go:72-210]()

---

## AI Summarization Integration

When `EnableAISummary` is set, the generator passes content through `SummarizeVersionContent()` [cmd/generate_changelog/internal/changelog/processing.go:90-96]() to produce professional summaries.

* **Trigger**: Enabled via `--ai-summarize` [cmd/generate_changelog/main.go:41]().
* **Validation**: `checkForAIError()` validates responses before replacing raw descriptions [cmd/generate_changelog/internal/changelog/processing.go:93-95]().

Sources: [cmd/generate_changelog/internal/changelog/processing.go:89-96](), [cmd/generate_changelog/main.go:41]()

---

# Page: Git History Processing

# Git History Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/generate_changelog/internal/cache/cache.go](cmd/generate_changelog/internal/cache/cache.go)
- [cmd/generate_changelog/internal/changelog/generator.go](cmd/generate_changelog/internal/changelog/generator.go)
- [cmd/generate_changelog/internal/changelog/merge_detection_test.go](cmd/generate_changelog/internal/changelog/merge_detection_test.go)
- [cmd/generate_changelog/internal/changelog/processing.go](cmd/generate_changelog/internal/changelog/processing.go)
- [cmd/generate_changelog/internal/git/walker.go](cmd/generate_changelog/internal/git/walker.go)
- [cmd/generate_changelog/internal/github/client.go](cmd/generate_changelog/internal/github/client.go)
- [cmd/generate_changelog/internal/github/email_test.go](cmd/generate_changelog/internal/github/email_test.go)
- [cmd/generate_changelog/internal/github/types.go](cmd/generate_changelog/internal/github/types.go)
- [internal/tools/githelper/githelper.go](internal/tools/githelper/githelper.go)

</details>



## Purpose and Scope

This page documents the git history processing component of Fabric's automated changelog system. It details how the system traverses git commit history via `git.Walker`, detects version tags, identifies merge commits through both parent counts and message patterns, and extracts metadata from commit messages [cmd/generate_changelog/internal/git/walker.go:32-34](), [cmd/generate_changelog/internal/changelog/processing.go:35-50](). This component functions as the primary data ingestion layer before raw commit streams are enriched with GitHub API pull request metadata.

Sources: [cmd/generate_changelog/internal/git/walker.go:1-17](), [cmd/generate_changelog/internal/changelog/processing.go:35-50]()

---

## Core Architecture and the Walker Component

The git history processing system centers around the `git.Walker` struct [cmd/generate_changelog/internal/git/walker.go:32-34](), which acts as a high-level wrapper over the `go-git` library (`github.com/go-git/go-git/v5`). The walker is initialized via `NewWalker` [cmd/generate_changelog/internal/git/walker.go:36-43](), which opens a local repository path and returns an active walker instance holding a reference to `*git.Repository`.

### Natural Language Space to Code Entity Space: Walker Architecture

Title: "git.Walker Architecture and Data Entity Mapping"
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["NaturalLanguageSpace"]
        RepoDocs["LocalGitRepositoryAndTagHistory"]
    end

    subgraph CodeEntitySpace ["CodeEntitySpace"]
        WalkerStruct["git.Walker"]
        RepoRef["RepoReference"]
        NewWalkerFunc["NewWalker"]
        WalkHistoryMethod["WalkHistory"]
        WalkSinceTagMethod["WalkCommitsSinceTag"]
        GetLatestTagMethod["GetLatestTag"]
    end

    RepoDocs -->|"opened by"| NewWalkerFunc
    NewWalkerFunc -->|"instantiates"| WalkerStruct
    WalkerStruct -->|"contains"| RepoRef
    WalkerStruct -->|"invokes"| WalkHistoryMethod
    WalkerStruct -->|"invokes"| WalkSinceTagMethod
    WalkerStruct -->|"invokes"| GetLatestTagMethod
```

Sources: [cmd/generate_changelog/internal/git/walker.go:32-84](), [cmd/generate_changelog/internal/git/walker.go:162-233]()

---

## Version Detection and Pattern Matching

The system parses commit message streams using package-level compiled regular expressions defined in `cmd/generate_changelog/internal/git/walker.go` [cmd/generate_changelog/internal/git/walker.go:19-30]().

### Natural Language Space to Code Entity Space: Pattern Recognition

Title: "Commit Message Pattern Recognition Mapping"
```mermaid
graph LR
    subgraph NaturalLanguageSpace ["NaturalLanguageSpace"]
        ReleaseCommitMsg["ReleaseCommitMessage"]
        StandardVersionMsg["StandardVersionMessage"]
        MergeCommitMsg["MergeCommitMessage"]
    end

    subgraph CodeEntitySpace ["CodeEntitySpace"]
        VersionRegex["versionPattern"]
        PRRegex["prPattern"]
        SetVersionFlag["IsVersionTrue"]
        ExtractPR["ExtractPRNumber"]
    end

    ReleaseCommitMsg --> VersionRegex
    StandardVersionMsg --> VersionRegex
    MergeCommitMsg --> PRRegex

    VersionRegex -->|"matches"| SetVersionFlag
    PRRegex -->|"matches"| ExtractPR
```

Sources: [cmd/generate_changelog/internal/git/walker.go:19-30](), [cmd/generate_changelog/internal/git/walker.go:129-138]()

The `versionPattern` regex matches version update commits with or without the standard `chore(release): ` prefix [cmd/generate_changelog/internal/git/walker.go:28](). The `prPattern` regex extracts pull request reference numbers from standard merge messages [cmd/generate_changelog/internal/git/walker.go:29]().

Sources: [cmd/generate_changelog/internal/git/walker.go:19-30]()

---

## Merge Commit Handling

Fabric identifies merge commits via dual mechanisms: inspecting commit parent counts (in `git.Walker`) and evaluating specialized merge message regex patterns (in `changelog.isMergeCommit`) [cmd/generate_changelog/internal/git/walker.go:192](), [cmd/generate_changelog/internal/changelog/processing.go:35-50]().

### Merge Commit Identification Logic

Title: "Merge Commit Identification Logic"
```mermaid
flowchart TD
    CommitObj["CommitObject"]
    ParentCheck{"ParentCountGreaterThanOne"}
    MessageCheck{"IsMergeCommit"}
    
    CommitObj --> ParentCheck
    ParentCheck -->|"Yes"| IsMergeTrue["CommitIsMergeTrue"]
    ParentCheck -->|"No"| MessageCheck
    
    MessageCheck -->|"Yes"| IsMergeTrueMessage["CommitIsMergeTrue"]
    MessageCheck -->|"No"| IsMergeFalse["CommitIsMergeFalse"]
    
    IsMergeTrue --> Finalize["ProcessedCommitEntity"]
    IsMergeTrueMessage --> Finalize
    IsMergeFalse --> Finalize
```

Sources: [cmd/generate_changelog/internal/git/walker.go:192](), [cmd/generate_changelog/internal/changelog/processing.go:35-50]()

Within `git.Walker`, a commit is marked as a merge if `len(c.ParentHashes) > 1` [cmd/generate_changelog/internal/git/walker.go:192](). Additionally, `changelog.isMergeCommit()` supports commits fetched via GraphQL (which lack parent lists) by matching against compiled merge message patterns such as `Merge pull request #...`, `Merge branch ...`, and `Merge remote-tracking branch` [cmd/generate_changelog/internal/changelog/processing.go:23-50]().

Sources: [cmd/generate_changelog/internal/git/walker.go:192](), [cmd/generate_changelog/internal/changelog/processing.go:23-50]()

---

## Commit Traversal Strategies

The walker provides two primary traversal methods depending on whether a full history scan or an incremental update is requested.

### Full History Walk

`WalkHistory()` iterates through the complete commit log starting from `HEAD`, grouping commits by version segments and extracting associated PR numbers [cmd/generate_changelog/internal/git/walker.go:162-233]().

Title: "WalkHistory Sequence"
```mermaid
sequenceDiagram
    participant Caller
    participant Walker as "git.Walker"
    participant Repo as "git.Repository"
    participant Iter as "CommitIterator"

    Caller->>Walker: WalkHistory()
    Walker->>Repo: Head()
    Repo-->>Walker: Reference
    Walker->>Repo: Log(LogOptions)
    Repo-->>Walker: CommitIterator
    
    loop For Each Commit
        Iter->>Walker: object.Commit
        Walker->>Walker: Parse versionPattern & prPattern
        Walker->>Walker: Append to versions[currentVersion].Commits
    end

    Walker-->>Caller: map[string]*Version
```

Sources: [cmd/generate_changelog/internal/git/walker.go:162-233]()

### Incremental Walk Since Tag

`WalkCommitsSinceTag()` optimizes processing by walking backward from `HEAD` until it encounters a specific tag hash, returning unreleased changes [cmd/generate_changelog/internal/git/walker.go:87-160]().

Title: "WalkCommitsSinceTag Sequence"
```mermaid
sequenceDiagram
    participant Caller
    participant Walker as "git.Walker"
    participant Repo as "git.Repository"

    Caller->>Walker: WalkCommitsSinceTag(tagName)
    Walker->>Repo: Tag(tagName)
    Walker->>Repo: CommitObject(tagHash)
    Walker->>Repo: Head()
    Walker->>Repo: Log()
    
    loop Commit Iteration
        Walker->>Walker: Check if c.Hash == tagCommit.Hash
        alt Reached Tag Commit
            Walker-->>Walker: Return sentinel error & stop
        end
        Walker->>Walker: Append commit to Unreleased version
    end

    Walker-->>Caller: *Version (Unreleased)
```

Sources: [cmd/generate_changelog/internal/git/walker.go:87-160]()

---

## Commit Classification and Metadata

Parsed commits populate the `Commit` struct, exposing fields utilized throughout changelog aggregation and caching [cmd/generate_changelog/internal/git/walker.go:185-222]().

| Field | Type | Description |
|-------|------|-------------|
| `SHA` | `string` | Unique commit hash identifier [cmd/generate_changelog/internal/git/walker.go:124]() |
| `Message` | `string` | Trimmed commit message body [cmd/generate_changelog/internal/git/walker.go:125]() |
| `Author` | `string` | Author name string [cmd/generate_changelog/internal/git/walker.go:189]() |
| `Email` | `string` | Author email address [cmd/generate_changelog/internal/git/walker.go:190]() |
| `Date` | `time.Time` | Author timestamp [cmd/generate_changelog/internal/git/walker.go:191]() |
| `IsMerge` | `bool` | Boolean flag indicating multiple parents [cmd/generate_changelog/internal/git/walker.go:192]() |
| `PRNumber` | `int` | Parsed Pull Request identifier [cmd/generate_changelog/internal/git/walker.go:135]() |

Sources: [cmd/generate_changelog/internal/git/walker.go:123-193]()

---

# Page: GitHub API Integration

# GitHub API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/generate_changelog/internal/cache/cache.go](cmd/generate_changelog/internal/cache/cache.go)
- [cmd/generate_changelog/internal/changelog/generator.go](cmd/generate_changelog/internal/changelog/generator.go)
- [cmd/generate_changelog/internal/changelog/merge_detection_test.go](cmd/generate_changelog/internal/changelog/merge_detection_test.go)
- [cmd/generate_changelog/internal/changelog/processing.go](cmd/generate_changelog/internal/changelog/processing.go)
- [cmd/generate_changelog/internal/config/config.go](cmd/generate_changelog/internal/config/config.go)
- [cmd/generate_changelog/internal/git/walker.go](cmd/generate_changelog/internal/git/walker.go)
- [cmd/generate_changelog/internal/github/client.go](cmd/generate_changelog/internal/github/client.go)
- [cmd/generate_changelog/internal/github/email_test.go](cmd/generate_changelog/internal/github/email_test.go)
- [cmd/generate_changelog/internal/github/types.go](cmd/generate_changelog/internal/github/types.go)
- [cmd/generate_changelog/main.go](cmd/generate_changelog/main.go)
- [cmd/generate_changelog/util/token.go](cmd/generate_changelog/util/token.go)
- [docs/Automated-ChangeLog.md](docs/Automated-ChangeLog.md)
- [docs/Automated-Changelog-Usage.md](docs/Automated-Changelog-Usage.md)

</details>



## Purpose and Scope

This document details how Fabric's automated changelog system integrates with GitHub's REST (`google/go-github/v66`) and GraphQL (`hasura/go-graphql-client`) APIs. It covers client initialization, token precedence handling, REST PR fetching, GraphQL bulk queries, concurrency controls, rate limiting, and repository fork resolution.

For local git history processing, see [Git History Processing](8.3). For information on how fetched PR data is persisted, see [Changelog Caching System](8.5).

Sources: [cmd/generate_changelog/internal/github/client.go:1-50](), [cmd/generate_changelog/internal/changelog/generator.go:1-61]()

## Client Initialization and Token Handling

The GitHub API client is defined by the `github.Client` struct in `cmd/generate_changelog/internal/github/client.go` [cmd/generate_changelog/internal/github/client.go:17-23](). The `github.NewClient(token, owner, repo string)` function instantiates the underlying REST and GraphQL clients [cmd/generate_changelog/internal/github/client.go:25-50]().

Token resolution uses a strict precedence order implemented in `util.GetTokenFromEnv`:
1. Explicitly provided flag or argument value (`tokenValue`).
2. The `GITHUB_TOKEN` environment variable [cmd/generate_changelog/util/token.go:25-26]().
3. The `GH_TOKEN` environment variable [cmd/generate_changelog/util/token.go:27-28]().
4. Empty string (unauthenticated requests with lower rate limits) [cmd/generate_changelog/util/token.go:30]().

When a token is present, `github.NewClient` configures an authenticated `http.Client` via `oauth2.StaticTokenSource` [cmd/generate_changelog/internal/github/client.go:31-34](), which is then shared with both `github.NewClient(httpClient)` (REST) and `graphql.NewClient("https://api.github.com/graphql", httpClient)` [cmd/generate_changelog/internal/github/client.go:35-36]().

Title: "GitHubClientInitializationPipeline"
```mermaid
graph TD
    Start["NewClient(token, owner, repo)"] --> CheckToken{"token != empty?"}
    CheckToken -->|Yes| CreateOAuth["oauth2.StaticTokenSource & oauth2.NewClient"]
    CheckToken -->|No| CreateDefault["http.DefaultClient"]
    CreateOAuth --> InitGitHub["github.NewClient(httpClient)"]
    CreateDefault --> InitGitHub
    InitGitHub --> InitGraphQL["graphql.NewClient(https://api.github.com/graphql, httpClient)"]
    InitGraphQL --> ReturnClient["*github.Client"]
```
Sources: [cmd/generate_changelog/internal/github/client.go:25-50](), [cmd/generate_changelog/util/token.go:7-31]()

## REST API Integration and PR Fetching

The REST API client uses `google/go-github/v66` to fetch single pull requests, list commits, and retrieve validation metadata [cmd/generate_changelog/internal/github/client.go:12-12]().

Key functions on `github.Client`:
- `GetPRValidationDetails(prNumber int)`: Fetches lightweight pull request attributes like state and mergeability using `client.PullRequests.Get` without pulling full commit history [cmd/generate_changelog/internal/github/client.go:104-118]().
- `GetPRWithCommits(prNumber int)`: Calls `client.PullRequests.Get` followed by `client.PullRequests.ListCommits` to populate `github.PR` and `github.PRCommit` records [cmd/generate_changelog/internal/github/client.go:121-130](), [cmd/generate_changelog/internal/github/client.go:154-161]().
- `FetchPRs(prNumbers []int)`: Coordinates parallel batch fetching of multiple pull requests [cmd/generate_changelog/internal/github/client.go:52-101]().

The internal mapping function `convertGitHubPR` translates raw `github.PullRequest` and `github.RepositoryCommit` types into domain structs `github.PR` and `github.PRCommit` [cmd/generate_changelog/internal/github/client.go:163-224]().

Title: "CommitFieldMappingPipeline"
```mermaid
graph LR
    API["github.RepositoryCommit"] --> Parse["Client.convertGitHubPR"]
    Parse --> MapSHA["commit.SHA -> PRCommit.SHA"]
    Parse --> MapMsg["commit.Commit.Message -> PRCommit.Message"]
    Parse --> MapAuthor["commit.Commit.Author.Name -> PRCommit.Author"]
    Parse --> MapEmail["commit.Commit.Author.Email -> PRCommit.Email"]
    Parse --> MapDate["commit.Commit.Author.Date -> PRCommit.Date"]
    MapSHA --> Target["github.PRCommit"]
    MapMsg --> Target
    MapAuthor --> Target
    MapEmail --> Target
    MapDate --> Target
```
Sources: [cmd/generate_changelog/internal/github/client.go:52-224]()

## GraphQL API Integration

To optimize bulk queries and bypass REST paging overhead, `github.Client` integrates with `hasura/go-graphql-client` [cmd/generate_changelog/internal/github/client.go:13-13]().

The `PullRequestsQuery` struct defines the strongly-typed GraphQL schema used for querying merged pull requests, traversing repository nodes, pagination cursors (`PageInfo`), author logins, and nested commit arrays (`commits(first: 250)`) [cmd/generate_changelog/internal/github/types.go:35-68]().

Title: "GraphQLQueryHierarchy"
```mermaid
graph TD
    PullRequestsQuery["github.PullRequestsQuery"] --> Repository["repository"]
    Repository --> PullRequests["pullRequests"]
    PullRequests --> PageInfo["PageInfo"]
    PullRequests --> Nodes["Nodes"]
    Nodes --> PRFields["Number, Title, Body, URL, MergedAt"]
    Nodes --> AuthorInfo["Author.Login, URL"]
    Nodes --> Commits["Commits(first: 250)"]
    Commits --> CommitNodes["Nodes"]
    CommitNodes --> CommitInfo["Commit.OID, Message, AuthoredDate"]
```
Sources: [cmd/generate_changelog/internal/github/types.go:35-68](), [cmd/generate_changelog/internal/github/client.go:17-23]()

## Rate Limiting, Concurrency, and Fork Handling

When fetching pull requests in bulk via `FetchPRs`, `github.Client` implements concurrency and rate-limiting safeguards:
- **Semaphore Pattern**: A buffered channel (`semaphore := make(chan struct{}, 10)`) caps active concurrent requests at 10 [cmd/generate_changelog/internal/github/client.go:63-63]().
- **WaitGroup & Channels**: Asynchronous worker goroutines coordinate via `sync.WaitGroup`, sending successes to `prsChan` and errors to `errChan` [cmd/generate_changelog/internal/github/client.go:59-97]().

### Repository Context and Fork Resolution

When operating within forked repositories, the tool resolves upstream ownership. `git.Walker.GetRepoInfo` inspects git remotes, giving preference to upstream remotes so that PRs and repo queries target the parent namespace correctly [cmd/generate_changelog/internal/git/walker.go:235-241](), [cmd/generate_changelog/internal/changelog/generator.go:33-36]().

Title: "RepositoryInfoResolution"
```mermaid
graph TD
    Start["changelog.New"] --> GetRepoInfo["git.Walker.GetRepoInfo"]
    GetRepoInfo --> Remotes["repo.Remotes()"]
    Remotes --> Resolve["Extract Owner and Name"]
    Resolve --> NewClient["github.NewClient(token, owner, repo)"]
```
Sources: [cmd/generate_changelog/internal/github/client.go:52-101](), [cmd/generate_changelog/internal/changelog/generator.go:27-61](), [cmd/generate_changelog/internal/git/walker.go:235-241]()

## Integration with Changelog Generation and Caching

The `Generator` struct ties GitHub API integration together with local git walking and SQLite caching [cmd/generate_changelog/internal/changelog/generator.go:18-25]():
- **Incremental Two-Phase Fetching**: Checks `cache.Cache` for existing PR records before triggering network calls [cmd/generate_changelog/internal/changelog/generator.go:189-197]().
- **Commit & PR Mapping**: Caches fetched batch PR records and commit-to-PR mappings using `cache.SavePRBatch` and `cache.SaveCommitPRMappings` [cmd/generate_changelog/internal/changelog/generator.go:196-204]().
- **Version Date Calculation**: Computes version release dates using the latest commit timestamp across fetched PRs via `calculateVersionDate` [cmd/generate_changelog/internal/changelog/processing.go:53-69]().

Sources: [cmd/generate_changelog/internal/changelog/generator.go:18-225](), [cmd/generate_changelog/internal/changelog/processing.go:53-69](), [cmd/generate_changelog/internal/cache/cache.go:144-155]()

---

# Page: Changelog Caching System

# Changelog Caching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [cmd/fabric/version.go](cmd/fabric/version.go)
- [cmd/generate_changelog/changelog.db](cmd/generate_changelog/changelog.db)
- [cmd/generate_changelog/internal/cache/cache.go](cmd/generate_changelog/internal/cache/cache.go)
- [cmd/generate_changelog/internal/changelog/generator.go](cmd/generate_changelog/internal/changelog/generator.go)
- [cmd/generate_changelog/internal/changelog/merge_detection_test.go](cmd/generate_changelog/internal/changelog/merge_detection_test.go)
- [cmd/generate_changelog/internal/changelog/processing.go](cmd/generate_changelog/internal/changelog/processing.go)
- [cmd/generate_changelog/internal/git/walker.go](cmd/generate_changelog/internal/git/walker.go)
- [cmd/generate_changelog/internal/github/client.go](cmd/generate_changelog/internal/github/client.go)
- [cmd/generate_changelog/internal/github/email_test.go](cmd/generate_changelog/internal/github/email_test.go)
- [cmd/generate_changelog/internal/github/types.go](cmd/generate_changelog/internal/github/types.go)
- [nix/pkgs/fabric/gomod2nix.toml](nix/pkgs/fabric/gomod2nix.toml)
- [nix/pkgs/fabric/version.nix](nix/pkgs/fabric/version.nix)

</details>



This document details the SQLite-based caching system (`changelog.db`) utilized by Fabric's automated changelog generator to maintain persistent commit history, GitHub pull request metadata, and version mappings [cmd/generate_changelog/internal/cache/cache.go:1-35](). By caching these entities, the generator avoids redundant GitHub API calls and expensive git operations.

For information regarding the broader changelog workflow, see [8.2 Changelog Generation Architecture](). For GitHub API integration details, see [8.4 GitHub API Integration]().

Sources: [cmd/generate_changelog/internal/cache/cache.go:1-35](), [cmd/generate_changelog/internal/changelog/generator.go:18-25]()

## Purpose and Architecture

The caching system relies on an embedded SQLite database (`changelog.db`) located in the changelog tool directory [cmd/generate_changelog/changelog.db:1-1]() to persist state across runs. The primary programmatic interface is exposed through the `Cache` struct, defined in [cmd/generate_changelog/internal/cache/cache.go:15-17]().

The cache supports:
- Incremental history walking (processing only new commits since the last recorded tag).
- GitHub API rate limit conservation via local PR caching (`cache.Cache`) [cmd/generate_changelog/internal/cache/cache.go:15-17]().
- Fast SHA-to-PR number resolution via index-backed mapping tables [cmd/generate_changelog/internal/cache/cache.go:79-85]().

Sources: [cmd/generate_changelog/internal/cache/cache.go:15-95](), [cmd/generate_changelog/internal/changelog/generator.go:40-61]()

## Database Schema

The SQLite schema consists of five core tables storing metadata, version headers, individual commits, pull requests, and commit-to-PR mappings [cmd/generate_changelog/internal/cache/cache.go:37-86]().

### Code-to-Schema Mapping

The following diagram bridges the conceptual database schema entities with the concrete SQL table creation statements executed by `Cache.createTables` [cmd/generate_changelog/internal/cache/cache.go:37-95]().

Title: Database Schema Mapping
```mermaid
classDiagram
    class Cache {
        +sql.DB db
        +createTables() error
        +SaveVersion(v *git.Version) error
        +SaveCommit(commit *git.Commit, version string) error
        +SavePR(pr *github.PR) error
    }
    class changelogDb {
        <<SQLiteDatabase>>
    }
    class metadata {
        "key TEXT (PK)"
        "value TEXT"
        "updated_at DATETIME"
    }
    class versions {
        "name TEXT (PK)"
        "date DATETIME"
        "commit_sha TEXT"
        "pr_numbers TEXT (JSON)"
        "ai_summary TEXT"
    }
    class commits {
        "sha TEXT (PK)"
        "version TEXT (FK)"
        "message TEXT"
        "author TEXT"
        "email TEXT"
        "date DATETIME"
        "is_merge BOOLEAN"
        "pr_number INTEGER"
    }
    class pullRequests {
        "number INTEGER (PK)"
        "title TEXT"
        "body TEXT"
        "author TEXT"
        "author_url TEXT"
        "author_type TEXT"
        "url TEXT"
        "merged_at DATETIME"
        "merge_commit TEXT"
        "commits TEXT (JSON)"
    }
    class commitPrMapping {
        "commit_sha TEXT (PK)"
        "pr_number INTEGER (FK)"
    }

    Cache --> changelogDb : "queries"
    changelogDb *-- metadata
    changelogDb *-- versions
    changelogDb *-- commits
    changelogDb *-- pullRequests
    changelogDb *-- commitPrMapping
    commits --|> versions : "version -> name"
    commitPrMapping --|> pullRequests : "pr_number -> number"
```

Sources: [cmd/generate_changelog/internal/cache/cache.go:15-95]()

### Table Definitions

| Table Name | Description | Key Columns & Types |
|------------|-------------|---------------------|
| `metadata` | Key-value store for global generation state | `key` (TEXT, PK), `value` (TEXT) [cmd/generate_changelog/internal/cache/cache.go:39-43]() |
| `versions` | Release versions and AI summaries | `name` (TEXT, PK), `pr_numbers` (TEXT, JSON array) [cmd/generate_changelog/internal/cache/cache.go:44-51]() |
| `commits` | Git commits associated with versions | `sha` (TEXT, PK), `version` (TEXT, FK) [cmd/generate_changelog/internal/cache/cache.go:52-63]() |
| `pull_requests` | Fetched GitHub PR details | `number` (INTEGER, PK), `commits` (TEXT, JSON) [cmd/generate_changelog/internal/cache/cache.go:64-76]() |
| `commit_pr_mapping` | Fast lookup mapping commit SHAs to PRs | `commit_sha` (TEXT, PK), `pr_number` (INTEGER, FK) [cmd/generate_changelog/internal/cache/cache.go:79-84]() |

**Database Indexes:**
- `idx_commits_version` on `commits(version)` [cmd/generate_changelog/internal/cache/cache.go:77-77]()
- `idx_commits_pr_number` on `commits(pr_number)` [cmd/generate_changelog/internal/cache/cache.go:78-78]()
- `idx_commit_pr_mapping_sha` on `commit_pr_mapping(commit_sha)` [cmd/generate_changelog/internal/cache/cache.go:85-85]()

Sources: [cmd/generate_changelog/internal/cache/cache.go:37-95]()

## Cache Initialization and Lifecycle

The `Generator` manages cache instantiation via `cache.New()` during startup, handling optional flags to bypass or rebuild the cache file [cmd/generate_changelog/internal/changelog/generator.go:40-53]().

Title: Cache Initialization Flow
```mermaid
flowchart TD
    subgraph CodeEntitySpace
        NewGen["changelog.New(cfg)"]
        CacheNew["cache.New(dbPath)"]
        CreateTables["Cache.createTables()"]
        GetTag["Cache.GetLastProcessedTag()"]
        SaveVer["Cache.SaveVersion(v)"]
    end

    subgraph SystemLogic
        Start["StartGeneration"] --> NewGen
        NewGen --> CacheNew
        CacheNew --> CreateTables
        CreateTables --> InitDB["Initialize SQLite Tables"]
        InitDB --> GetTag
        GetTag --> Incr["Incremental Walk"]
        Incr --> SaveVer
    end
```

Sources: [cmd/generate_changelog/internal/cache/cache.go:19-35](), [cmd/generate_changelog/internal/changelog/generator.go:40-61]()

**Lifecycle Methods:**
- `cache.New(dbPath)`: Opens the SQLite database connection using `sql.Open` and invokes `createTables()` [cmd/generate_changelog/internal/cache/cache.go:19-31]().
- `Cache.Close()`: Closes the underlying `sql.DB` connection [cmd/generate_changelog/internal/cache/cache.go:33-35]().

**CLI Controls:**
- `--cache`: Specifies the path to the SQLite file.
- `--no-cache`: Disables database caching entirely [cmd/generate_changelog/internal/changelog/generator.go:41-41]().
- `--rebuild-cache`: Clears existing records and forces a full database repopulation [cmd/generate_changelog/internal/changelog/generator.go:47-51]().

Sources: [cmd/generate_changelog/internal/cache/cache.go:19-35](), [cmd/generate_changelog/internal/changelog/generator.go:40-61]()

## Core Cache Operations

### Metadata Operations
Global markers such as the last processed Git tag are stored in the `metadata` table [cmd/generate_changelog/internal/cache/cache.go:39-43]().
- `GetLastProcessedTag()` queries `metadata` for `key = 'last_processed_tag'` [cmd/generate_changelog/internal/cache/cache.go:97-104]().
- `SetLastProcessedTag(tag)` upserts the tag record [cmd/generate_changelog/internal/cache/cache.go:106-112]().

Sources: [cmd/generate_changelog/internal/cache/cache.go:97-112]()

### Version and Commit Persistence
- `SaveVersion(v *git.Version)` serializes `v.PRNumbers` to JSON and inserts or replaces rows in `versions` [cmd/generate_changelog/internal/cache/cache.go:114-123]().
- `UpdateVersionAISummary(versionName, aiSummary)` modifies only the AI summary field for a specific release [cmd/generate_changelog/internal/cache/cache.go:125-131]().
- `SaveCommit(commit *git.Commit, version)` persists individual commit entries linked to a version [cmd/generate_changelog/internal/cache/cache.go:133-142]().

Sources: [cmd/generate_changelog/internal/cache/cache.go:114-142]()

### Pull Request Storage
- `SavePR(pr *github.PR)` serializes nested `PRCommit` slices to JSON and persists records into `pull_requests` [cmd/generate_changelog/internal/cache/cache.go:144-155]().
- `GetPR(number int)` retrieves and deserializes cached PR metadata [cmd/generate_changelog/internal/cache/cache.go:157-181]().
- `Cache.SavePRBatch(fetchedPRs)` saves a batch of PRs to the cache [cmd/generate_changelog/internal/changelog/processing.go:198-199]().
- `Cache.SaveCommitPRMappings(fetchedPRs)` saves commit-to-PR mappings in bulk [cmd/generate_changelog/internal/changelog/processing.go:202-203]().

Sources: [cmd/generate_changelog/internal/cache/cache.go:144-181](), [cmd/generate_changelog/internal/changelog/processing.go:198-203]()

## Incremental Update Strategy

The caching layer facilitates incremental execution inside `Generator.collectData()` [cmd/generate_changelog/internal/changelog/generator.go:75-194]().

Title: Incremental Update Strategy Flow
```mermaid
flowchart TD
    subgraph CodeEntitySpace
        CollectData["Generator.collectData()"]
        GetTag["Cache.GetLastProcessedTag()"]
        GetVersions["Cache.GetVersions()"]
        WalkHistory["git.Walker.WalkHistorySinceTag()"]
        WalkCommits["git.Walker.WalkCommitsSinceTag()"]
        SaveVersion["Cache.SaveVersion()"]
    end

    subgraph DataFlow
        CollectData --> CheckCache{"Cache != nil?"}
        CheckCache -->|Yes| GetTag
        GetTag --> Compare["Compare with gitWalker.GetLatestTag()"]
        Compare -->|Match| GetVersions
        Compare -->|New Tags| WalkHistory
        WalkHistory --> Merge["Merge new into versions map"]
        Merge --> WalkCommits
        WalkCommits --> SaveVersion
    end
```

Sources: [cmd/generate_changelog/internal/changelog/generator.go:75-194]()

**Execution Tiers:**
1. **Full Rebuild**: Triggered by `--rebuild-cache` or missing database. Walks the complete git history via `gitWalker.WalkHistory()` and populates all tables [cmd/generate_changelog/internal/changelog/generator.go:158-176]().
2. **Incremental Update**: When `cachedTag` matches the local repo history, cached versions are loaded instantly via `GetVersions()`, and only newer tags are walked using `WalkHistorySinceTag()` [cmd/generate_changelog/internal/changelog/generator.go:87-104]().
3. **Unreleased Tracking**: The "Unreleased" section is dynamically refreshed on each run via `WalkCommitsSinceTag()` [cmd/generate_changelog/internal/changelog/generator.go:121-129]().

Sources: [cmd/generate_changelog/internal/changelog/generator.go:75-194]()

## Performance Optimization

The SQLite cache optimizes runtime performance through several design mechanisms:
- **Indexed Lookups**: The `idx_commit_pr_mapping_sha` index enables fast lookup speeds for commit-to-PR mappings [cmd/generate_changelog/internal/cache/cache.go:85-85]().
- **JSON Serialization**: Complex nested structures like `PRCommit` arrays are serialized into single text columns, avoiding excessive relational `JOIN` overhead [cmd/generate_changelog/internal/cache/cache.go:145-155]().
- **Lazy Regex Compilation**: Merge commit pattern matchers are initialized once using `sync.Once` in `getMergePatterns()` [cmd/generate_changelog/internal/changelog/processing.go:18-34]().

Sources: [cmd/generate_changelog/internal/cache/cache.go:85-155](), [cmd/generate_changelog/internal/changelog/processing.go:18-34]()

---

# Page: Incoming PR Workflow

# Incoming PR Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/generate_changelog/internal/cache/cache.go](cmd/generate_changelog/internal/cache/cache.go)
- [cmd/generate_changelog/internal/changelog/generator.go](cmd/generate_changelog/internal/changelog/generator.go)
- [cmd/generate_changelog/internal/changelog/generator_test.go](cmd/generate_changelog/internal/changelog/generator_test.go)
- [cmd/generate_changelog/internal/changelog/merge_detection_test.go](cmd/generate_changelog/internal/changelog/merge_detection_test.go)
- [cmd/generate_changelog/internal/changelog/processing.go](cmd/generate_changelog/internal/changelog/processing.go)
- [cmd/generate_changelog/internal/changelog/processing_test.go](cmd/generate_changelog/internal/changelog/processing_test.go)
- [cmd/generate_changelog/internal/git/walker.go](cmd/generate_changelog/internal/git/walker.go)
- [cmd/generate_changelog/internal/github/client.go](cmd/generate_changelog/internal/github/client.go)
- [cmd/generate_changelog/internal/github/email_test.go](cmd/generate_changelog/internal/github/email_test.go)
- [cmd/generate_changelog/internal/github/types.go](cmd/generate_changelog/internal/github/types.go)

</details>



## Purpose and Scope

This document details the incoming pull request (PR) pre-processing workflow within Fabric's changelog generation subsystem (`generate_changelog`). This architecture enables distributed changelog authoring by allowing contributors to generate and commit isolated changelog entries (`incoming/*.txt`) directly within their feature PRs using the `--incoming-pr` flag. These entries are subsequently aggregated and processed during release generation (see [8.7 Release Aggregation and AI Summarization]()).

Sources: [cmd/generate_changelog/internal/changelog/processing.go:71-116](), [cmd/generate_changelog/internal/config/config.go:1-22]()

---

## System Overview

The incoming PR workflow automates validation, metadata retrieval, formatting, AI-driven summarization, and file persistence for an individual PR prior to merging. By decoupling changelog entry creation from release execution, the framework eliminates manual `CHANGELOG.md` merge conflicts and delegates documentation responsibilities to PR authors via CLI flags like `--incoming-pr`, `--closed-ok`, and `commitAndPushIncoming`.

Sources: [cmd/generate_changelog/internal/changelog/processing.go:71-116](), [cmd/generate_changelog/internal/changelog/generator.go:18-61]()

---

## Command-Line Interface and Configuration Flags

The workflow is invoked through the `generate_changelog` utility using specific configuration properties mapped in `config.Config`:

| Flag / Option | Type | Default | Description |
|---------------|------|---------|-------------|
| `--incoming-pr` | int | `0` | Specifies the PR number to pre-process for the changelog (`config.Config.IncomingPR`). |
| `--incoming-dir` | string | `./cmd/generate_changelog/incoming` | Target directory for incoming `.txt` entries (`config.Config.IncomingDir`). |
| `--ai-summarize` | bool | `false` | Enables AI-enhanced summary generation via Fabric integration (`config.Config.EnableAISummary`). |
| `--closed-ok` | bool | `false` | Bypasses the open-state check to permit back-filling closed or merged PRs (`config.Config.ClosedOK`). |
| `--push` | bool | `false` | Automatically pushes the committed incoming file to the remote repository (`config.Config.Push`). |

Sources: [cmd/generate_changelog/internal/config/config.go:1-22](), [cmd/generate_changelog/internal/changelog/processing.go:71-116]()

---

## Workflow Execution Sequence

### Diagram: Incoming PR Processing Flow
```mermaid
graph TB
    subgraph Natural_Language_Space
        PRUserRequest["Request Incoming PR Processing for #1672"]
    end

    subgraph Code_Entity_Space
        RootCmd["main.rootCmd RunE"]
        ConfigStruct["config.Config struct"]
        ProcessIncoming["changelog.Generator.ProcessIncomingPR"]
        ValidateState["changelog.Generator.validatePRState"]
        WriteIncoming["os.WriteFile incoming/*.txt"]
    end

    PRUserRequest --> RootCmd
    RootCmd --> ConfigStruct
    ConfigStruct --> ProcessIncoming
    ProcessIncoming --> ValidateState
    ValidateState --> WriteIncoming
```
Sources: [cmd/generate_changelog/internal/changelog/processing.go:71-116](), [cmd/generate_changelog/internal/changelog/generator.go:18-61]()

---

## Phase 1: PR Validation and Configuration Handling

### PR State, Git Validation, and `--closed-ok`

Prior to processing, `ProcessIncomingPR` verifies state constraints and workspace cleanliness:
1. **Validation & State Check**: Calls `g.validatePRState(prNumber)` to inspect PR status via GitHub API clients [cmd/generate_changelog/internal/changelog/processing.go:73-75]().
2. **Closed PR Handling**: The `--closed-ok` flag (`config.Config.ClosedOK`) allows processing PRs that are already closed or merged by bypassing strict open-state validations [cmd/generate_changelog/internal/github/client.go:103-118]().
3. **Git Status Validation**: Ensures the local repository state is clean via `g.validateGitStatus()` before writing files [cmd/generate_changelog/internal/changelog/processing.go:77-79]().

Sources: [cmd/generate_changelog/internal/changelog/processing.go:71-80](), [cmd/generate_changelog/internal/github/client.go:103-118]()

---

## Phase 2: Content Generation and Summarization

### Formatting and Commit Filtering

Once validated, the client fetches the PR and its associated commits using `g.ghClient.GetPRWithCommits(prNumber)` [cmd/generate_changelog/internal/changelog/processing.go:82-85](). The generator formats the PR content via `g.formatPR(pr)` [cmd/generate_changelog/internal/changelog/processing.go:87]().

### Diagram: AI Summarization Dispatch
```mermaid
graph TB
    subgraph Natural_Language_Space
        RawMarkdown["Raw Formatted PR Markdown Content"]
        EnhancedMarkdown["AI-Summarized Release Notes Text"]
    end

    subgraph Code_Entity_Space
        CheckFlag["config.Config.EnableAISummary"]
        CallAI["changelog.SummarizeVersionContent"]
        AssignContent["config.Config fields"]
    end

    RawMarkdown --> CheckFlag
    CheckFlag -->|True| CallAI
    CallAI --> AssignContent
    AssignContent --> EnhancedMarkdown
    CheckFlag -->|False| RawMarkdown
```
Sources: [cmd/generate_changelog/internal/changelog/processing.go:89-96](), [cmd/generate_changelog/internal/config/config.go:1-22]()

---

## Phase 3: File Operations and Git Integration

### Staging File Persistence (`incoming/*.txt`)

The generator guarantees the target directory exists via `g.ensureIncomingDir()` and writes the processed output to `{incomingDir}/{prNumber}.txt` with `0644` permissions [cmd/generate_changelog/internal/changelog/processing.go:98-108]().

### Commit and Push (`commitAndPushIncoming`)

After writing the file, `g.commitAndPushIncoming(prNumber, filename)` stages, commits, and optionally pushes the incoming changelog fragment to the remote branch when `--push` is enabled [cmd/generate_changelog/internal/changelog/processing.go:110-112]().

Sources: [cmd/generate_changelog/internal/changelog/processing.go:98-116](), [cmd/generate_changelog/internal/changelog/generator_test.go:42-60]()

---

## Integration with Release Aggregation

During release generation via `CreateNewChangelogEntry`, all files matching `incoming/*.txt` are scanned, aggregated, and compiled into the top of `CHANGELOG.md` [cmd/generate_changelog/internal/changelog/processing.go:118-195]().

### Diagram: PR to SQLite Cache Flow
```mermaid
graph LR
    subgraph File_System
        IncomingFile["cmd/generate_changelog/incoming/*.txt"]
    end

    subgraph Code_Entity_Space
        ConfigCache["cache.Cache.SavePRBatch"]
        MainRun["changelog.Generator.CreateNewChangelogEntry"]
    end

    subgraph Storage_Space
        SQLiteTable[("changelog.db Cache Database")]
    end

    IncomingFile --> MainRun
    MainRun --> ConfigCache
    ConfigCache --> SQLiteTable
```
Sources: [cmd/generate_changelog/internal/changelog/processing.go:118-215](), [cmd/generate_changelog/internal/cache/cache.go:64-86]()

---

# Page: Release Aggregation and AI Summarization

# Release Aggregation and AI Summarization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/patterns.yaml](.github/workflows/patterns.yaml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/update-version-and-create-tag.yml](.github/workflows/update-version-and-create-tag.yml)
- [.goreleaser.yaml](.goreleaser.yaml)
- [cmd/generate_changelog/README.md](cmd/generate_changelog/README.md)
- [cmd/generate_changelog/internal/changelog/summarize.go](cmd/generate_changelog/internal/changelog/summarize.go)
- [cmd/generate_changelog/internal/release.go](cmd/generate_changelog/internal/release.go)
- [docs/notification-config.yaml](docs/notification-config.yaml)
- [internal/domain/file_manager.go](internal/domain/file_manager.go)
- [internal/domain/file_manager_test.go](internal/domain/file_manager_test.go)
- [internal/plugins/template/Examples/openai-chat.sh](internal/plugins/template/Examples/openai-chat.sh)
- [internal/server/docs/API_VARIABLES_EXAMPLE.md](internal/server/docs/API_VARIABLES_EXAMPLE.md)

</details>



This document details Fabric's automated release aggregation system and AI-powered changelog enhancement features. It covers individual pull request pre-processing via `--incoming-pr`, the bulk release aggregation workflow triggered by `--process-prs`, AI-powered summarization implementation via `SummarizeVersionContent`, content-based change deduplication using `unreleased_content_hash`, and post-release GitHub description updates managed by `ReleaseManager`.

Sources: [cmd/generate_changelog/README.md:131-138](), [cmd/generate_changelog/README.md:103-104](), [cmd/generate_changelog/internal/changelog/summarize.go:54-78]()

---

## Three-Profile Processing Architecture

The release aggregation system operates across three distinct execution phases, moving from developer-driven PR tracking to automated tag aggregation and final GitHub release updates.

Title: "Changelog Lifecycle from Development to Release"
```mermaid
graph TB
    subgraph Phase1 ["Individual PR Pre-processing"]
        Dev["Developer"] -->|"--incoming-pr 1234"| CLI1["rootCmd"]
        CLI1 --> Validate["ProcessIncomingPR"]
        Validate --> FetchPR["GetPRWithCommits"]
        FetchPR --> Format["formatPR"]
        Format --> AI1["SummarizeVersionContent"]
        AI1 --> Write["WriteIncomingFile"]
        Write --> Commit["commitAndPushIncoming"]
    end

    subgraph Phase2 ["Release Aggregation"]
        Release["Release Process"] -->|"--process-prs v1.4.471"| CLI2["rootCmd"]
        CLI2 --> Aggregate["CreateNewChangelogEntry"]
        Aggregate --> ScanFiles["filepath.Glob"]
        ScanFiles --> ReadFiles["AggregatePRFiles"]
        ReadFiles --> DirectCommits["getDirectCommitsSinceLastRelease"]
        DirectCommits --> CalcDate["calculateVersionDate"]
        CalcDate --> Insert["insertVersionAtTop"]
        Insert --> Cache["SaveVersion and SavePR"]
    end

    subgraph Phase3 ["Release Description Update"]
        ReleaseWorkflow[".github/workflows/release.yml"] -->|"--release v1.4.471"| RM["ReleaseManager.UpdateReleaseDescription"]
        RM --> GetCache["cache.GetVersions"]
        GetCache --> FetchGH["client.Repositories.GetReleaseByTag"]
        FetchGH --> EditGH["client.Repositories.EditRelease"]
    end
```
Sources: [cmd/generate_changelog/README.md:131-138](), [cmd/generate_changelog/README.md:103-104](), [cmd/generate_changelog/internal/changelog/summarize.go:54-78](), [.github/workflows/release.yml:1-57]()

---

## Phase 1: Individual PR Pre-processing

When running `generate_changelog --incoming-pr <num>`, the system queries GitHub for PR metadata and associated commits. If AI summarization is enabled, `SummarizeVersionContent` processes the text to produce a concise summary [cmd/generate_changelog/internal/changelog/summarize.go:54-78]().

The output is written as a fragment file within the `incoming/` directory (e.g., `1234.txt`), then committed and pushed using `commitAndPushIncoming`. The `--closed-ok` flag permits back-filling entries for already-merged pull requests.

Sources: [cmd/generate_changelog/internal/changelog/summarize.go:54-78](), [.github/workflows/update-version-and-create-tag.yml:11-11]()

---

## Phase 2: Release Aggregation and `--process-prs`

Triggered during version increments via the GitHub Actions workflow `update-version-and-create-tag.yml` [.github/workflows/update-version-and-create-tag.yml:93-96](), `generate_changelog` executes with `--process-prs`.

1. **Fragment Scanning**: Files in `cmd/generate_changelog/incoming/` are collected using `filepath.Glob`.
2. **Aggregation**: Fragments are merged into a unified version entry.
3. **Direct Commit Processing**: Unassociated commits since the previous release are appended.
4. **Deduplication**: Content-based change detection via `unreleased_content_hash` avoids redundant AI invocations [cmd/generate_changelog/README.md:147-148]().
5. **Changelog Integration**: The entry is prepended to `CHANGELOG.md` via `insertVersionAtTop`.

Title: "Release Aggregation and AI Summarization Bridge"
```mermaid
graph LR
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        PROMPT["TechnicalWriterPrompt"]
        REL_NOTE["AIEnhancedSummary"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        G_PROC["CreateNewChangelogEntry"]
        INC["IncomingFiles"]
        SUMM["SummarizeVersionContent"]
        CL_MD["ChangelogMarkdown"]
        DB_FILE["ChangelogDatabase"]
    end

    G_PROC -->|1. Scan| INC
    G_PROC -->|2. Aggregate| SUMM
    SUMM -->|Uses| PROMPT
    PROMPT -->|Generates| REL_NOTE
    REL_NOTE -->|Updates| CL_MD
    G_PROC -->|3. Store| DB_FILE
```
Sources: [cmd/generate_changelog/internal/changelog/summarize.go:13-43](), [cmd/generate_changelog/README.md:141-150](), [.github/workflows/update-version-and-create-tag.yml:93-96]()

---

## Phase 3: Release Description Updates

The `Go Release` workflow [.github/workflows/release.yml:1-57]() calls `generate_changelog --release` [.github/workflows/release.yml:55-56]() to update the GitHub release body with the generated AI summary. This is handled by `ReleaseManager` [cmd/generate_changelog/internal/release.go:16-21]().

**Implementation Details**:
- **Initialization**: `NewReleaseManager` [cmd/generate_changelog/internal/release.go:49-66]() instantiates the cache and extracts repository owner and name through `getGitHubInfo` [cmd/generate_changelog/internal/release.go:23-47]().
- **Data Retrieval**: `UpdateReleaseDescription` [cmd/generate_changelog/internal/release.go:72-129]() fetches version details and `AISummary` from `changelog.db` via `rm.cache.GetVersions()` [cmd/generate_changelog/internal/release.go:73-76]().
- **GitHub API Integration**: Uses `go-github` with an optional static token source via `oauth2.StaticTokenSource` [cmd/generate_changelog/internal/release.go:92-100]().
- **Fork Handling**: Detects repository forks (`repo.Parent`) and targets upstream release descriptions first via `updateReleaseForRepo` [cmd/generate_changelog/internal/release.go:107-120](), falling back to the local repository if necessary [cmd/generate_changelog/internal/release.go:122-128]().

Sources: [cmd/generate_changelog/README.md:104](), [cmd/generate_changelog/internal/release.go:16-144](), [.github/workflows/release.yml:55-56]()

---

## AI-Powered Summarization

### SummarizeVersionContent
Summarization relies on internal execution of the `fabric` binary paired with a technical writer system prompt [cmd/generate_changelog/internal/changelog/summarize.go:64-67]().

**Implementation Details**:
- **Model Selection**: Defaults to `claude-opus-5` [cmd/generate_changelog/internal/changelog/summarize.go:10](), overridable via `FABRIC_CHANGELOG_SUMMARIZE_MODEL` [cmd/generate_changelog/internal/changelog/summarize.go:46-51]().
- **Content Threshold**: Skips summarization for inputs shorter than `MinContentLength` (256 characters) [cmd/generate_changelog/internal/changelog/summarize.go:11]().
- **System Prompt**: Enforces bullet points, preservation of PR headers, and selection of the top 5 impactful changes (`feat`, `fix`, `perf`, `BREAKING CHANGE`) [cmd/generate_changelog/internal/changelog/summarize.go:13-43]().
- **Execution**: Invoked via `exec.Command` with raw logs supplied via `Stdin` [cmd/generate_changelog/internal/changelog/summarize.go:64-67]().

Title: "Summarization Pipeline Architecture"
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        PROMPT["TechnicalWriterPrompt"]
        MODEL["claude-opus-5 or FABRIC_CHANGELOG_SUMMARIZE_MODEL"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        INPUT["RawVersionContent"]
        CHECK["MinContentLength Check"]
        EXEC["exec.Command"]
        STDIN["StdinPipe"]
        OUT["Command Output"]
    end

    INPUT --> CHECK
    CHECK -->|Passes| EXEC
    EXEC --> STDIN
    STDIN --> OUT
    OUT --> MODEL
    MODEL --> PROMPT
```
Sources: [cmd/generate_changelog/internal/changelog/summarize.go:10-78](), [cmd/generate_changelog/README.md:166-172]()

---

## Caching and Authentication

The `generate_changelog` tool utilizes a SQLite database (`changelog.db`) for caching versions, commits, PRs, and computed hashes (`unreleased_content_hash`) to avoid redundant API requests and token generation [cmd/generate_changelog/README.md:98](). GitHub authentication is supported via `GITHUB_TOKEN`, command-line flags, or local `.env` files [cmd/generate_changelog/README.md:180-197]().

Sources: [cmd/generate_changelog/README.md:147-148](), [cmd/generate_changelog/README.md:180-197]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/patterns.yaml](.github/workflows/patterns.yaml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/update-version-and-create-tag.yml](.github/workflows/update-version-and-create-tag.yml)
- [.goreleaser.yaml](.goreleaser.yaml)
- [cmd/generate_changelog/internal/release.go](cmd/generate_changelog/internal/release.go)
- [internal/domain/file_manager.go](internal/domain/file_manager.go)
- [internal/domain/file_manager_test.go](internal/domain/file_manager_test.go)

</details>



This document describes Fabric's GitHub Actions-based Continuous Integration and Continuous Deployment (CI/CD) system, which automates version management, changelog generation, testing, cross-platform binary compilation, Docker image builds, and GitHub release publishing. For details on the changelog generation architecture and caching system that these workflows orchestrate, see [Changelog Generation Architecture]() and [Changelog Caching System]().

Sources: [.github/workflows/update-version-and-create-tag.yml:1-135](), [.github/workflows/release.yml:1-57](), [.github/workflows/ci.yml:1-63](), [.github/workflows/patterns.yaml:1-38]()

## Workflow Architecture Overview

Fabric's CI/CD system consists of several GitHub Actions workflows that work together to automate the entire release pipeline, bridging repository triggers to specific pipeline execution scripts and configuration files.

**Workflow Interaction Diagram**
```mermaid
graph TB
    subgraph "Trigger_Events"
        PushMain["PushToMain"]
        PushTag["PushTagV"]
        PRMain["PullRequestToMain"]
        PushPatterns["PushDataPatterns"]
    end
    
    subgraph "GitHub_Actions_Workflows"
        UpdateVersion[".github/workflows/update-version-and-create-tag.yml"]
        Release[".github/workflows/release.yml"]
        CI[".github/workflows/ci.yml"]
        Patterns[".github/workflows/patterns.yaml"]
    end
    
    subgraph "Outputs"
        VersionFiles["VersionFiles"]
        ChangelogMD["ChangelogMarkdown"]
        GitTag["GitTag"]
        Binaries["CrossPlatformBinaries"]
        GitHubRelease["GitHubRelease"]
        PatternsZip["PatternsZipArtifact"]
    end
    
    PushMain --> UpdateVersion
    PushMain --> CI
    PRMain --> CI
    PushPatterns --> Patterns
    
    UpdateVersion --> VersionFiles
    UpdateVersion --> ChangelogMD
    UpdateVersion --> GitTag
    
    GitTag --> Release
    PushTag --> Release
    
    Release --> Binaries
    Release --> GitHubRelease
    
    Patterns --> PatternsZip
```

Sources: [.github/workflows/update-version-and-create-tag.yml:1-135](), [.github/workflows/release.yml:1-57](), [.github/workflows/ci.yml:1-63](), [.github/workflows/patterns.yaml:1-38]()

### Natural Language to Code Entity Mapping

To bridge high-level CI/CD operations with concrete codebase implementations, the following diagrams map system abstractions to their respective source files, functions, and configuration components.

**System to Code Entity Mapping: Versioning and Releases**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        VersionBump["AutomatedVersionBump"]
        ReleasePub["ReleaseDescriptionPublisher"]
        BinaryBuild["CrossPlatformCompilation"]
        ArtifactPack["PatternArtifactPackaging"]
    end
    
    subgraph "Code_Entity_Space"
        WorkflowVersion[".github/workflows/update-version-and-create-tag.yml"]
        ReleaseManagerCode["cmd/generate_changelog/internal/release.go:ReleaseManager"]
        UpdateReleaseFunc["cmd/generate_changelog/internal/release.go:UpdateReleaseDescription"]
        GoReleaserConfig[".goreleaser.yaml"]
        WorkflowPatterns[".github/workflows/patterns.yaml"]
    end
    
    VersionBump --> WorkflowVersion
    ReleasePub --> ReleaseManagerCode
    ReleasePub --> UpdateReleaseFunc
    BinaryBuild --> GoReleaserConfig
    ArtifactPack --> WorkflowPatterns
```

Sources: [.github/workflows/update-version-and-create-tag.yml:1-135](), [cmd/generate_changelog/internal/release.go:16-144](), [.goreleaser.yaml:1-56](), [.github/workflows/patterns.yaml:1-38]()

**System to Code Entity Mapping: Testing and Quality Assurance**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        TestExecution["GoTestExecution"]
        RaceDetection["RaceConditionDetection"]
        FileManagementTests["WindowsFileManagementValidation"]
    end
    
    subgraph "Code_Entity_Space"
        WorkflowCI[".github/workflows/ci.yml"]
        FileManagerCode["internal/domain/file_manager.go:ApplyFileChanges"]
        FileManagerTest["internal/domain/file_manager_test.go:TestApplyFileChanges"]
    end
    
    TestExecution --> WorkflowCI
    RaceDetection --> WorkflowCI
    FileManagementTests --> WorkflowCI
    FileManagementTests --> FileManagerCode
    FileManagementTests --> FileManagerTest
```

Sources: [.github/workflows/ci.yml:1-63](), [internal/domain/file_manager.go:164-195](), [internal/domain/file_manager_test.go:133-196]()

## Version Update and Tag Creation Workflow

The `.github/workflows/update-version-and-create-tag.yml` workflow automatically increments the version number, updates version files across multiple ecosystems, generates changelog entries, commits the changes, creates a new tag, and triggers the release workflow.

### Trigger Configuration and Path Filtering

The workflow triggers on every push to `main` but ignores changes to specific paths that do not require a code release, such as pattern data, strategies, and auto-generated metadata files [.github/workflows/update-version-and-create-tag.yml:3-16]().

**Concurrency Control:**
Only one version update runs at a time using the `version-update` concurrency group. Running updates are never cancelled (`cancel-in-progress: false`) to prevent incomplete version bumps [.github/workflows/update-version-and-create-tag.yml:20-23]().

Sources: [.github/workflows/update-version-and-create-tag.yml:3-23]()

### Version Bump Pipeline

**Version Increment Logic**
```mermaid
sequenceDiagram
    participant GHA as "GitHubActions"
    participant Git as "GitRepository"
    participant Nix as "NixFlake"
    participant Changelog as "cmd/generate_changelog"
    participant Cache as "changelog.db"
    
    GHA->>Git: "CheckoutFetchDepthZero"
    GHA->>Git: "PullLatestMainAndTags"
    GHA->>Git: "GetLatestTag"
    Note over GHA: Extract major.minor.patch
    GHA->>GHA: "IncrementPatchVersion"
    
    GHA->>Git: "UpdateVersionGo"
    GHA->>Git: "UpdateVersionNix"
    GHA->>Nix: "RunNixFmt"
    GHA->>Nix: "RunGomod2nix"
    
    GHA->>Changelog: "RunGenerateChangelogProcessPrs"
    Changelog->>Git: ReadCommitHistory
    Changelog->>Cache: QueryExistingData
    Changelog->>Cache: StoreVersionMetadata
    Changelog->>Git: UpdateChangelogMd
    Changelog->>Cache: UpdateChangelogDb
    
    GHA->>Git: "StageModifiedFiles"
    GHA->>Git: "CommitChanges"
    GHA->>Git: "PushToMain"
    GHA->>Git: "CreateAndPushTag"
    GHA->>GHA: "DispatchTagCreatedEvent"
```

Sources: [.github/workflows/update-version-and-create-tag.yml:30-135]()

### Version File Updates

The workflow updates three version files to maintain consistency across Go and Nix ecosystems:

| File | Format | Purpose |
|------|--------|---------|
| `cmd/fabric/version.go` | Go source | Sets `var version = "v1.4.X"` for runtime version display [.github/workflows/update-version-and-create-tag.yml:76-78]() |
| `nix/pkgs/fabric/version.nix` | Nix expression | Provides version string `"1.4.X"` for Nix package derivation [.github/workflows/update-version-and-create-tag.yml:80-82]() |
| `nix/pkgs/fabric/gomod2nix.toml` | TOML | Locks Go module hashes for reproducible Nix builds [.github/workflows/update-version-and-create-tag.yml:88-90]() |

The workflow uses `git tag --sort=-creatordate` to get the most recent tag by creation date and increments the patch version component [.github/workflows/update-version-and-create-tag.yml:49-66]().

Sources: [.github/workflows/update-version-and-create-tag.yml:49-97]()

### Changelog Generation Integration

The workflow invokes the changelog generation tool with the `--process-prs` flag [.github/workflows/update-version-and-create-tag.yml:96](). This command is responsible for:
1. Processing incoming PR entries.
2. Updating the SQLite cache (`changelog.db`) with version and PR associations.
3. Generating markdown entries in `CHANGELOG.md`.

The `changelog.db` is explicitly staged after generation [.github/workflows/update-version-and-create-tag.yml:97]().

Sources: [.github/workflows/update-version-and-create-tag.yml:92-97]()

### Commit and Tag Creation

The workflow commits the version bumps and the updated `gomod2nix.toml` file [.github/workflows/update-version-and-create-tag.yml:101-103](). It only commits if there are staged changes, preventing empty commits [.github/workflows/update-version-and-create-tag.yml:108-112](). After pushing to `main`, it creates and pushes the new tag [.github/workflows/update-version-and-create-tag.yml:120-125]().

Sources: [.github/workflows/update-version-and-create-tag.yml:98-125]()

### Repository Dispatch for Release Trigger

After creating the tag, the workflow dispatches a `tag_created` event to trigger the release workflow via the GitHub API [.github/workflows/update-version-and-create-tag.yml:127-135]().

Sources: [.github/workflows/update-version-and-create-tag.yml:127-135]()

## Release Build and Publish Workflow

The `.github/workflows/release.yml` workflow compiles cross-platform binaries, creates a GitHub release, and updates the release description with an AI-generated summary.

### Trigger Mechanisms

The workflow triggers on:
1. **Repository dispatch events** with type `tag_created` [.github/workflows/release.yml:4-5]().
2. **Direct tag pushes** matching the pattern `v*` [.github/workflows/release.yml:6-8]().

Sources: [.github/workflows/release.yml:3-8]()

### GoReleaser Build Process

**GoReleaser Pipeline**
```mermaid
graph TB
    BuildStart["BuildJobStarts"] --> RepoCheck{"RepositoryOwnerCheck"}
    RepoCheck -->|No| Skip["SkipBuildFork"]
    RepoCheck -->|Yes| TestsWait["WaitForTestJob"]
    TestsWait --> CheckoutBuild["CheckoutFetchDepthZero"]
    CheckoutBuild --> SetupGoBuild["SetupGo"]
    SetupGoBuild --> RunGoReleaser["RunGoreleaserReleaseClean"]
    
    RunGoReleaser --> BuildDefault["BuildDefaultUnix"]
    RunGoReleaser --> BuildWindows["BuildWindows"]
    
    BuildDefault --> ArchiveUnix["CreateTarGzArchives"]
    BuildWindows --> ArchiveWin["CreateZipArchive"]
    
    ArchiveUnix --> GitHubRelease["CreateGitHubRelease"]
    ArchiveWin --> GitHubRelease
```

Sources: [.github/workflows/release.yml:1-57](), [.goreleaser.yaml:1-56]()

The build job only runs in the main upstream repository (`danielmiessler`) [.github/workflows/release.yml:30-32](). It uses GoReleaser to produce static binaries for Linux, macOS, and Windows [.goreleaser.yaml:11-42](). Version metadata and build provenance (version, commit, date, builtBy, tag) are injected via `ldflags` [.goreleaser.yaml:20-26, 35-41]().

Sources: [.github/workflows/release.yml:30-53](), [.goreleaser.yaml:1-56]()

### Release Description Update with AI Summary

After the release is created, the workflow runs the changelog generation tool with the `--release` flag to update the release description with an AI-generated summary [.github/workflows/release.yml:54-57]().

**Release Update Code Flow**
```mermaid
sequenceDiagram
    participant Workflow as ".github/workflows/release.yml"
    participant GenCL as "cmd/generate_changelog"
    participant Cache as "changelog.db"
    participant RM as "ReleaseManager"
    participant GitHub as "github.Client"
    
    Workflow->>GenCL: RunWithReleaseTag
    GenCL->>Cache: QueryVersionFromVersionsTable
    GenCL->>Cache: GetAiSummaryForVersion
    GenCL->>RM: CallUpdateReleaseDescription
    
    RM->>RM: NewReleaseManager
    RM->>RM: GetGitHubInfo
    RM->>GitHub: RepositoriesGet
    GitHub-->>RM: RepoObject
    
    alt Repository is fork (repo.Parent != nil)
        RM->>RM: UpdateReleaseForRepoParent
        RM->>GitHub: RepositoriesGetReleaseByTag
        GitHub-->>RM: ReleaseObject
        RM->>GitHub: RepositoriesEditRelease
        GitHub-->>RM: Success
    else Not a fork or upstream update failed
        RM->>RM: UpdateReleaseForRepoLocal
        RM->>GitHub: RepositoriesGetReleaseByTag
        GitHub-->>RM: ReleaseObject
        RM->>GitHub: RepositoriesEditRelease
        GitHub-->>RM: Success
    end
```

Sources: [.github/workflows/release.yml:1-57](), [cmd/generate_changelog/internal/release.go:16-144]()

The `ReleaseManager` defined in `cmd/generate_changelog/internal/release.go` handles this update, including logic to attempt updating the upstream repository if the current repository is a fork [cmd/generate_changelog/internal/release.go:16-21, 107-120](). It uses the `go-github` client to interact with the GitHub API [cmd/generate_changelog/internal/release.go:90-100]().

Sources: [.github/workflows/release.yml:54-57](), [cmd/generate_changelog/internal/release.go:16-144]()

## Continuous Integration Workflow

The `.github/workflows/ci.yml` workflow runs tests and code quality checks on every push to `main` and every pull request [.github/workflows/ci.yml:3-14]().

### CI Pipeline Steps

1. **Test Execution:** Runs all Go tests using `go test -v ./...` [.github/workflows/ci.yml:30-31]().
2. **Race Condition Testing:** Executes `go test -race` on critical packages (`./internal/plugins/...`, `./internal/server/...`, `./internal/core/...`) [.github/workflows/ci.yml:33-34]().
3. **Modernization Check:** Uses the `modernize` analyzer to check for newer Go language idioms [.github/workflows/ci.yml:36-39]().
4. **Nix Formatting Check:** Verifies formatting and Nix flake consistency using `nix flake check` [.github/workflows/ci.yml:40-44]().
5. **Windows Tests:** A dedicated job `test-windows` runs tests specifically for the `internal/domain` package on `windows-latest` to ensure compatibility, as other packages may not yet pass on Windows [.github/workflows/ci.yml:46-63](). The `internal/domain` package includes file management logic, which is critical for cross-platform stability [internal/domain/file_manager.go:1-215](), [internal/domain/file_manager_test.go:1-249]().

Sources: [.github/workflows/ci.yml:1-63](), [internal/domain/file_manager.go:1-215](), [internal/domain/file_manager_test.go:1-249]()

## Patterns Artifact Workflow

The `.github/workflows/patterns.yaml` workflow creates a versioned artifact containing the patterns directory whenever pattern files change [.github/workflows/patterns.yaml:4-6]().

### Pattern Change Detection

The workflow uses `git diff --quiet HEAD~1 -- data/patterns` to verify that changes actually exist in the patterns directory before zipping and uploading the `patterns.zip` artifact [.github/workflows/patterns.yaml:18-38]().

Sources: [.github/workflows/patterns.yaml:1-38]()

## Workflow Permissions and Security

All workflows use `secrets.GITHUB_TOKEN`. Required permissions are declared per job:

| Workflow | Job | Permissions |
|----------|-----|-------------|
| `update-version-and-create-tag.yml` | `update-version` | `contents: write` [.github/workflows/update-version-and-create-tag.yml:17-18]() |
| `release.yml` | `test` | `contents: read` [.github/workflows/release.yml:14-15]() |
| `release.yml` | `build` | `contents: write` [.github/workflows/release.yml:36-37]() |
| `ci.yml` | `test` | `contents: read` [.github/workflows/ci.yml:19-20]() |
| `ci.yml` | `test-windows` | `contents: read` [.github/workflows/ci.yml:49-50]() |

Sources: [.github/workflows/update-version-and-create-tag.yml:17-18](), [.github/workflows/release.yml:14-15,36-37](), [.github/workflows/ci.yml:19-20,49-50]()

---

# Page: Build and Development Environment

# Build and Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc](.envrc)
- [.vscode/settings.json](.vscode/settings.json)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/plugins/ai/anthropic/anthropic.go](internal/plugins/ai/anthropic/anthropic.go)
- [internal/plugins/ai/anthropic/anthropic_sampling_test.go](internal/plugins/ai/anthropic/anthropic_sampling_test.go)
- [internal/plugins/ai/anthropic/anthropic_stream_test.go](internal/plugins/ai/anthropic/anthropic_stream_test.go)
- [internal/plugins/ai/anthropic/anthropic_test.go](internal/plugins/ai/anthropic/anthropic_test.go)
- [nix/pkgs/fabric/default.nix](nix/pkgs/fabric/default.nix)
- [nix/shell.nix](nix/shell.nix)
- [nix/treefmt.nix](nix/treefmt.nix)

</details>



This page covers the tooling, configuration, and automation used to build, test, format, and package the Fabric binary. It describes how the components fit together at a system level and links to child pages for deeper coverage of each subsystem.

For information about the release version numbering scheme, see [Automated Version Management and Release System](#8). For contributing patterns or AI vendor plugins, see [Contributing and Extending Fabric](#10).

---

## Overview

Fabric uses a combination of Go modules, Nix, and treefmt to manage dependencies, reproducible builds, and code formatting [flake.nix:1-107](), [nix/treefmt.nix:1-25](). These tools serve distinct roles across the codebase:

| Tool | Role | Primary File | Key Outputs |
|---|---|---|---|
| Go modules | Dependency management, compilation | `go.mod` | Vendored dependencies, build cache |
| Nix flake | Reproducible dev shell, package build, formatting | [flake.nix:1-107]() | `packages.fabric`, `packages.fabric-slim`, `devShells.default` |
| gomod2nix | Bridges Go modules into Nix builds | [flake.nix:13-16]() | Nix-compatible dependency hashes |
| treefmt | Unified code formatter (Go + Nix) | [nix/treefmt.nix:1-25]() | Formatted source via `nix fmt` |

The build system is designed for reproducibility via Nix and cross-platform compatibility [flake.nix:1-107]().

### Build Pipeline Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Dev["DeveloperWorkflow"]
        Packaging["BinaryPackaging"]
    end
    subgraph "CodeEntitySpace"
        FLAKE["flake.nix"]
        SHELL["nix/shell.nix"]
        PKGDEF["nix/pkgs/fabric/default.nix"]
        FMT["nix/treefmt.nix"]
    end
    Dev --> FLAKE
    Dev --> SHELL
    Dev --> FMT
    Packaging --> PKGDEF
```
Sources: [flake.nix:1-107](), [nix/pkgs/fabric/default.nix:9-15](), [nix/treefmt.nix:1-25]()

---

## 9.1. Nix Flake Configuration

The `flake.nix` at the root of the repository exposes outputs for all supported systems via `forAllSystems` [flake.nix:29-31](). It defines a "slim" package containing only the binary and a "default" package that includes runtime dependencies like `yt-dlp` [flake.nix:81-97](). The `flake.lock` file ensures that all Nix inputs are pinned to specific versions for reproducible builds [flake.lock:1-119]().

### Flake Outputs Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ReproducibleBuilds["ReproducibleBuilds"]
        EnvironmentSetup["EnvironmentSetup"]
    end
    subgraph "CodeEntitySpace"
        FN["flake.nix"]
        SHELL["nix/shell.nix"]
        SLIM["nix/pkgs/fabric/default.nix"]
        GOMOD["gomod2nix.toml"]
    end
    ReproducibleBuilds --> FN
    ReproducibleBuilds --> SLIM
    ReproducibleBuilds --> GOMOD
    EnvironmentSetup --> SHELL
```
Sources: [flake.nix:29-105](), [nix/shell.nix:9-24](), [nix/pkgs/fabric/default.nix:9-35]()

For details on flake outputs, `gomod2nix`, and shell configurations, see [Nix Flake Configuration](#9.1).

---

## 9.2. GoReleaser and Distribution

GoReleaser automates cross-platform compilation, packaging, and publishing of binaries and container images. It injects version metadata via `ldflags` and generates archives for multiple operating systems and architectures. The `ldflags` are configured in `nix/pkgs/fabric/default.nix` to include `-s` and `-w` for smaller binaries [nix/pkgs/fabric/default.nix:18-21]().

For details on the GoReleaser configuration, cross-compilation matrix, and distribution channels, see [GoReleaser and Distribution](#9.2).

Sources: [nix/pkgs/fabric/default.nix:18-21]()

---

## 9.3. Dependency Management

The project declares Go module dependencies managed via standard Go tooling, specified in `go.mod`. The Nix build consumes a parallel dependency snapshot defined in `gomod2nix.toml` referenced by `nix/pkgs/fabric/default.nix` [nix/pkgs/fabric/default.nix:14](). The `gomod2nix` tool is used to generate this snapshot from the Go modules [flake.nix:13-16]().

Dependency update workflows are streamlined via helper scripts in the development shell, such as `update-mod` which automates `go get`, `go mod tidy`, and `gomod2nix generate` [nix/shell.nix:19-23]().

For details on managing dependencies, updating Go versions, and synchronizing `gomod2nix.toml`, see [Dependency Management](#9.3).

Sources: [nix/shell.nix:19-23](), [nix/pkgs/fabric/default.nix:14](), [flake.nix:13-16]()

---

## 9.4. Development Environment Setup

Setting up a local development environment is streamlined via Nix shells, direnv integration, and standard Go toolchains [nix/shell.nix:9-24](), [.envrc:1-2](). The `nix/shell.nix` defines the development environment, including `goVersion`, `pkgs.gopls`, `pkgs.gotools`, and `pkgs.goimports-reviser` [nix/shell.nix:11-15](). A `shellHook` is used to set `GOTOOLCHAIN=local` to prevent Go from downloading newer toolchains [nix/shell.nix:26-27]().

| Variable | Value | Where Set | Purpose |
|---|---|---|---|
| `GOTOOLCHAIN` | `local` | [nix/shell.nix:27]() | Prevents Go from downloading a newer toolchain |
| `watch_file` | `nix/shell.nix` | [.envrc:1]() | Triggers direnv reload on shell changes |

For step-by-step instructions on setting up your workstation, container tools, and shell integration, see [Development Environment Setup](#9.4).

Sources: [nix/shell.nix:27](), [.envrc:1-2](), [nix/shell.nix:9-24](), [nix/shell.nix:11-15]()

---

## 9.5. Testing and Quality Assurance

Code quality and correctness are maintained through comprehensive Go unit tests, formatting checks, and automated Nix checks [flake.nix:51-53](). All formatting is managed by treefmt, configured in `nix/treefmt.nix` [nix/treefmt.nix:1-25](). The `flake.nix` defines a `checks.formatting` output that uses `treefmtEval` to check the code formatting [flake.nix:51-53](). 

| Formatter | Scope | Configuration | Enforced In |
|---|---|---|---|
| `gofmt` | `*.go` | Uses `GOTOOLCHAIN=local` wrapper | [nix/treefmt.nix:17-23]() |
| `goimports` | `*.go` | Wrapper script via `pkgs.gotools` | [nix/treefmt.nix:10-16]() |
| `nixfmt` | `*.nix` | Canonical Nix formatter | [nix/treefmt.nix:8]() |
| `deadnix` | `*.nix` | Removes unused Nix bindings | [nix/treefmt.nix:6]() |
| `statix` | `*.nix` | Nix linter / anti-pattern checker | [nix/treefmt.nix:7]() |

For details on running test suites, writing assertions, and reviewing CI workflows, see [Testing and Quality Assurance](#9.5).

Sources: [flake.nix:51-53](), [nix/treefmt.nix:3-25]()

---

## Child Pages

| Page | Topic |
|---|---|
| [Nix Flake Configuration](#9.1) | `flake.nix` outputs, `gomod2nix`, `treefmt`, `packages.fabric` vs `packages.fabric-slim`. |
| [GoReleaser and Distribution](#9.2) | GoReleaser build matrix, binary naming, ldflags version injection. |
| [Dependency Management](#9.3) | Go modules, `gomod2nix.toml`, and the `update-mod` helper script. |
| [Development Environment Setup](#9.4) | `nix develop`, shell hooks, devcontainer support, and local prerequisites. |
| [Testing and Quality Assurance](#9.5) | `go test`, modernize analysis, and CI checks. |

---

# Page: Nix Flake Configuration

# Nix Flake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc](.envrc)
- [CHANGELOG.md](CHANGELOG.md)
- [cmd/fabric/version.go](cmd/fabric/version.go)
- [cmd/generate_changelog/changelog.db](cmd/generate_changelog/changelog.db)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [nix/pkgs/fabric/default.nix](nix/pkgs/fabric/default.nix)
- [nix/pkgs/fabric/gomod2nix.toml](nix/pkgs/fabric/gomod2nix.toml)
- [nix/pkgs/fabric/version.nix](nix/pkgs/fabric/version.nix)
- [nix/shell.nix](nix/shell.nix)
- [nix/treefmt.nix](nix/treefmt.nix)

</details>



This document describes Fabric's Nix flake configuration system, which provides reproducible builds and development environments through declarative package management. It covers the core flake definition `flake.nix` [flake.nix:1-107](), the development shell setup `nix/shell.nix` [nix/shell.nix:1-32](), the automated formatting configuration `nix/treefmt.nix` [nix/treefmt.nix:1-25](), and the package definition `nix/pkgs/fabric/default.nix` [nix/pkgs/fabric/default.nix:1-44]().

## Purpose and Scope

The Nix configuration serves four primary functions:

1. **Reproducible Builds**: Enables bit-for-bit identical builds across different systems by pinning the entire dependency graph, including the Go toolchain and system libraries via `flake.lock` [flake.nix:4-17](), [flake.lock:1-119]().
2. **Development Environment**: Provides a consistent `nix develop` shell (`devShells.default`) containing all necessary tools (`go`, `gopls`, `gomod2nix`) without requiring manual installation [nix/shell.nix:9-24]().
3. **Code Quality**: Orchestrates automated formatting and linting via `treefmt` (`formatter`, `checks.formatting`) to ensure codebase consistency [nix/treefmt.nix:5-24](), [flake.nix:49-53]().
4. **Toolchain Enforcement**: The Nixpkgs version is pinned (`nixos-unstable`) to ensure an appropriate Go release is provided via `getGoVersion` [flake.nix:5](), [flake.nix:31]().

Sources: [flake.nix:4-31](), [flake.nix:49-53](), [nix/shell.nix:9-24](), [nix/treefmt.nix:5-24](), [flake.lock:1-119]()

## Architecture Overview

The Nix setup is modularized into several files, coordinated by the top-level `flake.nix` [flake.nix:19-47]().

### Nix System Components
| File Path | Role | Key Function/Entity |
| :--- | :--- | :--- |
| [flake.nix]() | Main Entry Point | `outputs`, `forAllSystems`, `devShells`, `packages` [flake.nix:19-105]() |
| [nix/shell.nix]() | Dev Environment | `pkgs.mkShell`, `update-mod` [nix/shell.nix:9-24]() |
| [nix/treefmt.nix]() | Linting/Formatting | `treefmtEval`, `programs.gofmt`, `programs.goimports` [nix/treefmt.nix:5-24]() |
| [nix/pkgs/fabric/default.nix]() | Build Logic | `buildGoApplication` [nix/pkgs/fabric/default.nix:9]() |

Title: "Nix Configuration Dependency Graph"
```mermaid
graph TD
    FlakeNix["flake.nix"] --> ShellNix["nix/shell.nix"]
    FlakeNix --> TreefmtNix["nix/treefmt.nix"]
    FlakeNix --> DefaultNix["nix/pkgs/fabric/default.nix"]
    DefaultNix --> GomodToml["nix/pkgs/fabric/gomod2nix.toml"]
    
    FlakeNix --> Nixpkgs["nixpkgs"]
    FlakeNix --> Gomod2nix["gomod2nix"]
    FlakeNix --> TreefmtNixLib["treefmt-nix"]
```

Sources: [flake.nix:1-107](), [nix/shell.nix:1-32](), [nix/pkgs/fabric/default.nix:1-44]()

## Core Flake Inputs and Outputs

The `flake.nix` file defines the project dependencies and the outputs available to users [flake.nix:1-107]().

### Inputs
Fabric relies on the following external flakes:
* **nixpkgs**: Uses the `nixos-unstable` branch [flake.nix:5](). The locked revision provides the updated Go toolchain [flake.lock:42-57]().
* **treefmt-nix**: Provides a unified interface for multiple formatters [flake.nix:8-11]().
* **gomod2nix**: A tool to convert `go.mod` files into Nix expressions for reproducible Go builds [flake.nix:13-16]().

### Outputs
The flake provides several outputs for different use cases:
* **packages.default**: The full `fabric` package, which wraps `fabricSlim` and bundles `pkgs.yt-dlp` as a runtime dependency [flake.nix:81-100]().
* **packages.fabric-slim**: A minimal build of the `fabric` binary without extra bundled tools [flake.nix:102]().
* **devShells.default**: An interactive development environment instantiated via `import ./nix/shell.nix` [flake.nix:55-69]().
* **formatter**: The `treefmt` wrapper evaluated via `treefmtEval` [flake.nix:33-49]().

Sources: [flake.nix:4-27](), [flake.nix:33-49](), [flake.nix:55-105](), [flake.lock:42-57]()

## Development Environment (devShell)

The development shell is defined in `nix/shell.nix` and provides a turnkey environment for contributors [nix/shell.nix:1-32]().

### Toolchain Composition
The shell is built using `pkgs.mkShell` and includes the following components:
* **Go**: Uses `goVersion` (`go_latest`) from nixpkgs [nix/shell.nix:11](), [flake.nix:31]().
* **LSP & Tooling**: `pkgs.gopls`, `pkgs.gotools`, `pkgs.go-tools`, and `pkgs.goimports-reviser` [nix/shell.nix:12-15]().
* **Nix Integration**: `gomod2nix` and `goEnv` for reproducible Go module resolution [nix/shell.nix:16-17](), [flake.nix:60-63]().

### Helper Commands
The shell defines a custom `update-mod` script to streamline dependency management [nix/shell.nix:19-23]():

```bash
# update-mod script contents:
go get -u
go mod tidy
gomod2nix generate --outdir nix/pkgs/fabric
```

The shell also sets the `GOTOOLCHAIN=local` environment variable in its `shellHook` to ensure the Nix-provided Go version is used [nix/shell.nix:26-30](). Users can enter this environment automatically using `direnv` as specified in `.envrc` [.envrc:1-2]().

Sources: [nix/shell.nix:1-32](), [flake.nix:31](), [flake.nix:60-63](), [.envrc:1-2]()

## Build Process and Package Definition

The primary build logic resides in `nix/pkgs/fabric/default.nix`, utilizing the `buildGoApplication` function from `gomod2nix` [nix/pkgs/fabric/default.nix:1-44]().

### Build Configuration
The build process includes several critical steps:
1. **Version Injection**: Imports the version string from `nix/pkgs/fabric/version.nix` via `import ./version.nix` [nix/pkgs/fabric/default.nix:11]().
2. **Dependency Locking**: References `gomod2nix.toml` for cryptographically verified dependencies [nix/pkgs/fabric/default.nix:14]().
3. **Toolchain Pinning**: Sets `GOTOOLCHAIN=local` in `preBuild` to prevent Go from downloading unverified toolchains [nix/pkgs/fabric/default.nix:26-28]().
4. **Shell Completions**: Automatically installs Zsh, Bash, and Fish completions during the `postInstall` phase using `installShellFiles` [nix/pkgs/fabric/default.nix:30-35]().

### The "Fabric" vs "Fabric-Slim" Distinction
The flake produces two variants of the package:
* **fabric-slim**: The raw Go binary produced by `buildGoApplication` [flake.nix:76-80](), [flake.nix:102]().
* **fabric**: A `symlinkJoin` package that bundles `fabricSlim` with `pkgs.yt-dlp`. It uses `makeWrapper` to ensure `yt-dlp` is available in the `PATH` when running the `fabric` binary [flake.nix:81-97]().

Sources: [nix/pkgs/fabric/default.nix:1-44](), [flake.nix:71-105]()

## Code Formatting and Linting

Fabric uses `treefmt` via `treefmt-nix` to manage multiple formatters through a single configuration in `nix/treefmt.nix` [nix/treefmt.nix:1-25](), [flake.nix:33-46]().

| Tool | Purpose | Configuration |
| :--- | :--- | :--- |
| **deadnix** | Removes unused Nix code | `deadnix.enable = true` [nix/treefmt.nix:6]() |
| **statix** | Lints Nix code | `statix.enable = true` [nix/treefmt.nix:7]() |
| **nixfmt** | Formats Nix code | `nixfmt.enable = true` [nix/treefmt.nix:8]() |
| **goimports** | Formats Go imports | Wrapped to ensure `GOTOOLCHAIN=local` [nix/treefmt.nix:10-16]() |
| **gofmt** | Formats Go code | Wrapped to ensure `GOTOOLCHAIN=local` [nix/treefmt.nix:17-23]() |

Sources: [nix/treefmt.nix:1-25](), [flake.nix:33-46]()

## Data Flow: Build and Environment

Title: "Nix Build and Environment Data Flow"
```mermaid
graph LR
    GoMod["go.mod"] --> BuildGoApp["buildGoApplication"]
    GomodTomlFile["gomod2nix.toml"] --> BuildGoApp
    VersionNix["version.nix"] --> BuildGoApp
    
    BuildGoApp --> FabricSlim["packages.fabric-slim"]
    FabricSlim --> SymlinkJoin["pkgs.symlinkJoin"]
    SymlinkJoin --> FabricFull["packages.default"]
    
    MkShell["pkgs.mkShell"] --> DevShell["devShells.default"]
```

Sources: [flake.nix:48-105](), [nix/pkgs/fabric/default.nix:9-14](), [nix/shell.nix:9-31]()

## Code Entity Architecture Mapping

Title: "Nix Flake Code Entity Space Mapping"
```mermaid
graph TD
    subgraph FlakeOutputs ["flake.nix Outputs"]
        F1["forAllSystems"]
        F2["devShells.default"]
        F3["packages.default"]
        F4["formatter"]
    end

    subgraph PackageDefinitions ["Package and Shell Code"]
        P1["buildGoApplication"] -->|uses| P2["nix/pkgs/fabric/gomod2nix.toml"]
        P1 -->|injects| P3["nix/pkgs/fabric/version.nix"]
        S1["pkgs.mkShell"] -->|loads| S2["nix/shell.nix"]
        T1["treefmtEval"] -->|evaluates| T2["nix/treefmt.nix"]
    end

    F2 --> S1
    F3 --> P1
    F4 --> T1
```

Sources: [flake.nix:19-105](), [nix/shell.nix:1-32](), [nix/treefmt.nix:1-25](), [nix/pkgs/fabric/default.nix:1-44]()

## Automated Checks

The flake defines a `checks` output that is evaluated across all supported systems in CI [flake.nix:51-53]():
* **formatting**: Evaluates whether the current codebase complies with the `treefmt` rules defined in `treefmtEval` using `treefmtEval.${system}.config.build.check self` [flake.nix:51-53]().

This ensures that any PR submitted to the repository maintains the project's formatting standards before it can be merged.

Sources: [flake.nix:33-46](), [flake.nix:51-53]()

---

# Page: GoReleaser and Distribution

# GoReleaser and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/patterns.yaml](.github/workflows/patterns.yaml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/update-version-and-create-tag.yml](.github/workflows/update-version-and-create-tag.yml)
- [.goreleaser.yaml](.goreleaser.yaml)
- [cmd/generate_changelog/internal/release.go](cmd/generate_changelog/internal/release.go)
- [docs/Go-Updates-September-2025.md](docs/Go-Updates-September-2025.md)
- [internal/domain/file_manager.go](internal/domain/file_manager.go)
- [internal/domain/file_manager_test.go](internal/domain/file_manager_test.go)
- [scripts/docker/Dockerfile](scripts/docker/Dockerfile)
- [scripts/docker/README.md](scripts/docker/README.md)

</details>



This document covers Fabric's cross-platform binary build and distribution system using GoReleaser. It explains how the `.goreleaser.yaml` configuration drives automated multi-platform compilation, archive generation, and GitHub release publishing. For information about the automated version bumping and tagging process that triggers releases, see [Version System Overview](8.1). For changelog generation that enhances release descriptions, see [Release Aggregation and AI Summarization](8.7).

## Purpose and Scope

GoReleaser automates the process of compiling Fabric binaries for multiple operating systems and architectures, packaging them into distributable archives, and publishing GitHub releases. The system is triggered automatically when version tags are pushed to the repository, and it runs as part of the CI/CD pipeline defined in `[.github/workflows/release.yml:1-10]`.

Sources: `[.github/workflows/release.yml:1-10]`

## Release Trigger Mechanism

The GoReleaser build process is initiated through two distinct trigger paths that ensure releases only occur when a new version tag is created.

### Version to Code Entity Mapping: Release Triggers

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL1["TriggerReleaseOnNewVersion"]
        NL2["AutomateCrossPlatformBuilds"]
    end

    subgraph "CodeEntitySpace"
        Workflow1[".github/workflows/release.yml"]
        Workflow2[".github/workflows/update-version-and-create-tag.yml"]
        GoreleaserConf[".goreleaser.yaml"]
        
        Trigger1["on_push_tags_v"]
        Trigger2["on_repository_dispatch_tag_created"]
        
        DispatchFunc["curl_POST_dispatches"]
    end

    NL1 --> Trigger1
    NL1 --> Trigger2
    Trigger1 --> Workflow1
    Trigger2 --> Workflow1
    DispatchFunc --> Trigger2
    Workflow2 -- "triggers via" --> DispatchFunc
    Workflow1 -- "executes" --> GoreleaserConf
    NL2 --> GoreleaserConf
```
Sources: `[.github/workflows/release.yml:3-9]`, `[.github/workflows/update-version-and-create-tag.yml:127-135]`

The release workflow in `[.github/workflows/release.yml:3-9]` is triggered by two mechanisms:

| Trigger Type | Configuration | Purpose |
|-------------|---------------|---------|
| Tag Push | `on: push: tags: ["v*"]` | Direct trigger when tags matching `v*` pattern are pushed `[.github/workflows/release.yml:6-8]` |
| Repository Dispatch | `on: repository_dispatch: types: [tag_created]` | Custom event dispatched by version workflow for immediate feedback `[.github/workflows/release.yml:4-5]` |

The repository dispatch mechanism at `[.github/workflows/update-version-and-create-tag.yml:127-135]` uses the GitHub API to trigger the release workflow immediately after tag creation, passing the tag name in the `client_payload`:

```json
"client_payload": {"tag": "${{ steps.increment_version.outputs.new_tag }}"}
```

Sources: `[.github/workflows/release.yml:3-9]`, `[.github/workflows/update-version-and-create-tag.yml:127-135]`

## Repository Ownership Validation

The build job includes a critical safety check to ensure releases only run in the main upstream repository:

```yaml
if: ${{ github.repository_owner == 'danielmiessler' }}
```

This prevents forks from attempting to publish releases to GitHub, which would fail due to lack of permissions and consume unnecessary CI resources `[.github/workflows/release.yml:32]`.

Sources: `[.github/workflows/release.yml:32]`

## Pre-Build Test Gate

Before GoReleaser executes, the workflow runs a comprehensive test suite to validate code quality. The release job explicitly depends on the test job completion via `needs: [test]` `[.github/workflows/release.yml:34]`. Tests are executed using `go test -v ./...` `[.github/workflows/release.yml:28]`.

Sources: `[.github/workflows/release.yml:11-34]`

## GoReleaser Configuration Structure

The `.goreleaser.yaml` file defines the complete build and distribution strategy using GoReleaser v2 configuration format `[.goreleaser.yaml:4]`.

### Project Metadata

The configuration begins with project-level settings at `[.goreleaser.yaml:4-9]`:

| Setting | Value | Purpose |
|---------|-------|---------|
| `version` | `2` | GoReleaser configuration schema version |
| `project_name` | `fabric` | Name used in release artifacts and titles |
| `before.hooks` | `go mod tidy` | Pre-build cleanup of Go dependencies |

Sources: `[.goreleaser.yaml:4-9]`

## Build Configuration

GoReleaser defines two separate build targets to handle platform-specific requirements, particularly for Windows which uses different default settings.

### Default Build Target (Linux/macOS)

The `default` build at `[.goreleaser.yaml:12-26]` produces static binaries for Unix-like systems:

```yaml
- id: default
  env:
    - CGO_ENABLED=0
  goos:
    - darwin
    - linux
  main: ./cmd/fabric
  binary: fabric
```

Sources: `[.goreleaser.yaml:12-26]`

### Windows Build Target

The `windows-build` target at `[.goreleaser.yaml:28-41]` uses identical settings but targets Windows exclusively:

```yaml
- id: windows-build
  env:
    - CGO_ENABLED=0
  goos:
    - windows
  main: ./cmd/fabric
  binary: fabric
```

Sources: `[.goreleaser.yaml:28-41]`

## Build Metadata Injection via ldflags

Both build targets inject version and build metadata into the compiled binary using Go's linker flags. This allows the application to report its version at runtime.

### Mapping: Build Variables to Code Constants

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL3["InjectVersionAndMetadata"]
    end

    subgraph "CodeEntitySpace"
        V1["VersionPlaceholder"]
        V2["ShortCommitPlaceholder"]
        V3["DatePlaceholder"]
        V4["TagPlaceholder"]

        L1["main_version"]
        L2["main_commit"]
        L3["main_date"]
        L4["main_tag"]

        Target["cmd_fabric_version_go"]
    end

    NL3 --> V1
    NL3 --> V2
    NL3 --> V3
    NL3 --> V4

    V1 --> L1
    V2 --> L2
    V3 --> L3
    V4 --> L4
    L1 --> Target
    L2 --> Target
    L3 --> Target
    L4 --> Target
```
Sources: `[.goreleaser.yaml:20-26]`, `[.goreleaser.yaml:35-41]`, `[.github/workflows/update-version-and-create-tag.yml:74-78]`

The ldflags configuration at `[.goreleaser.yaml:20-26]` and `[.goreleaser.yaml:35-41]`:

| Flag | Purpose |
|------|---------|
| `-s -w` | Strip debugging information, reduce binary size |
| `-X main.version={{.Version}}` | Inject version tag into `version` variable in main package |
| `-X main.commit={{.ShortCommit}}` | Inject git commit hash |
| `-X main.date={{.Date}}` | Inject build timestamp |
| `-X main.builtBy=goreleaser` | Mark binary as built by GoReleaser |
| `-X main.tag={{.Tag}}` | Inject full tag name |

Sources: `[.goreleaser.yaml:20-26]`, `[.goreleaser.yaml:35-41]`

## Archive Generation and Naming

GoReleaser packages compiled binaries into distributable archives with platform-appropriate formats and naming conventions.

### Archive Format Strategy

The archive configuration at `[.goreleaser.yaml:43-56]` applies different compression formats based on the target operating system:

| Platform | Format | Rationale |
|----------|--------|-----------|
| Linux | `tar.gz` | Standard Unix archive format `[.goreleaser.yaml:44]` |
| macOS | `tar.gz` | Standard Unix archive format `[.goreleaser.yaml:44]` |
| Windows | `zip` | Native Windows archive format via `format_overrides` `[.goreleaser.yaml:54-56]` |

Sources: `[.goreleaser.yaml:43-56]`

### Archive Naming Template

The name template at `[.goreleaser.yaml:46-52]` produces platform-compatible archive names that match standard naming conventions:

```
{{ .ProjectName }}_{{- title .Os }}_{{- if eq .Arch "amd64" }}x86_64
{{- else if eq .Arch "386" }}i386
{{- else }}{{ .Arch }}{{ end }}
{{- if .Arm }}v{{ .Arm }}{{ end }}
```

Sources: `[.goreleaser.yaml:46-52]`

## Release Workflow Execution

The release workflow executes GoReleaser and performs post-release tasks in a coordinated sequence.

### GoReleaser Action Configuration

The workflow invokes GoReleaser at `[.github/workflows/release.yml:47-53]` using the official GitHub Action:

```yaml
- name: Run GoReleaser
  uses: goreleaser/goreleaser-action@v6
  with:
    distribution: goreleaser
    args: release --clean
  env:
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

Sources: `[.github/workflows/release.yml:47-53]`

## Release Description Enhancement

After GoReleaser publishes the release, the workflow runs a post-processing step to enhance the release description with AI-generated content from the changelog system `[.github/workflows/release.yml:54-57]`.

This step invokes the `generate_changelog` tool with the `--release` flag:

```yaml
run: go run ./cmd/generate_changelog --release ${{ github.event.client_payload.tag || github.ref_name }}
```

The logic for updating the release description is implemented in `ReleaseManager.UpdateReleaseDescription` `[cmd/generate_changelog/internal/release.go:72-129]`. This function fetches the AI summary from the cache `[cmd/generate_changelog/internal/release.go:73-81]` and uses the GitHub API to update the release body `[cmd/generate_changelog/internal/release.go:131-143]`. 

The `ReleaseManager` also extracts repository metadata from the git remote via `getGitHubInfo` to identify the owner and repo name `[cmd/generate_changelog/internal/release.go:23-47]`. It includes logic to handle forks by attempting to update the upstream parent repository first if the current repository is identified as a fork `[cmd/generate_changelog/internal/release.go:102-120]`.

Sources: `[.github/workflows/release.yml:54-57]`, `[cmd/generate_changelog/internal/release.go:23-144]`

## Docker Image Distribution

Fabric also provides a Docker image for running the CLI, defined in `scripts/docker/Dockerfile` `[scripts/docker/Dockerfile:1-58]`. This image is built separately from GoReleaser but serves a similar distribution purpose.

### Dockerfile Structure

The Dockerfile uses a multi-stage build process:

1. **`builder` stage**:
   * Starts from `alpine` base image `[scripts/docker/Dockerfile:8]`.
   * Installs build dependencies and a pinned Go toolchain version `[scripts/docker/Dockerfile:3-5]`. The Go version is dynamically selected based on `TARGETARCH` `[scripts/docker/Dockerfile:21-25]`.
   * Downloads Go modules `[scripts/docker/Dockerfile:33]`.
   * Copies the source code `[scripts/docker/Dockerfile:35]`.
   * Builds the `fabric` binary with `CGO_ENABLED=0` and `ldflags="-s -w"` for a static, stripped binary `[scripts/docker/Dockerfile:37]`.

2. **Final stage**:
   * Starts from `alpine` base image `[scripts/docker/Dockerfile:39]`.
   * Installs `ca-certificates`, `python3`, and `py3-pip` for runtime dependencies like `yt-dlp` `[scripts/docker/Dockerfile:43-46]`.
   * Copies the built `fabric` binary from the `builder` stage to `/usr/local/bin/fabric` `[scripts/docker/Dockerfile:48]`.
   * Exposes port `8080` for the web server `[scripts/docker/Dockerfile:50]`.
   * Creates a non-root `appuser` and sets it as the default user for security `[scripts/docker/Dockerfile:53-56]`.
   * Sets `ENTRYPOINT ["fabric"]` to run the CLI by default `[scripts/docker/Dockerfile:58]`.

The `Dockerfile` specifies `GO_VERSION=1.25.9` as the default Go version for building, along with SHA256 checksums for `amd64` and `arm64` architectures `[scripts/docker/Dockerfile:3-5]`. This ensures a consistent and secure build environment.

Sources: `[scripts/docker/Dockerfile:1-58]`, `[docs/Go-Updates-September-2025.md:52-53]`

### Docker Image Configuration Persistence

The Docker image is designed to allow persistence of configuration by mounting a volume for `~/.config/fabric`. This enables users to retain their `.env` file and downloaded patterns across container runs `[scripts/docker/README.md:12-36]`.

### Running the Web Server in Docker

To run Fabric's REST API server within Docker, port `8080` must be exposed and mapped. An API key is mandatory for non-loopback binds, which can be provided via the `FABRIC_API_KEY` environment variable `[scripts/docker/README.md:40-49]`.

### Multi-Architecture Builds

For multi-architecture Docker builds, such as those published to GitHub Container Registry (GHCR), the image description should be set via annotations in the manifest rather than directly in the Dockerfile `LABEL`. This ensures proper display of metadata for multi-arch images `[scripts/docker/README.md:54-64]`.

Sources: `[scripts/docker/Dockerfile:41]`, `[scripts/docker/README.md:1-64]`

## Integration with Version Management System

The GoReleaser distribution system is tightly coupled with Fabric's automated version management workflow.

### Version File Synchronization

The version workflow updates multiple files that GoReleaser and distribution systems consume:

| File | Update Location | Purpose |
|------|----------------|---------|
| `cmd/fabric/version.go` | `[.github/workflows/update-version-and-create-tag.yml:74-78]` | Go binary versioning constant |
| `nix/pkgs/fabric/version.nix` | `[.github/workflows/update-version-and-create-tag.yml:80-82]` | Nix package versioning |
| `nix/pkgs/fabric/gomod2nix.toml` | `[.github/workflows/update-version-and-create-tag.yml:88-90]` | Nix dependency locking |

Sources: `[.github/workflows/update-version-and-create-tag.yml:74-90]`, `[.goreleaser.yaml:20-26]`

## Pattern Artifact Distribution

In addition to binary releases, Fabric packages and uploads its AI patterns as a separate artifact when changes are detected in the `data/patterns/` directory `[.github/workflows/patterns.yaml:1-6]`.

### Pattern Packaging to Code Entity Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL4["PackageAndUploadPatterns"]
    end

    subgraph "CodeEntitySpace"
        Trigger["push_data_patterns"]
        Check["git_diff_HEAD"]
        Zip["zip_patterns_zip"]
        Upload["actions_upload_artifact"]
    end

    NL4 --> Trigger
    Trigger --> Check
    Check -- "changes=true" --> Zip
    Zip --> Upload
```
Sources: `[.github/workflows/patterns.yaml:3-38]`

This ensures that the latest pattern definitions are always available for distribution and CI consumption alongside the compiled binaries `[.github/workflows/patterns.yaml:33-38]`.

Sources: `[.github/workflows/patterns.yaml:1-38]`

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [CHANGELOG.md](CHANGELOG.md)
- [cmd/fabric/version.go](cmd/fabric/version.go)
- [cmd/generate_changelog/changelog.db](cmd/generate_changelog/changelog.db)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/plugins/ai/anthropic/anthropic.go](internal/plugins/ai/anthropic/anthropic.go)
- [internal/plugins/ai/anthropic/anthropic_sampling_test.go](internal/plugins/ai/anthropic/anthropic_sampling_test.go)
- [internal/plugins/ai/anthropic/anthropic_stream_test.go](internal/plugins/ai/anthropic/anthropic_stream_test.go)
- [internal/plugins/ai/anthropic/anthropic_test.go](internal/plugins/ai/anthropic/anthropic_test.go)
- [nix/pkgs/fabric/gomod2nix.toml](nix/pkgs/fabric/gomod2nix.toml)
- [nix/pkgs/fabric/version.nix](nix/pkgs/fabric/version.nix)

</details>



## Purpose and Scope

This document describes the dependency management systems used across the Fabric codebase. Fabric employs a multi-ecosystem approach to manage its technical requirements: **Go modules** for the core CLI and server logic, and **Nix** (via `gomod2nix`) for reproducible development environments and system-level packaging.

This page covers dependency declaration, the integration between Go and Nix, and the specific libraries that power Fabric's AI capabilities and content processing features, including the **Go 1.26.0** platform upgrade and updated cloud SDKs.

Sources: [go.mod:1-40](), [nix/pkgs/fabric/gomod2nix.toml:1-50]()

---

## Go Module Dependencies

Fabric's backend is written in Go and uses **Go modules** as its primary dependency management system. The main manifest is [go.mod:1-83](), which defines the module path `github.com/danielmiessler/fabric` and requires Go version `1.26.0` [go.mod:3]().

### Core Library Integrations

The Go dependency tree is structured around several critical functional areas:

**AI Provider SDKs**:
- `github.com/anthropics/anthropic-sdk-go` (v1.84.0) - Official SDK for Claude models, supporting features like thinking levels, 1M token context windows, and the Claude 5 model family [go.mod:7](), [internal/plugins/ai/anthropic/anthropic.go:13-14]().
- `github.com/openai/openai-go/v3` (v3.85.0) - Official SDK for OpenAI models [go.mod:24]().
- `github.com/aws/aws-sdk-go-v2/service/bedrock` (v1.74.0) - AWS Bedrock model hosting, supporting Guardrails and Custom Model Deployment [go.mod:11]().
- `github.com/Azure/azure-sdk-for-go/sdk/azcore` (v1.23.3) - Azure core SDK for identity and cloud integration [go.mod:41]().
- `google.golang.org/api` (v0.307.0) - Google GenAI and Gemini integration [go.mod:36]().

**Web and API Frameworks**:
- `github.com/gin-gonic/gin` (v1.12.0) - The HTTP framework powering the REST API [go.mod:14]().
- `github.com/swaggo/gin-swagger` (v1.6.1) - Automated Swagger/OpenAPI documentation generation [go.mod:31]().

**CLI and System Utilities**:
- `github.com/spf13/cobra` (v1.10.2) - CLI framework for command and flag management [go.mod:28]().
- `github.com/atotto/clipboard` (v0.1.4) - Cross-platform clipboard integration [go.mod:8]().
- `github.com/nicksnyder/go-i18n/v2` (v2.6.1) - Internationalization support [go.mod:22]().

**Content Processing**:
- `github.com/go-shiori/go-readability` (v0.0.0-20251205110129-5db1dc9836f0) - HTML to clean text conversion [go.mod:16]().
- `github.com/go-git/go-git/v5` (v5.19.3) - Git operations for versioning and changelogs [go.mod:15]().
- `github.com/mattn/go-sqlite3` (v1.14.52) - Persistence for changelog caching [go.mod:21]().

Sources: [go.mod:1-40]()

---

### Dependency Flow Diagram

The following diagram bridges the Natural Language Space to concrete Code Entity Space by illustrating how external SDKs map into internal plugin initializers and core orchestrators.

**AI Provider Integration Flow**
```mermaid
graph TD
    subgraph External_SDKs["External SDKs"]
        anthropic_sdk["github.com/anthropics/anthropic-sdk-go"]
        openai_sdk["github.com/openai/openai-go/v3"]
        aws_sdk["github.com/aws/aws-sdk-go-v2"]
        bedrock_sdk["github.com/aws/aws-sdk-go-v2/service/bedrock"]
    end

    subgraph Code_Entity_Space_Plugins["Code Entity Plugins"]
        anthropic_plugin["internal/plugins/ai/anthropic/anthropic.go::NewClient()"]
        openai_plugin["internal/plugins/ai/openai/openai.go"]
        bedrock_plugin["internal/plugins/ai/bedrock/bedrock.go"]
    end

    subgraph Core_Orchestration["Core Orchestration"]
        chatter["internal/chat/chat.go"]
        vendor_interface["internal/plugins/plugins.go"]
    end

    anthropic_sdk --> anthropic_plugin
    openai_sdk --> openai_plugin
    aws_sdk --> bedrock_plugin
    bedrock_sdk --> bedrock_plugin

    anthropic_plugin -.->|implements| vendor_interface
    openai_plugin -.->|implements| vendor_interface
    bedrock_plugin -.->|implements| vendor_interface

    vendor_interface --> chatter
```
Sources: [go.mod:7](), [go.mod:11](), [go.mod:24](), [internal/plugins/ai/anthropic/anthropic.go:118-122]()

---

## Nix and Reproducible Dependencies

Fabric uses **Nix** to ensure that the development environment and build process are identical across all platforms. This is managed through configuration files that define the project's inputs and outputs.

### gomod2nix Integration

Because Nix requires pre-calculated hashes for all dependencies to maintain purity, Fabric uses `gomod2nix`. This tool converts the `go.mod` and `go.sum` files into a Nix-compatible format.

- **`gomod2nix.toml`**: A generated file schema 3 containing hashes for every Go dependency, such as `anthropic-sdk-go` v1.84.0 [nix/pkgs/fabric/gomod2nix.toml:1-45]().
- **Dependency Locking**: Every package in `go.mod` is mapped to a specific version and sha256 hash in `gomod2nix.toml`, including core dependencies like `aws-sdk-go-v2` [nix/pkgs/fabric/gomod2nix.toml:52-54]() and generated toolchains.

### Development Shell Components

The Nix development shell provides a complete toolchain without requiring global installations. Key components include:

| Tool | Purpose |
| :--- | :--- |
| `go` (>= 1.26.0) | The specific Go compiler version required by the module [go.mod:3](). |
| `gomod2nix` | The utility that bridges Go modules and Nix by generating the hash manifest. |
| `sqlite` | Required for managing the `changelog.db` [cmd/generate_changelog/changelog.db:1](). |

Sources: [nix/pkgs/fabric/gomod2nix.toml:1-54](), [go.mod:3]()

---

### Dependency Resolution Architecture

This diagram bridges natural language configuration spaces to the underlying Nix and Go build entities.

**Nix Build and Dependency Bridge**
```mermaid
graph TB
    subgraph Go_Ecosystem_Space["Go Ecosystem Space"]
        gomod["go.mod"]
        gosum["go.sum"]
    end

    subgraph Nix_Ecosystem_Space["Nix Ecosystem Space"]
        gomod2nix_tool["gomod2nix"]
        gomod2nix_toml["nix/pkgs/fabric/gomod2nix.toml"]
        version_nix["nix/pkgs/fabric/version.nix"]
    end

    subgraph Build_Process_Entities["Build Process Entities"]
        app_version["cmd/fabric/version.go"]
    end

    gomod --> gomod2nix_tool
    gosum --> gomod2nix_tool
    gomod2nix_tool -->|generates| gomod2nix_toml
    
    version_nix -->|defines_nix_version| release_process["Build_Process"]
    app_version -->|defines_go_version| release_process
    gomod2nix_toml -->|provides_hashes| release_process
```
Sources: [go.mod:1-83](), [nix/pkgs/fabric/gomod2nix.toml:1-50](), [nix/pkgs/fabric/version.nix:1](), [cmd/fabric/version.go:3]()

---

## Go 1.26.0 Upgrade Notes

Fabric has transitioned to Go 1.26.0 [go.mod:3](). 

### Platform Requirements
- **macOS Requirement**: Requires modern macOS runtimes supported by Go 1.26.0 toolchains.
- **Container Awareness**: The runtime features container-aware `GOMAXPROCS`, automatically adjusting processor count based on container CPU limits.

### Updated AI SDK Capabilities
- **Anthropic (v1.84.0)**: Added support for **Claude Opus 5.5**, **Claude Sonnet 5.5**, and **Claude Fable 5.1** [internal/plugins/ai/anthropic/anthropic.go:131-133](). It maintains 1M token context window beta headers (`context-1m-2025-08-07`) for compatible models [internal/plugins/ai/anthropic/anthropic.go:162-179]().
- **AWS Bedrock (v1.74.0)**: Updated Bedrock service modules to support advanced **Guardrails** and custom runtime integrations [go.mod:11]().
- **Google GenAI (v0.307.0)**: Updated for latest Gemini capabilities [go.mod:36]().
- **Azure (v1.23.3)**: Updated `azcore` for improved identity management and token handling [go.mod:41]().

Sources: [go.mod:3](), [go.mod:11](), [go.mod:36](), [go.mod:41](), [internal/plugins/ai/anthropic/anthropic.go:131-179]()

---

## Library Implementation Details

### Anthropic Integration Example
The `internal/plugins/ai/anthropic/anthropic.go` file demonstrates how the `anthropic-sdk-go` dependency is consumed. 

- **Initialization**: The `NewClient` function initializes the `PluginBase` and sets up the vendor-specific `anthropic.Client` [internal/plugins/ai/anthropic/anthropic.go:118-122](). It maps specific model constants from the SDK, such as `anthropic.ModelClaudeOpus5_5` and `anthropic.ModelClaudeSonnet5_5` [internal/plugins/ai/anthropic/anthropic.go:131-150]().
- **Sampling Parameter Guard**: The function `ModelDisallowsSamplingParams` ensures that models like Claude Opus 4.7, Sonnet 5, and Fable 5 do not receive unsupported `temperature` or `top_p` parameters [internal/plugins/ai/anthropic/anthropic.go:39-46](). This is further tested in `TestBuildMessageParams_Opus47OmitsSamplingParams` [internal/plugins/ai/anthropic/anthropic_test.go:209-230]().
- **Configuration**: The `configure` method applies the API key and Base URL to the SDK options using `option.WithAPIKey` and `option.WithBaseURL` [internal/plugins/ai/anthropic/anthropic.go:118-125]().
- **Streaming**: Streaming and chat requests leverage underlying SDK message parameters with specific beta headers for features like 1M token context windows [internal/plugins/ai/anthropic/anthropic.go:162-179](). Errors during streaming are properly returned, as demonstrated in `TestSendStream_ReturnsMidStreamError` [internal/plugins/ai/anthropic/anthropic_stream_test.go:20-64]().
- **Thinking Levels**: Integration with the SDK's thinking features allows users to configure reasoning budgets. Models like `claude-opus-5-5` reject `thinking.type=disabled` and use `thinking.type=between_tools` or adaptive thinking [internal/plugins/ai/anthropic/anthropic.go:81-89]().

Sources: [internal/plugins/ai/anthropic/anthropic.go:13-194](), [internal/plugins/ai/anthropic/anthropic_test.go:209-230](), [internal/plugins/ai/anthropic/anthropic_stream_test.go:20-64]()

---

## Dependency Update Workflow

To maintain the integrity of both the Go and Nix dependency trees, developers follow a sequence of updating the module and then synchronizing the Nix environment.

**Standard Workflow**:
1. Run `go get -u` to pull new versions.
2. Run `go mod tidy` to clean up the `go.mod` and `go.sum` files.
3. Run `gomod2nix generate --outdir nix/pkgs/fabric` to regenerate the `gomod2nix.toml` file with updated hashes.
4. Synchronize versions in `cmd/fabric/version.go` [cmd/fabric/version.go:3]() and `nix/pkgs/fabric/version.nix` [nix/pkgs/fabric/version.nix:1]().

Sources: [go.mod:1-83](), [nix/pkgs/fabric/gomod2nix.toml:1-50](), [cmd/fabric/version.go:3](), [nix/pkgs/fabric/version.nix:1]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc](.envrc)
- [docs/Go-Updates-September-2025.md](docs/Go-Updates-September-2025.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [nix/pkgs/fabric/default.nix](nix/pkgs/fabric/default.nix)
- [nix/shell.nix](nix/shell.nix)
- [nix/treefmt.nix](nix/treefmt.nix)
- [scripts/docker/Dockerfile](scripts/docker/Dockerfile)
- [scripts/docker/README.md](scripts/docker/README.md)

</details>



This page provides a comprehensive technical guide for setting up a local development environment to build, test, and contribute to the Fabric codebase. It covers system prerequisites, Nix flake configurations for reproducible toolchains, containerized development via Docker scripts, Go backend build workflows, and shell completion integration.

---

## 1. Development Stack Overview

Fabric is structured as a modular AI augmentation framework written in Go, relying on Nix for declarative environment management and multi-architecture container scripts for isolated execution [flake.nix:1-3](), [scripts/docker/Dockerfile:1-58]().

### Infrastructure to Code Entity Mapping
The following diagram maps high-level environment and build components to their concrete code entities and configuration files within the repository.

Title: "Infrastructure to Code Entity Mapping"
```mermaid
graph TD
    subgraph "Logic_Layer_Go"
        Main["cmd/fabric/main.go"] --> CLI["internal/cli/flags.go"]
        CLI --> Chatter["internal/core/chatter.go"]
        Chatter --> Vendor["internal/plugins/ai/ai.go"]
    end

    subgraph "Infrastructure_and_Setup"
        Flake["flake.nix"] --> Shell["nix/shell.nix"]
        Shell --> Treefmt["nix/treefmt.nix"]
        Flake --> Package["nix/pkgs/fabric/default.nix"]
        Docker["scripts/docker/Dockerfile"] --> MainBinary["cmd/fabric/main.go"]
    end

    Package --> CompletionsZsh["completions/_fabric"]
    Package --> CompletionsBash["completions/fabric.bash"]
    Package --> CompletionsFish["completions/fabric.fish"]
```
Sources: [flake.nix:1-107](), [nix/shell.nix:1-32](), [scripts/docker/Dockerfile:1-58](), [nix/pkgs/fabric/default.nix:1-44]()

---

## 2. Prerequisites and System Requirements

Developers working on the core codebase or container environments should ensure the following dependencies are available.

| Component | Minimum Version | Code/Config Reference | Purpose |
|-----------|----------------|------------------------|---------|
| **Go** | 1.25.9 | [scripts/docker/Dockerfile:3-3]() | Language runtime for core CLI and REST API server |
| **Nix (Optional)** | 2.18+ | [flake.nix:1-17]() | Declarative dependency management and dev shells |
| **yt-dlp** | 2026.02.21+ | [scripts/docker/Dockerfile:45-45]() | External tool dependency for YouTube transcript extraction |
| **Alpine Linux** | 3.21 | [scripts/docker/Dockerfile:6-6]() | Base container image for minimal deployment footprint |

Sources: [scripts/docker/Dockerfile:3-6](), [flake.nix:1-17]()

---

## 3. Nix-Based Reproducible Environments

Fabric uses Nix flakes (`flake.nix`) to provide fully reproducible development shells pinned to `nixpkgs/nixos-unstable` [flake.nix:4-17]().

### Entering the Development Shell
Developers can initialize the environment using `nix develop` or automatically via `direnv` using the project's `.envrc` configuration [.envrc:1-2]().
```bash
nix develop
```
The initialization script exports `GOTOOLCHAIN=local` inside `nix/shell.nix` to prevent automatic runtime toolchain downloads [nix/shell.nix:26-30]().

### Helper Commands and Code Formatting
Defined within `nix/shell.nix`, the `update-mod` helper automates dependency updates and `gomod2nix` derivation updates:
```bash
go get -u
go mod tidy
gomod2nix generate --outdir nix/pkgs/fabric
```
Code formatting is enforced via `treefmt` (`nix/treefmt.nix`), which coordinates `goimports` and `gofmt` for Go sources, alongside `deadnix`, `statix`, and `nixfmt` for Nix expressions [nix/treefmt.nix:1-25]().

Sources: [flake.nix:1-107](), [nix/shell.nix:1-32](), [nix/treefmt.nix:1-25](), [.envrc:1-2]()

---

## 4. Containerized Development and Docker Scripts

Fabric includes a multi-stage `Dockerfile` located in `scripts/docker/` for isolated container execution and deployment packaging [scripts/docker/Dockerfile:1-58]().

### Build and Persistence Architecture
The builder stage fetches a pinned Go toolchain (`1.25.9`), verifies architecture-specific SHA256 checksums (`amd64` and `arm64`), downloads dependencies from `go.mod`/`go.sum`, and compiles a statically linked binary with stripped debugging symbols (`CGO_ENABLED=0 GOOS=linux go build -ldflags="-s -w"`) [scripts/docker/Dockerfile:1-38]().

Title: "Docker Persistence Data Flow"
```mermaid
graph LR
    HostDir["HostDir:~/.config/fabric"] --> VolumeMount["VolumeMount:-v~/.config/fabric:/home/appuser/.config/fabric"]
    VolumeMount --> ContainerUser["ContainerUser:appuser"]
    ContainerUser --> FabricProcess["FabricProcess:fabric"]
    EnvFile["HostEnv:.env"] --> EnvInjection["EnvironmentVariableInjection"]
    EnvInjection --> FabricProcess
```
Sources: [scripts/docker/Dockerfile:1-58](), [scripts/docker/README.md:1-64]()

---

## 5. Go Backend Build and Distribution Architecture

Go module integration relies on `gomod2nix` to convert `go.mod` dependencies into static Nix expressions (`gomod2nix.toml`) [nix/pkgs/fabric/default.nix:9-15]().

### Build Pipeline and Code Entity Bridging
The build process uses `buildGoApplication` in `nix/pkgs/fabric/default.nix`, injecting version info from `version.nix` and applying linker optimizations [nix/pkgs/fabric/default.nix:9-22]().

Title: "BuildPipelineEntityMapping"
```mermaid
graph TD
    subgraph "Code_Entity_Space"
        Src["SourceCode:self"] --> BGA["buildGoApplication"]
        GMN["ModuleConfig:gomod2nix.toml"] --> BGA
        VN["VersionFile:version.nix"] --> BGA
        BGA --> Bin["BinaryOutput:fabric"]
    end

    Bin --> InstallFiles["installShellFiles"]
    InstallFiles --> Zsh["completions/_fabric"]
    InstallFiles --> Bash["completions/fabric.bash"]
    InstallFiles --> Fish["completions/fabric.fish"]
```
Sources: [nix/pkgs/fabric/default.nix:1-44](), [flake.nix:71-105]()

---

## 6. Shell Completions

Dynamic shell completions query CLI parameters and flags in real time. 

### Integration Details
Completion assets are bundled during packaging via `installShellFiles` [nix/pkgs/fabric/default.nix:30-35]():
- **Zsh**: `completions/_fabric`
- **Bash**: `completions/fabric.bash`
- **Fish**: `completions/fabric.fish`

Sources: [nix/pkgs/fabric/default.nix:30-35]()

---

## 7. Troubleshooting

- **Toolchain Mismatches**: Verify that `GOTOOLCHAIN=local` is active if builds fail due to remote toolchain fetching attempts [nix/shell.nix:27-27](), [nix/pkgs/fabric/default.nix:26-28]().
- **macOS Environment Compatibility**: Modern Go toolchain upgrades require macOS 12 Monterey or newer [docs/Go-Updates-September-2025.md:41-46]().
- **Docker Volume Permissions**: The container runs under a non-root user `appuser` and requires correct ownership on mounted directories like `~/.config/fabric` [scripts/docker/Dockerfile:52-56](), [scripts/docker/README.md:13-39]().

Sources: [nix/shell.nix:27-27](), [nix/pkgs/fabric/default.nix:26-28](), [scripts/docker/Dockerfile:52-56](), [docs/Go-Updates-September-2025.md:41-46]()

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/patterns.yaml](.github/workflows/patterns.yaml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/update-version-and-create-tag.yml](.github/workflows/update-version-and-create-tag.yml)
- [.goreleaser.yaml](.goreleaser.yaml)
- [cmd/generate_changelog/internal/release.go](cmd/generate_changelog/internal/release.go)
- [internal/domain/file_manager.go](internal/domain/file_manager.go)
- [internal/domain/file_manager_test.go](internal/domain/file_manager_test.go)
- [internal/i18n/i18n_test.go](internal/i18n/i18n_test.go)
- [internal/plugins/ai/exolab/exolab_test.go](internal/plugins/ai/exolab/exolab_test.go)
- [web/pnpm-workspace.yaml](web/pnpm-workspace.yaml)
- [web/src/lib/components/chat/read-file-content.test.ts](web/src/lib/components/chat/read-file-content.test.ts)
- [web/src/lib/components/chat/read-file-content.ts](web/src/lib/components/chat/read-file-content.ts)
- [web/src/lib/services/PdfConversionService.test.ts](web/src/lib/services/PdfConversionService.test.ts)

</details>



## Purpose and Scope

This document describes Fabric's testing infrastructure, continuous integration (CI) pipeline, and code quality enforcement mechanisms. It covers the automated test suite, GitHub Actions workflows that ensure code quality, pre-release testing gates, and development practices for maintaining code standards across the Go, Nix, and SvelteKit ecosystems.

For information about building and distributing Fabric, see [9.2 GoReleaser and Distribution](). For details on the CI/CD release automation, see [8.8 CI/CD Workflows]().

Sources: [.github/workflows/ci.yml:1-44](), [.github/workflows/release.yml:1-57]()

---

## Test Suite Architecture

Fabric uses Go's standard testing framework with tests colocated alongside source code following the `*_test.go` naming convention. The test suite emphasizes unit testing of core functionality, vendor integrations, internationalization, internal manager components, and security checks (such as shell injection prevention in extensions). Front-end components and utilities are tested using `vitest` [web/src/lib/components/chat/read-file-content.test.ts:3]().

### Test Organization

Tests are distributed throughout the codebase in `*_test.go` and `*.test.ts` files within their respective packages:

| Test File | Package | Primary Focus |
|-----------|---------|---------------|
| `internal/i18n/i18n_test.go` | `i18n` | Verification of multi-language message localization and translations across locales [internal/i18n/i18n_test.go:9-41]() |
| `internal/plugins/ai/vendors_test.go` | `ai` | Verification of AI vendor management, e.g., case-insensitive lookup |
| `internal/plugins/ai/exolab/exolab_test.go` | `exolab` | Verification of Exolab client configuration security and HTTPS enforcement [internal/plugins/ai/exolab/exolab_test.go:19-30]() |
| `internal/plugins/template/extension_executor_test.go` | `template` | Verification of extension execution security, command sanitization, and shell injection blocking [internal/plugins/template/extension_executor_test.go:46-86]() |
| `web/src/lib/components/chat/read-file-content.test.ts` | `web` | Frontend utility for reading file content, including PDF conversion and chat input behavior [web/src/lib/components/chat/read-file-content.test.ts:7-65]() |
| `web/src/lib/services/PdfConversionService.test.ts` | `web` | Frontend PDF conversion service, including WASM worker lifecycle and error handling [web/src/lib/services/PdfConversionService.test.ts:1-100]() |
| `internal/cli/flags_test.go` | `cli` | Testing CLI flag parsing, configuration loading, and chat option building [internal/cli/flags_test.go:1-216]() |
| `internal/domain/file_manager_test.go` | `domain` | Validation of file change parsing and application, including security checks for paths and content [internal/domain/file_manager_test.go:1-215]() |
| `internal/server/headers_test.go` | `restapi` | Verification of security headers and CORS middleware in the REST API [internal/server/headers_test.go:1-72]() |
| `internal/server/recovery_test.go` | `restapi` | Testing redaction of sensitive information in server recovery logs [internal/server/recovery_test.go:1-65]() |
| `internal/server/log_values_test.go` | `restapi` | Testing log output formatting, especially for multi-line inputs and error bodies [internal/server/log_values_test.go:1-101]() |
| `cmd/generate_changelog/internal/changelog/generator_test.go` | `changelog` | Testing changelog generation logic, version detection, and file manipulation [cmd/generate_changelog/internal/changelog/generator_test.go:12-115]() |
| `cmd/generate_changelog/internal/changelog/processing_test.go` | `changelog` | Testing changelog processing, version detection robustness, and incoming PR aggregation [cmd/generate_changelog/internal/changelog/processing_test.go:12-229]() |

Sources: [internal/i18n/i18n_test.go:1-41](), [internal/plugins/ai/exolab/exolab_test.go:1-30](), [internal/plugins/template/extension_executor_test.go:11-189](), [web/src/lib/components/chat/read-file-content.test.ts:1-65](), [web/src/lib/services/PdfConversionService.test.ts:1-100](), [internal/cli/flags_test.go:1-216](), [internal/domain/file_manager_test.go:1-215](), [internal/server/headers_test.go:1-72](), [internal/server/recovery_test.go:1-65](), [internal/server/log_values_test.go:1-101](), [cmd/generate_changelog/internal/changelog/generator_test.go:1-115](), [cmd/generate_changelog/internal/changelog/processing_test.go:1-229]()

---

## Continuous Integration Pipeline

Fabric employs a multi-workflow GitHub Actions pipeline that runs tests, race condition analyses, modernization checks, and formatting validations on every push to `main` and on all pull requests. The CI system acts as a quality gate, preventing broken code from merging.

### CI Workflow Execution Flow

```mermaid
graph TB
    subgraph TriggerEvents["TriggerEvents"]
        PushMain["PushToMain"]
        PullRequest["PullRequestToMain"]
    end
    
    subgraph CiWorkflow["ci.yml Workflow"]
        TestJob["TestJob"]
        Checkout["CheckoutAction"]
        SetupGo["SetupGoAction"]
        RunTests["GoTestCommand"]
        RunRace["GoRaceCommand"]
        Modernize["ModernizeAnalysis"]
        NixSetup["NixInstallerAction"]
        FlakeCheck["NixFlakeCheck"]
        TestWindowsJob["TestWindowsJob"]
        TestWindowsCheckout["CheckoutCodeWindows"]
        TestWindowsSetupGo["SetupGoWindows"]
        TestWindowsRunTests["GoTestCommandWindows"]
    end
    
    subgraph TestOutcomes["TestOutcomes"]
        Success["AllowMerge"]
        Failure["BlockMerge"]
    end
    
    PushMain --> TestJob
    PullRequest --> TestJob
    PushMain --> TestWindowsJob
    PullRequest --> TestWindowsJob

    TestJob --> Checkout
    Checkout --> SetupGo
    SetupGo --> RunTests
    RunTests --> RunRace
    RunRace --> Modernize
    Modernize --> NixSetup
    NixSetup --> FlakeCheck
    
    TestWindowsJob --> TestWindowsCheckout
    TestWindowsCheckout --> TestWindowsSetupGo
    TestWindowsSetupGo --> TestWindowsRunTests

    FlakeCheck -->|"All pass"| Success
    TestWindowsRunTests -->|"All pass"| Success
    RunTests -->|"Failure"| Failure
    RunRace -->|"Failure"| Failure
    Modernize -->|"Failure"| Failure
    FlakeCheck -->|"Failure"| Failure
    TestWindowsRunTests -->|"Failure"| Failure
```

**Diagram: CI Workflow Test Execution Pipeline**

The CI pipeline executes the following checks:
1. **Unit Tests (Linux)**: Executes `go test -v ./...` to validate all logic [.github/workflows/ci.yml:31]().
2. **Race Condition Tests (Linux)**: Executes `go test -race` across core plugin, server, and core packages [.github/workflows/ci.yml:33-35]().
3. **Modernization Analysis (Linux)**: Checks for modernization opportunities using the Go `modernize` analysis pass from `golang.org/x/tools` [.github/workflows/ci.yml:37-39]().
4. **Formatting Validation (Linux)**: Validates code formatting and flake consistency using `nix flake check` [.github/workflows/ci.yml:43-44]().
5. **Unit Tests (Windows)**: Executes `go test -v ./internal/domain/...` specifically for packages known to pass on Windows, such as `internal/domain` [.github/workflows/ci.yml:62]().

Sources: [.github/workflows/ci.yml:1-63]()

---

## Pre-Release Testing Gates

Before any release is created, Fabric's release workflow enforces mandatory test execution. This prevents broken versions from being published and distributed to users.

### Release Workflow Test Gate

```mermaid
graph TB
    subgraph ReleaseTrigger["ReleaseTrigger"]
        TagPush["TagPushEvent"]
    end
    
    subgraph ReleaseWorkflow["release.yml Workflow"]
        TestJob["TestJobRequired"]
        BuildJob["BuildJobDependsOnTest"]
        
        TestCheckout["CheckoutCode"]
        TestSetupGo["SetupGo"]
        TestRun["RunTestsCommand"]
        
        BuildCheckout["CheckoutBuildCode"]
        BuildSetupGo["SetupGoBuild"]
        GoReleaser["GoReleaserAction"]
        UpdateDesc["UpdateChangelogCommand"]
    end
    
    subgraph Outcomes["Outcomes"]
        TestFail["TestsFail"]
        TestPass["TestsPass"]
        ReleaseCreated["ReleasePublished"]
    end
    
    TagPush --> TestJob
    TestJob --> TestCheckout
    TestCheckout --> TestSetupGo
    TestSetupGo --> TestRun
    
    TestRun -->|"Failure"| TestFail
    TestRun -->|"Success"| TestPass
    
    TestPass --> BuildJob
    BuildJob --> BuildCheckout
    BuildCheckout --> BuildSetupGo
    BuildSetupGo --> GoReleaser
    GoReleaser --> UpdateDesc
    UpdateDesc --> ReleaseCreated
```

**Diagram: Release Testing Gate Flow**

The release workflow is structured with explicit job dependencies. The `build` job explicitly `needs: [test]` [.github/workflows/release.yml:34](). Once tests pass, `GoReleaser` handles cross-platform compilation [.github/workflows/release.yml:47-51](). The `generate_changelog` tool then updates the release description on GitHub using the AI-summarized content [cmd/generate_changelog/internal/release.go:87-88]() [.github/workflows/release.yml:54-55]().

Sources: [.github/workflows/release.yml:11-57](), [.goreleaser.yaml:1-56](), [cmd/generate_changelog/internal/release.go:72-129]()

---

## Code Quality Standards

Fabric enforces code quality through multiple static analysis and formatting checks integrated into the development lifecycle.

### Quality Check Components

| Check Type | Tool/Mechanism | Purpose |
|------------|----------------|---------|
| **Unit Tests** | `go test` | Validate functional correctness and logic [.github/workflows/ci.yml:31]() |
| **Race Detection** | `go test -race` | Identify concurrent data access issues in plugins, server, and core [.github/workflows/ci.yml:33-35]() |
| **Modernization** | `modernize` analysis | Identify outdated Go patterns and suggest improvements [.github/workflows/ci.yml:37-39]() |
| **Formatting** | `nix fmt` / `nix flake check` | Enforce consistent code style project-wide [.github/workflows/update-version-and-create-tag.yml:84-87](), [.github/workflows/ci.yml:43-44]() |
| **Version Consistency** | `Update Version` workflow | Ensures `version.go` and `version.nix` are synchronized during release [.github/workflows/update-version-and-create-tag.yml:74-83]() |
| **Nix Lock Integrity** | `gomod2nix` | Updates Nix dependency locks to match `go.mod` [.github/workflows/update-version-and-create-tag.yml:88-91]() |
| **Frontend Linting/Formatting** | `eslint`, `prettier` | Enforce consistent code style and catch errors in SvelteKit frontend [web/pnpm-workspace.yaml:1-1]() |

Sources: [.github/workflows/ci.yml:31-44](), [.github/workflows/update-version-and-create-tag.yml:74-91](), [web/pnpm-workspace.yaml:1-1]()

---

## Test Coverage Areas and Code Entity Mapping

The test suite provides coverage across critical system components, from localization services and security enforcement to frontend UI helpers. The following diagrams bridge natural language testing concepts to concrete code entities in the codebase.

### Internationalization and Frontend Utility Test Mapping

```mermaid
graph LR
    subgraph TestFiles["TestFiles"]
        I18nTest["internal/i18n/i18n_test.go"]
        ReadFileContentTest["web/src/lib/components/chat/read-file-content.test.ts"]
        PdfConversionServiceTest["web/src/lib/services/PdfConversionService.test.ts"]
    end
    
    subgraph CodeEntities["CodeEntities"]
        InitLocalization["i18n.Init"]
        ReadFileContent["readFileContent"]
        ChatInputSvelte["ChatInput.svelte"]
        PdfConversionService["PdfConversionService"]
    end
    
    I18nTest --> InitLocalization
    ReadFileContentTest --> ReadFileContent
    ReadFileContentTest --> ChatInputSvelte
    PdfConversionServiceTest --> PdfConversionService
```

**Diagram: Internationalization and Frontend Test Coverage Mapping**

- **Localization Verification**: `TestTranslation` [internal/i18n/i18n_test.go:9-41]() validates multi-language support across locales (Spanish, English, Chinese, German, French, etc.) via `i18n.Init` [internal/i18n/i18n_test.go:28](). `TestLocaleKeyParity` [internal/i18n/i18n_test.go:44-71]() ensures all locales have the same keys as `en.json`.
- **Frontend File Handling**: `readFileContent` [web/src/lib/components/chat/read-file-content.test.ts:7-39]() is tested for correctly processing text and PDF files, including PDF conversion. The `ChatInput.svelte` component's behavior regarding file attachments and chat requests is also verified [web/src/lib/components/chat/read-file-content.test.ts:41-65]().
- **PDF Conversion Service**: `PdfConversionService.test.ts` [web/src/lib/services/PdfConversionService.test.ts:1-100]() tests the `PdfConversionService` for its ability to convert PDFs to Markdown, handle WASM worker lifecycle, and manage errors.

Sources: [internal/i18n/i18n_test.go:9-71](), [web/src/lib/components/chat/read-file-content.test.ts:7-65](), [web/src/lib/services/PdfConversionService.test.ts:1-100]()

### Security and Extension Execution Test Mapping

```mermaid
graph LR
    subgraph TestFiles["TestFiles"]
        ExtExecTest["internal/plugins/template/extension_executor_test.go"]
        FileManagerTest["internal/domain/file_manager_test.go"]
        HeadersTest["internal/server/headers_test.go"]
        RecoveryTest["internal/server/recovery_test.go"]
        LogValuesTest["internal/server/log_values_test.go"]
        ExolabTest["internal/plugins/ai/exolab/exolab_test.go"]
    end
    
    subgraph CodeEntities["CodeEntities"]
        TestShellInjection["TestExtensionExecutor/ShellInjectionBlocked"]
        ExtensionExecutor["NewExtensionExecutor"]
        ExtensionRegistry["NewExtensionRegistry"]
        ParseFileChanges["domain.ParseFileChanges"]
        ApplyFileChanges["domain.ApplyFileChanges"]
        SecurityHeadersMiddleware["restapi.SecurityHeadersMiddleware"]
        RedactingWriter["restapi.RedactingWriter"]
        HandleChat["restapi.HandleChat"]
        OllamaChat["restapi.ollamaChat"]
        ExolabConfigure["exolab.Client.configure"]
    end
    
    ExtExecTest --> TestShellInjection
    TestShellInjection --> ExtensionExecutor
    TestShellInjection --> ExtensionRegistry

    FileManagerTest --> ParseFileChanges
    FileManagerTest --> ApplyFileChanges

    HeadersTest --> SecurityHeadersMiddleware

    RecoveryTest --> RedactingWriter

    LogValuesTest --> HandleChat
    LogValuesTest --> OllamaChat

    ExolabTest --> ExolabConfigure
```

**Diagram: Security Test Coverage Mapping**

- **Shell Injection Prevention**: `TestExtensionExecutor` [internal/plugins/template/extension_executor_test.go:11-189]() validates that shell metacharacters in parameter values remain literal and do not trigger command execution vulnerabilities when running extension scripts.
- **File System Security**: `internal/domain/file_manager_test.go` [internal/domain/file_manager_test.go:1-215]() tests `ParseFileChanges` [internal/domain/file_manager.go:31-98]() and `ApplyFileChanges` [internal/domain/file_manager.go:157-195]() to ensure that AI-generated file changes do not lead to path traversal vulnerabilities or write to sensitive areas like `.git` directories. Specifically, `TestApplyFileChanges_RejectsGitAndSymlinks` [internal/domain/file_manager_test.go:198-242]() and `TestApplyFileChanges_RejectsGitShortName` [internal/domain/file_manager_test.go:245-249]() verify protection against writing to `.git` directories and through symlinks.
- **API Security Headers**: `internal/server/headers_test.go` [internal/server/headers_test.go:1-72]() verifies that `SecurityHeadersMiddleware` [internal/server/headers.go:13-19]() correctly sets `X-Content-Type-Options` and `Cache-Control` headers to prevent content sniffing and caching of sensitive API responses.
- **Sensitive Data Redaction**: `internal/server/recovery_test.go` [internal/server/recovery_test.go:1-65]() ensures that `RedactingWriter` [internal/server/recovery.go:35-44]() properly masks API keys and other sensitive information in server recovery logs.
- **Log Value Sanitization**: `internal/server/log_values_test.go` [internal/server/log_values_test.go:1-101]() checks that log outputs, particularly for chat requests and upstream errors, handle multi-line inputs and large error bodies without introducing newlines or excessive length, preventing log injection and ensuring readability.
- **Provider Security Enforcement**: `internal/plugins/ai/exolab/exolab_test.go` [internal/plugins/ai/exolab/exolab_test.go:19-30]() validates that `Client.configure()` [internal/plugins/ai/exolab/exolab_test.go:26]() enforces HTTPS for remote base URLs while allowing HTTP for local development endpoints.

Sources: [internal/plugins/template/extension_executor_test.go:11-89](), [internal/domain/file_manager_test.go:1-249](), [internal/domain/file_manager.go:31-98](), [internal/domain/file_manager.go:157-195](), [internal/server/headers_test.go:1-72](), [internal/server/headers.go:13-19](), [internal/server/recovery_test.go:1-65](), [internal/server/recovery.go:35-44](), [internal/server/log_values_test.go:1-101](), [internal/plugins/ai/exolab/exolab_test.go:19-30]()

---

## Testing Best Practices

Contributors should follow these established patterns:

### Automated Quality Checks
The `update-version-and-create-tag.yml` workflow automatically runs `nix fmt` [.github/workflows/update-version-and-create-tag.yml:84-87]() and updates Nix dependency locks via `nix run .#gomod2nix` [.github/workflows/update-version-and-create-tag.yml:88-91]() to maintain repository health during the release process.

### Artifact Verification
The `patterns.yaml` workflow includes a verification step that uses `git fetch` and `git diff` to detect changes in the `data/patterns` directory before zipping and uploading them as build artifacts [.github/workflows/patterns.yaml:18-28]().

### Continuous Modernization
The project uses the `modernize` tool during CI to ensure the codebase takes advantage of newer Go features and optimizations [.github/workflows/ci.yml:37-39]().

### Changelog Testing
The `cmd/generate_changelog` tool has its own test suite to ensure correct version detection from `version.nix` [cmd/generate_changelog/internal/changelog/generator_test.go:12-40](), proper handling of the `incoming` directory [cmd/generate_changelog/internal/changelog/generator_test.go:42-60](), and robust insertion of new entries into `CHANGELOG.md` [cmd/generate_changelog/internal/changelog/generator_test.go:62-115](), including edge cases like different line endings and missing headers [cmd/generate_changelog/internal/changelog/processing_test.go:80-103](). File aggregation and error handling during incoming PR processing are also tested [cmd/generate_changelog/internal/changelog/processing_test.go:133-229]().

Sources: [.github/workflows/update-version-and-create-tag.yml:84-91](), [.github/workflows/patterns.yaml:1-38](), [.github/workflows/ci.yml:37-39](), [cmd/generate_changelog/internal/changelog/generator_test.go:12-115](), [cmd/generate_changelog/internal/changelog/processing_test.go:80-229]()

---

# Page: Contributing and Extending Fabric

# Contributing and Extending Fabric

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/docs.go](docs/docs.go)
- [docs/swagger.json](docs/swagger.json)
- [docs/swagger.yaml](docs/swagger.yaml)
- [internal/plugins/ai/dryrun/dryrun_test.go](internal/plugins/ai/dryrun/dryrun_test.go)
- [internal/server/models.go](internal/server/models.go)
- [internal/server/youtube.go](internal/server/youtube.go)

</details>



## Purpose and Scope

This document serves as the high-level entry point for developers wishing to contribute to the Fabric ecosystem or extend its core functionality. Fabric is designed with modularity in mind, allowing for the addition of new AI prompts (`Patterns`), provider integrations (`Vendors`), and functional extensions.

The project enforces strict guidelines for contributions to ensure maintainability, focusing on focused PRs, mandatory automated changelog generation via `generate_changelog` [docs/CONTRIBUTING.md:77-84](), and keeping REST API documentation synchronized using Swagger annotations [docs/CONTRIBUTING.md:168-202](). Contributors are expected to follow established project architecture, adhere to standard Go conventions, and maintain professional coding standards [docs/CONTRIBUTING.md:28-34]().

This page provides an overview of the architecture and contribution workflows. For detailed technical implementation guides, please refer to the child pages linked below.

Sources: [docs/CONTRIBUTING.md:1-20](), [docs/CONTRIBUTING.md:77-84](), [docs/CONTRIBUTING.md:168-202]()

---

## System Extension Architecture

Fabric's extensibility is rooted in its decoupled architecture, where modular plugins and handlers manage data flow from user input to AI responses. 

### Bridging Natural Language to Code Entities

The following diagrams illustrate how high-level user intents map to specific Go structures, configuration files, and system components.

Title: "Natural Language to Issue Templates"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Report_a_bug"]
        B["Submit_feature_request"]
        C["Ask_question"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        D["bug.yml"]
        E["feature-request.yml"]
        F["question.yml"]
        G["IssueLabels"]
        H["GitHubIssues"]
    end

    A --> D
    B --> E
    C --> F
    D -->|"labels: bug"| G
    E -->|"labels: enhancement"| G
    F -->|"labels: question"| G
    G -->|"populates"| H
```
Sources: [.github/ISSUE_TEMPLATE/bug.yml:1-4](), [.github/ISSUE_TEMPLATE/feature-request.yml:1-4](), [.github/ISSUE_TEMPLATE/question.yml:1-4]()

Title: "Contribution Flow Entity Space"
```mermaid
graph LR
    subgraph "ContributionInputs"
        PR["pull_request_template.md"]
        INC["incoming/*.txt"]
    end

    subgraph "ProcessingTools"
        GC["generate_changelog"]
        SUM["SummarizeVersionContent"]
        WALK["git.Walker"]
    end

    subgraph "Outputs"
        CL["CHANGELOG.md"]
        REL["GitHubRelease"]
        CDB["changelog.db"]
    end

    PR -->|"triggers"| GC
    INC -->|"input to"| GC
    GC -->|"uses"| WALK
    GC -->|"calls"| SUM
    SUM -->|"updates"| CL
    GC -->|"caches in"| CDB
    CL -->|"published as"| REL
```
Sources: [docs/CONTRIBUTING.md:77-95](), [.github/pull_request_template.md:1-12]()

---

## Extension Sub-Topics

### Development Workflow
Covers the core contribution process, PR lifecycle management using [.github/pull_request_template.md:1-12](), changelog entry requirements via the changelog generator tool [docs/CONTRIBUTING.md:77-84](), Swagger API documentation updates [docs/CONTRIBUTING.md:168-202](), and issue template integrations [.github/ISSUE_TEMPLATE/bug.yml:1-33]().

For details, see [Development Workflow](#10.1).

Sources: [.github/pull_request_template.md:1-12](), [.github/ISSUE_TEMPLATE/bug.yml:1-33](), [docs/CONTRIBUTING.md:77-84](), [docs/CONTRIBUTING.md:168-202]()

### Creating and Contributing Patterns
Guides developers through authoring new AI patterns following standard template structures (`system.md`), implementing prompt-engineering best practices, and validating prompts against system requirements [docs/CONTRIBUTING.md:133-160]().

For details, see [Creating and Contributing Patterns](#10.2).

Sources: [docs/CONTRIBUTING.md:133-160]()

### Adding AI Vendor Plugins
Details the implementation mechanics for new AI provider plugins adhering to the `ai.Vendor` interface and `PluginBase` structural pattern across supported vendors.

For details, see [Adding AI Vendor Plugins](#10.3).

Sources: [docs/CONTRIBUTING.md:1-15](), [internal/server/models.go:8-18]()

### Extension System Development
Documents the extension components (`ExtensionRegistry`, `ExtensionManager`, `ExtensionExecutor`), YAML configuration schemas, shell-escaping security safeguards, and template engine integration.

For details, see [Extension System Development](#10.4).

Sources: [docs/CONTRIBUTING.md:26-45]()

### Code Quality and Standards
Outlines coding standards, linting rules, security considerations including path traversal guards and shell injection fixes, file permissions handling, and the Docker/Nix-based development environment setup [docs/CONTRIBUTING.md:26-34]().

For details, see [Code Quality and Standards](#10.5).

Sources: [docs/CONTRIBUTING.md:26-34]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [cmd/generate_changelog/internal/cache/cache.go](cmd/generate_changelog/internal/cache/cache.go)
- [cmd/generate_changelog/internal/changelog/generator.go](cmd/generate_changelog/internal/changelog/generator.go)
- [cmd/generate_changelog/internal/changelog/merge_detection_test.go](cmd/generate_changelog/internal/changelog/merge_detection_test.go)
- [cmd/generate_changelog/internal/changelog/processing.go](cmd/generate_changelog/internal/changelog/processing.go)
- [cmd/generate_changelog/internal/git/walker.go](cmd/generate_changelog/internal/git/walker.go)
- [cmd/generate_changelog/internal/github/client.go](cmd/generate_changelog/internal/github/client.go)
- [cmd/generate_changelog/internal/github/email_test.go](cmd/generate_changelog/internal/github/email_test.go)
- [cmd/generate_changelog/internal/github/types.go](cmd/generate_changelog/internal/github/types.go)

</details>



## Purpose and Scope

This page documents the contribution process, pull request workflow, changelog entry requirements using `incoming/*.txt` files, Swagger API documentation standards, and GitHub issue templates for the Fabric framework.

Sources: [docs/CONTRIBUTING.md:1-243]()

## Development Environment Setup

Title: "Development Environment Setup Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["Contributor"]
        Task["SetupLocalDevEnv"]
    end

    subgraph "CodeEntitySpace"
        Fork["ForkRepository"]
        Clone["gitClone"]
        BuildCLI["goBuildFabric"]
        RunSetup["fabricSetup"]
        TestAll["goTestAll"]
    end

    User --> Task
    Task --> Fork
    Fork --> Clone
    Clone --> BuildCLI
    BuildCLI --> RunSetup
    RunSetup --> TestAll
```
Sources: [docs/CONTRIBUTING.md:5-24]()

### Local Setup Steps

1.  **Prerequisites**:
    *   Go 1.24+ installed [docs/CONTRIBUTING.md:9-9]()
    *   Git configured with proper user details [docs/CONTRIBUTING.md:10-10]()
    *   GitHub CLI (`gh`) [docs/CONTRIBUTING.md:11-11]()
2.  **Fork and Clone**:
    ```bash
    # Clone your fork (upstream is set automatically)
    gh repo clone YOUR_GITHUB_USER/fabric
    cd fabric
    ```
    [docs/CONTRIBUTING.md:16-18]()
3.  **Build and Setup**:
    ```bash
    go build -o fabric ./cmd/fabric
    ./fabric --setup
    ```
    [docs/CONTRIBUTING.md:19-20]()
4.  **Run Tests**:
    ```bash
    go test ./...
    ```
    [docs/CONTRIBUTING.md:22-24]()

Sources: [docs/CONTRIBUTING.md:5-24]()

## Pull Request Guidelines and Scope

Contributors must keep pull requests focused and minimal. Sweeping changes that touch numerous subsystems (50+ files) without clear functional justification will likely be rejected without detailed review [docs/CONTRIBUTING.md:52-58]().

### Why Focused PRs are Enforced
-   **Reviewability**: Reviewer effectiveness drops significantly after ~200-400 lines of code [docs/CONTRIBUTING.md:62-62]().
-   **Git History**: Sweeping changes pollute historical tracing (`git blame`) and commit logs [docs/CONTRIBUTING.md:63-63]().
-   **Merge Conflicts**: Large changes increase collision likelihood with other contributors [docs/CONTRIBUTING.md:64-64]().
-   **Risk Reduction**: Fewer changed lines minimize subtle regression risks in refactors [docs/CONTRIBUTING.md:65-65]().

Sources: [docs/CONTRIBUTING.md:52-76]()

## Code Change and Testing Workflow

Title: "Code Change and Testing Workflow"
```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        Author["FeatureAuthor"]
        CodeReview["CodeReviewer"]
    end

    subgraph "CodeEntitySpace"
        CreateBranch["gitCheckoutFeature"]
        MakeChanges["EditGoFiles"]
        LocalTest["goTestPackages"]
        GenChangelog["generateChangelogCLI"]
        SubmitPR["githubPROpen"]
    end

    Author --> CreateBranch
    CreateBranch --> MakeChanges
    MakeChanges --> LocalTest
    LocalTest --> GenChangelog
    GenChangelog --> SubmitPR
    SubmitPR --> CodeReview
```
Sources: [docs/CONTRIBUTING.md:96-126]()

### Running Tests

```bash
# Run all tests
go test ./...

# Run tests for a specific package
go test ./internal/cli

# Run tests with coverage
go test -cover ./...
```
Sources: [docs/CONTRIBUTING.md:114-126]()

## REST API and Swagger Documentation Updates

When adding or modifying REST API endpoints in `internal/server/`, contributors must update Swagger annotations and regenerate documentation artifacts [docs/CONTRIBUTING.md:168-171]():

1.  **Add Swagger annotations to the handler**: Use annotations like `@Summary`, `@Description`, `@Tags`, `@Accept`, `@Produce`, `@Param`, `@Success`, `@Failure`, `@Security`, and `@Router` [docs/CONTRIBUTING.md:175-188]().
2.  **Regenerate Swagger documentation**:
    ```bash
    go install github.com/swaggo/swag/cmd/swag@latest
    swag init -g internal/server/serve.go -o docs
    ```
    [docs/CONTRIBUTING.md:196-200]()
3.  **Commit generated files**:
    *   `docs/swagger.json` [docs/swagger.json:1-193]()
    *   `docs/swagger.yaml` [docs/swagger.yaml:1-258]()
    *   `docs/docs.go` [docs/docs.go:1-196]()
    [docs/CONTRIBUTING.md:203-210]()

Sources: [docs/CONTRIBUTING.md:168-239](), [docs/swagger.json:1-193](), [docs/swagger.yaml:1-258](), [docs/docs.go:1-196]()

## Changelog Generation Architecture and `incoming/*.txt` Files

To prevent merge conflicts during releases, Fabric uses an incoming change logging architecture where individual PRs supply a text file under `incoming/`. The changelog generator is implemented in `cmd/generate_changelog/` using `github.Client` [cmd/generate_changelog/internal/github/client.go:17-23](), `git.Walker` [cmd/generate_changelog/internal/git/walker.go:32-34](), and `cache.Cache` [cmd/generate_changelog/internal/cache/cache.go:15-17]().

Title: "Changelog Generation Data Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["ContributorRunCLI"]
        Prompt["GenerateChangelogRequest"]
    end

    subgraph "CodeEntitySpace"
        Main["cmd/generate_changelog/main.go"]
        ProcessIncomingPR["changelog.Generator.ProcessIncomingPR"]
        ValidatePRState["github.Client.GetPRValidationDetails"]
        GetPRWithCommits["github.Client.GetPRWithCommits"]
        SummarizeVersionContent["changelog.SummarizeVersionContent"]
        EnsureIncomingDir["os.MkdirAll"]
        WriteFile["os.WriteFile"]
        CommitAndPushIncoming["changelog.Generator.commitAndPushIncoming"]
    end

    User --> Prompt
    Prompt --> Main
    Main --> ProcessIncomingPR
    ProcessIncomingPR --> ValidatePRState
    ValidatePRState --> GetPRWithCommits
    GetPRWithCommits --> SummarizeVersionContent
    SummarizeVersionContent --> EnsureIncomingDir
    EnsureIncomingDir --> WriteFile
    WriteFile --> CommitAndPushIncoming
```
Sources: [cmd/generate_changelog/internal/changelog/processing.go:71-116](), [cmd/generate_changelog/internal/github/client.go:104-129]()

### Using the `--incoming-pr` Flag

After opening a pull request, contributors generate a changelog entry file using the `generate_changelog` utility [docs/CONTRIBUTING.md:77-83]():

```bash
go run ./cmd/generate_changelog --ai-summarize --incoming-pr YOUR_PR_NUMBER
```

### Requirements for Changelog Generation
-   The PR must be open, valid, and mergeable via `github.Client.GetPRValidationDetails` [cmd/generate_changelog/internal/github/client.go:104-118]() and `changelog.Generator.ProcessIncomingPR` [cmd/generate_changelog/internal/changelog/processing.go:71-76]().
-   The local git working directory must be clean [docs/CONTRIBUTING.md:87-87]().
-   A valid GitHub token must be provided via the `GITHUB_TOKEN` environment variable [docs/CONTRIBUTING.md:88-88]().
-   Use `--ai-summarize` to generate an AI-enhanced summary via `SummarizeVersionContent` [cmd/generate_changelog/internal/changelog/processing.go:89-96]().
-   Files are written to `incoming/*.txt` and committed automatically via `commitAndPushIncoming` [cmd/generate_changelog/internal/changelog/processing.go:98-112]().

Sources: [cmd/generate_changelog/internal/changelog/processing.go:71-116](), [docs/CONTRIBUTING.md:77-95]()

## GitHub Issue and Pull Request Templates

Fabric standardizes incoming issues and pull requests via YAML-based issue templates and markdown pull request templates.

### Bug Reports (`.github/ISSUE_TEMPLATE/bug.yml`)
Requires reporters to supply:
-   Detailed reproduction steps and expected behavior via `what-happened` [.github/ISSUE_TEMPLATE/bug.yml:12-20]()
-   Operating system selection (macOS Silicon, macOS Intel, Linux amd64, Linux arm64, Windows) [.github/ISSUE_TEMPLATE/bug.yml:22-33]()
-   Installation method classification [.github/ISSUE_TEMPLATE/bug.yml:47-62]()
-   Version string output [.github/ISSUE_TEMPLATE/bug.yml:64-69]()
-   Log output and screenshots [.github/ISSUE_TEMPLATE/bug.yml:71-82]()

### Other Templates
-   **Feature Requests**: Structured forms via `.github/ISSUE_TEMPLATE/feature-request.yml` [.github/ISSUE_TEMPLATE/feature-request.yml:1-13]()
-   **Questions**: Guidance inquiries via `.github/ISSUE_TEMPLATE/question.yml` [.github/ISSUE_TEMPLATE/question.yml:1-12]()
-   **Pull Requests**: Pull requests must follow `.github/pull_request_template.md` which prompts for description, related issues (`closes #[ISSUE_NUMBER]`), and screenshots [.github/pull_request_template.md:1-12]()

Sources: [.github/ISSUE_TEMPLATE/bug.yml:1-82](), [.github/ISSUE_TEMPLATE/feature-request.yml:1-13](), [.github/ISSUE_TEMPLATE/question.yml:1-12](), [.github/pull_request_template.md:1-12]()

---

# Page: Creating and Contributing Patterns

# Creating and Contributing Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/code2context/code.go](cmd/code2context/code.go)
- [cmd/code2context/code_test.go](cmd/code2context/code_test.go)
- [cmd/code2context/main.go](cmd/code2context/main.go)
- [data/patterns/concall_summary/system.md](data/patterns/concall_summary/system.md)
- [data/patterns/create_coding_feature/README.md](data/patterns/create_coding_feature/README.md)
- [data/patterns/eisenhower_matrix/system.md](data/patterns/eisenhower_matrix/system.md)
- [data/patterns/extract_insights/system.md](data/patterns/extract_insights/system.md)
- [data/patterns/generate_code_rules/system.md](data/patterns/generate_code_rules/system.md)
- [data/patterns/pattern_explanations.md](data/patterns/pattern_explanations.md)
- [data/patterns/sanitize_broken_html_to_markdown/system.md](data/patterns/sanitize_broken_html_to_markdown/system.md)
- [data/patterns/suggest_pattern/system.md](data/patterns/suggest_pattern/system.md)
- [data/patterns/suggest_pattern/user.md](data/patterns/suggest_pattern/user.md)
- [scripts/pattern_descriptions/extract_patterns.py](scripts/pattern_descriptions/extract_patterns.py)
- [scripts/pattern_descriptions/pattern_descriptions.json](scripts/pattern_descriptions/pattern_descriptions.json)
- [scripts/pattern_descriptions/pattern_extracts.json](scripts/pattern_descriptions/pattern_extracts.json)

</details>



This page serves as a comprehensive technical guide for creating new Fabric patterns, following the standard template structure, applying prompt-engineering best practices, contributing them back to the repository, and validating them using automated maintenance scripts such as `scripts/audit-patterns.sh` and metadata indexers like `scripts/pattern_descriptions/extract_patterns.py` [scripts/pattern_descriptions/extract_patterns.py:1-126]().

Sources: [scripts/pattern_descriptions/extract_patterns.py:1-126](), [data/patterns/create_coding_feature/README.md:1-50]()

---

## Pattern Structure and Components

Every pattern in Fabric is encapsulated within its own directory under the central storage repository, following a precise file layout.

### Standard File Layout
Patterns reside within the central patterns directory. A complete pattern contains:

| File | Requirement | Purpose |
| :--- | :--- | :--- |
| `system.md` | **Mandatory** | Defines the core system instructions, persona identity, operational steps, and output formatting rules [scripts/pattern_descriptions/pattern_extracts.json:4-5](). |
| `user.md` | Optional | Provides default user-side contextual injection or prompt modifications [data/patterns/suggest_pattern/user.md:1-25](). |
| `README.md` | Optional | Documentation describing installation, command examples, and workflow details [data/patterns/create_coding_feature/README.md:1-50](). |

### The `system.md` Template Hierarchy
To ensure cross-provider compatibility and deterministic output structure, `system.md` files adhere to standard section headers [scripts/pattern_descriptions/pattern_extracts.json:4-5](), [data/patterns/eisenhower_matrix/system.md:1-49]():

1.  **`# IDENTITY and PURPOSE`**: Establishes the agent persona and high-level objective [scripts/pattern_descriptions/pattern_extracts.json:4-5](), [data/patterns/suggest_pattern/system.md:1-4]().
2.  **`# GOALS`**: Defines the specific objectives of the pattern, breaking down the overall purpose into measurable outcomes [data/patterns/eisenhower_matrix/system.md:6-13]().
3.  **`# STEPS`**: Defines a methodical sequence of analytical operations or chain-of-thought instructions [scripts/pattern_descriptions/pattern_extracts.json:6-6](), [data/patterns/suggest_pattern/system.md:7-7]().
4.  **`# OUTPUT INSTRUCTIONS`** (or **`# OUTPUT`**): Specifies strict formatting constraints, syntax rules, and negative constraints [scripts/pattern_descriptions/pattern_extracts.json:10-10](), [data/patterns/suggest_pattern/system.md:58-69](), [data/patterns/eisenhower_matrix/system.md:44-49]().
5.  **`# INPUT`**: A terminal marker indicating where user payloads or piped input streams are injected [scripts/pattern_descriptions/pattern_extracts.json:14-14](), [data/patterns/generate_code_rules/system.md:9-11](), [data/patterns/eisenhower_matrix/system.md:44-49]().

Sources: [scripts/pattern_descriptions/pattern_extracts.json:4-14](), [data/patterns/generate_code_rules/system.md:9-11](), [data/patterns/eisenhower_matrix/system.md:1-49](), [data/patterns/suggest_pattern/system.md:1-69]()

---

## Pattern Data Flow and Validation Architecture

### Natural Language Space to Code Entity Mapping: Validation and Parsing

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        SYS_MD[""system.md""]
        USER_MD[""user.md""]
    end

    subgraph "Code_Entity_Space"
        AUDITOR[""scripts/audit-patterns.sh""]
        FLAGS_SRC[""internal/cli/flags.go""]
        LOCALES_DIR[""internal/i18n/locales""]
        EXTRACTOR[""scripts/pattern_descriptions/extract_patterns.py""]
    end

    SYS_MD -->|"scanned by"| AUDITOR
    SYS_MD -->|"parsed by"| EXTRACTOR
    FLAGS_SRC -->|"validated by"| AUDITOR
    LOCALES_DIR -->|"compared by"| AUDITOR

    style SYS_MD stroke-dasharray: 5 5
    style USER_MD stroke-dasharray: 5 5
```
Title: "Data Flow between Natural Language Prompts and Code Validation Entities"
Sources: [scripts/pattern_descriptions/extract_patterns.py:35-102]()

---

## Metadata, Registry, and Discovery

Fabric maintains a pattern catalog to support discovery features such as `suggest_pattern`.

### Automatic Indexing via Maintenance Scripts
The maintenance script `scripts/pattern_descriptions/extract_patterns.py` parses the pattern library to generate lookup artifacts [scripts/pattern_descriptions/extract_patterns.py:1-126]():
*   **`pattern_extracts.json`**: Stores the initial text segment of each `system.md` file via `get_pattern_extract` [scripts/pattern_descriptions/extract_patterns.py:27-32]() to provide LLMs with context previews for semantic categorization [scripts/pattern_descriptions/pattern_extracts.json:1-28]().
*   **`pattern_descriptions.json`**: Maintains metadata mapping pattern identifiers (`patternName`), descriptions, and categorization tags [scripts/pattern_descriptions/extract_patterns.py:80-87](), [scripts/pattern_descriptions/pattern_descriptions.json:1-10]().

The `extract_pattern_info` function [scripts/pattern_descriptions/extract_patterns.py:35-102]() iterates through pattern directories, extracts information using `load_existing_file` [scripts/pattern_descriptions/extract_patterns.py:13-24](), and populates these JSON files through `save_pattern_files` [scripts/pattern_descriptions/extract_patterns.py:105-126]().

Sources: [scripts/pattern_descriptions/extract_patterns.py:1-126](), [scripts/pattern_descriptions/pattern_extracts.json:1-28](), [scripts/pattern_descriptions/pattern_descriptions.json:1-235]()

---

## Pattern Quality and Validation (`audit-patterns.sh`)

Repository maintenance and quality assurance are enforced via automated shell scripts.

### Implemented Validation Passes
The audit script executes structural checks:
1.  **Thin Patterns**: Flags `system.md` files containing fewer than 15 lines (`-lt 15`), identifying potential stubs.
2.  **Bloated Patterns**: Flags `system.md` files exceeding 50 KB (`-gt 51200`), which typically indicate embedded binary data or raw examples.
3.  **Stale Model References**: Greps for deprecated vendor models or hardcoded proprietary identifiers using regex patterns.
4.  **Missing INPUT Marker**: Verifies that every `system.md` includes the mandatory `# INPUT` section header.
5.  **Locale Key Gaps**: Compares localized JSON translation maps in `internal/i18n/locales` against `en.json` to detect missing translation keys.
6.  **Shell Completion Gaps**: Parses `internal/cli/flags.go` for struct tags and validates that shell completion scripts include them.

Sources: [scripts/pattern_descriptions/extract_patterns.py:1-126]()

---

## Contribution Workflow

Developers wishing to contribute new patterns to the official repository must follow these technical steps:

### 1. Local Creation and Testing
1.  Create a local pattern directory inside your configuration path (`~/.config/fabric/patterns/your_pattern_name/`).
2.  Implement `system.md` adhering to the standard template hierarchy [scripts/pattern_descriptions/pattern_extracts.json:4-5]().
3.  Test output behavior locally using the CLI:
    ```bash
    cat input.txt | fabric --pattern your_pattern_name
    ```
    For patterns that interact with codebases, like `create_coding_feature`, the `code2context` utility can be used to prepare the input [data/patterns/create_coding_feature/README.md:1-50]():
    ```bash
    code2context . "Add input validation to all user inputs" | fabric --pattern create_coding_feature
    ```
    The `code2context` tool scans a directory and outputs a JSON representation of the project structure and instructions, tested via `cmd/code2context/code_test.go:13-44`. This JSON is then piped as input to the `fabric` CLI [data/patterns/create_coding_feature/README.md:27-34]().

### 2. Validation and Index Update
1.  Place the validated pattern directory under `data/patterns`.
2.  Execute the audit script to verify structural compliance.
3.  Run the metadata extraction script `scripts/pattern_descriptions/extract_patterns.py` to refresh catalog JSON files (updating `pattern_descriptions.json` and `pattern_extracts.json`) [scripts/pattern_descriptions/extract_patterns.py:1-126]().

Sources: [data/patterns/create_coding_feature/README.md:1-50](), [cmd/code2context/code_test.go:13-44](), [scripts/pattern_descriptions/extract_patterns.py:1-126]()

---

## Prompt Engineering Best Practices

Robust patterns incorporate proven prompt-engineering principles:
*   **Role Prompting**: Define clear operational boundaries and expert personas in `# IDENTITY and PURPOSE` [data/patterns/suggest_pattern/system.md:1-4](), [scripts/pattern_descriptions/pattern_extracts.json:4-5]().
*   **Goal-Oriented Design**: Clearly articulate the pattern's objectives in the `# GOALS` section, guiding the AI towards specific, measurable outcomes [data/patterns/eisenhower_matrix/system.md:6-13]().
*   **Chain-of-Thought Reasoning**: Structure `# STEPS` to prompt step-by-step intermediate analysis before returning final outputs [data/patterns/suggest_pattern/system.md:7-7](), [scripts/pattern_descriptions/pattern_extracts.json:6-6]().
*   **Explicit Constraints**: Utilize `# OUTPUT INSTRUCTIONS` or `# OUTPUT` to enforce formatting rules, such as markdown table structures, strict JSON compliance, or exclusion of unwanted commentary [data/patterns/suggest_pattern/system.md:58-69](), [scripts/pattern_descriptions/pattern_extracts.json:10-10](), [data/patterns/eisenhower_matrix/system.md:44-49]().

Sources: [data/patterns/suggest_pattern/system.md:1-69](), [scripts/pattern_descriptions/pattern_extracts.json:4-10](), [data/patterns/eisenhower_matrix/system.md:6-49]()

---

## Pattern Lifecycle Architecture

### Pattern Lifecycle Integration with Code Entities

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        PROMPT_FILE[""system.md""]
    end

    subgraph "Code_Entity_Space"
        CLI_ENGINE[""main.go""]
        AUDIT_SCRIPT[""audit-patterns.sh""]
        EXTRACT_SCRIPT[""scripts/pattern_descriptions/extract_patterns.py""]
        CATALOG_DESCRIPTIONS[""pattern_descriptions.json""]
        CATALOG_EXTRACTS[""pattern_extracts.json""]
    end

    PROMPT_FILE -->|"loaded by"| CLI_ENGINE
    PROMPT_FILE -->|"validated by"| AUDIT_SCRIPT
    PROMPT_FILE -->|"indexed by"| EXTRACT_SCRIPT
    EXTRACT_SCRIPT -->|"writes"| CATALOG_DESCRIPTIONS
    EXTRACT_SCRIPT -->|"writes"| CATALOG_EXTRACTS
```
Title: "Pattern Lifecycle Data Flow from Prompt Definition to Catalog Indexing"
Sources: [scripts/pattern_descriptions/extract_patterns.py:1-126](), [scripts/pattern_descriptions/pattern_descriptions.json:1-235](), [scripts/pattern_descriptions/pattern_extracts.json:1-28]()

---

# Page: Adding AI Vendor Plugins

# Adding AI Vendor Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/plugins/ai/vendors.go](internal/plugins/ai/vendors.go)
- [internal/plugins/ai/vendors_race_test.go](internal/plugins/ai/vendors_race_test.go)
- [internal/plugins/ai/vendors_test.go](internal/plugins/ai/vendors_test.go)
- [internal/plugins/plugin.go](internal/plugins/plugin.go)
- [internal/plugins/plugin_test.go](internal/plugins/plugin_test.go)

</details>



## Purpose and Scope

This guide details the technical specifications and implementation steps for adding new AI provider plugins to Fabric. It covers composition using `plugins.PluginBase` `[internal/plugins/plugin.go:28-37]`, environment variable setup via `plugins.PluginBase.AddSetting` `[internal/plugins/plugin.go:60-65]`, vendor management through `ai.VendorsManager` `[internal/plugins/ai/vendors.go:23-29]`, and rapid integration of OpenAI-compatible APIs using configuration helpers.

Sources: `[internal/plugins/plugin.go:28-37]`, `[internal/plugins/ai/vendors.go:23-29]`

---

## Plugin Architecture Overview

Fabric's AI vendor plugin system employs a composition pattern where individual vendor clients embed `*plugins.PluginBase` `[internal/plugins/plugin.go:28-37]` to inherit standard configuration, credential management, and interactive setup routines. All concrete vendors satisfy the vendor contract managed by `ai.VendorsManager` `[internal/plugins/ai/vendors.go:23-29]`.

Title: "Plugin Interface Hierarchy and Code Entities"

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        LS1["AI Vendor Plugin Framework"]
        LS2["Standardized Configuration Base"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        plugins_PluginBase["plugins.PluginBase\ninternal/plugins/plugin.go:28-37"]
        ai_VendorsManager["ai.VendorsManager\ninternal/plugins/ai/vendors.go:23-29"]
        ai_NewVendorsManager["ai.NewVendorsManager\ninternal/plugins/ai/vendors.go:16-20"]
    end

    LS1 --> ai_VendorsManager
    LS2 --> plugins_PluginBase
    ai_NewVendorsManager --> ai_VendorsManager
    ai_VendorsManager -->|"aggregates vendors"| plugins_PluginBase
```

Sources: `[internal/plugins/plugin.go:28-37]`, `[internal/plugins/ai/vendors.go:16-29]`

The `plugins.PluginBase` struct provides built-in methods for configuration parsing, interactive CLI questions, and environment file generation `[internal/plugins/plugin.go:106-138]`.

Sources: `[internal/plugins/plugin.go:106-138]`

---

## Creating and Registering a New Plugin

To implement a new AI vendor plugin:

1.  **Define the Client Structure:** Create a client struct embedding `*plugins.PluginBase` `[internal/plugins/plugin.go:28-37]`.
2.  **Initialize Plugin Metadata:** Use `plugins.NewVendorPluginBase` to set up naming and environment variable prefixes `[internal/plugins/plugin.go:45-51]`.
3.  **Define Setup Questions:** Declare configuration requirements using `AddSetupQuestion` or `AddSetupQuestionBool` `[internal/plugins/plugin.go:67-93]`.
4.  **Register the Vendor:** Register the initialized vendor instance with the global or session manager using `VendorsManager.AddVendors` `[internal/plugins/ai/vendors.go:34-43]`.

Title: "Vendor Registration and Initialization Flow"

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        LS_Reg["Plugin Registry Initialization"]
        LS_Coll["Vendor Collection Manager"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        NewVendorsManager["ai.NewVendorsManager\ninternal/plugins/ai/vendors.go:16-20"]
        VendorsManager["ai.VendorsManager\ninternal/plugins/ai/vendors.go:23-29"]
        AddVendors["ai.VendorsManager.AddVendors\ninternal/plugins/ai/vendors.go:34-43"]
    end

    LS_Reg --> NewVendorsManager
    NewVendorsManager --> VendorsManager
    AddVendors --> VendorsManager
    LS_Coll --> VendorsManager
```

Sources: `[internal/plugins/plugin.go:45-51]`, `[internal/plugins/ai/vendors.go:16-43]`

---

## Configuration and Setup Questions

### Setup Question Helpers
`plugins.PluginBase` provides helper functions to configure user prompts during interactive setup:
*   `AddSetting(name string, required bool)`: Registers a configuration setting with automatic env variable mapping `[internal/plugins/plugin.go:60-65]`.
*   `AddSetupQuestion(name string, required bool)`: Standard text input prompt `[internal/plugins/plugin.go:67-69]`.
*   `AddSetupQuestionBool(name string, required bool)`: Boolean toggle prompt `[internal/plugins/plugin.go:91-93]`.
*   `AddSetupQuestionWithEnvName(envVarName string, required bool, question string)`: Explicit environment variable mapping `[internal/plugins/plugin.go:84-89]`.

Sources: `[internal/plugins/plugin.go:60-93]`

### Environment Variable Mapping
Fabric automatically builds environment variable keys using `EnvNamePrefix` generated by `NewVendorPluginBase` `[internal/plugins/plugin.go:45-51]`. Sensitive keys such as API keys are automatically masked during display `[internal/plugins/plugin.go:163-171]`.

Sources: `[internal/plugins/plugin.go:45-51]`, `[internal/plugins/plugin.go:163-171]`

---

## Implementing Vendor Methods

Concrete vendor clients must implement model discovery, synchronous execution, streaming, and raw mode handling.

Title: "Concurrent Model Listing Flow in VendorsManager"

```mermaid
sequenceDiagram
    autonumber
    participant Manager as "ai.VendorsManager"
    participant Vendor as "ai.Vendor"
    participant API as "External AI API"

    Manager->>Manager: "GetModels()"
    activate Manager
    Manager->>Vendor: "ListModels(ctx)"
    activate Vendor
    Vendor->>API: "GET /v1/models"
    activate API
    API-->>Vendor: "JSON Model List"
    deactivate API
    Vendor-->>Manager: "[]string, error"
    deactivate Vendor
    Manager->>Manager: "Sort and Cache Models"
    deactivate Manager
```

Sources: `[internal/plugins/ai/vendors.go:59-135]`

---

## Testing Plugins

Plugins and vendor managers are validated using unit tests covering concurrent model resolution, initialization, and configuration binding.

*   **Constructor Validation:** Verify that `NewVendorPluginBase` correctly normalizes names and configures environment prefixes `[internal/plugins/plugin_test.go:11-49]`.
*   **Cache Invalidation:** Ensure registering new vendors invalidates cached models correctly via `TestAddVendorsInvalidatesCachedModels` `[internal/plugins/ai/vendors_test.go:38-56]`.
*   **Concurrency Safety:** Test concurrent model fetching via `TestVendorsManager_GetModelsConcurrent` under the race detector `[internal/plugins/ai/vendors_race_test.go:37-59]`.

Sources: `[internal/plugins/plugin_test.go:11-49]`, `[internal/plugins/ai/vendors_test.go:38-56]`, `[internal/plugins/ai/vendors_race_test.go:37-59]`

---

# Page: Extension System Development

# Extension System Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/log/log.go](internal/log/log.go)
- [internal/plugins/ai/openai/openai_audio.go](internal/plugins/ai/openai/openai_audio.go)
- [internal/plugins/template/Examples/README.md](internal/plugins/template/Examples/README.md)
- [internal/plugins/template/Examples/openai.yaml](internal/plugins/template/Examples/openai.yaml)
- [internal/plugins/template/constants.go](internal/plugins/template/constants.go)
- [internal/plugins/template/extension_executor.go](internal/plugins/template/extension_executor.go)
- [internal/plugins/template/extension_executor_test.go](internal/plugins/template/extension_executor_test.go)
- [internal/plugins/template/extension_registry.go](internal/plugins/template/extension_registry.go)
- [internal/plugins/template/template.go](internal/plugins/template/template.go)
- [internal/plugins/template/template_extension_mixed_test.go](internal/plugins/template/template_extension_mixed_test.go)
- [internal/plugins/template/template_extension_multiple_test.go](internal/plugins/template/template_extension_multiple_test.go)
- [internal/plugins/template/template_sentinel_test.go](internal/plugins/template/template_sentinel_test.go)

</details>



This wiki page documents the architecture and implementation of Fabric's extension system, covering `ExtensionRegistry` [internal/plugins/template/extension_registry.go:43-48](), `ExtensionManager` [internal/plugins/template/template.go:22-32](), and `ExtensionExecutor` [internal/plugins/template/extension_executor.go:17-21](), the YAML configuration format, shell-escaping security measures, and template engine integration.

---

## 1. Extension System Overview

Extensions in Fabric provide a secure mechanism to integrate custom scripts and binary executables that can be invoked during pattern template execution. Unlike AI vendor plugins which implement the `ai.Vendor` interface for model interactions, extensions are pattern-callable components designed for specialized, local tool operations [internal/plugins/template/Examples/README.md:2-16]().

### Key Characteristics

| Feature | Description | File Reference |
|---------|-------------|----------------|
| **Registry** | Managed via `~/.config/fabric/extensions/extensions.yaml` and tracks registered extensions with SHA-256 hash verification. | [internal/plugins/template/Examples/README.md:22-30]() |
| **Invocation** | Called from within pattern files using `{{ext:name:operation:value}}` syntax. | [internal/plugins/template/Examples/README.md:194-196]() |
| **Security** | Maintains security through SHA-256 hash verification of configs and executables, combined with strict shell-escaping of inputs. | [internal/plugins/template/Examples/README.md:232-236](), [internal/plugins/template/extension_executor.go:91-93]() |
| **Context** | Can access the user's `{{input}}` even when nested inside extension parameters via sentinel token substitution. | [internal/plugins/template/template_sentinel_test.go:73-76]() |
| **Timeouts** | Supports configurable execution timeouts to prevent runaway processes. | [internal/plugins/template/extension_registry.go:22-22]() |

Sources: [internal/plugins/template/Examples/README.md:2-32](), [internal/plugins/template/extension_executor.go:36-70](), [internal/plugins/template/template_sentinel_test.go:73-76](), [internal/plugins/template/extension_registry.go:22-22]()

---

## 2. Extension Architecture and Integration

The extension system is orchestrated by `template.ExtensionManager` [internal/plugins/template/template.go:22-32](), which coordinates `template.ExtensionRegistry` [internal/plugins/template/extension_registry.go:43-48]() for integrity verification and `template.ExtensionExecutor` [internal/plugins/template/extension_executor.go:17-21]() for subprocess management.

### Extension Processing Flow

Title: "Extension System Orchestration"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PatternFile["PatternFile.md"]
        ExtensionSyntax["ExtensionSyntax"]
    end

    subgraph "CodeEntitySpace"
        ApplyTemplate["template.ApplyTemplate"]
        ExtensionManager["template.ExtensionManager"]
        ExtensionRegistry["template.ExtensionRegistry"]
        ExtensionExecutor["template.ExtensionExecutor"]
        ShellEscape["shellEscape"]
        ExecCommand["os.exec.Command"]
    end
    
    PatternFile -->|"Contains"| ExtensionSyntax
    ExtensionSyntax -->|"Parsed by"| ApplyTemplate
    ApplyTemplate -->|"Calls ProcessExtension"| ExtensionManager
    ExtensionManager -->|"Calls GetExtension"| ExtensionRegistry
    ExtensionManager -->|"Calls Execute"| ExtensionExecutor
    ExtensionExecutor -->|"Formats command"| ShellEscape
    ShellEscape -->|"Escaped command string"| ExecCommand
    ExecCommand -->|"Executes process"| ExternalProcess["ExternalExecutable"]
    ExternalProcess -->|"Returns stdout/file"| ExecCommand
    ExecCommand -->|"Returns result"| ExtensionExecutor
    ExtensionExecutor -->|"Returns result"| ExtensionManager
    ExtensionManager -->|"Returns result"| ApplyTemplate
    ApplyTemplate -->|"Replaces token"| PatternFile
```

Sources: [internal/plugins/template/template.go:22-32](), [internal/plugins/template/extension_registry.go:43-48](), [internal/plugins/template/extension_executor.go:17-70](), [internal/plugins/template/template.go:71-73](), [internal/plugins/template/extension_executor.go:91-93]()

### Data Flow Mapping

This table maps pattern string components to their underlying Go code entities and functions:

| Pattern String Component | Code Entity / Logic | File Reference |
|--------------------------|---------------------|----------------|
| `{{ext:name:op:val}}`    | `template.ExtensionManager.ProcessExtension` | [internal/plugins/template/template.go:22-32]() |
| `name`                   | `template.ExtensionExecutor.Execute` (param) | [internal/plugins/template/extension_executor.go:36-38]() |
| `val` (containing input) | `template.InputSentinel` replacement | [internal/plugins/template/template.go:71-73]() |
| `op`                     | `template.ExtensionDefinition.Operations` map lookup | [internal/plugins/template/extension_executor.go:67-70]() |
| `cmd_template`           | `template.ExtensionExecutor.formatCommand` | [internal/plugins/template/extension_executor.go:66-87]() |

Sources: [internal/plugins/template/template.go:22-32](), [internal/plugins/template/extension_executor.go:36-87](), [internal/plugins/template/template.go:71-73]()

---

## 3. Extension Configuration Format

Extensions are defined using YAML configuration files mapped to `ExtensionDefinition` structs [internal/plugins/template/extension_registry.go:18-30]().

### Configuration Schema (`ExtensionDefinition`)

| Field | Type | Description | File Reference |
|-------|------|-------------|----------------|
| `name` | string | Unique identifier for the extension. | [internal/plugins/template/extension_registry.go:19-19]() |
| `executable` | string | Full path to the binary or script. | [internal/plugins/template/extension_registry.go:20-20]() |
| `type` | string | Type of extension, typically `executable`. | [internal/plugins/template/extension_registry.go:21-21]() |
| `timeout` | string | Duration string (e.g., `30s`), parsed via `time.ParseDuration`. | [internal/plugins/template/extension_registry.go:22-22]() |
| `description` | string | Brief explanation of what the extension does. | [internal/plugins/template/extension_registry.go:23-23]() |
| `version` | string | Version number of the extension. | [internal/plugins/template/extension_registry.go:24-24]() |
| `env` | []string | Optional environment variables in `KEY=VALUE` format. | [internal/plugins/template/extension_registry.go:25-25]() |
| `operations` | map[string]OperationConfig | Map of operation names to `OperationConfig` structs containing `cmd_template`. | [internal/plugins/template/extension_registry.go:27-27]() |
| `config` | map[string]any | Additional configuration, primarily for output handling. | [internal/plugins/template/extension_registry.go:29-29]() |

### Output Methods
1. **stdout**: Captured and returned via `executeStdout` [internal/plugins/template/extension_executor.go:96-109](). This is the default output method [internal/plugins/template/extension_registry.go:51-58]().
2. **file**: Output is written to a file and read back via `executeWithFile` [internal/plugins/template/extension_executor.go:111-170](). Supports:
   - `cleanup`: Deletes output file after reading [internal/plugins/template/extension_registry.go:69-76]().
   - `path_from_stdout`: Executable prints the output file path on stdout [internal/plugins/template/extension_executor.go:130-132](). Handled by `handlePathFromStdout` [internal/plugins/template/extension_executor.go:172-193]().
   - `work_dir`: Optional working directory [internal/plugins/template/extension_executor.go:134-134]().
   - `output_file`: Fixed output filename [internal/plugins/template/extension_executor.go:135-135]().

Sources: [internal/plugins/template/extension_registry.go:18-80](), [internal/plugins/template/extension_executor.go:58-70](), [internal/plugins/template/extension_executor.go:96-193]()

---

## 4. Security and Command Injection Prevention

Fabric executes commands via `sh -c` [internal/plugins/template/extension_executor.go:52-52](). To prevent command injection from user-controlled inputs, `ExtensionExecutor` applies strict shell-escaping [internal/plugins/template/extension_executor.go:74-93]().

- **Shell Escaping Mechanism**: The `shellEscape` function wraps input values in single quotes and escapes any embedded single quotes (`'\"'\"'`), ensuring literal argument interpretation by the shell [internal/plugins/template/extension_executor.go:91-93]().
- **Verification**: Tested in `TestExtensionExecutor` under `ShellInjectionBlocked` to verify malicious injections fail safely [internal/plugins/template/extension_executor_test.go:46-86]().

Sources: [internal/plugins/template/extension_executor.go:52-52](), [internal/plugins/template/extension_executor.go:74-93](), [internal/plugins/template/extension_executor_test.go:46-86]()

---

## 5. The Sentinel Token System

To avoid recursive variable resolution during template expansion, Fabric uses `template.InputSentinel` (`__FABRIC_INPUT_SENTINEL_TOKEN__`) [internal/plugins/template/constants.go:3-5]().

1. **Detection**: `template.ApplyTemplate` detects `{{input}}` references inside extension calls [internal/plugins/template/template.go:71-73]().
2. **Resolution**: If `{{input}}` is found within an extension's `value` parameter, it is temporarily replaced with `InputSentinel`. The `ExtensionExecutor` then replaces this sentinel with the actual input string before executing the command [internal/plugins/template/template.go:71-73](), [internal/plugins/template/extension_executor.go:78-78]().
3. **Execution**: Invokes `ExtensionManager.ProcessExtension` [internal/plugins/template/template.go:22-32]().

### Sentinel Resolution Sequence

Title: "Sentinel Resolution Sequence"
```mermaid
sequenceDiagram
    participant PatternFile as "PatternFile"
    participant ApplyTemplate as "template.ApplyTemplate"
    participant ExtensionManager as "template.ExtensionManager"
    participant ExtensionExecutor as "template.ExtensionExecutor"
    participant ShellEscape as "shellEscape"
    participant ExternalProcess as "ExternalProcess"

    PatternFile->>ApplyTemplate: "Template with {{ext:name:op:{{input}}}}"
    ApplyTemplate->>ApplyTemplate: "Detects {{ext:...}} and {{input}}"
    ApplyTemplate->>ApplyTemplate: "Replaces {{input}} with InputSentinel"
    ApplyTemplate->>ExtensionManager: "ProcessExtension(name, op, value_with_sentinel)"
    ExtensionManager->>ExtensionExecutor: "Execute(name, op, value_with_sentinel)"
    ExtensionExecutor->>ExtensionExecutor: "GetExtension(name)"
    ExtensionExecutor->>ExtensionExecutor: "formatCommand(ext, op, value)"
    ExtensionExecutor->>ShellEscape: "shellEscape(input_value)"
    ShellEscape-->>ExtensionExecutor: "Escaped input value"
    ExtensionExecutor->>ExternalProcess: "Execute command with escaped input"
    ExternalProcess-->>ExtensionExecutor: "Command output"
    ExtensionExecutor-->>ExtensionManager: "Result string"
    ExtensionManager-->>ApplyTemplate: "Result string"
    ApplyTemplate->>PatternFile: "Replaces token with result"
```

Sources: [internal/plugins/template/template_sentinel_test.go:70-114](), [internal/plugins/template/extension_executor.go:78-78](), [internal/plugins/template/template.go:22-32](), [internal/plugins/template/template.go:71-73](), [internal/plugins/template/constants.go:3-5]()

---

## 6. Extension Management and Integrity Verification

Extensions are managed through `template.ExtensionManager` [internal/plugins/template/template.go:22-32]():

| Action | CLI Flag / Role | Code Entity |
|--------|-----------------|-------------|
| **Add** | Registration | `template.ExtensionManager.RegisterExtension` [internal/plugins/template/template_sentinel_test.go:59-63]() |
| **List** | Cataloging | `template.ExtensionManager.ListExtensions` [internal/plugins/template/template.go:22-32]() |
| **Remove** | Deletion | `template.ExtensionManager.RemoveExtension` [internal/plugins/template/template.go:22-32]() |

### Security & Verification
`template.ExtensionRegistry` [internal/plugins/template/extension_registry.go:43-48]() validates integrity by calculating SHA-256 hashes of config files and executables via `ComputeStringHash` [internal/plugins/template/extension_registry.go:126-126]() and `ComputeHash` [internal/plugins/template/extension_registry.go:127-130](), verifying them on every retrieval via `ExtensionRegistry.GetExtension` [internal/plugins/template/extension_registry.go:184-215]().

Sources: [internal/plugins/template/template.go:22-32](), [internal/plugins/template/extension_registry.go:43-48](), [internal/plugins/template/extension_registry.go:126-130](), [internal/plugins/template/extension_registry.go:184-215](), [internal/plugins/template/template_sentinel_test.go:59-63]()

---

## 7. Development Workflow: Creating a Custom Extension

1. **Position Files**: Place executables in `~/.config/fabric/extensions/bin/` and make them executable (`chmod +x`) [internal/plugins/template/Examples/README.md:77-84]().
2. **Configure Extension**: Create a YAML config defining operations with `{{value}}` or positional parameters like `{{1}}`, `{{2}}` [internal/plugins/template/extension_executor.go:75-84](). An example configuration is provided in [internal/plugins/template/Examples/openai.yaml:1-14]().
3. **Register and Use**:
   ```bash
   fabric --addextension ~/.config/fabric/extensions/configs/word-generator.yaml
   ```
   *Note: Extensions are only processed when invoked inside pattern files (`-p`) [internal/plugins/template/Examples/README.md:4-16]().*

Sources: [internal/plugins/template/Examples/README.md:4-116](), [internal/plugins/template/extension_executor.go:75-84](), [internal/plugins/template/Examples/openai.yaml:1-14]()

---

# Page: Code Quality and Standards

# Code Quality and Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/patterns.yaml](.github/workflows/patterns.yaml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/update-version-and-create-tag.yml](.github/workflows/update-version-and-create-tag.yml)
- [.goreleaser.yaml](.goreleaser.yaml)
- [cmd/generate_changelog/internal/release.go](cmd/generate_changelog/internal/release.go)
- [docs/CODE_OF_CONDUCT.md](docs/CODE_OF_CONDUCT.md)
- [docs/Go-Updates-September-2025.md](docs/Go-Updates-September-2025.md)
- [docs/README.md](docs/README.md)
- [docs/SECURITY.md](docs/SECURITY.md)
- [docs/SUPPORT.md](docs/SUPPORT.md)
- [internal/domain/file_manager.go](internal/domain/file_manager.go)
- [internal/domain/file_manager_test.go](internal/domain/file_manager_test.go)
- [scripts/docker/Dockerfile](scripts/docker/Dockerfile)
- [scripts/docker/README.md](scripts/docker/README.md)

</details>



This page documents the coding standards, quality assurance practices, linting rules, security mechanisms, and Docker-based development setup used throughout the Fabric codebase. It covers testing conventions, CI/CD quality gates, versioning workflows, security guard mechanisms, and best practices for maintaining code quality when contributing to the project.

---

## 1. Testing Framework and Quality Gates

### CI/CD Quality Gates
Fabric employs a multi-stage CI pipeline to ensure code stability and adherence to standards. Every push to the `main` branch or pull request triggers a suite of automated checks.

- **Automated Testing**: The `test` job executes the full Go test suite using `go test -v ./...`. This is a prerequisite for any release and is triggered by workflows [/.github/workflows/ci.yml:16-31]() and [/.github/workflows/release.yml:11-29](). Developers are encouraged to run tests locally with coverage using standard Go tooling [docs/SUPPORT.md:94-96]().
- **Race Condition Detection**: The CI pipeline also includes a step to run tests with the race detector enabled (`go test -race`) for specific internal packages like `internal/plugins/...`, `internal/server/...`, and `internal/core/...`, helping to identify concurrency issues [/.github/workflows/ci.yml:33-34]().
- **Modernization Analysis**: The pipeline includes a step to check for modernization opportunities using `golang.org/x/tools/go/analysis/passes/modernize`, ensuring the code uses the latest Go idioms and features [/.github/workflows/ci.yml:36-39]().
- **Formatting Checks**: Nix is used to enforce consistent formatting across the repository via `nix flake check` [/.github/workflows/ci.yml:40-44]().
- **Cross-Platform Testing**: Windows-specific tests run against `internal/domain/...` to ensure file manager behaviors function correctly across operating systems [/.github/workflows/ci.yml:46-63]().

Title: "Fabric CI Quality Pipeline"
```mermaid
graph TB
    subgraph "CI_Quality_Gates"
        go_test_execution["go test -v ./..."]
        race_detection["go test -race"]
        modernize_analysis["golang.org/x/tools/go/analysis/passes/modernize"]
        nix_flake_check["nix flake check"]
        windows_tests["go test -v ./internal/domain/..."]
    end
    
    subgraph "Release_Validation"
        goreleaser_check["GoReleaser Cross-Platform Check"]
        test_dependency["Release Requires Passing Tests"]
    end
    
    go_test_execution --> race_detection
    race_detection --> modernize_analysis
    modernize_analysis --> nix_flake_check
    nix_flake_check --> windows_tests
    windows_tests --> test_dependency
    test_dependency --> goreleaser_check
```
Sources: [/.github/workflows/ci.yml:16-63](), [/.github/workflows/release.yml:11-29](), [docs/SUPPORT.md:94-96]()

---

## 2. Release and Versioning Standards

Fabric utilizes an automated versioning system to maintain consistency across Go and Nix ecosystems.

### Automated Version Incrementing
The versioning workflow automatically increments the patch version upon successful merges to the `main` branch [/.github/workflows/update-version-and-create-tag.yml:57-72]().
- **Go Versioning**: The `version.go` file is dynamically generated and updated with the new tag [/.github/workflows/update-version-and-create-tag.yml:74-78]().
- **Nix Versioning**: The `version.nix` file is updated to reflect the new version [/.github/workflows/update-version-and-create-tag.yml:80-82]().
- **GoReleaser Integration**: `gomod2nix.toml` is updated via Nix run commands to ensure Nix dependencies are in sync [/.github/workflows/update-version-and-create-tag.yml:88-90]().
- **Version Injection**: GoReleaser injects version metadata into the binary using `ldflags` at build time [/.goreleaser.yaml:20-26]().

### Code Entity to Release Mapping
This diagram bridges high-level release requirements to specific code entities and configuration files, mapping natural language objectives directly to code elements.

Title: "Versioning and Build Entity Mapping"
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Release_Req["Create New Release"]
        Version_Req["Update Version String"]
        Nix_Sync_Req["Synchronize Nix Dependencies"]
    end

    subgraph "Code_Entity_Space"
        VersionGo["cmd/fabric/version.go"]
        VersionNix["nix/pkgs/fabric/version.nix"]
        Gomod2nixToml["nix/pkgs/fabric/gomod2nix.toml"]
        GoReleaserConfig[".goreleaser.yaml ldflags"]
        ReleaseWorkflow[".github/workflows/update-version-and-create-tag.yml"]
    end

    Release_Req --> GoReleaserConfig
    Version_Req --> VersionGo
    Version_Req --> VersionNix
    Nix_Sync_Req --> Gomod2nixToml
    ReleaseWorkflow -- "Generates" --> VersionGo
    GoReleaserConfig -- "Injects" --> VersionGo
```
Sources: [/.github/workflows/update-version-and-create-tag.yml:57-90](), [/.goreleaser.yaml:20-26]()

---

## 3. Security Considerations and Guard Mechanisms

Fabric implements strict guards to prevent common vulnerabilities, particularly when handling external input, file paths, and shell execution.

### Path Traversal Protection
Path traversal guards ensure that file operations are restricted to intended directories, preventing attackers from accessing sensitive files via manipulated paths. This is critical for pattern loading and session storage [docs/SECURITY.md:60-65](). 
- The `domain.ParseFileChanges` function validates paths to prevent directory traversal (`filepath.IsLocal`) and the inclusion of control characters [internal/domain/file_manager.go:87-90](). 
- The `domain.ApplyFileChanges` function utilizes `os.OpenRoot` to confine file writes within the project root and checks for unsafe paths, including those that point to `.git` directories or resolve through symlinks outside the project root [internal/domain/file_manager.go:164-176](), [internal/domain/file_manager.go:197-214](). 
- These mechanisms are validated in test suites such as `TestApplyFileChanges_RejectsGitAndSymlinks` [internal/domain/file_manager_test.go:198-242]() and `TestApplyFileChanges_RejectsGitShortName` [internal/domain/file_manager_test.go:244-249]().

### Shell Injection Prevention
The `create_coding_feature` pattern, which allows AI to generate and apply code changes, is designed with security in mind. The `code2context` tool, used with this pattern, scans project directories and files, generating a JSON representation for the AI model [internal/domain/file_manager.go:23-28](). The AI then generates file changes in a standard format, which Fabric parses and applies after user confirmation [internal/domain/file_manager.go:31-35]().
- The `domain.ApplyFileChanges` function, which applies the AI-generated changes, includes robust checks to prevent writing into `.git` directories or through symlinks that could lead outside the project root [internal/domain/file_manager.go:164-176](), [internal/domain/file_manager.go:197-214]().
- The `FileChange` struct defines the allowed operations (`"create"` or `"update"`) and validates the path and content, including a `MaxFileSize` limit to prevent excessive file generation [internal/domain/file_manager.go:23-27](), [internal/domain/file_manager.go:77-94]().

### Secret Management
Fabric enforces strict policies regarding API keys and credentials [docs/SECURITY.md:52-59]():
- Keys are never committed to the repository.
- Secrets are stored in environment variables or secure configuration files.
- `~/.config/fabric/.env` holds API keys and Codex OAuth tokens, and Fabric writes it explicitly with file mode `0600`. Treat this file as secret material.

### JSON Parsing Robustness
The `fixInvalidEscapes` function in `internal/domain/file_manager.go` handles invalid escape sequences and raw control characters within JSON strings generated by LLMs, preventing parsing errors and data corruption [internal/domain/file_manager.go:100-155]().

### Security Entity Mapping
This diagram bridges security requirements to the corresponding code implementations across the codebase.

Title: "Security Guard Mechanism Mapping"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        PathTraversalGuard["Prevent Directory Traversal and Git Hook Writes"]
        ShellInjectionPrevention["Prevent Malicious Code Execution via AI-generated Changes"]
        SecretProtection["Securely Store API Keys and Tokens"]
        JSONRobustness["Handle Malformed LLM JSON Outputs"]
    end

    subgraph "Code_Entity_Space"
        OpenRoot["internal/domain/file_manager.go os.OpenRoot"]
        UnsafePathCheck["internal/domain/file_manager.go unsafePath"]
        ApplyFileChanges["internal/domain/file_manager.go ApplyFileChanges"]
        FileChangeValidation["internal/domain/file_manager.go FileChange validation"]
        EnvPermissions["docs/SECURITY.md Mode 0600 .env"]
        FixEscapes["internal/domain/file_manager.go fixInvalidEscapes"]
    end

    PathTraversalGuard --> OpenRoot
    PathTraversalGuard --> UnsafePathCheck
    ShellInjectionPrevention --> ApplyFileChanges
    ShellInjectionPrevention --> FileChangeValidation
    SecretProtection --> EnvPermissions
    JSONRobustness --> FixEscapes
```
Sources: [docs/SECURITY.md:52-65](), [internal/domain/file_manager.go:23-27](), [internal/domain/file_manager.go:77-94](), [internal/domain/file_manager.go:100-155](), [internal/domain/file_manager.go:164-176](), [internal/domain/file_manager.go:197-214](), [internal/domain/file_manager_test.go:198-249]()

---

## 4. Docker-based Development Setup

Fabric provides a Docker setup for running the CLI in a containerized environment, ensuring consistent execution across different development machines.

### Dockerfile Structure
The `scripts/docker/Dockerfile` defines a multi-stage build process:
1.  **`builder` stage**:
    *   Uses `alpine` as the base image.
    *   Installs build dependencies like `ca-certificates`, `curl`, `git`, `tar`.
    *   Downloads and installs a pinned Go toolchain with SHA256 verification for integrity [scripts/docker/Dockerfile:8-30]().
    *   Copies `go.mod` and `go.sum` to download Go modules.
    *   Copies the entire source code.
    *   Builds the `fabric` executable with `CGO_ENABLED=0` and `ldflags="-s -w"` for a static, stripped binary [scripts/docker/Dockerfile:32-37]().
2.  **Final stage**:
    *   Uses `alpine` as the base image.
    *   Installs `ca-certificates`, `python3`, and `py3-pip` for Python-based tools like `yt-dlp` [scripts/docker/Dockerfile:39-44]().
    *   Copies the built `fabric` binary from the `builder` stage to `/usr/local/bin/fabric` [scripts/docker/Dockerfile:47]().
    *   Exposes port `8080` for the web server [scripts/docker/Dockerfile:50]().
    *   Creates a non-root `appuser` and sets up a configuration directory (`/home/appuser/.config/fabric`) with appropriate permissions [scripts/docker/Dockerfile:52-55]().
    *   Sets `appuser` as the default user [scripts/docker/Dockerfile:56]().
    *   Defines `fabric` as the default `ENTRYPOINT` [scripts/docker/Dockerfile:58]().

### Usage and Configuration Persistence
The Docker image allows for persisting configuration and patterns by mounting host volumes:
-   **Configuration**: The `~/.config/fabric/.env` file, which stores API keys and other settings, can be mounted from the host. For example, `docker run -v $HOME/.fabric-config:/home/appuser/.config/fabric fabric --setup` [scripts/docker/README.md:13-29]().
-   **Running the Server**: The REST API server can be run by exposing port `8080` and setting an API key via environment variables, e.g., `docker run -p 8080:8080 -e FABRIC_API_KEY=your-secret-key fabric --serve --address :8080` [scripts/docker/README.md:40-49]().

### Multi-architecture Builds
For multi-architecture Docker builds, the image description is set via OCI annotations in the manifest rather than directly in the Dockerfile `LABEL` [scripts/docker/README.md:53-64]().

Title: "Docker Build and Runtime Flow"
```mermaid
graph TD
    A[Dockerfile] --> B{Builder Stage}
    B --> C[Install Go Toolchain & Dependencies]
    C --> D[Copy Source & Build Fabric Binary]
    D --> E{Final Stage}
    E --> F[Install Python & yt-dlp]
    E --> G[Copy Fabric Binary from Builder]
    E --> H[Expose Port 8080]
    E --> I[Create Non-Root User & Config Dir]
    E --> J[Set ENTRYPOINT to 'fabric']

    K[Host Volume Mount] --> L[Persist ~/.config/fabric]
    L --> I

    M[Environment Variables] --> N[Set FABRIC_API_KEY]
    N --> J

    O[Docker Run Command] --> P[Build Image]
    P --> Q[Run Container]
    Q --> R[Access Fabric CLI/Server]
```
Sources: [scripts/docker/Dockerfile:1-58](), [scripts/docker/README.md:1-49]()

---

## 5. Contribution and Code Quality Standards

### Standards Summary

| Category | Practice | Enforcement / Source |
|----------|----------|-------------|
| **Project Structure** | Go standard layout (`cmd/` and `internal/`) | [docs/README.md]() |
| **Commit Messages** | Descriptive prefixes (feat, fix, docs) | [docs/CODE_OF_CONDUCT.md:9-15]() |
| **Security Handling** | Shell injection blocking and permission hardening | [internal/domain/file_manager.go:23-27](), [internal/domain/file_manager.go:77-94](), [docs/SECURITY.md:52-59]() |
| **Path Safety** | `os.OpenRoot` and symlink/`.git` rejection | [internal/domain/file_manager.go:164-214](), [internal/domain/file_manager_test.go:198-249]() |
| **JSON Robustness** | Handling of invalid JSON escapes and control characters | [internal/domain/file_manager.go:100-155]() |

Sources: [docs/README.md](), [docs/CODE_OF_CONDUCT.md:9-15](), [internal/domain/file_manager.go:23-27](), [internal/domain/file_manager.go:77-94](), [internal/domain/file_manager.go:100-214](), [internal/domain/file_manager_test.go:198-249](), [docs/SECURITY.md:52-59]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ar.md](README.ar.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [completions/_fabric](completions/_fabric)
- [completions/fabric.bash](completions/fabric.bash)
- [completions/fabric.fish](completions/fabric.fish)
- [data/patterns/concall_summary/system.md](data/patterns/concall_summary/system.md)
- [data/patterns/eisenhower_matrix/system.md](data/patterns/eisenhower_matrix/system.md)
- [data/patterns/generate_code_rules/system.md](data/patterns/generate_code_rules/system.md)
- [data/patterns/pattern_explanations.md](data/patterns/pattern_explanations.md)
- [data/patterns/suggest_pattern/system.md](data/patterns/suggest_pattern/system.md)
- [data/patterns/suggest_pattern/user.md](data/patterns/suggest_pattern/user.md)
- [internal/cli/chat.go](internal/cli/chat.go)
- [internal/cli/flags.go](internal/cli/flags.go)
- [internal/cli/output.go](internal/cli/output.go)
- [internal/cli/output_test.go](internal/cli/output_test.go)
- [internal/core/chatter.go](internal/core/chatter.go)
- [internal/core/chatter_test.go](internal/core/chatter_test.go)
- [internal/core/plugin_registry_test.go](internal/core/plugin_registry_test.go)
- [internal/domain/domain.go](internal/domain/domain.go)
- [internal/plugins/ai/openai_compatible/direct_models_call.go](internal/plugins/ai/openai_compatible/direct_models_call.go)
- [internal/plugins/ai/openai_compatible/providers_config.go](internal/plugins/ai/openai_compatible/providers_config.go)
- [internal/plugins/ai/openai_compatible/providers_config_test.go](internal/plugins/ai/openai_compatible/providers_config_test.go)
- [internal/plugins/ai/perplexity/perplexity.go](internal/plugins/ai/perplexity/perplexity.go)
- [scripts/pattern_descriptions/extract_patterns.py](scripts/pattern_descriptions/extract_patterns.py)
- [scripts/pattern_descriptions/pattern_descriptions.json](scripts/pattern_descriptions/pattern_descriptions.json)
- [scripts/pattern_descriptions/pattern_extracts.json](scripts/pattern_descriptions/pattern_extracts.json)

</details>



## Purpose and Scope
This page defines codebase-specific terms, architectural jargon, abbreviations, and domain concepts used throughout the Fabric framework. It bridges natural language concepts with their corresponding Go packages, structs, functions, and file paths across all subsystems (CLI, AI providers, pattern system, storage, and release tooling).

Sources: [README.md:1-29]()

---

## Core Concepts

### Pattern
A **Pattern** is the fundamental unit of AI instruction in Fabric. It consists of a directory containing a `system.md` file that defines the AI's identity, purpose, and specific execution steps.
*   **Implementation**: Patterns are loaded from the file system by database logic [internal/plugins/db/fsdb/db.go:1-50](). The `PatternsLoader` struct manages pattern paths and loading.
*   **Data Flow**: The `Chatter` component retrieves pattern content and injects it into the `System` role of the LLM request [internal/core/chatter.go:68-76]().
*   **CLI Inspection**: Users can inspect patterns using the `--readpattern <name>` flag, which prints the raw contents of the `system.md` file to the terminal [internal/cli/flags.go:43-43]().
*   **Security**: Pattern name lookups include a path traversal guard to prevent directory escape via `..` sequences [internal/cli/flags.go:28-72]().

Sources: [internal/core/chatter.go:73-217](), [internal/cli/flags.go:28-72](), [internal/plugins/db/fsdb/db.go:1-50]()

### Vendor & Plugin
A **Vendor** represents an AI provider (e.g., OpenAI, Anthropic, Ollama, Bedrock, Codex). Each vendor is implemented as a **Plugin** that satisfies the `ai.Vendor` interface.
*   **Interface**: All plugins implement the `Vendor` interface, which includes methods like `SendStream` and `Setup` [internal/plugins/ai/openai/openai.go:1-172]().
*   **PluginBase**: A helper struct `PluginBase` (and `NewVendorPluginBase`) provides common functionality like setup questions, settings management, and API key handling [internal/plugins/plugin.go:28-51]().
*   **OpenAI Compatible**: The `openai_compatible` package implements support for 150+ providers via `ProviderConfig` and `Client` structures [internal/plugins/ai/openai_compatible/providers_config.go:22-47](). This includes specific configurations for providers like Abacus, Z AI, MiniMax, and OpenCode [internal/plugins/ai/openai_compatible/providers_config_test.go:31-70](). Recent additions include `AIStupidLevel`, `CloudGPU`, `Runcrate`, `EmpirioLabs AI`, and `FuturMix` [internal/plugins/ai/openai_compatible/providers_config_test.go:56-123]().
*   **Dynamic Model Fetching**: Providers implement `ListModels` with fallback mechanisms to static lists or direct API endpoints [internal/plugins/ai/openai_compatible/providers_config.go:85-109](). For example, Abacus models can be fetched from a specific URL [internal/plugins/ai/openai_compatible/providers_config.go:111-150]().

Sources: [internal/plugins/ai/openai/openai.go:1-172](), [internal/plugins/plugin.go:28-51](), [internal/plugins/ai/openai_compatible/providers_config.go:22-150](), [internal/plugins/ai/openai_compatible/providers_config_test.go:31-123]()

### Chatter
The **Chatter** is the central orchestrator responsible for assembling the final prompt sent to an AI model. It merges the Pattern, Context, Session history, and User Input.
*   **Key Function**: `BuildSession` handles the logic of joining different prompt sections [internal/core/chatter.go:73-92](). The `Send` method orchestrates the entire chat request, including stream handling and error recording [internal/core/chatter.go:73-217]().
*   **Language Enforcement**: Dynamically appends instructions to ensure the AI responds in the language specified by the `--language` flag [internal/cli/flags.go:71-71]().

Sources: [internal/core/chatter.go:73-217](), [internal/cli/flags.go:71-71]()

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **FSDB** | File System Database. Fabric uses the local file system to store patterns, sessions, and contexts. | [internal/plugins/db/fsdb/db.go:1-50]() |
| **Strategy** | A specific prompting technique (like Chain of Thought) stored as JSON in `~/.config/fabric/strategies/`. | [internal/cli/flags.go:28-72]() |
| **Thinking Level** | Configuration for reasoning models. Maps levels to token budgets or reasoning tags. | [internal/cli/flags.go:28-72]() |
| **ABSK** | Amazon Bedrock Security Key. A bearer token auth method for AWS Bedrock integration. | [internal/cli/flags.go:28-72]() |
| **Static Model List** | Predefined list of models for providers that do not support dynamic model discovery. Used for providers like Abacus when `modelsURL` is `static:abacus` [internal/plugins/ai/openai_compatible/providers_config.go:161-208](). | [internal/plugins/ai/openai_compatible/providers_config.go:161-208]() |
| **Shell-Complete** | Dynamic completion flag used by shell completion scripts to fetch available options at runtime. | [completions/fabric.fish:1-25]() |
| **OpenCode Session Header** | A stable per-conversation session ID carried in the `x-opencode-session` header, used by OpenCode providers for routing and caching [internal/plugins/ai/openai_compatible/providers_config.go:18-20](). | [internal/plugins/ai/openai_compatible/providers_config.go:18-20]() |
| **ImplementsResponses** | A boolean flag in `ProviderConfig` indicating whether an OpenAI-compatible provider supports OpenAI's new Responses API [internal/plugins/ai/openai_compatible/providers_config.go:27-27](). | [internal/plugins/ai/openai_compatible/providers_config.go:27-27]() |
| **Raw Mode** | A flag (`--raw`) to use the model's defaults without sending chat options like temperature or top_p. Some models, like MiniMax, require raw mode [internal/cli/flags.go:40-40](), [internal/plugins/ai/openai_compatible/providers_config.go:153-159](). | [internal/cli/flags.go:40-40]() |

Sources: [internal/cli/flags.go:28-72](), [internal/plugins/db/fsdb/db.go:1-50](), [internal/plugins/ai/openai_compatible/providers_config.go:18-20](), [internal/plugins/ai/openai_compatible/providers_config.go:27-27](), [internal/plugins/ai/openai_compatible/providers_config.go:153-208](), [completions/fabric.fish:1-25]()

---

## Architectural Diagrams

### Diagram 1: Chat Execution Data Flow
This diagram bridges user-facing natural language concepts (patterns, sessions, models) directly to their respective Go package structures and execution functions.

```mermaid
graph TD
    UserQuery["User Input (e.g., fabric -p pattern message)"] --> CLI_Main["cmd/fabric/main.go::main"]
    CLI_Main --> CLI_Init["internal/cli/cli.go::Init"]
    CLI_Init --> Flags_Struct["internal/cli/flags.go::Flags"]
    
    subgraph Core_Orchestration
        Flags_Struct --> Chatter_Send["internal/core/chatter.go::Send"]
        Chatter_Send --> Chatter_BuildSession["internal/core/chatter.go::BuildSession"]
    end
    
    subgraph Prompt_Assembly
        Chatter_BuildSession --> DB_GetPattern["internal/plugins/db/fsdb/db.go::GetPattern"]
        Chatter_BuildSession --> DB_GetSession["internal/plugins/db/fsdb/db.go::GetSession"]
        Chatter_BuildSession --> JoinPromptSections["internal/core/chatter.go::joinPromptSections"]
    end
    
    JoinPromptSections --> Vendor_Send["ai.Vendor::Send / SendStream"]
    Vendor_Send --> OpenAI_Client["internal/plugins/ai/openai/openai.go::Client"]
    OpenAI_Client --> OpenAI_Compatible_Client["internal/plugins/ai/openai_compatible/providers_config.go::Client"]
    OpenAI_Compatible_Client --> External_AI_API["External AI Provider API"]
```
Sources: [internal/core/chatter.go:73-217](), [internal/cli/flags.go:28-72](), [internal/plugins/ai/openai_compatible/providers_config.go:50-72](), [internal/plugins/ai/openai/openai.go:63-79](), [internal/plugins/db/fsdb/db.go:1-50]()

### Diagram 2: OpenAI Compatible Model Resolution
This diagram maps the natural language concept of selecting an AI provider or model to the underlying configuration and direct model resolution logic.

```mermaid
graph LR
    ModelSelection["User Model Selection (e.g., -m gpt-4o -V Abacus)"] --> CLIFlags["internal/cli/flags.go::Flags.Model / Flags.Vendor"]
    CLIFlags --> ProviderConfigLookup["internal/plugins/ai/openai_compatible/GetProviderByName"]
    
    subgraph Provider_Client_Initialization
        ProviderConfigLookup --> ProviderConfig_Struct["internal/plugins/ai/openai_compatible/ProviderConfig"]
        ProviderConfig_Struct --> NewClient_Func["internal/plugins/ai/openai_compatible/NewClient"]
        NewClient_Func --> OpenAI_Compatible_Client_Struct["internal/plugins/ai/openai_compatible/Client"]
    end
    
    OpenAI_Compatible_Client_Struct --> ListModels_Method["internal/plugins/ai/openai_compatible/Client::ListModels"]
    ListModels_Method --> CheckModelsURL{"modelsURL configured?"}
    
    CheckModelsURL -- "Yes, static:abacus" --> FetchAbacusModels["internal/plugins/ai/openai_compatible/Client::fetchAbacusModels"]
    CheckModelsURL -- "Yes, static:..." --> GetStaticModels["internal/plugins/ai/openai_compatible/Client::getStaticModels"]
    CheckModelsURL -- "Yes, URL" --> FetchModelsDirectly_URL["internal/plugins/ai/openai.go::FetchModelsDirectly"]
    CheckModelsURL -- "No" --> OpenAI_Client_ListModels["internal/plugins/ai/openai/openai.go::Client::ListModels"]
    
    FetchAbacusModels --> Abacus_Models["Abacus RouteLLM Models"]
    GetStaticModels --> Static_Configured_Models["Hardcoded Static Models"]
    FetchModelsDirectly_URL --> Direct_API_Models["Models from Direct API Call"]
    
    Abacus_Models --> ModelArray["[]string of Model Names"]
    Static_Configured_Models --> ModelArray
    Direct_API_Models --> ModelArray
    
    ModelArray --> CLIOutput["Terminal Model List / Model Cache"]
```
Sources: [internal/cli/flags.go:50-51](), [internal/plugins/ai/openai_compatible/providers_config.go:22-109](), [internal/plugins/ai/openai/openai.go:149-161]()

---

## Release System Terms

*   **Incoming PR**: A text file in `incoming/` containing changes for a specific PR, used for automated changelog generation (`ProcessIncomingPR` in `cmd/generate_changelog/internal/changelog/processing.go`) [CHANGELOG.md:1-104]()
*   **Changelog DB**: An SQLite database (`changelog.db`) caching GitHub metadata with tables for versions, commits, and pull requests [cmd/generate_changelog/changelog.db:1-43]()
*   **Walker**: `git.Walker` traverses history to identify commits since the last version tag [CHANGELOG.md:1-104]()
*   **Closed-OK Workflow**: Enabled by the `--closed-ok` flag, it allows back-filling entries from already-closed/merged PRs by bypassing open-state validation.

Sources: [CHANGELOG.md:1-104](), [cmd/generate_changelog/changelog.db:1-43]()