<!-- source: DeepWiki mcp.deepwiki.com · repo charmbracelet/crush · page 2 Getting Started · fetched 2026-11-19 -->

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

