<!-- source: DeepWiki mcp.deepwiki.com · repo openbin-ai/binny · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/binny-on-dark.png](docs/binny-on-dark.png)
- [main.go](main.go)
- [scripts/release-local.sh](scripts/release-local.sh)

</details>



BINNY is an open-source agent harness designed for automated reverse engineering [README.md:10](). It acts as an execution and orchestration layer that pairs arbitrary Large Language Models (Claude, GPT, DeepSeek, Qwen, Kimi, Gemini, Bedrock, or local models via Ollama/LM Studio) with deterministic reverse engineering tooling, playbooks, budget tracking, and checkpointing [README.md:12](). BINNY integrates with the OpenBin [README.md:12]() and OpenAPK platforms or processes binaries directly from local storage [README.md:12]().

The application initializes via the CLI entrypoint in `main.go`, where command-line flags are evaluated, endpoints and configurations are loaded, authentication token sources are established, and the Bubble Tea terminal user interface (TUI) is launched [main.go:30-78]().

Sources: [README.md:10-14](), [main.go:30-78]()

## High-Level Architecture & Code Mapping

The BINNY architecture separates the user interaction layer (Bubble Tea TUI), the agent execution engine, the deterministic tool surface, and the LLM provider abstraction. The mapping between natural language architectural concepts and underlying Go code structures is outlined below.

Title: Architecture and Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        TUI["Terminal UI Layer"]
        Engine["Agent Analysis Engine"]
        Tools["Deterministic Tool Surface"]
        Providers["LLM Provider Abstraction"]
        Auth["Authentication & Credentials"]
    end

    subgraph "Code Entity Space"
        TUI_Code["internal/tui (*tui.Model) [internal/tui/]" ]
        Engine_Code["internal/app (app.Session) [internal/app/]" ]
        Tools_Code["internal/tools (Tool Registry) [internal/tools/]" ]
        Providers_Code["internal/config & internal/api [internal/config/]"]
        Auth_Code["internal/auth (auth.NewTokenSource) [internal/auth/]" ]
    end

    TUI --> TUI_Code
    Engine --> Engine_Code
    Tools --> Tools_Code
    Providers --> Providers_Code
    Auth --> Auth_Code
```

Sources: [main.go:18-25](), [main.go:56-62]()

## Execution Flow & Initialization

When invoked, `main.run()` parses flags such as `--sample` for raw binary active extraction and `--version`, loads configurations via `config.Load()`, establishes Keycloak-backed authentication token sources via `auth.NewTokenSource()`, instantiates the API client and session container, and starts the Bubble Tea program loop [main.go:37-78]().

Title: BINNY Startup Flow

```mermaid
graph TD
    Start["main.main()"] --> Run["main.run() [main.go:37-78]"]
    Run --> ParseFlags["flag.Parse() [main.go:43]"]
    ParseFlags --> LoadCfg["config.Load() [main.go:51]"]
    LoadCfg --> InitAuth["auth.NewTokenSource() [main.go:56]"]
    InitAuth --> InitAPI["api.New() [main.go:61]"]
    InitAPI --> InitSess["app.NewSession() [main.go:62]"]
    InitSess --> InitTUI["tui.New() [main.go:73]"]
    InitTUI --> TeaRun["p.Run() [main.go:76]"]
```

Sources: [main.go:37-78]()

## Repository Layout & Build Structure

The repository is organized into core runtime packages and release infrastructure scripts:
- `main.go`: Command-line parser, session initialization, and entrypoint bootstrap [main.go:1-78]().
- `internal/api/`: API client implementations interfacing with OpenBin and OpenAPK backends.
- `internal/app/`: Session state management, agent loop orchestration, and run configurations.
- `internal/auth/`: Keycloak authentication credential and token source management.
- `internal/config/`: Configuration file schema management and endpoint resolution (`~/.config/binny/config.json`) [README.md:58]().
- `internal/tui/`: Bubble Tea terminal user interface models, screens, and REPL views.
- `scripts/release-local.sh`: Local cross-compilation toolchain script targeting multiple operating systems and architectures [scripts/release-local.sh:1-30]().

Sources: [main.go:1-78](), [scripts/release-local.sh:1-30]()

## Child Pages

For detailed technical documentation on specific subsystems, refer to the following child pages:

- **Getting Started & CLI Usage**: Covers installation scripts, flag options (`--sample`, `--version`), first-run setup, slash command references, and autonomy mode selection [README.md:18-87]().
- **Configuration & Credentials**: Details `~/.config/binny/config.json` schema, BYOK provider keys, endpoint configurations, context tokens, and Keycloak authentication sources [README.md:57-58]().
- **Licensing & Contributing**: Explains the AGPL-3.0 licensing model, commercial dual-licensing, and the Contributor License Agreement (CLA) workflow [README.md:102-106]().

Sources: [README.md:18-106]()

---

