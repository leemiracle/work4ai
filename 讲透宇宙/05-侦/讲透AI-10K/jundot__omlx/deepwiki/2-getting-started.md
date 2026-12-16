<!-- source: DeepWiki mcp.deepwiki.com · repo jundot/omlx · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Formula/omlx.rb](Formula/omlx.rb)
- [omlx/__init__.py](omlx/__init__.py)
- [omlx/_torch_stub.py](omlx/_torch_stub.py)
- [omlx/_version.py](omlx/_version.py)
- [omlx/cli.py](omlx/cli.py)
- [omlx/integrations/__init__.py](omlx/integrations/__init__.py)
- [omlx/integrations/base.py](omlx/integrations/base.py)
- [omlx/integrations/claude.py](omlx/integrations/claude.py)
- [omlx/integrations/codex.py](omlx/integrations/codex.py)
- [omlx/integrations/codex_app.py](omlx/integrations/codex_app.py)
- [omlx/integrations/copilot.py](omlx/integrations/copilot.py)
- [omlx/integrations/hermes.py](omlx/integrations/hermes.py)
- [omlx/integrations/openclaw.py](omlx/integrations/openclaw.py)
- [omlx/integrations/opencode.py](omlx/integrations/opencode.py)
- [omlx/integrations/pi.py](omlx/integrations/pi.py)
- [packaging/README.md](packaging/README.md)
- [packaging/build.py](packaging/build.py)
- [packaging/venvstacks.toml](packaging/venvstacks.toml)
- [pyproject.toml](pyproject.toml)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_homebrew_formula.py](tests/test_homebrew_formula.py)
- [tests/test_integrations.py](tests/test_integrations.py)
- [tests/test_torch_stub.py](tests/test_torch_stub.py)

</details>



This guide covers the initial setup and basic usage of oMLX, providing a high-level overview of system requirements, installation options, and first-run configuration. For detailed installation procedures, see [Installation](#2.1). For comprehensive CLI command documentation and parameters, see [CLI Reference](#2.2).

## Purpose and Scope

This page provides:
- System requirements for running oMLX on Apple Silicon.
- High-level overview of installation methods (Homebrew, macOS App, and source).
- First-run setup and directory structure initialization.
- Lifecycle management and service control.

For architectural details, see [Architecture](#3). For API usage, see [API Server](#4).

Sources: [Formula/omlx.rb:1-18](), [omlx/cli.py:173-205]()

## System Requirements

oMLX is optimized specifically for Apple Silicon hardware running modern macOS environments [Formula/omlx.rb:14-16]():

| Requirement | Specification |
|------------|---------------|
| **Hardware** | Apple Silicon (M1, M2, M3, M4, M5) |
| **Operating System** | macOS 15.0+ (Sequoia) |
| **Python** | 3.11 – 3.13 [pyproject.toml:22]() |
| **Architecture** | `arm64` only [Formula/omlx.rb:15]() |
| **Memory** | 16GB+ recommended (8GB minimum supported) |

Sources: [Formula/omlx.rb:14-17](), [pyproject.toml:22]()

## Installation Method Overview

oMLX supports multiple installation methods depending on your deployment requirements. For deep-dive instructions, system configuration, and dependency isolation details, see [Installation](#2.1).

Title: Installation Architecture and Component Mapping
```mermaid
graph TB
    User["User"]
    
    subgraph "NaturalLanguageSpace"
        Homebrew["Homebrew Package Manager"]
        MacApp["macOS Desktop App"]
        SourceRepo["Source Code Repository"]
    end
    
    subgraph "CodeEntitySpace"
        BrewService[""Formula/omlx.rb (service)""]
        AppBundle[""apps/omlx-mac (Swift bundle)""]
        CliMain[""omlx.cli:serve_command (cli.py)""]
        InitSettings[""omlx.settings:init_settings (settings.py)""]
    end
    
    User -->|"brew install omlx"| Homebrew
    User -->|"Download DMG"| MacApp
    User -->|"pip install -e ."| SourceRepo
    
    Homebrew --> BrewService
    MacApp --> AppBundle
    SourceRepo --> CliMain
    
    BrewService -.->|"initializes"| InitSettings
    AppBundle -.->|"initializes"| InitSettings
    CliMain -.->|"initializes"| InitSettings
```
Sources: [Formula/omlx.rb:42-53](), [omlx/cli.py:202-204]()

| Method | Use Case | Auto-Update | Background Service |
|--------|----------|-------------|-------------------|
| **Homebrew** | CLI users, server deployments | `brew upgrade` | `brew services` [Formula/omlx.rb:42-53]() |
| **macOS App** | Desktop users, GUI preference | In-app (Sparkle) | Menu bar control |
| **Source** | Development, custom builds | Manual `git pull` | Manual execution |

Sources: [Formula/omlx.rb:42-53](), [packaging/build.py:1-12]()

## CLI and Service Execution

The oMLX command-line interface (`omlx`) manages background server lifecycles, configuration migrations, and external tool launching. For a complete inventory of commands, flags, and options, see [CLI Reference](#2.2).

Title: CLI and Service Execution Architecture
```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "omlx.cli:main (cli.py)"
    participant ServeCmd as "omlx.cli:serve_command (cli.py)"
    participant Settings as "omlx.settings:init_settings (settings.py)"
    participant Uvicorn as "uvicorn.run (server.py)"

    User->>CLI: "omlx serve --model-dir /path/to/models"
    CLI->>ServeCmd: "Dispatch serve subcommand"
    ServeCmd->>Settings: "init_settings(base_path, cli_args)"
    Settings-->>ServeCmd: "GlobalSettings instance"
    ServeCmd->>Uvicorn: "Start FastAPI server on host:port"
    Uvicorn-->>User: "OpenAI-compatible inference endpoints"
```
Sources: [omlx/cli.py:173-205](), [omlx/settings.py:1-50]()

Common lifecycle commands include:
```bash
omlx start    # Starts the background supervisor process (Homebrew or App)
omlx stop     # Gracefully shuts down the running server instance
omlx restart  # Restarts the server instance
```

Sources: [omlx/cli.py:100-150](), [tests/test_cli.py:100-150]()

## First-Run Configuration

When the server starts for the first time, `init_settings` sets up default paths and directory structures [omlx/cli.py:203]():
- **Settings File**: Persisted at `~/.omlx/settings.json`.
- **Default Models**: Scanned from `~/.omlx/models` unless overridden via `--model-dir`.
- **Logs**: Written to application logs under `~/.omlx/logs/`.

Settings are applied following a strict precedence hierarchy [omlx/cli.py:53-85]():
1. **CLI Arguments**: Explicit flags passed to `omlx serve`.
2. **Environment Variables**: Overrides such as `OMLX_HOST` or proxy configurations [omlx/cli.py:87-96]().
3. **Settings File**: Saved state in `settings.json` [omlx/cli.py:97]().
4. **Defaults**: Hardcoded system baselines.

Sources: [omlx/cli.py:53-97](), [omlx/cli.py:203]()

## Next Steps

- **Installation Details**: Read [Installation](#2.1) for Homebrew options, script steps, and configuration specifics.
- **CLI Reference**: Read [CLI Reference](#2.2) for comprehensive details on `serve`, `launch`, and other CLI commands.
- **Integrations**: See [Integrations](#10) for connecting external clients and agentic tools.

Sources: [Formula/omlx.rb:1-53](), [omlx/cli.py:173-205]()

---

